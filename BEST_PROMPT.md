# PRODUCTION-GRADE CRYPTO TRADING BOT PROMPT

**Build Date:** April 2026  
**Target Exchange:** CoinDCX  
**Complexity:** Advanced (Async I/O, Crypto, Risk Management)  
**Estimated Build Time:** 4-6 hours for full implementation  

---

## EXECUTIVE SUMMARY

You are building a **world-class, production-ready cryptocurrency trading bot** specialized for CoinDCX exchange. The system must be:

- ✅ **Robust**: Comprehensive error handling, retry logic, rate limiting
- ✅ **Professional**: Type hints, docstrings, logging at every level
- ✅ **Risk-Safe**: Position sizing, margin monitoring, liquidation protection
- ✅ **Scalable**: Async I/O, modular architecture, easy to extend
- ✅ **Maintainable**: DRY principle, SOLID architecture, comprehensive tests
- ✅ **Production-Ready**: Security best practices, no hardcoded secrets, database persistence

---

## ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────┐
│                    TRADING BOT SYSTEM                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │   CLI    │  │ Paper/   │  │  Live    │  │Backtest  │   │
│  │ (main)   │→ │  Live    │→ │Trading   │→ │Mode      │   │
│  │ (modes)  │  │ Switcher │  │          │  │          │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│        │              │            │            │           │
│        └──────────────┼────────────┼────────────┘           │
│                       │            │                        │
│                  ┌────▼────────────▼────┐                   │
│                  │  TRADING ENGINE      │                   │
│                  │  (orchestrator)      │                   │
│                  └────┬─────────────────┘                   │
│                       │                                      │
│         ┌─────────────┼─────────────┬───────────┐           │
│         │             │             │           │           │
│    ┌────▼────┐  ┌────▼────┐  ┌────▼────┐ ┌────▼────┐   │
│    │  MARKET │  │ STRATEGY │  │  RISK   │ │ ORDER   │  │
│    │  DATA   │  │ & SIGNAL │  │MANAGER  │ │MANAGER  │  │
│    └────┬────┘  └────┬────┘  └────┬────┘ └────┬────┘   │
│         │             │             │           │           │
│         └─────────────┼─────────────┼───────────┘           │
│                       │             │                       │
│              ┌────────▼─────────────▼──────┐               │
│              │    API CLIENT               │               │
│              │ (CoinDCX Integration)       │               │
│              │ - HMAC-SHA256               │               │
│              │ - Rate Limiting             │               │
│              │ - Exponential Backoff       │               │
│              │ - Error Handling            │               │
│              └────────┬─────────────────────┘               │
│                       │                                      │
│              ┌────────▼────────────┐                        │
│              │  COINDCX EXCHANGE   │                        │
│              │ (REST API & WS)     │                        │
│              └─────────────────────┘                        │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ INFRASTRUCTURE                                       │  │
│  │ - Database (SQLite): orders, trades, positions      │  │
│  │ - Logging: console + 5 file handlers with rotation  │  │
│  │ - Config: .env + validation                         │  │
│  │ - WebSocket: real-time feed + auto-reconnect        │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## CORE REQUIREMENTS

### 1. MODULAR ARCHITECTURE

**13 Independent Modules:**

| Module | Purpose | Lines | Status |
|--------|---------|-------|--------|
| `api_client.py` | CoinDCX REST wrapper | ~400 | ⏳ Needs rebuild |
| `config.py` | Configuration management | ~150 | ⏳ Needs rebuild |
| `exceptions.py` | Custom exception hierarchy | ~80 | ✅ Created |
| `logger.py` | Professional logging system | ~200 | ✅ Created |
| `database.py` | SQLite ORM and schema | ~250 | ✅ Created |
| `market_data.py` | Technical analysis & indicators | ~350 | ⏳ Needs rebuild |
| `strategy.py` | Trading strategies framework | ~300 | ⏳ Needs rebuild |
| `risk_manager.py` | Position sizing & margin safety | ~200 | ⏳ Needs rebuild |
| `order_manager.py` | Order lifecycle management | ~250 | ⏳ Needs rebuild |
| `portfolio_manager.py` | Position tracking & metrics | ~200 | ⏳ Needs rebuild |
| `trading_engine.py` | Main orchestrator | ~500 | ⏳ Needs rebuild |
| `websocket_handler.py` | Real-time feeds | ~300 | ⏳ Needs rebuild |
| `main.py` | CLI entry point | ~200 | ⏳ Needs rebuild |

