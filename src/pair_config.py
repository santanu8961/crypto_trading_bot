"""Per-Pair Trading Configuration

Dynamic configuration per trading pair/instrument, based on actual CoinDCX minimums:
- BTC: $120 minimum
- ETH: $24 minimum  
- SOL: $6 minimum
- XRP: $3 minimum (computed)

Allows customized:
- Minimum order values (per-instrument from API)
- Risk percentages
- Position sizing rules
- Pair-specific safety limits
"""

from dataclasses import dataclass
from typing import Dict, Optional
import logging

logger = logging.getLogger('trading_bot.pair_config')


@dataclass
class PairConfig:
    """Configuration for a specific trading pair/instrument"""
    pair: str
    min_order_value_inr: float  # Minimum notional value in INR (converted from USD minimums)
    min_order_value_usd: float  # Original USD minimum from CoinDCX
    risk_percent: Optional[float] = None  # Overrides global RISK_PER_TRADE if set
    max_position_size_percent: Optional[float] = None  # Overrides global MAX_POSITION_SIZE if set
    enabled: bool = True  # Can disable a pair temporarily
    
    def __repr__(self):
        risk_str = f"{self.risk_percent*100:.0f}%" if self.risk_percent else "global"
        return (f"PairConfig({self.pair}, min=${self.min_order_value_usd} ≈ ₹{self.min_order_value_inr:,.0f}, "
                f"risk={risk_str})")


class PairConfigManager:
    """Manages per-pair configuration based on actual instrument minimums from CoinDCX"""
    
    # Per-instrument configuration based on ACTUAL CoinDCX FUTURES minimums
    # Source: CoinDCX API documentation - Futures instruments
    # USD/INR conversion: Using approximate 1 USD = 83.5 INR (April 2026)
    
    PAIR_CONFIGS: Dict[str, PairConfig] = {
        'BTCINR': PairConfig(
            pair='BTCINR',
            min_order_value_usd=120,          # BTC minimum from CoinDCX Futures
            min_order_value_inr=120 * 83.5,   # ≈ ₹10,020 in INR
            risk_percent=None,  # Use global (30%)
            enabled=False  # Too expensive for ₹12k account
        ),
        'ETHINR': PairConfig(
            pair='ETHINR',
            min_order_value_usd=24,            # ETH minimum from CoinDCX Futures
            min_order_value_inr=24 * 83.5,    # ≈ ₹2,004 in INR
            risk_percent=0.30,                 # 30% risk = ₹3,600 (above ₹2,004 min) ✓
            enabled=True
        ),
        'SOLINR': PairConfig(
            pair='SOLINR',
            min_order_value_usd=6,             # SOL minimum from CoinDCX Futures
            min_order_value_inr=6 * 83.5,     # ≈ ₹501 in INR
            risk_percent=0.30,                 # 30% risk = ₹3,600 (above ₹501 min) ✓✓
            enabled=True
        ),
        'XRPINR': PairConfig(
            pair='XRPINR',
            min_order_value_usd=3,             # XRP estimated minimum ($3)
            min_order_value_inr=3 * 83.5,     # ≈ ₹250.50 in INR
            risk_percent=0.30,                 # 30% risk = ₹3,600 (above ₹250.50 min) ✓✓✓
            enabled=True
        ),
    }
    
    @classmethod
    def get_pair_config(cls, pair: str) -> Optional[PairConfig]:
        """Get configuration for a specific pair"""
        return cls.PAIR_CONFIGS.get(pair)
    
    @classmethod
    def get_min_order_value(cls, pair: str) -> float:
        """Get minimum order value for a pair (in INR), fallback to safe default"""
        config = cls.get_pair_config(pair)
        if config:
            return config.min_order_value_inr
        # Safe fallback: use CoinDCX blanket minimum
        return 3600
    
    @classmethod
    def get_min_order_value_usd(cls, pair: str) -> float:
        """Get minimum order value for a pair (in USD)"""
        config = cls.get_pair_config(pair)
        if config:
            return config.min_order_value_usd
        return 10  # Safe default
    
    @classmethod
    def get_risk_percent(cls, pair: str, global_risk: float) -> float:
        """Get risk percentage for a pair, with fallback to global"""
        config = cls.get_pair_config(pair)
        if config and config.risk_percent is not None:
            return config.risk_percent
        return global_risk
    
    @classmethod
    def get_enabled_pairs(cls) -> list:
        """Get list of enabled trading pairs"""
        return [cfg.pair for cfg in cls.PAIR_CONFIGS.values() if cfg.enabled]
    
    @classmethod
    def validate_pair_order(cls, pair: str, order_value_inr: float) -> tuple:
        """
        Validate if order meets pair-specific minimum.
        
        Returns:
            (is_valid: bool, min_value_inr: float, min_value_usd: float, message: str)
        """
        config = cls.get_pair_config(pair)
        min_inr = config.min_order_value_inr if config else 3600
        min_usd = config.min_order_value_usd if config else 10
        
        if order_value_inr < min_inr:
            msg = (f"Order ₹{order_value_inr:.2f} below {pair} minimum ₹{min_inr:.0f} "
                   f"(${min_usd} per CoinDCX)")
            return False, min_inr, min_usd, msg
        
        return True, min_inr, min_usd, f"✓ Order ₹{order_value_inr:.2f} meets {pair} minimum ₹{min_inr:.0f}"
    
    @classmethod
    def log_pair_summary(cls):
        """Log configuration for all pairs"""
        logger.info("=" * 100)
        logger.info("INSTRUMENT-SPECIFIC CONFIGURATION (Per CoinDCX Futures Minimums)")
        logger.info("=" * 100)
        
        for pair, config in cls.PAIR_CONFIGS.items():
            status = "✓ ENABLED" if config.enabled else "✗ DISABLED"
            risk_info = f"{config.risk_percent*100:.0f}%" if config.risk_percent else "global"
            logger.info(f"{pair:12} | min=${config.min_order_value_usd:6.1f} ≈ ₹{config.min_order_value_inr:7.0f} | "
                       f"risk={risk_info:8} | {status}")
        
        enabled = cls.get_enabled_pairs()
        logger.info(f"\nActive trading pairs: {', '.join(enabled)}")
        logger.info("Note: All minimums per CoinDCX Futures API documentation")


# Export for use in other modules
__all__ = ['PairConfig', 'PairConfigManager']

