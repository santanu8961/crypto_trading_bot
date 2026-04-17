#!/usr/bin/env python3
"""
BINANCE API SETUP GUIDE
======================

1. Go to https://www.binance.com/en/account/apicenter
2. Create a new API key (testnet or live)
3. Enable: Allow Spot Trading, Reading Account Balances
4. Copy API Key and Secret Key
5. Set them below and run this script

This script tests if Binance works as alternative to CoinDCX
"""

import hmac
import hashlib
import json
import time
import requests
from urllib.parse import urlencode

# TODO: PASTE YOUR BINANCE API KEYS HERE
BINANCE_API_KEY = "YOUR_BINANCE_API_KEY_HERE"
BINANCE_API_SECRET = "YOUR_BINANCE_API_SECRET_HERE"

# Use testnet for safe testing (optional)
BINANCE_BASE_URL = "https://testnet.binance.vision"  # Testnet
# BINANCE_BASE_URL = "https://api.binance.com"  # Live (use with real funds with caution)

class BinanceClient:
    def __init__(self, api_key, api_secret, base_url):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'X-MBX-APIKEY': api_key
        })
    
    def _get_request_kwargs(self, method, signed, query_string=None):
        """Build request kwargs with signature if needed"""
        kwargs = {'headers': self.session.headers}
        if query_string:
            kwargs['params'] = query_string
        
        if signed:
            kwargs['params'] = kwargs.get('params', {})
            kwargs['params']['timestamp'] = int(time.time() * 1000)
            kwargs['params']['recvWindow'] = 5000
            
            # Create signature
            query = urlencode(sorted(kwargs['params'].items()))
            signature = hmac.new(
                self.api_secret.encode(),
                query.encode(),
                hashlib.sha256
            ).hexdigest()
            kwargs['params']['signature'] = signature
        
        return kwargs
    
    def get_balance(self):
        """Get account balances"""
        endpoint = '/api/v3/account'
        kwargs = self._get_request_kwargs('GET', signed=True)
        response = self.session.get(f"{self.base_url}{endpoint}", **kwargs)
        return response.json()
    
    def create_test_order(self, symbol, side, quantity, price):
        """Create a test order (does NOT execute)"""
        endpoint = '/api/v3/order/test'
        params = {
            'symbol': symbol,
            'side': side,
            'type': 'LIMIT',
            'timeInForce': 'GTC',
            'quantity': quantity,
            'price': price
        }
        kwargs = self._get_request_kwargs('POST', signed=True, query_string=params)
        response = self.session.post(f"{self.base_url}{endpoint}", **kwargs)
        return response.json()
    
    def create_order(self, symbol, side, quantity, price):
        """Create a REAL order"""
        endpoint = '/api/v3/order'
        params = {
            'symbol': symbol,
            'side': side,
            'type': 'LIMIT',
            'timeInForce': 'GTC',
            'quantity': quantity,
            'price': price
        }
        kwargs = self._get_request_kwargs('POST', signed=True, query_string=params)
        response = self.session.post(f"{self.base_url}{endpoint}", **kwargs)
        return response.json()
    
    def get_exchange_info(self):
        """Get market info"""
        endpoint = '/api/v3/exchangeInfo'
        kwargs = self._get_request_kwargs('GET', signed=False)
        response = self.session.get(f"{self.base_url}{endpoint}", **kwargs)
        return response.json()

# Main tests
if __name__ == '__main__':
    print("=" * 70)
    print("BINANCE API TEST SUITE")
    print("=" * 70)
    print()
    
    if BINANCE_API_KEY == "YOUR_BINANCE_API_KEY_HERE":
        print("❌ ERROR: Please add your Binance API keys first!")
        print()
        print("Steps:")
        print("1. Go to https://www.binance.com/en/account/apicenter")
        print("2. Create API Key")
        print("3. Copy your API Key and Secret")
        print("4. Paste them in this script (lines 21-22)")
        print()
        exit(1)
    
    try:
        client = BinanceClient(BINANCE_API_KEY, BINANCE_API_SECRET, BINANCE_BASE_URL)
        
        # Test 1: Get Balance
        print("TEST 1: Get Account Balance")
        print("-" * 70)
        try:
            balance_data = client.get_balance()
            if 'balances' in balance_data:
                print("✅ SUCCESS - Got balances:")
                for b in balance_data['balances'][:5]:  # Show first 5
                    if float(b['free']) > 0 or float(b['locked']) > 0:
                        print(f"   {b['asset']}: {b['free']} (free), {b['locked']} (locked)")
            else:
                print(f"❌ FAILED: {balance_data}")
        except Exception as e:
            print(f"❌ ERROR: {e}")
        print()
        
        # Test 2: Test Order (doesn't execute)
        print("TEST 2: Create Test Order (BTC/USDT buy)")
        print("-" * 70)
        try:
            test_order = client.create_test_order(
                symbol='BTCUSDT',
                side='BUY',
                quantity='0.001',
                price='25000.00'
            )
            if 'orderId' in test_order or test_order == {}:
                print("✅ SUCCESS - Test order validated (no errors)")
            else:
                print(f"Response: {test_order}")
        except Exception as e:
            print(f"❌ ERROR: {e}")
        print()
        
        # Test 3: Get Exchange Info
        print("TEST 3: Get Exchange Info (Available Symbols)")
        print("-" * 70)
        try:
            info = client.get_exchange_info()
            if 'symbols' in info:
                btc_pairs = [s for s in info['symbols'] if 'BTC' in s['symbol']][:5]
                print(f"✅ SUCCESS - Exchange has {len(info['symbols'])} symbols")
                print("Sample BTC pairs:", [s['symbol'] for s in btc_pairs])
            else:
                print(f"Response: {info}")
        except Exception as e:
            print(f"❌ ERROR: {e}")
        print()
        
        print("=" * 70)
        print("COMPARISON: Binance vs CoinDCX")
        print("=" * 70)
        print()
        print("Binance Advantages:")
        print("  ✅ No API trading restrictions")
        print("  ✅ Works globally")
        print("  ✅ Best liquidity")
        print("  ✅ Testnet available (safe testing)")
        print("  ✅ Spot, Margin, Futures all via API")
        print()
        print("Binance Limitations in India:")
        print("  ⚠️  No INR pair (use USDT, BUSD)")
        print("  ⚠️  Need to transfer INR → Crypto first")
        print("  ⚠️  Regulatory uncertainty in India")
        print()
        
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