**Design Principles:**
- Single Responsibility: Each module does ONE thing well
- Dependency Injection: Pass dependencies, don't create them
- Factory Pattern: Create strategies/orders via factories
- Observer Pattern: WebSocket events trigger handlers
- Strategy Pattern: Pluggable trading strategies

### 2. COINDCX API INTEGRATION

**Authentication:**
```python
# CRITICAL: Use separators=(',', ':') in JSON dump
import hmac, hashlib, json, time

payload = {'side': 'buy', 'market': 'BTCUSD', 'timestamp': int(time.time() * 1000)}
json_body = json.dumps(payload, separators=(',', ':'))  # Exact format!
secret = bytes(api_secret, encoding='utf-8')
signature = hmac.new(secret, json_body.encode(), hashlib.sha256).hexdigest()

headers = {
    'Content-Type': 'application/json',
    'X-AUTH-APIKEY': api_key,
    'X-AUTH-SIGNATURE': signature
}
```

**Rate Limiting:**
- Limit: 2000 requests per 60 seconds (enforced client-side)
- Strategy: Track request times in deque, wait if needed
- Backoff: Exponential 1s → 2s → 4s → 8s (max)
- Implementation: Check before each request

**Endpoints Required:**

| Category | Endpoint | Method | Auth |
|----------|----------|--------|------|
| **Markets** | `/exchange/v1/markets` | GET | No |
| **Ticker** | `/exchange/ticker` | GET | No |
| **Candles** | `/market_data/candles?pair=...` | GET | No |
| **OrderBook** | `/market_data/orderbook?pair=...` | GET | No |
| **Balances** | `/exchange/v1/users/balances` | POST | Yes |
| **User Info** | `/exchange/v1/users/info` | POST | Yes |
| **Create Order** | `/exchange/v1/orders/create` | POST | Yes |
| **Cancel Order** | `/exchange/v1/orders/cancel` | POST | Yes |
| **Order Status** | `/exchange/v1/orders/status` | POST | Yes |
| **Active Orders** | `/exchange/v1/orders/active_orders` | POST | Yes |
| **Trade History** | `/exchange/v1/orders/trade_history` | POST | Yes |
| **Margin Order** | `/exchange/v1/margin/create` | POST | Yes |
| **Edit Margin SL** | `/exchange/v1/margin/edit_sl` | POST | Yes |

**Error Handling:**

| Code | Meaning | Action |
|------|---------|--------|
| 401 | Invalid credentials | Stop immediately, exit |
| 429 | Rate limited | Wait and retry (backoff) |
| 400 | Bad request | Log error, don't retry |
| 402 | Insufficient funds | Skip order, log warning |
| 500+ | Server error | Retry with backoff |
| Timeout | Connection timeout | Retry with backoff |

**Retry Logic:**
```
for attempt in range(3):
    try:
        response = request()
        if 429: sleep(2^attempt); continue
        if 500+: sleep(2^attempt); continue
        if 400: raise; break
        return response
    except Timeout: sleep(2^attempt); continue
```

### 3. TRADING STRATEGY FRAMEWORK

