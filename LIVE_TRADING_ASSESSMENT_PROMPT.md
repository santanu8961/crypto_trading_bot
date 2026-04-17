# PRODUCTION-READY TRADING BOT - COMPREHENSIVE ASSESSMENT PROMPT

**Purpose:** Thoroughly evaluate, optimize, and validate crypto trading bot for live deployment without executing actual trades.

---

## PART 1: STRATEGY ANALYSIS & OPTIMIZATION

### 1.1 Strategy Profitability Review
- **Analyze current trading strategy** (EMA, MACD, RSI, or custom)
- **Backtest across multiple scenarios:**
  - Bull market (trending up 20%+)
  - Bear market (trending down 20%+)
  - Sideways market (±5% range)
  - High volatility periods (>5% daily swings)
  - Low liquidity periods
- **Calculate expected metrics:**
  - Win rate (percentage of profitable trades)
  - Profit factor (gross profit / gross loss)
  - Sharpe ratio (risk-adjusted returns)
  - Max drawdown (worst peak-to-trough decline)
  - Average trade duration
  - Recovery factor (net profit / max drawdown)
- **Identify optimization opportunities:**
  - Parameter tuning (moving average periods, RSI levels, etc.)
  - Entry signal improvements
  - Exit signal refinements
  - Position sizing adjustments
- **Create optimization recommendations** without modifying code

### 1.2 Market-Specific Tuning
- **For INR pairs (BTCINR, ETHINR, XRPINR, SOLINR):**
  - Account for INR volatility vs USD
  - Adjust for local trading hours (9:30 AM - 3:30 AM IST liquidity)
  - Consider weekend gaps (CoinDCX closure)
  - Fee impact: 0.1% maker + 0.1% taker = 0.2% per round trip
- **Liquidity considerations:**
  - Minimum order value: ₹100
  - Spread width during peak vs off-peak hours
  - Slippage estimation for market orders
  - Order book depth analysis
- **Volatility adjustment:**
  - Current BTC/ETH/XRP implied volatility
  - Season patterns (bull/bear market conditions)
  - Correlation patterns between pairs

---

## PART 2: RISK MANAGEMENT AUDIT

### 2.1 Position Sizing Validation
- **Review current position sizing logic:**
  - Account equity percentage per position (target: 1-2%, max: 10%)
  - Kelly Criterion application (if used)
  - Fixed vs dynamic sizing
- **Check constraints:**
  - Max open positions: Should not exceed 10
  - Max same-direction positions: Should not exceed 5
  - Max positions per pair: Should not exceed 2
  - Daily loss limit: Should be 5% of account
- **Validate leverage:**
  - Currently using: Spot only? Margin? (Recommend spot for safety)
  - Max margin position: 3x (CoinDCX limit)
  - Liquidation buffer: Min 20% above liquidation price
- **Verify margin monitoring:**
  - Check margin ratio every trade
  - Alert threshold: 1.5x (begin closing positions)
  - Critical threshold: 1.2x (force close)

### 2.2 Stop Loss & Take Profit Rules
- **Stop loss requirements:**
  - MANDATORY stop loss on all positions
  - Min SL distance: 1% below entry (adjust for pair volatility)
  - Max SL distance: 5% (prevent excessive risk)
  - SL adjustment: None (set once and hold)
- **Take profit levels:**
  - Primary TP: 2-3% gain (risk/reward ≥ 1:2)
  - Secondary TP: 5-10% (partial exit)
  - Trailing stop: 2x ATR (for winning positions)
- **Time-based exits:**
  - Position timeout: 30+ days (close old positions)
  - Intraday positions: Close 3:15 AM IST (market close)

### 2.3 Account Safety Checks
- **Wallet balance monitoring:**
  - Minimum required: ₹1,000 (for testing), ₹10,000+ (for live)
  - Current balance: ₹12,000 (sufficient for small positions)
  - Position value limits: Max 50% of account per trade
