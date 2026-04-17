"""
Deep dive: orders/create returns 400 but cancel_all returns 200.
API key has trade permission. Something specific to the create payload.
Test: different markets, numeric formats, field variations.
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

def create_order(body, label=""):
    ts = int(round(time.time() * 1000))
    body["timestamp"] = ts
    json_body = json.dumps(body, separators=(',', ':'))
    sig = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    headers = {
        'Content-Type': 'application/json',
        'X-AUTH-APIKEY': key,
        'X-AUTH-SIGNATURE': sig
    }
    resp = requests.post(f"{BASE}/exchange/v1/orders/create", data=json_body, headers=headers)
    print(f"  [{resp.status_code}] {label}")
    print(f"    Payload: {json_body}")
    print(f"    Response: {resp.text[:200]}")
    return resp

# --- First, check trade history for the market format they used before ---
print("=== TRADE HISTORY (previous successful orders) ===")
ts = int(round(time.time() * 1000))
body_th = {"timestamp": ts}
jb = json.dumps(body_th, separators=(',', ':'))
sig = hmac.new(secret_bytes, jb.encode(), hashlib.sha256).hexdigest()
headers = {'Content-Type': 'application/json', 'X-AUTH-APIKEY': key, 'X-AUTH-SIGNATURE': sig}
resp = requests.post(f"{BASE}/exchange/v1/orders/trade_history", data=jb, headers=headers)
trades = resp.json()
if trades:
    for t in trades[:3]:
        print(f"  Market: {t.get('market')} | Side: {t.get('side')} | Price: {t.get('price_per_unit')} | Qty: {t.get('total_quantity')} | Status: {t.get('status', 'N/A')}")

# --- Get current ticker for price reference ---
print("\n=== CURRENT PRICES ===")
ticker = requests.get("https://public.coindcx.com/exchange/ticker").json()
for pair in ['XRPINR', 'BTCINR', 'ETHINR', 'USDTINR']:
    t = next((x for x in ticker if x.get('market') == pair), None)
    if t:
        print(f"  {pair}: last={t.get('last_price')} bid={t.get('bid')} ask={t.get('ask')}")

# --- Test different markets ---
print("\n=== TEST DIFFERENT MARKETS ===")

# 1. XRPINR limit (original test)
create_order({
    "side": "buy", "order_type": "limit_order",
    "market": "XRPINR", "price_per_unit": 100.0, "total_quantity": 2
}, "XRPINR limit buy qty=2 price=100.0")

# 2. BTCINR limit
create_order({
    "side": "buy", "order_type": "limit_order",
    "market": "BTCINR", "price_per_unit": 5000000.0, "total_quantity": 0.00001
}, "BTCINR limit buy qty=0.00001 price=5000000")

# 3. ETHINR limit
create_order({
    "side": "buy", "order_type": "limit_order",
    "market": "ETHINR", "price_per_unit": 100000.0, "total_quantity": 0.001
}, "ETHINR limit buy qty=0.001 price=100000")

# 4. USDTINR limit (commonly traded)
create_order({
    "side": "buy", "order_type": "limit_order",
    "market": "USDTINR", "price_per_unit": 80.0, "total_quantity": 2.0
}, "USDTINR limit buy qty=2.0 price=80.0")

# --- Test numeric format variations ---
print("\n=== TEST NUMERIC FORMAT VARIATIONS ===")

# 5. Float qty (28.0 instead of 28)
create_order({
    "side": "buy", "order_type": "limit_order",
    "market": "XRPINR", "price_per_unit": 100.0, "total_quantity": 28.0
}, "XRPINR float qty=28.0")

# 6. With client_order_id (like docs example)
create_order({
    "side": "buy", "order_type": "limit_order",
    "market": "XRPINR", "price_per_unit": 100.0, "total_quantity": 28,
    "client_order_id": "test_2026_04_14"
}, "XRPINR with client_order_id")

# 7. Using pair format instead of coindcx_name
create_order({
    "side": "buy", "order_type": "limit_order",
    "market": "I-XRP_INR", "price_per_unit": 100.0, "total_quantity": 28
}, "Using pair format I-XRP_INR")

# 8. Market order (smallest possible)
create_order({
    "side": "buy", "order_type": "market_order",
    "market": "XRPINR", "total_quantity": 1
}, "XRPINR market order qty=1")

# 9. USDTINR market order (very common pair)
create_order({
    "side": "buy", "order_type": "market_order",
    "market": "USDTINR", "total_quantity": 1
}, "USDTINR market order qty=1")

# --- Check user account info for any restrictions ---
print("\n=== ACCOUNT INFO ===")
ts = int(round(time.time() * 1000))
body_info = {"timestamp": ts}
jb = json.dumps(body_info, separators=(',', ':'))
sig = hmac.new(secret_bytes, jb.encode(), hashlib.sha256).hexdigest()
headers = {'Content-Type': 'application/json', 'X-AUTH-APIKEY': key, 'X-AUTH-SIGNATURE': sig}
resp = requests.post(f"{BASE}/exchange/v1/users/info", data=jb, headers=headers)
print(f"  User info: {resp.text}")

# Also try account info with extended details
ts = int(round(time.time() * 1000))
body_info2 = {"timestamp": ts}
jb2 = json.dumps(body_info2, separators=(',', ':'))
sig2 = hmac.new(secret_bytes, jb2.encode(), hashlib.sha256).hexdigest()
headers2 = {'Content-Type': 'application/json', 'X-AUTH-APIKEY': key, 'X-AUTH-SIGNATURE': sig2}
# Try a few more user endpoints
for endpoint in ["/exchange/v1/users/kyc_status"]:
    resp2 = requests.post(f"{BASE}{endpoint}", data=jb2, headers=headers2)
    print(f"  [{resp2.status_code}] {endpoint} → {resp2.text[:200]}")
