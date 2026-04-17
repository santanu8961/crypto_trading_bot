"""Real Data Backtest - Walk through CoinDCX historical candles

Fetches real candles from CoinDCX, then simulates trading by walking
through them one by one, generating signals and checking SL/TP.

Usage:
    python backtest_real_data.py                     # Run all strategies
    python backtest_real_data.py --strategy macd     # Run one strategy
    python backtest_real_data.py --interval 1h       # Use 1h candles
"""

import sys
import argparse
import json
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import requests
from src.market_data import MarketDataAnalyzer, MarketData
from src.api_client import CoinDCXClient
from src.strategy import Signal, get_strategy


# ==================== CONFIG ====================

PAIR = 'BTCINR'
CANDLE_PAIR = 'I-BTC_INR'
PAPER_BALANCE = 500_000  # INR
RISK_PERCENT = 0.05      # 5% risk per trade
WARMUP = 100             # Candles needed for indicator warmup

STRATEGIES = [
    'mean_reversion', 'momentum', 'trend_following',
    'ema', 'macd', 'rsi', 'bollinger_adx', 'atr_breakout',
    'ichimoku', 'ensemble'
]


# ==================== DATA FETCH ====================

def fetch_real_candles(interval: str = '4h', limit: int = 500) -> list:
    """Fetch real candles from CoinDCX public API"""
    url = f"https://public.coindcx.com/market_data/candles?pair={CANDLE_PAIR}&interval={interval}&limit={limit}"
    print(f"Fetching {limit} candles ({interval}) from CoinDCX...", flush=True)
    
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    
    if not data:
        print("ERROR: No candle data returned from API")
        sys.exit(1)
    
    candles = []
    for c in data:
        candles.append(MarketData(
            timestamp=int(c['time']),
            open_price=float(c['open']),
            high=float(c['high']),
            low=float(c['low']),
            close=float(c['close']),
            volume=float(c['volume'])
        ))
    
    candles.sort(key=lambda x: x.timestamp)
    
    first_dt = datetime.fromtimestamp(candles[0].timestamp / 1000)
    last_dt = datetime.fromtimestamp(candles[-1].timestamp / 1000)
    print(f"Got {len(candles)} candles: {first_dt:%Y-%m-%d %H:%M} → {last_dt:%Y-%m-%d %H:%M}")
    print(f"Price range: ₹{min(c.low for c in candles):,.0f} - ₹{max(c.high for c in candles):,.0f}")
    
    return candles


# ==================== BACKTEST ENGINE ====================

