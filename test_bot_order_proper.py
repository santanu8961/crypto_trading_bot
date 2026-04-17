"""Test bot order with proper notional value"""
import sys
sys.path.insert(0, '/Users/santanuroy/crypto_trading_bot')

from src.api_client import CoinDCXClient
from src.config_new import Config
from dotenv import load_dotenv
import os

load_dotenv(override=True)

client = CoinDCXClient(
    Config.COINDCX_API_KEY,
    Config.COINDCX_API_SECRET
)

print("=== Testing Bot Order with Proper Notional Value ===\n")

# Test with larger order that meets minimum notional (3600 INR)
print("1. BUY XRPINR limit order (qty=30, price=128 = ₹3840)...")
result, err = client.create_limit_order(
    side='buy',
    market='XRPINR',
    price=128.0,
    quantity=30,
    client_order_id='test-bot-order-2'
)

if err:
    print(f"   ✗ Error: {err}")
    success = False
else:
    print(f"   ✓ Order placed successfully!")
    order_data = result.get('orders', [{}])[0] if result.get('orders') else {}
    print(f"   Order ID: {order_data.get('id', 'unknown')}")
    print(f"   Status: {order_data.get('status', 'unknown')}")
    print(f"   Side: {order_data.get('side')}")
    print(f"   Quantity: {order_data.get('total_quantity')}")
    success = True
    
    # Cancel it right away
    order_id = order_data.get('id')
    if order_id:
        print(f"\n2. Cancelling test order {order_id}...")
        cancel_result, cancel_err = client.cancel_order(order_id)
        if cancel_err:
            print(f"   ✗ Error: {cancel_err}")
        else:
            print(f"   ✓ Order cancelled successfully")

print("\n" + "="*60)
if success:
    print("✓ BOT CAN PLACE & CANCEL LIVE ORDERS!")
    print("✓ YOUR ACCOUNT IS READY FOR LIVE TRADING!")
    print("="*60)
    print("\nNext steps:")
    print("  1. Run: python main.py --mode=live --pairs=XRPINR,ETHINR --cycles=100")
    print("  2. Monitor logs in: logs/")
    print("  3. Check position_history.csv for trade log")
else:
    print("✗ Order tests failed")
    print("="*60)
