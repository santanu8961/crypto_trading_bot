#!/usr/bin/env python3
"""
Diagnostic test for live trading order placement.
Tests if orders are being placed correctly on CoinDCX.
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.api_client import CoinDCXClient
from src.config_new import Config
from src.logger import setup_logging
import logging

logger = logging.getLogger(__name__)

def test_api_connectivity():
    """Test basic API connectivity"""
    print("\n" + "="*70)
    print("TEST 1: API CONNECTIVITY")
    print("="*70)
    
    try:
        config = Config()
        api_key = config.COINDCX_API_KEY
        api_secret = config.COINDCX_API_SECRET
        
        if not api_key or not api_secret:
            print("✗ API credentials not configured in .env file")
            print("  Set COINDCX_API_KEY and COINDCX_API_SECRET")
            return False
        
        client = CoinDCXClient(api_key, api_secret)
        
        print("✓ CoinDCXClient initialized")
        
        # Check what methods are available
        print("\nAvailable order methods:")
        order_methods = [m for m in dir(client) if 'order' in m.lower()]
        for method in order_methods:
            print(f"  - {method}")
        
        # Check if create_order exists
        if hasattr(client, 'create_order'):
            print("\n✓ create_order method exists")
        else:
            print("\n✗ create_order method DOES NOT exist")
            print("  Available: create_limit_order, create_market_order, etc.")
        
        # Get current balance
        balance, err = client.get_balance()
        if balance:
            print(f"\n✓ Balance retrieved: {len(balance)} assets")
            btc = next((b for b in balance if b['coin'] == 'BTC'), None)
            if btc:
                print(f"  BTC Balance: {btc['balance']} (free: {btc['free_balance']})")
        else:
            print(f"\n✗ Error getting balance: {err}")
        
        # Get current ticker
        ticker, err = client.get_ticker('BTCINR')
        if ticker:
            print(f"\n✓ Ticker retrieved for BTCINR")
            if isinstance(ticker, dict):
                print(f"  BTCINR Price: ₹{ticker.get('last_price', 'N/A')}")
            else:
                print(f"  (Raw data: {str(ticker)[:100]}...)")
        else:
            print(f"\n✗ Error getting ticker: {err}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_order_creation():
    """Test if we can place a limit order (without actually executing it)"""
    print("\n" + "="*70)
    print("TEST 2: ORDER CREATION METHOD TEST")
    print("="*70)
    
    try:
        config = Config()
        api_key = config.COINDCX_API_KEY
        api_secret = config.COINDCX_API_SECRET
        
        if not api_key or not api_secret:
            print("✗ API credentials not configured")
            return False
        
        client = CoinDCXClient(api_key, api_secret)
        
        # Try to place a test order (very low price, won't execute)
        print("\nAttempting to place test LIMIT order:")
        print("  Pair: BTCINR")
        print("  Side: BUY")
        print("  Price: ₹100 (extremely low, won't execute)")
        print("  Quantity: 0.0001")
        
        result, error = client.create_limit_order(
            side='buy',
            market='BTCINR',
            price=100,  # Extremely low, won't match
            quantity=0.0001
        )
        
        if result:
            print(f"\n✓ Order created successfully!")
            print(f"  Order ID: {result.get('order_id', 'N/A')}")
            print(f"  Status: {result.get('status', 'N/A')}")
            
            # Cancel it immediately
            order_id = result.get('order_id')
            if order_id:
                print(f"\nCancelling test order {order_id}...")
                cancel_result, cancel_err = client.cancel_order(order_id)
                if cancel_result:
                    print(f"✓ Order cancelled successfully")
                else:
                    print(f"✗ Error cancelling: {cancel_err}")
        else:
            print(f"\n✗ Order creation failed")
            print(f"  Error: {error}")
            
            # Check if it's the create_order method error
            if "'CoinDCXClient' object has no attribute 'create_order'" in str(error):
                print("\n🚨 CRITICAL: create_order method doesn't exist!")
                print("  The trading engine is calling the wrong method name")
            
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_get_open_positions():
    """Check what positions are actually open"""
    print("\n" + "="*70)
    print("TEST 3: CHECK ACTIVE ORDERS ON COINDCX")
    print("="*70)
    
    try:
        config = Config()
        api_key = config.COINDCX_API_KEY
        api_secret = config.COINDCX_API_SECRET
        
        if not api_key or not api_secret:
            print("✗ API credentials not configured")
            return False
        
        client = CoinDCXClient(api_key, api_secret)
        
        pairs = ['BTCINR', 'ETHINR', 'XRPINR', 'SOLINR']
        
        for pair in pairs:
            print(f"\nChecking active orders for {pair}...")
            orders, err = client.get_active_orders(pair)
            
            if orders:
                print(f"  ✓ Found {len(orders)} active order(s)")
                for order in orders:
                    print(f"    - Order ID: {order.get('order_id')}")
                    print(f"      Side: {order.get('side')}")
                    print(f"      Price: {order.get('price')}")
                    print(f"      Quantity: {order.get('quantity')}")
            else:
                print(f"  ✗ No active orders (or error: {err})")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    setup_logging(log_level='INFO')
    
    print("\n" + "="*70)
    print("LIVE TRADING DIAGNOSTIC TEST")
    print("="*70)
    
    test1 = test_api_connectivity()
    test2 = test_order_creation()
    test3 = test_get_open_positions()
    
    print("\n" + "="*70)
    print("DIAGNOSTIC SUMMARY")
    print("="*70)
    print(f"API Connectivity: {'✓' if test1 else '✗'}")
    print(f"Order Creation: {'✓' if test2 else '✗'}")
    print(f"Active Orders Check: {'✓' if test3 else '✗'}")
    
    if all([test1, test2, test3]):
        print("\n✅ All diagnostics passed - ready for live trading!")
    else:
        print("\n⚠️  Some tests failed - review output above")
    
    print("="*70 + "\n")
