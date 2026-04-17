# LIVE TRADING PROTOCOL - DAY 1 TO WEEK 4

**Prepared For:** ₹12,000 account  
**Trading Pair:** BTCINR, ETHINR, XRPINR, SOLINR  
**Strategy:** Bollinger Bands + RSI Breakout  
**Starting Date:** [To be filled]  
**Account Owner:** You

---

## PRE-TRADING CHECKLIST (48 hours before)

### System Verification (2 hours)

- [ ] **Verify API Credentials**
  ```bash
  # Test API connection
  python3 verify_api.py
  # Expected: ✅ Connected, Balance: ₹12,000
  ```

- [ ] **Check Configuration**
  ```python
  # From config_new.py, verify:
  BASE_URL = "https://apigw.coindcx.com"  # Must be apigw!
  RISK_PER_TRADE = 0.015  # 1.5% (after fix)
  MAX_POSITION_SIZE = 0.10  # 10% (after fix)
  DAILY_LOSS_LIMIT = 0.05  # 5% (after fix)
  ```

- [ ] **Verify Logging**
  ```bash
  # Check logs directory
  ls -la logs/
  # Should see: logs/ directory writable
  ```

- [ ] **System Clock Check**
  ```bash
  date
  # Time should match system time (within 1 second)
  # Critical for API authentication
  ```

- [ ] **Backup Production Config**
  ```bash
  cp src/config_new.py src/config_new.py.backup
  # Keep backup in case of emergency rollback
  ```

### Paper Mode Validation (1 week minimum)

- [ ] **Run 50+ Paper Trades**
  ```bash
  python3 main.py --mode paper --strategy profitable_strategy --cycles 20
  ```
  **Expected Results:**
  - ✅ Win rate: 55-60%
  - ✅ Max drawdown: < 10%
  - ✅ Avg trade P&L: +₹50-100
  - ✅ No crashes or errors

- [ ] **Backtest Results Reviewed**
  - ✅ Win rate > 50%
  - ✅ Profit factor > 1.5x
  - ✅ Sharpe ratio > 0.9
  - ✅ Max drawdown < 10%

- [ ] **Documentation Reviewed**
  - ✅ Understand entry/exit rules
  - ✅ Know emergency procedures
  - ✅ Familiar with monitoring dashboard

### Risk Management Review (2 hours)

- [ ] **Understand Position Sizing**
  ```
  1.5% risk per trade = ₹180 max loss per trade
  SL distance 2% = Position size ₹9,000 notional
  This means: 1 trade = 9,000/12,000 = 75% of account notional
  
  ✅ Mentally prepared for these position sizes
  ```

- [ ] **Emergency Procedures Understood**
  - ✅ Know when to force-close positions
  - ✅ Know daily loss limit (₹600) trigger
  - ✅ Know how to recover from losing streak
  - ✅ Know API outage procedure

- [ ] **Risk Limits Memorized**
  ```
  Daily Loss Limit: ₹600 (5%)
  Max Concurrent Positions: 8
  Max Same Direction: 4
  Position Size: ₹1,200 max (10%)
  ```

### Personal Preparation (1 hour)

- [ ] **Mental State Assessment**
  - ✅ Ready for potential losses
  - ✅ Not under emotional stress
  - ✅ Clear schedule for daily monitoring
  - ✅ Rested and focused

- [ ] **Time Zone Alignment**
  - ✅ Know trading hours (9:30 AM - 5:00 PM IST)
  - ✅ Scheduled for daily review
  - ✅ Backup plan if unavailable

---

## LIVE TRADING PHASE 1: DAY 1-2 (Ultra-Conservative)

**Objective:** Confirm system works in live environment  
**Expected P&L:** ±₹100-200 (conservative trading, proof of concept)  
**Risk Level:** VERY LOW

### Day 1: Morning (9:30 AM - 12:00 PM)

#### Pre-Market Routine (15 min)

```
9:30 AM: Open all monitoring tools
├─ Terminal 1: Bot running
├─ Terminal 2: Manual position monitor
├─ Browser: CoinDCX portfolio page (backup check)
└─ Spreadsheet: Trade journal open

9:35 AM: Final System Check
✅ API connected
✅ Logs writing
✅ Balance shows ₹12,000
✅ No critical errors
```

