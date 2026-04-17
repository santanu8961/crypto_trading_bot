"""Final diagnostic: creative variations to pinpoint BUY restriction."""
import hmac, hashlib, json, time, requests, os
from dotenv import load_dotenv
load_dotenv()
key = os.getenv('COINDCX_API_KEY')
secret = os.getenv('COINDCX_API_SECRET')
secret_bytes = bytes(secret, encoding='utf-8')
BASE = 'https://api.coindcx.com'

def test_order(body, url, label):
    body['timestamp'] = int(round(time.time() * 1000))
    jb = json.dumps(body, separators=(',', ':'))
    sig = hmac.new(secret_bytes, jb.encode(), hashlib.sha256).hexdigest()
    headers = {'Content-Type': 'application/json', 'X-AUTH-APIKEY': key, 'X-AUTH-SIGNATURE': sig}
    resp = requests.post(url, data=jb, headers=headers, timeout=10)
    print(f'[{resp.status_code}] {label}')
    print(f'  Response: {resp.text[:300]}')
    print()

print('=== Test 1: LCXINR BUY (same pair as historical trade) ===')
test_order({
    'side': 'buy', 'order_type': 'limit_order',
    'market': 'LCXINR', 'price_per_unit': 5.0, 'total_quantity': 100
}, f'{BASE}/exchange/v1/orders/create', 'LCXINR limit BUY')

print('=== Test 2: STRING numeric values ===')
test_order({
    'side': 'buy', 'order_type': 'limit_order',
    'market': 'XRPINR', 'price_per_unit': '127.0000', 'total_quantity': '10.0000'
}, f'{BASE}/exchange/v1/orders/create', 'XRPINR string values')

print('=== Test 3: Larger notional (100 XRP ~= 12700 INR) ===')
test_order({
    'side': 'buy', 'order_type': 'limit_order',
    'market': 'XRPINR', 'price_per_unit': 127.0, 'total_quantity': 100
}, f'{BASE}/exchange/v1/orders/create', 'XRPINR BUY 100 XRP')

print('=== Test 4: INVALID market (compare error message) ===')
test_order({
    'side': 'buy', 'order_type': 'limit_order',
    'market': 'INVALIDINR', 'price_per_unit': 100, 'total_quantity': 10
}, f'{BASE}/exchange/v1/orders/create', 'INVALIDINR (bad market)')

print('=== Test 5: Missing side field (compare error) ===')
test_order({
    'order_type': 'limit_order',
    'market': 'XRPINR', 'price_per_unit': 127.0, 'total_quantity': 10
}, f'{BASE}/exchange/v1/orders/create', 'Missing side field')

print('=== Test 6: SELL LCXINR (control - same pair as past trade) ===')
test_order({
    'side': 'sell', 'order_type': 'limit_order',
    'market': 'LCXINR', 'price_per_unit': 5.0, 'total_quantity': 100
}, f'{BASE}/exchange/v1/orders/create', 'LCXINR SELL (control)')
