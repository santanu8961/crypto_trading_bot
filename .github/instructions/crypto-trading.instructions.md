---
name: crypto-trading-context
description: "Use when working with crypto trading strategies, CoinDCX API integration, bot development, order management, risk calculation, or market data analysis"
applyTo: "**/*.py"
---

# Crypto Trading Development Context

## API Integration Guidelines

### Authentication Pattern
- Use HMAC-SHA256 for request signing
- Include X-AUTH-APIKEY and X-AUTH-SIGNATURE headers
- Always include timestamp in request body (milliseconds)
- Validate timestamp freshness on server (prevent replay attacks)
- Use `separators=(',', ':')` in json.dumps() to ensure consistent formatting

### Rate Limiting Strategy
- Spot API: 2000 requests/60s per endpoint
- Futures API: Similar rate limits apply
- Implement request queuing for batch operations
- Use exponential backoff with jitter: initial_delay=(2^attempt) + random(0, 1) seconds
- Max retry attempts: 5
- Circuit breaker pattern for sustained failures

### Error Handling
- **400 (Bad Request)**: Validate parameters before retry; log error details
- **401 (Unauthorized)**: Check API key/signature validity; no retry
- **429 (Rate Limited)**: Implement backoff; retry with exponential delay
- **500/503 (Server Error)**: Implement exponential retry with max 5 attempts
- **Connection errors**: Retry with backoff; implement circuit breaker

## Trading Best Practices

### Position Management
- Never exceed account leverage limits
- Calculate required margin BEFORE opening positions
- Monitor margin ratios every 60 seconds during trading
- Set liquidation warnings at 110% of liquidation price
- Automatically reduce position if margin ratio drops below 1.2x

### Order Execution
- Use limit orders for price control (spread risk)
- Use market orders ONLY when speed is critical
- Always set client_order_id for tracking and idempotency
- Verify order status after placement before proceeding
- Check order fill status within 100ms of placement for market orders

### Risk Control
- **Maximum position size**: 10% of account equity per pair
- **Minimum stop-loss distance**: 1% from entry price
- **Account margin ratio**: Maintain minimum 1.5x
- **Liquidation buffer**: Keep 20% above liquidation price
- **Position timeout**: Close positions older than 30 days (if strategy-specific)

### Trade Entry/Exit Rules
- Entry signals must be confirmed by at least 2 indicators
- Exit on: SL hit, TP hit, divergence, or risk management signal
- Trail stops by ATR * 2 for trending markets
- Use bracket orders for defined risk
- Validate slippage estimates before market orders

## WebSocket Handling
- Implement ping/pong heartbeat every 25 seconds
- Auto-reconnect with exponential backoff on disconnect (max 30s delay)
- Buffer events during reconnection; process in order after reconnect
- Maintain channel subscriptions list; resubscribe on reconnect
- Log all connection state changes
- Timeout disconnect if no pong received within 10 seconds

## Data Validation

### Order Parameter Validation
```python
def validate_order(market_details, side, quantity, price=None):
    min_qty = market_details['min_quantity']
    max_qty = market_details['max_quantity']
    min_notional = market_details['min_notional']
    
    assert min_qty <= quantity <= max_qty, f"Quantity out of bounds"
    
    if price is not None:
        notional = price * quantity
        assert notional >= min_notional, f"Order value below minimum"
        
        min_price = market_details['min_price']
        max_price = market_details['max_price']
        assert min_price <= price <= max_price, f"Price out of bounds"
```

### Position Validation
- Validate positions don't exceed exchange leverage limits
- Check liquidation price is below (for longs) entry + 5% buffer
- Verify margin requirements with available balance
- Ensure no positions exceed 30% of account equity

## Performance Optimization

### Caching Strategy
- Cache market details every 60 minutes (expires hourly)
- Cache ticker data every 10 seconds (or WebSocket update)
- Cache balance data on update + refresh every 5 minutes
- Cache technical indicators on new candle close

### Concurrency
- Use asyncio for I/O-bound operations
- Thread pool for CPU-bound calculations
- Queue for order submissions (rate limit protection)
- Separate threads for market data and order management

### Latency Targets
- API response time: <200ms (p95)
- Order placement latency: <500ms
- Decision latency: <1s
- WebSocket update latency: <100ms

## Logging & Monitoring

### Critical Events to Log
```python
logger.info("Trade Entry", extra={
    'pair': pair, 'side': side, 'quantity': qty,
    'entry_price': price, 'stop_loss': sl, 'take_profit': tp,
    'risk_amount': risk, 'account_equity': equity
})

logger.warning("Risk Limit Warning", extra={
    'pair': pair, 'current_margin_ratio': ratio,
    'liquidation_price': liq_price, 'current_price': price
})

logger.error("Order Failure", extra={
    'error_code': code, 'error_message': msg,
    'pair': pair, 'order_type': otype
}, exc_info=True)
```

### Metrics to Track
- Trade count (per pair, per day)
- Win rate, average profit per trade
- Max drawdown, Sharpe ratio
- API latency (p50, p95, p99)
- Margin ratio (min, avg, max)
- Order fill rate and average fill time

## Security Checklist
- [ ] API keys stored only in environment variables or secure config
- [ ] No API keys in logs, errors, or git history
- [ ] Request signatures validated before sending
- [ ] Timestamp validation to prevent replay attacks
- [ ] Input validation on all user-provided data
- [ ] HTTPS only for all API calls
- [ ] WebSocket connections over WSS
- [ ] Error handling doesn't expose system details
- [ ] Database credentials encrypted
- [ ] Audit trail of all trades logged

## Database/State Management
- Store trade history with all execution details
- Persist open positions with original parameters
- Maintain order tracking even if bot restarts
- Use transactions for position updates
- Implement state recovery on startup
- Clean up closed orders after 7 days

## Strategy Implementation Template
```python
class Strategy:
    def __init__(self, config):
        self.config = config
        self.positions = {}
        self.indicators = {}
    
    def calculate_signal(self, market_data):
        # Return: 'BUY', 'SELL', or 'HOLD'
        pass
    
    def calculate_position_size(self, signal, account_equity):
        # Return: quantity and risk amount
        pass
    
    def set_risk_levels(self, entry_price):
        # Return: stop_loss, take_profit
        pass
    
    def manage_position(self, position, market_data):
        # Update SL/TP, exit on conditions
        pass
```
