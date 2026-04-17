#!/usr/bin/env python3
"""
Analyze enhanced paper trading test results.
Extracts key metrics from logs while test is running or after completion.
"""

import re
import sys
from pathlib import Path
from collections import defaultdict

def analyze_logs():
    log_file = Path("logs/trading_bot.log")
    
    if not log_file.exists():
        print("❌ Log file not found. Test may not have started yet.")
        return
    
    with open(log_file, 'r') as f:
        lines = f.readlines()
    
    # Extract metrics
    metrics = {
        'real_data_fetches': 0,
        'synthetic_fallbacks': 0,
        'positions_opened': [],
        'positions_closed': [],
        'pos_mon_events': 0,
        'cycles_completed': 0,
        'final_balance': None,
        'total_pnl': None
    }
    
    position_pattern = r"Position opened: (\w+) (\w+) ([\d.]+) @"
    close_pattern = r"(HIT TAKE-PROFIT|HIT STOP-LOSS|Position closed:"
    balance_pattern = r"Final balance: ([\d,]+)"
    pnl_pattern = r"Total P&L: ([^\|]+)"
    cycle_pattern = r"CYCLE (\d+)/(\d+)"
    
    for line in lines:
        # Count real data fetches
        if "✓ Fetched" in line and "REAL candles" in line:
            metrics['real_data_fetches'] += 1
        
        # Count synthetic fallbacks
        if "⚠️" in line or "[FALLBACK]" in line:
            metrics['synthetic_fallbacks'] += 1
        
        # Track opened positions
        if "Position opened:" in line:
            match = re.search(position_pattern, line)
            if match:
                pair, side, qty = match.groups()
                metrics['positions_opened'].append({
                    'pair': pair,
                    'side': side,
                    'quantity': float(qty)
                })
        
        # Track closed positions
        if "HIT TAKE-PROFIT" in line or "HIT STOP-LOSS" in line:
            metrics['positions_closed'].append(line.strip())
        
        # Count position monitoring events
        if "[POS-MON]" in line:
            metrics['pos_mon_events'] += 1
        
        # Track cycle progress
        cycle_match = re.search(cycle_pattern, line)
        if cycle_match:
            current, total = map(int, cycle_match.groups())
            metrics['cycles_completed'] = current
        
        # Get final balance
        balance_match = re.search(balance_pattern, line)
        if balance_match:
            metrics['final_balance'] = balance_match.group(1)
        
        # Get total P&L
        pnl_match = re.search(pnl_pattern, line)
        if pnl_match:
            metrics['total_pnl'] = pnl_match.group(1).strip()
    
    # Print results
    print("\n" + "="*80)
    print("ENHANCED PAPER TRADING TEST - ANALYSIS")
    print("="*80)
    
    print(f"\n📊 DATA SOURCE ANALYSIS:")
    print(f"  ✓ Real Data Fetches: {metrics['real_data_fetches']}")
    print(f"  ⚠️  Synthetic Fallbacks: {metrics['synthetic_fallbacks']}")
    if metrics['real_data_fetches'] > 0:
        ratio = 100 * metrics['real_data_fetches'] / (metrics['real_data_fetches'] + metrics['synthetic_fallbacks'] or 1)
        print(f"  📈 Real Data: {ratio:.1f}%")
    
    print(f"\n🔄 CYCLE PROGRESS:")
    print(f"  Completed: Cycle {metrics['cycles_completed']}/50")
    print(f"  Progress: {metrics['cycles_completed']}%")
    
    print(f"\n📍 POSITION TRACKING:")
    print(f"  Positions Opened: {len(metrics['positions_opened'])}")
    if metrics['positions_opened']:
        for pos in metrics['positions_opened'][:5]:
            print(f"    - {pos['pair']} {pos['side'].upper()} x{pos['quantity']:.4f}")
        if len(metrics['positions_opened']) > 5:
            print(f"    ... and {len(metrics['positions_opened']) - 5} more")
    
    print(f"  Positions Closed: {len(metrics['positions_closed'])}")
    if metrics['positions_closed']:
        for close in metrics['positions_closed'][:3]:
            print(f"    {close[:70]}...")
    
    print(f"\n🎯 POSITION MONITORING:")
    print(f"  [POS-MON] Events: {metrics['pos_mon_events']}")
    print(f"  Events per Cycle: {metrics['pos_mon_events'] / (metrics['cycles_completed'] or 1):.1f}")
    
    if metrics['final_balance']:
        print(f"\n💰 FINANCIAL RESULTS:")
        print(f"  Final Balance: ₹{metrics['final_balance']}")
    
    if metrics['total_pnl']:
        print(f"  Total P&L: {metrics['total_pnl']}")
    
    print(f"\n✅ SUCCESS INDICATORS:")
    print(f"  {'✓' if metrics['cycles_completed'] > 0 else '✗'} Cycles executing")
    print(f"  {'✓' if len(metrics['positions_opened']) > 0 else '✗'} Positions being opened")
    print(f"  {'✓' if len(metrics['positions_closed']) > 0 else '✗'} Positions being closed")
    print(f"  {'✓' if metrics['real_data_fetches'] > metrics['synthetic_fallbacks'] else '✗'} Real data is primary source")
    print(f"  {'✓' if metrics['pos_mon_events'] > 0 else '✗'} Position monitoring is active")
    
    print("\n" + "="*80)
    print("Test status: ", end="")
    if metrics['cycles_completed'] < 50:
        print(f"🏃 RUNNING (Cycle {metrics['cycles_completed']}/50)")
    else:
        print("✅ COMPLETED")
    print("="*80 + "\n")

if __name__ == "__main__":
    try:
        analyze_logs()
    except Exception as e:
        print(f"Error analyzing logs: {e}")
        sys.exit(1)
