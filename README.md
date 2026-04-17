# 🚀 Crypto Trading Bot - CoinDCX Integration

Professional-grade cryptocurrency trading bot with CoinDCX API integration, real-time trading, risk management, and technical analysis.

## 📋 Features

### ✅ Complete CoinDCX Integration
- **REST API**: All endpoints (Spot, Margin, Futures, Lending)
- **WebSocket**: Real-time order updates, balance changes, price feeds
- **Authentication**: HMAC-SHA256 signing with automatic timestamp validation
- **Rate Limiting**: 2000 req/60s with exponential backoff

### ✅ Order Management
- Limit orders (with client_order_id tracking)
- Market orders (instant execution)
- Bracket orders (defined risk)
- Order editing and cancellation
- Margin trading with leverage

### ✅ Risk Management
- Position sizing (fixed % risk method)
- Kelly Criterion optimization
- Liquidation protection (1.5x minimum margin ratio)
- Stop-loss enforcement (1% minimum)
- Portfolio diversification limits

### ✅ Market Analysis
- Technical Indicators: EMA, RSI, MACD, Bollinger Bands, ATR
- Multi-timeframe analysis
- Signal generation with multiple confirmations
- Order book depth analysis
- Support/resistance detection

### ✅ Real-time Trading
- WebSocket real-time feeds
- Auto-reconnection with backoff
- Event queuing for reliability
- 25-second ping heartbeat
- Async/await for non-blocking operations

### ✅ Portfolio Tracking
- Multi-position monitoring
- Unrealized P&L calculation
- Risk metrics (Sharpe, Drawdown, Win Rate)
- Trade history and audit log
- Performance reporting

---

## 🏗️ Architecture

### 6 Implementation Domains

```
┌─────────────────────────────────────────────────┐
│         TRADING ENGINE (Orchestrator)           │
└──────────────┬──────────────────────────────────┘
               │
      ┌────────┴────────┬─────────┬──────────┬──────────┬─────────┐
      │                 │         │          │          │         │
   ┌──▼──┐      ┌──────▼──┐  ┌──▼───┐  ┌──▼───┐  ┌───▼──┐  ┌───▼──┐
   │API  │      │ Order   │  │Risk  │  │Market│  │WebSo │  │Port  │
   │Client      │ Manager │  │Mgr   │  │Data  │  │cket  │  │folio │
   └────┘      └─────────┘  └──────┘  └──────┘  └──────┘  └──────┘
     Domain 1   Domain 2     Domain 3  Domain 4  Domain 6  Domain 5
   Authentication Order      Position  Technical Real-time Multi-
   Rate Limiting  Placement   Sizing    Analysis  Updates   Position
   Error Retry    Tracking    Margin    Signals   Auto-     Tracking
                  Lifecycle   Monitor   Indicators Reconnect Performance
```

### Component Details

| Domain | File | Responsibilities |
|--------|------|-----------------|
| 1️⃣ API Client | `api_client.py` | HMAC-SHA256 auth, rate limiting, error handling |
| 2️⃣ Order Manager | `order_manager.py` | Place/cancel orders, track status, execute |
| 3️⃣ Risk Manager | `risk_manager.py` | Position sizing, margin monitoring, liquidation |
| 4️⃣ Market Data | `market_data.py` | Candlesticks, indicators, signals |
| 5️⃣ Portfolio | `portfolio_manager.py` | Multi-position tracking, P&L, metrics |
| 6️⃣ WebSocket | `websocket_handler.py` | Real-time feeds, subscriptions, reconnect |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- CoinDCX account with API keys

### 1. Clone & Setup
```bash
cd crypto_trading_bot
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Credentials
```bash
cp .env.example .env
# Edit .env with your CoinDCX API key and secret
nano .env
```

### 3. Validate Setup
```bash
python -m src.config
# Should output: ✓ Configuration validated successfully
```

### 4. Run Tests
```bash
pytest tests/ -v
```

### 5. Start Bot
```bash
# Test mode (small amounts)
python main.py --mode=test --pairs=BTCUSD --amount=100

# Or live mode
python main.py --mode=live --pairs=BTCUSD,ETHUSD
```

---

## 📊 Configuration

### Trading Rules (Enforced)
```
Max Position Size:       10% of account equity per pair
Min Stop-Loss Distance:  1% from entry (mandatory)
Min Margin Ratio:        1.5x (liquidation at 1.0x)
Rate Limit:              2000 requests per 60 seconds
Max Open Orders:         25 per market
Liquidation Protection:  Auto-monitor and alert
```

### Environment Variables
See `.env.example` for all configuration options.

Key settings:
```env
# API Credentials
COINDCX_API_KEY=xxxx
COINDCX_API_SECRET=xxxx

