#!/usr/bin/env python3
"""Check raw API responses"""

import sys
import os
from pathlib import Path
import json
import requests
import hmac
import hashlib
import time

sys.path.insert(0, str(Path(__file__).parent))

from src.config_new import Config

config = Config()

# Prepare request manually
market = 'BTCINR'
payload = {
    'market': market,
    'timestamp': int(time.time() * 1000)
}

json_body = json.dumps(payload, separators=(',', ':'))
secret = config.COINDCX_API_SECRET.encode()
signature = hmac.new(secret, json_body.encode(), hashlib.sha256).hexdigest()

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': config.COINDCX_API_KEY,
    'X-AUTH-SIGNATURE': signature
}

url = f"{config.BASE_URL}/exchange/v1/orders/active_orders"

print(f"\nMaking request to: {url}")
print(f"Payload: {json_body}")
print(f"Headers: {headers}")

response = requests.post(url, data=json_body, headers=headers)

print(f"\nStatus Code: {response.status_code}")
print(f"Response Headers: {dict(response.headers)}")
print(f"Raw Response Text: {response.text[:500]}")

try:
    json_response = response.json()
    print(f"\nParsed JSON Type: {type(json_response)}")
    print(f"Parsed JSON: {json.dumps(json_response, indent=2)[:500]}")
except Exception as e:
    print(f"\nError parsing JSON: {e}")
