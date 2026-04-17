"""
Crypto Trading Bot - Main Entry Point

Usage:
    python main.py --mode=paper --cycles=100
    python main.py --mode=backtest --data=3years
    python main.py --mode=live --amount=5000
"""

import argparse
import sys
import logging
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config_new import Config
from src.logger import setup_logging
from src.trading_engine import TradingEngine
from src.exceptions import TradingBotException

logger = logging.getLogger(__name__)


def main():
    """Main entry point"""
    
    # Parse arguments
    parser = argparse.ArgumentParser(description='Crypto Trading Bot')
    parser.add_argument('--mode', default='paper', choices=['paper', 'live', 'backtest'],
                       help='Trading mode (default: paper)')
    parser.add_argument('--cycles', type=int, default=100,
                       help='Number of cycles to run (default: 100)')
    parser.add_argument('--pairs', default='BTCINR,ETHINR',
                       help='Trading pairs comma-separated (e.g., BTCINR,ETHINR,XRPINR)')
    parser.add_argument('--strategy', default='mean_reversion',
                       choices=['mean_reversion', 'momentum', 'trend_following',
                                'ema', 'macd', 'rsi', 'bollinger_adx', 'atr_breakout',
                                'ichimoku', 'ensemble'],
                       help='Strategy to use')
    parser.add_argument('--amount', type=float, default=None,
                       help='(DEPRECATED) Hardcoded amount for live trading - Bot now fetches real balance from CoinDCX automatically')
    parser.add_argument('--data', default='1year',
                       help='Backtest data period (1year, 3years, etc)')
    parser.add_argument('--interval', type=int, default=60,
                       help='Seconds between cycles (default: 60)')
    parser.add_argument('--loglevel', default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Logging level')
    parser.add_argument('--micro', action='store_true',
                       help='Enable micro-trade mode (lower TP for higher-frequency micro trades)')
    parser.add_argument('--micro-tp', type=float, default=None,
                       help='Micro TP percent (e.g., 1.5 for 1.5%%). If set, overrides env/config')
    parser.add_argument('--micro-sl', type=float, default=None,
                       help='Micro SL percent (e.g., 1.0 for 1%%). If set, overrides env/config')
    parser.add_argument('--skip-confirm', action='store_true',
                       help='Skip confirmation prompts (for supervisor mode)')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(log_level=args.loglevel)
    logger.info("="*70)
    logger.info("CRYPTO TRADING BOT - INITIALIZED")
    logger.info("="*70)
    
    try:
        # Load configuration
        logger.info("Loading configuration...")
        config = Config()
        config.validate()
        
        # Override with command-line args
        config.STRATEGY = args.strategy
        config.TRADING_PAIRS = args.pairs.split(',')

        # Micro trading CLI overrides
        if args.micro:
            config.MICRO_TRADING_ENABLED = True
        if args.micro_tp is not None:
            # CLI expects percent (e.g., 1.5) -> convert to fraction
            config.MICRO_TP_PCT = float(args.micro_tp) / 100.0
        if args.micro_sl is not None:
            config.MICRO_SL_PCT = float(args.micro_sl) / 100.0
        
        logger.info(f"Mode: {args.mode}")
        logger.info(f"Strategy: {config.STRATEGY}")
        logger.info(f"Pairs: {', '.join(config.TRADING_PAIRS)}")
        
        # Mode-specific handling
        if args.mode == 'paper':
            logger.info(f"Running PAPER trading for {args.cycles} cycles...")
            paper_balance = args.amount if args.amount else float(os.getenv('PAPER_BALANCE', '500000'))
            print(f"\n📊 Starting Paper Trading: {args.cycles} cycles on {', '.join(config.TRADING_PAIRS)}", flush=True)
            print(f"   Starting Balance: ₹{paper_balance:,.0f}", flush=True)
            print(f"   Risk per Trade: {config.RISK_PER_TRADE*100:.1f}%", flush=True)
            print(f"   Max Position: {config.MAX_POSITION_SIZE*100:.1f}%", flush=True)
            print(f"   Cycle Interval: {args.interval}s\n", flush=True)
            
            # Initialize engine
            engine = TradingEngine(config, mode='paper', paper_balance=paper_balance)
            
            if not engine.initialize():
                logger.error("Engine initialization failed")
                return 1
            
            # Run trading cycles
            engine.run_cycles(args.cycles, interval=args.interval)
            print("\n✅ Paper Trading Complete!\n", flush=True)
            
        elif args.mode == 'live':
            logger.warning("="*70)
            logger.warning("🚨 LIVE TRADING MODE - REAL MONEY AT RISK 🚨")
            logger.warning("="*70)
            
            # Detailed confirmation for live trading
            print("\n" + "="*70)
            print("⚠️  LIVE TRADING CONFIRMATION")
            print("="*70)
            print(f"\nYou are about to START REAL MONEY TRADING")
            print(f"  Bot will fetch your REAL account balance from CoinDCX")
            print(f"  Pair: {args.pairs}")
            print(f"  Strategy: {config.STRATEGY}")
            print(f"  Risk per Trade: {config.RISK_PER_TRADE*100:.1f}%")
            print(f"  Max Position: {config.MAX_POSITION_SIZE*100:.1f}%")
            print(f"\n⚠️  THIS WILL PLACE REAL ORDERS ON COINDCX")
            print(f"⚠️  YOU CAN LOSE MONEY")
            print("="*70)
            
            # Double confirmation (skip if --skip-confirm)
            if args.skip_confirm:
                logger.info("✅ Skipping confirmation prompts (supervisor mode)")
            else:
                print("\nType 'I UNDERSTAND THE RISKS' to continue:")
                confirm1 = input("> ").strip()
                if confirm1 != 'I UNDERSTAND THE RISKS':
                    logger.info("Live trading cancelled")
                    print("✅ Live trading was NOT started\n")
                    return 0
                
                print(f"\nType 'START LIVE TRADING' to confirm:")
                confirm2 = input("> ").strip()
                if confirm2.upper() != 'START LIVE TRADING':
                    logger.info("Live trading cancelled at final confirmation")
                print("✅ Live trading was NOT started\n")
                return 0
            
            print("\n🚀 STARTING LIVE TRADING...\n")
            
            # Initialize engine in live mode - Will fetch real balance from CoinDCX
            engine = TradingEngine(config, mode='live')

            if not engine.initialize():
                logger.error("Engine initialization failed")
                return 1

            # Run with confirmation prompts; ensure we honor the CLI --interval
            engine.run_cycles(args.cycles, interval=args.interval)
            
        elif args.mode == 'backtest':
            logger.info(f"Running BACKTEST with {args.data} of data...")
            logger.info("(Backtest functionality to be implemented)")
            
            # Placeholder for backtest implementation
            logger.error("Backtest mode not yet implemented")
            return 1
        
        logger.info("="*70)
        logger.info("Trading bot finished successfully")
        logger.info("="*70)
        return 0
        
    except TradingBotException as e:
        logger.error(f"Trading error: {e}")
        return 1
    except KeyboardInterrupt:
        logger.warning("\nInterrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