- **Margin ratio thresholds:**
  - Normal: >1.5x
  - Warning: 1.5x - 1.2x (reduce positions)
  - Critical: <1.2x (force close largest positions)
  - Liquidation watch: Keep >20% buffer
- **Emergency procedures:**
  - Auto stop on 5% drawdown (daily)
  - Manual override for emergency closes
  - Graceful shutdown process

---

## PART 3: CODE QUALITY & PRODUCTION READINESS

### 3.1 Code Architecture Review
- **Module organization:**
  - [ ] api_client.py - API communication ✓ Check correctness
  - [ ] market_data.py - Technical indicators ✓ Check calculations
  - [ ] strategy.py - Trading signals ✓ Check logic
  - [ ] risk_manager.py - Risk controls ✓ Check enforcement
  - [ ] order_manager.py - Order lifecycle ✓ Check tracking
  - [ ] portfolio_manager.py - P&L tracking ✓ Check accounting
  - [ ] trading_engine.py - Main orchestrator ✓ Check coordination
  - [ ] websocket_handler.py - Real-time feeds ✓ Check reliability
  - [ ] main.py - Entry point ✓ Check modes
- **Dependencies verification:**
  - All imports available?
  - No circular dependencies?
  - Version compatibility checked?
- **Error handling completeness:**
  - API errors caught? (401, 429, 500, timeout)
  - Network errors handled? (reconnect logic)
  - Data validation in place? (price ranges, quantities)
  - Graceful degradation on failures?

### 3.2 API Integration Audit
- **Endpoint verification:**
  - Base URL: `https://apigw.coindcx.com` (not api.coindcx.com)
  - Order creation: `/exchange/v1/orders/create_multiple`
  - Balance: `/exchange/v1/users/balances`
  - Active orders: `/exchange/v1/orders/openOrders`
  - Cancel order: `/exchange/v1/orders/cancel`
  - Market data: Use correct endpoints
- **Authentication check:**
  - API key format: 48 characters? ✓
  - API secret format: 64 characters? ✓
  - HMAC-SHA256: Correct calculation?
  - Headers: X-AUTH-APIKEY, X-AUTH-SIGNATURE present?
  - JSON format: separators=(',', ':') used? ✓
- **Rate limiting:**
  - CoinDCX limit: 2000 req/60s
  - Current strategy: How many requests per minute?
  - Backoff strategy: Exponential with jitter? (2^n + random)
  - Queue mechanism: Prevents burst requests?
- **Error response handling:**
  - 400 Bad Request: Validation error (log + continue)
  - 401 Unauthorized: Auth error (alert immediately)
  - 429 Too Many Requests: Backoff and retry
  - 500/503 Server Error: Retry with exponential backoff

### 3.3 Data Validation & Security
- **Order parameter validation:**
  - Quantity within min/max for pair?
  - Price within allowed range?
  - Order value >= ₹100?
  - Correct precision (BTC=6, others=2-8)?
  - Valid side (buy/sell)?
  - Valid order type (limit/market)?
- **API credential security:**
  - Stored in environment variables? (not in code)
  - Never logged or printed?
  - File permissions restricted? (600)
  - Rotated regularly? (every 30 days recommended)
- **Input validation:**
  - Pair names validated against known list?
  - Quantities converted correctly (Decimal)?
  - Prices checked for NaN/Inf?
  - Timestamps recent (within 5s)?

---

## PART 4: MONITORING & ALERTING SETUP

### 4.1 Essential Metrics to Monitor
- **Trade metrics (per trade):**
  - Entry price, time, quantity
  - Current price, P&L (realized/unrealized)
  - Stop loss, take profit levels
  - Status (pending, filled, cancelled, closed)
- **Account metrics (per cycle):**
  - Current balance
  - Total equity
  - Used margin / available margin
  - Margin ratio (must stay >1.2x)
  - Drawdown (current / max daily)
- **Performance metrics (cumulative):**
  - Total trades (won/lost/cancelled)
  - Win rate (%)
  - Profit factor (gross profit / gross loss)
  - Cumulative P&L
  - Sharpe ratio
  - Max drawdown