# Trading
TRADING_PAIRS=BTCUSD,ETHUSD
CANDLE_INTERVAL=1h
CYCLE_INTERVAL=300

# Risk
MAX_POSITION_PERCENT=0.10
MIN_STOPLOSS_PERCENT=1.0
LEVERAGE=1
MARGIN_ALERT_RATIO=1.2
```

---

## 🎯 Usage Examples

### Basic Trading
```python
from src.trading_engine import TradingEngine
from src.strategy import MeanReversionStrategy
import asyncio

# Create strategy
strategy = MeanReversionStrategy(market='BTCUSD')

# Create engine
engine = TradingEngine(strategy)

# Run bot
asyncio.run(engine.run(
    markets=['BTCUSD', 'ETHUSD'],
    interval='1h',
    cycle_interval=300  # Every 5 minutes
))
```

### Manual Order Placement
```python
from src.api_client import CoinDCXClient
from src.order_manager import OrderManager

client = CoinDCXClient(api_key, api_secret)
manager = OrderManager(client)

# Place limit order
order = manager.place_limit_buy(
    market='BTCUSD',
    price=50000,
    quantity=0.1
)
```

### Risk Management
```python
from src.risk_manager import RiskManager

risk_mgr = RiskManager()

# Calculate position size
position = risk_mgr.calculate_position_size(
    account_equity=10000,
    entry_price=50000,
    stop_loss_price=49000  # 1% stop loss
)

# Monitor margin
metrics = risk_mgr.calculate_margin_metrics(position_data)
if metrics.is_warning:
    print("⚠️  Margin warning - ratio below threshold")
if not metrics.is_safe:
    print("🚨 Critical liquidation risk!")
```

### Market Analysis
```python
from src.market_data import MarketDataAnalyzer

analyzer = MarketDataAnalyzer(api_client)

# Fetch candles
candles = analyzer.fetch_candlesticks('BTCUSD', '1h', limit=100)

