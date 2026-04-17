#!/usr/bin/env python
"""
Crypto Trading Bot - Main Entry Point
Coordinates all components for live trading
"""
import asyncio
import logging
import argparse
from pathlib import Path

# Add src to path
import sys
sys.path.insert(0, str(Path(__file__).parent))

from src.config import Config
from src.api_client import CoinDCXClient
from src.order_manager import OrderManager
from src.risk_manager import RiskManager
from src.market_data import MarketDataAnalyzer
from src.portfolio_manager import PortfolioManager
from src.websocket_handler import WebSocketManager
from src.trading_engine import TradingEngine
from src.strategy import MeanReversionStrategy
from src.utils import setup_logging

logger = logging.getLogger(__name__)

async def main():
    """Main entry point for trading bot"""
    
    # Parse arguments
    parser = argparse.ArgumentParser(description="Crypto Trading Bot")
    parser.add_argument("--mode", choices=["test", "live", "prod"], default="test",
                       help="Trading mode: test (small), live (real), prod (full)")
    parser.add_argument("--pairs", type=str, default="BTCUSD,ETHUSD",
                       help="Trading pairs (comma-separated)")
    parser.add_argument("--interval", type=str, default="1h",
                       help="Candle interval (1m, 5m, 1h, 4h, 1d)")
    parser.add_argument("--cycle-interval", type=int, default=300,
                       help="Seconds between trading cycles")
    parser.add_argument("--amount", type=float, default=1000,
                       help="Starting account equity in USD")
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging()
    logger.info("=" * 60)
    logger.info(f"🚀 Starting Crypto Trading Bot - Mode: {args.mode.upper()}")
    logger.info("=" * 60)
    
    try:
        # Validate configuration
        Config.validate()
        logger.info("✓ Configuration validated")
        
        # Parse trading pairs
        pairs = [p.strip() for p in args.pairs.split(",")]
        logger.info(f"✓ Trading pairs: {pairs}")
        
        # Create strategy
        strategy = MeanReversionStrategy(market=pairs[0])
        logger.info(f"✓ Strategy loaded: Mean Reversion")
        
        # Create trading engine
        engine = TradingEngine(strategy)
        logger.info("✓ Trading engine initialized")
        
        # Run bot
        mode_msg = {
            'test': '(TEST MODE - Small amounts)',
            'live': '(LIVE MODE - Real trading)',
            'prod': '(PRODUCTION MODE - Full deployment)'
        }
        
        logger.info(f"\n📊 Starting trading cycle {mode_msg[args.mode]}")
        logger.info(f"   Pairs: {', '.join(pairs)}")
        logger.info(f"   Interval: {args.interval}")
        logger.info(f"   Cycle: Every {args.cycle_interval} seconds")
        logger.info(f"   Initial Equity: ${args.amount:,.2f}\n")
        
        # Run engine
        await engine.run(
            markets=pairs,
            interval=args.interval,
            cycle_interval=args.cycle_interval
        )
        
    except KeyboardInterrupt:
        logger.info("\n⏹️  Bot stopped by user")
    except Exception as e:
        logger.critical(f"❌ Fatal error: {e}", exc_info=True)
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
