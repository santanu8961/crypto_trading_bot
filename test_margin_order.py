#!/usr/bin/env python3
"""
Test margin order creation endpoint
"""
import hmac
import hashlib
import json
import time
import requests

key = "cd1a946fea75a8a27376511816f33eddbb32f82db5c96c3d"
secret = "0d70ce433c21474fc30bd4731f36ee1b2b29461ef24dd913264a1313a5ebf47e"

secret_bytes = bytes(secret, encoding='utf-8')
timestamp = int(round(time.time() * 1000))

# Margin order endpoint
body = {
  "side": "buy",
  "order_type": "limit_order",
  "market": "XRPBTC",
  "price": 0.00002,
  "quantity": 1,
  "ecode": "B",
  "leverage": 1.0,
  "timestamp": timestamp
}

json_body = json.dumps(body, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()

url = "https://api.coindcx.com/exchange/v1/margin/create"

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature
}

print("=" * 60)
print("TEST: Margin Order Endpoint")
print("=" * 60)
print(f"URL: {url}")
print(f"Body: {json_body}")
print()

response = requests.post(url, data=json_body, headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
