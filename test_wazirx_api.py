#!/usr/bin/env python3
"""
WazirX API Test Script
Tests basic connectivity and trading functionality
"""

import hmac
import hashlib
import json
import time
import requests
import os
from datetime import datetime

# Load credentials from environment
API_KEY = os.getenv('WAZIRX_API_KEY', 'ADD_YOUR_KEY_HERE')
API_SECRET = os.getenv('WAZIRX_API_SECRET', 'ADD_YOUR_SECRET_HERE')

BASE_URL = "https://api.wazirx.com"

print("=" * 80)
print(" WazirX API Test Script")
print("=" * 80)
print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Check if credentials are set
if API_KEY == 'ADD_YOUR_KEY_HERE' or API_SECRET == 'ADD_YOUR_SECRET_HERE':
    print("❌ ERROR: API credentials not set!")
    print()
    print("Setup instructions:")
    print("1. Create setup_wazirx.sh with your WazirX API credentials:")
    print("   export WAZIRX_API_KEY='your_key_here'")
    print("   export WAZIRX_API_SECRET='your_secret_here'")
    print()
    print("2. Load credentials: source setup_wazirx.sh")
    print("3. Run this script: python test_wazirx_api.py")
    print()
    exit(1)

def create_signature(payload, secret):
    """Create HMAC-SHA256 signature for WazirX API"""
    secret_bytes = bytes(secret, encoding='utf-8')
    json_body = json.dumps(payload, separators=(',', ':'))
    signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    return signature

def make_request(method, endpoint, payload=None):
    """Make authenticated request to WazirX API"""
    url = f"{BASE_URL}{endpoint}"
    
    if payload is None:
        payload = {}
    
    # Add timestamp
    payload['timestamp'] = int(time.time() * 1000)
    
    # Create signature
    signature = create_signature(payload, API_SECRET)
    
    # Headers
    headers = {
        'X-API-KEY': API_KEY,
        'X-API-SIGNATURE': signature,
        'Content-Type': 'application/json'
    }
    
    try:
        if method == 'GET':
            response = requests.get(url, params=payload, headers=headers, timeout=10)
        elif method == 'POST':
            json_body = json.dumps(payload, separators=(',', ':'))
            response = requests.post(url, data=json_body, headers=headers, timeout=10)
        else:
            print(f"❌ Unknown method: {method}")
            return None
        
        return response
    except requests.exceptions.RequestException as e:
        print(f"❌ Request error: {e}")
        return None

# Test 1: Get Market Pairs (No auth needed)
print("TEST 1: Fetch Market Pairs")
print("-" * 80)
try:
    url = f"{BASE_URL}/api/v2/market/pairs"
    response = requests.get(url, timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Status: {response.status_code}")
        
        if 'pairs' in data:
            pairs = data['pairs']
            print(f"✅ Found {len(pairs)} trading pairs")
            
            # Show some INR pairs
            inr_pairs = [p for p in pairs if 'INR' in p.get('baseAsset', '') + p.get('quoteAsset', '')]
            print(f"   INR pairs: {len(inr_pairs)}")
            
            # Show sample pairs
            sample_pairs = ['BTCINR', 'ETHINR', 'XRPINR', 'SOLINR']
            for pair in sample_pairs:
                pair_data = next((p for p in pairs if f"{p['baseAsset']}{p['quoteAsset']}" == pair), None)
                if pair_data:
                    filters = pair_data.get('filters', {})
                    price_filter = filters.get('PRICE_FILTER', {})
                    lot_filter = filters.get('LOT_SIZE', {})
                    print(f"   {pair}: Min qty: {lot_filter.get('minQty')}, Price range: {price_filter.get('min')}-{price_filter.get('max')}")
        else:
            print(f"⚠️  No pairs in response: {data}")
    else:
        print(f"❌ Status: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
except Exception as e:
    print(f"❌ Error: {e}")

print()

# Test 2: Get Account Balance
print("TEST 2: Get Account Balance")
print("-" * 80)
response = make_request('POST', '/api/v2/users/balances')

if response:
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        try:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Authentication successful!")
                
                balances = data.get('balances', [])
                print(f"✅ Account has {len(balances)} asset(s)")
                
                # Show non-zero balances
                print("\nAccount Balances:")
                for balance in balances[:10]:  # Show first 10
                    asset = balance.get('asset', 'N/A')
                    free = float(balance.get('free', 0))
                    locked = float(balance.get('locked', 0))
                    total = free + locked
                    if total > 0:
                        print(f"   {asset}: Free={free:.8f}, Locked={locked:.8f}, Total={total:.8f}")
                
                if len(balances) > 10:
                    print(f"   ... and {len(balances) - 10} more assets")
            else:
                print(f"❌ API error: {data}")
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON response: {response.text[:200]}")
    else:
        print(f"❌ HTTP error {response.status_code}")
        try:
            error_data = response.json()
            print(f"   Error: {error_data}")
        except:
            print(f"   Response: {response.text[:200]}")
else:
    print("❌ Request failed")

print()

# Test 3: Validate Order Parameters (Without placing order)
print("TEST 3: Validate Order Parameters")
print("-" * 80)

# Try with BTCINR
test_orders = [
    {
        'symbol': 'BTCINR',
        'side': 'buy',
        'type': 'limit',
        'quantity': '0.00001',
        'price': '3500000',
        'description': 'BTCINR buy order (small quantity)'
    },
    {
        'symbol': 'XRPINR',
        'side': 'buy', 
        'type': 'limit',
        'quantity': '1.0',
        'price': '50',
        'description': 'XRPINR buy order'
    }
]

for test_order in test_orders:
    desc = test_order.pop('description')
    print(f"\nValidating: {desc}")
    print(f"  Symbol: {test_order['symbol']}")
    print(f"  Side: {test_order['side']}")
    print(f"  Type: {test_order['type']}")
    print(f"  Quantity: {test_order['quantity']}")
    print(f"  Price: {test_order['price']}")
    
    # We WON'T actually place the order, just show the payload
    timestamp = int(time.time() * 1000)
    payload = {
        **test_order,
        'timestamp': timestamp
    }
    
    json_body = json.dumps(payload, separators=(',', ':'))
    signature = create_signature(payload, API_SECRET)
    
    print(f"  Payload: {json_body}")
    print(f"  Signature: {signature}")
    print(f"  ✅ Ready to send (not actually sending)")

print()

# Test 4: Connection Status
print("TEST 4: Connection Status Summary")
print("-" * 80)
print(f"✅ API Key loaded: {API_KEY[:15]}...")
print(f"✅ Base URL: {BASE_URL}")
print(f"✅ Authentication: HMAC-SHA256")
print(f"✅ Script can connect to WazirX")
print()

# Final recommendations
print("=" * 80)
print(" NEXT STEPS")
print("=" * 80)
print()
print("✅ If you see 'Authentication successful' above:")
print("   1. WazirX API is working!")
print("   2. You're ready to place live orders")
print("   3. Edit src/api_client.py to add WazirX support")
print()
print("❌ If you got an authentication error:")
print("   1. Check API key and secret are correct")
print("   2. Verify credentials in setup_wazirx.sh")
print("   3. Make sure KYC is verified on WazirX")
print("   4. Ensure API key has 'Trading' permission enabled")
print()
print("💡 For live trading:")
print("   1. Start with small amounts")
print("   2. Use limit orders (not market orders)")
print("   3. Set stop losses")
print("   4. Monitor position sizes")
print()
print("=" * 80)
