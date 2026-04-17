"""Market Data Manager - Technical Analysis & Indicators

Provides comprehensive market data fetching and technical analysis.
Implements 8+ technical indicators for strategy signal generation.
"""

import logging
import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from src.api_client import CoinDCXClient
from src.exceptions import TradingBotException
from src.config_new import Config

# Use the same logger hierarchy as main module for proper propagation
logger = logging.getLogger('trading_bot.market_data')


@dataclass
class MarketData:
    """Container for OHLCV candlestick data"""
    timestamp: int
    open_price: float
    high: float
    low: float
    close: float
    volume: float


class MarketDataAnalyzer:
    """
    Technical Analysis Engine.
    
    Fetches real-time market data from CoinDCX and calculates 8+ technical indicators:
    - SMA (20, 50, 200 period)
    - EMA (12, 26 period)
    - RSI (14 period, 0-100 scale)
    - MACD (12-26-9 with histogram and signal line)
    - Bollinger Bands (20 period, 2σ)
    - ATR (14 period for volatility)
    - ADX (trend strength 0-100)
    - VWAP (volume-weighted average price)
    """
    
    # Class-level price state for synthetic data continuity between cycles
    _last_synthetic_price: Dict[str, float] = {}
    
    def __init__(self, api_client: CoinDCXClient):
        """
        Initialize MarketDataAnalyzer.
        
        Args:
            api_client: CoinDCXClient instance for API calls
        """
        self.api_client = api_client
        self.candle_cache: Dict[str, List[MarketData]] = {}
        self._executor = ThreadPoolExecutor(max_workers=2)  # Executor for timeout-wrapped API calls
        logger.info("MarketDataAnalyzer initialized")
    
    def fetch_candlesticks(
        self, 
        pair: str, 
        interval: str = '1h', 
        limit: int = 200
    ) -> Optional[List[MarketData]]:
        """
        Fetch candlestick data from CoinDCX API with timeout protection.
        Falls back to synthetic data for paper trading if API unavailable.
        
        Args:
            pair: Trading pair (e.g., 'BTCINR')
            interval: Candle interval ('1m', '5m', '1h', '4h', '1d')
            limit: Number of candles to fetch (max 200+)
            
        Returns:
            List of MarketData objects or None if error
        """
        try:
            # Fetch candlesticks with timeout protection (15 seconds max)
            future = self._executor.submit(self.api_client.get_candlesticks, pair, interval, limit)
            response, error = future.result(timeout=15)  # 15-second timeout

            # If API returns empty or error
            if not response or len(response) == 0:
                logger.warning(f"✗ Candlestick API returned empty for {pair}: {error}")
                # In live mode we must NOT silently generate synthetic data
                if Config.TRADING_MODE == 'live':
                    logger.error(f"LIVE mode: not falling back to synthetic data for {pair}")
                    return None
                logger.warning(f"⚠️  [FALLBACK] Generating SYNTHETIC candlestick data for {pair}")
                if error:
                    logger.warning(f"   Reason: {error}")
                return self._generate_synthetic_candlesticks(pair, limit)

            candles = []
            for item in response:
                candles.append(MarketData(
                    timestamp=int(item.get('time', 0)),
                    open_price=float(item.get('open', 0)),
                    high=float(item.get('high', 0)),
                    low=float(item.get('low', 0)),
                    close=float(item.get('close', 0)),
                    volume=float(item.get('volume', 0))
                ))

            # Sort by timestamp ascending
            candles.sort(key=lambda x: x.timestamp)
            self.candle_cache[pair] = candles
            logger.debug(f"✓ Fetched {len(candles)} REAL candles for {pair}/{interval}")
            return candles

        except FutureTimeoutError:
            logger.error(f"✗ TIMEOUT fetching candlesticks for {pair} (15s exceeded)")
            if Config.TRADING_MODE == 'live':
                logger.error(f"LIVE mode: timeout fetching real candles for {pair} — not falling back to synthetic")
                return None
            logger.warning(f"⚠️  [FALLBACK] Falling back to synthetic data for {pair}")
            return self._generate_synthetic_candlesticks(pair, limit)
        except Exception as e:
            logger.error(f"✗ Exception fetching candlesticks for {pair}: {e}")
            if Config.TRADING_MODE == 'live':
                logger.error(f"LIVE mode: exception fetching real candles for {pair} — not falling back to synthetic")
                return None
            logger.warning(f"⚠️  [FALLBACK] Falling back to synthetic data for {pair}")
            # Fallback to synthetic data
            return self._generate_synthetic_candlesticks(pair, limit)
    
    def _generate_synthetic_candlesticks(self, pair: str, limit: int = 200) -> List[MarketData]:
        """
        Generate synthetic OHLCV data for paper trading/testing.
        Creates realistic candlestick data with trending price action.
        
        Args:
            pair: Trading pair
            limit: Number of candles to generate
            
        Returns:
            List of synthetic MarketData objects
        """
        import random
        import time as time_module
        
        candles = []
        
        # Use last known price for continuity between cycles, or starting price
        starting_prices = {
            'BTCINR': 2500000,
            'ETHINR': 180000,
            'ADAINR': 45,
            'DOGE INR': 8,
        }
        
        if pair in MarketDataAnalyzer._last_synthetic_price:
            current_price = MarketDataAnalyzer._last_synthetic_price[pair]
        else:
            current_price = starting_prices.get(pair, 100000)
        current_time = int(time_module.time()) - (limit * 3600)  # Start limit hours ago
        
        for i in range(limit):
            # Unbiased random walk (no directional bias)
            daily_change = random.gauss(0.0, 0.015)  # Mean 0%, stdev 1.5%
            open_price = current_price
            
            # Create OHLCV with realistic ranges
            high = current_price * (1 + abs(random.gauss(0, 0.01)))
            low = current_price * (1 - abs(random.gauss(0, 0.01)))
            close = current_price * (1 + daily_change)
            volume = random.uniform(100, 1000)  # Arbitrary volume
            
            candles.append(MarketData(
                timestamp=current_time,
                open_price=open_price,
                high=max(open_price, high, close),
                low=min(open_price, low, close),
                close=close,
                volume=volume
            ))
            
            current_price = close
            current_time += 3600  # Next hour
        
        # Store last price for continuity across cycles
        MarketDataAnalyzer._last_synthetic_price[pair] = current_price
        
        logger.info(f"Generated {limit} synthetic candles for {pair}")
        return candles
    
    # ============ MOVING AVERAGES ============
    
    def calculate_sma(self, prices: List[float], period: int) -> List[float]:
        """
        Calculate Simple Moving Average (SMA).
        
        Formula: SMA = Sum(close, period) / period
        
        Args:
            prices: List of closing prices
            period: Period (20, 50, 200)
            
        Returns:
            List of SMA values
        """
        if len(prices) < period:
            return []
        
        sma = []
        for i in range(len(prices) - period + 1):
            avg = sum(prices[i:i+period]) / period
            sma.append(avg)
        
        return sma
    
    def calculate_ema(self, prices: List[float], period: int) -> List[float]:
        """
        Calculate Exponential Moving Average (EMA).
        
        Formula: EMA = (Close - EMA_prev) * multiplier + EMA_prev
        Multiplier = 2 / (period + 1)
        
        Args:
            prices: List of closing prices
            period: Period (12, 26)
            
        Returns:
            List of EMA values
        """
        if len(prices) < period:
            return []
        
        multiplier = 2 / (period + 1)
        ema = [sum(prices[:period]) / period]  # First EMA is SMA
        
        for price in prices[period:]:
            ema.append((price - ema[-1]) * multiplier + ema[-1])
        
        return ema
    
    # ============ MOMENTUM INDICATORS ============
    
    def calculate_rsi(self, prices: List[float], period: int = 14) -> List[float]:
        """
        Calculate Relative Strength Index (RSI).
        
        Formula: RSI = 100 - (100 / (1 + RS))
        RS = Avg Gain / Avg Loss
        
        Args:
            prices: List of closing prices
            period: Period (default 14)
            
        Returns:
            List of RSI values (0-100)
        """
        if len(prices) < period + 1:
            return []
        
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains[:period])
        avg_loss = np.mean(losses[:period])
        
        rsi = []
        for i in range(period, len(deltas)):
            avg_gain = (avg_gain * (period - 1) + gains[i]) / period
            avg_loss = (avg_loss * (period - 1) + losses[i]) / period
            
            rs = avg_gain / avg_loss if avg_loss != 0 else 0
            rsi_val = 100 - (100 / (1 + rs)) if rs > 0 else 0
            rsi.append(rsi_val)
        
        return rsi
    
    def calculate_macd(
        self, 
        prices: List[float], 
        fast: int = 12, 
        slow: int = 26, 
        signal: int = 9
    ) -> Tuple[List[float], List[float], List[float]]:
        """
        Calculate MACD (Moving Average Convergence Divergence).
        
        Formula:
        - MACD = EMA12 - EMA26
        - Signal Line = EMA9 of MACD
        - Histogram = MACD - Signal Line
        
        Args:
            prices: List of closing prices
            fast: Fast period (default 12)
            slow: Slow period (default 26)
            signal: Signal line period (default 9)
            
        Returns:
            Tuple of (MACD, Signal Line, Histogram)
        """
        if len(prices) < slow:
            return [], [], []
        
        ema_fast = self.calculate_ema(prices, fast)
        ema_slow = self.calculate_ema(prices, slow)
        
        # MACD line
        macd_line = [f - s for f, s in zip(ema_fast[-(len(ema_slow)):], ema_slow)]
        
        # Signal line (EMA of MACD)
        signal_line = self.calculate_ema(macd_line, signal) if len(macd_line) >= signal else []
        
        # Histogram
        histogram = [m - s for m, s in zip(macd_line[-(len(signal_line)):], signal_line)]
        
        return macd_line, signal_line, histogram
    
    # ============ VOLATILITY INDICATORS ============
    
    def calculate_bollinger_bands(
        self, 
        prices: List[float], 
        period: int = 20, 
        std_dev: float = 2.0
    ) -> Tuple[List[float], List[float], List[float]]:
        """
        Calculate Bollinger Bands.
        
        Formula:
        - Middle Band = SMA(period)
        - Upper Band = Middle + (StdDev * std_dev)
        - Lower Band = Middle - (StdDev * std_dev)
        
        Args:
            prices: List of closing prices
            period: Period (default 20)
            std_dev: Standard deviation multiplier (default 2.0)
            
        Returns:
            Tuple of (Upper, Middle, Lower) bands
        """
        if len(prices) < period:
            return [], [], []
        
        upper_band = []
        middle_band = []
        lower_band = []
        
        for i in range(len(prices) - period + 1):
            segment = prices[i:i+period]
            sma = sum(segment) / period
            std = np.std(segment)
            
            middle_band.append(sma)
            upper_band.append(sma + (std * std_dev))
            lower_band.append(sma - (std * std_dev))
        
        return upper_band, middle_band, lower_band
    
    def calculate_atr(
        self, 
        candles: List[MarketData], 
        period: int = 14
    ) -> List[float]:
        """
        Calculate Average True Range (ATR).
        
        Formula:
        - True Range = max(high-low, abs(high-close_prev), abs(low-close_prev))
        - ATR = EMA of True Range
        
        Args:
            candles: List of MarketData objects
            period: Period (default 14)
            
        Returns:
            List of ATR values
        """
        if len(candles) < 2:
            return []
        
        tr_values = []
        for i in range(1, len(candles)):
            high_low = candles[i].high - candles[i].low
            high_close = abs(candles[i].high - candles[i-1].close)
            low_close = abs(candles[i].low - candles[i-1].close)
            tr = max(high_low, high_close, low_close)
            tr_values.append(tr)
        
        # ATR is EMA of True Range
        atr = self.calculate_ema(tr_values, period)
        return atr
    
    def calculate_adx(
        self, 
        candles: List[MarketData], 
        period: int = 14
    ) -> List[float]:
        """
        Calculate Average Directional Index (ADX).
        
        Measures trend strength (0-100). Values > 20 indicate strong trend.
        
        Args:
            candles: List of MarketData objects
            period: Period (default 14)
            
        Returns:
            List of ADX values (0-100)
        """
        if len(candles) < period + 1:
            return []
        
        # Calculate +DM and -DM
        plus_dm = []
        minus_dm = []
        tr_values = []
        
        for i in range(1, len(candles)):
            high_diff = candles[i].high - candles[i-1].high
            low_diff = candles[i-1].low - candles[i].low
            
            plus_dm.append(max(high_diff, 0))
            minus_dm.append(max(low_diff, 0))
            
            tr = max(
                candles[i].high - candles[i].low,
                abs(candles[i].high - candles[i-1].close),
                abs(candles[i].low - candles[i-1].close)
            )
            tr_values.append(tr)
        
        # Smooth TR, +DM, -DM
        tr_smooth = sum(tr_values[:period]) / period
        plus_dm_smooth = sum(plus_dm[:period]) / period
        minus_dm_smooth = sum(minus_dm[:period]) / period
        
        # Calculate +DI and -DI
        di_plus = []
        di_minus = []
        
        for i in range(period, len(tr_values)):
            tr_smooth = (tr_smooth * (period - 1) + tr_values[i]) / period
            plus_dm_smooth = (plus_dm_smooth * (period - 1) + plus_dm[i]) / period
            minus_dm_smooth = (minus_dm_smooth * (period - 1) + minus_dm[i]) / period
            
            di_plus.append((plus_dm_smooth / tr_smooth * 100) if tr_smooth != 0 else 0)
            di_minus.append((minus_dm_smooth / tr_smooth * 100) if tr_smooth != 0 else 0)
        
        # Calculate ADX
        adx = []
        dx_values = []
        
        for plus, minus in zip(di_plus, di_minus):
            di_diff = abs(plus - minus)
            di_sum = plus + minus
            dx = (di_diff / di_sum * 100) if di_sum != 0 else 0
            dx_values.append(dx)
        
        # Smooth DX to get ADX
        if len(dx_values) >= period:
            adx_smooth = sum(dx_values[:period]) / period
            adx.append(adx_smooth)
            
            for dx in dx_values[period:]:
                adx_smooth = (adx_smooth * (period - 1) + dx) / period
                adx.append(adx_smooth)
        
        return adx
    
    # ============ VOLUME INDICATORS ============
    
    def calculate_vwap(self, candles: List[MarketData]) -> List[float]:
        """
        Calculate Volume-Weighted Average Price (VWAP).
        
        Formula: VWAP = Cumsum(Price * Volume) / Cumsum(Volume)
        
        Args:
            candles: List of MarketData objects
            
        Returns:
            List of VWAP values
        """
        if not candles:
            return []
        
        vwap = []
        cumsum_pv = 0
        cumsum_v = 0
        
        for candle in candles:
            typical_price = (candle.high + candle.low + candle.close) / 3
            cumsum_pv += typical_price * candle.volume
            cumsum_v += candle.volume
            
            vwap_val = cumsum_pv / cumsum_v if cumsum_v != 0 else 0
            vwap.append(vwap_val)
        
        return vwap
    
    # ============ SUPPORT & RESISTANCE ============
    
    def calculate_support_resistance(
        self, 
        candles: List[MarketData], 
        lookback: int = 20
    ) -> Tuple[float, float]:
        """
        Calculate support and resistance levels.
        
        Args:
            candles: List of MarketData objects
            lookback: Number of candles to analyze
            
        Returns:
            Tuple of (support, resistance)
        """
        if len(candles) < lookback:
            lookback = len(candles)
        
        recent = candles[-lookback:]
        lows = [c.low for c in recent]
        highs = [c.high for c in recent]
        
        support = min(lows)
        resistance = max(highs)
        
        return support, resistance
    
    # ============ ANALYSIS AND SIGNALS ============
    
    def analyze_market(
        self, 
        pair: str, 
        interval: str = '1h'
    ) -> Dict[str, any]:
        """
        Comprehensive market analysis.
        
        Args:
            pair: Trading pair
            interval: Candle interval
            
        Returns:
            Dict with all indicator values
        """
        candles = self.fetch_candlesticks(pair, interval, 200)
        if not candles or len(candles) < 20:
            logger.warning(f"Insufficient data for {pair}")
            return {}
        
        closes = [c.close for c in candles]
        
        # Calculate all indicators
        sma_20 = self.calculate_sma(closes, 20)
        sma_50 = self.calculate_sma(closes, 50)
        sma_200 = self.calculate_sma(closes, 200)
        
        ema_12 = self.calculate_ema(closes, 12)
        ema_26 = self.calculate_ema(closes, 26)
        
        rsi = self.calculate_rsi(closes, 14)
        macd_line, signal_line, histogram = self.calculate_macd(closes)
        
        upper_bb, middle_bb, lower_bb = self.calculate_bollinger_bands(closes)
        atr = self.calculate_atr(candles)
        adx = self.calculate_adx(candles)
        vwap = self.calculate_vwap(candles)
        
        support, resistance = self.calculate_support_resistance(candles)
        
        analysis = {
            'pair': pair,
            'interval': interval,
            'timestamp': candles[-1].timestamp,
            'price': closes[-1],
            'support': support,
            'resistance': resistance,
            'sma_20': sma_20[-1] if sma_20 else None,
            'sma_50': sma_50[-1] if sma_50 else None,
            'sma_200': sma_200[-1] if sma_200 else None,
            'ema_12': ema_12[-1] if ema_12 else None,
            'ema_26': ema_26[-1] if ema_26 else None,
            'rsi': rsi[-1] if rsi else None,
            'macd': macd_line[-1] if macd_line else None,
            'macd_signal': signal_line[-1] if signal_line else None,
            'macd_histogram': histogram[-1] if histogram else None,
            'bb_upper': upper_bb[-1] if upper_bb else None,
            'bb_middle': middle_bb[-1] if middle_bb else None,
            'bb_lower': lower_bb[-1] if lower_bb else None,
            'atr': atr[-1] if atr else None,
            'adx': adx[-1] if adx else None,
            'vwap': vwap[-1] if vwap else None,
            # Historical series for divergence & crossover detection
            'rsi_history': rsi[-5:] if len(rsi) >= 5 else rsi,
            'macd_histogram_history': histogram[-5:] if len(histogram) >= 5 else histogram,
            'closes_history': closes[-30:],
            'highs_history': [c.high for c in candles[-30:]],
            'lows_history': [c.low for c in candles[-30:]],
            'volumes_history': [c.volume for c in candles[-30:]],
            # Bollinger Band width for squeeze detection
            'bb_width': ((upper_bb[-1] - lower_bb[-1]) / middle_bb[-1]) if (upper_bb and middle_bb and lower_bb and middle_bb[-1] != 0) else None,
            # Previous EMA values for crossover detection
            'ema_12_prev': ema_12[-2] if len(ema_12) >= 2 else None,
            'ema_26_prev': ema_26[-2] if len(ema_26) >= 2 else None,
            'macd_prev': macd_line[-2] if len(macd_line) >= 2 else None,
            'macd_signal_prev': signal_line[-2] if len(signal_line) >= 2 else None,
            # Ichimoku components
            'ichimoku': self._calculate_ichimoku(candles),
        }
        
        logger.debug(f"Market analysis for {pair}: price={analysis['price']:.2f}")
        return analysis
    
    def _calculate_ichimoku(self, candles: List[MarketData]) -> Optional[Dict]:
        """Calculate Ichimoku Cloud components"""
        if len(candles) < 52:
            return None
        
        highs = [c.high for c in candles]
        lows = [c.low for c in candles]
        closes = [c.close for c in candles]
        
        def midpoint(h_data, l_data, period):
            return (max(h_data[-period:]) + min(l_data[-period:])) / 2
        
        tenkan = midpoint(highs, lows, 9)  # Conversion line (9-period)
        kijun = midpoint(highs, lows, 26)  # Base line (26-period)
        senkou_a = (tenkan + kijun) / 2  # Leading Span A
        senkou_b = midpoint(highs, lows, 52)   # Leading Span B (52-period)
        
        # Chikou: current price vs 26 periods ago
        chikou_above = closes[-1] > closes[-27] if len(closes) > 27 else False
        
        cloud_top = max(senkou_a, senkou_b)
        cloud_bottom = min(senkou_a, senkou_b)
        cloud_green = senkou_a > senkou_b
        
        return {
            'tenkan': tenkan,
            'kijun': kijun,
            'senkou_a': senkou_a,
            'senkou_b': senkou_b,
            'cloud_top': cloud_top,
            'cloud_bottom': cloud_bottom,
            'cloud_green': cloud_green,
            'chikou_above': chikou_above,
            'price_above_cloud': closes[-1] > cloud_top,
            'price_below_cloud': closes[-1] < cloud_bottom,
        }