#### Trading Execution (9:45 AM - 12:00 PM)

**Maximum 2 trades allowed today**

**Trade 1 Setup:**
```
Entry Criteria:
- Bollinger Band squeeze detected (width < 2%)
- RSI extremeness (< 20 or > 80)
- Volume above 20-day average

Position: ₹500-700 NOTIONAL (NOT FULL POSITION!)
- Risk: ₹100 per trade (safe for learning)
- SL: 2% from entry
- TP: 6% from entry

Execution:
9:45 AM: Identify signal
9:50 AM: Set SL and TP orders (MUST DO IMMEDIATELY)
9:55 AM: Place entry order
10:00 AM: Log entry in trade journal

Monitoring:
- Every 5 minutes: Check position
- If SL hits: Log immediately
- If TP hits: Review what worked
- If 2 hours pass: Manual review needed
```

**During Trade 1:**
```
✅ Monitor every 5 minutes for first 30 min
✅ Check SL is in place (very important)
✅ Watch for news events
✅ Note any unusual price action

❌ Do NOT move SL closer to entry (against rules)
❌ Do NOT move TP closer to entry (locks in losses)
❌ Do NOT revenge trade if it hits SL
```

**Trade 1 Outcome:**

**If WIN (price hits TP):**
```
Action: Close position
Log: Document what worked
Wait: 30 minutes before next trade
Analysis: Why did this entry work?
```

**If LOSS (price hits SL):**
```
Action: Close position
Log: Document what failed
Wait: 1 hour before next trade (cool-off)
Analysis: Why did entry fail? Market changed?
Observation: Is it bad entry or bad market?
```

**If STILL OPEN (no SL/TP hit by noon):**
```
Action: MUST close manually at 12:00 PM
Reason: Day 1 = ultra-conservative, no overnight holds
Note: Even if profitable, CLOSE IT
Plan: Log why no closure occurred
```

#### Noon Review (12:00 PM - 1:00 PM)

```
12:00 PM: Close any remaining positions
12:15 PM: Review Trade 1
├─ Entry price: _____
├─ Exit price: _____
├─ P&L: _____
├─ What worked: _____
└─ What failed: _____

12:45 PM: Lunch break (REQUIRED 1 hour)
Do NOT trade during lunch
Reason: Mental clarity for afternoon
```

#### Afternoon (1:00 PM - 5:00 PM)

**Maximum 1 additional trade allowed**

```
1:00 PM: Resumed Monitoring
Review morning's trade
Assess market conditions (trend/sideways/volatile?)

Trading Window: 1:00 PM - 3:00 PM only
(Large volume, good liquidity)

After 3:00 PM: HOLD only, no new entries
Reason: Evening slippage increases
```

**Trade 2 (If Conditions Met):**
- Same rules as Trade 1
- Max ₹500-700 notional
- Must close by 5:00 PM

#### End of Day (5:00 PM - 6:00 PM)

```
5:00 PM: CLOSE ALL POSITIONS
Reason: Weekend risk, overnight gaps
Status: No overnight positions on Day 1

5:15 PM: Trade Journal Review
├─ Total P&L: _____
├─ Trades executed: _____
├─ Wins: _____ Losses: _____
├─ Observations: _____
└─ Improvements: _____

5:45 PM: Daily Summary
Print/save: Today's log file
Backup: Copy trades to external drive
Status: System operating normally? Yes/No
Confidence: Ready for Day 2? Yes/No
```

### Day 2: Same Routine (Max 3-4 trades)

Repeat Day 1 process with:
- ✅ Slightly larger positions (₹800-900)
- ✅ Up to 3 trades maximum
- ✅ Same ultra-conservative approach
- ✅ Target: Confirm win rate > 50%

---

## LIVE TRADING PHASE 2: DAY 3-5 (Conservative)

**Objective:** Build confidence, establish baseline  
**Expected P&L:** +₹200-500/day (if 2+ wins)  
**Risk Level:** LOW

### Relaxed Rules:
```
Position size: ₹1,000-1,200 (ramping up)
Max trades/day: 5-6 (if signals present)
Max overnight: 1 position allowed (with SL alert)
Daily loss limit: Still ₹600 (5%)
```

