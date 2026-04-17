# 🚀 Live Trading Setup Guide

## Step 1: Get New CoinDCX API Credentials

1. **Go to:** https://coindcx.com/settings/api-keys
2. **Sign in** with your CoinDCX account
3. **If old keys exist:** Delete them (revoke)
4. **Create NEW API Key** with these settings:
   - ✅ API Name: `trading_bot`
   - ✅ Permissions: 
     - `Read` account info
     - `Trade` (buy/sell)
     - `Cancel orders`
     - `View orders`
   - ⚠️ DO NOT enable withdrawal/deposit permissions
5. **Copy both:**
   - `API Key` (long hex string)
   - `API Secret` (another long hex string)

## Step 2: Update .env File

Edit `/Users/santanuroy/crypto_trading_bot/.env` and replace:

```bash
COINDCX_API_KEY=your_new_api_key_here
COINDCX_API_SECRET=your_new_api_secret_here
```

Example:
```bash
COINDCX_API_KEY=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
COINDCX_API_SECRET=z9y8x7w6v5u4t3s2r1q0p9o8n7m6l5k4
```

## Step 3: Verify API Credentials

Run this test script:

```bash
cd /Users/santanuroy/crypto_trading_bot
source ./venv/bin/activate
python3 verify_api.py
```

You should see:
- ✅ API Key loaded
- ✅ API Secret loaded
- ✅ Account balances fetched
- ✅ Active orders retrieved
- 🟢 Ready for Live Trading

## Step 4: Start Live Trading

### Conservative Start (₹1,000):
```bash
python main.py --mode=live --amount=1000 --pairs=BTCINR --cycles=50 --loglevel=INFO
```

This will:
1. Show you a **2-step confirmation screen**
2. Ask you to type confirmation phrases
3. **ONLY then** start placing real orders

### Monitoring:
- Check logs in: `logs/trading_bot.log`
- Monitor P&L in real-time
- Can stop at any time with `Ctrl+C`

## Step 5: Risk Management

**Starting Account: ₹1,000**
- Risk per Trade: 5% = ₹50
- Max Position: 25% = ₹250
- Min Stop-Loss: 2%
- Daily Loss Limit: 2% = ₹20

**This means:**
- Worst case loss per cycle: ₹50
- Worst case daily loss: ₹20
- Account can sustain ~20 losing trades before hitting daily limit

## Step 6: Scale Up (Only if Profitable)

After 50-100 live trades:
- If P&L > 0 → Scale to ₹5,000
- If P&L < 0 → Backtest and adjust strategy
- Never add more capital while losing

## Important Notes

⚠️ **Before Going Live:**
1. ✅ Read all confirmation text carefully
2. ✅ Verify credentials work with verify_api.py
3. ✅ Start with MINIMUM amount (₹1,000)
4. ✅ Monitor first 10 trades manually
5. ✅ Keep API keys SAFE (never share)

⚠️ **While Trading:**
1. ✅ Check logs frequently
2. ✅ Don't modify code mid-trading
3. ✅ Let strategy run without interference
4. ✅ Use stop-loss religiously

⚠️ **If Something Goes Wrong:**
1. Press `Ctrl+C` to stop bot immediately
2. Check `logs/trading_bot.log` for errors
3. Do NOT place manual trades during this time
4. Review what went wrong before restarting

## Expected Performance

**Paper Trading Results (50 cycles):**
- Win Rate: 57%
- Profit Factor: 2.1:1
- Return: +39.2%

**Real Trading Expectation (₹1,000):**
- Win Rate: 45-55% (lower than paper)
- Profit Factor: 1.5:1 to 2.0:1
- Return: +15% to +30% per 50 trades
- First Trade: ~₹1,000-1,050 equity (+₹0-50)

## Troubleshooting

| Problem | Solution |
|---------|----------|
| 401 Unauthorized | Check API key/secret in .env |
| Order Rejected | Check account has INR balance |
| No Signals | May need real candlestick data |
| Connection Timeout | Check internet, CoinDCX servers |
| Position Not Closing | Check take profit/stop loss prices |

## After First 50 Trades

**Collect Data:**
```bash
# Check how many trades executed
grep "closed @" logs/trading_bot.log | wc -l

# Calculate actual win rate
grep "HIT TP" logs/trading_bot.log | wc -l  # Wins
grep "HIT SL" logs/trading_bot.log | wc -l  # Losses

# Final P&L
tail -20 logs/trading_bot.log | grep "P&L"
```

## Contact Support

If API credentials still don't work after setup:
1. Go to https://coindcx.com/contact
2. Ask: "My API key returns 401 Unauthorized"
3. Ask them to: "Reset API access for my account"
4. Wait 1 hour and regenerate keys

---

**You're Ready! 🚀**

Once you have the new API keys, run:
```bash
python verify_api.py
```

Then:
```bash
python main.py --mode=live --amount=1000 --pairs=BTCINR --cycles=50 --loglevel=INFO
```