**Abstract Base Class:**
```python
from abc import ABC, abstractmethod
from enum import Enum

class Signal(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"

class Strategy(ABC):
    @abstractmethod
    def calculate_signal(self, market_data) -> Signal:
        """Return BUY, SELL, or HOLD"""
    
    @abstractmethod
    def calculate_entry_price(self, market_data) -> float:
        """Return entry price"""
    
    @abstractmethod
    def calculate_stop_loss_price(self, entry_price) -> float:
        """Return SL price (mandatory)"""
    
    @abstractmethod
    def calculate_take_profit_price(self, entry_price) -> float:
        """Return TP price"""
```

**Built-in Strategies:**

1. **Mean Reversion** (RSI-based)
   - BUY signal: RSI < 30 (oversold)
   - SELL signal: RSI > 70 (overbought)
   - SL: 2% below entry
   - TP: 4% above entry

2. **Momentum** (EMA crossover)
   - BUY signal: EMA-12 > EMA-26
   - SELL signal: EMA-12 < EMA-26
   - SL: 3% below entry
   - TP: 6% above entry

3. **Trend Following** (MACD + ADX)
   - BUY signal: MACD histogram > 0 AND ADX > 20
   - SELL signal: MACD histogram < 0 AND ADX > 20
   - SL: 4% below entry
   - TP: 8% above entry

**Signal Confirmation:** Require 2+ indicators to match before generating signal

### 4. RISK MANAGEMENT (CRITICAL)

**Position Sizing:**

```python
# Fixed % Risk Method (PRIMARY)
account_equity = 10000
risk_per_trade = 0.02  # 2%
entry_price = 50000
stop_loss_price = 49500

risk_amount = account_equity * risk_per_trade  # $200
sl_distance = entry_price - stop_loss_price    # $500
position_size = risk_amount / sl_distance       # 0.4 BTC

# Kelly Criterion (SECONDARY, use 1/4 Kelly for safety)
win_rate = 0.55
avg_win = 1.02
avg_loss = 0.98
kelly_fraction = (win_rate * avg_win - (1 - win_rate) * avg_loss) / avg_win
fractional_kelly = kelly_fraction / 4  # 1/4 Kelly
```

**Margin Safety:**

```python
# Maintenance Margin
equity = 10000
used_margin = 6000
free_margin = equity - used_margin

# Margin Ratio
margin_ratio = equity / used_margin  # 10000 / 6000 = 1.67x
# Target: >= 1.5x
# Liquidation: 1.0x
# Warning: 1.8x

# Liquidation Price (for longs)
entry_price = 50000
leverage = 5
liquidation_price = entry_price * (1 - 1/leverage)  # 50000 * 0.8 = 40000

# Safety Buffer: liquidation must be >20% below SL
```

**Position Limits:**

```python
MAX_POSITIONS = 10        # Total open positions across all pairs
MAX_SAME_DIRECTION = 5    # Max 5 long OR max 5 short (independent)
MAX_ORDERS_PER_MARKET = 25  # Per market
MAX_POSITION_SIZE = 0.10  # 10% of account per pair
MIN_SL_DISTANCE = 0.01    # Mandatory 1% minimum
```

**Drawdown Protection:**

```python
# Track daily loss
starting_balance = 10000
current_balance = 9800
loss_today = 10000 - 9800  # $200
loss_percent = 200 / 10000  # 2%

# PAUSE trading if daily loss > 2% of account
if loss_percent > 0.02:
    pause_trading()  # No new orders
```

### 5. MARKET ANALYSIS & TECHNICAL INDICATORS

**Data Fetching:**
- Candlesticks: OHLCV (open, high, low, close, volume)
- Intervals: 1m, 5m, 1h, 4h, 1d
- Depth: Last 200+ candles for analysis
- Order book: 5/10/20 level depth
- Real-time: WebSocket price updates

**Technical Indicators (implement in-house):**