def run_backtest(candles: list, strategy_name: str, verbose: bool = False) -> dict:
    """
    Walk through candles and simulate trading with a given strategy.
    
    Uses a sliding window of WARMUP candles for indicator calculation.
    Generates signals and checks SL/TP against actual candle high/low.
    """
    # Create analyzer with a dummy client (we'll monkeypatch fetch)
    api_client = CoinDCXClient("", "")
    analyzer = MarketDataAnalyzer(api_client)
    
    # State
    balance = PAPER_BALANCE
    position = None  # {side, entry_price, quantity, sl, tp, entry_candle}
    trades = []
    signals_generated = 0
    hold_signals = 0
    
    # Walk through candles starting after warmup
    tradeable_candles = len(candles) - WARMUP
    
    for i in range(WARMUP, len(candles)):
        window = candles[i - WARMUP:i + 1]  # Last WARMUP+1 candles
        current_candle = candles[i]
        candle_num = i - WARMUP + 1
        
        # ---- CHECK OPEN POSITION AGAINST CURRENT CANDLE ----
        if position is not None:
            closed = False
            
            if position['side'] == 'buy':
                # Check SL hit (price went below stop loss)
                if current_candle.low <= position['sl']:
                    pnl = (position['sl'] - position['entry_price']) * position['quantity']
                    trades.append({
                        'side': 'BUY', 'entry': position['entry_price'],
                        'exit': position['sl'], 'pnl': pnl, 'reason': 'SL',
                        'candles_held': candle_num - position['entry_candle']
                    })
                    balance += pnl
                    if verbose:
                        print(f"  Candle {candle_num}: BUY SL hit @₹{position['sl']:,.0f}, P&L: ₹{pnl:,.0f}")
                    position = None
                    closed = True
                # Check TP hit (price went above take profit)
                elif current_candle.high >= position['tp']:
                    pnl = (position['tp'] - position['entry_price']) * position['quantity']
                    trades.append({
                        'side': 'BUY', 'entry': position['entry_price'],
                        'exit': position['tp'], 'pnl': pnl, 'reason': 'TP',
                        'candles_held': candle_num - position['entry_candle']
                    })
                    balance += pnl
                    if verbose:
                        print(f"  Candle {candle_num}: BUY TP hit @₹{position['tp']:,.0f}, P&L: +₹{pnl:,.0f}")
                    position = None
                    closed = True
                    
            elif position['side'] == 'sell':
                # Check SL hit (price went above stop loss)  
                if current_candle.high >= position['sl']:
                    pnl = (position['entry_price'] - position['sl']) * position['quantity']
                    trades.append({
                        'side': 'SELL', 'entry': position['entry_price'],
                        'exit': position['sl'], 'pnl': pnl, 'reason': 'SL',
                        'candles_held': candle_num - position['entry_candle']
                    })
                    balance += pnl
                    if verbose:
                        print(f"  Candle {candle_num}: SELL SL hit @₹{position['sl']:,.0f}, P&L: ₹{pnl:,.0f}")
                    position = None
                    closed = True
                # Check TP hit (price went below take profit)
                elif current_candle.low <= position['tp']:
                    pnl = (position['entry_price'] - position['tp']) * position['quantity']
                    trades.append({
                        'side': 'SELL', 'entry': position['entry_price'],
                        'exit': position['tp'], 'pnl': pnl, 'reason': 'TP',
                        'candles_held': candle_num - position['entry_candle']
                    })
                    balance += pnl
                    if verbose:
                        print(f"  Candle {candle_num}: SELL TP hit @₹{position['tp']:,.0f}, P&L: +₹{pnl:,.0f}")
                    position = None
                    closed = True
            
            if not closed:
                continue  # Skip signal generation while position is open
        
        # ---- GENERATE SIGNAL ----
        # Monkeypatch fetch to return our windowed candles
        original_fetch = MarketDataAnalyzer.fetch_candlesticks
        MarketDataAnalyzer.fetch_candlesticks = lambda self, pair, interval='1h', limit=200: window
        
        try:
            strategy = get_strategy(strategy_name, analyzer, PAIR)
            signal_obj = strategy.generate_signal('1h')
        finally:
            MarketDataAnalyzer.fetch_candlesticks = original_fetch
        
        if not signal_obj or signal_obj.signal == Signal.HOLD:
            hold_signals += 1
            continue
        
        signals_generated += 1
        
        # ---- OPEN POSITION ----
        entry_price = signal_obj.entry_price
        sl_price = signal_obj.stop_loss_price
        tp_price = signal_obj.take_profit_price
        
        # Position sizing: risk RISK_PERCENT of balance
        risk_amount = balance * RISK_PERCENT
        sl_distance = abs(entry_price - sl_price)
        if sl_distance == 0:
            continue
        quantity = risk_amount / sl_distance
        notional = quantity * entry_price
        
        # Cap position at 25% of balance  
        if notional > balance * 0.25:
            quantity = (balance * 0.25) / entry_price
        
        side = 'buy' if signal_obj.signal == Signal.BUY else 'sell'
        position = {
            'side': side,
            'entry_price': entry_price,
            'quantity': quantity,
            'sl': sl_price,
            'tp': tp_price,
            'entry_candle': candle_num
        }
        
        if verbose:
            print(f"  Candle {candle_num}: {side.upper()} @₹{entry_price:,.0f} | SL: ₹{sl_price:,.0f} | TP: ₹{tp_price:,.0f}")
    
    # Force-close any open position at last candle price
    if position is not None:
        last_price = candles[-1].close
        if position['side'] == 'buy':
            pnl = (last_price - position['entry_price']) * position['quantity']
        else:
            pnl = (position['entry_price'] - last_price) * position['quantity']
        trades.append({
            'side': position['side'].upper(), 'entry': position['entry_price'],
            'exit': last_price, 'pnl': pnl, 'reason': 'END',
            'candles_held': tradeable_candles - position['entry_candle']
        })
        balance += pnl
    
    # ---- CALCULATE METRICS ----
    total_trades = len(trades)
    tp_hits = sum(1 for t in trades if t['reason'] == 'TP')
    sl_hits = sum(1 for t in trades if t['reason'] == 'SL')
    end_closes = sum(1 for t in trades if t['reason'] == 'END')
    wins = sum(1 for t in trades if t['pnl'] > 0)
    losses = sum(1 for t in trades if t['pnl'] <= 0)
    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
    total_pnl = sum(t['pnl'] for t in trades)
    pnl_pct = (total_pnl / PAPER_BALANCE) * 100
    avg_candles_held = (sum(t['candles_held'] for t in trades) / total_trades) if total_trades > 0 else 0
    
    gross_wins = sum(t['pnl'] for t in trades if t['pnl'] > 0)
    gross_losses = abs(sum(t['pnl'] for t in trades if t['pnl'] <= 0))
    profit_factor = (gross_wins / gross_losses) if gross_losses > 0 else float('inf') if gross_wins > 0 else 0
    
    return {
        'strategy': strategy_name,
        'total_trades': total_trades,
        'tp_hits': tp_hits,
        'sl_hits': sl_hits,
        'end_closes': end_closes,
        'wins': wins,
        'losses': losses,
        'win_rate': win_rate,
        'total_pnl': total_pnl,
        'pnl_percent': pnl_pct,
        'final_balance': balance,
        'profit_factor': profit_factor,
        'signals_generated': signals_generated,
        'hold_signals': hold_signals,
        'avg_candles_held': avg_candles_held,
        'trades': trades
    }


