import hmac, hashlib, json, time, requests, os
from dotenv import load_dotenv
import sys
load_dotenv(override=True)

key = os.getenv('COINDCX_API_KEY')
secret = os.getenv('COINDCX_API_SECRET')

if not key or not secret:
    print("Error: API key/secret not loaded from .env")
    sys.exit(1)

secret_bytes = bytes(secret, encoding='utf-8')

body = {'timestamp': int(time.time() * 1000)}
jb = json.dumps(body, separators=(',', ':'))
sig = hmac.new(secret_bytes, jb.encode(), hashlib.sha256).hexdigest()
headers = {'Content-Type': 'application/json', 'X-AUTH-APIKEY': key, 'X-AUTH-SIGNATURE': sig}

print("=== Current Holdings ===")
resp = requests.post('https://api.coindcx.com/exchange/v1/users/balances', data=jb, headers=headers)
balances = resp.json()
for b in balances:
    bal = float(b.get('balance', 0))
    if bal > 0.00001:
        print(f"  {b.get('currency', '?'):8s}: {bal:20.10f}")

print("\n=== Latest Trades ===")
body2 = {'from_id': 0, 'limit': 10, 'timestamp': int(time.time() * 1000)}
jb2 = json.dumps(body2, separators=(',', ':'))
sig2 = hmac.new(secret_bytes, jb2.encode(), hashlib.sha256).hexdigest()
resp2 = requests.post('https://api.coindcx.com/exchange/v1/orders/trade_history', data=jb2, headers=headers)
trades = resp2.json()

for t in trades[:5]:
    ts_ms = t.get('timestamp', 0)
    ts = ts_ms / 1000 if ts_ms > 1e9 else ts_ms
    dt = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ts))
    print(f"  {dt} | {t.get('side'):4s} | {t.get('symbol'):10s} | qty={float(t.get('quantity', 0)):12.4f} @ {float(t.get('price', 0)):12.2f}")

xrp_trades = [t for t in trades if 'XRP' in t.get('symbol', '')]
print(f"\n✓ XRP trades in history: {len(xrp_trades)}")
