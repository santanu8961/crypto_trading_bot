#!/usr/bin/env python3
"""
Live Trading Launcher - Clears stale DB positions, then starts live trading.

Usage:
    python run_live.py --amount=15000 --pairs=XRPINR --strategy=ema --cycles=1
    python run_live.py --amount=15000 --pairs=BTCINR,ETHINR --strategy=macd --cycles=10 --interval=60
"""

import argparse
import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "trading_bot.db")


def clear_stale_positions():
    """Delete all open positions from the database so live mode starts clean."""
    if not os.path.exists(DB_PATH):
        print("  No database found — starting fresh.")
        return 0

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT market, side, entry_price FROM positions WHERE status = 'open'")
    rows = cursor.fetchall()

    if rows:
        print(f"  Found {len(rows)} stale position(s):")
        for market, side, price in rows:
            print(f"    - {market} {side} @{price:,.2f}")
        cursor.execute("DELETE FROM positions WHERE status = 'open'")
        conn.commit()
        print(f"  Cleared all {len(rows)} stale position(s).")
    else:
        print("  No stale positions — DB is clean.")

    conn.close()
    return len(rows)


def load_environment():
    """Load environment variables from .env"""
    env_file = Path(".env")
    if not env_file.exists():
        print("  ERROR: .env file not found!")
        sys.exit(1)

    load_dotenv(env_file)

    api_key = os.getenv("COINDCX_API_KEY", "").strip()
    api_secret = os.getenv("COINDCX_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print("  ERROR: API credentials not set in .env")
        sys.exit(1)

    print(f"  API Key: {api_key[:8]}...{api_key[-4:]}")
    return api_key, api_secret


def safety_confirmation(amount):
    """2-step safety confirmation before trading"""
    print("\n  SAFETY CONFIRMATION - STEP 1 OF 2")
    print("  Type: I UNDERSTAND THE RISKS")
    confirm1 = input("  > ").strip()
    if confirm1.upper() != "I UNDERSTAND THE RISKS":
        print("\n  Cancelled.")
        sys.exit(0)

    print(f"\n  SAFETY CONFIRMATION - STEP 2 OF 2")
    print(f"  Type: START TRADING WITH {int(amount)}")
    confirm2 = input("  > ").strip()
    if confirm2.upper() != f"START TRADING WITH {int(amount)}":
        print("\n  Cancelled.")
        sys.exit(0)

    print("  Confirmed. Launching...\n")


def main():
    parser = argparse.ArgumentParser(description="Live Trading Launcher (clears DB first)")
    parser.add_argument("--amount", type=float, required=True, help="Trading capital in INR")
    parser.add_argument("--pairs", default="XRPINR", help="Trading pairs comma-separated")
    parser.add_argument("--strategy", default="ema",
                        choices=["mean_reversion", "momentum", "trend_following",
                                 "ema", "macd", "rsi", "bollinger_adx", "atr_breakout",
                                 "ichimoku", "ensemble"],
                        help="Strategy to use (default: ema)")
    parser.add_argument("--cycles", type=int, default=10, help="Number of cycles (default: 10)")
    parser.add_argument("--interval", type=int, default=60, help="Seconds between cycles (default: 60)")
    parser.add_argument("--loglevel", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    parser.add_argument("--skip-confirm", action="store_true", help="Skip safety confirmation")

    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("  LIVE TRADING LAUNCHER")
    print("=" * 60)

    # Step 1: Load env
    print("\n[1/3] Loading credentials...")
    load_environment()

    # Step 2: Clear stale DB positions
    print("\n[2/3] Clearing stale positions from DB...")
    clear_stale_positions()

    # Step 3: Show config & confirm
    print(f"\n[3/3] Configuration:")
    print(f"  Amount:   ₹{args.amount:,.0f}")
    print(f"  Pairs:    {args.pairs}")
    print(f"  Strategy: {args.strategy}")
    print(f"  Cycles:   {args.cycles}")
    print(f"  Interval: {args.interval}s")

    if not args.skip_confirm:
        safety_confirmation(args.amount)
    else:
        print("\n  WARNING: Skipping safety confirmation!\n")
        time.sleep(1)

    # Launch main.py --mode=live
    cmd = [
        sys.executable, "main.py",
        "--mode=live",
        f"--amount={args.amount}",
        f"--pairs={args.pairs}",
        f"--strategy={args.strategy}",
        f"--cycles={args.cycles}",
        f"--interval={args.interval}",
        f"--loglevel={args.loglevel}",
    ]

    print(f"  Executing: {' '.join(cmd)}\n")

    try:
        result = subprocess.run(cmd, check=False)
        sys.exit(result.returncode)
    except KeyboardInterrupt:
        print("\n  Trading interrupted by user")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n  ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
