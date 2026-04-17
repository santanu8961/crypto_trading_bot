#!/usr/bin/env python3
"""
Enhanced Paper Mode Test with Real Market Data Diagnostics

This script runs paper trading with enhanced logging to:
1. Show whether real or synthetic data is being used
2. Track all position entries and exits
3. Verify SL/TP logic is working correctly
4. Provide detailed P&L analysis
"""

import sys
import os
import argparse
import logging
import sqlite3
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config_new import Config
from src.trading_engine import TradingEngine
from src.logger import setup_logging


def setup_enhanced_logging(log_level):
    """Setup enhanced logging with diagnostic markers"""
    
    # Remove existing handlers
    logger = logging.getLogger()
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create logs directory if needed
    os.makedirs('logs', exist_ok=True)
    
    # Console handler with enhanced format
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    
    # File handler - main trading log
    file_handler = logging.FileHandler('logs/paper_trading_enhanced.log')
    file_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    file_handler.setLevel(logging.DEBUG)
    
    # Root logger config
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    return root_logger


def cleanup_database(db_path='data/trading_bot.db'):
    """Clear open positions from database before test"""
    try:
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM positions WHERE status='open'")
            conn.commit()
            conn.close()
            print(f"✓ Cleared open positions from {db_path}")
    except Exception as e:
        print(f"⚠️  Could not clean database: {e}")