### 4.2 Alert Conditions
- **CRITICAL (Immediate action required):**
  - Margin ratio < 1.2x → FORCE CLOSE largest position
  - Daily loss > 5% → STOP all trading
  - API auth failure → Alert and stop
  - WebSocket disconnected > 5 mins → Alert
- **WARNING (Monitor closely):**
  - Margin ratio 1.2x - 1.5x → Reduce positions
  - Position loss > 3% → Check SL trigger
  - Trade pending > 10 mins → Check status
  - Slippage > expected → Review entry
- **INFO (Log for review):**
  - New trade opened
  - Trade closed (profit/loss)
  - Position partially exited
  - SL/TP adjusted
  - Daily summary

### 4.3 Logging Configuration
- **Log files:**
  - trades.log - All trades (entry/exit/SL/TP)
  - errors.log - Errors and exceptions
  - performance.log - Daily metrics
  - api.log - API calls and responses (NO secrets)
- **Log levels:**
  - DEBUG: Detailed flow (candles, signals)
  - INFO: Important events (trades)
  - WARNING: Risk alerts (margin, SL)
  - ERROR: Failures (API, validation)
  - CRITICAL: Emergency (liquidation, account close)
- **Retention:**
  - Keep 30 days of logs
  - Rotate daily by size (50MB)
  - Compress old logs

---

## PART 5: LIVE TRADING READINESS CHECKLIST

### 5.1 Pre-Deployment Verification
- [ ] **Code quality:**
  - [ ] No hardcoded credentials
  - [ ] All type hints present
  - [ ] No console.log() calls (use logger)
  - [ ] No debug =True
  - [ ] Error handling complete
  
- [ ] **Configuration:**
  - [ ] .env file created with live credentials
  - [ ] Correct exchange (CoinDCX)
  - [ ] Correct API gateway (apigw.coindcx.com)
  - [ ] Correct trading pairs (BTCINR, ETHINR, etc.)
  - [ ] Correct risk limits (position size, SL, TP)
  
- [ ] **Testing completed:**
  - [ ] Paper mode tested (100+ cycles)
  - [ ] Strategy backtest validated
  - [ ] Risk calcs verified
  - [ ] Order placement confirmed (test order cancelled)
  - [ ] WebSocket reconnect tested
  
- [ ] **Monitoring ready:**
  - [ ] Logging directory created
  - [ ] Log files rotating
  - [ ] Alert system working
  - [ ] Dashboard accessible
  - [ ] Phone notifications configured

### 5.2 Day-1 Live Trading Plan
- **Morning (8:00 AM IST):**
  - [ ] Check wallet balance (₹12,000)
  - [ ] Review strategy parameters
  - [ ] Check market conditions
  - [ ] Start bot in PAPER mode for 30 mins
  - [ ] Verify all signals being generated

- **During market hours (9:30 AM - 3:30 AM):**
  - [ ] Monitor first 5 trades carefully
  - [ ] Check entry prices vs expected
  - [ ] Verify SL and TP execution
  - [ ] Watch margin ratio (should stay >1.5x)
  - [ ] Log all trades

- **Evening review (before market close):**
  - [ ] Close all intraday positions (before 3:30 AM)
  - [ ] Review trade log
  - [ ] Check P&L vs backtest
  - [ ] Adjust parameters if needed
  - [ ] Plan next day

- **First week plan:**
  - Days 1-2: Paper mode (no real trades)
  - Days 3-5: Live mode with small positions (₹500-₹1,000/trade)
  - Week 2: Increase to normal size (₹2,000-₹3,000/trade)
  - Week 3+: Scale up if profitable

### 5.3 Risk Management During Live Trading
- **Position limits (Day 1):**
  - Max position size: ₹500 per trade
  - Max concurrent positions: 2
  - Max daily trades: 5
  - Daily loss stop: 2% (₹240)
  
