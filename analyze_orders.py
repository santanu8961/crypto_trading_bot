#!/usr/bin/env python3
"""
Order & Position Analysis Tool

Detailed view of all open orders, locked positions, and account status.
Shows what's blocking trading and how to resolve it.
"""

import sys
import os
import sqlite3
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config_new import Config
from src.api_client import CoinDCXClient
from src.wallet_tracker import WalletTracker


def format_rupees(amount):
    """Format amount as rupees with comma separator"""
    if amount < 0:
        return f"-₹{abs(amount):,.2f}"
    return f"₹{amount:,.2f}"


def check_locked_orders():
    """Check for pending/locked orders on exchange"""
    print("\n" + "=" * 80)
    print("🔍 CHECKING OPEN ORDERS ON COINDCX")
    print("=" * 80)
    
    config = Config()
    config.validate()
    
    api_client = CoinDCXClient(config.COINDCX_API_KEY, config.COINDCX_API_SECRET)
    
    trading_pairs = ['ETHINR', 'XRPINR', 'SOLINR', 'BTCINR']
    total_locked_value = 0
    order_count = 0
    
    for pair in trading_pairs:
        try:
            orders, error = api_client.get_active_orders(pair)
            if error:
                print(f"\n  {pair}: ERROR - {error}")
                continue
            
            if not orders:
                print(f"\n  {pair}: No open orders ✅")
                continue
            
            print(f"\n  {pair}: {len(orders)} open order(s)")
            
            for order in orders:
                order_id = order.get('id', 'N/A')
                status = order.get('status', 'unknown').upper()
                side = order.get('side', 'N/A').upper()
                qty = float(order.get('total_quantity', 0))
                price = float(order.get('price_per_unit', 0))
                executed = float(order.get('executed_quantity', 0))
                remaining = qty - executed
                order_value = qty * price
                
                total_locked_value += order_value
                order_count += 1
                
                print(f"\n    Order #{order_id}:")
                print(f"      Side:      {side}")
                print(f"      Status:    {status}")
                print(f"      Quantity:  {qty:.8f}")
                print(f"      Price:     ₹{price:,.2f}")
                print(f"      Locked:    {format_rupees(order_value)}")
                print(f"      Executed:  {executed:.8f} of {qty:.8f}")
                print(f"      Remaining: {remaining:.8f}")
        
        except Exception as e:
            print(f"\n  {pair}: Exception - {e}")
    
    print(f"\n  Total open orders: {order_count}")
    print(f"  Total locked value: {format_rupees(total_locked_value)}")


def check_database_positions():
    """Check positions stored in local database"""
    print("\n" + "=" * 80)
    print("💾 POSITIONS IN LOCAL DATABASE")
    print("=" * 80)
    
    db_path = Path(__file__).parent / 'data' / 'trading_bot.db'
    
    if not db_path.exists():
        print("  No database found yet")
        return
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get positions
    cursor.execute("SELECT * FROM positions ORDER BY entry_time DESC")
    positions = cursor.fetchall()
    
    if not positions:
        print("  No positions in database")
        conn.close()
        return
    
    print(f"\n  Found {len(positions)} position(s):")
    
    total_invested = 0
    for i, pos in enumerate(positions, 1):
        market = pos['market']
        side = pos['side'].upper()
        qty = pos['quantity']
        entry_price = pos['entry_price']
        sl_price = pos['stop_loss_price']
        tp_price = pos['take_profit_price']
        status = pos['status']
        entry_time = pos['entry_time']
        entry_value = qty * entry_price
        
        total_invested += entry_value
        
        print(f"\n  Position #{i}: {market} {side}")
        print(f"    Status:     {status.upper()}")
        print(f"    Entry Time: {entry_time}")
        print(f"    Quantity:   {qty:.8f}")
        print(f"    Entry Price: ₹{entry_price:,.2f}")
        print(f"    Entry Value: {format_rupees(entry_value)}")
        print(f"    Stop Loss:  ₹{sl_price:,.2f}")
        print(f"    Take Profit: ₹{tp_price:,.2f}")
        
        # Risk metrics
        if side == 'BUY':
            sl_distance = entry_price - sl_price
            tp_distance = tp_price - entry_price
        else:
            sl_distance = sl_price - entry_price
            tp_distance = entry_price - tp_price
        
        risk_amount = sl_distance * qty
        reward_amount = tp_distance * qty
        
        print(f"    Risk:       {format_rupees(risk_amount)} ({sl_distance/entry_price*100:.2f}%)")
        print(f"    Reward:     {format_rupees(reward_amount)} ({tp_distance/entry_price*100:.2f}%)")
    
    print(f"\n  Total Invested: {format_rupees(total_invested)}")
    conn.close()


def check_wallet_status():
    """Check current wallet balance and availability"""
    print("\n" + "=" * 80)
    print("🏦 CURRENT WALLET STATUS")
    print("=" * 80)
    
    config = Config()
    config.validate()
    
    api_client = CoinDCXClient(config.COINDCX_API_KEY, config.COINDCX_API_SECRET)
    wallet = WalletTracker(api_client)
    
    print("\n  Fetching wallet balance...")
    success, error = wallet.fetch_wallet_balance()
    
    if not success:
        print(f"  ERROR: {error}")
        return
    
    # Get INR balance
    inr_coin = wallet.get_coin_balance('INR')
    if not inr_coin:
        print("  No INR balance found!")
        return
    
    print(f"\n  INR Balance:")
    print(f"    Total:     {format_rupees(inr_coin.balance)}")
    print(f"    Locked:    {format_rupees(inr_coin.locked)}")
    print(f"    Available: {format_rupees(inr_coin.available)}")
    
    if inr_coin.available < 0:
        print(f"\n  ⚠️  NEGATIVE AVAILABLE BALANCE!")
        print(f"  This means: Locked orders exceed total balance")
        print(f"  Deficit: {format_rupees(abs(inr_coin.available))}")
    elif inr_coin.available == 0:
        print(f"\n  ⚠️  ZERO AVAILABLE balance - Cannot place new trades")
    else:
        print(f"\n  ✅ Available for new trades: {format_rupees(inr_coin.available)}")
    
    # Show all holdings
    holdings = wallet.get_all_holdings()
    other_coins = {k: v for k, v in holdings.items() if k != 'INR' and v.balance > 0}
    
    if other_coins:
        print(f"\n  Other Holdings ({len(other_coins)} coins):")
        for currency, coin in sorted(other_coins.items()):
            print(f"    {currency}: {coin.balance:.8f} units")


def main():
    """Main entry point"""
    print("\n" + "=" * 80)
    print("📊 TRADING BOT - ORDER & POSITION ANALYSIS")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        check_wallet_status()
        check_database_positions()
        check_locked_orders()
        
        # Summary & recommendations
        print("\n" + "=" * 80)
        print("📋 SUMMARY & RECOMMENDATIONS")
        print("=" * 80)
        print("""
To keep the bot running continuously:

1. Use the supervisor script:
   python supervisor.py --pairs=ETHINR,XRPINR,SOLINR

2. The supervisor will:
   ✓ Start the bot
   ✓ Monitor for crashes
   ✓ Auto-restart if it fails
   ✓ Handle wallet balance issues gracefully
   ✓ Log all activity to logs/bot_supervisor.log

3. Current blocking issues:
   ✓ Check your wallet balance above
   ✓ If balance is negative, wait for open positions to close
   ✓ Once positions close, INR becomes available
   ✓ Bot will resume trading automatically

4. To stop the supervisor:
   Press Ctrl+C - it will gracefully shutdown the bot
""")
        print("=" * 80 + "\n")
        
        return 0
    
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
