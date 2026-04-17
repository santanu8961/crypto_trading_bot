# 🎯 QUICK REFERENCE: Copy-Paste Prompts

Use these quick prompts directly in Copilot Chat for specific tasks.

---

## 1️⃣ MASTER PROMPT (Start Here)

**Use this for complete agent setup and ongoing development**

```
I'm building a professional cryptocurrency trading bot integrated with CoinDCX exchange.

KEY REQUIREMENTS:
- CoinDCX API integration (Spot, Margin, Futures, Lending)
- HMAC-SHA256 authentication with rate limiting
- Real-time WebSocket feeds for orders and balance
- Order management with position sizing and risk controls
- Liquidation protection with automatic margin monitoring
- Technical analysis and trading signal generation
- Comprehensive error handling and retry strategies

IMPLEMENTATION DOMAINS:
1. API Client: Authentication, rate limiting, error recovery
2. Order Management: Buy/sell (limit/market), tracking, modification
3. Risk Management: Position sizing, margin ratios, liquidation protection
4. Market Analysis: Candlesticks, indicators, order book depth
5. Portfolio: Multi-position tracking, rebalancing, performance metrics
6. WebSocket: Real-time updates with auto-reconnect and heartbeat

CODE QUALITY:
- Production-grade Python with type hints
- Comprehensive error handling for all scenarios
- Security: no hardcoded keys, input validation, HTTPS
- Logging: all operations tracked without exposing secrets
- Testing: unit tests, integration tests, error scenarios
- Documentation: Google-style docstrings with examples

TRADING RULES:
- Max position: 10% of account equity per pair
- Min stop-loss: 1% from entry price (mandatory)
- Min margin ratio: 1.5x (liquidation at 1.0x)
- Rate limit: 2000 requests/60s per endpoint
- Max open orders: 25 per market
- Leverage: Respect exchange maximums

RESPONSE FORMAT:
- Explain architecture clearly
- Provide working code examples
- Include error handling patterns
- Highlight security considerations
- Suggest testing approaches
- Explain trade-offs and alternatives
- Provide optimization suggestions

ACTIVATE THE CRYPTO TRADING EXPERT AGENT for this task.
```

---

## 2️⃣ API CLIENT SETUP

**For building the CoinDCX API wrapper**

```
I need to build a production-grade CoinDCX API client in Python.

REQUIREMENTS:
1. HMAC-SHA256 authentication with timestamp validation
2. Support for Spot, Margin, and Futures endpoints
3. Rate limiting with exponential backoff (2000 req/60s)
4. Comprehensive error handling for all documented error codes
5. Request signing with separators=(',', ':') in JSON
6. WebSocket support for real-time feeds
7. Automatic retry with circuit breaker pattern
8. Comprehensive logging without exposing secrets

ENDPOINTS TO SUPPORT:
- Market data: ticker, candles, order book, trades
- Spot orders: create, cancel, status, history
- Margin: create order, edit SL/TP, add/remove margin, fetch orders
- Futures: create order, list orders, list positions, manage leverage
- Account: balances, user info, trade history

ERROR HANDLING:
- 400: Validate parameters, log details
- 401: Check credentials, no retry
- 429: Exponential backoff
- 500/503: Retry up to 5 times

Use the COINDCX TRADING SKILL for detailed API patterns.
```

---

## 3️⃣ ORDER MANAGER

**For placing and tracking orders**

```
Build an OrderManager class for CoinDCX with these capabilities:

SPOT TRADING:
- Place limit orders with client_order_id
- Place market orders with slippage protection
- Cancel orders by ID
- Edit order price
- Get order status and history
- Validate parameters against market details

MARGIN TRADING:
- Place orders with specified leverage
- Edit stop-loss and take-profit prices
- Add/remove margin to positions
- Calculate required margin before placement
- Monitor liquidation prices

RISK CONTROLS:
- Max 10% of account equity per position
- Min 1% stop-loss distance
- Validate quantity and notional value
- Check market pair is active
- Prevent over-leveraging

IMPLEMENTATION:
- Queue orders with rate limiting
- Track execution status via API and WebSocket
- Implement automatic retry for failed orders
- Log all operations with timestamps
- Return order details for tracking

Include comprehensive error handling and testing.
```

