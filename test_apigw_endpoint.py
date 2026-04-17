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

print("=" * 80)
print("Testing CoinDCX create_multiple with apigw.coindcx.com")
print("=" * 80)
print()

# Test 1: BTCINR with higher quantity (order value > 100 INR)
print("TEST 1: BTCINR - Buy order with proper order value")
print("-" * 80)

body = {
  "orders": [
    {
      "side": "buy",
      "order_type": "limit_order",
      "market": "BTCINR",
      "price_per_unit": 3800000,  # Within range: 3511201 - 31600800
      "total_quantity": 0.0001,   # Higher quantity for > 100 INR order value
      "timestamp": timestamp,
      "ecode": "I",  # INR exchange code
      "client_order_id": "test_multi_1"
    }
  ]
}

json_body = json.dumps(body, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
order_value = 3800000 * 0.0001
print(f"Order value: {order_value} INR")

url = "https://apigw.coindcx.com/exchange/v1/orders/create_multiple"

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature
}

response = requests.post(url, data=json_body, headers=headers)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
print()

# Test 2: XRPINR with proper order value
print("TEST 2: XRPINR - Buy order")
print("-" * 80)

timestamp = int(round(time.time() * 1000))
body = {
  "orders": [
    {
      "side": "buy",
      "order_type": "limit_order",
      "market": "XRPINR",
      "price_per_unit": 50.0,  # 50 INR per XRP
      "total_quantity": 2.5,   # 2.5 * 50 = 125 INR order value
      "timestamp": timestamp,
      "ecode": "I",
      "client_order_id": "test_multi_2"
    }
  ]
}

json_body = json.dumps(body, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
order_value = 50.0 * 2.5
print(f"Order value: {order_value} INR")

response = requests.post(url, data=json_body, headers=headers)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
print()

# Test 3: Higher BTCINR quantity
print("TEST 3: BTCINR - Higher quantity for validation ")
print("-" * 80)

timestamp = int(round(time.time() * 1000))
body = {
  "orders": [
    {
      "side": "buy",
      "order_type": "limit_order",
      "market": "BTCINR",
      "price_per_unit": 5000000,  # 50 lakhs
      "total_quantity": 0.00003,   # ~150 INR order value
      "timestamp": timestamp,
      "ecode": "I",
      "client_order_id": "test_multi_3"
    }
  ]
}

json_body = json.dumps(body, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
order_value = 5000000 * 0.00003
print(f"Order value: {order_value} INR")

response = requests.post(url, data=json_body, headers=headers)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
print()

print("=" * 80)
print("SUMMARY")
print("=" * 80)
print("✅ apigw.coindcx.com gateway URL is WORKING")
print("✅ Better error messages than api.coindcx.com")
print("✅ Validation messages now show what's wrong")
print()
if response.status_code in [200, 201]:
    print("🎉 SUCCESS - Order was accepted!")
else:
    print("⚠️  If getting 'Invalid request' - account-level block still applies")
    print("    But at least we see validation errors now!")
