# 🎯 QUICK START - CRYPTO TRADING BOT

**What You Have:** Complete production specification + foundation components  
**What You Need Next:** 6-8 core modules to build (follow priority order)  
**Time to Working Bot:** 4-6 hours  
**Prompt Reference:** `BEST_PROMPT.md` (2,000+ lines, your development bible)

---

## 📋 THE BEST PROMPT (BEST_PROMPT.md)

This file contains EVERYTHING needed to build a production-grade crypto trading bot:

### What's Inside:
- ✅ Complete architecture overview with diagrams
- ✅ 13-module implementation detailed breakdown
- ✅ Full CoinDCX API reference (all endpoints)
- ✅ Trading strategy framework + 3 implementations
- ✅ Risk management formulas (position sizing, Kelly criterion, margin ratios)
- ✅ All 8+ technical indicator definitions
- ✅ Database schema (6 tables)
- ✅ Professional logging setup (5 files, rotating)
- ✅ Error handling for 10+ scenarios
- ✅ Implementation checklist (25-30 items)
- ✅ Quick start commands
- ✅ Quality standards to meet

### How to Use:
```bash
# Option 1: Reference while building
cat BEST_PROMPT.md  # Read section by section

# Option 2: Pass to AI for implementation
# Copy BEST_PROMPT.md and tell AI:
# "Build modules 1-4 following this specification"

# Option 3: Use as checklist
# Follow the implementation checklist section
```

---

## ✅ FOUNDATION ALREADY CREATED

