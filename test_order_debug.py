#!/usr/bin/env python3
"""
Debug script to test order creation and capture detailed error responses
"""

import os
import sys
import json
import hmac
import hashlib
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load environment
env_file = Path(".env")
load_dotenv(env_file)

api_key = os.getenv("COINDCX_API_KEY", "").strip()
api_secret = os.getenv("COINDCX_API_SECRET", "").strip()

if not api_key or not api_secret:
    print("ERROR: No credentials")
    sys.exit(1)

def test_order_creation(market, side, price, quantity):
    """Test order creation with different parameter formats"""
    
    print(f"\n{'='*70}")
    print(f"Testing Order Creation: {side.upper()} {market}")
    print(f"  Price: {price}, Quantity: {quantity}")
    print(f"{'='*70}")
    
    # Test 1: Original format (current code)
    print("\n[1] Using: order_type='limit_order'")
    print("-" * 70)
    
    payload = {
        'side': side,
        'order_type': 'limit_order',
        'market': market,
        'price_per_unit': price,
        'total_quantity': quantity,
        'client_order_id': f"test-1-{int(time.time())}",
        'timestamp': int(time.time() * 1000)
    }
    
    json_body = json.dumps(payload, separators=(',', ':'))
    secret_bytes = bytes(api_secret, encoding='utf-8')
    signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    
    headers = {
        'Content-Type': 'application/json',
        'X-AUTH-APIKEY': api_key,
        'X-AUTH-SIGNATURE': signature
    }
    
    print(f"Payload: {json_body[:200]}...")
    
    try:
        response = requests.post(
            "https://api.coindcx.com/exchange/v1/orders/create",
            data=json_body,
            headers=headers,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:800]}")
        
        if response.status_code == 200:
            print("✅ SUCCESS!")
            return
    except Exception as e:
        print(f"Exception: {e}")
    
    # Test 2: Alternative format with 'limit'
    print("\n[2] Using: order_type='limit'")
    print("-" * 70)
    
    payload['order_type'] = 'limit'
    json_body = json.dumps(payload, separators=(',', ':'))
    signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    headers['X-AUTH-SIGNATURE'] = signature
    
    print(f"Payload: {json_body[:200]}...")
    
    try:
        response = requests.post(
            "https://api.coindcx.com/exchange/v1/orders/create",
            data=json_body,
            headers=headers,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:800]}")
        
        if response.status_code == 200:
            print("✅ SUCCESS!")
            return
    except Exception as e:
        print(f"Exception: {e}")
    
    # Test 3: Alternative field names
    print("\n[3] Using: price, quantity (instead of price_per_unit, total_quantity)")
    print("-" * 70)
    
    payload = {
        'side': side,
        'order_type': 'limit_order',
        'market': market,
        'price': price,
        'quantity': quantity,
        'client_order_id': f"test-3-{int(time.time())}",
        'timestamp': int(time.time() * 1000)
    }
    
    json_body = json.dumps(payload, separators=(',', ':'))
    signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    headers['X-AUTH-SIGNATURE'] = signature
    
    print(f"Payload: {json_body[:200]}...")
    
    try:
        response = requests.post(
            "https://api.coindcx.com/exchange/v1/orders/create",
            data=json_body,
            headers=headers,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:800]}")
        
        if response.status_code == 200:
            print("✅ SUCCESS!")
            return
    except Exception as e:
        print(f"Exception: {e}")

# Test with small amounts
print("\n🔬 CoinDCX Order Creation Debug Test")
print("Testing with minimal quantities to avoid actual trades")

# Use very small quantity 
test_order_creation("BTCINR", "buy", 1000000, 0.000001)
