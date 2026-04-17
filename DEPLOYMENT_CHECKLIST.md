# ✅ PRE-DEPLOYMENT CHECKLIST

## 🔑 Phase 1: Setup & Configuration

- [ ] Python 3.8+ installed (`python --version`)
- [ ] Virtual environment created (`python -m venv venv`)
- [ ] Virtual environment activated (`. venv/bin/activate`)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created from `.env.example`
- [ ] CoinDCX API key added to `.env`
- [ ] CoinDCX API secret added to `.env`
- [ ] `.env` added to `.gitignore` (never commit secrets!)

## 🧪 Phase 2: Testing & Validation

### Configuration Tests
- [ ] Config validation passes: `python -m src.config`
- [ ] API credentials are valid format (20+ chars key, 50+ chars secret)
- [ ] All environment variables are set
- [ ] Database directory exists: `mkdir -p data`
- [ ] Logs directory exists: `mkdir -p logs`

### API Authentication Tests
```bash
python -c "from src.api_client import *; c = CoinDCXClient(key, secret); print('✓ OK')"
```
- [ ] API client loads without errors
- [ ] No "Unauthorized" errors in output
- [ ] No secret keys exposed in errors

### API Connectivity Tests
```bash
python -m src.api_client  # Test get_markets()
```
- [ ] Can connect to CoinDCX API
- [ ] Receives market data successfully
- [ ] No timeout errors
- [ ] No rate limit errors

### WebSocket Tests
```bash
python -c "from src.websocket_handler import *; ws = WebSocketManager(key, secret); print('✓ OK')"
```
- [ ] WebSocket handler initializes
- [ ] Can create WebSocket client
- [ ] No import errors

### Unit Tests
```bash
pytest tests/test_api_client.py::TestAPIClient::test_signature_generation -v
pytest tests/test_api_client.py::TestAPIClient::test_get_markets -v
pytest tests/test_risk_manager.py -v
pytest tests/test_order_manager.py -v
```
- [ ] Signature generation test passes
- [ ] Market listing test passes
- [ ] Risk manager tests pass
- [ ] Order manager tests pass
- [ ] All assertions pass

### Integration Tests
```bash
pytest tests/ --integration -v
```
- [ ] API client integration tests pass
- [ ] Order placement tests pass (small amounts)
- [ ] Risk calculation tests pass
- [ ] WebSocket event tests pass

## 📊 Phase 3: Paper Trading (Simulated)

### Test Mode Setup
```bash
python main.py --mode=test --pairs=BTCUSD --amount=100
```
- [ ] Bot starts without errors
- [ ] Connects to CoinDCX API
- [ ] Fetches market data successfully
- [ ] Generates trading signals
- [ ] Logs are written to `logs/trading_bot.log`
- [ ] No secrets in logs file

### Monitoring Paper Trades
- [ ] Run for at least 1 hour
- [ ] Check logs every 5 minutes: `tail -20 logs/trading_bot.log`
- [ ] Verify orders are placed correctly
- [ ] Confirm no errors or exceptions
- [ ] Monitor position sizing (all < 10%)
- [ ] Check margin ratio (all > 1.5x)

### Paper Trading Checklist
- [ ] No API errors (401, 429, 500)
- [ ] Orders placed and cancelled correctly
- [ ] Position sizes are reasonable
- [ ] Stop-losses are enforced (>1%)
- [ ] Risk calculations are correct
- [ ] WebSocket updates arrive in real-time
- [ ] Equity curve shows expected movement
- [ ] No liquidation warnings

## 💰 Phase 4: Small Live Trading ($100-500)

### Pre-Live Checklist
- [ ] Backed up all important files
- [ ] Created separate API key (not using main key)
- [ ] Limited API key permissions (no withdrawals)
- [ ] Read through all code comments
- [ ] Understood risk management rules
- [ ] Have manual stop capability ready

### Start Live Trading
```bash
python main.py --mode=live --pairs=BTCUSD --amount=100
```

### First 24 Hours (Critical Monitoring)
- [ ] Bot starts and connects successfully
- [ ] Real positions appear in CoinDCX account
- [ ] Orders match API responses
- [ ] WebSocket updates are received
- [ ] Margin ratios are correct
- [ ] P&L calculations are accurate
- [ ] Logs are clean (no errors)
- [ ] No unintended trades

### First Week (Daily Review)
- [ ] Check logs every morning and evening
- [ ] Verify all positions are as expected
- [ ] Monitor margin ratios (stay > 1.5x)
- [ ] Track P&L (should match calculations)
- [ ] Review any errors or warnings
- [ ] Adjust parameters if needed

### Stop-Loss Verification
- [ ] Generate a signal with P&L loss
- [ ] Verify stop-loss order is placed
- [ ] Confirm stop-loss distance is > 1%
- [ ] Check position closes at stop-loss
- [ ] No liquidation occurs

### Risk Limit Verification
- [ ] Try placing position > 10% of equity
- [ ] Verify it's rejected or sized down
- [ ] Try with stop-loss < 1%
- [ ] Verify it's rejected
- [ ] Confirm maximum 25 open orders

## 📈 Phase 5: Scaling Up (After 1-2 Weeks)

### Review Performance
- [ ] Win rate > 30% (basic threshold)
- [ ] Profit factor > 1.0 (gains > losses)
- [ ] Max drawdown < 20% (if applicable)
- [ ] No forced liquidations
- [ ] Margin ratio stayed > 1.2x always

### Scaling Process
1. [ ] Run for 1 more week at $100-500
2. [ ] Increase to $1,000-5,000
3. [ ] Monitor for 2 more weeks
4. [ ] Increase to $10,000+
5. [ ] Never go all-in (always keep reserve)