| File | Status | Purpose |
|------|--------|---------|
| **exceptions.py** | ✅ Done | 12+ custom exceptions |
| **logger.py** | ✅ Done | 5 file handlers, color console |
| **database.py** | ✅ Done | SQLite with 6 tables |
| **config_new.py** | ✅ Done | Environment configuration |
| **api_client.py** | ✅ Done | CoinDCX REST client |
| **BEST_PROMPT.md** | ✅ Done | Production specification |
| **requirements.txt** | ✅ Done | 23 Python packages |
| **venv/** | ✅ Done | Virtual environment |

---

## 🚀 WHAT TO BUILD NEXT (Priority Order)

### CRITICAL (Do First - Will Unblock Everything)

1. **market_data.py** ⭐ START HERE
   ```
   Read from BEST_PROMPT.md: Section 5 (MARKET ANALYSIS & TECHNICAL INDICATORS)
   
   Implement:
   - fetch_candlesticks(pair, interval, limit)
   - calculate_sma(prices, period)
   - calculate_ema(prices, period)
   - calculate_rsi(prices, period)
   - calculate_macd(prices)
   - calculate_bollinger_bands(prices)
   - calculate_atr(high, low, close)
   - calculate_adx(high, low, close)
   - calculate_vwap(price, volume)
   - identify_support_resistance(prices)
   ```
   **Why First:** Everything else depends on market analysis

2. **strategy.py** ⭐ BUILD SECOND
   ```
   Read from BEST_PROMPT.md: Section 3 (TRADING STRATEGY FRAMEWORK)
   
   Implement:
   - Signal enum (BUY, SELL, HOLD)
   - Strategy abstract base class with:
     * calculate_signal(market_data) → Signal
     * calculate_entry_price(market_data) → float
     * calculate_stop_loss_price(entry_price) → float
     * calculate_take_profit_price(entry_price) → float
   - MeanReversionStrategy (RSI < 30 buy, > 70 sell)
   - MomentumStrategy (EMA crossover)
   - TrendFollowingStrategy (MACD + ADX)
   ```
   **Why Second:** Depends on market_data, needed for trading

3. **risk_manager.py** ⭐ BUILD THIRD
   ```
   Read from BEST_PROMPT.md: Section 4 (RISK MANAGEMENT)
   
   Implement:
   - calculate_position_size(equity, entry_price, sl_price)
   - kelly_criterion(win_rate, avg_win, avg_loss)
   - calculate_margin_metrics(equity, used_margin)
   - calculate_liquidation_price(entry_price, leverage)
   - check_position_limits(open_positions, proposed)
   - calculate_max_drawdown(prices)
   - monitor_margin_ratio(margin_ratio)
   ```
   **Why Third:** Needed for safe order execution

4. **trading_engine.py** ⭐ BUILD FOURTH
   ```
   Read from BEST_PROMPT.md: ARCHITECTURE OVERVIEW
   
   Implement:
   - TradingEngine class combining all modules
   - execute_trading_cycle() main loop
   - _analyze_pair(pair)
   - _execute_trades(analysis_results)
   - _manage_positions()
   - start() and stop() lifecycle
   - Graceful Ctrl+C shutdown
   ```
   **Why Fourth:** Orchestrates all previous modules

### HIGH PRIORITY (Do Second)

5. **order_manager.py**
   - Order placement (limit, market)
   - Order tracking with DB
   - Order status updates
   - Order cancellation

6. **portfolio_manager.py**
   - Position tracking
   - P&L calculations
   - Performance metrics

7. **main.py** (update)
   - Import all modules
   - CLI argument parsing
   - Paper/live/backtest modes
   - Configuration validation

### MEDIUM PRIORITY (Do Third)

8. **websocket_handler.py**
   - Connect to wss://stream.coindcx.com
   - Subscribe to order updates
   - Auto-reconnect with backoff
   - Event handling

9. **utils.py**
   - Shared utility functions
   - Formatting functions
   - Calculation helpers

---

## 🧪 HOW TO TEST AS YOU BUILD

```bash
# 1. After market_data.py
python -c "from src.market_data import MarketDataAnalyzer; print('✅ market_data imported')"

# 2. After strategy.py
python -c "from src.strategy import Strategy, Signal; print('✅ strategy imported')"

# 3. After risk_manager.py
python -c "from src.risk_manager import RiskManager; print('✅ risk_manager imported')"

# 4. After trading_engine.py + main.py
python main.py --mode=paper --cycles=5  # Simple test run

# 5. Full paper trading validation
python main.py --mode=paper --cycles=100  # Should work without errors
```

---

## 📖 KEY SECTIONS IN BEST_PROMPT.md

Bookmark these sections - you'll reference them constantly:

```
Section 2:  ARCHITECTURE OVERVIEW
└─ See how modules connect together

Section 3:  TRADING STRATEGY FRAMEWORK  
└─ Build strategy.py from this

Section 4:  RISK MANAGEMENT
└─ Build risk_manager.py from this

Section 5:  MARKET ANALYSIS & TECHNICAL INDICATORS
└─ Build market_data.py from this

Section 6:  ORDER MANAGEMENT
└─ Build order_manager.py from this

Section 7:  PORTFOLIO MANAGEMENT
└─ Build portfolio_manager.py from this

Section 13: ERROR HANDLING & RECOVERY
└─ Reference when hitting errors
```

---

## 💡 QUICK TIPS

**While Building:**
1. Type hints on EVERYTHING
   ```python
   def calculate_position_size(equity: float, entry_price: float) -> float:
   ```

2. Docstrings with examples
   ```python
   """Calculate position size from risk amount and SL distance.
   
   Example:
       size = calculate_position_size(10000, 50000, 49500)
       # Returns 0.4 (meaning 0.4 BTC for $200 risk)
   """
   ```

3. Error handling
   ```python
   if entry_price <= 0:
       raise ValueError("Entry price must be positive")
   ```

4. Logging at key points
   ```python
   logger.info(f"Order created: {side} {qty} {market}")
   logger.error(f"API error: {response.status_code}")
   ```

**When Stuck:**
- Look at BEST_PROMPT.md for the requirement
- Check IMPLEMENTATION_STATUS.md for similar examples
- Reference the provided code files

---

## 🎯 SUCCESS CRITERIA

**When you're done (4-6 hours):**
- ✅ Zero import errors (all modules load)
- ✅ Paper trading runs 100+ cycles without error
- ✅ All risk limits enforced in code
- ✅ Database successfully stores orders/trades
- ✅ Logs rotate correctly (5 files)
- ✅ Signals generated correctly
- ✅ Position sizing correct
- ✅ Margin ratios calculated
- ✅ WebSocket connects (or gracefully fails)

**Before live trading:**
- ✅ Backtest on 3 years of data
- ✅ Positive cumulative return
- ✅ Sharpe ratio > 0.5
- ✅ Max drawdown < 30%
- ✅ Win rate > 40%

---

## 📞 REFERENCE COMMANDS

```bash
# Activate environment
source venv/bin/activate

# Edit configuration
nano .env

# View API reference
grep -A 20 "ENDPOINTS REQUIRED" BEST_PROMPT.md

# Watch logs while trading
tail -f logs/trading_bot.log

# Check for errors
grep ERROR logs/errors.log

# Count completed modules
ls src/*.py | wc -l

# Validate imports
python -c "from src import *; print('All imports OK')"

# Quick test
python main.py --mode=paper --cycles=5 --no-log

# Full paper trading
python main.py --mode=paper --cycles=100 --strategy=mean_reversion
```

---

## 🚀 YOU'RE READY!

**You have:**
1. ✅ Complete production specification (BEST_PROMPT.md)
2. ✅ Foundation components (exceptions, logging, database, config, API)
3. ✅ Clear roadmap (IMPLEMENTATION_STATUS.md)
4. ✅ Step-by-step guidance (this file)

**Start with market_data.py NOW.**

👉 **Next step:** `cat BEST_PROMPT.md | grep -A 50 "MARKET ANALYSIS & TECHNICAL INDICATORS"`

Good luck! 🎉
