"""Portfolio Management System

Tracks positions, calculates P&L, and monitors performance metrics.
Provides position status, performance analytics, and daily reporting.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import statistics

from src.api_client import CoinDCXClient

logger = logging.getLogger(__name__)


@dataclass
class Position:
    """Open position container"""
    market: str
    side: str                       # 'buy' or 'sell'
    quantity: float
    entry_price: float
    entry_time: datetime
    stop_loss_price: float
    take_profit_price: float
    order_id: str = ""              # CoinDCX order ID (optional)
    
    @property
    def entry_value(self) -> float:
        """Total entry cost"""
        return self.quantity * self.entry_price
    
    def calculate_unrealized_pnl(self, current_price: float) -> float:
        """Calculate unrealized P&L"""
        if self.side == 'buy':
            return self.quantity * (current_price - self.entry_price)
        else:  # sell
            return self.quantity * (self.entry_price - current_price)
    
    def calculate_unrealized_pnl_percent(self, current_price: float) -> float:
        """Calculate unrealized P&L percentage"""
        if self.entry_price == 0:
            return 0.0
        pnl = self.calculate_unrealized_pnl(current_price)
        return (pnl / self.entry_value) * 100
    
    def is_in_profit(self, current_price: float) -> bool:
        """Check if position is profitable"""
        return self.calculate_unrealized_pnl(current_price) > 0


@dataclass
class Trade:
    """Completed trade"""
    market: str
    side: str
    entry_price: float
    exit_price: float
    quantity: float
    entry_time: datetime
    exit_time: datetime
    entry_signal: str
    exit_signal: str
    fee: float = 0.0
    
    @property
    def gross_pnl(self) -> float:
        """P&L before fees"""
        if self.side == 'buy':
            return self.quantity * (self.exit_price - self.entry_price)
        else:  # sell
            return self.quantity * (self.entry_price - self.exit_price)
    
    @property
    def net_pnl(self) -> float:
        """P&L after fees"""
        return self.gross_pnl - self.fee
    
    @property
    def pnl_percent(self) -> float:
        """P&L percentage"""
        entry_value = self.quantity * self.entry_price
        if entry_value == 0:
            return 0.0
        return (self.net_pnl / entry_value) * 100
    
    @property
    def duration(self) -> float:
        """Trade duration in hours"""
        delta = self.exit_time - self.entry_time
        return delta.total_seconds() / 3600
    
    def __repr__(self) -> str:
        return (f"Trade({self.market} {self.side} {self.quantity:.8f} "
                f"${self.entry_price:.2f}-${self.exit_price:.2f}, "
                f"PnL=${self.net_pnl:.2f} ({self.pnl_percent:.2f}%))")


@dataclass
class PerformanceMetrics:
    """Daily/weekly performance metrics"""
    date: datetime
    starting_balance: float
    ending_balance: float
    daily_pnl: float
    trades_count: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    profit_factor: float
    sharpe_ratio: float
    max_drawdown: float
    
    @property
    def daily_return(self) -> float:
        """Daily return percentage"""
        if self.starting_balance == 0:
            return 0.0
        return (self.daily_pnl / self.starting_balance) * 100


class PortfolioManager:
    """
    Portfolio Management Engine.
    
    Tracks:
    - Open positions
    - Trade history
    - Daily/weekly performance metrics
    - Account equity and balance
    - Risk-adjusted returns (Sharpe ratio)
    """
    
    def __init__(self, api_client: CoinDCXClient):
        """
        Initialize PortfolioManager.
        
        Args:
            api_client: CoinDCXClient instance
        """
        self.api_client = api_client
        self.positions: Dict[str, Position] = {}
        self.trade_history: List[Trade] = []
        self.balances: Dict[str, float] = {}
        self.daily_metrics: List[PerformanceMetrics] = []
        logger.info("PortfolioManager initialized")
    
    # ============ BALANCE & EQUITY ============
    
    def fetch_balances(self) -> Dict[str, float]:
        """
        Fetch account balances from exchange.
        
        Returns:
            Dict of currency: balance
        """
        try:
            response, error = self.api_client.get_balances()
            if error or not response:
                logger.warning(f"Failed to fetch balances: {error}")
                return {}
            
            self.balances = {}
            for item in response:
                currency = item.get('currency', '')
                balance = float(item.get('balance', 0))
                self.balances[currency] = balance
            
            logger.debug(f"Balances fetched: {len(self.balances)} currencies")
            return self.balances
            
        except Exception as e:
            logger.error(f"Error fetching balances: {e}")
            return {}
    
    def get_total_equity(self) -> float:
        """
        Calculate total account equity in USD.
        
        Returns:
            Total equity value
        """
        return sum(self.balances.values())
    
    def get_available_balance(self, currency: str = 'USD') -> float:
        """Get available balance for a currency"""
        return self.balances.get(currency, 0.0)
    
    # ============ POSITION MANAGEMENT ============
    
    def open_position(self, position: Position) -> None:
        """Record an opened position"""
        self.positions[position.market] = position
        logger.info(f"Position opened: {position.market} {position.side} {position.quantity:.8f} @ ${position.entry_price:.2f}")
    
    def close_position(self, market: str, exit_price: float, exit_signal: str) -> Optional[Trade]:
        """
        Close an open position and record trade.
        
        Args:
            market: Trading pair
            exit_price: Exit price
            exit_signal: Exit signal reason
            
        Returns:
            Completed Trade object
        """
        if market not in self.positions:
            logger.warning(f"No open position for {market}")
            return None
        
        position = self.positions[market]
        
        trade = Trade(
            market=market,
            side=position.side,
            quantity=position.quantity,
            entry_price=position.entry_price,
            exit_price=exit_price,
            entry_time=position.entry_time,
            exit_time=datetime.now(),
            entry_signal="",  # Would be set from strategy
            exit_signal=exit_signal
        )
        
        self.trade_history.append(trade)
        del self.positions[market]
        
        # Update balance to reflect realized P&L
        # Find the currency from the market pair
        for currency in ['INR', 'USDT', 'USD']:
            if currency in self.balances:
                self.balances[currency] += trade.net_pnl
                break
        
        logger.info(f"Position closed: {trade}")
        logger.info(f"Trade summary: PnL=${trade.net_pnl:.2f} ({trade.pnl_percent:.2f}%), Duration={trade.duration:.2f}h")
        
        return trade
    
    def get_open_positions(self) -> Dict[str, Position]:
        """Get all open positions"""
        return self.positions.copy()
    
    def get_position_for_market(self, market: str) -> Optional[Position]:
        """Get position for specific market"""
        return self.positions.get(market)
    
    def update_position_status(self, market: str, current_price: float) -> Optional[Position]:
        """Update position with current price data"""
        if market not in self.positions:
            return None
        
        position = self.positions[market]
        pnl = position.calculate_unrealized_pnl(current_price)
        pnl_pct = position.calculate_unrealized_pnl_percent(current_price)
        
        logger.debug(f"{market}: Price={current_price:.2f}, "
                    f"Unrealized PnL=${pnl:.2f} ({pnl_pct:.2f}%)")
        
        return position
    
    # ============ PERFORMANCE METRICS ============
    
    def calculate_realized_pnl(self) -> float:
        """Calculate total realized P&L from trades"""
        return sum(trade.net_pnl for trade in self.trade_history)
    
    def calculate_unrealized_pnl(self, current_prices: Dict[str, float]) -> float:
        """
        Calculate total unrealized P&L.
        
        Args:
            current_prices: Dict of market: current_price
            
        Returns:
            Total unrealized P&L
        """
        total = 0.0
        for market, position in self.positions.items():
            current_price = current_prices.get(market, position.entry_price)
            total += position.calculate_unrealized_pnl(current_price)
        
        return total
    
    def calculate_win_rate(self) -> float:
        """Calculate win rate percentage"""
        if not self.trade_history:
            return 0.0
        
        winning = sum(1 for t in self.trade_history if t.net_pnl > 0)
        return (winning / len(self.trade_history)) * 100
    
    def calculate_profit_factor(self) -> float:
        """
        Calculate profit factor.
        
        Formula: Gross Wins / Gross Losses
        """
        gross_wins = sum(abs(t.net_pnl) for t in self.trade_history if t.net_pnl > 0)
        gross_losses = sum(abs(t.net_pnl) for t in self.trade_history if t.net_pnl < 0)
        
        if gross_losses == 0:
            return float('inf') if gross_wins > 0 else 0.0
        
        return gross_wins / gross_losses
    
    def calculate_sharpe_ratio(self, risk_free_rate: float = 0.02) -> float:
        """
        Calculate Sharpe Ratio (annualized).
        
        Formula: (Expected Return - Risk Free Rate) / Volatility
        
        Args:
            risk_free_rate: Annual risk-free rate (default 2%)
            
        Returns:
            Sharpe ratio
        """
        if not self.trade_history:
            return 0.0
        
        # Daily returns
        returns = []
        for trade in self.trade_history:
            daily_return = trade.pnl_percent / 100  # Convert to decimal
            returns.append(daily_return)
        
        if len(returns) < 2:
            return 0.0
        
        avg_return = statistics.mean(returns)
        std_dev = statistics.stdev(returns) if len(returns) > 1 else 1.0
        
        if std_dev == 0:
            return 0.0
        
        # Annualize (assuming ~252 trading days)
        annual_return = avg_return * 252
        annual_volatility = std_dev * (252 ** 0.5)
        
        sharpe = (annual_return - risk_free_rate) / annual_volatility
        return max(0.0, sharpe)  # Cap at 0 minimum
    
    def calculate_max_drawdown(self) -> Tuple[float, float]:
        """
        Calculate maximum drawdown.
        
        Formula: (Peak - Trough) / Peak
        
        Returns:
            Tuple of (max_drawdown_percent, max_drawdown_amount)
        """
        if not self.trade_history:
            return 0.0, 0.0
        
        # Calculate cumulative balance
        balance = 0.0
        peak = 0.0
        max_dd_amount = 0.0
        max_dd_pct = 0.0
        
        for trade in self.trade_history:
            balance += trade.net_pnl
            
            if balance >= peak:
                peak = balance
            else:
                dd_amount = peak - balance
                if dd_amount > max_dd_amount:
                    max_dd_amount = dd_amount
                    max_dd_pct = dd_amount / peak * 100 if peak > 0 else 0
        
        return max_dd_pct, max_dd_amount
    
    def get_trade_history(self, limit: int = 100) -> List[Trade]:
        """Get recent trade history"""
        return self.trade_history[-limit:]
    
    def get_summary(self) -> Dict[str, any]:
        """
        Get comprehensive portfolio summary.
        
        Returns:
            Dict with all performance metrics
        """
        total_equity = self.get_total_equity()
        realized_pnl = self.calculate_realized_pnl()
        win_rate = self.calculate_win_rate()
        profit_factor = self.calculate_profit_factor()
        sharpe = self.calculate_sharpe_ratio()
        max_dd_pct, max_dd_amt = self.calculate_max_drawdown()
        
        return {
            'total_equity': total_equity,
            'open_positions': len(self.positions),
            'closed_trades': len(self.trade_history),
            'realized_pnl': realized_pnl,
            'realized_pnl_percent': (realized_pnl / total_equity * 100) if total_equity > 0 else 0,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'sharpe_ratio': sharpe,
            'max_drawdown': max_dd_pct,
            'max_drawdown_amount': max_dd_amt,
            'positions': [
                {
                    'market': m,
                    'side': p.side,
                    'quantity': p.quantity,
                    'entry_price': p.entry_price
                }
                for m, p in self.positions.items()
            ]
        }
    
    def log_daily_summary(self, starting_balance: float) -> None:
        """Log daily performance summary"""
        ending_balance = self.get_total_equity()
        daily_pnl = ending_balance - starting_balance
        
        trades_today = len([t for t in self.trade_history 
                           if t.exit_time.date() == datetime.now().date()])
        
        logger.info("="*70)
        logger.info("DAILY SUMMARY")
        logger.info(f"Starting Balance: ${starting_balance:.2f}")
        logger.info(f"Ending Balance:   ${ending_balance:.2f}")
        logger.info(f"Daily P&L:        ${daily_pnl:.2f} ({daily_pnl/starting_balance*100:.2f}%)")
        logger.info(f"Trades Today:     {trades_today}")
        logger.info(f"Win Rate:         {self.calculate_win_rate():.2f}%")
        logger.info(f"Sharpe Ratio:     {self.calculate_sharpe_ratio():.2f}")
        logger.info("="*70)
