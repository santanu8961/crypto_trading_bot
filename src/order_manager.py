"""Order Management System

Handles order placement, tracking, and lifecycle management.
Supports limit orders, market orders, bracket orders, and OCO orders.
"""

import uuid
import logging
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Dict, Optional, List, Tuple
from src.api_client import CoinDCXClient
from src.exceptions import (
    InvalidOrderError, OrderExecutionError, InsufficientFundsError
)

logger = logging.getLogger(__name__)


class OrderStatus(Enum):
    """Order status states"""
    PENDING = "pending"              # Waiting for execution
    FILLED = "filled"               # Fully filled
    PARTIALLY_FILLED = "partial"    # Partially filled
    CANCELLED = "cancelled"         # User-cancelled
    REJECTED = "rejected"           # Rejected by exchange
    EXPIRED = "expired"             # Order expired


class OrderType(Enum):
    """Order execution types"""
    LIMIT = "limit"                 # Specified price
    MARKET = "market"               # Best available price
    BRACKET = "bracket"             # Entry + SL + TP
    OCO = "oco"                     # One-Cancels-Other


@dataclass
class Order:
    """Order container"""
    client_order_id: str
    market: str                      # Trading pair (e.g., BTCUSD)
    side: str                        # 'buy' or 'sell'
    quantity: float                  # Amount
    price: float                     # Price for limit orders
    order_type: OrderType = OrderType.LIMIT
    status: OrderStatus = OrderStatus.PENDING
    filled_quantity: float = 0.0
    filled_price: float = 0.0        # Average filled price
    fee: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    filled_at: Optional[datetime] = None
    exchange_order_id: Optional[str] = None  # ID from exchange
    
    @property
    def is_filled(self) -> bool:
        """Check if order is completely filled"""
        return self.status == OrderStatus.FILLED
    
    @property
    def filled_percent(self) -> float:
        """Percentage filled"""
        if self.quantity == 0:
            return 0.0
        return (self.filled_quantity / self.quantity) * 100
    
    def __repr__(self) -> str:
        return (f"Order({self.client_order_id}, {self.market} {self.side} "
                f"{self.quantity:.8f} @ {self.price:.2f}, status={self.status.value})")


@dataclass
class BracketOrder:
    """Bracket order: Entry + Stop Loss + Take Profit"""
    entry_order: Order
    stop_loss_order: Order
    take_profit_order: Order
    status: OrderStatus = OrderStatus.PENDING
    
    def update_status(self) -> None:
        """Update bracket status based on filled orders"""
        if self.entry_order.status == OrderStatus.FILLED:
            self.status = OrderStatus.FILLED
        elif self.entry_order.status == OrderStatus.PENDING:
            self.status = OrderStatus.PENDING
        else:
            self.status = self.entry_order.status


