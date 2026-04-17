#!/usr/bin/env python3
"""
Test script to find minimum order values for different cryptocurrencies
and identify which pairs have lower notional minimums than ₹3,600
"""

import sys
sys.path.insert(0, '.')

from src.api_client import CoinDCXClient
import os
from pathlib import Path
from dotenv import load_dotenv
import requests

load_dotenv(Path(".env"))
api_key = os.getenv("COINDCX_API_KEY", "").strip()
api_secret = os.getenv("COINDCX_API_SECRET", "").strip()

client = CoinDCXClient(api_key, api_secret)

print("=" * 80)
print("TESTING MINIMUM ORDER VALUES FOR DIFFERENT PAIRS")
print("=" * 80)

# First, fetch market details to see min_notional for each pair
print("\n1️⃣  FETCHING MARKET DETAILS (MIN NOTIONAL VALUES)...\n")
try:
    response = requests.get("https://api.coindcx.com/exchange/v1/markets_details")
    markets = response.json()
    
    # Filter INR and USDT pairs, sort by min_notional
    inr_pairs = []
    usdt_pairs = []
    
    for market in markets:
        if 'BTCINR' in market.get('coindcx_name', ''):
            inr_pairs.append(market)
        elif 'ETHINR' in market.get('coindcx_name', ''):
            inr_pairs.append(market)
        elif 'XRPINR' in market.get('coindcx_name', ''):
            inr_pairs.append(market)
        elif 'B-BTC_USDT' in market.get('pair', ''):
            usdt_pairs.append(market)
        elif 'B-ETH_USDT' in market.get('pair', ''):
            usdt_pairs.append(market)
    
    print("📊 INR PAIRS:")
    for m in inr_pairs[:10]:
        print(f"  {m.get('coindcx_name', m.get('pair'))}")
        print(f"    Min Notional: ₹{m.get('min_notional', 'N/A')}")
        print(f"    Min Quantity: {m.get('min_quantity', 'N/A')}")
        print()
    
    print("📊 USDT PAIRS:")
    for m in usdt_pairs[:10]:
        print(f"  {m.get('pair', m.get('coindcx_name'))}")
        print(f"    Min Notional: ${m.get('min_notional', 'N/A')}")
        print(f"    Min Quantity: {m.get('min_quantity', 'N/A')}")
        print()

except Exception as e:
    print(f"❌ Error fetching markets: {e}\n")

# Now test with actual orders
print("\n" + "=" * 80)
print("2️⃣  TESTING ACTUAL ORDERS WITH DIFFERENT VALUES")
print("=" * 80)

# Get current prices for testing
print("\n⏳ Fetching current prices...\n")
try:
    response = requests.get("https://api.coindcx.com/exchange/ticker")
    tickers = {t['market']: t for t in response.json()}
    
    # Test cases: different pairs with different order sizes
    test_cases = [
        # (pair, price_key, quantities_to_test, description)
        ('BTCINR', 'BTCINR', [0.00001, 0.00005, 0.0001], 'BTC in INR - Tiny amounts'),
        ('ETHINR', 'ETHINR', [0.001, 0.005, 0.01], 'ETH in INR - Small amounts'),
        ('XRPINR', 'XRPINR', [1, 5, 10], 'XRP in INR - Normal amounts'),
    ]
    
    for pair, price_key, quantities, description in test_cases:
        print(f"\n{'=' * 60}")
        print(f"Testing: {description}")
        print(f"{'=' * 60}")
        
        if price_key not in tickers:
            print(f"⚠️  {price_key} not found in ticker data")
            continue
        
        price = float(tickers[price_key]['last_price'])
        print(f"Current price of {pair}: ₹{price:,.2f}")
        print()
        
        for qty in quantities:
            notional = qty * price
            print(f"  Testing {qty} {pair.split('INR')[0]} = ₹{notional:,.2f}")
            
            result, error = client.create_limit_order(
                side='buy',
                market=pair,
                price=price,
                quantity=qty,
                client_order_id=f'test-notional-{pair}-{qty}'
            )
            
            if error:
                if '400' in str(error) and 'Invalid request' in str(error):
                    print(f"    ❌ FAILED: 400 Invalid request (Below minimum notional)")
                elif 'Insufficient funds' in str(error):
                    print(f"    ⚠️  FAILED: Insufficient funds (Order size OK, balance too low)")
                else:
                    print(f"    ❌ FAILED: {error}")
            else:
                print(f"    ✅ SUCCESS! Order accepted for ₹{notional:,.2f}")
            print()

except Exception as e:
    print(f"❌ Error during testing: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
print("TESTING COMPLETE")
print("=" * 80)
print("""
KEY FINDINGS:
- If orders succeed with ₹X, then minimum is ≤ ₹X
- If "400 Invalid request" with ₹X, then minimum is > ₹X
- If "Insufficient funds" with ₹X, then order size is OK (minimum < ₹X)
  but your account balance is too low

NEXT STEPS:
- Use pairs where orders succeed
- Or deposit more INR to meet the ₹3,600 minimum for BTCINR
""")
