# 📋 Quick Trading Commands Reference

## Paper Trading (Test/Demo - Zero Risk)

**10 cycles (quick test - ~10 seconds):**
```bash
source ./venv/bin/activate
python main.py --mode=paper --cycles=10 --pairs=BTCINR --loglevel=INFO
```

**50 cycles (full test - ~50 seconds):**
```bash
python main.py --mode=paper --cycles=50 --pairs=BTCINR --loglevel=INFO
```

**100 cycles (extended test - ~2 minutes):**
```bash
python main.py --mode=paper --cycles=100 --pairs=BTCINR --loglevel=INFO
```

**Multi-pair testing:**
```bash
python main.py --mode=paper --cycles=50 --pairs=BTCINR,ETHINR --loglevel=INFO
```

---

## Live Trading (Real Money)

**1. VERIFY API CREDENTIALS FIRST:**
```bash
python verify_api.py
```

Must show:
- ✅ API Key loaded
- ✅ API Secret loaded  
- ✅ Account accessible
- ✅ INR balance ≥ ₹1,000
- 🟢 ALL TESTS PASSED

**2. START LIVE TRADING (₹1,000):**
```bash
python main.py --mode=live --amount=1000 --pairs=BTCINR --cycles=50 --loglevel=INFO
```

**3. FOLLOW THE CONFIRMATION PROMPTS:**
- Read the warning message
- Type: `I UNDERSTAND THE RISKS`
- Type: `START TRADING WITH 1000`
- Trading begins...

---

## Different Strategies

### Mean Reversion (RSI-based) - Current Default
```bash
python main.py --mode=paper --cycles=50 --pairs=BTCINR --strategy=mean_reversion
```

### Momentum (MACD-based)
```bash
python main.py --mode=paper --cycles=50 --pairs=BTCINR --strategy=momentum
```

### Trend Following (EMA-based)
```bash
python main.py --mode=paper --cycles=50 --pairs=BTCINR --strategy=trend_following
```

---

## Logging & Debugging

**INFO level (default - recommended):**
```bash
python main.py --mode=paper --cycles=50 --loglevel=INFO
```

**DEBUG level (very verbose):**
```bash
python main.py --mode=paper --cycles=50 --loglevel=DEBUG
```

**ERROR level (minimal output):**
```bash
python main.py --mode=paper --cycles=50 --loglevel=ERROR
```

---

## Monitoring & Analytics

**View real-time logs:**
```bash
tail -f logs/trading_bot.log
```

**Count total trades:**
```bash
grep "closed @" logs/trading_bot.log | wc -l
```

**See winning trades:**
```bash
grep "HIT TP" logs/trading_bot.log
```

**See losing trades:**
```bash
grep "HIT SL" logs/trading_bot.log
```

**Get final P&L:**
```bash
tail -20 logs/trading_bot.log | grep "P&L"
```

**Analysis script:**
```bash
python analyze_trades.py
```

---

## Common Scenarios

### Just Started, Want Quick Test
```bash
source ./venv/bin/activate
python main.py --mode=paper --cycles=20 --pairs=BTCINR
```

### Run for 30 minutes (simulate real trading)
```bash
# ~1800 seconds / 5 min cycles = ~360 cycles
python main.py --mode=paper --cycles=360 --pairs=BTCINR
```

### Confident, Ready for Real Money
```bash
# Step 1: Verify API
python verify_api.py

# Step 2: Start live with ₹1,000
python main.py --mode=live --amount=1000 --pairs=BTCINR --cycles=50

# Step 3: Monitor logs
tail -f logs/trading_bot.log
```

### Scale Up After Success
```bash
# Only if paper trading P&L > +30%
# Only if live trading P&L > +15%
# Then increase amount
python main.py --mode=live --amount=5000 --pairs=BTCINR,ETHINR
```

---

## Stop/Emergency Commands

**Stop current trading (Ctrl+C):**
```
Press: Ctrl + C
Wait: ~5 seconds for graceful shutdown
Check: logs/trading_bot.log for final summary
```

**Emergency: Kill all trading processes:**
```bash
pkill -f "python main.py"
```

**Check for hung processes:**
```bash
ps aux | grep python
```

---

## Setup & Maintenance

**Install dependencies:**
```bash
pip install -r requirements.txt
```

**Activate virtual environment:**
```bash
source ./venv/bin/activate
```

**Update .env file:**
```bash
# Edit with your editor
nano .env

# Or replace keys directly
sed -i '' "s/COINDCX_API_KEY=.*/COINDCX_API_KEY=your_new_key/" .env
sed -i '' "s/COINDCX_API_SECRET=.*/COINDCX_API_SECRET=your_new_secret/" .env
```

**Check configuration:**
```bash
python -c "from src.config_new import Config; c = Config(); print(f'Pairs: {c.TRADING_PAIRS}, Strategy: {c.STRATEGY}')"
```

---

## Performance Analysis

**After 50 trades, analyze results:**
```bash
python3 << 'EOF'
import re
log_file = "logs/trading_bot.log"

with open(log_file) as f:
    content = f.read()

# Count wins and losses
wins = len(re.findall(r'HIT TP', content))
losses = len(re.findall(r'HIT SL', content))
total = wins + losses

# Find P&L
pnl_match = re.search(r'P&L: \$([0-9.]+)', content)

print(f"📊 Trading Summary:")
print(f"  Total Trades: {total}")
print(f"  Wins: {wins}")
print(f"  Losses: {losses}")
if total > 0:
    print(f"  Win Rate: {wins/total*100:.1f}%")
if pnl_match:
    print(f"  P&L: ${pnl_match.group(1)}")
EOF
```

---

## Expected Output

**Successful paper trading run:**
```
📊 Starting Paper Trading: 50 cycles on BTCINR
   Starting Balance: ₹5,000
   Risk per Trade: 5.0%
   Max Position: 25.0%

2026-04-14 12:34:56,789 - trading_bot.strategy - INFO - BTCINR: SELL signal
2026-04-14 12:34:57,890 - trading_bot.trading_engine - INFO - Cycle 1: SELL Signal Generated
2026-04-14 12:34:58,901 - trading_bot.trading_engine - INFO - PAPER: SELL BTCINR x0.00033742
... (more trades) ...
2026-04-14 12:35:45,123 - trading_bot.trading_engine - INFO - ======================================================================
2026-04-14 12:35:45,123 - trading_bot.trading_engine - INFO - Final Equity: $5000.00
2026-04-14 12:35:45,123 - trading_bot.trading_engine - INFO - P&L: $500.00 (10.00%)
2026-04-14 12:35:45,123 - trading_bot.trading_engine - INFO - Trades: 14
2026-04-14 12:35:45,123 - trading_bot.trading_engine - INFO - ======================================================================

✅ Paper Trading Complete!
```

---

**Questions? Check:**
- `LIVE_TRADING_SETUP.md` - Full setup guide
- `logs/trading_bot.log` - Trading logs
- `verify_api.py` - Credential verification
