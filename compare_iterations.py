#!/usr/bin/env python3
"""
Compare all trading strategies across multiple iterations.
Tests 8 strategies (3 basic + 5 advanced) with 5 iterations each.
"""

import subprocess
import re
import sys
from pathlib import Path

STRATEGIES = [
    'mean_reversion',
    'momentum',
    'trend_following',
    'ema',
    'macd',
    'rsi',
    'bollinger_adx',
    'ichimoku',
    'ensemble',
]

ITERATIONS = 5
CYCLES = 20

print("\n" + "="*90)
print("STRATEGY COMPARISON: ALL STRATEGIES × 5 ITERATIONS")
print("="*90)
print(f"Testing {len(STRATEGIES)} strategies with {ITERATIONS} iterations of {CYCLES} cycles each\n")

all_results = {}

for strat in STRATEGIES:
    strat_results = []
    
    for iteration in range(1, ITERATIONS + 1):
        cmd = f"python main.py --mode=paper --cycles={CYCLES} --pairs=BTCINR --strategy={strat} --loglevel=WARNING"
        
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True,
            cwd="/Users/santanuroy/crypto_trading_bot",
            timeout=120
        )
        
        output = result.stdout + result.stderr
        
        # Extract P&L values
        pnl_values = re.findall(r'P&L: ([+\-]?[\d\.]+)', output)
        pnl_values = [float(x) for x in pnl_values]
        
        sl_hits = len(re.findall(r'HIT SL:', output))
        tp_hits = len(re.findall(r'HIT TP:', output))
        
        total_pnl = sum(pnl_values) if pnl_values else 0
        wins = len([x for x in pnl_values if x > 0])
        losses = len([x for x in pnl_values if x < 0])
        total_trades = wins + losses
        win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
        
        strat_results.append({
            'trades': total_trades,
            'wins': wins,
            'losses': losses,
            'win_rate': win_rate,
            'pnl': total_pnl,
            'tp_hits': tp_hits,
            'sl_hits': sl_hits,
        })
    
    all_results[strat] = strat_results
    
    # Print per-strategy summary
    total_trades = sum(r['trades'] for r in strat_results)
    total_wins = sum(r['wins'] for r in strat_results)
    total_losses = sum(r['losses'] for r in strat_results)
    total_pnl = sum(r['pnl'] for r in strat_results)
    avg_win_rate = (total_wins / total_trades * 100) if total_trades > 0 else 0
    
    status = "✅" if total_pnl > 0 else "❌"
    print(f"  {status} {strat:20s}  Trades:{total_trades:3d}  Wins:{total_wins:3d}  WR:{avg_win_rate:5.1f}%  P&L: ₹{total_pnl:>10,.2f}")

# Print comprehensive comparison table
print("\n" + "="*90)
print("COMPREHENSIVE RESULTS")
print("="*90)
print(f"\n{'Strategy':<20} {'Trades':>7} {'Wins':>5} {'Losses':>7} {'Win%':>6} {'Total P&L':>12} {'Avg/Trade':>10} {'TP':>4} {'SL':>4}")
print("─"*90)

strategy_rankings = []

for strat, results in all_results.items():
    total_trades = sum(r['trades'] for r in results)
    total_wins = sum(r['wins'] for r in results)
    total_losses = sum(r['losses'] for r in results)
    total_pnl = sum(r['pnl'] for r in results)
    total_tp = sum(r['tp_hits'] for r in results)
    total_sl = sum(r['sl_hits'] for r in results)
    avg_win_rate = (total_wins / total_trades * 100) if total_trades > 0 else 0
    avg_per_trade = total_pnl / total_trades if total_trades > 0 else 0
    
    strategy_rankings.append((strat, total_pnl, avg_win_rate, total_trades))
    
    status = "✅" if total_pnl > 0 else "❌"
    print(f"{status} {strat:<18} {total_trades:>7} {total_wins:>5} {total_losses:>7} {avg_win_rate:>5.1f}% {total_pnl:>12,.2f} {avg_per_trade:>10,.2f} {total_tp:>4} {total_sl:>4}")

# Rankings
print("\n" + "="*90)
print("STRATEGY RANKINGS (by Total P&L)")
print("="*90)

strategy_rankings.sort(key=lambda x: x[1], reverse=True)
for rank, (name, pnl, wr, trades) in enumerate(strategy_rankings, 1):
    medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else "  "
    print(f"  {medal} #{rank} {name:<20} P&L: ₹{pnl:>10,.2f}  WR: {wr:>5.1f}%  Trades: {trades}")

# Best strategy recommendation
best = strategy_rankings[0]
print(f"\n{'='*90}")
print(f"RECOMMENDATION: Use '{best[0]}' strategy (P&L: ₹{best[1]:,.2f}, Win Rate: {best[2]:.1f}%)")
print(f"{'='*90}")
