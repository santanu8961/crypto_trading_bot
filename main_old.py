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
