"""
Final diagnostic: Use correct quantities and prices close to market.
The API IS processing our requests (different errors for different params).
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
    print(f"    Response: {resp.text[:300]}")
    return resp

# Get current market prices
ticker = requests.get("https://public.coindcx.com/exchange/ticker").json()
prices = {}
for pair in ['XRPINR', 'BTCINR', 'ETHINR', 'USDTINR', 'SOLINR', 'DOGEINR']:
    t = next((x for x in ticker if x.get('market') == pair), None)
    if t:
        prices[pair] = float(t['last_price'])
        print(f"  {pair}: {prices[pair]}")

# Get market details for min quantities
details = requests.get(f"{BASE}/exchange/v1/markets_details").json()
print("\n=== MARKET DETAILS FOR KEY PAIRS ===")
for pair in ['XRPINR', 'BTCINR', 'ETHINR', 'USDTINR', 'SOLINR', 'DOGEINR']:
    m = next((x for x in details if x.get('coindcx_name') == pair), None)
    if m:
        print(f"  {pair}: min_qty={m.get('min_quantity')}, max_qty={m.get('max_quantity')}, "
              f"min_price={m.get('min_price')}, max_price={m.get('max_price')}, "
              f"min_notional={m.get('min_notional')}, step={m.get('step')}, "
              f"target_prec={m.get('target_currency_precision')}, base_prec={m.get('base_currency_precision')}")

print("\n=== LIMIT BUY ORDERS — price at bid (below market, safe) ===")

# XRPINR: bid price, qty well above minimum
if 'XRPINR' in prices:
    bid = round(prices['XRPINR'] * 0.95, 4)  # 5% below market
    create_order({
        "side": "buy", "order_type": "limit_order",
        "market": "XRPINR", "price_per_unit": bid, "total_quantity": 10
    }, f"XRPINR limit buy qty=10 price={bid}")

# BTCINR: avoid scientific notation by using proper qty
if 'BTCINR' in prices:
    bid = round(prices['BTCINR'] * 0.95, 0)
    create_order({
        "side": "buy", "order_type": "limit_order",
        "market": "BTCINR", "price_per_unit": bid, "total_quantity": 0.001
    }, f"BTCINR limit buy qty=0.001 price={bid}")

# USDTINR
if 'USDTINR' in prices:
    bid = round(prices['USDTINR'] * 0.95, 2)
    create_order({
        "side": "buy", "order_type": "limit_order",
        "market": "USDTINR", "price_per_unit": bid, "total_quantity": 10.0
    }, f"USDTINR limit buy qty=10 price={bid}")

# SOLINR
if 'SOLINR' in prices:
    bid = round(prices['SOLINR'] * 0.95, 2)
    create_order({
        "side": "buy", "order_type": "limit_order",
        "market": "SOLINR", "price_per_unit": bid, "total_quantity": 1.0
    }, f"SOLINR limit buy qty=1 price={bid}")

# DOGEINR
if 'DOGEINR' in prices:
    bid = round(prices['DOGEINR'] * 0.95, 4)
    create_order({
        "side": "buy", "order_type": "limit_order",
        "market": "DOGEINR", "price_per_unit": bid, "total_quantity": 50.0
    }, f"DOGEINR limit buy qty=50 price={bid}")

print("\n=== MARKET BUY ORDERS ===")

# XRPINR market order with proper qty
create_order({
    "side": "buy", "order_type": "market_order",
    "market": "XRPINR", "total_quantity": 10
}, "XRPINR market buy qty=10")

# USDTINR market order with higher qty
create_order({
    "side": "buy", "order_type": "market_order",
    "market": "USDTINR", "total_quantity": 10.0
}, "USDTINR market buy qty=10")

print("\n=== SELL LIMIT (won't execute — no holdings) ===")
if 'XRPINR' in prices:
    ask = round(prices['XRPINR'] * 1.05, 4)
    create_order({
        "side": "sell", "order_type": "limit_order",
        "market": "XRPINR", "price_per_unit": ask, "total_quantity": 10
    }, f"XRPINR limit sell qty=10 price={ask}")