---

## 4️⃣ RISK MANAGER

**For position sizing and margin monitoring**

```
Create a RiskManager class for portfolio protection:

POSITION SIZING:
- Calculate position size using fixed % risk method
- Use Kelly Criterion for optimal sizing
- Respect account equity constraints (max 10% per position)
- Validate against exchange leverage limits

MARGIN MONITORING:
- Calculate required margin for position
- Monitor margin ratio (alert at 1.2x, force close at 1.0x)
- Calculate liquidation price accurately
- Warn when approaching liquidation
- Implement automatic margin addition

LIQUIDATION PROTECTION:
- Calculate true liquidation price for margin positions
- Maintain 20% buffer above liquidation price
- Auto-reduce position if buffer breached
- Track liquidation warnings
- Log all margin-related events

RISK METRICS:
- Calculate unrealized PnL
- Position value and percentage
- Risk/reward ratio
- Exposure across pairs
- Portfolio drawdown

USE COINDCX TRADING SKILL for margin calculations.
```

---

## 5️⃣ MARKET DATA ANALYZER

**For technical analysis and signal generation**

```
Build MarketDataAnalyzer with:

CANDLESTICK DATA:
- Fetch data across all timeframes (1m to 1M)
- Store historical data efficiently
- Validate data integrity
- Handle missing candles

TECHNICAL INDICATORS:
- EMA (5, 10, 20, 50, 200)
- RSI (14, 21)
- MACD (12, 26, 9)
- Bollinger Bands (20, 2)
- ATR (14)
- Stochastic (14, 3, 3)
- Moving Average Convergence
- Volume analysis

ORDER BOOK ANALYSIS:
- Analyze depth (top 20 levels)
- Calculate bid-ask spread
- Measure liquidity
- Identify support/resistance

SIGNAL GENERATION:
- Combine multiple indicators
- Require multiple confirmations
- Calculate signal strength
- Track signal history

ERROR HANDLING:
- Handle missing data gracefully
- Validate indicator calculations
- Log data anomalies
- Alert on unusual patterns

Include data caching and performance optimization.
```

---

## 6️⃣ WEBSOCKET HANDLER

**For real-time data and order updates**

```
Implement WebSocketManager for real-time CoinDCX feeds:

CONNECTION MANAGEMENT:
- Auto-connect to wss://stream.coindcx.com
- Implement 25-second ping heartbeat
- Auto-reconnect with exponential backoff (max 30s)
- Maintain subscription list across reconnects

PRIVATE CHANNELS:
- Subscribe to order updates (order-update)
- Subscribe to balance updates (balance-update)
- Subscribe to trade updates (trade-update)
- Handle all event types

PUBLIC CHANNELS:
- Subscribe to candlestick data (pair_1m, pair_5m, etc)
- Subscribe to price feeds (currentPrices@spot@10s)
- Subscribe to price stats (priceStats@spot@60s)
- Subscribe to trade feeds (pair@trades)
- Subscribe to price changes (pair@prices)

EVENT HANDLING:
- Queue all events reliably
- Process in order after reconnect
- Buffer events during disconnection
- Handle duplicate detection

ERROR RECOVERY:
- Detect connection loss
- Auto-reconnect with backoff
- Resubscribe to all channels
- Catch up on missed updates

LOGGING:
- Log all connection state changes
- Track uptime and reconnections
- Log all received events

Include comprehensive error handling.
```

---

## 7️⃣ STRATEGY FRAMEWORK

**For building trading strategies**

