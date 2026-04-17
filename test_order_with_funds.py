#!/usr/bin/env python3
"""
Test order placement - fixed endpoints
"""

import hmac
import hashlib
import json
import time
import requests

# API credentials
key = "cd1a946fea75a8a27376511816f33eddbb32f82db5c96c3d"
secret = "0d70ce433c21474fc30bd4731f36ee1b2b29461ef24dd913264a1313a5ebf47e"

secret_bytes = bytes(secret, encoding='utf-8')

print("=" * 80)
print("CoinDCX - Test Order with Funds")
print("=" * 80)
print()

# Test with correct balance endpoint
print("Step 1: Check Balance (Correct Path)")
print("-" * 80)

timestamp = int(time.time() * 1000)

# Try the correct balance endpoint
balance_payload = {"timestamp": timestamp}
balance_json = json.dumps(balance_payload, separators=(',', ':'))
balance_sig = hmac.new(secret_bytes, balance_json.encode(), hashlib.sha256).hexdigest()

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': balance_sig
}

# Try both paths
balance_urls = [
    "https://apigw.coindcx.com/exchange/v1/users/balances",  # Correct path
    "https://api.coindcx.com/exchange/v1/users/balances"     # Alternative
]

balance_data = None
for url in balance_urls:
    try:
        response = requests.post(url, data=balance_json, headers=headers, timeout=5)
        print(f"Trying: {url.split('/')[-1]} → Status {response.status_code}")
        
        if response.status_code == 200:
            balance_data = response.json()
            print(f"✅ Balance retrieved!")
            
            # Show balances
            if isinstance(balance_data, list):
                inr_found = False
                for bal in balance_data:
                    if bal.get('currency') == 'INR' or bal.get('asset') == 'INR':
                        inr_found = True
                        balance = float(bal.get('balance', bal.get('free', 0)))
                        print(f"   ✅ INR Balance: ₹{balance:,.2f}")
                        break
                if not inr_found:
                    print(f"   Available assets: {[b.get('currency', b.get('asset')) for b in balance_data[:5]]}")
            break
    except Exception as e:
        print(f"   Error: {str(e)[:50]}")
        continue

if not balance_data:
    print("❌ Could not retrieve balance")

print()

# Now try order
print("Step 2: Place Test Order (XRPINR)")
print("-" * 80)

# Fresh timestamp for order
timestamp = int(time.time() * 1000)

order_body = {
    "orders": [
        {
            "side": "buy",
            "order_type": "limit_order",
            "market": "XRPINR",
            "price_per_unit": 50.0,
            "total_quantity": 200.0,  # ₹10,000
            "timestamp": timestamp,
            "ecode": "I",
            "client_order_id": f"test_{timestamp}"
        }
    ]
}

order_json = json.dumps(order_body, separators=(',', ':'))
order_sig = hmac.new(secret_bytes, order_json.encode(), hashlib.sha256).hexdigest()

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': order_sig
}

print(f"Payload: {order_json[:100]}...")
print(f"Signature: {order_sig[:20]}...")
print()

order_url = "https://apigw.coindcx.com/exchange/v1/orders/create_multiple"
response = requests.post(order_url, data=order_json, headers=headers, timeout=10)

print(f"Status: {response.status_code}")
print(f"Response:")
try:
    print(json.dumps(response.json(), indent=2))
except:
    print(response.text)

print()
print("=" * 80)

# Check result
if response.status_code == 200:
    resp = response.json()
    if 'orders' in resp:
        order = resp['orders'][0]
        if order.get('code') == 200:
            print("🎉 ORDER ACCEPTED!")
        else:
            print(f"Order status: {order.get('message')}")
elif response.status_code == 201:
    print("✅ ORDER CREATED (201)")
else:
    resp = response.json()
    msg = resp.get('message', str(resp))
    if 'Insufficient' in str(msg):
        print("⚠️  Still insufficient balance?")
    elif 'Invalid credentials' in str(msg):
        print("❌ Auth issue - check API key/secret")
    else:
        print(f"Status: {msg}")
