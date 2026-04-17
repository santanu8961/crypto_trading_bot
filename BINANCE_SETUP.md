# Binance API Setup Guide

## Step 1: Create Binance Account (if needed)
- Go to https://www.binance.com/en/register
- Verify email and complete KYC (ID verification)
- Add INR to your account (via P2P or bank transfer)

## Step 2: Generate API Keys
### For Testnet (SAFE - no real funds)
1. Go to https://testnet.binance.vision
2. Click "Account" 
3. Click "API Management" or "Generate API Key"
4. Copy **API Key** and **Secret Key**
5. Store securely

### For Live (REAL Trading)
1. Go to https://www.binance.com/en/account/apicenter
2. Click "+ Create API"
3. Give it a label (e.g., "Trading Bot")
4. **IMPORTANT:** Enable only needed permissions:
   - Allow Spot Trading ✓
   - Allow Reading Account Balances ✓
   - (Do NOT enable withdrawal)
5. IP Whitelist: Enter your machine's IP (or leave blank for testing)
6. Copy **API Key** and **Secret Key**
7. Store safely (NEVER commit to git!)

## Step 3: Test the Connection
```bash
# Edit the test file
nano test_binance_api.py

# Add your API keys on lines 21-22:
BINANCE_API_KEY = "your_actual_key"
BINANCE_API_SECRET = "your_actual_secret"

# Run the test
python test_binance_api.py
```

## Step 4: Understand Binance Market Pairs
- INR NOT available on Binance
- Use USDT pairs instead: BTCUSDT, ETHUSDT, etc.
- Or use Binance P2P to trade INR → USDT

### Price/Quantity Validation
Binance has different minimums per pair:
- BTCUSDT: Min 0.00001 BTC, Price 4-6 decimals
- ETHUSDT: Min 0.001 ETH, Price 2-8 decimals
- Check /api/v3/exchangeInfo for each pair

## Step 5: Integration with Your Bot
Replace CoinDCX with Binance in your trading bot:

```python
from test_binance_api import BinanceClient

# Initialize
client = BinanceClient(api_key, api_secret, "https://api.binance.com")

# Get balance
balance = client.get_balance()

# Place order
order = client.create_order(
    symbol='BTCUSDT',
    side='BUY',
    quantity='0.001',
    price='25000.00'
)
```

## Key Differences from CoinDCX

| Feature | CoinDCX | Binance |
|---------|---------|---------|
| API Trading | ❌ Restricted | ✅ Unlimited |
| INR Pairs | ✅ Yes | ❌ No |
| Price/Qty | Varies | Standardized |
| Rate Limits | 2000/min | 1200/min |
| Testnet | ❌ No | ✅ Yes |
| Docs | Basic | Excellent |
| Liquidity | Medium | Excellent |

## Troubleshooting

### "Invalid API Key" Error
- Copy/paste carefully (no spaces)
- Check if key is from correct environment (testnet vs live)
- Regenerate key if unsure

### "Signature Error"
- Verify API Secret is correct
- Check system clock is synced
- Use timestamp with milliseconds

### "Order Rejected"
- Verify quantity meets minimums
- Check price is within valid range
- Ensure enough balance

## Next Steps
1. Test balance retrieval ✓
2. Test order validation ✓
3. Place actual test order ✓
4. Adapt your bot code
5. Paper trading mode first
6. Live trading when confident

## Security Best Practices
- ✅ Use Testnet first
- ✅ Enable IP whitelist
- ✅ Use read-only keys for balances if possible
- ✅ Store keys in .env file
- ✅ Never commit credentials to git
- ✅ Rotate keys periodically
- ✅ Use minimal permissions needed

## Resources
- Binance API Docs: https://binance-docs.github.io/apidocs/
- Binance Testnet: https://testnet.binance.vision
- Interactive API tool: https://binance-docs.github.io/apidocs-examples/

---

Ready to test? Run: `python test_binance_api.py`
