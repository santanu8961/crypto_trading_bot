---
name: coindcx-trading
description: "Use when: implementing CoinDCX API integration, building trading strategies, managing orders/positions, analyzing market data, setting up WebSocket feeds, handling authentication, debugging trading bot issues"
---

# CoinDCX Trading Skill

## When to Use This Skill

✓ Building CoinDCX API wrapper classes
✓ Implementing order management systems  
✓ Creating market data analysis pipelines
✓ Setting up WebSocket real-time feeds
✓ Debugging API integration issues
✓ Implementing trading strategies
✓ Managing positions and margins
✓ Handling authentication and rate limiting
✓ Calculating liquidation prices and margin ratios
✓ Implementing risk management systems

---

## CoinDCX API Quick Reference

### Base URLs
```
REST API (Spot):     https://api.coindcx.com
Public Data:         https://public.coindcx.com
WebSocket:           wss://stream.coindcx.com
Futures API:         https://api.coindcx.com/exchange/v1/derivatives/futures
```

### Authentication
```python
import hmac
import hashlib
import json
import time
import requests

def get_signature(api_secret, payload):
    """Generate HMAC-SHA256 signature for request"""
    secret_bytes = bytes(api_secret, encoding='utf-8')
    payload_json = json.dumps(payload, separators=(',', ':'))
    signature = hmac.new(
        secret_bytes, 
        payload_json.encode(), 
        hashlib.sha256
    ).hexdigest()
    return signature, payload_json

def create_headers(api_key, signature):
    """Create request headers with authentication"""
    return {
        'Content-Type': 'application/json',
        'X-AUTH-APIKEY': api_key,
        'X-AUTH-SIGNATURE': signature
    }

def make_request(url, payload, api_key, api_secret, method='POST'):
    """Make authenticated API request"""
    # Always include millisecond timestamp
    payload['timestamp'] = int(time.time() * 1000)
    
    signature, json_body = get_signature(api_secret, payload)
    headers = create_headers(api_key, signature)
    
    try:
        if method == 'POST':
            response = requests.post(url, data=json_body, headers=headers, timeout=10)
        else:
            response = requests.get(url, headers=headers, timeout=10)
        
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, str(e)
```

### Common Endpoints

#### Market Data (Public - No Auth)
```python
# Get all active markets
GET /exchange/v1/markets
# Returns: ["BTCUSD", "ETHUSD", ...]

# Get market details (min/max prices, min qty, etc)
GET /exchange/v1/markets_details
# Returns: [{coindcx_name, min_quantity, max_quantity, min_price, max_price, ...}]

# Get current ticker (last 24h data)
GET /exchange/ticker
# Returns: [{market, bid, ask, high, low, volume, last_price, timestamp}]

# Get order book depth
GET /market_data/orderbook?pair=B-BTC_USDT
# Returns: {bids: {price: quantity}, asks: {price: quantity}}

# Get candlestick data
GET /market_data/candles?pair=B-BTC_USDT&interval=1h&limit=100
# Returns: [{open, high, low, close, volume, time}]

# Get recent trades
GET /market_data/trade_history?pair=B-BTC_USDT&limit=50
# Returns: [{p: price, q: quantity, s: symbol, T: timestamp, m: is_maker}]
```

#### Account Data (Authenticated)
```python
# Get account balances
POST /exchange/v1/users/balances
# Payload: {"timestamp": ms}
# Returns: [{currency, balance, locked_balance}]

# Get user information
POST /exchange/v1/users/info
# Payload: {"timestamp": ms}
# Returns: [{coindcx_id, first_name, last_name, email, mobile_number}]
```

#### Spot Orders (Authenticated)
```python
# Create limit order
POST /exchange/v1/orders/create
# Payload: {
#   "side": "buy"/"sell",
#   "order_type": "limit_order",
#   "market": "BTCUSD",
#   "price_per_unit": 50000,
#   "total_quantity": 0.5,
#   "timestamp": ms,
#   "client_order_id": "unique-id"  # optional but recommended
# }
# Returns: {orders: [{id, market, order_type, side, status, ...}]}

# Create market order
POST /exchange/v1/orders/create
# Payload: {
#   "side": "buy",
#   "order_type": "market_order",
#   "market": "BTCUSD",
#   "total_quantity": 0.5,
#   "timestamp": ms
# }
# Returns: {orders: [{id, ...}]}

# Get order status
POST /exchange/v1/orders/status
# Payload: {"id": "order-id", "timestamp": ms}
# Returns: {id, market, status, fee_amount, filled_quantity, ...}

# Get active orders for a market
POST /exchange/v1/orders/active_orders
# Payload: {"market": "BTCUSD", "timestamp": ms}
# Returns: [{id, status, filled_quantity, remaining_quantity, ...}]

# Cancel order
POST /exchange/v1/orders/cancel
# Payload: {"id": "order-id", "timestamp": ms}
# Returns: {} (empty on success)

# Edit order price
POST /exchange/v1/orders/edit
# Payload: {"id": "order-id", "price_per_unit": 51000, "timestamp": ms}
# Returns: {id, price_per_unit, ...}

# Get trade history
POST /exchange/v1/orders/trade_history
# Payload: {"limit": 100, "timestamp": ms}
# Returns: [{id, order_id, side, quantity, price, symbol, timestamp, ...}]
```

