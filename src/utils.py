"""Utility functions for trading bot"""
import logging
import json
import hashlib
import hmac
from datetime import datetime, timedelta
from typing import Dict, List, Any
import math


def setup_logging(log_file: str = "logs/trading_bot.log") -> logging.Logger:
    """Setup logging configuration"""
    import os
    
    # Create logs directory if it doesn't exist
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # Create logger
    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    
    # Add handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


def calculate_hmac_signature(message: str, secret: str) -> str:
    """Calculate HMAC-SHA256 signature"""
    return hmac.new(
        secret.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()


def get_timestamp_ms() -> int:
    """Get current timestamp in milliseconds"""
    return int(datetime.now().timestamp() * 1000)


def format_currency(value: float, decimals: int = 2) -> str:
    """Format currency value"""
    return f"${value:,.{decimals}f}"


def format_percentage(value: float, decimals: int = 2) -> str:
    """Format percentage value"""
    sign = "+" if value >= 0 else ""
    return f"{sign}{value:.{decimals}f}%"


def calculate_sharpe_ratio(returns: List[float], risk_free_rate: float = 0.02) -> float:
    """Calculate Sharpe ratio"""
    if not returns or len(returns) < 2:
        return 0.0
    
    import numpy as np
    
    annual_return = np.mean(returns) * 252
    annual_volatility = np.std(returns) * math.sqrt(252)
    
    if annual_volatility == 0:
        return 0.0
    
    return (annual_return - risk_free_rate) / annual_volatility


def calculate_max_drawdown(returns: List[float]) -> float:
    """Calculate maximum drawdown"""
    if not returns or len(returns) < 2:
        return 0.0
    
    import numpy as np
    
    cumulative = np.cumprod(1 + np.array(returns))
    running_max = np.maximum.accumulate(cumulative)
    drawdown = (cumulative - running_max) / running_max
    
    return np.min(drawdown)


def calculate_win_rate(trades: List[Dict[str, Any]]) -> float:
    """Calculate win rate from trades"""
    if not trades:
        return 0.0
    
    winning_trades = sum(1 for t in trades if t.get('pnl', 0) > 0)
    return (winning_trades / len(trades)) * 100


def format_time_duration(seconds: int) -> str:
    """Format time duration in human-readable format"""
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes}m"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours}h"
    else:
        days = seconds // 86400
        return f"{days}d"


def validate_api_credentials(api_key: str, api_secret: str) -> bool:
    """Validate API credentials format"""
    if not api_key or not api_secret:
        return False
    
    # Check minimum length
    if len(api_key) < 10 or len(api_secret) < 10:
        return False
    
    return True


def parse_trading_pair(pair: str) -> tuple:
    """Parse trading pair into base and quote"""
    # Examples: BTCUSD, ETHUSD, XRPUSD, LTCUSD
    if pair.endswith('USD'):
        base = pair[:-3]
        quote = 'USD'
    elif pair.endswith('INR'):
        base = pair[:-3]
        quote = 'INR'
    else:
        # Default assumption
        base = pair[:-3] if len(pair) > 3 else pair
        quote = 'USD'
    
    return base, quote


def round_to_precision(value: float, precision: int = 8) -> float:
    """Round value to specified decimal precision"""
    if precision < 0:
        return value
    
    multiplier = 10 ** precision
    return round(value * multiplier) / multiplier


def get_trading_hours_remaining() -> int:
    """Get trading hours remaining in the day (0-24)"""
    now = datetime.now()
    end_of_day = now.replace(hour=23, minute=59, second=59)
    remaining = (end_of_day - now).total_seconds() / 3600
    return max(0, int(remaining))


def is_market_open() -> bool:
    """Check if crypto markets are open (24/7)"""
    return True  # Crypto markets are always open


def log_trade_execution(logger: logging.Logger, trade: Dict[str, Any]):
    """Log trade execution details"""
    logger.info(f"Trade Executed:")
    logger.info(f"  Pair: {trade.get('pair')}")
    logger.info(f"  Side: {trade.get('side')}")
    logger.info(f"  Quantity: {trade.get('quantity')}")
    logger.info(f"  Price: {trade.get('price')}")
    logger.info(f"  Stop Loss: {trade.get('stop_loss')}")
    logger.info(f"  Take Profit: {trade.get('take_profit')}")
    logger.info(f"  Risk/Reward: {trade.get('risk_reward_ratio'):.2f}x")