| Indicator | Period | Formula | Use Case |
|-----------|--------|---------|----------|
| SMA | 20, 50, 200 | Sum(close, n) / n | Trend direction |
| EMA | 12, 26 | Exponential weighted avg | Fast response |
| RSI | 14 | 100 - (100/(1 + RS)) | Overbought/oversold |
| MACD | 12-26-9 | EMA12 - EMA26 | Trend confirmation |
| BB | 20, 2σ | SMA ± 2*StdDev | Volatility bands |
| ATR | 14 | Avg(high-low, n) | Volatility measure |
| ADX | 14 | Avg(+DI - -DI) | Trend strength |
| VWAP | N/A | Sum(price*volume)/Sum(volume) | Fair price level |

### 6. ORDER MANAGEMENT

**Order Lifecycle:**

```
┌─────────────┐          ┌─────────────┐          ┌─────────────┐
│  PENDING    │──filled──│    OPEN     │──filled──│   CLOSED    │
└─────────────┘          └─────────────┘          └─────────────┘
       │                       │                        │
       └───cancelled───────────┴──────────────SL/TP────┘
```

**Order Types:**

1. **Limit Order:** Place at specific price, wait for fill
2. **Market Order:** Execute immediately at best price  
3. **Bracket Order:** Entry + SL + TP coordinated
4. **OCO Order:** If SL fills, cancel TP and vice versa

**Persistent Tracking:**
```
SQLite track:
- Order ID, client_order_id (unique)
- Market, side (buy/sell), quantity
- Price, status (pending/filled/partial/cancelled)
- Entry/exit timestamps, fees
```

### 7. PORTFOLIO MANAGEMENT

**Position Tracking:**
```
Open:    market, side, entry_price, quantity, SL, TP
Closed:  exit_price, exit_time, PnL, PnL%
Pending: orders awaiting fill, implied positions
```

**Performance Metrics:**
```
Realized P&L = Sum of closed trades PnL
Unrealized P&L = Current position value - entry value
Win Rate = (trades with profit) / total trades
Profit Factor = Gross wins / Gross losses
Sharpe Ratio = (ret - risk_free) / volatility
Max Drawdown = Peak to trough / Peak
Recovery Factor = Total return / Max drawdown
```

### 8. LOGGING (PROFESSIONAL GRADE)

**Levels & Output:**

| Level | File | Console | Sample |
|-------|------|---------|--------|
| DEBUG | trading_bot.log | ❌ | Variable dumps, flow traces |
| INFO | trading_bot.log | ✅ | Orders placed, signals generated |
| WARNING | errors.log | ✅ | Margin warnings, risk violations |
| ERROR | errors.log | ✅ | API failures, order rejections |
| CRITICAL | errors.log | ✅ | Liquidation, crashes, emergency stops |

**File Structure:**
```
logs/
├── trading_bot.log      # All levels, 10MB rotation, 20 backups
├── orders.log           # Order events only
├── trades.log           # Executed trades only
├── errors.log           # Warnings + errors + critical
└── performance.log      # Metrics and statistics
```

**Log Format:**
```
[2026-04-14 14:30:45] [INFO] [api_client.get_balance] Retrieved balance: 10000 USD
[2026-04-14 14:30:46] [DEBUG] [market_data.calculate_rsi] RSI=35.2 (signal: BUY)
[2026-04-14 14:30:47] [INFO] [order_manager.place_buy] Order created: BTC-USD #12345
[2026-04-14 14:30:48] [WARNING] [risk_manager.check_margin] Margin ratio: 1.8x (critical)
```

**NO SECRETS IN LOGS:**
- ✅ Log public data (prices, quantities, filled amounts)
- ❌ NEVER log API keys, secrets, passwords
- ❌ NEVER print full stack traces with credentials
- ✅ Sanitize sensitive data: `api_key[:4]...****`

### 9. CONFIGURATION & ENVIRONMENT

