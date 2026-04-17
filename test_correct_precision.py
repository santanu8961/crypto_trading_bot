import hmac
import hashlib
import json
import time
import requests
from decimal import Decimal

# API credentials
key = "cd1a946fea75a8a27376511816f33eddbb32f82db5c96c3d"
secret = "0d70ce433c21474fc30bd4731f36ee1b2b29461ef24dd913264a1313a5ebf47e"

secret_bytes = bytes(secret, encoding='utf-8')

print("=" * 80)
print("CoinDCX Gateway Test - Precision Correct")
print("=" * 80)
print()

timestamp = int(time.time() * 1000)

# BTC: precision = 6 (max 6 decimal places)
# Min order: 100 INR
# BTC price: ~3800000 INR

# Calculate with proper precision
btc_price = 3800000
min_order_value = 120
quantity_raw = min_order_value / btc_price  # 0.0000315789...
quantity = round(quantity_raw, 6)  # Round to 6 decimals

print(f"BTC Price: ₹{btc_price:,}")
print(f"Min order: ₹{min_order_value}")
print(f"Raw quantity: {quantity_raw:.10f}")
print(f"Precision 6: {quantity}")
print(f"Order value: ₹{btc_price * quantity:.2f}")
print()

body = {
  "orders": [
    {
      "side": "buy",
      "order_type": "limit_order",
      "market": "BTCINR",
      "price_per_unit": btc_price,
      "total_quantity": quantity,  # Proper precision
      "timestamp": timestamp,
      "ecode": "I",
      "client_order_id": f"test_precision_{timestamp}"
    }
  ]
}

json_body = json.dumps(body, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()

url = "https://apigw.coindcx.com/exchange/v1/orders/create_multiple"

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature
}

print("Sending order with proper precision...")
response = requests.post(url, data=json_body, headers=headers)

print(f"Status Code: {response.status_code}")
print()

resp = response.json()
print("Response:")
print(json.dumps(resp, indent=2))
print()

print("=" * 80)

if response.status_code == 200:
    print("🎉🎉🎉 ORDER ACCEPTED! 🎉🎉🎉")
    print("Account works perfectly!")
    
elif 'orders' in resp and len(resp['orders']) > 0:
    order_resp = resp['orders'][0]
    message = order_resp.get('message', '')
    code = order_resp.get('code')
    
    if code == 200:
        print("✅ ORDER SUCCESS!")
        
    elif 'Insufficient Wallet Balance' in message or 'CPS1008' in str(message):
        print("✅✅✅ ACCOUNT WORKS - JUST NEEDS FUNDS! ✅✅✅")
        print()
        print("This proves your account CAN place orders!")
        print("You just need to add INR balance to your wallet.")
        print()
        print("SOLUTION:")
        print("  1. Add funds to CoinDCX wallet (use P2P or bank)")
        print("  2. Then run your trading bot again")
        print("  3. Orders will execute!")
        
    elif 'Invalid request' in message:
        print("❌ Account block still present")
        
    else:
        print(f"⚠️  Validation error: {message}")
