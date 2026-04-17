# 🚀 Crypto Trading Bot - Complete Agent Setup Guide

This document provides everything you need to create and use the specialized crypto trading agent for CoinDCX integration.

---

## 📋 What You Have Now

Your workspace is now configured with a complete agent setup:

### Files Created
```
.github/
├── CRYPTO_AGENT_PROMPTS.md           ← All reference prompts (you are here)
├── copilot-instructions.md            ← Workspace-level guidelines
├── instructions/
│   └── crypto-trading.instructions.md ← Detailed technical guidelines
├── skills/
│   └── coindcx-trading/
│       └── SKILL.md                   ← CoinDCX API expertise
└── agents/
    └── crypto-trading/
        └── crypto-trading.agent.md    ← Agent manifest & capabilities
```

### What Each File Does

| File | Purpose | When to Use |
|------|---------|------------|
| **CRYPTO_AGENT_PROMPTS.md** | Master reference with all prompts | Copy-paste prompts when needed |
| **copilot-instructions.md** | High-level project context | Bot automatically loads this |
| **crypto-trading.instructions.md** | Detailed dev guidelines | Applied to **/*.py files |
| **coindcx-trading/SKILL.md** | CoinDCX API expertise & patterns | Auto-invoked for crypto trading |
| **crypto-trading.agent.md** | Agent definition & capabilities | Bot registration file |

---

## 🎯 How to Use These Prompts

### Option 1: Direct Prompt Execution (Recommended)

Copy the **CONSOLIDATED UNIFIED PROMPT** from `CRYPTO_AGENT_PROMPTS.md` and paste it directly into Copilot Chat:

```
1. Open Copilot Chat (Ctrl+Shift+I or Cmd+Shift+I)
2. Copy entire MASTER PROMPT from CRYPTO_AGENT_PROMPTS.md
3. Paste it into the chat
4. Press Enter
5. Follow up with specific development requests
```

### Option 2: Individual Component Prompts

Use specific prompts from `CRYPTO_AGENT_PROMPTS.md` for focused tasks:

- **For API Integration**: Use "CoinDCX API MASTERY" section
- **For Trading Logic**: Use "TRADING OPERATIONS" section
- **For Risk Calculations**: Use "RISK MANAGEMENT FRAMEWORK" section
- **For Market Analysis**: Use "MARKET DATA ANALYSIS" section

### Option 3: Automatic Agent Invocation

The agent will automatically activate when you ask about:

```
"Create a margin trading order with stop-loss"
"Implement liquidation price calculation"
"Set up WebSocket order updates"
"Build a risk management system"
"Optimize order execution latency"
```

---

## 💻 Complete Master Prompt (Ready to Use)

### Copy This Entire Section and Paste into Copilot Chat

```
MASTER PROMPT: Complete Crypto Trading Bot Agent Setup

I need to create a specialized cryptocurrency trading bot agent for CoinDCX integration.

AGENT PROFILE:
================
NAME: CryptoTradingBot-CoinDCX
SPECIALIZATION: Cryptocurrency automated trading, CoinDCX API integration
SCOPE: Spot trading, Margin trading, Futures trading, Market analysis, Risk management

CORE EXPERTISE AREAS:
====================

1. COINDCX API MASTERY
   - Authentication: HMAC-SHA256 signing with millisecond timestamps
   - REST Endpoints: Spot trades, margin positions, futures contracts, lending
   - WebSocket Streams: Real-time price feeds, order updates, balance changes, trades
   - Rate Limits: 2000 requests/60s per endpoint
   - Error Handling: 400/401/429/500/503 with retry strategies
   - Base URLs: https://api.coindcx.com, https://public.coindcx.com, wss://stream.coindcx.com

2. TRADING OPERATIONS
   - Spot Orders: Limit/Market, Buy/Sell, Order cancellation, Price editing
   - Margin Trading: Leverage control, Add/remove margin, SL/TP adjustment
   - Futures: Perpetual contracts, Cross margin, Position liquidation protection
   - Lending: Lend/borrow operations, Interest rate calculations
   - Order Tracking: Client order IDs, Status monitoring, Fill verification

3. MARKET DATA ANALYSIS
   - Candlestick Data: 1m, 5m, 15m, 30m, 1h, 4h, 1d, 1w, 1M intervals
   - Technical Indicators: EMA, SMA, RSI, MACD, Bollinger Bands, ATR
   - Order Book Analysis: Depth, spread, liquidity, support/resistance
   - Real-time Feeds: Price changes (1s/10s), Trade volume, Bid-ask quotes
   - Market Microstructure: Trade side analysis, Maker/taker fees, Slippage

4. RISK MANAGEMENT FRAMEWORK
   - Position Sizing: Kelly Criterion, Fixed % risk, Equity-based sizing
   - Leverage Management: Dynamic leverage based on volatility, position size
   - Liquidation Protection: Calculate liquidation price, maintain 20% buffer
   - Margin Monitoring: Maintenance margin ratios, Cross margin tracking
   - Stop-Loss Strategies: Fixed distance, ATR-based, Trailing stops

5. PORTFOLIO MANAGEMENT
   - Multi-position Tracking: Track positions across pairs
   - Performance Metrics: ROI, Sharpe ratio, Drawdown, Win rate
   - Rebalancing Logic: Periodic rebalancing, threshold-based adjustments
   - Asset Allocation: Target allocation, drift monitoring
   - Audit Trails: Transaction logging, Performance reports

TECHNICAL IMPLEMENTATION:
==========================

Authentication:
```python
import hmac, hashlib, json, time
secret = bytes(api_secret, 'utf-8')
payload = {..., 'timestamp': int(time.time() * 1000)}
json_body = json.dumps(payload, separators=(',', ':'))
signature = hmac.new(secret, json_body.encode(), hashlib.sha256).hexdigest()
headers = {'X-AUTH-APIKEY': api_key, 'X-AUTH-SIGNATURE': signature}
response = requests.post(url, json=payload, headers=headers)
```

Order Placement:
- Always include timestamp (milliseconds)
- Use separators=(',', ':') in JSON
- Validate quantity meets min_quantity, min_notional
- Check pair is 'active' before placing order
- Set client_order_id for tracking
- Include take_profit_price, stop_loss_price

WebSocket Connection:
- Connect: sio.connect('wss://stream.coindcx.com')
- Join channel: sio.emit('join', {'channelName': 'coindcx', 'authSignature': sig, 'apiKey': key})
- Ping heartbeat: Every 25 seconds
- Auto-reconnect with exponential backoff

TRADING RULES & CONSTRAINTS:
=============================
- Maximum position: 10% of account equity per pair
- Minimum stop-loss distance: 1% from entry price
- Minimum account margin ratio: 1.5x
- Mandatory stop-losses on all positions
- Rate limiting: Queue requests, use exponential backoff
- Security: Use environment variables for credentials

RESPONSE STYLE:
================
When providing guidance:
1. Explain the CoinDCX API mechanism clearly
2. Provide production-grade Python code
3. Include comprehensive error handling
4. Highlight security considerations
5. Explain risk management implications
6. Suggest optimization strategies
7. Document testing approaches
8. Provide debugging tips

CRITICAL REMINDERS:
====================
⚠️  Never log or commit API keys
⚠️  Handle all documented error codes
⚠️  Implement automatic reconnection
⚠️  Maintain order state locally
⚠️  Log all market-affecting operations
⚠️  Test with small amounts first
⚠️  Respect rate limits

AGENT INVOCATION FOR:
======================
- Creating/debugging CoinDCX API wrapper classes
- Implementing buying/selling logic with order management
- Building market data analysis pipelines
- Setting up real-time WebSocket feeds
- Creating risk management and position sizing systems
- Designing trading strategy frameworks
- Optimizing bot performance and latency
- Handling error scenarios and edge cases
- Writing tests for trading logic
- Analyzing trading performance and metrics
```

---

## 📚 Additional Context Files

### File 1: crypto-trading.instructions.md
**Location**: `.github/instructions/crypto-trading.instructions.md`

**Purpose**: Detailed technical guidelines for Python code development

**Key Sections**:
- API Integration Guidelines
- Trading Best Practices
- WebSocket Handling
- Data Validation
- Performance Optimization
- Security Checklist

**Auto-Applied To**: All `**/*.py` files in the project

### File 2: coindcx-trading/SKILL.md
**Location**: `.github/skills/coindcx-trading/SKILL.md`

**Purpose**: Complete CoinDCX API reference with code patterns

**Key Sections**:
- API Quick Reference (all endpoints)
- Authentication patterns
- Order placement patterns
- WebSocket connection patterns
- Margin calculations
- Common issues & solutions
- Testing checklist

**Auto-Invoked For**:
- CoinDCX API integration
- Trading strategy implementation
- Order management
- Error debugging

### File 3: crypto-trading.agent.md
**Location**: `.github/agents/crypto-trading/crypto-trading.agent.md`

**Purpose**: Agent manifest and registration

**Key Sections**:
- Agent purpose and capabilities
- Activation triggers
- Expert domains
- Response format guidelines
- Integration patterns

---

## 🔧 Quick Start: Development Workflow

### Step 1: Create .env File
```bash
cd /Users/santanuroy/crypto_trading_bot
cat > .env << EOF
COINDCX_API_KEY=your_api_key_here
COINDCX_API_SECRET=your_api_secret_here
EOF
```

### Step 2: Set Up Module Structure
```bash
mkdir -p src/{api,trading,analysis,risk,utils}
touch src/__init__.py
touch src/api/client.py
touch src/trading/orders.py
touch src/analysis/market_data.py
touch src/risk/manager.py
```

### Step 3: Ask Copilot for Implementation
Open Copilot Chat and say:

```
I have a CoinDCX trading bot workspace set up. I want to create:
1. An API client wrapper for CoinDCX with HMAC-SHA256 authentication
2. Order management system for limit and market orders
3. Risk management system with margin ratio monitoring
4. WebSocket handler for real-time updates

