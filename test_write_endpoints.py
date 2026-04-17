"""
Deep diagnostic: Test ALL write endpoints to determine if it's API key permissions.
If cancel_all also fails with 400, it's definitely a permissions issue.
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

def make_request(url, body):
    json_body = json.dumps(body, separators=(',', ':'))
    signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    headers = {
        'Content-Type': 'application/json',
        'X-AUTH-APIKEY': key,
        'X-AUTH-SIGNATURE': signature
    }
    resp = requests.post(url, data=json_body, headers=headers)
    return resp, json_body

BASE = "https://api.coindcx.com"

print("=" * 60)
print("CoinDCX Write Endpoint Diagnostic")
print("=" * 60)

# --- READ endpoints (should all work) ---
print("\n--- READ ENDPOINTS (expected: 200) ---")

# 1. Balances
ts = int(round(time.time() * 1000))
resp, payload = make_request(f"{BASE}/exchange/v1/users/balances", {"timestamp": ts})
print(f"[{resp.status_code}] /users/balances")

# 2. Active Orders (read)
ts = int(round(time.time() * 1000))
resp, payload = make_request(f"{BASE}/exchange/v1/orders/active_orders",
    {"market": "XRPINR", "timestamp": ts})
print(f"[{resp.status_code}] /orders/active_orders → {resp.text[:100]}")

# 3. Active Orders Count (read)
ts = int(round(time.time() * 1000))
resp, payload = make_request(f"{BASE}/exchange/v1/orders/active_orders_count",
    {"market": "XRPINR", "side": "buy", "timestamp": ts})
print(f"[{resp.status_code}] /orders/active_orders_count → {resp.text[:100]}")

# 4. Trade History (read)
ts = int(round(time.time() * 1000))
resp, payload = make_request(f"{BASE}/exchange/v1/orders/trade_history",
    {"market": "XRPINR", "timestamp": ts})
print(f"[{resp.status_code}] /orders/trade_history → {resp.text[:80]}")

# --- WRITE endpoints (the real test) ---
print("\n--- WRITE ENDPOINTS (are these blocked?) ---")

# 5. Cancel All (SAFE: won't do anything if no open orders)
ts = int(round(time.time() * 1000))
resp, payload = make_request(f"{BASE}/exchange/v1/orders/cancel_all",
    {"market": "XRPINR", "timestamp": ts})
print(f"[{resp.status_code}] /orders/cancel_all → {resp.text[:200]}")

# 6. Cancel a non-existent order (tests write permission, expected 400 with "order not found" or similar)
ts = int(round(time.time() * 1000))
resp, payload = make_request(f"{BASE}/exchange/v1/orders/cancel",
    {"id": "00000000-0000-0000-0000-000000000000", "timestamp": ts})
print(f"[{resp.status_code}] /orders/cancel (fake ID) → {resp.text[:200]}")

# 7. Order Status (read, but tests order-related endpoint)
ts = int(round(time.time() * 1000))
resp, payload = make_request(f"{BASE}/exchange/v1/orders/status",
    {"id": "00000000-0000-0000-0000-000000000000", "timestamp": ts})
print(f"[{resp.status_code}] /orders/status (fake ID) → {resp.text[:200]}")

# 8. Create Order (the failing one)
ts = int(round(time.time() * 1000))
body_create = {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": 100.0,
    "total_quantity": 2,
    "timestamp": ts
}
resp, payload = make_request(f"{BASE}/exchange/v1/orders/create", body_create)
print(f"[{resp.status_code}] /orders/create → {resp.text[:200]}")
print(f"  Payload sent: {payload}")

# 9. Create Market Order
ts = int(round(time.time() * 1000))
body_market = {
    "side": "buy",
    "order_type": "market_order",
    "market": "XRPINR",
    "total_quantity": 1,
    "timestamp": ts
}
resp, payload = make_request(f"{BASE}/exchange/v1/orders/create", body_market)
print(f"[{resp.status_code}] /orders/create (market) → {resp.text[:200]}")
print(f"  Payload sent: {payload}")

# 10. Print full response headers from the create call (might have clues)
print(f"\n--- LAST CREATE RESPONSE HEADERS ---")
for k, v in resp.headers.items():
    print(f"  {k}: {v}")

# 11. Check API key info if available
print(f"\n--- API KEY INFO ---")
ts = int(round(time.time() * 1000))
resp_info, _ = make_request(f"{BASE}/exchange/v1/users/info", {"timestamp": ts})
print(f"[{resp_info.status_code}] /users/info → {resp_info.text[:300]}")

print("\n" + "=" * 60)
print("DIAGNOSIS:")
print("If ALL write endpoints return 400 but read endpoints return 200,")
print("your API key lacks TRADE permission. Go to CoinDCX dashboard:")
print("Profile → API Keys → Edit/Create new key → Enable 'Trade'")
print("=" * 60)
