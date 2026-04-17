"""Trading Strategy Framework

Provides abstract base class and concrete strategy implementations.
All strategies must calculate: signal, entry price, stop loss, and take profit.
"""

import logging
from abc import ABC, abstractmethod
from enum import Enum
from typing import Tuple, Optional
from dataclasses import dataclass
from src.market_data import MarketDataAnalyzer, MarketData

# Use the same logger hierarchy as main module for proper propagation
logger = logging.getLogger('trading_bot.strategy')


class Signal(Enum):
    """Trading signals"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


@dataclass
class StrategySignal:
    """Container for strategy signal and parameters"""
    signal: Signal
    entry_price: float
    stop_loss_price: float
    take_profit_price: float
    confidence: float  # 0.0 to 1.0
    indicators: dict  # Debug info
    
    def __repr__(self) -> str:
        return f"StrategySignal({self.signal.value}, entry={self.entry_price:.2f}, SL={self.stop_loss_price:.2f}, TP={self.take_profit_price:.2f}, conf={self.confidence:.2f})"


class Strategy(ABC):
    """
    Abstract Base Class for trading strategies.
    
    All strategies must implement:
    - calculate_signal(): Generate BUY/SELL/HOLD signal
    - get_entry_price(): Return entry price
    - get_stop_loss_price(): Return mandatory stop loss (1% minimum distance)
    - get_take_profit_price(): Return take profit target
    """
    
    def __init__(self, market_data: MarketDataAnalyzer, pair: str):
        """
        Initialize strategy.
        
        Args:
            market_data: MarketDataAnalyzer instance
            pair: Trading pair (e.g., 'BTCUSD')
        """
        self.market_data = market_data
        self.pair = pair
        logger.debug(f"Initialized {self.__class__.__name__} for {pair}")
    
    @abstractmethod
    def calculate_signal(self, analysis: dict) -> Signal:
        """
        Calculate trading signal based on market analysis.
        
        Args:
            analysis: Dictionary from MarketDataAnalyzer.analyze_market()
            
        Returns:
            Signal.BUY, Signal.SELL, or Signal.HOLD
        """
        pass
    
    @abstractmethod
    def get_entry_price(self, analysis: dict) -> float:
        """Entry price for the trade"""
        pass
    
    @abstractmethod
    def get_stop_loss_price(self, entry_price: float) -> float:
        """Stop loss price (MANDATORY, min 1% distance from entry)"""
        pass
    
    @abstractmethod
    def get_take_profit_price(self, entry_price: float) -> float:
        """Take profit price"""
        pass
    
    def generate_signal(self, interval: str = '1h') -> Optional[StrategySignal]:
        """
        Generate complete trading signal.
        
        Args:
            interval: Candle interval ('1h', '4h', '1d', etc)
            
        Returns:
            StrategySignal with all parameters or None
        """
        # Analyze market
        analysis = self.market_data.analyze_market(self.pair, interval)
        if not analysis:
            logger.warning(f"Failed to analyze {self.pair}")
            return None
        
        # Generate signal
        signal = self.calculate_signal(analysis)
        
        # Calculate prices - direction-aware SL/TP
        entry_price = self.get_entry_price(analysis)
        sl_pct = self.get_sl_percent(analysis)
        tp_pct = self.get_tp_percent(analysis)
        
        if signal == Signal.BUY:
            stop_loss = entry_price * (1 - sl_pct)
            take_profit = entry_price * (1 + tp_pct)
        elif signal == Signal.SELL:
            stop_loss = entry_price * (1 + sl_pct)    # SL above for shorts
            take_profit = entry_price * (1 - tp_pct)  # TP below for shorts
        else:
            stop_loss = entry_price * (1 - sl_pct)
            take_profit = entry_price * (1 + tp_pct)
        
        # Validate stop loss (mandatory 1% minimum distance)
        sl_distance = abs(entry_price - stop_loss) / entry_price
        if sl_distance < 0.01:
            logger.warning(f"SL distance {sl_distance:.2%} < 1% minimum, adjusting")
            if signal == Signal.BUY:
                stop_loss = entry_price * 0.99
            else:
                stop_loss = entry_price * 1.01
        
        # Calculate confidence (0.0 to 1.0)
        confidence = self._calculate_confidence(analysis, signal)
        
        return StrategySignal(
            signal=signal,
            entry_price=entry_price,
            stop_loss_price=stop_loss,
            take_profit_price=take_profit,
            confidence=confidence,
            indicators=analysis
        )
    
    def get_sl_percent(self, analysis: dict) -> float:
        """Stop loss distance as fraction (e.g., 0.02 = 2%). Override in subclass."""
        return 0.02
    
    def get_tp_percent(self, analysis: dict) -> float:
        """Take profit distance as fraction (e.g., 0.04 = 4%). Override in subclass."""
        return 0.04
    
    def _calculate_confidence(self, analysis: dict, signal: Signal) -> float:
        """Calculate confidence score (0.0-1.0)"""
        return 0.5  # Default 50%, can be overridden


class MeanReversionStrategy(Strategy):
    """
    Mean Reversion Strategy - RSI + Bollinger Bands + Volume confirmation.
    
    **Buy Signal:** RSI < 30 (oversold) + Price near lower BB
    **Sell Signal:** RSI > 70 (overbought) + Price near upper BB
    **SL:** ATR-based (2x ATR, min 2%)
    **TP:** ATR-based (3x ATR, min 4%)
    """
    
    def __init__(self, market_data: MarketDataAnalyzer, pair: str):
        super().__init__(market_data, pair)
        logger.info(f"MeanReversionStrategy initialized for {pair}")
    
    def calculate_signal(self, analysis: dict) -> Signal:
        """
        Multi-indicator mean reversion:
        - Primary: RSI oversold/overbought
        - Confirmation: Price near Bollinger Band extremes
        - Filter: ADX < 30 (avoid strong trends where mean reversion fails)
        """
        rsi = analysis.get('rsi')
        if rsi is None:
            return Signal.HOLD
        
        # Trend filter: skip when market is strongly trending (mean reversion fails)
        adx = analysis.get('adx')
        if adx is not None and adx > 30:
            logger.debug(f"{self.pair}: HOLD - ADX={adx:.1f} > 30 (too trendy for mean reversion)")
            return Signal.HOLD
        
        price = analysis.get('price', 0)
        bb_lower = analysis.get('bb_lower')
        bb_upper = analysis.get('bb_upper')
        bb_middle = analysis.get('bb_middle')
        
        # BUY: RSI oversold + price at/below lower BB
        if rsi < 30:
            bb_confirm = (bb_lower is not None and price <= bb_lower * 1.01)
            if bb_confirm or rsi < 20:  # Extreme RSI overrides BB requirement
                logger.info(f"{self.pair}: BUY signal (RSI={rsi:.1f}, BB_confirm={bb_confirm})")
                return Signal.BUY
        
        # SELL: RSI overbought + price at/above upper BB
        elif rsi > 70:
            bb_confirm = (bb_upper is not None and price >= bb_upper * 0.99)
            if bb_confirm or rsi > 80:  # Extreme RSI overrides BB requirement
                logger.info(f"{self.pair}: SELL signal (RSI={rsi:.1f}, BB_confirm={bb_confirm})")
                return Signal.SELL
        
        return Signal.HOLD
    
    def get_entry_price(self, analysis: dict) -> float:
        return analysis['price']
    
    def get_stop_loss_price(self, entry_price: float) -> float:
        return entry_price * 0.98  # Fallback (overridden by get_sl_percent)
    
    def get_take_profit_price(self, entry_price: float) -> float:
        return entry_price * 1.04  # Fallback (overridden by get_tp_percent)
    
    def get_sl_percent(self, analysis: dict) -> float:
        """ATR-based SL: 2x ATR, min 2%, max 5%"""
        atr = analysis.get('atr')
        price = analysis.get('price', 1)
        if atr and price:
            sl_pct = (atr * 2) / price
            return max(0.02, min(0.05, sl_pct))
        return 0.02
    
    def get_tp_percent(self, analysis: dict) -> float:
        """ATR-based TP: 3x ATR, min 3%, max 8%"""
        atr = analysis.get('atr')
        price = analysis.get('price', 1)
        if atr and price:
            tp_pct = (atr * 3) / price
            return max(0.03, min(0.08, tp_pct))
        return 0.04
    
    def _calculate_confidence(self, analysis: dict, signal: Signal) -> float:
        """Confidence based on RSI extremeness + BB confirmation"""
        rsi = analysis.get('rsi', 50)
        price = analysis.get('price', 0)
        bb_lower = analysis.get('bb_lower')
        bb_upper = analysis.get('bb_upper')
        
        base_confidence = 0.0
        if signal == Signal.BUY:
            base_confidence = max(0.0, (30 - rsi) / 30)
            if bb_lower and price <= bb_lower:
                base_confidence += 0.2
        elif signal == Signal.SELL:
            base_confidence = max(0.0, (rsi - 70) / 30)
            if bb_upper and price >= bb_upper:
                base_confidence += 0.2
        else:
            return 0.3
        
        return min(1.0, base_confidence)


class MomentumStrategy(Strategy):
    """
    Momentum Strategy - EMA Crossover + MACD confirmation.
    
    **Buy Signal:** EMA-12 > EMA-26 + MACD histogram > 0
    **Sell Signal:** EMA-12 < EMA-26 + MACD histogram < 0
    **SL:** ATR-based (2.5x ATR)
    **TP:** ATR-based (5x ATR, 1:2 risk-reward)
    """
    
    def __init__(self, market_data: MarketDataAnalyzer, pair: str):
        super().__init__(market_data, pair)
        logger.info(f"MomentumStrategy initialized for {pair}")
    
    def calculate_signal(self, analysis: dict) -> Signal:
        """
        EMA crossover with MACD confirmation:
        - BUY: EMA-12 > EMA-26 + MACD histogram positive
        - SELL: EMA-12 < EMA-26 + MACD histogram negative
        """
        ema_12 = analysis.get('ema_12')
        ema_26 = analysis.get('ema_26')
        
        if ema_12 is None or ema_26 is None:
            return Signal.HOLD
        
        macd_histogram = analysis.get('macd_histogram', 0)
        
        # Require meaningful separation (0.2% threshold to avoid noise)
        if ema_12 > ema_26 * 1.002 and (macd_histogram is None or macd_histogram > 0):
            logger.info(f"{self.pair}: BUY signal (EMA12={ema_12:.2f} > EMA26={ema_26:.2f}, MACD_H={macd_histogram})")
            return Signal.BUY
        elif ema_12 < ema_26 * 0.998 and (macd_histogram is None or macd_histogram < 0):
            logger.info(f"{self.pair}: SELL signal (EMA12={ema_12:.2f} < EMA26={ema_26:.2f}, MACD_H={macd_histogram})")
            return Signal.SELL
        
        return Signal.HOLD
    
    def get_entry_price(self, analysis: dict) -> float:
        return analysis['price']
    
    def get_stop_loss_price(self, entry_price: float) -> float:
        return entry_price * 0.97
    
    def get_take_profit_price(self, entry_price: float) -> float:
        return entry_price * 1.06
    
    def get_sl_percent(self, analysis: dict) -> float:
        atr = analysis.get('atr')
        price = analysis.get('price', 1)
        if atr and price:
            return max(0.025, min(0.06, (atr * 2.5) / price))
        return 0.03
    
    def get_tp_percent(self, analysis: dict) -> float:
        atr = analysis.get('atr')
        price = analysis.get('price', 1)
        if atr and price:
            return max(0.05, min(0.12, (atr * 5) / price))
        return 0.06
    
    def _calculate_confidence(self, analysis: dict, signal: Signal) -> float:
        ema_12 = analysis.get('ema_12', 0)
        ema_26 = analysis.get('ema_26', 1)
        
        if ema_26 == 0:
            return 0.5
        
        separation = abs(ema_12 - ema_26) / ema_26
        macd_h = analysis.get('macd_histogram', 0) or 0
        macd_boost = 0.2 if ((signal == Signal.BUY and macd_h > 0) or 
                             (signal == Signal.SELL and macd_h < 0)) else 0
        return min(1.0, separation * 2 + macd_boost)


class TrendFollowingStrategy(Strategy):
    """
    Trend Following Strategy - MACD + ADX + EMA trend filter.
    
    **Buy Signal:** MACD histogram > 0 AND ADX > 20 AND price > EMA-26
    **Sell Signal:** MACD histogram < 0 AND ADX > 20 AND price < EMA-26
    **SL:** ATR-based (2x ATR)
    **TP:** ATR-based (4x ATR, 1:2 risk-reward)
    """
    
    def __init__(self, market_data: MarketDataAnalyzer, pair: str):
        super().__init__(market_data, pair)
        logger.info(f"TrendFollowingStrategy initialized for {pair}")
    
    def calculate_signal(self, analysis: dict) -> Signal:
        """
        MACD + ADX + EMA filter:
        - BUY: MACD histogram > 0 AND ADX > 20 AND price > EMA-26
        - SELL: MACD histogram < 0 AND ADX > 20 AND price < EMA-26
        - HOLD: ADX <= 20 (no trend)
        """
        macd_histogram = analysis.get('macd_histogram')
        adx = analysis.get('adx')
        
        if macd_histogram is None or adx is None:
            return Signal.HOLD
        
        if adx < 20:
            logger.debug(f"{self.pair}: HOLD - ADX={adx:.1f} < 20 (no trend)")
            return Signal.HOLD
        
        price = analysis.get('price', 0)
        ema_26 = analysis.get('ema_26')
        
        # Trend filter with EMA
        if macd_histogram > 0:
            if ema_26 is None or price > ema_26:
                logger.info(f"{self.pair}: BUY (MACD_H={macd_histogram:.4f}, ADX={adx:.1f}, above EMA26)")
                return Signal.BUY
        elif macd_histogram < 0:
            if ema_26 is None or price < ema_26:
                logger.info(f"{self.pair}: SELL (MACD_H={macd_histogram:.4f}, ADX={adx:.1f}, below EMA26)")
                return Signal.SELL
        
        return Signal.HOLD
    
    def get_entry_price(self, analysis: dict) -> float:
        return analysis['price']
    
    def get_stop_loss_price(self, entry_price: float) -> float:
        return entry_price * 0.96
    
    def get_take_profit_price(self, entry_price: float) -> float:
        return entry_price * 1.08
    
    def get_sl_percent(self, analysis: dict) -> float:
        atr = analysis.get('atr')
        price = analysis.get('price', 1)
        if atr and price:
            return max(0.03, min(0.07, (atr * 2) / price))
        return 0.04
    
    def get_tp_percent(self, analysis: dict) -> float:
        atr = analysis.get('atr')
        price = analysis.get('price', 1)
        if atr and price:
            return max(0.06, min(0.15, (atr * 4) / price))
        return 0.08
    
    def _calculate_confidence(self, analysis: dict, signal: Signal) -> float:
        adx = analysis.get('adx', 0)
        if adx < 20:
            return 0.0
        elif adx > 40:
            return 1.0
        else:
            return 0.3 + (adx - 20) / 20 * 0.7


def get_strategy(strategy_name: str, market_data: MarketDataAnalyzer, pair: str) -> Strategy:
    """
    Factory function to create strategy instance.
    
    Supports both basic and advanced strategies.
    """
    from src.advanced_strategies import get_advanced_strategy
    
    basic_strategies = {
        'mean_reversion': MeanReversionStrategy,
        'momentum': MomentumStrategy,
        'trend_following': TrendFollowingStrategy,
    }
    
    # Try basic strategies first
    strategy_class = basic_strategies.get(strategy_name.lower())
    if strategy_class:
        logger.info(f"Creating {strategy_name} strategy for {pair}")
        return strategy_class(market_data, pair)
    
    # Try advanced strategies
    try:
        return get_advanced_strategy(strategy_name, market_data, pair)
    except ValueError:
        all_strategies = list(basic_strategies.keys()) + [
            'ema', 'macd', 'rsi', 'bollinger_adx', 'atr_breakout', 
            'ichimoku', 'ensemble'
        ]
        raise ValueError(f"Unknown strategy: {strategy_name}. Valid: {all_strategies}")
