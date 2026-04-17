"""Configuration management with environment variables and validation"""
import os
from pathlib import Path
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)


class Config:
    """
    Central configuration management
    Loads from: .env file → environment variables → defaults
    """
    
    # Load .env file
    env_file = Path(__file__).parent.parent / ".env"
    if env_file.exists():
        load_dotenv(env_file)
        logger.info(f"Loaded .env from {env_file}")
    
    # ===== API CONFIGURATION =====
    COINDCX_API_KEY = os.getenv("COINDCX_API_KEY", "")
    COINDCX_API_SECRET = os.getenv("COINDCX_API_SECRET", "")
    API_TIMEOUT = int(os.getenv("API_TIMEOUT", "10"))
    API_MAX_RETRIES = int(os.getenv("API_MAX_RETRIES", "3"))
    
    # API Endpoints
    BASE_URL = "https://apigw.coindcx.com"  # UPDATED: Using correct gateway
    PUBLIC_URL = "https://public.coindcx.com"
    WEBSOCKET_URL = "wss://stream.coindcx.com"
    
    # CoinDCX Minimum Order Values
    MIN_NOTIONAL_VALUES = {
        'INR': 3600,
        'USDT': 10,
        'default': 100
    }
    
    @staticmethod
    def get_min_notional(pair: str) -> float:
        """Get minimum notional value for a trading pair"""
        if pair.endswith('INR'):
            return Config.MIN_NOTIONAL_VALUES['INR']
        elif pair.endswith('USDT'):
            return Config.MIN_NOTIONAL_VALUES['USDT']
        return Config.MIN_NOTIONAL_VALUES['default']
    
    # ===== TRADING CONFIGURATION =====
    TRADING_MODE = os.getenv("TRADING_MODE", "paper")  # paper, live, backtest
    TRADING_PAIRS = os.getenv("TRADING_PAIRS", "ETHINR,XRPINR,SOLINR").split(",")  # Removed BTCINR (too expensive for ₹12k account)
    INITIAL_BALANCE = float(os.getenv("INITIAL_BALANCE", "12000"))  # Default ₹12k for small account
    
    # ===== STRATEGY CONFIGURATION =====
    STRATEGY = os.getenv("STRATEGY", "mean_reversion")  # mean_reversion, momentum, trend_following
    INDICATOR_PERIODS = {
        'sma_short': int(os.getenv("SMA_SHORT", "20")),
        'sma_long': int(os.getenv("SMA_LONG", "50")),
        'ema_fast': int(os.getenv("EMA_FAST", "12")),
        'ema_slow': int(os.getenv("EMA_SLOW", "26")),
        'rsi_period': int(os.getenv("RSI_PERIOD", "14")),
        'atr_period': int(os.getenv("ATR_PERIOD", "14")),
    }
    
    # ===== RISK MANAGEMENT =====
    RISK_PER_TRADE = float(os.getenv("RISK_PER_TRADE", "0.30"))  # 30% per trade (₹3,600 = ₹12k × 30%, meets ₹3,600 minimum for 3 pairs)
    MAX_POSITION_SIZE = float(os.getenv("MAX_POSITION_SIZE", "0.10"))  # 10% equity max (CRITICAL ADJUSTMENT from 25%)
    MAX_POSITIONS = int(os.getenv("MAX_POSITIONS", "10"))
    MAX_SAME_DIRECTION = int(os.getenv("MAX_SAME_DIRECTION", "5"))
    MAX_ORDERS_PER_MARKET = int(os.getenv("MAX_ORDERS_PER_MARKET", "25"))
    
    MIN_SL_DISTANCE = float(os.getenv("MIN_SL_DISTANCE", "0.01"))  # 1% minimum stop-loss
    MIN_MARGIN_RATIO = float(os.getenv("MIN_MARGIN_RATIO", "1.5"))  # Liquidation at 1.0x
    LIQUIDATION_BUFFER = float(os.getenv("LIQUIDATION_BUFFER", "0.20"))  # 20% buffer
    MAX_LEVERAGE = float(os.getenv("MAX_LEVERAGE", "5.0"))
    
    DAILY_LOSS_LIMIT = float(os.getenv("DAILY_LOSS_LIMIT", "0.05"))  # 5% daily loss max (CRITICAL ADJUSTMENT from 10%)
    WEEKLY_LOSS_LIMIT = float(os.getenv("WEEKLY_LOSS_LIMIT", "0.15"))  # 15% weekly loss max (NEW SAFETY TIER)
    MONTHLY_LOSS_LIMIT = float(os.getenv("MONTHLY_LOSS_LIMIT", "0.30"))  # 30% monthly loss max (NEW SAFETY TIER - ultimate protection)
    
    # ===== ORDER CONFIGURATION =====
    ORDER_TIMEOUT = int(os.getenv("ORDER_TIMEOUT", "300"))  # 5 minutes
    SLIPPAGE_TOLERANCE = float(os.getenv("SLIPPAGE_TOLERANCE", "0.001"))  # 0.1%
    
    # ===== LOGGING CONFIGURATION =====
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
    LOG_DIR = os.getenv("LOG_DIR", "logs")
    LOG_FILE = os.path.join(LOG_DIR, "trading_bot.log")
    
    # ===== DATABASE CONFIGURATION =====
    DATABASE_PATH = os.getenv("DATABASE_PATH", "data/trading_bot.db")
    DATA_DIR = os.path.dirname(DATABASE_PATH)
    
    # ===== BACKTESTING CONFIGURATION =====
    BACKTEST_START_DATE = os.getenv("BACKTEST_START_DATE", "")
    BACKTEST_END_DATE = os.getenv("BACKTEST_END_DATE", "")
    BACKTEST_FEE = float(os.getenv("BACKTEST_FEE", "0.001"))  # 0.1% maker fee

    # ===== MICRO-TRADING (LOWER TP) CONFIG =====
    # Enable small-take-profit micro trading mode to increase trade frequency
    MICRO_TRADING_ENABLED = os.getenv("MICRO_TRADING_ENABLED", "False").lower() in ("1", "true", "yes")
    # Fractional values (e.g., 0.01 = 1%)
    MICRO_TP_PCT = float(os.getenv("MICRO_TP_PCT", "0.01"))  # default 1% TP for micro trades
    # Default micro SL should not be below the configured MIN_SL_DISTANCE
    MICRO_SL_PCT = float(os.getenv("MICRO_SL_PCT", str(MIN_SL_DISTANCE)))
    
    @classmethod
    def validate(cls) -> bool:
        """Validate configuration"""
        errors = []
        
        # Validate API credentials
        if not cls.COINDCX_API_KEY:
            errors.append("COINDCX_API_KEY not set in .env")
        if not cls.COINDCX_API_SECRET:
            errors.append("COINDCX_API_SECRET not set in .env")
        
        # Validate trading pairs
        if not cls.TRADING_PAIRS or not cls.TRADING_PAIRS[0]:
            errors.append("TRADING_PAIRS not configured")
        
        # Validate risk settings
        if cls.RISK_PER_TRADE < 0.001 or cls.RISK_PER_TRADE > 0.50:
            errors.append(f"RISK_PER_TRADE must be 0.1%-50%, got {cls.RISK_PER_TRADE*100}%")
        
        if cls.MAX_POSITION_SIZE < 0.01 or cls.MAX_POSITION_SIZE > 0.50:
            errors.append(f"MAX_POSITION_SIZE must be 1%-50%, got {cls.MAX_POSITION_SIZE*100}%")
        
        if cls.MIN_SL_DISTANCE < 0.001 or cls.MIN_SL_DISTANCE > 0.05:
            errors.append(f"MIN_SL_DISTANCE must be 0.1%-5%, got {cls.MIN_SL_DISTANCE*100}%")
        
        if cls.MIN_MARGIN_RATIO < 1.0 or cls.MIN_MARGIN_RATIO > 2.0:
            errors.append(f"MIN_MARGIN_RATIO must be 1.0-2.0x, got {cls.MIN_MARGIN_RATIO}x")
        
        if cls.MAX_LEVERAGE < 1.0 or cls.MAX_LEVERAGE > 20.0:
            errors.append(f"MAX_LEVERAGE must be 1.0-20.0x, got {cls.MAX_LEVERAGE}x")
        
        # Create directories if needed
        Path(cls.LOG_DIR).mkdir(exist_ok=True)
        Path(cls.DATA_DIR).mkdir(exist_ok=True)
        
        if errors:
            logger.error("Configuration validation failed:")
            for error in errors:
                logger.error(f"  - {error}")
            raise ValueError("\n".join(errors))
        # Validate micro trading settings
        if cls.MICRO_TRADING_ENABLED:
            if cls.MICRO_TP_PCT <= 0 or cls.MICRO_TP_PCT > 0.50:
                errors.append(f"MICRO_TP_PCT must be >0 and <=50% (as fraction), got {cls.MICRO_TP_PCT}")
            if cls.MICRO_SL_PCT < cls.MIN_SL_DISTANCE:
                logger.warning(f"MICRO_SL_PCT ({cls.MICRO_SL_PCT}) < MIN_SL_DISTANCE ({cls.MIN_SL_DISTANCE}), adjusting to minimum")
                cls.MICRO_SL_PCT = cls.MIN_SL_DISTANCE

        logger.info("✅ Configuration validated successfully")
        return True
    
    @classmethod
    def log_summary(cls):
        """Log configuration summary"""
        logger.info("=" * 80)
        logger.info("TRADING BOT CONFIGURATION")
        logger.info("=" * 80)
        logger.info(f"Mode: {cls.TRADING_MODE}")
        logger.info(f"Pairs: {', '.join(cls.TRADING_PAIRS)}")
        logger.info(f"Initial Balance: ${cls.INITIAL_BALANCE:,.2f}")
        logger.info(f"Strategy: {cls.STRATEGY}")
        logger.info(f"Risk per Trade: {cls.RISK_PER_TRADE*100:.1f}%")
        logger.info(f"Max Position Size: {cls.MAX_POSITION_SIZE*100:.1f}%")
        logger.info(f"Max Leverage: {cls.MAX_LEVERAGE:.1f}x")
        logger.info(f"Min Margin Ratio: {cls.MIN_MARGIN_RATIO:.1f}x")
        logger.info(f"Log Level: {cls.LOG_LEVEL}")
        logger.info(f"Database: {cls.DATABASE_PATH}")
        logger.info(f"Micro Trading Enabled: {cls.MICRO_TRADING_ENABLED}")
        if cls.MICRO_TRADING_ENABLED:
            logger.info(f"Micro TP: {cls.MICRO_TP_PCT*100:.2f}%  Micro SL: {cls.MICRO_SL_PCT*100:.2f}%")
        logger.info("=" * 80)
