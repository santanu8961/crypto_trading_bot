#!/usr/bin/env python3
"""
Test actual order placement with apigw.coindcx.com
Now that we have ₹12,000 balance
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
print("CoinDCX API Test - First Real Order Attempt")
print("=" * 80)
print()

# First, check balance
print("Step 1: Check Updated Balance")
print("-" * 80)

timestamp = int(time.time() * 1000)
balance_payload = {"timestamp": timestamp}
balance_json = json.dumps(balance_payload, separators=(',', ':'))
balance_sig = hmac.new(secret_bytes, balance_json.encode(), hashlib.sha256).hexdigest()

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': balance_sig
}

balance_response = requests.post(
    "https://apigw.coindcx.com/exchange/v1/balances",
    data=balance_json,
    headers=headers
)

print(f"Status: {balance_response.status_code}")
if balance_response.status_code == 200:
    balances = balance_response.json()
    print(f"✅ Balance check successful")
    
    # Find INR balance
    for balance_data in balances:
        if balance_data.get('currency') == 'INR':
            inr_balance = float(balance_data.get('balance', 0))
            print(f"   INR Balance: ₹{inr_balance:,.2f}")
            break
else:
    print(f"❌ Balance check failed: {balance_response.text[:200]}")

print()

# Now try an actual order
print("Step 2: Place Test BUY Order (XRPINR)")
print("-" * 80)

timestamp = int(time.time() * 1000)

# XRPINR: ~50 INR per unit, we can buy 100-200 units = ₹5,000-₹10,000
# This is well within our ₹12,000 balance

order_body = {
    "orders": [
        {
            "side": "buy",
            "order_type": "limit_order",
            "market": "XRPINR",
            "price_per_unit": 50.0,
            "total_quantity": 200.0,  # 200 XRP * 50 = ₹10,000
            "timestamp": timestamp,
            "ecode": "I",
            "client_order_id": f"real_test_{timestamp}"
        }
    ]
}

order_json = json.dumps(order_body, separators=(',', ':'))
order_sig = hmac.new(secret_bytes, order_json.encode(), hashlib.sha256).hexdigest()

print(f"Order: BUY 200 XRP @ ₹50 = ₹10,000")
print(f"URL: https://apigw.coindcx.com/exchange/v1/orders/create_multiple")
print()

order_response = requests.post(
    "https://apigw.coindcx.com/exchange/v1/orders/create_multiple",
    data=order_json,
    headers=headers
)

print(f"Status Code: {order_response.status_code}")
print(f"Response:")
print(json.dumps(order_response.json(), indent=2))
print()

# Analyze result
print("=" * 80)
print("RESULT")
print("=" * 80)
print()

if order_response.status_code == 200:
    resp = order_response.json()
    if 'orders' in resp and len(resp['orders']) > 0:
        order_resp = resp['orders'][0]
        if order_resp.get('code') == 200 or 'success' in str(order_resp.get('status', '')).lower():
            print("🎉🎉🎉 SUCCESS! ORDER ACCEPTED! 🎉🎉🎉")
            print()
            print("Your first trade just went through!")
            print(f"Order ID: {order_resp.get('orderId', 'N/A')}")
            print(f"Status: {order_resp.get('status', 'N/A')}")
            print()
            print("Next steps:")
            print("  1. Check CoinDCX dashboard to see your order")
            print("  2. Update src/api_client.py to use apigw.coindcx.com")
            print("  3. Deploy your trading bot!")
            
elif order_response.status_code in [200, 201]:
    print("✅ Order accepted!")
    print("Check CoinDCX dashboard for order status")
    
else:
    resp = order_response.json()
    if 'orders' in resp and len(resp['orders']) > 0:
        message = resp['orders'][0].get('message', '')
        if 'Insufficient' in message:
            print("⚠️  Still insufficient balance")
            print("This shouldn't happen with ₹12,000")
            print("Try refreshing balance or contact support")
        elif 'Invalid' in message:
            print("❌ Still getting Invalid request")
            print("May need to check order format")
        else:
            print(f"⚠️  Got error: {message}")
    else:
        print(f"❌ Unexpected response: {order_response.text[:200]}")

print()
print("=" * 80)
