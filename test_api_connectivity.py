#!/usr/bin/env python3
"""Quick API Connectivity Test - Verify CoinDCX API is reachable"""

import sys
import requests
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.config_new import Config
from src.api_client import CoinDCXClient


def test_api_endpoints():
    """Test all critical API endpoints"""
    
    print("\n" + "="*70)
    print("  COINDCX API CONNECTIVITY TEST")
    print("="*70)
    
    print(f"\nConfiguration:")
    print(f"  Base URL: {Config.BASE_URL}")
    print(f"  Public URL: {Config.PUBLIC_URL}")
    
    # Test 1: Public endpoint (no auth needed)
    print(f"\n[TEST 1] Public Ticker Endpoint (No Auth)")
    print(f"  URL: {Config.BASE_URL}/exchange/ticker")
    try:
        response = requests.get(
            f"{Config.BASE_URL}/exchange/ticker",
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            btc = next((t for t in data if t.get('market') == 'BTCINR'), None)
            if btc:
                print(f"  ✓ SUCCESS - Got {len(data)} markets")
                print(f"    BTCINR price: ₹{btc.get('last_price', 'N/A')}")
            else:
                print(f"  ✓ SUCCESS - Got data but BTCINR not found")
        else:
            print(f"  ✗ FAILED - Status {response.status_code}")
            print(f"    Response: {response.text[:200]}")
    except Exception as e:
        print(f"  ✗ EXCEPTION - {e}")
    
    # Test 2: Candlestick endpoint
    print(f"\n[TEST 2] Candlestick Endpoint (Public)")
    print(f"  URL: {Config.PUBLIC_URL}/market_data/candles")
    try:
        url = f"{Config.PUBLIC_URL}/market_data/candles?pair=I-BTC_INR&interval=1h&limit=5"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                print(f"  ✓ SUCCESS - Got {len(data)} candles")
                print(f"    Latest close: ₹{data[-1].get('close', 'N/A')}")
            else:
                print(f"  ⚠️  Empty response")
        else:
            print(f"  ✗ FAILED - Status {response.status_code}")
    except Exception as e:
        print(f"  ✗ EXCEPTION - {e}")
    
    # Test 3: API Client connection
    print(f"\n[TEST 3] CoinDCXClient Candlestick Method")
    try:
        client = CoinDCXClient(Config.COINDCX_API_KEY, Config.COINDCX_API_SECRET)
        candles, error = client.get_candlesticks('BTCINR', '1h', limit=5)
        
        if candles and len(candles) > 0:
            print(f"  ✓ SUCCESS - Got {len(candles)} candles")
            print(f"    Latest: Close=₹{candles[-1].close:,.2f}, Volume={candles[-1].volume}")
        else:
            print(f"  ✗ FAILED - {error}")
    except Exception as e:
        print(f"  ✗ EXCEPTION - {e}")
    
    # Test 4: Current price
    print(f"\n[TEST 4] Current Price Retrieval")
    try:
        client = CoinDCXClient(Config.COINDCX_API_KEY, Config.COINDCX_API_SECRET)
        price = client.get_current_price('BTCINR')
        
        if price and price > 0:
            print(f"  ✓ SUCCESS - BTCINR = ₹{price:,.2f}")
        else:
            print(f"  ✗ FAILED - Could not get price")
    except Exception as e:
        print(f"  ✗ EXCEPTION - {e}")
    
    # Summary
    print("\n" + "="*70)
    print("  INTERPRETATION")
    print("="*70)
    print("""
If Test 1 & 2 PASSED:
  ✓ CoinDCX API is reachable and returning real data
  ✓ Paper trading should use REAL market data
  ✓ Position monitoring should work correctly

If Test 1 & 2 FAILED:
  ✗ CoinDCX API is unreachable
  ✗ Bot will fall back to synthetic data
  ✗ Trades may not close realistically
  
  Action items:
  - Check internet connection
  - Verify CoinDCX API status
  - Check firewall/proxy settings
  - Try from a different network

If Test 3 & 4 FAILED but 1 & 2 PASSED:
  ✗ Issue with API client configuration
  ✗ Check API key and secret in .env
  ✗ Verify pair format is correct
    """)


if __name__ == '__main__':
    test_api_endpoints()
