#!/usr/bin/env python3
"""
Advanced diagnostics for BTCINR 400 error with authenticated API calls
"""

import requests, json, time, hmac, hashlib
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv(Path(".env"))

API_KEY = os.getenv("COINDCX_API_KEY", "").strip()
API_SECRET = os.getenv("COINDCX_API_SECRET", "").strip()
PUBLIC_URL = "https://public.coindcx.com"
BASE_URL = "https://api.coindcx.com"

def sign_payload(payload):
    """Generate API signature"""
    json_body = json.dumps(payload, separators=(',', ':'))
    secret_bytes = bytes(API_SECRET, encoding='utf-8')
    signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
    return signature, json_body

def get_market_details_authenticated():
    """Fetch market details WITH authentication"""
    print("\n🔐 Fetching market details WITH authentication...")
    
    payload = {
        'timestamp': int(time.time() * 1000)
    }
    signature, json_body = sign_payload(payload)
    headers = {
        'Content-Type': 'application/json',
        'X-AUTH-APIKEY': API_KEY,
        'X-AUTH-SIGNATURE': signature
    }
    
    try:
        resp = requests.post(
            f"{BASE_URL}/exchange/v1/markets_details",
            data=json_body,
            headers=headers,
            timeout=10
        )
        print(f"   Status: {resp.status_code}")
        if resp.status_code == 200:
            details = resp.json()
            if isinstance(details, list):
                print(f"   ✅ Got {len(details)} markets")
                # Find BTCINR
                for d in details:
                    if d.get('coindcx_name') == 'BTCINR':
                        print("\n   📋 BTCINR CONSTRAINTS:")
                        for k, v in d.items():
                            if any(x in k.lower() for x in ['min', 'max', 'quantity', 'price', 'notional', 'step']):
                                print(f"      • {k}: {v}")
                        return d
                print("   ⚠️  BTCINR not found")
                print("   Available markets:")
                for d in details[:5]:
                    print(f"      - {d.get('coindcx_name')}: min_qty={d.get('min_quantity')}, min_price={d.get('min_price')}")
            else:
                print(f"   Response type: {type(details)}")
        else:
            print(f"   ❌ {resp.text[:500]}")
    except Exception as e:
        print(f"   ❌ {e}")
    
    return None

def test_different_quantities():
    """Test different quantities to find the boundary"""
    print("\n🧪 Testing different quantities to find validation boundary...")
    print("   Quantity    | Notional Value | Result")
    print("   " + "-" * 55)
    
    quantities = [
        0.00001,   # 1/100,000 BTC
        0.00005,   # 5/100,000 BTC
        0.0001,    # 1/10,000 BTC
        0.0005,    # 5/10,000 BTC
        0.001,     # 1/1,000 BTC
        0.005,     # 5/1,000 BTC
        0.01,      # 1/100 BTC
    ]
    
    for qty in quantities:
        notional = qty * 7043675
        
        payload = {
            'side': 'sell',
            'order_type': 'limit_order',
            'market': 'BTCINR',
            'price_per_unit': 7043675,
            'total_quantity': qty,
            'client_order_id': f"test-{str(qty).replace('.', '_')}",
            'timestamp': int(time.time() * 1000)
        }
        
        signature, json_body = sign_payload(payload)
        headers = {
            'Content-Type': 'application/json',
            'X-AUTH-APIKEY': API_KEY,
            'X-AUTH-SIGNATURE': signature
        }
        
        try:
            resp = requests.post(
                f"{BASE_URL}/exchange/v1/orders/create",
                data=json_body,
                headers=headers,
                timeout=10
            )
            result = resp.json()
            status = result.get('message', result.get('status', str(resp.status_code)))
            if resp.status_code == 200 or 'orders' in result:
                symbol = "✅"
            elif 'Insufficient' in str(status):
                symbol = "💰"  # Insufficient funds = validation passed
            else:
                symbol = "❌"
            
            print(f"   {qty:12} | ₹{notional:>14,.1f} | {symbol} {status}")
            time.sleep(0.5)  # Rate limit
        except Exception as e:
            print(f"   {qty:12} | ₹{notional:>14,.1f} | ❌ Exception: {e}")

def check_active_orders():
    """Check if there's an issue with active orders"""
    print("\n📋 Checking active orders on BTCINR...")
    
    payload = {
        'market': 'BTCINR',
        'timestamp': int(time.time() * 1000)
    }
    
    signature, json_body = sign_payload(payload)
    headers = {
        'Content-Type': 'application/json',
        'X-AUTH-APIKEY': API_KEY,
        'X-AUTH-SIGNATURE': signature
    }
    
    try:
        resp = requests.post(
            f"{BASE_URL}/exchange/v1/orders/active_orders",
            data=json_body,
            headers=headers,
            timeout=10
        )
        result = resp.json()
        if isinstance(result, list):
            print(f"   ✅ You have {len(result)} active orders on BTCINR")
            if len(result) > 0:
                print("   Recent orders:")
                for order in result[:3]:
                    print(f"      - {order.get('id')}: {order.get('side')} {order.get('total_quantity')} @ ₹{order.get('price_per_unit')}")
        else:
            print(f"   Response: {result}")
    except Exception as e:
        print(f"   ❌ {e}")

def check_order_book():
    """Check order book spread"""
    print("\n📊 Checking BTCINR order book...")
    
    try:
        resp = requests.get(
            f"{PUBLIC_URL}/market_data/orderbook?pair=BTCINR",
            timeout=10
        )
        if resp.status_code == 200:
            book = resp.json()
            if book.get('bids') and book.get('asks'):
                bids = list(book['bids'].items())
                asks = list(book['asks'].items())
                print(f"   ✅ Order book loaded")
                if bids:
                    print(f"   Best bid: ₹{bids[0][0]} x {bids[0][1]}")
                if asks:
                    print(f"   Best ask: ₹{asks[0][0]} x {asks[0][1]}")
            else:
                print(f"   ⚠️  Order book structure: {list(book.keys())}")
        else:
            print(f"   ❌ Status {resp.status_code}")
    except Exception as e:
        print(f"   ❌ {e}")

def main():
    print("=" * 70)
    print("BTCINR 400 ERROR - ADVANCED DIAGNOSTICS")
    print("=" * 70)
    
    if not API_KEY or not API_SECRET:
        print("ERROR: Credentials missing")
        exit(1)
    
    # Try to get market details with auth
    get_market_details_authenticated()
    
    # Check active orders
    check_active_orders()
    
    # Check order book
    check_order_book()
    
    # Test different quantities
    test_different_quantities()
    
    print("\n" + "=" * 70)

if __name__ == '__main__':
    main()
