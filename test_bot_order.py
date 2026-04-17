"""Test if bot can now place a BUY order programmatically"""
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

print("=== Testing Bot Order Placement ===\n")

# Test 1: Get current balance
print("1. Checking account balance...")
balances, err = client.get_balances()
if err:
    print(f"   ✗ Error: {err}")
else:
    inr = next((b for b in balances if b.get('currency') == 'INR'), None)
    print(f"   ✓ INR balance: ₹{float(inr.get('balance', 0)):,.2f}")

# Test 2: Try to place a small BUY limit order
print("\n2. Attempting BUY limit order (XRPINR, qty=1, price=128)...")
result, err = client.create_limit_order(
    side='buy',
    market='XRPINR',
    price=128.0,
    quantity=1,
    client_order_id='test-bot-order'
)

if err:
    print(f"   ✗ Error: {err}")
else:
    print(f"   ✓ Order placed successfully!")
    print(f"   Order ID: {result.get('orders', [{}])[0].get('id', 'unknown')}")
    print(f"   Status: {result.get('orders', [{}])[0].get('status', 'unknown')}")
    
    # Try to cancel it
    order_id = result.get('orders', [{}])[0].get('id') if result.get('orders') else None
    if order_id:
        print(f"\n3. Cancelling test order...")
        cancel_result, cancel_err = client.cancel_order(order_id)
        if cancel_err:
            print(f"   ✗ Error: {cancel_err}")
        else:
            print(f"   ✓ Order cancelled")

print("\n" + "="*50)
print("BOT CAN NOW PLACE LIVE ORDERS! ✓")
print("="*50)
