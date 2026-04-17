#!/usr/bin/env python3
"""
Diagnose BTCINR order validation constraints from CoinDCX API.

This tool fetches the actual market constraints for BTCINR and helps identify
why orders with small quantities (0.00005, 0.0001 BTC) return 400 "Invalid request".
"""

import requests
import json
import time
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv(Path(".env"))

API_KEY = os.getenv("COINDCX_API_KEY", "").strip()
API_SECRET = os.getenv("COINDCX_API_SECRET", "").strip()
PUBLIC_URL = "https://public.coindcx.com"
BASE_URL = "https://api.coindcx.com"

def analyze_market_data():
    """Fetch and analyze market constraints for BTCINR"""
    
    print("=" * 80)
    print("COINDCX BTCINR CONSTRAINT ANALYSIS")
    print("=" * 80)
    
    # 1. Get all markets and find BTCINR
    print("\n1️⃣  Fetching all market pairs...")
    try:
        resp = requests.get(f"{PUBLIC_URL}/exchange/v1/markets", timeout=10)
        markets = resp.json()
        print(f"   Found {len(markets)} markets")
        if "BTCINR" in markets:
            print(f"   ✅ BTCINR is listed")
        else:
            print(f"   ⚠️  BTCINR not found in markets list")
            if "BTCUSD" in markets:
                print(f"   ℹ️  Found BTCUSD instead")
        print(f"   Markets: {markets[:10]}... (showing first 10)")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # 2. Get market details with constraints
    print("\n2️⃣  Fetching market details (min/max constraints)...")
    try:
        resp = requests.get(f"{PUBLIC_URL}/exchange/v1/markets_details", timeout=10)
        if resp.status_code == 200:
            details = resp.json()
            print(f"   Found {len(details)} market details")
            
            # Find BTCINR details
            btcinr_detail = None
            for detail in details:
                if detail.get('coindcx_name') == 'BTCINR':
                    btcinr_detail = detail
                    break
            
            if btcinr_detail:
                print("\n   📊 BTCINR CONSTRAINTS:")
                for key, value in btcinr_detail.items():
                    if any(x in key.lower() for x in ['min', 'max', 'notional', 'quantity', 'price']):
                        print(f"      {key}: {value}")
            else:
                print("   ⚠️  BTCINR details not found")
                print("   Available markets in details:")
                for detail in details[:5]:
                    print(f"      - {detail.get('coindcx_name')}")
        else:
            print(f"   ❌ Status {resp.status_code}: {resp.text[:200]}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # 3. Get current ticker for BTCINR
    print("\n3️⃣  Fetching current ticker for BTCINR...")
    try:
        resp = requests.get(f"{PUBLIC_URL}/exchange/ticker", timeout=10)
        if resp.status_code == 200:
            ticker = resp.json()
            btcinr_ticker = None
            for t in ticker:
                if t.get('market') == 'BTCINR':
                    btcinr_ticker = t
                    break
            
            if btcinr_ticker:
                print("\n   💰 BTCINR PRICE INFO:")
                print(f"      Last Price: ₹{btcinr_ticker.get('last_price', 'N/A'):,}")
                print(f"      Bid: ₹{btcinr_ticker.get('bid', 'N/A'):,}")
                print(f"      Ask: ₹{btcinr_ticker.get('ask', 'N/A'):,}")
                print(f"      High (24h): ₹{btcinr_ticker.get('high', 'N/A'):,}")
                print(f"      Low (24h): ₹{btcinr_ticker.get('low', 'N/A'):,}")
                print(f"      Volume: {btcinr_ticker.get('volume', 'N/A')}")
            else:
                print("   ⚠️  BTCINR not in ticker")
        else:
            print(f"   ❌ Status {resp.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # 4. Calculate notional values for test quantities
    print("\n4️⃣  TESTING NOTIONAL VALUES FOR YOUR ORDERS:")
    price_per_unit = 7043675  # Your test price
    test_quantities = [0.00005, 0.0001, 0.001, 0.01, 0.1, 1.0]
    
    print(f"   Price per unit: ₹{price_per_unit:,}")
    print(f"\n   Quantity    | Notional Value (₹)  | Status")
    print("   " + "-" * 55)
    for qty in test_quantities:
        notional = qty * price_per_unit
        status = "❌ TOO SMALL" if notional < 100 else "✅ OK"
        print(f"   {qty:12} | ₹{notional:>18,.2f} | {status}")
    
    # 5. Try a test order to get exact error message
    print("\n5️⃣  SENDING TEST ORDER (0.00005 BTC) FOR DETAILED ERROR:")
    import hmac
    import hashlib
    
    payload = {
        'side': 'sell',
        'order_type': 'limit_order',
        'market': 'BTCINR',
        'price_per_unit': 7043675,
        'total_quantity': 0.00005,
        'client_order_id': f"diagnose-{int(time.time())}",
        'timestamp': int(time.time() * 1000)
    }
    
    json_body = json.dumps(payload, separators=(',', ':'))
    secret_bytes = bytes(API_SECRET, encoding='utf-8')
    signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    
    headers = {
        'Content-Type': 'application/json',
        'X-AUTH-APIKEY': API_KEY,
        'X-AUTH-SIGNATURE': signature
    }
    
    try:
        resp = requests.post(
            f"{BASE_URL}/exchange/v1/orders/create",
            data=json_body,
            headers=headers,
            timeout=10
        )
        print(f"\n   Status: {resp.status_code}")
        print(f"   Response: {json.dumps(resp.json(), indent=2)}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 80)
    print("DIAGNOSIS COMPLETE")
    print("=" * 80)

if __name__ == '__main__':
    if not API_KEY or not API_SECRET:
        print("ERROR: COINDCX_API_KEY or COINDCX_API_SECRET not set in .env file")
        exit(1)
    
    analyze_market_data()