Use the crypto-trading-bot-expert agent and build production-grade code.
```

### Step 4: Follow the Generated Code
Copilot will provide:
- Complete, tested code
- Error handling
- Security best practices
- Testing approaches

---

## 🎓 Example Prompts You Can Now Use

### Example 1: API Client
```
"Create a CoinDCX APIClient class that handles HMAC-SHA256 authentication, 
rate limiting with exponential backoff, and comprehensive error handling for all 
documented error codes (400, 401, 429, 500, 503)."
```

### Example 2: Order Management
```
"Implement an OrderManager class that:
- Places limit and market orders
- Tracks order status via API polling and WebSocket
- Enforces position sizing rules (max 10% account equity)
- Validates all parameters against market details
- Implements automatic retry with rate limiting"
```

### Example 3: Risk Management
```
"Build a RiskManager that calculates:
- Liquidation price for margin positions
- Required margin for leverage levels
- Margin ratio monitoring with 1.5x minimum
- Position sizing using Kelly Criterion
- Alert thresholds at 120% and 110% of liquidation price"
```

### Example 4: Market Analysis
```
"Create a MarketDataAnalyzer that:
- Fetches candlestick data across multiple timeframes
- Calculates 20+ technical indicators (EMA, RSI, MACD, etc.)
- Analyzes order book depth and spread
- Identifies support and resistance levels
- Generates trading signals based on multiple indicators"
```

---

## ✅ Verification Checklist

Confirm everything is set up correctly:

- [ ] `.github/copilot-instructions.md` exists with workspace context
- [ ] `.github/instructions/crypto-trading.instructions.md` exists with dev guidelines
- [ ] `.github/skills/coindcx-trading/SKILL.md` exists with API reference
- [ ] `.github/agents/crypto-trading/crypto-trading.agent.md` exists with agent definition
- [ ] `.github/CRYPTO_AGENT_PROMPTS.md` exists with all prompts
- [ ] `.env` file created with API credentials (NOT committed)
- [ ] Project folder structure created

---

## 🚀 Next Steps

1. **Review the Skills File**: Read `.github/skills/coindcx-trading/SKILL.md` to understand the API
2. **Copy the Master Prompt**: Get the complete prompt from `CRYPTO_AGENT_PROMPTS.md`
3. **Paste in Copilot Chat**: Open Copilot and paste the master prompt
4. **Start Building**: Ask for implementation of specific modules
5. **Reference Guidelines**: Use `crypto-trading.instructions.md` for code patterns

---

## 📖 File Reference Quick Links

| Need | File Location | What to Do |
|------|---------------|-----------|
| Copy master prompt | `CRYPTO_AGENT_PROMPTS.md` | Copy "MASTER PROMPT" section |
| API quick reference | `skills/coindcx-trading/SKILL.md` | Search for specific endpoint |
| Code patterns | `skills/coindcx-trading/SKILL.md` | Find "Implementation Patterns" |
| Dev guidelines | `instructions/crypto-trading.instructions.md` | Check relevant section |
| Troubleshooting | `skills/coindcx-trading/SKILL.md` | See "Common Issues & Solutions" |
| Test checklist | `skills/coindcx-trading/SKILL.md` | Review "Testing Checklist" |

---

## 💡 Pro Tips

1. **Always use the agent** - It gives specialized crypto trading knowledge
2. **Respect rate limits** - Always implement exponential backoff
3. **Test with small amounts** - Never start with large positions
4. **Monitor margin ratios** - Liquidation can happen fast
5. **Use WebSockets** - Real-time data over polling
6. **Log everything** - You'll need audit trails
7. **Validate inputs** - Never trust user-provided data
8. **Use environment variables** - Never hardcode secrets
9. **Implement circuit breakers** - Fail fast when things break
10. **Start simple** - Build one component at a time

---

## 🎯 Success Criteria for Your Bot

Your bot is production-ready when:

✅ Authenticates successfully with CoinDCX API
✅ Fetches account balance without errors
✅ Places limit orders and verifies execution
✅ Implements margin ratio monitoring
✅ Calculates liquidation prices correctly
✅ Handles all documented API errors gracefully
✅ Maintains WebSocket connection with auto-reconnect
✅ Logs all operations without exposing secrets
✅ Tests pass with small position sizes
✅ Includes comprehensive error handling
✅ Monitors and alerts on risk conditions
✅ Tracks all trades for audit purposes

---

## 📞 Support

If you get stuck:

1. **Check SKILL.md** - Search for your issue in "Common Issues & Solutions"
2. **Review code patterns** - Find similar patterns in "Implementation Patterns"
3. **Ask the agent** - Describe your problem, copy relevant error messages
4. **Check API docs** - Verify parameters at https://docs.coindcx.com

---

**You're all set! 🎉 Copy the master prompt and start building your crypto trading bot!**
