import hmac
import hashlib
import json
import time
import requests

# API credentials
key = "cd1a946fea75a8a27376511816f33eddbb32f82db5c96c3d"
secret = "0d70ce433c21474fc30bd4731f36ee1b2b29461ef24dd913264a1313a5ebf47e"

secret_bytes = bytes(secret, encoding='utf-8')
timestamp = int(round(time.time() * 1000))

print("=" * 70)
print("TEST 1: create_multiple with VALID BTCINR price (within market range)")
print("=" * 70)

body = {
  "orders": [
    {
      "side": "buy",
      "order_type": "limit_order",
      "market": "BTCINR",
      "price_per_unit": 3511201.0,  # At minimum valid range per error
      "total_quantity": 0.001,       # Increased slightly
      "timestamp": timestamp,
      "ecode": "I",
      "client_order_id": "test_multi_valid_1"
    }
  ]
}

json_body = json.dumps(body, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()

url = "https://api.coindcx.com/exchange/v1/orders/create_multiple"
headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature
}

response = requests.post(url, data=json_body, headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
print()

print("=" * 70)
print("TEST 2: create_multiple with XRPINR (smaller amount)")
print("=" * 70)

body2 = {
  "orders": [
    {
      "side": "buy",
      "order_type": "limit_order",
      "market": "XRPINR",
      "price_per_unit": 100.0,
      "total_quantity": 1.0,        # Minimum valid quantity
      "timestamp": timestamp,
      "ecode": "I",
      "client_order_id": "test_xrp_1"
    }
  ]
}

json_body2 = json.dumps(body2, separators=(',', ':'))
signature2 = hmac.new(secret_bytes, json_body2.encode(), hashlib.sha256).hexdigest()

response2 = requests.post(url, data=json_body2, headers={
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature2
})
print(f"Status: {response2.status_code}")
print(f"Response: {response2.json()}")
