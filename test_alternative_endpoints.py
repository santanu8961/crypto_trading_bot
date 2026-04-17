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

# Test with create_multiple endpoint (requires ecode parameter for INR)
body = {
  "orders": [
    {
      "side": "buy",
      "order_type": "limit_order",
      "market": "BTCINR",
      "price_per_unit": 3800000,
      "total_quantity": 0.00001,
      "timestamp": timestamp,
      "ecode": "I",  # INR exchange code
      "client_order_id": "test_multi_1"
    }
  ]
}

json_body = json.dumps(body, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()

url = "https://apigw.coindcx.com/exchange/v1/orders/create_multiple"

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature
}

print("Testing create_multiple endpoint...")
print(f"URL: {url}")
print(f"Payload: {json_body}")
print(f"Signature: {signature}")
print()

response = requests.post(url, data=json_body, headers=headers)
print("Status Code:", response.status_code)
print("Response Body:", response.json())
