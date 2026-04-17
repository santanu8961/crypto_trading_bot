# Crypto Trading Bot - Workspace Instructions

## Project Overview
Professional-grade cryptocurrency trading bot integrated with CoinDCX exchange. Implements automated trading strategies with risk management, real-time market analysis, and portfolio management.

## Architecture

### Core Modules
- **api_client.py** - CoinDCX API wrapper with authentication and error handling
- **market_data.py** - Real-time market data processing and technical analysis
- **order_manager.py** - Order placement, tracking, and execution
- **risk_manager.py** - Position sizing, margin monitoring, liquidation protection
- **strategies.py** - Trading strategy implementations
- **websocket_handler.py** - Real-time WebSocket feed management
- **config.py** - Configuration and credentials management
- **utils.py** - Common utilities, logging, helpers

## Key Technologies
- **API**: CoinDCX REST + WebSocket
- **Auth**: HMAC-SHA256 signing
- **Data**: Real-time candlestick, order book, price feeds
- **Trading**: Spot, Margin, Futures, Lending
- **Risk**: Position sizing, margin monitoring, liquidation protection

## Development Standards

### Code Quality
- Python 3.8+
- PEP 8 compliant with type hints
- Google-style docstrings with examples
- Comprehensive error handling
- Clear, descriptive error messages

### Security Requirements
- NO hardcoded API keys (use environment variables)
- Validate ALL user inputs
- HTTPS only for API calls
- Correct HMAC-SHA256 signing
- Log operations without exposing secrets
- Rate limit enforcement client-side

### Testing Checklist
- Unit tests for utilities
- Integration tests with mocked API
- End-to-end tests before live trading
- All error scenarios covered
- Order execution validation

## Trading Rules Enforced

| Rule | Policy |
|------|--------|
| Max Position Size | 10% of account equity per pair |
| Minimum Stop-Loss | 1% from entry price (mandatory) |
| Margin Safety | Maintain 1.5x minimum ratio |
| Liquidation Buffer | Keep 20% above liquidation price |
| Order Limit | Max 25 open orders per market |
| Leverage | Respect exchange maximums (varies by pair) |

## CoinDCX API Essentials

### Authentication Header
```python
{
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': your_api_key,
    'X-AUTH-SIGNATURE': hmac_sha256_signature
}
```

### Critical Details
- **Base URL**: https://api.coindcx.com
- **Public Data**: https://public.coindcx.com
- **WebSocket**: wss://stream.coindcx.com
- **Rate Limit**: 2000 requests/60s per endpoint
- **Timestamp**: Always include (milliseconds)
- **JSON Format**: Use separators=(',', ':') to avoid signature mismatch

### Common Endpoints
- Markets: `GET /exchange/v1/markets`
- Ticker: `GET /exchange/ticker`
- Order Book: `GET /market_data/orderbook`
- Candles: `GET /market_data/candles`
- Create Order: `POST /exchange/v1/orders/create`
- Balance: `POST /exchange/v1/users/balances`
- Active Orders: `POST /exchange/v1/orders/active_orders`
- Trade History: `POST /exchange/v1/orders/trade_history`

## Common Issues & Solutions

| Problem | Solution |
|---------|----------|
| 401 Unauthorized | Verify API key, check signature calculation, validate JSON format |
| 429 Rate Limited | Implement exponential backoff queue |
| Timestamp Error | Use milliseconds, sync system time, add buffer |
| Order Rejected | Verify pair is active, check quantity/price bounds, confirm balance |
| WebSocket Disconnect | Implement 25s ping, auto-reconnect with backoff |
| Signature Mismatch | Use separators=(',', ':'), correct secret encoding |

## Workflow Pattern

1. **Authenticate** → Get API key/secret, create signature
2. **Fetch Market Data** → Get ticker, order book, candlesticks
3. **Analyze** → Calculate indicators, check signals
4. **Validate** → Check risk limits, verify balance
5. **Execute** → Place order, track status
6. **Monitor** → Listen to WebSocket updates
7. **Manage** → Adjust stops, monitor margin
8. **Log** → Record all operations (without secrets)

## Performance Tips

- Cache market pair details (update hourly)
- Use WebSocket instead of polling
- Batch API calls where possible
- Implement request queueing
- Use async/await for I/O
- Monitor latency metrics

## Debugging Commands

Check API signature:
```python
json_body = json.dumps(payload, separators=(',', ':'))
signature = hmac.new(secret_bytes, json_body.encode(), hashlib.sha256).hexdigest()
print(f"Payload: {json_body}")
print(f"Signature: {signature}")
```

Verify WebSocket connection:
```python
@sio.event
def connect():
    print("Connected to WebSocket")

@sio.on('order-update')
def on_order_update(data):
    print(f"Order Update: {data}")
```

Check rate limit status:
```python
response.headers.get('X-RateLimit-Remaining')
response.headers.get('X-RateLimit-Reset')
```

## To Start Development

1. Create `.env` file with credentials:
   ```
   COINDCX_API_KEY=your_key
   COINDCX_API_SECRET=your_secret
   ```

2. Install dependencies:
   ```bash
   pip install requests socketio python-socketio[client] python-dotenv
   ```

3. Implement api_client.py first
4. Build market_data.py for analysis
5. Create order_manager.py for trading
6. Add risk_manager.py for safety
7. Implement strategies.py
8. Connect websocket_handler.py
9. Test thoroughly before live trading

## References
- CoinDCX API Docs: https://docs.coindcx.com
- Crypto Trading Basics: https://en.wikipedia.org/wiki/Algorithmic_trading
- Risk Management: https://en.wikipedia.org/wiki/Value_at_risk