```
Create a Strategy base class with:

SIGNAL GENERATION:
- calculate_signal() returns BUY, SELL, or HOLD
- Use multiple indicators for confirmation
- Track signal history and strength
- Validate market conditions

POSITION SIZING:
- calculate_size() based on account equity
- Risk fixed % per trade (e.g., 1-2%)
- Respect max position constraints
- Adjust for volatility (use ATR)

ENTRY/EXIT RULES:
- Entry: Multiple indicator confirmation
- Exit on: SL, TP, divergence, or risk condition
- Trail stops for trending markets
- Use bracket orders for defined risk

TRADE MANAGEMENT:
- Entry order placement
- SL/TP setting and adjustment
- Trailing stop implementation
- Exit on condition changes

PERFORMANCE TRACKING:
- Win rate calculation
- Profit factor
- Drawdown analysis
- Risk/reward ratios
- Trade duration stats

EXAMPLES TO IMPLEMENT:
- Mean Reversion Strategy
- Momentum Strategy
- Trend Following Strategy
- RSI-based Strategy

Include backtesting and live trading capabilities.
```

---

## 8️⃣ DATABASE SCHEMA

**For persistent state and audit trail**

```
Design database schema for trading bot:

TABLES NEEDED:
1. Account (balance, margin ratio, equity)
2. Orders (all orders with status)
3. Positions (open positions with entry data)
4. Trades (executed trades with PnL)
5. Market Data (candlesticks)
6. Signals (generated signals and results)
7. Risk Events (liquidation warnings, margin calls)
8. Audit Log (all operations for compliance)

STORAGE REQUIREMENTS:
- Persist state for recovery on restart
- Store complete transaction history
- Track all margin events
- Log all decisions for analysis
- Maintain 7-day retention minimum

QUERY PATTERNS:
- Get active positions
- Get trade history by pair/date
- Get signal performance
- Calculate portfolio metrics
- Audit trail queries

USE:
- SQLite for simplicity
- PostgreSQL for production
- Implement proper indexes
- Transaction support required
```

---

## 9️⃣ ERROR HANDLING & RECOVERY

**For robust system design**

```
Implement comprehensive error handling:

API ERRORS:
- 400 Bad Request: Log params, don't retry
- 401 Unauthorized: Stop bot, alert
- 429 Rate Limited: Exponential backoff
- 500 Server Error: Retry up to 5 times
- 503 Unavailable: Retry with backoff
- Network error: Queue and retry

TRADING ERRORS:
- Order validation failures
- Insufficient balance
- Liquidation events
- Margin call scenarios
- Slippage beyond limits

RECOVERY STRATEGIES:
- Automatic reconnection
- State recovery on restart
- Order status verification
- Position reconciliation
- Alert on critical events

CIRCUIT BREAKER:
- Disable trading on repeated failures
- Cool-off period before restart
- Graceful degradation
- Manual recovery process

MONITORING:
- Error rate tracking
- Recovery success rate
- System health status
- Alert thresholds
- Logging and metrics

Include alerting and notification system.
```

---

## 🔟 TESTING SUITE

**For comprehensive validation**

```
Build testing framework:

UNIT TESTS:
- API signature generation
- Margin calculations
- Position sizing logic
- Indicator calculations
- Risk limit enforcement

INTEGRATION TESTS:
- API client with mock responses
- Order creation and cancellation
- Balance updates
- WebSocket event processing
- Multi-trade scenarios

END-TO-END TESTS:
- Small live trades
- Limit order placement and fill
- Position closing
- Risk limit validation
- Margin monitoring

MOCK DATA:
- Sample market data
- API response samples
- Order scenarios
- Liquidation scenarios
- Network failures

TEST CHECKLIST:
- All API endpoints
- Error code handling
- Rate limiting
- WebSocket reconnection
- Margin calculations
- Liquidation prices
- Position sizing
- Signal generation

Run tests before any live trading.
```

---

## Copy-Paste Commands

### For Quick Start:
1. Copy **MASTER PROMPT** above
2. Paste in Copilot Chat
3. Press Enter
4. Ask specific follow-up questions

### For Specific Components:
1. Copy relevant prompt above
2. Paste in Copilot Chat
3. Bot will invoke COINDCX TRADING SKILL
4. Get specialized crypto trading code

### For Reference:
- See `CRYPTO_AGENT_PROMPTS.md` for detailed versions
- See `AGENT_SETUP_GUIDE.md` for workflow
- See `SKILL.md` for CoinDCX API reference

---

**🚀 Ready to start? Copy the MASTER PROMPT and paste it now!**