- **Escalation plan:**
  - Week 1: ₹500/trade → If 3+ profitable days → ₹1,000/trade
  - Week 2: ₹1,000/trade → If win rate >50% → ₹2,000/trade
  - Week 3: ₹2,000/trade → If Sharpe >1.0 → ₹3,000/trade
  - Week 4+: ₹3,000/trade → If consistent profit → Scale to 5%/trade

---

## PART 6: INDUSTRY BEST PRACTICES VALIDATION

### 6.1 Institutional Trading Standards
- **Order execution:**
  - [ ] Limit orders only (market orders for emergencies)
  - [ ] client_order_id for tracking (prevent duplicates)
  - [ ] Timestamp validation (prevent replay attacks)
  - [ ] Signature verification (HMAC-SHA256)
  
- **Position management:**
  - [ ] All positions have stop loss
  - [ ] All positions have take profit (or trailing stop)
  - [ ] No naked short positions (if not supported)
  - [ ] Leverage never exceeds 3x (CoinDCX max)
  - [ ] Margin buffer always 20%+ above liquidation
  
- **Risk controls:**
  - [ ] Position size based on Kelly Criterion or fixed %
  - [ ] Correlation monitoring (avoid correlated positions)
  - [ ] Liquidity checks before order placement
  - [ ] Slippage estimation for market orders
  - [ ] Daily loss cap enforced
  
- **Operational:**
  - [ ] Circuit breaker for API failures (stop after 5 retries)
  - [ ] Health checks every 60 seconds
  - [ ] Graceful shutdown on errors
  - [ ] Database transactions for consistency
  - [ ] Audit trail of all trades and settings

### 6.2 Regulatory & Compliance
- **Record keeping (per SEBI guidelines for India):**
  - [ ] All trades recorded with timestamp
  - [ ] Entry/exit reasons documented
  - [ ] P&L calculated correctly
  - [ ] Tax implications understood (30% tax on crypto gains in India)
  - [ ] Trade records retained 3+ years
  
- **Account safety:**
  - [ ] 2FA enabled on CoinDCX account
  - [ ] IP whitelist configured (if available)
  - [ ] API key withdrawal limit set to ₹0 (no withdrawals)
  - [ ] Regular password changes (every 30 days)
  - [ ] Account activity monitored
  
- **Documentation:**
  - [ ] Strategy clearly documented
  - [ ] Risk parameters defined in writing
  - [ ] Decision log maintained
  - [ ] Incident log for errors/losses

### 6.3 Performance Benchmarking
- **Compare strategy against:**
  - Buy & hold (baseline)
  - 50/50 portfolio (stocks/crypto)
  - Crypto index (equal weight of major coins)
  - Target: Beat baseline by 50%+ annualized
  
- **Risk-adjusted returns:**
  - Sharpe ratio target: >1.0 (good), >2.0 (excellent)
  - Sortino ratio target: >1.5 (prefer upside captures)
  - Calmar ratio target: >1.0 (Return / Max Drawdown)
  
- **Consistency metrics:**
  - Monthly return consistency (CV < 0.5)
  - Win rate target: >50% (profitable)
  - Profit factor target: >1.5 (2x min)
  - Max drawdown tolerance: 10% (from peak)

---

## PART 7: SPECIFIC TUNING RECOMMENDATIONS

### 7.1 Strategy Parameter Optimization
**If using EMA strategy:**
- Short EMA period: Test 5, 8, 12, 20 (recommend 8-12)
- Long EMA period: Test 20, 30, 50, 100 (recommend 30-50)
- Entry threshold: 0.5-2% spread (recommend 1%)
- Exit threshold: 0.5-1% (recommend 0.5%)

**If using RSI strategy:**
- RSI period: Test 7, 10, 14, 21 (recommend 14)
- Oversold threshold: 20-40 (recommend 30)
- Overbought threshold: 60-80 (recommend 70)
- Position size inverse to RSI (high RSI = smaller position)

**If using MACD strategy:**
- Fast period: 8-12 (recommend 10)
- Slow period: 21-26 (recommend 24)
- Signal period: 7-9 (recommend 9)
- Histogram crossover = signal

