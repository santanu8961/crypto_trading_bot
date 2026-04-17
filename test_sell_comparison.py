import hmac
import hashlib
import json
import time
import requests

key = "cd1a946fea75a8a27376511816f33eddbb32f82db5c96c3d"
secret = "0d70ce433c21474fc30bd4731f36ee1b2b29461ef24dd913264a1313a5ebf47e"

secret_bytes = bytes(secret, encoding='utf-8')
timestamp = int(round(time.time() * 1000))

print("=" * 70)
print("TEST: SELL order on create_multiple endpoint (for comparison)")
print("=" * 70)

body = {
  "orders": [
    {
      "side": "sell",
      "order_type": "limit_order",
      "market": "XRPINR",
      "price_per_unit": 100.0,
      "total_quantity": 1.0,
      "timestamp": timestamp,
      "ecode": "I",
      "client_order_id": "test_sell_xrp_1"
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
