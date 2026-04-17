#!/usr/bin/env python3
"""
Test order creation with corrected parameters
"""

import os
import json
import hmac
import hashlib
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

env_file = Path(".env")
load_dotenv(env_file)

api_key = os.getenv("COINDCX_API_KEY", "").strip()
api_secret = os.getenv("COINDCX_API_SECRET", "").strip()

if not api_key or not api_secret:
    print("ERROR: No credentials")
    exit(1)

# Test with proper minimum quantity (0.00001 BTC = ~₹150)
market = "BTCINR"
side = "buy"
price = 7043675  # Approximate BTC price in INR
quantity = 0.00001  # Minimum 0.00001 BTC

print(f"\n{'='*70}")
print(f"Testing with corrected parameters")
print(f"  Market: {market}")
print(f"  Side: {side.upper()}")
print(f"  Price: ₹{price:,}")
print(f"  Quantity: {quantity} BTC")
print(f"  Total Value: ₹{price * quantity:,.2f}")
print(f"{'='*70}\n")

payload = {
    'side': side,
    'order_type': 'limit_order',
    'market': market,
    'price_per_unit': price,
    'total_quantity': quantity,
    'client_order_id': f"test-correct-{int(time.time())}",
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

print(f"Sending payload:")
print(f"  {json_body}\n")

try:
    response = requests.post(
        "https://api.coindcx.com/exchange/v1/orders/create",
        data=json_body,
        headers=headers,
        timeout=10
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ SUCCESS!")
        print(f"Order created: {json.dumps(result, indent=2)}")
    else:
        try:
            error = response.json()
            print(f"\nError details:")
            print(f"  Code: {error.get('code')}")
            print(f"  Message: {error.get('message')}")
        except:
            pass

except Exception as e:
    print(f"Exception: {e}")