**.env Template:**
```env
# API Credentials (NEVER commit this file!)
COINDCX_API_KEY=your_key_here
COINDCX_API_SECRET=your_secret_here

# Trading Settings
TRADING_MODE=paper
TRADING_PAIRS=BTCUSD,ETHUSD,XRPUSD
INITIAL_BALANCE=10000
STRATEGY=mean_reversion

# Risk Settings
RISK_PER_TRADE=0.02
MAX_POSITION_SIZE=0.10
MAX_LEVERAGE=5.0
MIN_MARGIN_RATIO=1.5
MIN_SL_DISTANCE=0.01
DAILY_LOSS_LIMIT=0.02

# Logging
LOG_LEVEL=INFO
LOG_DIR=logs

# Database
DATABASE_PATH=data/trading_bot.db
```

**Validation:**
- API key/secret format check (length, encoding)
- Trading pairs exist on CoinDCX
- Risk settings within safe bounds
- Leverage doesn't exceed exchange max
- Position sizes coherent
- File permissions for database/logs

### 10. OPERATING MODES

**Paper Trading (Test):**
- Simulated balance: $10,000
- Real API market data
- Fake order execution
- No real money at risk
- Perfect for strategy testing

**Backtesting (Historical):**
- Replay 1-3 years of data
- Same order logic as live
- Calculate full metrics (Sharpe, max drawdown, etc)
- Parameter optimization support
- Stress testing scenarios

**Live Trading (Real):**
- Real money at risk
- Real order execution
- Confirmation prompts
- Emergency stop (Ctrl+C)
- Daily loss limits enforced

### 11. DATABASE SCHEMA

```sql
-- Orders table
CREATE TABLE orders (
    id TEXT PRIMARY KEY,
    client_order_id TEXT UNIQUE,
    market TEXT, side TEXT, quantity REAL,
    price REAL, status TEXT,
    created_at TIMESTAMP, filled_at TIMESTAMP
);

-- Trades table
CREATE TABLE trades (
    id TEXT PRIMARY KEY, market TEXT,
    side TEXT, quantity REAL, price REAL,
    entry_signal TEXT, exit_signal TEXT,
    pnl REAL, fee REAL,
    executed_at TIMESTAMP
);

-- Positions table
CREATE TABLE positions (
    id TEXT PRIMARY KEY, market TEXT UNIQUE,
    side TEXT, entry_price REAL, quantity REAL,
    stop_loss_price REAL, take_profit_price REAL,
    liquidation_price REAL, leverage REAL,
    status TEXT, entry_time TIMESTAMP
);

-- Performance table
CREATE TABLE performance (
    date DATE PRIMARY KEY,
    starting_balance REAL, ending_balance REAL,
    daily_pnl REAL, trades_count INT,
    win_rate REAL, sharpe_ratio REAL
);

-- Signals table
CREATE TABLE signals (
    market TEXT, strategy TEXT,
    signal TEXT, confidence REAL,
    generated_at TIMESTAMP
);
```

### 12. WEBSOCKET INTEGRATION

**Connection Management:**
```python
# Persistent connection to wss://stream.coindcx.com
# Subscribe to:
#  - Order updates (filled, partial, cancelled)
#  - Balance updates (after trades)
#  - Price updates (for monitored pairs)
#  - Position updates (leverage, liquidation changes)

# Heartbeat: 25 seconds (keep-alive)
# Auto-reconnect: exponential backoff on disconnect
# Timeout: 30 seconds
```

**Event Handling:**
- Queue incoming events (non-blocking)
- Process events asynchronously
- Update database immediately
- Alert on critical events (liquidation, large fills)

### 13. ERROR HANDLING & RECOVERY

**API Errors:**
```
401 → Restart with validated credentials
429 → Immediate backoff queue, exponential wait
400 → Log, skip, don't retry
402 → Insufficient funds, skip order
5xx → Retry with exponential backoff
Timeout → Retry 3x with increasing wait
```

**Trading Logic Errors:**
```
Insufficient balance → Skip order, log warning
Order rejection → Cancel related orders
Margin breach → Close highest-loss position first
Invalid order params → Validate before creation
```

**System Failures:**
```
DB corruption → Rollback to last known state
WebSocket down → Fall back to polling
Config error → Fail fast with clear message
Missing file → Create with defaults, warn user
```

