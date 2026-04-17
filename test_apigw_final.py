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
print("CoinDCX API Gateway Test - apigw.coindcx.com")
print("=" * 80)
print()

# Single focused test
print("TEST: BTCINR Buy Order (testing account block vs balance issue)")
print("-" * 80)

timestamp = int(time.time() * 1000)
print(f"Timestamp: {timestamp}")

body = {
  "orders": [
    {
      "side": "buy",
      "order_type": "limit_order",
      "market": "BTCINR",
      "price_per_unit": 3800000,
      "total_quantity": 0.00001,  # Small quantity
      "timestamp": timestamp,
      "ecode": "I",
      "client_order_id": f"test_{timestamp}"
    }
  ]
}

json_body = json.dumps(body, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()

print(f"Payload: {json_body}")
print(f"Signature: {signature}")
print()

url = "https://apigw.coindcx.com/exchange/v1/orders/create_multiple"

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': key,
    'X-AUTH-SIGNATURE': signature
}

print(f"URL: {url}")
print("Headers:")
print(f"  X-AUTH-APIKEY: {key[:20]}...")
print(f"  X-AUTH-SIGNATURE: {signature[:20]}...")
print()

response = requests.post(url, data=json_body, headers=headers)

print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
print()

print("=" * 80)
print("KEY FINDINGS")
print("=" * 80)

if response.status_code == 422:
    resp = response.json()
    if 'orders' in resp:
        message = resp['orders'][0].get('message', '')
        code = resp['orders'][0].get('errorCode', '')
        
        if 'Insufficient Wallet Balance' in message or 'CPS1008' in code:
            print("✅✅✅ BREAKTHROUGH! ✅✅✅")
            print()
            print("This is NOT an account block!")
            print("This is just insufficient wallet balance!")
            print()
            print("Evidence:")
            print("  • Order passed account validation")
            print("  • Error is about BALANCE, not permissions")
            print("  • Account CAN place orders")
            print()
            print("To actually trade:")
            print("  → Add funds to your CoinDCX wallet")
            print("  → Then orders will go through")
            print()
        else:
            print(f"Error Code: {code}")
            print(f"Message: {message}")
            print()
            if 'Invalid request' in message:
                print("❌ Still hitting account block")
            else:
                print("⚠️  Different error - check message above")

elif response.status_code == 200:
    print("🎉 ORDER ACCEPTED!")
    print("Your account CAN place orders!")
    
elif response.status_code == 401:
    print("❌ Authentication failed - check API key/secret")
    
else:
    print(f"⚠️  Unexpected status code: {response.status_code}")