### Focus Areas:
- ✅ Identify market conditions (trending vs sideways)
- ✅ Optimize entry timing within signal
- ✅ Understand which signal types win best
- ✅ Track P&L patterns by hour and pair

### Success Criteria:
- ✅ Win rate > 50%
- ✅ No account drawdown > 5%
- ✅ All SL enforced correctly
- ✅ Zero emotional trading

### If Any Failure:
```
🔴 Win rate drops < 50%:
   → Switch to paper mode immediately
   → Review what changed
   → Backtest current market
   
🔴 Max drawdown > 5%:
   → Reduce position 50%
   → Increase SL to 3%
   → More conservative trading
   
🔴 SL didn't execute:
   → Emergency: Stop all trading
   → Investigate with CoinDCX support
   → Test SL mechanism in paper mode
```

---

## LIVE TRADING PHASE 3: WEEK 2 (Normal)

**Objective:** Full normal operation  
**Expected P&L:** +₹500-1,000/week  
**Risk Level:** MEDIUM

### Week 2 Rules:
```
Position size: ₹1,200 per trade (full position)
Max trades/day: 5-8 (as signals appear)
Max overnight: Up to 2 positions allowed
Daily loss limit: ₹600 (5%)
Weekly loss: ₹1,500 (12.5%)
```

### Trading Plan:
```
BTCINR:    Primary pair (highest volume)
ETHINR:    Secondary pair (diversification)
XRPINR:    Opportunity pair (if signal strong)
SOLINR:    Backup pair (if other low volume)

Focus:     Pairs with active signals only
Avoid:     Trading dead markets
Monitor:   Spread and slippage
```

### Weekly Review (Friday 5 PM):

```
PROFIT METRICS:
├─ Total P&L: ₹______
├─ Win rate: ____% (target: >55%)
├─ Trades: ____ (target: 20+ per week)
├─ Avg win: ₹____
├─ Avg loss: ₹____
└─ Profit factor: ___x (target: >1.5x)

RISK METRICS:
├─ Max drawdown: _____% (target: <10%)
├─ Biggest loss: ₹____ (should be 1-1.5% of account)
├─ Biggest win: ₹____ (should be 3-6% of account)
├─ SL violations: ____ (should be 0)
└─ Overnight positions: ____ (should be <5)

QUALITATIVE:
├─ Best time of day: ______
├─ Best pair: ______
├─ Worst time of day: ______
├─ Biggest lesson: ______
└─ Next week focus: ______

DECISION:
├─ Continue live? YES/NO
├─ Increase position size? YES/NO
├─ Switch strategy? YES/NO
└─ Parameter adjustment needed? YES/NO
```

---

## LIVE TRADING PHASE 4: WEEK 3-4 & BEYOND (Scale-Up)

**Objective:** Proven profitable operation  
**Expected P&L:** +₹1,500-2,500/month (if >55% win rate)  
**Risk Level:** MEDIUM

### Rules If Week 2 Profitable (>55% win rate):

```
Position size: ₹1,500-2,000 (increase 20%)
Daily loss limit: ₹600 still (5%)
Weekly loss: ₹2,000 (16.7%)
Max daily trades: 8-10

Growth Plan:
├─ Week 3: target +₹600-1,000
├─ Week 4: target +₹900-1,500
└─ Month 2: target +₹1,500-2,500
```

### Rules If Week 2 Not Profitable (<50% win rate):

```
🔴 STOP LIVE TRADING

Action:
1. Switch to paper mode immediately
2. Analyze what changed
3. Backtest current market environment
4. Is strategy still valid?
5. Adjust parameters
6. Re-validate in paper mode (50+ trades)
7. Only return to live if >55% win rate

Duration: Min 1 week in paper mode
Cost: Prevents further losses
Important: This is NOT failure, just adjustment
```

---

## DAILY MONITORING DASHBOARD

### Essential Metrics to Track

