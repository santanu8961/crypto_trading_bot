#!/usr/bin/env python3
"""
CoinDCX API Credentials Verification Script

This script tests whether your API credentials are valid and have proper permissions.
Run this BEFORE starting live trading.

Usage:
    python verify_api.py
"""

import os
import sys
import hmac
import hashlib
import json
import time
import requests
from pathlib import Path
from dotenv import load_dotenv


def test_api_credentials():
    """Test CoinDCX API authentication and permissions"""
    
    # Load credentials
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ ERROR: .env file not found!")
        print("   Please copy .env.example to .env and add your credentials")
        return False
    
    load_dotenv(env_file)
    
    api_key = os.getenv("COINDCX_API_KEY", "").strip()
    api_secret = os.getenv("COINDCX_API_SECRET", "").strip()
    
    print("\n" + "="*70)
    print("🔐 CoinDCX API Credentials Verification")
    print("="*70 + "\n")
    
    # Check if credentials are loaded
    if not api_key:
        print("❌ ERROR: COINDCX_API_KEY not set in .env")
        return False
    
    if not api_secret:
        print("❌ ERROR: COINDCX_API_SECRET not set in .env")
        return False
    
    # Show masked credentials
    print(f"✅ API Key loaded: {api_key[:20]}...{api_key[-4:]}")
    print(f"✅ API Secret loaded: {api_secret[:20]}...{api_secret[-4:]}")
    
    all_passed = True
    
    # Test 1: Get account balances
    print("\n📊 Test 1: Account Access (Get Balances)")
    print("-" * 70)
    try:
        timestamp = int(round(time.time() * 1000))
        payload = {"timestamp": timestamp}
        json_body = json.dumps(payload, separators=(',', ':'))
        secret_bytes = bytes(api_secret, encoding='utf-8')
        signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
        
        headers = {
            'Content-Type': 'application/json',
            'X-AUTH-APIKEY': api_key,
            'X-AUTH-SIGNATURE': signature
        }
        
        url = "https://api.coindcx.com/exchange/v1/users/balances"
        response = requests.post(url, data=json_body, headers=headers, timeout=10)
        
        if response.status_code == 200:
            balances = response.json()
            if isinstance(balances, list) and len(balances) > 0:
                print(f"✅ PASS: Account accessible ({len(balances)} assets)")
                
                # Check for INR
                inr = next((b for b in balances if b.get('currency') == 'INR'), None)
                if inr:
                    balance = float(inr.get('balance', 0))
                    print(f"   💰 INR Balance: ₹{balance:,.2f}")
                    if balance >= 1000:
                        print(f"   ✅ Sufficient for live trading (need ₹1,000)")
                    else:
                        print(f"   ⚠️  Balance < ₹1,000 - insufficient for live trading")
                        all_passed = False
                else:
                    print(f"   ⚠️  No INR balance found")
                    print(f"   Available: {[b['currency'] for b in balances[:5]]}")
            else:
                print(f"✅ PASS: Authentication works")
        else:
            error_msg = response.json().get('message', response.text)
            print(f"❌ FAIL: {response.status_code} - {error_msg}")
            all_passed = False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        all_passed = False
    
    # Test 2: View active orders
    print("\n📋 Test 2: Orders Access (Get Active Orders)")
    print("-" * 70)
    try:
        timestamp = int(round(time.time() * 1000))
        payload = {"timestamp": timestamp}
        json_body = json.dumps(payload, separators=(',', ':'))
        signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
        
        headers = {
            'Content-Type': 'application/json',
            'X-AUTH-APIKEY': api_key,
            'X-AUTH-SIGNATURE': signature
        }
        
        url = "https://api.coindcx.com/exchange/v1/orders/active_orders"
        response = requests.post(url, data=json_body, headers=headers, timeout=10)
        
        if response.status_code == 200:
            orders = response.json()
            if isinstance(orders, list):
                print(f"✅ PASS: Orders accessible ({len(orders)} active orders)")
            else:
                print(f"✅ PASS: Orders endpoint working")
        else:
            error_msg = response.json().get('message', response.text)
            print(f"❌ FAIL: {response.status_code} - {error_msg}")
            all_passed = False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        all_passed = False
    
    # Test 3: Market data
    print("\n📈 Test 3: Market Data Access")
    print("-" * 70)
    try:
        url = "https://public.coindcx.com/exchange/ticker"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            tickers = response.json()
            btc = next((t for t in tickers if t['market'] == 'BTCINR'), None)
            if btc:
                print(f"✅ PASS: Market data accessible")
                print(f"   BTC/INR: ₹{float(btc['last_price']):,.0f}")
            else:
                print(f"✅ PASS: Market data endpoint working")
        else:
            print(f"❌ FAIL: {response.status_code}")
            all_passed = False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        all_passed = False
    
    # Summary
    print("\n" + "="*70)
    if all_passed:
        print("🟢 ALL TESTS PASSED - Ready for Live Trading!")
        print("="*70)
        print("\nNext steps:")
        print("1. Run: python main.py --mode=live --amount=1000 --pairs=BTCINR")
        print("2. Follow the confirmation prompts carefully")
        print("3. Monitor logs/trading_bot.log")
        return True
    else:
        print("🔴 SOME TESTS FAILED - Cannot start live trading yet")
        print("="*70)
        print("\nCommon fixes:")
        print("• Invalid API key/secret: Generate new ones at https://coindcx.com/settings/api-keys")
        print("• No INR balance: Deposit ₹1,000+ to your CoinDCX account")
        print("• 401 Error: Check your API key has 'Trade' permissions enabled")
        print("• Still failing: Contact CoinDCX support at https://coindcx.com/contact")
        return False


if __name__ == '__main__':
    success = test_api_credentials()
    sys.exit(0 if success else 1)