### Continuous Monitoring
- [ ] Check logs daily
- [ ] Verify positions are healthy
- [ ] Monitor margin ratios
- [ ] Review performance metrics
- [ ] Adjust risk parameters as needed

## 🚨 Phase 6: Safety & Emergency

### Emergency Procedures
- [ ] Know how to stop bot: `Ctrl+C`
- [ ] Know how to close all positions manually
- [ ] Have CoinDCX website access
- [ ] Can close positions via web interface
- [ ] Know account recovery procedures

### Emergency Contacts
- [ ] CoinDCX support: support@coindcx.com
- [ ] Have phone access to accounts
- [ ] 2FA backup codes saved safely
- [ ] API key revocation procedure known

### Disaster Recovery
- [ ] Database backups created
- [ ] Log files backed up
- [ ] Code backed up to git
- [ ] Secrets NOT backed up to git
- [ ] Recovery procedure documented

## 📋 Ongoing Compliance

### Daily Tasks
- [ ] Check logs for errors
- [ ] Verify positions are open
- [ ] Monitor margin ratios
- [ ] Review orders placed
- [ ] Check P&L accuracy

### Weekly Tasks
- [ ] Review performance metrics
- [ ] Analyze winning/losing trades
- [ ] Check for system issues
- [ ] Test API connectivity
- [ ] Backup important files

### Monthly Tasks
- [ ] Rotate API keys (best practice)
- [ ] Review strategy performance
- [ ] Adjust risk parameters
- [ ] Check code for updates
- [ ] Review security settings

## ✨ Quality Checklist

### Code Quality
- [ ] All files have docstrings
- [ ] Code follows PEP 8
- [ ] Type hints are used
- [ ] Error handling is comprehensive
- [ ] Logging is informative

### Security
- [ ] No API keys in code
- [ ] No secrets in logs
- [ ] `.env` not committed
- [ ] SSL validation enabled
- [ ] Input validation everywhere

### Performance
- [ ] API requests < 100ms typically
- [ ] WebSocket updates arrive < 1s
- [ ] Database queries are indexed
- [ ] No memory leaks (check RAM usage)
- [ ] No CPU spikes during normal operation

### Reliability
- [ ] Handles API timeouts gracefully
- [ ] Recovers from connection loss
- [ ] Orders tracked on disconnect/reconnect
- [ ] Database transactions are atomic
- [ ] Circuit breaker prevents cascades

## 📊 Metrics to Track

### Trading Metrics
```
✓ Win Rate %
✓ Profit Factor
✓ Sharpe Ratio
✓ Max Drawdown %
✓ Average Trade Duration
✓ Average Win/Loss %
✓ Risk/Reward Ratio
✓ Monthly Return %
```

### System Metrics
```
✓ API Request Latency
✓ WebSocket Uptime %
✓ Order Success Rate %
✓ Position Accuracy %
✓ Memory Usage (MB)
✓ CPU Usage (%)
✓ Disk Usage (logs size)
✓ Error Rate (per day)
```

### Risk Metrics
```
✓ Min Margin Ratio (should stay > 1.5x)
✓ Max Position % per pair
✓ Liquidation Warnings (should be 0)
✓ Stop-Loss Triggers
✓ Forced Position Closes
✓ Account Equity
✓ Used Margin %
✓ Available Balance
```

## 🎯 Success Criteria

### Before Going Live: ✅
- [ ] All tests pass
- [ ] Paper trading runs smoothly
- [ ] Risk management fully functional
- [ ] Logging is clean and informative
- [ ] Security best practices implemented
- [ ] Understand all code thoroughly
- [ ] Have backup plans ready

### First Week Live: ✅
- [ ] No crashes or fatal errors
- [ ] Orders executed as expected
- [ ] Margin ratios stay healthy (> 1.2x)
- [ ] WebSocket stays connected
- [ ] Logs are clean
- [ ] Position accuracy = 100%
- [ ] No unintended trades

### First Month Live: ✅
- [ ] Consistent strategy execution
- [ ] P&L matches expected performance
- [ ] Win rate > 30% (or strategy target)
- [ ] Max drawdown < 20%
- [ ] No liquidations
- [ ] Monitoring process established
- [ ] Confidence to scale

## 📞 Support Resources

### Documentation
- `README.md` - Getting started
- `IMPLEMENTATION_GUIDE.md` - Architecture details
- `QUICK_PROMPTS.md` - Usage examples
- `copilot-instructions.md` - Project rules

### API Reference
- `.github/skills/coindcx-trading/SKILL.md` - Complete API docs
- `config.py` - Configuration options
- Code docstrings - Function documentation

### Debugging
```bash
# Enable verbose logging
export LOG_LEVEL=DEBUG
python main.py --mode=test

# Check API connectivity
python -c "from src.api_client import *; c = CoinDCXClient(key, secret); print(c.get_markets())"

# View recent logs
tail -100 logs/trading_bot.log

# Search for errors
grep -i error logs/trading_bot.log | tail -20
```

---

## ✅ FINAL SIGN-OFF

I have completed:
- [ ] All setup steps
- [ ] All tests pass
- [ ] Paper trading successful
- [ ] Security best practices implemented
- [ ] Risk management verified
- [ ] Monitoring procedures established
- [ ] Emergency procedures documented

**Date Deployment Ready:** __________

**Deployed By:** __________

**Initial Amount:** $ __________

**Target Strategy:** __________

**Expected Win Rate:** __________

**Risk Per Trade:** __________

---

**Ready to deploy? ✅ Start with `python main.py --mode=live` and monitor closely!**
