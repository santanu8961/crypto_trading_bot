#!/usr/bin/env python3
"""
Live dashboard for enhanced paper trading test.
Updates in real-time as test progresses.
"""

import time
import subprocess
from pathlib import Path
from datetime import datetime
import re

def get_latest_metrics():
    """Extract latest metrics from log file"""
    log_file = Path("logs/paper_trading_enhanced.log")
    
    if not log_file.exists():
        return None
    
    with open(log_file, 'r') as f:
        lines = f.readlines()
    
    metrics = {
        'current_cycle': 0,
        'positions_open': 0,
        'positions_closed': 0,
        'real_data_count': 0,
        'pnl': [],
        'last_position': None,
        'last_close': None
    }
    
    for line in lines:
        # Extract cycle number
        if "CYCLE" in line and "/" in line:
            match = re.search(r"CYCLE (\d+)/50", line)
            if match:
                metrics['current_cycle'] = int(match.group(1))
        
        # Count real data
        if "✓ Fetched" in line and "REAL candles" in line:
            metrics['real_data_count'] += 1
        
        # Track open positions
        if "[POS-MON] Checking" in line:
            match = re.search(r"Checking (\d+) open", line)
            if match:
                metrics['positions_open'] = int(match.group(1))
        
        # Track position details
        if "[POS-MON]" in line and "Still open" in line:
            match = re.search(r"\[POS-MON\] (\w+).*unrealized P&L = ([-\d.]+)", line)
            if match:
                pair, pnl = match.groups()
                metrics['last_position'] = f"{pair} (P&L: ₹{pnl})"
        
        # Track closed positions
        if "HIT TAKE-PROFIT" in line or "HIT STOP-LOSS" in line:
            metrics['positions_closed'] += 1
            metrics['last_close'] = line.strip()[-50:]
    
    return metrics

def print_dashboard():
    """Print live dashboard"""
    os.system('clear')
    
    print("\n" + "="*80)
    print("  🚀 ENHANCED PAPER TRADING TEST - LIVE DASHBOARD".center(80))
    print("="*80)
    
    metrics = get_latest_metrics()
    
    if not metrics:
        print("\n⏳ Initializing test... please wait")
        print("="*80 + "\n")
        return
    
    # Progress bar
    progress = (metrics['current_cycle'] / 50) * 100
    bar_length = 40
    filled = int(bar_length * metrics['current_cycle'] / 50)
    bar = "█" * filled + "░" * (bar_length - filled)
    
    print(f"\n📊 TEST PROGRESS")
    print(f"  Cycle: {metrics['current_cycle']}/50 | [{bar}] {progress:.0f}%")
    print(f"  Time Elapsed: ~{metrics['current_cycle'] * 30 // 60}m {(metrics['current_cycle'] * 30) % 60}s")
    print(f"  Est. Time Remaining: ~{(50-metrics['current_cycle']) * 30 // 60}m {((50-metrics['current_cycle']) * 30) % 60}s")
    
    print(f"\n✅ DATA & MONITORING")
    print(f"  Real Data Fetches: {metrics['real_data_count']}")
    print(f"  Avg per Cycle: {metrics['real_data_count'] / (metrics['current_cycle'] or 1):.1f} times")
    
    print(f"\n📍 POSITION TRACKING")
    print(f"  Currently Open: {metrics['positions_open']}")
    print(f"  Closed So Far: {metrics['positions_closed']}")
    if metrics['last_position']:
        print(f"  Last Monitored: {metrics['last_position']}")
    if metrics['last_close']:
        print(f"  Last Close: {metrics['last_close']}")
    
    # Expected trades by cycle
    expected_ops = metrics['current_cycle'] * 4  # 4 pairs per cycle
    actual_opens = metrics['positions_open'] + metrics['positions_closed']
    print(f"\n📈 TRADE ACTIVITY")
    print(f"  Positions Evaluated: {expected_ops}")
    print(f"  Positions Opened: {actual_opens}")
    print(f"  Open Rate: {(actual_opens/expected_ops*100) if expected_ops > 0 else 0:.1f}%")
    
    # Health check
    print(f"\n🏥 SYSTEM HEALTH")
    if metrics['real_data_count'] > metrics['current_cycle'] * 2:
        print(f"  ✓ Real data being used consistently")
    if metrics['positions_open'] > 0 or metrics['positions_closed'] > 0:
        print(f"  ✓ Position monitoring is active")
    if metrics['current_cycle'] > 5:
        print(f"  ✓ Test progressing normally")
    
    print("\n" + "="*80)
    print(f"Last Update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80 + "\n")

if __name__ == "__main__":
    import os
    import sys
    
    try:
        while True:
            print_dashboard()
            time.sleep(5)  # Refresh every 5 seconds
    except KeyboardInterrupt:
        print("\n👋 Dashboard closed\n")