#### Margin Orders (Authenticated)
```python
# Create margin order with leverage
POST /exchange/v1/margin/create
# Payload: {
#   "side": "buy",
#   "order_type": "limit_order",
#   "market": "XRPBTC",
#   "price": 0.000025,
#   "quantity": 90,
#   "leverage": 5.0,
#   "timestamp": ms
# }
# Returns: {id, status, leverage, ...}

# Edit stop-loss price
POST /exchange/v1/margin/edit_sl
# Payload: {"id": "order-id", "sl_price": 0.000020, "timestamp": ms}

# Add margin to position
POST /exchange/v1/margin/add_margin
# Payload: {"id": "order-id", "amount": 0.5, "timestamp": ms}

# Fetch margin orders
POST /exchange/v1/margin/fetch_orders
# Payload: {"market": "XRPBTC", "status": "open", "timestamp": ms}
# Returns: [{id, status, leverage, liquidation price, ...}]
```

#### Futures Orders (Authenticated)
```python
# Create futures order
POST /exchange/v1/derivatives/futures/orders/create
# Payload: {
#   "timestamp": ms,
#   "order": {
#     "side": "buy"/"sell",
#     "pair": "B-BTC_USDT",
#     "order_type": "market_order",
#     "total_quantity": 1.0,
#     "leverage": 5.0,
#     "stop_loss_price": 40000.0,
#     "take_profit_price": 60000.0
#   }
# }

# List futures orders
POST /exchange/v1/derivatives/futures/orders
# Payload: {"timestamp": ms, "page": "1", "size": "20"}

# Get futures positions
POST /exchange/v1/derivatives/futures/positions
# Payload: {"timestamp": ms, "page": "1", "size": "20"}
# Returns: [{pair, active_pos, avg_price, liquidation_price, leverage, ...}]

# Update position leverage
POST /exchange/v1/derivatives/futures/positions/update_leverage
# Payload: {"pair": "B-BTC_USDT", "leverage": "10", "timestamp": ms}

# Get cross margin details
POST /exchange/v1/derivatives/futures/positions/cross_margin_details
# Payload: {"timestamp": ms}
# Returns: {pnl, maintenance_margin, available_balance, margin_ratio, ...}
```

---

## Implementation Patterns

### Pattern 1: Complete Order Placement with Validation
```python
def place_buy_order(market, quantity, price, client_id, api_key, api_secret):
    """Place a limit buy order with validation"""
    
    # Validate inputs
    if quantity <= 0 or price <= 0:
        raise ValueError("Quantity and price must be positive")
    
    # Build payload
    payload = {
        'side': 'buy',
        'order_type': 'limit_order',
        'market': market,
        'price_per_unit': price,
        'total_quantity': quantity,
        'client_order_id': client_id,
        'timestamp': int(time.time() * 1000)
    }
    
    # Make request
    data, error = make_request(
        'https://api.coindcx.com/exchange/v1/orders/create',
        payload,
        api_key,
        api_secret
    )
    
    if error:
        raise Exception(f"Order failed: {error}")
    
    if data and 'orders' in data:
        order = data['orders'][0]
        return {
            'id': order['id'],
            'status': order['status'],
            'filled_qty': order.get('filled_quantity', 0),
            'remaining_qty': order.get('remaining_quantity', 0)
        }
    
    raise Exception(f"Unexpected response: {data}")
```

### Pattern 2: WebSocket Connection with Auto-Reconnect
```python
import socketio
import asyncio

class CoinDCXWebSocketClient:
    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret
        self.sio = socketio.AsyncClient()
        self.subscriptions = []
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        
    async def connect(self):
        """Connect to WebSocket with error handling"""
        while self.reconnect_attempts < self.max_reconnect_attempts:
            try:
                await self.sio.connect(
                    'wss://stream.coindcx.com',
                    transports=['websocket']
                )
                self.reconnect_attempts = 0
                break
            except Exception as e:
                self.reconnect_attempts += 1
                wait_time = min(2 ** self.reconnect_attempts, 30)
                print(f"Connection failed, retrying in {wait_time}s: {e}")
                await asyncio.sleep(wait_time)
    
    async def join_channel(self, channel_name):
        """Join a channel with proper authentication"""
        payload = {'channel': channel_name}
        signature = get_signature(self.api_secret, payload)[0]
        
        await self.sio.emit('join', {
            'channelName': channel_name,
            'authSignature': signature,
            'apiKey': self.api_key
        })
        self.subscriptions.append(channel_name)
    
    async def ping_heartbeat(self):
        """Keep connection alive with 25s ping"""
        while True:
            try:
                await asyncio.sleep(25)
                await self.sio.emit('ping', {'data': 'ping'})
            except Exception as e:
                print(f"Ping error: {e}")
    
    async def listen_to_orders(self):
        """Listen to order updates"""
        @self.sio.on('order-update')
        async def on_order_update(data):
            print(f"Order Update: {data}")
            # Process order update
    
    async def listen_to_balance(self):
        """Listen to balance updates"""
        @self.sio.on('balance-update')
        async def on_balance_update(data):
            print(f"Balance Update: {data}")
            # Process balance update
```

