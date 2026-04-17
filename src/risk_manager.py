"""Risk Management System

Implements position sizing, margin monitoring, and liquidation protection.
Enforces all trading rules and risk limits.
"""

import logging
from datetime import date, datetime
from typing import Dict, Tuple, Optional
from dataclasses import dataclass
from src.config_new import Config
from src.pair_config import PairConfigManager

logger = logging.getLogger(__name__)


@dataclass
class RiskMetrics:
    """Container for risk calculations"""
    position_size: float
    risk_amount: float
    margin_required: float
    liquidation_price: float
    margin_ratio: float
    is_safe: bool
    reason: str


class RiskManager:
    """
    Risk Management Engine.
    
    Implements:
    - Position sizing (fixed % + Kelly Criterion)
    - Margin safety monitoring
    - Liquidation protection
    - Drawdown tracking
    - Position limit enforcement
    """
    
    def __init__(self, config: Config):
        """
        Initialize RiskManager.
        
        Args:
            config: Config instance with risk parameters
        """
        self.config = config
        self.daily_loss = 0.0
        self.daily_start_balance = 0.0
        self.last_reset_date = date.today()
        self.open_positions = {}
        self.position_history = []
        logger.info("RiskManager initialized")
    
    def reset_daily_metrics(self, balance: float) -> None:
        """Reset daily loss tracking"""
        self.daily_loss = 0.0
        self.daily_start_balance = balance
        self.last_reset_date = date.today()
        logger.info(f"Daily metrics reset at balance: {balance:.2f}")
    
    def update_daily_loss(self, current_balance: float) -> None:
        """Track daily loss, auto-reset at midnight"""
        today = date.today()
        if today > self.last_reset_date:
            logger.info(f"New trading day detected, resetting daily metrics")
            self.reset_daily_metrics(current_balance)
        loss = self.daily_start_balance - current_balance
        self.daily_loss = max(0.0, loss)
        loss_pct = (self.daily_loss / self.daily_start_balance * 100) if self.daily_start_balance > 0 else 0
        logger.debug(f"Daily loss: {self.daily_loss:.2f} ({loss_pct:.2f}%)")
    
    def is_daily_loss_limit_exceeded(self) -> bool:
        """Check if daily loss exceeds limit"""
        loss_pct = (self.daily_loss / self.daily_start_balance) if self.daily_start_balance > 0 else 0
        exceeded = loss_pct > self.config.DAILY_LOSS_LIMIT
        
        if exceeded:
            logger.warning(f"Daily loss limit exceeded: {loss_pct:.2%} > {self.config.DAILY_LOSS_LIMIT:.2%}")
        
        return exceeded
    
    # ============ POSITION SIZING ============
    
    def calculate_position_size_fixed_percent(
        self,
        account_equity: float,
        entry_price: float,
        stop_loss_price: float,
        risk_percent: Optional[float] = None
    ) -> float:
        """
        Calculate position size using Fixed % Risk Method (PRIMARY).
        
        Formula:
        Risk Amount = Account Equity × Risk % 
        SL Distance = |Entry Price - SL Price|
        Position Size = Risk Amount / SL Distance
        Caps applied:
        - Portfolio Diversification: Position Value ≤ 10% of Account
        - Affordability: Position Size ≤ Account Equity / Entry Price
        
        Args:
            account_equity: Total account balance
            entry_price: Entry price
            stop_loss_price: Stop loss price
            risk_percent: Risk percentage (uses config if None)
            
        Returns:
            Position size in base currency units
        """
        if risk_percent is None:
            risk_percent = self.config.RISK_PER_TRADE
        
        if entry_price <= 0 or stop_loss_price <= 0:
            return 0.0
        
        risk_amount = account_equity * risk_percent
        sl_distance = abs(entry_price - stop_loss_price)
        
        if sl_distance <= 0:
            return 0.0
        
        position_size = risk_amount / sl_distance
        
        # Cap 1: Portfolio diversification (10% of account value max)
        max_position_value = account_equity * self.config.MAX_POSITION_SIZE
        max_position_size_by_value = max_position_value / entry_price
        position_size = min(position_size, max_position_size_by_value)
        
        # Cap 2: Affordability (can't buy more than account allows)
        max_affordable = account_equity / entry_price
        position_size = min(position_size, max_affordable)
        
        logger.debug(f"Fixed % position size: {position_size:.8f} (risk: {risk_amount:.2f}, max_by_value: {max_position_size_by_value:.8f}, max_affordable: {max_affordable:.8f})")
        
        return position_size
    
    def calculate_position_size_kelly(
        self,
        account_equity: float,
        entry_price: float,
        stop_loss_price: float,
        win_rate: float,
        avg_win_ratio: float = 1.0,
        avg_loss_ratio: float = 1.0,
        use_fractional: bool = True
    ) -> float:
        """
        Calculate position size using Kelly Criterion (SECONDARY).
        
        Formula:
        Kelly % = (Win Rate × Avg Win - (1 - Win Rate) × Avg Loss) / Avg Win
        Fractional Kelly = Kelly % / 4  (for safety)
        
        Args:
            account_equity: Total account balance
            entry_price: Entry price
            stop_loss_price: Stop loss price
            win_rate: Historical win rate (0.0 to 1.0)
            avg_win_ratio: Average win/loss ratio
            avg_loss_ratio: Average loss ratio (typically 1.0)
            use_fractional: Use 1/4 Kelly for safety (default True)
            
        Returns:
            Position size in base currency units
        """
        if win_rate <= 0 or win_rate >= 1:
            logger.warning(f"Invalid win_rate: {win_rate}, using fixed % instead")
            return self.calculate_position_size_fixed_percent(account_equity, entry_price, stop_loss_price)
        
        # Kelly formula
        kelly_pct = (win_rate * avg_win_ratio - (1 - win_rate) * avg_loss_ratio) / avg_win_ratio
        
        # Use fractional Kelly for safety (1/4 Kelly)
        if use_fractional:
            kelly_pct = kelly_pct / 4
        
        kelly_pct = max(0.0, min(kelly_pct, 0.25))  # Cap at 25%
        
        # Convert to position size
        if entry_price <= 0 or stop_loss_price <= 0:
            return 0.0
        
        risk_amount = account_equity * kelly_pct
        sl_distance = abs(entry_price - stop_loss_price)
        
        if sl_distance <= 0:
            return 0.0
        
        position_size = risk_amount / sl_distance
        logger.debug(f"Kelly position size: {position_size:.8f} (kelly %: {kelly_pct:.2%}, fractional: {use_fractional})")
        
        return position_size
    
    # ============ MARGIN & LIQUIDATION ============
    
    def calculate_margin_requirements(
        self,
        position_size: float,
        entry_price: float,
        leverage: float = 1.0
    ) -> Tuple[float, float]:
        """
        Calculate margin required and available.
        
        Margin Ratio = Account Equity / Used Margin
        Free Margin = Account Equity - Used Margin
        
        Args:
            position_size: Number of units
            entry_price: Entry price
            leverage: Leverage ratio (default 1.0 for spot)
            
        Returns:
            Tuple of (margin_required, margin_available)
        """
        margin_required = (position_size * entry_price) / leverage
        return margin_required, margin_required
    
    def calculate_liquidation_price(
        self,
        entry_price: float,
        leverage: float,
        side: str = 'long'
    ) -> float:
        """
        Calculate liquidation price.
        
        Formula (long): Liquidation Price = Entry Price × (1 - 1/Leverage)
        Formula (short): Liquidation Price = Entry Price × (1 + 1/Leverage)
        
        Args:
            entry_price: Entry price
            leverage: Leverage ratio
            side: 'long' or 'short'
            
        Returns:
            Liquidation price
        """
        if leverage <= 1:
            return 0.0
        
        if side == 'long':
            liquidation_price = entry_price * (1 - 1 / leverage)
        else:  # short
            liquidation_price = entry_price * (1 + 1 / leverage)
        
        logger.debug(f"Liquidation price ({side}): {liquidation_price:.2f} (leverage: {leverage}x)")
        return liquidation_price
    
    def calculate_margin_ratio(
        self,
        account_equity: float,
        used_margin: float
    ) -> float:
        """
        Calculate maintenance margin ratio.
        
        Margin Ratio = Account Equity / Used Margin
        
        Safe threshold: >= 1.5x
        Liquidation threshold: 1.0x
        Warning threshold: 1.8x
        
        Args:
            account_equity: Total account balance
            used_margin: Margin in use
            
        Returns:
            Margin ratio (higher is safer)
        """
        if used_margin <= 0:
            return float('inf')
        
        margin_ratio = account_equity / used_margin
        
        # Log warnings if approaching danger
        if margin_ratio <= 1.2:
            logger.critical(f"Critical margin: {margin_ratio:.2f}x (liquidation at 1.0x)")
        elif margin_ratio <= 1.5:
            logger.warning(f"Low margin: {margin_ratio:.2f}x (target: ≥1.5x)")
        
        return margin_ratio
    
    def is_liquidation_imminent(
        self,
        margin_ratio: float,
        buffer: float = 0.20
    ) -> bool:
        """
        Check if liquidation buffer is breached.
        
        Liquidation occurs at 1.0x margin ratio.
        We want to keep 20% buffer above liquidation.
        Safe threshold: 1.2x
        
        Args:
            margin_ratio: Current margin ratio
            buffer: Safety buffer as ratio (default 0.20 = 20%)
            
        Returns:
            True if liquidation is imminent
        """
        danger_level = 1.0 + buffer
        is_imminent = margin_ratio < danger_level
        
        if is_imminent:
            logger.error(f"Liquidation immanent! Margin: {margin_ratio:.2f}x (danger: {danger_level:.2f}x)")
        
        return is_imminent
    
    # ============ POSITION VALIDATION ============
    
    def validate_order(
        self,
        pair: str,
        side: str,
        entry_price: float,
        stop_loss_price: float,
        position_size: float,
        account_equity: float,
        current_balances: Dict[str, float]
    ) -> RiskMetrics:
        """
        Comprehensive order validation.
        
        Checks:
        - Minimum 1% SL distance
        - Position size limits (10% of account)
        - Total position limits (10 concurrent)
        - Same-direction limits (5 long or 5 short)
        - Daily loss limit
        - Margin requirements
        - Liquidation protection
        
        Args:
            pair: Trading pair
            side: 'buy' or 'sell'
            entry_price: Entry price
            stop_loss_price: Stop loss price
            position_size: Position size
            account_equity: Account balance
            current_balances: Dict of available balances
            
        Returns:
            RiskMetrics with validation result
        """
        # SL Distance check (1% minimum)
        sl_distance = abs(entry_price - stop_loss_price) / entry_price
        if sl_distance < self.config.MIN_SL_DISTANCE:
            return RiskMetrics(
                position_size=0,
                risk_amount=0,
                margin_required=0,
                liquidation_price=0,
                margin_ratio=0,
                is_safe=False,
                reason=f"SL distance {sl_distance:.2%} < minimum {self.config.MIN_SL_DISTANCE:.2%}"
            )
        
        # Per-instrument minimum order validation
        position_value = position_size * entry_price
        min_order_value = PairConfigManager.get_min_order_value(pair)
        min_order_value_usd = PairConfigManager.get_min_order_value_usd(pair)
        
        if position_value < min_order_value:
            return RiskMetrics(
                position_size=0,
                risk_amount=0,
                margin_required=0,
                liquidation_price=0,
                margin_ratio=0,
                is_safe=False,
                reason=f"Order value ₹{position_value:.0f} below {pair} minimum ₹{min_order_value:.0f} (${min_order_value_usd} per CoinDCX)"
            )
        
        # Position size check (10% of account per pair)
        max_position_value = account_equity * self.config.MAX_POSITION_SIZE
        if position_value > max_position_value:
            return RiskMetrics(
                position_size=0,
                risk_amount=0,
                margin_required=0,
                liquidation_price=0,
                margin_ratio=0,
                is_safe=False,
                reason=f"Position value {position_value:.2f} > max {max_position_value:.2f} ({self.config.MAX_POSITION_SIZE*100:.0f}% of account)"
            )
        
        # Total position count check (10 open positions max)
        if len(self.open_positions) >= self.config.MAX_POSITIONS:
            return RiskMetrics(
                position_size=0,
                risk_amount=0,
                margin_required=0,
                liquidation_price=0,
                margin_ratio=0,
                is_safe=False,
                reason=f"Max {self.config.MAX_POSITIONS} open positions reached"
            )
        
        # Same-direction check (5 long or 5 short, independent)
        long_count = sum(1 for p in self.open_positions.values() if p.get('side') == 'buy')
        short_count = sum(1 for p in self.open_positions.values() if p.get('side') == 'sell')
        
        if side == 'buy' and long_count >= self.config.MAX_SAME_DIRECTION:
            return RiskMetrics(
                position_size=0,
                risk_amount=0,
                margin_required=0,
                liquidation_price=0,
                margin_ratio=0,
                is_safe=False,
                reason=f"Max {self.config.MAX_SAME_DIRECTION} long positions reached"
            )
        elif side == 'sell' and short_count >= self.config.MAX_SAME_DIRECTION:
            return RiskMetrics(
                position_size=0,
                risk_amount=0,
                margin_required=0,
                liquidation_price=0,
                margin_ratio=0,
                is_safe=False,
                reason=f"Max {self.config.MAX_SAME_DIRECTION} short positions reached"
            )
        
        # Daily loss limit check
        if self.is_daily_loss_limit_exceeded():
            return RiskMetrics(
                position_size=0,
                risk_amount=0,
                margin_required=0,
                liquidation_price=0,
                margin_ratio=0,
                is_safe=False,
                reason=f"Daily loss limit {self.config.DAILY_LOSS_LIMIT:.2%} exceeded"
            )
        
        # Cumulative exposure check: total open + new must not exceed max leverage
        total_open_notional = sum(
            p.get('size', 0) * p.get('entry_price', 0)
            for p in self.open_positions.values()
        )
        new_notional = position_size * entry_price
        max_total_notional = account_equity * self.config.MAX_LEVERAGE
        if (total_open_notional + new_notional) > max_total_notional:
            return RiskMetrics(
                position_size=0,
                risk_amount=0,
                margin_required=0,
                liquidation_price=0,
                margin_ratio=0,
                is_safe=False,
                reason=f"Total exposure {total_open_notional + new_notional:.2f} > max {max_total_notional:.2f} ({self.config.MAX_LEVERAGE}x equity)"
            )
        
        # Liquidation buffer check — only relevant for leveraged/margin trading
        # For spot trading (leverage <= 1), liquidation doesn't apply
        leverage = getattr(self.config, 'LEVERAGE', 1)
        if leverage > 1:
            liquidation_price = self.calculate_liquidation_price(entry_price, leverage, side)
            
            if side == 'buy':
                buffer_safe = stop_loss_price > (liquidation_price * 1.2)
            else:
                buffer_safe = stop_loss_price < (liquidation_price * 0.8)
            
            if not buffer_safe:
                logger.warning(f"Liquidation buffer insufficient. SL: {stop_loss_price}, Liq: {liquidation_price}")
        else:
            liquidation_price = 0.0
        
        # Calculate risk metrics
        risk_amount = account_equity * self.config.RISK_PER_TRADE
        margin_required = position_size * entry_price
        margin_ratio = account_equity / margin_required if margin_required > 0 else float('inf')
        
        is_safe = True
        reason = "Order validated"
        
        # Final safety check on margin
        if margin_ratio < self.config.MIN_MARGIN_RATIO:
            is_safe = False
            reason = f"Margin ratio {margin_ratio:.2f}x < minimum {self.config.MIN_MARGIN_RATIO:.2f}x"
        
        return RiskMetrics(
            position_size=position_size,
            risk_amount=risk_amount,
            margin_required=margin_required,
            liquidation_price=liquidation_price,
            margin_ratio=margin_ratio,
            is_safe=is_safe,
            reason=reason
        )
    
    def record_position(self, pair: str, side: str, entry_price: float, 
                       position_size: float, stop_loss_price: float) -> None:
        """Record opened position"""
        self.open_positions[pair] = {
            'side': side,
            'entry_price': entry_price,
            'size': position_size,
            'sl': stop_loss_price
        }
        logger.info(f"Position recorded: {pair} {side} × {position_size:.8f} @ {entry_price:.2f}, SL={stop_loss_price:.2f}")
    
    def close_position(self, pair: str, pnl: float) -> None:
        """Remove closed position"""
        if pair in self.open_positions:
            del self.open_positions[pair]
            self.daily_loss += max(0, -pnl)  # Add to daily loss if negative PnL
            logger.info(f"Position closed: {pair}, PnL={pnl:.2f}")
    
    def get_position_summary(self) -> Dict[str, any]:
        """Get summary of all open positions"""
        longs = sum(1 for p in self.open_positions.values() if p['side'] == 'buy')
        shorts = sum(1 for p in self.open_positions.values() if p['side'] == 'sell')
        
        return {
            'total_positions': len(self.open_positions),
            'long_positions': longs,
            'short_positions': shorts,
            'positions': self.open_positions,
            'daily_loss': self.daily_loss
        }
