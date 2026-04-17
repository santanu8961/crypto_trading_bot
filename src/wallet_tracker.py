"""
Wallet Balance Tracker - Real-Time Account Accountability

Tracks all coin holdings from the CoinDCX exchange and monitors balance changes.
Ensures bot always knows actual account balance and available funds.
"""

import logging
from dataclasses import dataclass
from typing import Dict, Optional, Tuple
from decimal import Decimal

logger = logging.getLogger(__name__)


@dataclass
class CoinBalance:
    """Individual coin balance info"""
    currency: str
    balance: float  # Total balance
    locked: float   # Locked in orders
    available: float  # Free to trade
    
    def __post_init__(self):
        # Recalculate available if not set
        if self.available == 0 and self.balance > 0:
            self.available = self.balance - self.locked
    
    @property
    def utilization_percent(self) -> float:
        """Percentage of balance locked in orders"""
        if self.balance == 0:
            return 0.0
        return (self.locked / self.balance) * 100
    
    def __repr__(self) -> str:
        return f"{self.currency}: ₹{self.balance:,.2f} (Free: ₹{self.available:,.2f}, Locked: ₹{self.locked:,.2f})"


class WalletTracker:
    """
    Real-time wallet balance tracker
    
    Fetches and monitors account balances from CoinDCX API.
    Provides accountability for all coins in the account.
    """
    
    def __init__(self, api_client):
        """
        Initialize wallet tracker
        
        Args:
            api_client: CoinDCXClient instance
        """
        self.api_client = api_client
        self.coin_holdings: Dict[str, CoinBalance] = {}
        self.last_fetch_time = None
        self.inr_balance = 0.0
        self.total_portfolio_value = 0.0
    
    def fetch_wallet_balance(self) -> Tuple[bool, Optional[str]]:
        """
        Fetch wallet balance from CoinDCX API
        
        Returns:
            (success: bool, error: Optional[str])
            - success: True if fetch succeeded
            - error: Error message if failed
        """
        try:
            data, error = self.api_client.get_balances()
            
            if error:
                logger.error(f"Failed to fetch wallet balance: {error}")
                return False, error
            
            # Handle both response formats:
            # Format 1: Direct list response [{'currency': 'INR', 'balance': 12000, 'locked_balance': 0}, ...]
            # Format 2: Dict with 'balance' key {'balance': [...]}
            balance_list = None
            if isinstance(data, list):
                balance_list = data
            elif isinstance(data, dict) and 'balance' in data:
                balance_list = data['balance']
            else:
                logger.error(f"Unexpected response format: {data}")
                return False, "Invalid response format"
            
            if not balance_list:
                logger.error("Empty balance list")
                return False, "Empty balance response"
            
            # Parse balances
            self.coin_holdings = {}
            self.inr_balance = 0.0
            
            for balance_item in balance_list:
                currency = balance_item.get('currency', '').upper()
                balance = float(balance_item.get('balance', 0))
                locked = float(balance_item.get('locked_balance', 0))
                available = balance - locked
                
                if balance > 0 or locked > 0:  # Only track coins with balance
                    coin = CoinBalance(
                        currency=currency,
                        balance=balance,
                        locked=locked,
                        available=available
                    )
                    self.coin_holdings[currency] = coin
                    
                    # Track INR specifically (base currency)
                    if currency == 'INR':
                        self.inr_balance = available
                        logger.info(f"✅ Wallet: {currency} = ₹{balance:,.2f} (Available: ₹{available:,.2f}, Locked: ₹{locked:,.2f})")
                    else:
                        logger.info(f"📍 Holding: {coin}")
            
            # Calculate total portfolio value (we'll need current prices for this)
            self.last_fetch_time = __import__('time').time()
            
            if not self.coin_holdings:
                logger.warning("Wallet contains no coins (empty account)")
                return True, None
            
            logger.info(f"✅ Fetched {len(self.coin_holdings)} coin holdings")
            return True, None
        
        except Exception as e:
            error_msg = f"Exception fetching wallet: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def get_inr_balance(self) -> float:
        """Get available INR balance"""
        return self.inr_balance
    
    def get_coin_balance(self, currency: str) -> Optional[CoinBalance]:
        """
        Get balance for specific coin
        
        Args:
            currency: Coin symbol (e.g., 'BTC', 'ETH', 'SOL')
        
        Returns:
            CoinBalance object or None if not found
        """
        return self.coin_holdings.get(currency.upper())
    
    def get_all_holdings(self) -> Dict[str, CoinBalance]:
        """Get all coin holdings"""
        return self.coin_holdings.copy()
    
    def has_sufficient_inr(self, amount_needed: float) -> bool:
        """
        Check if account has sufficient INR balance
        
        Args:
            amount_needed: Amount required in INR
        
        Returns:
            True if balance >= amount_needed
        """
        return self.inr_balance >= amount_needed
    
    def print_wallet_summary(self) -> None:
        """Print formatted wallet summary to logs"""
        logger.info("=" * 80)
        logger.info("🏦 WALLET SUMMARY")
        logger.info("=" * 80)
        
        if not self.coin_holdings:
            logger.info("No coins in wallet")
            logger.info("=" * 80)
            return
        
        # Print each coin
        for currency, coin in sorted(self.coin_holdings.items()):
            if currency == 'INR':
                logger.info(f"💰 {coin}")
            else:
                logger.info(f"📍 {coin}")
        
        # Summary stats
        total_coins = len(self.coin_holdings)
        total_locked = sum(c.locked for c in self.coin_holdings.values())
        
        logger.info("-" * 80)
        logger.info(f"Total holdings: {total_coins} currencies")
        logger.info(f"Total locked in orders: ₹{total_locked:,.2f}")
        logger.info(f"Available INR: ₹{self.inr_balance:,.2f}")
        logger.info("=" * 80)
    
    def validate_trading_balance(self, required_amount: float, pair: str) -> Tuple[bool, str]:
        """
        Validate if sufficient balance exists for a trade
        
        Args:
            required_amount: Amount needed in INR
            pair: Trading pair (e.g., 'BTCINR')
        
        Returns:
            (is_valid: bool, message: str)
        """
        if self.inr_balance < required_amount:
            return False, (
                f"Insufficient balance for {pair}: "
                f"Need ₹{required_amount:,.2f} but have ₹{self.inr_balance:,.2f}"
            )
        
        return True, f"✅ Sufficient balance: ₹{self.inr_balance:,.2f} >= ₹{required_amount:,.2f}"
