"""
Minimal CoinDCX order test — exactly follows official docs pattern.
No custom encoder, no wrapper class. Pure raw API call.
"""
import hmac
import hashlib
import json
import time
import requests
from dotenv import load_dotenv
import os

load_dotenv()
key = os.getenv('COINDCX_API_KEY')
secret = os.getenv('COINDCX_API_SECRET')

secret_bytes = bytes(secret, encoding='utf-8')
timeStamp = int(round(time.time() * 1000))

# === Test 1: Exact CoinDCX docs pattern for XRPINR ===
print("=== Test 1: Raw order (CoinDCX docs pattern) ===")
body = {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": 131.5,
    "total_quantity": 28,
    "timestamp": timeStamp
}

json_body = json.dumps(body, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()

url = "https://api.coindcx.com/exchange/v1/orders/create"
headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature
}

print(f"Payload: {json_body}")
response = requests.post(url, data=json_body, headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

# === Test 2: With ecode parameter (for INR markets) ===
print("\n=== Test 2: With ecode='I' ===")
timeStamp2 = int(round(time.time() * 1000))
body2 = {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": 131.5,
    "total_quantity": 28,
    "ecode": "I",
    "timestamp": timeStamp2
}

json_body2 = json.dumps(body2, separators=(',', ':'))
signature2 = hmac.new(secret_bytes, json_body2.encode(), hashlib.sha256).hexdigest()
headers2 = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature2
}

print(f"Payload: {json_body2}")
response2 = requests.post(url, data=json_body2, headers=headers2)
print(f"Status: {response2.status_code}")
print(f"Response: {response2.text}")

# === Test 3: Without client_order_id, different pair ===
print("\n=== Test 3: Market order XRPINR (no price) ===")
timeStamp3 = int(round(time.time() * 1000))
body3 = {
    "side": "buy",
    "order_type": "market_order",
    "market": "XRPINR",
    "total_quantity": 28,
    "timestamp": timeStamp3
}

json_body3 = json.dumps(body3, separators=(',', ':'))
signature3 = hmac.new(secret_bytes, json_body3.encode(), hashlib.sha256).hexdigest()
headers3 = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature3
}

print(f"Payload: {json_body3}")
response3 = requests.post(url, data=json_body3, headers=headers3)
print(f"Status: {response3.status_code}")
print(f"Response: {response3.text}")

# === Test 4: Verify auth works (balance check) ===
print("\n=== Test 4: Auth verification (balances) ===")
timeStamp4 = int(round(time.time() * 1000))
body4 = {"timestamp": timeStamp4}
json_body4 = json.dumps(body4, separators=(',', ':'))
signature4 = hmac.new(secret_bytes, json_body4.encode(), hashlib.sha256).hexdigest()
headers4 = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature4
}
resp4 = requests.post("https://api.coindcx.com/exchange/v1/users/balances",
    data=json_body4, headers=headers4)
inr = [b for b in resp4.json() if b['currency'] == 'INR']
print(f"Status: {resp4.status_code} | INR: {inr[0]['balance'] if inr else 'N/A'}")

# === Test 5: Check if XRPINR market is active ===
print("\n=== Test 5: XRPINR market status ===")
details_resp = requests.get("https://api.coindcx.com/exchange/v1/markets_details")
markets = details_resp.json()
xrp = [m for m in markets if m.get('coindcx_name') == 'XRPINR']
if xrp:
    m = xrp[0]
    print(f"Status: {m.get('status')}")
    print(f"Order types: {m.get('order_types')}")
    print(f"Min qty: {m.get('min_quantity')}, Max qty: {m.get('max_quantity')}")
    print(f"Min price: {m.get('min_price')}, Max price: {m.get('max_price')}")
    print(f"Min notional: {m.get('min_notional')}")
    print(f"Pair: {m.get('pair')}")
    print(f"Ecode: {m.get('ecode')}")
    print(f"Target precision: {m.get('target_currency_precision')}")
    print(f"Base precision: {m.get('base_currency_precision')}")
    print(f"Step: {m.get('step')}")
else:
    print("XRPINR not found!")