### Pattern 3: Margin Ratio and Liquidation Calculation
```python
def calculate_margin_metrics(position):
    """Calculate key margin metrics for a position"""
    
    entry_price = position['entry_price']
    current_price = position['current_price']
    quantity = position['quantity']
    leverage = position['leverage']
    margin_used = position['margin_used']
    account_equity = position['account_equity']
    
    # Calculate unrealized PnL
    pnl = (current_price - entry_price) * quantity
    pnl_percent = (pnl / (margin_used * leverage)) * 100
    
    # Calculate liquidation price
    # For margin: liq_price = entry_price - (margin_used / quantity)
    if position['side'] == 'long':
        liquidation_price = entry_price - (margin_used / quantity)
    else:  # short
        liquidation_price = entry_price + (margin_used / quantity)
    
    # Calculate maintenance margin (typically 1-2% of position value)
    position_value = current_price * quantity
    maintenance_margin = position_value * 0.02  # 2% maintenance
    
    # Calculate margin ratio (account_equity / maintenance_margin)
    margin_ratio = account_equity / maintenance_margin if maintenance_margin > 0 else float('inf')
    
    return {
        'pnl': pnl,
        'pnl_percent': pnl_percent,
        'liquidation_price': liquidation_price,
        'margin_ratio': margin_ratio,
        'is_safe': margin_ratio >= 1.5,  # Safety threshold
        'is_warning': margin_ratio < 2.0,
    }
```

### Pattern 4: Rate-Limited Request Queue
```python
import queue
import threading
from datetime import datetime, timedelta

class RateLimitedClient:
    def __init__(self, api_key, api_secret, rate_limit=2000, time_window=60):
        self.api_key = api_key
        self.api_secret = api_secret
        self.rate_limit = rate_limit
        self.time_window = time_window
        self.request_times = []
        self.lock = threading.Lock()
    
    def can_make_request(self):
        """Check if we can make a request within rate limits"""
        with self.lock:
            now = datetime.now()
            cutoff = now - timedelta(seconds=self.time_window)
            
            # Remove old requests outside the window
            self.request_times = [t for t in self.request_times if t > cutoff]
            
            if len(self.request_times) < self.rate_limit:
                self.request_times.append(now)
                return True
            return False
    
    def wait_for_slot(self):
        """Wait until we can make a request"""
        while not self.can_make_request():
            time.sleep(1)
    
    def make_request(self, url, payload, method='POST'):
        """Make rate-limited request"""
        self.wait_for_slot()
        return make_request(url, payload, self.api_key, self.api_secret, method)
```

---

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| 401 Unauthorized | Invalid API key or signature | Verify credentials, check JSON format with separators=(',', ':') |
| 429 Rate Limited | Too many requests in 60s | Implement exponential backoff, queue requests, check per-endpoint limits |
| Timestamp Error | Stale or invalid timestamp | Use milliseconds, sync system clock, add ±60s buffer |
| Order Rejected | Invalid parameters | Verify pair status='active', quantity in [min, max], notional >= min_notional |
| WebSocket Disconnect | Network issue or missing ping | Implement 25s ping heartbeat, add auto-reconnect with exponential backoff |
| Signature Mismatch | JSON formatting issue | Use separators=(',', ':'), don't escape quotes, validate encoding |
| Liquidation | Insufficient margin | Monitor margin ratio, add margin before it drops below 1.2x |
| Slippage | Market order on illiquid pair | Use limit orders, check spread before market orders, use order book |

---

## Testing Checklist

Before deploying to production:

- [ ] Test authentication with valid and invalid credentials
- [ ] Test rate limiting with burst of requests
- [ ] Test order placement with various parameters
- [ ] Test order cancellation and modification
- [ ] Test error handling for all documented error codes
- [ ] Test WebSocket connection and reconnection
- [ ] Test balance tracking with real trades
- [ ] Test margin calculations against exchange values
- [ ] Test with small amounts first
- [ ] Monitor liquidation prices during live trading
- [ ] Log all operations for audit trail
- [ ] Verify no secrets in logs or error messages