def run_paper_trading_test(
    pairs: str = 'BTCINR,ETHINR,XRPINR,SOLINR',
    amount: float = 15000,
    cycles: int = 50,
    strategy: str = 'bollinger_adx',
    interval: int = 30,
    loglevel: str = 'DEBUG'
):
    """Run enhanced paper trading test"""
    
    print("\n" + "="*80)
    print("  ENHANCED PAPER TRADING TEST WITH REAL DATA DIAGNOSTICS")
    print("="*80)
    
    print(f"\nTest Configuration:")
    print(f"  Pairs: {pairs}")
    print(f"  Initial Amount: ₹{amount:,.2f}")
    print(f"  Cycles: {cycles}")
    print(f"  Strategy: {strategy}")
    print(f"  Interval (seconds between cycles): {interval}")
    print(f"  Log Level: {loglevel}")
    
    print(f"\nAPI Configuration:")
    print(f"  Base URL: {Config.BASE_URL}")
    print(f"  Public URL: {Config.PUBLIC_URL}")
    print(f"  API Key: {'✓ Set' if Config.COINDCX_API_KEY else '✗ NOT SET'}")
    print(f"  API Secret: {'✓ Set' if Config.COINDCX_API_SECRET else '✗ NOT SET'}")
    
    print(f"\nRisk Configuration:")
    print(f"  Risk per Trade: {Config.RISK_PER_TRADE*100:.1f}%")
    print(f"  Max Position Size: {Config.MAX_POSITION_SIZE*100:.1f}%")
    print(f"  Daily Loss Limit: {Config.DAILY_LOSS_LIMIT*100:.1f}%")
    print(f"  Weekly Loss Limit: {Config.WEEKLY_LOSS_LIMIT*100:.1f}%")
    print(f"  Monthly Loss Limit: {Config.MONTHLY_LOSS_LIMIT*100:.1f}%")
    
    # Setup logging
    setup_enhanced_logging(loglevel)
    logger = logging.getLogger('ENHANCED_TEST')
    
    # Clear database
    print(f"\nPreparing for test...")
    cleanup_database()
    
    # Create engine
    logger.info("="*80)
    logger.info("STARTING ENHANCED PAPER TRADING TEST")
    logger.info("="*80)
    logger.info(f"Pairs: {pairs}")
    logger.info(f"Amount: ₹{amount:,.2f}")
    logger.info(f"Cycles: {cycles}")
    logger.info(f"Strategy: {strategy}")
    
    try:
        # Create config with overrides
        config = Config()
        config.TRADING_PAIRS = pairs.split(',')
        config.STRATEGY = strategy
        
        # Create trading engine
        engine = TradingEngine(config, mode='paper', paper_balance=amount)
        
        # Initialize
        if not engine.initialize():
            logger.error("Failed to initialize trading engine")
            return False
        
        logger.info(f"✓ Trading engine initialized")
        logger.info(f"✓ Starting balance: ₹{engine.starting_balance:,.2f}")
        
        # Run trading cycles
        logger.info(f"\nStarting {cycles} trading cycles...")
        logger.info("Watch for these key diagnostics:")
        logger.info("  ✓ = REAL DATA (good)")
        logger.info("  ⚠️  = SYNTHETIC DATA (fallback)")
        logger.info("  [POS-MON] = Position monitoring events")
        logger.info("="*80)
        
        trades_opened = 0
        trades_closed = 0
        
        for cycle in range(cycles):
            logger.info(f"\n{'='*80}")
            logger.info(f"CYCLE {cycle + 1}/{cycles}")
            logger.info(f"{'='*80}")
            
            if not engine.execute_cycle():
                logger.warning(f"Cycle {cycle + 1} execution failed")
            
            # Sleep between cycles
            if cycle < cycles - 1:
                import time
                logger.debug(f"Waiting {interval}s before next cycle...")
                time.sleep(interval)
        
        # Summary
        logger.info("\n" + "="*80)
        logger.info("PAPER TRADING TEST COMPLETE")
        logger.info("="*80)
        
        # Get final stats
        final_equity = engine.portfolio.get_total_equity()
        pnl = final_equity - engine.starting_balance
        pnl_pct = (pnl / engine.starting_balance * 100) if engine.starting_balance else 0
        
        logger.info(f"Starting Balance: ₹{engine.starting_balance:,.2f}")
        logger.info(f"Final Equity: ₹{final_equity:,.2f}")
        logger.info(f"Realized P&L: ₹{pnl:,.2f} ({pnl_pct:+.2f}%)")
        logger.info(f"Cycles Completed: {engine.cycle_count}")
        
        # Position summary
        open_positions = engine.portfolio.get_open_positions()
        logger.info(f"\nOpen Positions: {len(open_positions)}")
        for market, pos in open_positions.items():
            logger.info(f"  {market}: {pos.side.upper()} {pos.quantity:.6f} @₹{pos.entry_price:,.2f}")
        
        logger.info("\n" + "="*80)
        logger.info("KEY METRICS FOR EVALUATION")
        logger.info("="*80)
        logger.info(f"Total Trades Opportunity: {engine.cycle_count * len(config.TRADING_PAIRS)}")
        logger.info(f"Open Positions at End: {len(open_positions)}")
        logger.info(f"Overall P&L: {pnl_pct:+.2f}%")
        
        if len(open_positions) == 0:
            logger.warning("⚠️  No positions open at end - are trades being closed?")
        if pnl_pct == 0:
            logger.warning("⚠️  Zero P&L - check position monitoring diagnostics")
        
        logger.info("\nDiagnostic Review Checklist:")
        logger.info("  [ ] Search log for '✓' entries (real data)")
        logger.info("  [ ] Search log for '⚠️  [FALLBACK]' (synthetic data)")
        logger.info("  [ ] Search log for '[POS-MON]' (position monitoring)")
        logger.info("  [ ] Count 'HIT TAKE-PROFIT' and 'HIT STOP-LOSS' events")
        logger.info("  [ ] Verify P&L calculation matches final equity")
        
        logger.info(f"\nFull logs saved to: logs/paper_trading_enhanced.log")
        logger.info(f"Diagnostic logs saved to: logs/trading_bot.log")
        
        return True
        
    except KeyboardInterrupt:
        logger.warning("Test interrupted by user")
        engine.shutdown()
        return False
    except Exception as e:
        logger.exception(f"Error during test: {e}")
        try:
            engine.shutdown()
        except:
            pass
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Enhanced Paper Trading Test with Real Data Diagnostics'
    )
    parser.add_argument(
        '--pairs',
        type=str,
        default='BTCINR,ETHINR,XRPINR,SOLINR',
        help='Trading pairs (comma-separated)'
    )
    parser.add_argument(
        '--amount',
        type=float,
        default=15000,
        help='Initial paper trading balance (₹)'
    )
    parser.add_argument(
        '--cycles',
        type=int,
        default=50,
        help='Number of trading cycles'
    )
    parser.add_argument(
        '--strategy',
        type=str,
        default='bollinger_adx',
        help='Trading strategy'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=30,
        help='Seconds between cycles'
    )
    parser.add_argument(
        '--loglevel',
        type=str,
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level'
    )
    
    args = parser.parse_args()
    
    success = run_paper_trading_test(
        pairs=args.pairs,
        amount=args.amount,
        cycles=args.cycles,
        strategy=args.strategy,
        interval=args.interval,
        loglevel=args.loglevel
    )
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
