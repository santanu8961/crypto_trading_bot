"""
Comprehensive CoinDCX order type test.
Tests ALL documented order creation APIs:
1. Spot: POST /exchange/v1/orders/create
2. Spot + ecode (undocumented but maybe required for INR)
3. Margin: POST /exchange/v1/margin/create (with leverage=1 for spot-equivalent)
4. create_multiple: POST /exchange/v1/orders/create_multiple (with ecode=I)

Goal: Determine which order type works for BUY on INR pairs.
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

def signed_post(url, body, label=""):
    """Make a signed POST request and display results."""
    ts = int(round(time.time() * 1000))
    body["timestamp"] = ts
    json_body = json.dumps(body, separators=(',', ':'))
    sig = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    headers = {
        'Content-Type': 'application/json',
        'X-AUTH-APIKEY': key,
        'X-AUTH-SIGNATURE': sig
    }
    resp = requests.post(url, data=json_body, headers=headers, timeout=10)
    status = "OK" if resp.status_code == 200 else "FAIL"
    print(f"  [{resp.status_code}] {status} | {label}")
    print(f"    Payload: {json_body}")
    try:
        print(f"    Response: {json.dumps(resp.json(), indent=2)[:500]}")
    except Exception:
        print(f"    Response: {resp.text[:500]}")
    print()
    return resp

# ═══════════════════════════════════════════
# STEP 0: Fetch live market data
# ═══════════════════════════════════════════
print("=" * 70)
print("STEP 0: Fetching market data")
print("=" * 70)

ticker = requests.get("https://public.coindcx.com/exchange/ticker").json()
details = requests.get(f"{BASE}/exchange/v1/markets_details").json()

# Use XRPINR as our primary test pair (cheapest, most liquid)
pair = "XRPINR"
t = next((x for x in ticker if x.get('market') == pair), None)
d = next((x for x in details if x.get('coindcx_name') == pair), None)
price = float(t['last_price']) if t else 0
print(f"  {pair}: last_price={price}")
if d:
    print(f"  Market details: min_qty={d.get('min_quantity')}, min_notional={d.get('min_notional')}, "
          f"step={d.get('step')}, target_prec={d.get('target_currency_precision')}, "
          f"base_prec={d.get('base_currency_precision')}, ecode={d.get('ecode')}, pair={d.get('pair')}")
    print(f"  Order types: {d.get('order_types')}")
    print(f"  Status: {d.get('status')}")
    print(f"  Max leverage: {d.get('max_leverage')}")
    print(f"  Max leverage short: {d.get('max_leverage_short')}")

# Also get DOGEINR for variety
pair2 = "DOGEINR"
t2 = next((x for x in ticker if x.get('market') == pair2), None)
d2 = next((x for x in details if x.get('coindcx_name') == pair2), None)
price2 = float(t2['last_price']) if t2 else 0
print(f"\n  {pair2}: last_price={price2}")
if d2:
    print(f"  Market details: min_qty={d2.get('min_quantity')}, min_notional={d2.get('min_notional')}, "
          f"ecode={d2.get('ecode')}, pair={d2.get('pair')}")

# Calculate proper BUY parameters
buy_price = round(price * 0.97, 4)  # 3% below market for limit
buy_qty = 10  # 10 XRP ≈ ~1300 INR, well above min_notional
notional = buy_qty * buy_price
print(f"\n  Planned order: {pair} BUY qty={buy_qty} x price={buy_price} = ₹{notional:.2f}")

# ═══════════════════════════════════════════
# TEST 1: Standard Spot BUY (current approach)
# ═══════════════════════════════════════════
print("\n" + "=" * 70)
print("TEST 1: Standard Spot Order - POST /exchange/v1/orders/create")
print("=" * 70)

signed_post(f"{BASE}/exchange/v1/orders/create", {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": buy_price,
    "total_quantity": buy_qty,
}, "Spot BUY limit - standard (no ecode)")

# ═══════════════════════════════════════════
# TEST 2: Spot BUY with ecode="I" added
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 2: Spot Order + ecode='I' (not in docs but testing)")
print("=" * 70)

signed_post(f"{BASE}/exchange/v1/orders/create", {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": buy_price,
    "total_quantity": buy_qty,
    "ecode": "I",
}, "Spot BUY limit - with ecode=I")

# ═══════════════════════════════════════════
# TEST 3: Spot BUY with integer price and qty
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 3: Spot Order with integer values")
print("=" * 70)

signed_post(f"{BASE}/exchange/v1/orders/create", {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": int(buy_price),
    "total_quantity": int(buy_qty),
}, "Spot BUY limit - int price & qty")

# ═══════════════════════════════════════════
# TEST 4: Margin BUY (leverage=1 for spot-equivalent)
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 4: Margin Order - POST /exchange/v1/margin/create")
print("  (Different params: 'quantity' not 'total_quantity', 'price' not 'price_per_unit')")
print("=" * 70)

signed_post(f"{BASE}/exchange/v1/margin/create", {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price": buy_price,
    "quantity": buy_qty,
    "ecode": "I",
    "leverage": 1,
}, "Margin BUY limit - ecode=I leverage=1")

# ═══════════════════════════════════════════
# TEST 5: Margin MARKET BUY  
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 5: Margin MARKET Order (no price param needed)")
print("=" * 70)

signed_post(f"{BASE}/exchange/v1/margin/create", {
    "side": "buy",
    "order_type": "market_order",
    "market": "XRPINR",
    "quantity": buy_qty,
    "ecode": "I",
    "leverage": 1,
}, "Margin MARKET BUY - ecode=I leverage=1")

# ═══════════════════════════════════════════
# TEST 6: create_multiple with single order
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 6: Create Multiple (single order) - POST /exchange/v1/orders/create_multiple")
print("=" * 70)

ts6 = int(round(time.time() * 1000))
body6 = {
    "orders": [{
        "side": "buy",
        "order_type": "limit_order",
        "market": "XRPINR",
        "price_per_unit": buy_price,
        "total_quantity": buy_qty,
        "ecode": "I",
        "timestamp": ts6,
    }]
}
# We need to sign the outer body with its own timestamp
signed_post(f"{BASE}/exchange/v1/orders/create_multiple", body6,
            "create_multiple BUY - ecode=I")

# ═══════════════════════════════════════════
# TEST 7: Spot SELL (control — should say "Insufficient funds")
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 7: Control - Spot SELL (expect 'Insufficient funds')")
print("=" * 70)

sell_price = round(price * 1.03, 4)
signed_post(f"{BASE}/exchange/v1/orders/create", {
    "side": "sell",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": sell_price,
    "total_quantity": buy_qty,
}, "Spot SELL limit - control test")

# ═══════════════════════════════════════════
# TEST 8: Spot BUY with DOGEINR (different pair)
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 8: Spot BUY on DOGEINR (different pair)")
print("=" * 70)

if price2 > 0:
    doge_price = round(price2 * 0.97, 4)
    # Ensure notional >= 100 INR
    doge_qty = max(50, int(110 / doge_price))
    signed_post(f"{BASE}/exchange/v1/orders/create", {
        "side": "buy",
        "order_type": "limit_order",
        "market": "DOGEINR",
        "price_per_unit": doge_price,
        "total_quantity": doge_qty,
    }, f"DOGEINR BUY limit qty={doge_qty} price={doge_price}")

# ═══════════════════════════════════════════
# TEST 9: Spot MARKET BUY (no price_per_unit)
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 9: Spot MARKET BUY (no price_per_unit)")
print("=" * 70)

signed_post(f"{BASE}/exchange/v1/orders/create", {
    "side": "buy",
    "order_type": "market_order",
    "market": "XRPINR",
    "total_quantity": buy_qty,
}, "Spot MARKET BUY - no price param")

# ═══════════════════════════════════════════
# TEST 10: Minimal payload (only required fields per docs)
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 10: Absolute minimum payload (docs required fields only)")
print("=" * 70)

signed_post(f"{BASE}/exchange/v1/orders/create", {
    "market": "XRPINR",
    "total_quantity": 10,
    "side": "buy",
    "order_type": "limit_order",
    "price_per_unit": buy_price,
}, "Minimal BUY limit - only required fields")

# ═══════════════════════════════════════════
# TEST 11: Exact same payload as CoinDCX Authentication docs example
# (adapted for INR pair)
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 11: Exact docs Authentication sample format (adapted for XRPINR)")
print("=" * 70)

timeStamp = int(round(time.time() * 1000))
body11 = {
    "side": "buy",
    "order_type": "limit_order",
    "market": "XRPINR",
    "price_per_unit": buy_price,
    "total_quantity": 10,
    "timestamp": timeStamp
}
json_body11 = json.dumps(body11, separators=(',', ':'))
signature11 = hmac.new(secret_bytes, json_body11.encode(), hashlib.sha256).hexdigest()
headers11 = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature11
}
resp11 = requests.post(f"{BASE}/exchange/v1/orders/create", data=json_body11, headers=headers11)
print(f"  [{resp11.status_code}] Exact docs format BUY")
print(f"    Payload: {json_body11}")
try:
    print(f"    Response: {json.dumps(resp11.json(), indent=2)[:500]}")
except Exception:
    print(f"    Response: {resp11.text[:500]}")

# ═══════════════════════════════════════════
# TEST 12: Check user info and permissions
# ═══════════════════════════════════════════
print("\n" + "=" * 70)
print("TEST 12: User Info & Account Details")
print("=" * 70)

resp12 = signed_post(f"{BASE}/exchange/v1/users/info", {}, "User info")

# ═══════════════════════════════════════════
# TEST 13: Check trade history (to see past successful BUY format)
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 13: Trade History (to see past successful order format)")
print("=" * 70)

signed_post(f"{BASE}/exchange/v1/orders/trade_history", {}, "Trade history - all")

# Also try with from_id to get more
signed_post(f"{BASE}/exchange/v1/orders/trade_history", {
    "from_id": 0,
    "limit": 50,
}, "Trade history - from_id=0 limit=50")

# ═══════════════════════════════════════════
# TEST 14: Active orders count (to check if we have hidden orders)
# ═══════════════════════════════════════════
print("=" * 70)
print("TEST 14: Active Orders Count")
print("=" * 70)

signed_post(f"{BASE}/exchange/v1/orders/active_orders_count", {
    "side": "buy",
    "market": "XRPINR",
}, "Active BUY orders count")

signed_post(f"{BASE}/exchange/v1/orders/active_orders_count", {
    "side": "sell",
    "market": "XRPINR",
}, "Active SELL orders count")

print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
print("""
If all BUY tests return "Invalid request" but SELL says "Insufficient funds":
→ This proves the payload format is correct
→ The issue is account-level: KYC, compliance hold, or BUY restriction

Actions needed on CoinDCX platform:
1. Check KYC status at https://coindcx.com/profile
2. Check if trading is enabled at https://coindcx.com/api-dashboard
3. Check for any compliance notifications
4. Contact CoinDCX support about API BUY permissions
""")