# Generate signal
signal = analyzer.generate_signal('BTCUSD', '1h')
# Returns: 'BUY', 'SELL', or 'HOLD'
```

---

## 📈 Monitoring

### View Logs
```bash
tail -f logs/trading_bot.log
```

### Check API Status
```bash
python -c "from src.api_client import *; c = CoinDCXClient(key, secret); print(c.get_ticker())"
```

### Monitor Positions
```bash
python -c "from src.portfolio_manager import *; p = PortfolioManager(client); m = p.get_portfolio_metrics(); print(f'P&L: {m[\"total_pnl\"]}')"
```

---

## 🧪 Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Test Specific Component
```bash
pytest tests/test_api_client.py -v
pytest tests/test_risk_manager.py -v
pytest tests/test_order_manager.py -v
```

### Test with Coverage
```bash
pytest tests/ --cov=src --cov-report=html
```

---

## 🔐 Security

### ✅ Best Practices
- Never commit `.env` file with real credentials
- Use environment variables for all secrets
- Rotate API keys regularly
- Use minimal required API permissions
- Enable WebSocket encryption
- Validate SSL certificates

### ❌ Never Do
- Hardcode API keys in code
- Log API secrets
- Share API credentials
- Use production credentials in testing
- Run bot from untrusted environment

### Add to `.gitignore`
```
.env
logs/*.log
data/trading.db
*.pyc
__pycache__/
.pytest_cache/
```

---

## 📚 Code Examples

### Create Custom Strategy
```python
from src.strategy import Strategy, Signal

class MyStrategy(Strategy):
    def calculate_signal(self, market_data):
        """Your signal logic here"""
        rsi = market_data['rsi']
        
        if rsi < 30:
            return Signal.BUY
        elif rsi > 70:
            return Signal.SELL
        return Signal.HOLD
    
    def calculate_entry_price(self, market_data):
        return market_data['close']
    
    def calculate_stop_loss_price(self, entry_price, side):
        return entry_price * 0.98  # 2% stop loss
    
    def calculate_take_profit_price(self, entry_price, side):
        return entry_price * 1.05  # 5% take profit
```

### Error Handling
```python
from src.order_manager import OrderManager

try:
    order = manager.place_limit_buy('BTCUSD', 50000, 0.1)
    if order:
        logger.info(f"Order placed: {order.client_order_id}")
except ValueError as e:
    logger.error(f"Invalid parameters: {e}")
except Exception as e:
    logger.error(f"Order failed: {e}")
```

---

## 🐛 Troubleshooting

### Issue: 401 Unauthorized
**Problem:** API authentication fails

**Solution:**
1. Verify API key in `.env`
2. Verify API secret in `.env`
3. Check HMAC-SHA256 signature (must use `separators=(',', ':')`)
4. Ensure JSON formatting is correct

### Issue: 429 Rate Limited
**Problem:** Too many requests in 60 seconds

**Solution:**
1. Increase `CYCLE_INTERVAL` in `.env` (e.g., 600 instead of 300)
2. Check for other clients using same API key
3. Wait for rate limit window to reset (60 seconds)
4. Code has exponential backoff (auto-handles)

### Issue: WebSocket Disconnects
**Problem:** Real-time updates not working

**Solution:**
1. Check internet connectivity
2. Verify firewall allows WebSocket (port 443)
3. Check `ping_interval` is set to 25 seconds
4. Review logs for specific error messages
5. Try `PING_INTERVAL=20` if timing issues

### Issue: Order Validation Fails
**Problem:** Order creation returns error

**Solution:**
1. Verify pair is active: `client.get_markets()`
2. Check quantity is within min/max range
3. Ensure stop-loss is 1%+ from entry
4. Verify account has sufficient balance
5. Check notional value meets minimum

---

## 📊 Performance Metrics

### Backtesting Metrics
- **Total Return %**: Profit vs initial investment
- **Sharpe Ratio**: Risk-adjusted returns
- **Max Drawdown**: Worst case loss
- **Win Rate %**: % of winning trades
- **Profit Factor**: Total wins / total losses
- **Sortino Ratio**: Risk-adjusted vs downside
- **Calmar Ratio**: Return vs max drawdown

### Live Trading Metrics
- **Equity**: Current account value
- **P&L**: Unrealized + realized profit/loss
- **Margin Ratio**: Safety from liquidation
- **Open Positions**: Active trades
- **Win Rate**: % of closed winning trades

---

## 📖 Documentation

- [CoinDCX API Docs](https://docs.coindcx.com)
- [API Reference](.github/skills/coindcx-trading/SKILL.md)
- [Trading Rules](copilot-instructions.md)
- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Examples](QUICK_PROMPTS.md)

---

## 🆘 Support

### Debug Mode
```bash
# Enable verbose logging
export LOG_LEVEL=DEBUG
python main.py --mode=test
```

### Check Logs
```bash
# Last 100 lines
tail -100 logs/trading_bot.log

# Search for errors
grep ERROR logs/trading_bot.log

# Follow in real-time
tail -f logs/trading_bot.log
```

### Test Components Individually
```python
# Test API
from src.api_client import CoinDCXClient
client = CoinDCXClient(key, secret)
markets, error = client.get_markets()
print(markets if not error else f"Error: {error}")

# Test Risk Manager
from src.risk_manager import RiskManager
rm = RiskManager()
size = rm.calculate_position_size(10000, 50000, 49000)
print(f"Position size: {size}")

# Test Market Data
from src.market_data import MarketDataAnalyzer
mda = MarketDataAnalyzer(client)
candles = mda.fetch_candlesticks('BTCUSD', '1h', 10)
print(f"Fetched {len(candles)} candles")
```

---

## 🎓 Learning Path

1. **Understand the Code**
   - Read [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md)
   - Review the 6 domain files in `src/`
   - Check code comments and docstrings

2. **Setup Environment**
   - Create CoinDCX API keys
   - Configure `.env` file
   - Install dependencies
   - Run tests

3. **Test Components**
   - Test API authentication
   - Test order placement (small amount)
   - Test WebSocket connection
   - Monitor logs

4. **Start Small**
   - Run in test mode first
   - Start with $100-500
   - Monitor for 1 week
   - Scale up gradually

5. **Optimize**
   - Backtest strategies
   - Analyze performance metrics
   - Adjust risk parameters
   - Implement new strategies

---

## ⚠️ Risk Warning

**DISCLAIMER**: This bot trades cryptocurrency on real accounts. Crypto trading carries significant risk:

- You can lose your entire investment
- Markets are highly volatile
- No guarantee of profitability
- Past performance ≠ future results

**Always**:
- Start with small amounts
- Test thoroughly before live trading
- Monitor positions constantly
- Never use borrowed funds
- Have emergency stop capability
- Keep funds accessible

---

## 📝 License

MIT License - See LICENSE file for details

---

## 🤝 Contributing

Contributions welcome! Submit PRs for:
- New strategies
- Indicator improvements
- Performance optimizations
- Bug fixes
- Documentation

---

**🚀 Happy Trading! Good luck with CoinDCX integration!**
