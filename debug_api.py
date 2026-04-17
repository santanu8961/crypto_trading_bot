"""Debug CoinDCX API - check permissions and order placement"""
from src.api_client import CoinDCXClient
from src.config_new import Config
import requests, time, uuid

config = Config()
client = CoinDCXClient(config.COINDCX_API_KEY, config.COINDCX_API_SECRET)

# Test 1: Balance (authenticated read)
print("=== Balance check ===")
result = client.get_balances()
if isinstance(result, tuple):
    balances, err = result
    if err:
        print(f"ERROR: {err}")
        balances = []
else:
    balances = result
inr = [b for b in balances if b['currency'] == 'INR']
if inr:
    print(f"INR balance: {inr[0]['balance']}")

# Test 2: Active orders
print("\n=== Active orders ===")
payload = {'market': 'XRPINR', 'timestamp': int(time.time() * 1000)}
sig, body = client._sign_request(payload)
resp = requests.post(f'{Config.BASE_URL}/exchange/v1/orders/active_orders',
    data=body, headers=client._create_headers(sig), timeout=10)
print(f"Status: {resp.status_code} | {resp.text[:200]}")

# Test 3: User info
print("\n=== User info ===")
payload3 = {'timestamp': int(time.time() * 1000)}
sig3, body3 = client._sign_request(payload3)
resp3 = requests.post(f'{Config.BASE_URL}/exchange/v1/users/info',
    data=body3, headers=client._create_headers(sig3), timeout=10)
print(f"Status: {resp3.status_code} | {resp3.text[:400]}")

# Test 4: Place order - try BTCINR too
print("\n=== Order test: BTCINR ===")
payload4 = {
    'side': 'buy',
    'order_type': 'limit_order',
    'market': 'BTCINR',
    'price_per_unit': 7100000,
    'total_quantity': 0.000524,
    'client_order_id': f'dbg-{uuid.uuid4().hex[:8]}',
    'timestamp': int(time.time() * 1000)
}
sig4, body4 = client._sign_request(payload4)
print(f"Payload: {body4}")
resp4 = requests.post(f'{Config.BASE_URL}/exchange/v1/orders/create',
    data=body4, headers=client._create_headers(sig4), timeout=10)
print(f"Status: {resp4.status_code} | {resp4.text[:400]}")

# Test 5: Place order - XRPINR
print("\n=== Order test: XRPINR ===")
payload5 = {
    'side': 'buy',
    'order_type': 'limit_order',
    'market': 'XRPINR',
    'price_per_unit': 131.5000,
    'total_quantity': 28.0000,
    'client_order_id': f'dbg-{uuid.uuid4().hex[:8]}',
    'timestamp': int(time.time() * 1000)
}
sig5, body5 = client._sign_request(payload5)
print(f"Payload: {body5}")
resp5 = requests.post(f'{Config.BASE_URL}/exchange/v1/orders/create',
    data=body5, headers=client._create_headers(sig5), timeout=10)
print(f"Status: {resp5.status_code} | {resp5.text[:400]}")
