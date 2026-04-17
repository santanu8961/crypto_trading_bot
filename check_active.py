"""Check if there are active orders or other issues"""
import hmac, hashlib, json, time, requests, os
from dotenv import load_dotenv
load_dotenv(override=True)

key = os.getenv('COINDCX_API_KEY')
secret = os.getenv('COINDCX_API_SECRET')
secret_bytes = bytes(secret, encoding='utf-8')

# Check active orders
body = {'timestamp': int(time.time() * 1000)}
jb = json.dumps(body, separators=(',', ':'))
sig = hmac.new(secret_bytes, jb.encode(), hashlib.sha256).hexdigest()
headers = {'Content-Type': 'application/json', 'X-AUTH-APIKEY': key, 'X-AUTH-SIGNATURE': sig}

print("=== Checking Active Orders ===")
resp = requests.post('https://api.coindcx.com/exchange/v1/orders/active_orders', data=jb, headers=headers)
print(f"Status: {resp.status_code}")
print(f"Response: {resp.text[:500]}")

print("\n=== Trying BUY order directly ===")
ts = int(time.time() * 1000)
order_body = {
    "side": "buy",
    "order_type": "limit_order", 
    "market": "XRPINR",
    "price_per_unit": 128.0,
    "total_quantity": 30,
    "timestamp": ts
}
jb2 = json.dumps(order_body, separators=(',', ':'))
sig2 = hmac.new(secret_bytes, jb2.encode(), hashlib.sha256).hexdigest()
resp2 = requests.post('https://api.coindcx.com/exchange/v1/orders/create', data=jb2, headers=headers)
print(f"Status: {resp2.status_code}")
print(f"Response: {resp2.text}")