# ==================== DISPLAY ====================

def print_results(results: list, interval: str, num_candles: int):
    """Print formatted comparison table"""
    
    print(f"\n{'='*90}")
    print(f"  REAL DATA BACKTEST RESULTS — {num_candles} candles ({interval})")
    print(f"  Starting Balance: ₹{PAPER_BALANCE:,.0f}")
    print(f"{'='*90}")
    
    # Sort by P&L descending
    results.sort(key=lambda r: r['total_pnl'], reverse=True)
    
    # Header
    print(f"\n{'Strategy':<18} {'Trades':>6} {'Win%':>6} {'TP':>4} {'SL':>4} "
          f"{'P&L':>12} {'P&L%':>7} {'PF':>6} {'Avg Hold':>9}")
    print("-" * 90)
    
    for r in results:
        pnl_str = f"₹{r['total_pnl']:>+,.0f}"
        pnl_pct_str = f"{r['pnl_percent']:>+.2f}%"
        pf_str = f"{r['profit_factor']:.2f}" if r['profit_factor'] != float('inf') else "∞"
        hold_str = f"{r['avg_candles_held']:.1f}"
        
        # Color indicator
        indicator = "✅" if r['total_pnl'] > 0 else "❌" if r['total_pnl'] < 0 else "➖"
        
        print(f"{indicator} {r['strategy']:<16} {r['total_trades']:>6} {r['win_rate']:>5.1f}% "
              f"{r['tp_hits']:>4} {r['sl_hits']:>4} {pnl_str:>12} {pnl_pct_str:>7} "
              f"{pf_str:>6} {hold_str:>9}")
    
    print("-" * 90)
    
    # Best strategy
    best = results[0]
    worst = results[-1]
    print(f"\n🏆 Best:  {best['strategy']} — ₹{best['total_pnl']:+,.0f} ({best['pnl_percent']:+.2f}%) | {best['win_rate']:.1f}% win rate")
    print(f"💀 Worst: {worst['strategy']} — ₹{worst['total_pnl']:+,.0f} ({worst['pnl_percent']:+.2f}%) | {worst['win_rate']:.1f}% win rate")
    
    # Profitable count
    profitable = sum(1 for r in results if r['total_pnl'] > 0)
    print(f"\n📊 {profitable}/{len(results)} strategies profitable on real data")


def print_trade_log(result: dict):
    """Print detailed trade log for a strategy"""
    print(f"\n--- Trade Log: {result['strategy']} ---")
    for i, t in enumerate(result['trades'], 1):
        emoji = "✅" if t['pnl'] > 0 else "❌"
        print(f"  {i:>2}. {emoji} {t['side']:<4} Entry: ₹{t['entry']:>12,.0f} → "
              f"Exit: ₹{t['exit']:>12,.0f} | {t['reason']:<3} | "
              f"P&L: ₹{t['pnl']:>+10,.0f} | {t['candles_held']} candles")


# ==================== MAIN ====================

def main():
    parser = argparse.ArgumentParser(description='Real Data Backtest')
    parser.add_argument('--strategy', default=None, help='Single strategy to test')
    parser.add_argument('--interval', default='4h', choices=['1h', '4h', '1d'],
                       help='Candle interval (default: 4h → ~33 days)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Show trade-by-trade output')
    args = parser.parse_args()
    
    # Fetch real candles
    candles = fetch_real_candles(interval=args.interval)
    
    if len(candles) < WARMUP + 10:
        print(f"ERROR: Need at least {WARMUP + 10} candles, got {len(candles)}")
        sys.exit(1)
    
    tradeable = len(candles) - WARMUP
    print(f"Tradeable candles: {tradeable} (after {WARMUP} warmup)")
    
    # Select strategies
    strategies = [args.strategy] if args.strategy else STRATEGIES
    
    # Run backtests
    results = []
    for strat in strategies:
        print(f"\nBacktesting: {strat}...", end=" ", flush=True)
        result = run_backtest(candles, strat, verbose=args.verbose)
        results.append(result)
        print(f"{result['total_trades']} trades, ₹{result['total_pnl']:+,.0f} "
              f"({result['pnl_percent']:+.2f}%)")
    
    # Print comparison
    print_results(results, args.interval, len(candles))
    
    # If single strategy, show trade log
    if args.strategy and results:
        print_trade_log(results[0])


if __name__ == '__main__':
    main()