```
REAL-TIME (Every 5 minutes while trading):
┌────────────────────────────────────────┐
│ Current Balance: ₹12,000 (+ P&L)       │
│ Open Positions: 1 (BTCINR)             │
│ Current P&L: +₹85 (+0.7%)              │
│ Daily Loss Used: ₹150 / ₹600 (25%)     │
│ Margin Ratio: 2.5x (Safe)              │
│ Latest Trade: XRPINR +2.1% (profit)    │
├────────────────────────────────────────┤
│ Signal Status:                         │
│ BTCINR: 📊 BB squeeze forming         │
│ ETHINR: 📈 Rsi extremeness high       │
│ XRPINR: 📉 No signal                  │
│ SOLINR: ⏳ Monitoring                 │
└────────────────────────────────────────┘

HOURLY (Every hour or after trade):
├─ Win rate current session (target: >55%)
├─ P&L current session
├─ Biggest open position
├─ Time in trade for each position
└─ Next resistance/support levels

END OF DAY (5 PM):
├─ Daily P&L: ₹____
├─ Win rate today: ____%
├─ Trades executed: ____
├─ Best trade: ₹____ (pair, how long)
├─ Worst trade: -₹____ (pair, why failed)
└─ Notes for tomorrow
```

---

## ALERT THRESHOLDS & RESPONSES

### 🟢 GREEN (Normal)

```
✅ Daily P&L: +₹100 to +₹400
✅ Win rate: 55-65%
✅ Max open position: ₹1,000-1,200
✅ Margin ratio: > 1.5x
Action: Continue normal trading
```

### 🟡 YELLOW (Caution)

```
⚠️ Daily P&L loss: -₹300 to -₹600 (approaching limit)
⚠️ Win rate drops below 50%
⚠️ Max drawdown reaches 8%
⚠️ Slippage worse than expected
Action:
  1. Reduce position size 30%
  2. Tighten SL to 1.5%
  3. Move TP closer (5% instead of 6%)
  4. Trade only highest confidence signals
```

### 🔴 RED (Critical)

```
❌ Daily loss exceeds ₹600: TRADING STOPS IMMEDIATELY
❌ Margin ratio < 1.2x: FORCE CLOSE 50% of positions
❌ Consecutive 5 losing trades: SWITCH TO PAPER MODE
❌ Win rate drops to <40%: IMMEDIATE PAUSE
❌ API authentication fails: STOP ALL TRADING

Action:
  1. Close all open positions (now)
  2. Stop bot immediately
  3. Review what happened
  4. Do NOT revenge trade
  5. Investigate root cause
  6. Return to live only after fix verified
```

---

## EMERGENCY PROCEDURES

### API Authentication Failure

```
Error: "401 Unauthorized"

Immediate Actions:
1. Stop bot: Press Ctrl+C
2. Close any open positions manually via web
3. Verify API keys: Check .env file
4. Regenerate API keys in CoinDCX
5. Update .env with new keys
6. Test: python3 verify_api.py
7. If successful: Restart bot in paper mode first
8. After 5 trades OK: Return to live
```

### Order Not Executing

```
Issue: Placed order but not executing

Debug Steps:
1. Check balance: Sufficient for order?
2. Check market: Is pair active?
3. Check order: Did it actually post? (check exchange)
4. Check price: Is order price far from current (wide spread)?
5. Manual action: Cancel stuck order, manual place

Prevention:
- Always set both SL and TP together
- Use SL/TP orders, not just entry
- Verify balance before each trade
- Check liquidity (bid-ask spread < 1%)
```

### Multiple Position Losses (Losing Streak)

```
Scenario: 4+ losing trades in a row

Psychological Impact: HIGH (doubt strategy)
Financial Impact: MODERATE (if 1.5% risk each)

Immediate Response:
1. STOP trading immediately
2. Do NOT revenge trade
3. Switch to paper mode
4. Trade paper mode for 10+ trades
5. Analyze: Was market condition changed?
   - Was it a trending market (mean reversion fails)?
   - Was volatility unusual?
   - Were news events recent?
6. Back-test current market on strategy
7. Return to live only if 5+ paper wins confirmed
```

### Margin Approaching Critical (If Using Margin)

```
Trigger: Margin ratio < 1.5x (yellow) or < 1.2x (red)

Yellow Response (1.5x):
1. Close 25% of positions
2. Reduce position size to 50%
3. Monitor margin closely
4. No new trades without review

Red Response (< 1.2x):
1. CLOSE 50% of all positions immediately
2. DO NOT take new orders
3. Add funds if possible
4. Monitor every minute
5. If continues dropping: Close ALL

Emergency Close (<0.8x):
1. Force close all positions
2. Account about to liquidate
3. Prevention: Better risk management!
```

