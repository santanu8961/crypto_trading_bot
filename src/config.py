"""Configuration Management for Crypto Trading Bot"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Bot configuration constants"""
    
    # API Credentials
    COINDCX_API_KEY = os.getenv("COINDCX_API_KEY", "")
    COINDCX_API_SECRET = os.getenv("COINDCX_API_SECRET", "")
    
    # Trading Pairs (Use INR pairs: BTCINR, ETHINR, XRPINR or USDT pairs: B-BTC_USDT, B-ETH_USDT)
    # CoinDCX does NOT have USD pairs
    TRADING_PAIRS = os.getenv("TRADING_PAIRS", "BTCINR,ETHINR").split(",")
    
    # API Endpoints
    BASE_URL = "https://api.coindcx.com"
    PUBLIC_URL = "https://public.coindcx.com"
    WEBSOCKET_URL = "wss://stream.coindcx.com"
    
    # Rate Limiting
    RATE_LIMIT = 2000
    RATE_LIMIT_WINDOW = 60
    
    # Trading Rules
    MAX_POSITION_PERCENT = 0.10
    MIN_STOPLOSS_PERCENT = 0.01
    MIN_MARGIN_RATIO = 1.5
    MAX_OPEN_ORDERS = 25
    
    # CoinDCX Minimum Order Values (prevents 400 "Invalid request" errors)
    # These are validation constraints enforced by CoinDCX exchange
    MIN_NOTIONAL_VALUES = {
        'INR': 3600,      # ₹3,600 minimum for INR pairs (BTCINR, ETHINR, etc.)
        'USDT': 10,       # $10 USDT equivalent for USDT pairs
        'default': 100    # Default for other pairs
    }
    
    @staticmethod
    def get_min_notional(pair: str) -> float:
        """Get minimum notional value for a trading pair"""
        if pair.endswith('INR'):
            return Config.MIN_NOTIONAL_VALUES['INR']
        elif pair.endswith('USDT'):
            return Config.MIN_NOTIONAL_VALUES['USDT']
        return Config.MIN_NOTIONAL_VALUES['default']
    
    @staticmethod
    def get_min_quantity(pair: str, current_price: float) -> float:
        """Calculate minimum quantity based on pair and  price"""
        min_notional = Config.get_min_notional(pair)
        return min_notional / current_price
    
    # Risk Management
    ALERT_MARGIN_RATIO = 1.2
    
    # Database
    DB_PATH = Path("data/trading.db")
    
    # Logging
    LOG_LEVEL = "INFO"
    LOG_FILE = "trading_bot.log"
    
    @staticmethod
    def validate():
        """Validate configuration"""
        if not Config.COINDCX_API_KEY or not Config.COINDCX_API_SECRET:
            raise ValueError("Missing COINDCX_API_KEY or COINDCX_API_SECRET in .env")
        print("✓ Configuration validated successfully")