---

## IMPLEMENTATION CHECKLIST

### Pre-Development
- [ ] Create .env file with CoinDCX API key/secret
- [ ] Generate new API keys on CoinDCX (for security)
- [ ] Python 3.8+ installed
- [ ] Virtual environment created: `python3 -m venv venv`
- [ ] Dependencies installed: `pip install -r requirements.txt`

### Core Implementation
- [ ] Module 1: exceptions.py (custom exception hierarchy)
- [ ] Module 2: logger.py (professional logging)
- [ ] Module 3: database.py (SQLite schema)
- [ ] Module 4: config.py (environment config)
- [ ] Module 5: api_client.py (CoinDCX REST)
- [ ] Module 6: market_data.py (8+ indicators)
- [ ] Module 7: strategy.py (3 strategy implementations)
- [ ] Module 8: risk_manager.py (position sizing)
- [ ] Module 9: order_manager.py (order lifecycle)
- [ ] Module 10: portfolio_manager.py (position tracking)
- [ ] Module 11: trading_engine.py (orchestrator)
- [ ] Module 12: websocket_handler.py (real-time feeds)
- [ ] Module 13: main.py (CLI)

### Testing & Validation
- [ ] Unit tests: indicators, position sizing, order validation
- [ ] Integration tests: API client with mocked responses
- [ ] Paper trading: 100+ cycles with positive return
- [ ] Strategy backtest: 3 years of data
- [ ] Stress testing: high-volume order scenarios
- [ ] Security validation: no API keys in logs

### Deployment
- [ ] Configuration validated
- [ ] Database initialized
- [ ] Logs directory created
- [ ] Paper trading tested successfully
- [ ] Confirmation prompts working
- [ ] Emergency stop functional
- [ ] Live trading ready (with caution!)

---

## QUALITY STANDARDS

**Code Quality:**
- ✅ Python 3.8+ compatibility
- ✅ 100% type hints on public API
- ✅ Google-style docstrings with examples
- ✅ No hardcoded credentials or secrets
- ✅ DRY principle (no code duplication)
- ✅ SOLID principles
- ✅ <5% code duplication
- ✅ Comprehensive error handling
- ✅ Testable design with dependency injection

**Performance:**
- ✅ Async I/O for HTTP requests
- ✅ Efficient algorithms (no unnecessary loops)
- ✅ Database connection pooling
- ✅ Rate limiting respected
- ✅ Order execution <2 seconds
- ✅ API latency <1 second
- ✅ WebSocket uptime >99.9%

**Security:**
- ✅ NO hardcoded API keys
- ✅ NO sensitive data in logs
- ✅ HTTPS only
- ✅ Correct HMAC-SHA256 signing
- ✅ Input validation on all user inputs
- ✅ Rate limit enforcement
- ✅ wss:// for WebSocket
- ✅ Environment variable isolation

---

## QUICK START

```bash
# 1. Clone/create project
mkdir crypto_trading_bot && cd crypto_trading_bot

# 2. Setup environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Configure
cp .env.example .env
# Edit .env with your CoinDCX credentials

# 4. Paper trading (test)
python main.py --mode=paper --pairs=BTCUSD,ETHUSD --cycles=100

# 5. Paper trading (backtest)
python main.py --mode=backtest --pairs=BTCUSD --data=3years

# 6. Live trading (REAL MONEY)
python main.py --mode=live --pairs=BTCUSD --amount=5000
```

---

## SUMMARY

This is a **COMPREHENSIVE, PRODUCTION-GRADE** specification for building a professional crypto trading bot. Follow it systematically, test at each step, and you'll have a world-class trading system.

**Key Success Factors:**
1. Start with paper trading (100+ cycles)
2. Backtest on 3 years of data
3. Validate all risk calculations
4. Monitor live trading for first week
5. Keep position sizes small initially
6. Never skip the stop-loss

**Good luck! 🚀**