---

## RECORD KEEPING & COMPLIANCE

### Trade Journal (Mandatory Daily)

```
Date: 2026-04-17
Trade #: 1

Entry Details:
├─ Time: 10:15 AM
├─ Pair: BTCINR
├─ Side: BUY
├─ Entry Price: ₹3,500,000
├─ Position Size: ₹1,000
├─ Signal Type: BB breakout + RSI
├─ Confidence Level: 8/10
└─ Reasoning: Band squeeze (1.8%) then upside breakout

Exit Details:
├─ Time: 12:30 PM
├─ Exit Price: ₹3,517,500 (TP hit)
├─ Exit Type: Take Profit
├─ Gross P&L: ₹50
├─ Fees: -₹2 (0.2%)
└─ Net P&L: +₹48

Analysis:
├─ What worked: Entry timing, signal confirmation
├─ What didn't: Could have waited for volume spike
├─ Lesson: Patience pays in breakouts
└─ Next time: Check volume before entry
```

### Weekly Summary Report

```
Date Range: 2026-04-15 to 2026-04-21

Performance:
├─ Starting Balance: ₹12,000
├─ Ending Balance: ₹12,500
├─ Weekly P&L: +₹500 (+4.2%)
├─ Total Trades: 15
├─ Winning Trades: 9 (60%)
├─ Losing Trades: 6 (40%)
├─ Win Rate: 60% ✅
├─ Avg Win: +₹70
├─ Avg Loss: -₹50
└─ Profit Factor: 1.75x ✅

Best Trade: +₹150 (XRPINR, Oct 10, 2h hold)
Worst Trade: -₹100 (SOLINR, Oct 14, SL hit)
Max Daily Loss: -₹250 (Oct 18)
Max Daily Win: +₹350 (Oct 17)

Observations:
├─ Best time: 10-11 AM (most signals)
├─ Best pair: BTCINR (high liquidity)
├─ Best signal type: BB breakout
├─ Worst condition: High volatility hours
└─ Pattern: Win rate rises when taking longer holds

Next Week Plan:
├─ Increase position size 10%
├─ Focus on BB signals
├─ Trade only 10-2 PM window
└─ Target: 65%+ win rate
```

---

## SUCCESS BENCHMARKS

### Month 1 (Getting Started)

```
Minimum Success (Go to Month 2):
✅ Win rate ≥ 50%
✅ No catastrophic losses (max -₹1,000)
✅ Consistent daily trading (20+ trades)
✅ P&L: +₹500 to +₹2,000 OR small loss -₹500

Result: ₹12,000 → ₹12,500-14,000 (or ₹11,500)

Success Signals:
- Comfortable with position sizes
- Understand entry/exit rules
- Can manage emotions in live market
- System running reliably

Failure Signals:
- Win rate < 40%
- Account down more than 10%
- Panic selling or revenge trading
- System crashes/API issues
```

### Month 2 (Building Confidence)

```
Target Performance:
✅ Win rate hold at 55%+
✅ Monthly P&L: +₹1,500-2,000
✅ Consistent daily routine
✅ Proper risk management followed

Trajectory: ₹12,000 → ₹13,500-14,000

Growth Pattern:
Week 1: Win rate stabilizing ✅
Week 2: Position sizes optimized ✅
Week 3: Market condition adaptation ✅
Week 4: Increased position size ✅

Failure = Return to Month 1 rules
```

### Month 3+ (Scaling Up)

```
Target: ₹500-1,000 monthly profit
Position: Increase to ₹2,000-3,000 per trade
Account: Target ₹15,000+ by month 3

If Successful:
├─ Consider increasing position 20%
├─ Explore additional strategies
├─ Add technical analysis features
└─ Plan larger account goals
```

---

## LIVE TRADER'S MINDSET

### ✅ Dos:

