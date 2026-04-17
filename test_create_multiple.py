"""
Key finding: SELL orders pass validation ("Insufficient funds"), 
but ALL BUY orders return "Invalid request".

Test: create_multiple endpoint (designed for INR markets with ecode).
Also test buy with very small amounts near min_notional.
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
BASE = "https://api.coindcx.com"

def make_request(url, body):
    json_body = json.dumps(body, separators=(',', ':'))
    sig = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    headers = {
        'Content-Type': 'application/json',
        'X-AUTH-APIKEY': key,
        'X-AUTH-SIGNATURE': sig
    }
    resp = requests.post(url, data=json_body, headers=headers)
    return resp, json_body

# === Test 1: create_multiple for INR market (with ecode=I) ===
print("=== Test 1: create_multiple with ecode='I' (BUY) ===")
ts = int(round(time.time() * 1000))
body = {
    "orders": [{
        "side": "buy",
        "order_type": "limit_order",
        "market": "XRPINR",
        "price_per_unit": 124.0,
        "total_quantity": 10,
        "ecode": "I",
        "timestamp": ts
    }]
}
resp, payload = make_request(f"{BASE}/exchange/v1/orders/create_multiple", body)
print(f"  [{resp.status_code}] {resp.text[:300]}")
print(f"  Payload: {payload}")

# === Test 2: create_multiple for SELL (no XRP, expect Insufficient funds) ===
print("\n=== Test 2: create_multiple with ecode='I' (SELL) ===")
ts = int(round(time.time() * 1000))
body2 = {
    "orders": [{
        "side": "sell",
        "order_type": "limit_order",
        "market": "XRPINR",
        "price_per_unit": 140.0,
        "total_quantity": 10,
        "ecode": "I",
        "timestamp": ts
    }]
}
resp2, payload2 = make_request(f"{BASE}/exchange/v1/orders/create_multiple", body2)
print(f"  [{resp2.status_code}] {resp2.text[:300]}")

# === Test 3: Single create — SELL order (should show Insufficient funds = payload OK) ===
print("\n=== Test 3: Single create SELL (payload validation) ===")
ts = int(round(time.time() * 1000))
body3 = {
    "side": "sell",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": 140.0,
    "total_quantity": 10,
    "timestamp": ts
}
resp3, payload3 = make_request(f"{BASE}/exchange/v1/orders/create", body3)
print(f"  [{resp3.status_code}] {resp3.text[:300]}")

# === Test 4: Single create — BUY with ecode (try adding it) ===
print("\n=== Test 4: Single create BUY with ecode='I' ===")
ts = int(round(time.time() * 1000))
body4 = {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": 124.0,
    "total_quantity": 10,
    "ecode": "I",
    "timestamp": ts
}
resp4, payload4 = make_request(f"{BASE}/exchange/v1/orders/create", body4)
print(f"  [{resp4.status_code}] {resp4.text[:300]}")

# === Test 5: Really small buy — INR 100 worth (right at min_notional) ===
print("\n=== Test 5: Min notional BUY (100 INR worth) ===")
ts = int(round(time.time() * 1000))
body5 = {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": 124.0,
    "total_quantity": 1,
    "timestamp": ts
}
resp5, payload5 = make_request(f"{BASE}/exchange/v1/orders/create", body5)
print(f"  [{resp5.status_code}] {resp5.text[:300]}")

# === Test 6: BUY USDTINR via create_multiple ===
print("\n=== Test 6: create_multiple USDTINR BUY ===")
ts = int(round(time.time() * 1000))
body6 = {
    "orders": [{
        "side": "buy",
        "order_type": "limit_order",
        "market": "USDTINR",
        "price_per_unit": 90.0,
        "total_quantity": 2.0,
        "ecode": "I",
        "timestamp": ts
    }]
}
resp6, payload6 = make_request(f"{BASE}/exchange/v1/orders/create_multiple", body6)
print(f"  [{resp6.status_code}] {resp6.text[:300]}")

# === Test 7: Check balances for context ===
print("\n=== BALANCES ===")
ts = int(round(time.time() * 1000))
body7 = {"timestamp": ts}
resp7, _ = make_request(f"{BASE}/exchange/v1/users/balances", body7)
balances = resp7.json()
for b in balances:
    if float(b.get('balance', 0)) > 0 or b.get('currency') in ['INR', 'XRP', 'USDT', 'BTC']:
        print(f"  {b['currency']}: balance={b.get('balance')} locked={b.get('locked_balance', 'N/A')}")
