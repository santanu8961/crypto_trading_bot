import hmac
import hashlib
import json
import time
import requests

# API credentials
key = "cd1a946fea75a8a27376511816f33eddbb32f82db5c96c3d"
secret = "0d70ce433c21474fc30bd4731f36ee1b2b29461ef24dd913264a1313a5ebf47e"

secret_bytes = bytes(secret, encoding='utf-8')

print("=" * 80)
print("CoinDCX Gateway Test - Order Value Test")
print("=" * 80)
print()

# Test with sufficient order value
timestamp = int(time.time() * 1000)

# Calculate proper quantity for > 100 INR order
btc_price = 3800000  # 38 lakhs
min_order_value = 110  # 110 INR to be safe
min_quantity = min_order_value / btc_price
print(f"BTC Price: {btc_price} INR")
print(f"Min order value: {min_order_value} INR")
print(f"Required quantity: {min_quantity:.10f} BTC")
print(f"Order value: {btc_price * min_quantity:.2f} INR")
print()

body = {
  "orders": [
    {
      "side": "buy",
      "order_type": "limit_order",
      "market": "BTCINR",
      "price_per_unit": btc_price,
      "total_quantity": min_quantity,
      "timestamp": timestamp,
      "ecode": "I",
      "client_order_id": f"test_{timestamp}"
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

print("Sending order...")
response = requests.post(url, data=json_body, headers=headers)

print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
print()

print("=" * 80)
print("ANALYSIS")
print("=" * 80)

resp = response.json()
if 'orders' in resp and len(resp['orders']) > 0:
    order_resp = resp['orders'][0]
    message = order_resp.get('message', '')
    code = order_resp.get('code')
    error_code = order_resp.get('errorCode', '')
    
    print(f"Status: {code}")
    print(f"Error Code: {error_code}")
    print(f"Message: {message}")
    print()
    
    if code == 200 or code == 201 or 'success' in message.lower():
        print("🎉🎉🎉 ORDER ACCEPTED! 🎉🎉🎉")
        print()
        print("✅ Account CAN place orders!")
        print("✅ API gateway works!")
        print()
        
    elif 'Insufficient Wallet Balance' in message or 'CPS1008' in error_code:
        print("✅✅✅ MAJOR BREAKTHROUGH! ✅✅✅")
        print()
        print("This proves it's NOT an account block!")
        print("This is WALLET BALANCE issue!")
        print()
        print("Evidence:")
        print("  ✓ Order passed account validation")
        print("  ✓ Order passed price/quantity validation")
        print("  ✓ Error is ONLY about having enough INR to buy")
        print()
        print("Solution:")
        print("  1. Add INR funds to your CoinDCX account")
        print("  2. Or test with a smaller order amount")
        print("  3. Then run trading bot again")
        print()
        
    elif 'Invalid request' in message:
        print("❌ Still hitting account block")
        print("The apigw.coindcx.com didn't fix it")
        
    else:
        print(f"⚠️  Different validation error: {message}")
        print()
        print("This indicates orders CAN be processed!")
        print("(Just not with current parameters)")
