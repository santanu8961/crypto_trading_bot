# 🚀 QUICK START: Running Diagnostics

## Three-Step Diagnostic Process

### 1️⃣ API Connectivity Test (30 seconds)
```bash
source venv/bin/activate
python test_api_connectivity.py
```
✓ Confirms CoinDCX API is reachable and returns real data

### 2️⃣ Full Diagnostic Suite (1-2 minutes)  
```bash
python diagnostic_test.py 2>&1 | tee diagnostic_results.txt
```
✓ Tests all 5 systems: API, prices, market data, position logic, data sources

### 3️⃣ Enhanced Paper Trading (10-30 minutes)
```bash
python enhanced_paper_test.py \
  --pairs BTCINR,ETHINR,XRPINR,SOLINR \
  --amount 15000 \
  --cycles 50 \
  --strategy bollinger_adx \
  --interval 30 \
  --loglevel DEBUG
```
✓ Runs paper trades with enhanced logging for all operations

---

## What Each Test Checks

| Test | Checks | Log Marker |
|------|--------|------------|
| **API Connectivity** | Can reach CoinDCX API endpoints | `✓ SUCCESS` / `✗ FAILED` |
| **Candlestick Data** | Real data vs synthetic fallback | `✓ REAL DATA` / `⚠️  SYNTHETIC` |
| **Current Prices** | Ticker endpoint working | `✓ Current price` / `✗ Could not get` |
| **Position Monitoring** | SL/TP logic triggering | `[POS-MON] HIT TP/SL` |
| **Data Source** | API vs fallback usage | `✓ Real` / `⚠️  Synthetic` |

---

## 🎯 Expected Log Output

### Real Data (Good!)
```
[DIAG] Candlestick response: status=200
✓ Fetched 200 REAL candles for BTCINR
[POS-MON] Checking 3 open position(s)
[POS-MON] BTCINR: current=3550000, TP=3600000
✓ [POS-MON] BTCINR HIT TAKE-PROFIT @3550000, P&L: +50000
```

### Synthetic Data (Fallback - Investigate!)
```
✗ Candlestick API FAILED for BTCINR: Failed: 503
⚠️  [FALLBACK] Generating SYNTHETIC candlestick data for BTCINR
[POS-MON] Checking 3 open position(s)
[POS-MON] Still open, unrealized P&L = +12345
```

---

## ✅ Success Criteria

**Paper Mode Success means:**
- ✓ Some positions opened (signals generated)
- ✓ Some positions closed (SL/TP triggered)  
- ✓ P&L is non-zero (equity changed)
- ✓ Real data was used (not synthetic)

**If all 4 are true** → Ready for next phase!

---

## 🔧 Troubleshooting One-Liners

```bash
# Check if API is responding
curl -s https://api.coindcx.com/exchange/ticker | head -c 100

# See real vs synthetic usage
grep "REAL\|FALLBACK" logs/trading_bot.log

# Check position monitoring events
grep "\[POS-MON\].*HIT" logs/trading_bot.log

# Count closed trades
grep "HIT TAKE-PROFIT\|HIT STOP-LOSS" logs/trading_bot.log | wc -l

# Verify API credentials are set
env | grep COINDCX

# See all diagnostic log entries
grep "\[DIAG\]\|\[POS-MON\]" logs/trading_bot.log
```

---

## Files Modified

### Code Changes
- `src/api_client.py` - Enhanced candlestick logging
- `src/market_data.py` - Better fallback detection
- `src/trading_engine.py` - Comprehensive position monitoring logs

### New Test Scripts
- `test_api_connectivity.py` - 30-second API check
- `diagnostic_test.py` - Full system diagnostics  
- `enhanced_paper_test.py` - Paper trading with diagnostics
- `DIAGNOSTIC_GUIDE.md` - Full diagnostic documentation

---

## Next: Run Tests Now!

Ready? Execute this in terminal:

```bash
source venv/bin/activate && python test_api_connectivity.py
```

Then follow up with diagnostic_test.py if connectivity is good!