### 7.2 Risk Parameter Optimization
- Position size: 2% account equity (with ₹12,000 = ₹240/trade)
- Stop loss: 2-3% below entry (tighter for BTC, wider for alts)
- Take profit: 3-5% above entry (at least 1.5:1 RR ratio)
- Max drawdown: 10% of account
- Daily stop loss: 3-5% of account

### 7.3 Entry/Exit Rules Refinement
- **Entry signals (require 2+ confirmations):**
  - Signal 1: Technical indicator (EMA/RSI/MACD)
  - Signal 2: Higher timeframe confirmation (4h trend)
  - Signal 3: Volume analysis (confirm with volume)
  - Never enter against major resistance/support
  
- **Exit rules (take profit priority):**
  - Hit take profit target → Exit immediately (lock in gains)
  - Hit stop loss → Exit immediately ( limit loss)
  - Divergence forms → Exit early (avoid further loss)
  - Higher timeframe reversal → Exit (change in major trend)
  - Time-based: Close after 4-8 hours (profit taking)

---

## PART 8: DELIVERABLES EXPECTED

Create these documents WITHOUT modifying code:

1. **STRATEGY_AUDIT_REPORT.md**
   - Backtest results across all market conditions
   - Parameter optimization recommendations
   - Expected performance metrics
   - Win rate, profit factor, Sharpe ratio projections

2. **RISK_ASSESSMENT_REPORT.md**
   - Position sizing audit
   - Margin monitoring verification
   - SL/TP enforcement check
   - Risk limits validation

3. **PRODUCTION_READINESS_CHECKLIST.md**
   - All 50+ checklist items
   - Current status for each
   - Required fixes (if any)
   - Deployment approval decision

4. **LIVE_TRADING_PROTOCOL.md**
   - Day-1 trading plan
   - Week-1 escalation schedule
   - Alert procedures
   - Emergency close procedures

5. **PERFORMANCE_MONITORING_DASHBOARD.md**
   - Metrics to track daily
   - Alert thresholds
   - Expected ranges (normal vs warning)
   - Adjustment triggers

6. **CALIBRATION_SUMMARY.md**
   - All parameter recommendations
   - Why each parameter chosen
   - How to adjust if strategy underperforms
   - Backtest vs live expected differences

---

## SUCCESS CRITERIA

After assessment, the bot should meet ALL of these:

✅ **Strategy:**
- Profitable in backtest (3+ months data)
- Win rate > 50%
- Profit factor > 1.5
- Sharpe ratio > 1.0
- Max drawdown < 10%

✅ **Risk Management:**
- All positions have SL and TP
- Margin ratio > 1.5x always
- Daily loss cap enforced
- Position size appropriate for ₹12,000 account

✅ **Code Quality:**
- No hardcoded credentials
- All errors handled
- Logging comprehensive
- Type hints present
- Configuration externalized

✅ **Operations:**
- API integration verified
- Paper mode tested
- Alerts configured
- Monitoring ready
- Documentation complete

✅ **Readiness:**
- Team trained on procedures
- Backup plans documented
- Emergency procedures ready
- Record keeping set up
- Compliance verified

---

## If Strategy Needs Improvement

If backtest shows <50% win rate or <1.5 profit factor:
1. Do NOT go live
2. Re-tune parameters (see Part 7.1)
3. Try different indicator combinations
4. Add confirmation signals
5. Adjust timeframe or entry rules
6. Backtest again
7. Only deploy when targets met

---

## Final Sign-Off

This bot is ready for LIVE trading when:
- [ ] Strategy audit: PASSED
- [ ] Risk audit: PASSED
- [ ] Code quality: PASSED
- [ ] Production readiness: 100/100
- [ ] Monitoring: ACTIVE
- [ ] Team trained: YES
- [ ] Documentation: COMPLETE

**Prepared by:** [AI Assistant]  
**Review date:** [Today]  
**Approved for live:** YES / NO (after assessment)