class OrderManager:
    """
    Order Management Engine.
    
    Handles:
    - Order placement (limit, market, bracket, OCO)
    - Order tracking and status updates
    - Order cancellation and modification
    - Order history persistence
    - Fee calculation
    """
    
    def __init__(self, api_client: CoinDCXClient):
        """
        Initialize OrderManager.
        
        Args:
            api_client: CoinDCXClient instance
        """
        self.api_client = api_client
        self.orders: Dict[str, Order] = {}
        self.bracket_orders: Dict[str, BracketOrder] = {}
        self.order_history: List[Order] = []
        logger.info("OrderManager initialized")
    
    def place_limit_order(
        self,
        market: str,
        side: str,
        quantity: float,
        price: float
    ) -> Optional[Order]:
        """
        Place limit order on exchange.
        
        Args:
            market: Trading pair
            side: 'buy' or 'sell'
            quantity: Order quantity
            price: Limit price
            
        Returns:
            Order object or None if failed
        """
        if quantity <= 0 or price <= 0:
            logger.error(f"Invalid order params: qty={quantity}, price={price}")
            raise InvalidOrderError(f"Invalid quantity or price")
        
        client_id = self._generate_client_id(market, side)
        
        try:
            result = self.api_client.create_limit_order(
                market=market,
                side=side,
                quantity=quantity,
                price=price,
                client_order_id=client_id
            )
            
            if not result:
                logger.error(f"Order rejected by exchange: {market} {side}")
                raise OrderExecutionError(f"Order rejected: {market}")
            
            order = Order(
                client_order_id=client_id,
                market=market,
                side=side,
                quantity=quantity,
                price=price,
                order_type=OrderType.LIMIT,
                exchange_order_id=result.get('id')
            )
            
            self.orders[client_id] = order
            logger.info(f"Limit order placed: {order}")
            return order
            
        except Exception as e:
            logger.error(f"Order placement failed: {e}")
            raise OrderExecutionError(f"Failed to place order: {e}")
    
    def place_market_order(
        self,
        market: str,
        side: str,
        quantity: float
    ) -> Optional[Order]:
        """
        Place market order (best available price).
        
        Args:
            market: Trading pair
            side: 'buy' or 'sell'
            quantity: Order quantity
            
        Returns:
            Order object or None if failed
        """
        if quantity <= 0:
            raise InvalidOrderError(f"Invalid quantity: {quantity}")
        
        client_id = self._generate_client_id(market, side)
        
        try:
            result = self.api_client.create_market_order(
                side=side,
                market=market,
                quantity=quantity,
                client_order_id=client_id
            )
            
            # Handle tuple return (result, error)
            if isinstance(result, tuple):
                result, error = result
                if error:
                    raise OrderExecutionError(f"Market order rejected: {error}")
            
            if not result:
                raise OrderExecutionError(f"Market order rejected")
            
            order = Order(
                client_order_id=client_id,
                market=market,
                side=side,
                quantity=quantity,
                price=result.get('price', 0),
                order_type=OrderType.MARKET,
                filled_quantity=quantity,
                filled_price=result.get('price', 0),
                status=OrderStatus.FILLED,
                exchange_order_id=result.get('id')
            )
            
            self.orders[client_id] = order
            self.order_history.append(order)
            logger.info(f"Market order executed: {order}")
            return order
            
        except Exception as e:
            logger.error(f"Market order failed: {e}")
            raise OrderExecutionError(f"Market order failed: {e}")
    
    def place_bracket_order(
        self,
        market: str,
        side: str,
        quantity: float,
        entry_price: float,
        stop_loss_price: float,
        take_profit_price: float
    ) -> Optional[BracketOrder]:
        """
        Place bracket order (entry + SL + TP coordinated).
        
        Args:
            market: Trading pair
            side: 'buy' or 'sell'
            quantity: Order quantity
            entry_price: Entry price
            stop_loss_price: Stop loss price
            take_profit_price: Take profit price
            
        Returns:
            BracketOrder object or None if failed
        """
        bracket_id = self._generate_client_id(market, 'bracket')
        
        try:
            # Place entry order
            entry_order = self.place_limit_order(
                market, side, quantity, entry_price
            )
            
            if not entry_order:
                raise OrderExecutionError("Entry order failed")
            
            # Create SL order (opposite side)
            sl_side = 'sell' if side == 'buy' else 'buy'
            stop_loss_order = self.place_limit_order(
                market, sl_side, quantity, stop_loss_price
            )
            
            # Create TP order (opposite side)
            tp_order = self.place_limit_order(
                market, sl_side, quantity, take_profit_price
            )
            
            bracket = BracketOrder(
                entry_order=entry_order,
                stop_loss_order=stop_loss_order,
                take_profit_order=tp_order
            )
            
            self.bracket_orders[bracket_id] = bracket
            logger.info(f"Bracket order created: {bracket_id} - Entry {entry_price}, SL {stop_loss_price}, TP {take_profit_price}")
            return bracket
            
        except Exception as e:
            logger.error(f"Bracket order failed: {e}")
            raise OrderExecutionError(f"Bracket order failed: {e}")
    
    def cancel_order(self, client_order_id: str) -> bool:
        """
        Cancel pending order.
        
        Args:
            client_order_id: Client order ID
            
        Returns:
            True if cancelled successfully
        """
        if client_order_id not in self.orders:
            logger.warning(f"Order not found: {client_order_id}")
            return False
        
        order = self.orders[client_order_id]
        
        if order.status in [OrderStatus.FILLED, OrderStatus.CANCELLED]:
            logger.warning(f"Cannot cancel order with status: {order.status.value}")
            return False
        
        try:
            result, error = self.api_client.cancel_order(order.exchange_order_id)
            if error:
                logger.error(f"Exchange rejected cancellation: {error}")
                return False
            order.status = OrderStatus.CANCELLED
            logger.info(f"Order cancelled: {client_order_id}")
            return True
        except Exception as e:
            logger.error(f"Cancellation error: {e}")
            return False
    
    def update_order_status(self, client_order_id: str) -> Optional[OrderStatus]:
        """
        Update order status from exchange.
        
        Args:
            client_order_id: Client order ID
            
        Returns:
            Updated status or None
        """
        if client_order_id not in self.orders:
            return None
        
        order = self.orders[client_order_id]
        
        try:
            result, error = self.api_client.get_order_status(order.exchange_order_id)
            if error or not result:
                return order.status
            
            # Update order from exchange response
            status_str = result.get('status', '').lower()
            if 'fill' in status_str:
                order.status = OrderStatus.FILLED
                order.filled_quantity = float(result.get('filled_quantity', 0))
                order.filled_price = float(result.get('filled_price', order.price))
                order.filled_at = datetime.now()
                self.order_history.append(order)
            elif 'partial' in status_str:
                order.status = OrderStatus.PARTIALLY_FILLED
                order.filled_quantity = float(result.get('filled_quantity', 0))
            elif 'cancel' in status_str:
                order.status = OrderStatus.CANCELLED
            elif 'reject' in status_str:
                order.status = OrderStatus.REJECTED
            
            logger.debug(f"Order status updated: {client_order_id} -> {order.status.value}")
            return order.status
            
        except Exception as e:
            logger.error(f"Status update error: {e}")
            return order.status
    
    def get_order(self, client_order_id: str) -> Optional[Order]:
        """Get order by ID"""
        return self.orders.get(client_order_id)
    
    def get_pending_orders(self, market: Optional[str] = None) -> List[Order]:
        """
        Get all pending orders.
        
        Args:
            market: Filter by market (optional)
            
        Returns:
            List of pending orders
        """
        pending = [
            o for o in self.orders.values()
            if o.status == OrderStatus.PENDING
        ]
        
        if market:
            pending = [o for o in pending if o.market == market]
        
        return pending
    
    def get_open_orders(self, market: Optional[str] = None) -> List[Order]:
        """Get all open orders (pending + partially filled)"""
        open_orders = [
            o for o in self.orders.values()
            if o.status in [OrderStatus.PENDING, OrderStatus.PARTIALLY_FILLED]
        ]
        
        if market:
            open_orders = [o for o in open_orders if o.market == market]
        
        return open_orders
    
    def get_order_history(self, market: Optional[str] = None, limit: int = 100) -> List[Order]:
        """
        Get order history.
        
        Args:
            market: Filter by market (optional)
            limit: Maximum orders to return
            
        Returns:
            List of historical orders
        """
        history = self.order_history[-limit:]
        
        if market:
            history = [o for o in history if o.market == market]
        
        return history
    
    def _generate_client_id(self, market: str, side: str) -> str:
        """Generate unique client order ID"""
        return f"bot-{market.lower()}-{side[0]}-{uuid.uuid4().hex[:8]}"
    
    def get_summary(self) -> Dict[str, any]:
        """Get order manager summary"""
        return {
            'total_orders': len(self.orders),
            'pending_orders': len(self.get_pending_orders()),
            'open_orders': len(self.get_open_orders()),
            'completed_orders': len([o for o in self.orders.values() if o.is_filled]),
            'cancelled_orders': len([o for o in self.orders.values() if o.status == OrderStatus.CANCELLED]),
            'total_history': len(self.order_history)
        }