```
✅ Trade with a plan (follow entry rules)
✅ Risk 1.5% max per trade (not 5%)
✅ Use SL on EVERY trade (no exceptions)
✅ Log every trade (even winners)
✅ Review daily what worked/failed
✅ Adapt to market conditions
✅ Keep emotions out of decisions
✅ Take breaks (prevent burnout)
✅ Stay disciplined on risk limits
✅ Keep learning (read trading books)
```

### ❌ DON'Ts:

```
❌ Do NOT chase losses (revenge trading)
❌ Do NOT ignore your daily loss limit
❌ Do NOT move SL closer to entry (lock in losses)
❌ Do NOT hold losers hoping for recovery
❌ Do NOT skip the trade journal
❌ Do NOT trade with borrowed money
❌ Do NOT get overconfident on winning days
❌ Do NOT trade exhausted or emotional
❌ Do NOT ignore risk management rules
❌ Do NOT backtest and modify mid-trading
```

### Emotional Checkpoints:

```
BEFORE TRADING:
"Am I calm and focused?" YES/NO
"Do I understand today's market?" YES/NO
"Is my risk management clear?" YES/NO

DURING TRADING:
"Is this trade following my rules?" YES/NO
"Am I risking within limits?" YES/NO
"Can I afford to lose this position?" YES/NO

AFTER LOSSES:
"Do I want revenge trade?" YES/NO → Walk away!
"Did I follow my plan?" YES/NO → Review
"Is the strategy still valid?" YES/NO → Reassess

DAILY END:
"Did I trade well today?" YES/NO
"Any panic decisions?" YES/NO
"Am I tired?" YES/NO → Rest tomorrow
```

---

## FINAL CHECKLIST BEFORE FIRST LIVE TRADE

- [ ] Configuration verified (apigw.coindcx.com ✅)
- [ ] Risk parameters updated (1.5% per trade ✅)
- [ ] Paper mode validated (50+ trades ✅, >50% win rate ✅)
- [ ] Backtest completed (>50% win rate ✅)
- [ ] API credentials working (test trade successful ✅)
- [ ] Logging configured (logs/ directory writable ✅)
- [ ] Emergency procedures documented ✅
- [ ] Trade journal template created ✅
- [ ] Daily monitoring dashboard ready ✅
- [ ] Support contact info saved (CoinDCX helpline) ✅
- [ ] Backup of config file created ✅
- [ ] Computer tested for 24-hour uptime ✅
- [ ] Internet connection stable ✅
- [ ] Time zone synchronized ✅
- [ ] Personal commitment confirmed ✅

---

## IF THINGS GO WRONG

### Bot Crashes at 11:30 AM

```
Immediate:
1. Check open positions via CoinDCX web
2. See you have 1 trade open (BTC): +₹50
3. Manually close it via web (market order)
4. Check logs to see what caused crash
5. Restart bot in paper mode
6. Test 5 trades before live again
```

### Account Losing Fast (Down -₹300 by 10 AM)

```
Immediate:
1. Stop bot
2. Close all open positions
3. Reassess strategy
4. Market condition changed?
5. Switch to paper mode
6. Rewind position sizes 50%
7. Resume live with smaller positions
```

### Can't Reach API for 10 Minutes

```
Immediate:
1. Force close all trading positions (manual)
2. Check CoinDCX status page
3. Check your internet connection
4. Wait for API to come back
5. Test basic order FIRST (paper)
6. Only resume if API stable
```

---

## SIGN-OFF

By beginning live trading, you acknowledge:

**I understand and accept:**
- [ ] Risk of total loss of capital (unlikely but possible)
- [ ] Volatility and stress of real trading
- [ ] This is my money and my decisions
- [ ] I have paper-traded extensively (50+)
- [ ] I will follow risk management rules
- [ ] I will not revenge trade
- [ ] I will keep daily records
- [ ] I will stop if I hit loss limits

**I am prepared with:**
- [ ] Emergency funds (not from trading account)
- [ ] Proper mindset (not desperate for profit)
- [ ] Time to monitor daily
- [ ] System setup (reliable computer/internet)
- [ ] Documentation (procedures, checklists)

**I am ready to start:**

Signed: ________________
Date: __________________

---

**Protocol Status:** ✅ COMPLETE  
**Next Phase:** Begin Phase 1 Day 1 (Ultra-Conservative)  
**Following Document:** PERFORMANCE_MONITORING_DASHBOARD.md

