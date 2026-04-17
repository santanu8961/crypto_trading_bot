# WazirX API Setup & Integration Guide

**WazirX:** Leading Indian crypto exchange (owned by Binance, regulated, trusted)

---

## Quick Facts

| Feature | Details |
|---------|---------|
| **Website** | https://wazirx.com |
| **API** | REST + WebSocket |
| **Best For** | INR trading pairs (BTCINR, ETHINR, etc.) |
| **Rate Limit** | 1000 requests/10 minutes |
| **Authentication** | API Key + Secret (HMAC-SHA256) |
| **Trading Pairs** | 200+ pairs (INR native) |
| **Liquidity** | Excellent (second largest Indian exchange) |
| **Fees** | 0.2% maker, 0.2% taker |

---

## Step 1: Create WazirX Account

### 1.1 Sign Up
```
1. Go to: https://wazirx.com/invite/q7t8d6p
2. Enter email
3. Create strong password
4. Verify email
```

### 1.2 Complete KYC Verification
```
Required documents:
- ID (Aadhar/PAN/Passport)
- Proof of address (Recent bank statement/utility bill)
- Selfie with ID

Timeline: Usually 1-2 hours
Status: Check in Dashboard → KYC Status
```

### 1.3 Verify Payment Methods
```
To convert INR ↔ Crypto:
1. Add bank account
2. Link UPI (for faster transfers)
3. Verify with test transfer
```

---

## Step 2: Generate API Keys

### 2.1 Create API Key

```
1. Log in to WazirX
2. Go to: Settings → API
3. Click "Create New API Key"
4. Label: "Trading Bot"
5. Select permissions:
   ✓ Enable Trading
   ✓ Enable Spot Trading
   ✓ Read Account Balance
   Leave disabled: Withdraw Funds (for security)
6. Generate Key and Secret
```

### 2.2 Security Best Practices

```
⚠️ IMPORTANT:
- API Secret is shown ONLY ONCE (copy immediately)
- Store in .env file (NEVER in code)
- Restrict IP addresses (if possible)
- Set daily withdrawal limit to 0
- Use Read-Only key for testing first
```

### 2.3 Store Credentials

Create/Update `setup_wazirx.sh`:
```bash
#!/bin/bash

# WazirX API Credentials (from API Management page)
export WAZIRX_API_KEY="your_api_key_here"
export WAZIRX_API_SECRET="your_api_secret_here"

echo "WazirX credentials loaded ✓"
```

**Usage:**
```bash
chmod +x setup_wazirx.sh
source setup_wazirx.sh
python test_wazirx_api.py
```

---

## Step 3: API Overview

### Base URLs
```
REST API:   https://api.wazirx.com
WebSocket:  wss://stream.wazirx.com
Public API: https://api.wazirx.com/api/v2  (no auth)
```

### Authentication Headers
```python
import hmac
import hashlib
import json
import time

# Create HMAC-SHA256 signature
secret_bytes = bytes(api_secret, encoding='utf-8')
json_body = json.dumps(payload, separators=(',', ':'))
timestamp = int(time.time() * 1000)

# Add timestamp to payload
payload['timestamp'] = timestamp

# Create signature
signature = hmac.new(
    secret_bytes, 
    json.dumps(payload, separators=(',', ':')).encode(), 
    hashlib.sha256
).hexdigest()

# Headers
headers = {
    'X-API-KEY': api_key,
    'X-API-SIGNATURE': signature,
    'Content-Type': 'application/json'
}
```

### Key Endpoints

#### 1. Get Account Balance
```python
POST /api/v2/users/balances
Parameters: timestamp, sapi

Response:
{
    "status": "success",
    "balances": [
        {
            "asset": "BTC",
            "free": "0.5",
            "locked": "0.1",
            "btcValue": "21500"
        },
        {
            "asset": "INR",
            "free": "50000",
            "locked": "10000"
        }
    ]
}
```

#### 2. Get Market Pairs
```python
GET /api/v2/market/pairs (NO AUTH NEEDED)

Response:
{
    "pairs": [
        {
            "baseAsset": "BTC",
            "quoteAsset": "INR",
            "baseAssetPrecision": 8,
            "quoteAssetPrecision": 2,
            "filters": {
                "PRICE_FILTER": {
                    "min": "10000",
                    "max": "9999999999"
                },
                "LOT_SIZE": {
                    "minQty": "0.00001",
                    "stepSize": "0.00001"
                }
            }
        }
    ]
}
```

#### 3. Place Order
```python
POST /api/v2/orders/create

Parameters:
{
    "symbol": "BTCINR",
    "side": "buy",
    "type": "limit",
    "timeInForce": "GTC",
    "quantity": "0.001",
    "price": "3500000",
    "timestamp": 1234567890000
}

Response:
{
    "status": "success",
    "orderId": "12345678",
    "symbol": "BTCINR",
    "price": "3500000",
    "executedQty": "0",
    "origQty": "0.001",
    "fills": []
}
```

#### 4. Get Active Orders
```python
POST /api/v2/orders/openOrders

Parameters:
{
    "symbol": "BTCINR",
    "timestamp": 1234567890000
}

Response:
{
    "status": "success",
    "orders": [
        {
            "orderId": "12345678",
            "symbol": "BTCINR",
            "side": "buy",
            "price": "3500000",
            "quantity": "0.001",
            "executedQty": "0",
            "status": "open",
            "timestamp": 1234567890000
        }
    ]
}
```

#### 5. Cancel Order
```python
POST /api/v2/orders/cancel

Parameters:
{
    "symbol": "BTCINR",
    "orderId": "12345678",
    "timestamp": 1234567890000
}

Response:
{
    "status": "success",
    "orderId": "12345678",
    "symbol": "BTCINR"
}
```

---

## Step 4: Common INR Trading Pairs

```
Popular pairs on WazirX:
- BTCINR    (Bitcoin)
- ETHINR    (Ethereum)
- LTCINR    (Litecoin)
- RIPPLEINR (Ripple/XRP)
- SOLINR    (Solana)
- ADAINR    (Cardano)
- DOGEINR   (Dogecoin)
- BNBINR    (Binance Coin)

Min quantities vary per pair (check market/pairs endpoint)
```

---

## Step 5: Test Your Connection

```bash
# 1. Load credentials
source setup_wazirx.sh

# 2. Run test script
python test_wazirx_api.py

# 3. Expected output:
   ✓ Connected to WazirX
   ✓ Got balances successfully
   ✓ Market pairs loaded
   ✓ Ready for trading
```

---

## WazirX vs Competitors

### Compared to CoinDCX
```
WazirX Advantages:
✓ Owned by Binance (better security)
✓ Higher liquidity
✓ Better mobile app
✓ More trading pairs
✓ API works reliably
✓ Better support

CoinDCX Advantages:
✓ Lower fees (0.1% vs 0.2%)
✓ Local company
```

### Compared to Binance
```
WazirX Advantages:
✓ Native INR pairs (no USDT conversion)
✓ Lower INR withdrawal fees
✓ Faster INR deposits (UPI)
✓ Local support in Hindi

Binance Advantages:
✓ Higher liquidity overall
✓ More pairs available
✓ Lower fees (0.1%)
✓ Better for international trading
```

---

## Troubleshooting

### Issue: 401 Unauthorized
```
Check:
✓ API key is correct (no spaces, exact copy)
✓ API secret is correct
✓ Signature calculation is correct
✓ Headers have X-API-KEY and X-API-SIGNATURE
```

### Issue: 400 Bad Request
```
Check:
✓ Symbol exists (use exact format: BTCINR)
✓ Quantity >= min quantity for pair
✓ Price is within allowed range
✓ Timestamp is recent (within 5 seconds)
```

### Issue: 429 Rate Limited
```
Solution:
✓ Add delay between requests (100ms)
✓ Use request queue
✓ Implement exponential backoff
✓ Rate limit: 1000 req/10 min
```

### Issue: WebSocket Connection Failed
```
Check:
✓ Using wss:// (not ws://)
✓ Firewall allows WebSocket
✓ Server is wss://stream.wazirx.com
✓ Implement auto-reconnect with backoff
```

---

## Integration Steps

### 1. Basic Connection
```python
import os
import hmac
import hashlib
import json
import time
import requests

api_key = os.getenv('WAZIRX_API_KEY')
api_secret = os.getenv('WAZIRX_API_SECRET')

# Get balances
payload = {"timestamp": int(time.time() * 1000)}
# Create signature and request...
```

### 2. Create Order
```python
order_payload = {
    "symbol": "BTCINR",
    "side": "buy",
    "type": "limit",
    "quantity": "0.001",
    "price": "3500000",
    "timestamp": int(time.time() * 1000)
}
# Sign and POST to /api/v2/orders/create
```

### 3. Monitor Position
```python
# Check active orders
# Get balance updates from WebSocket
# Calculate P&L
# Manage stops and limits
```

---

## Security Checklist

- [ ] API keys stored in .env (not in code)
- [ ] USE READ-ONLY key for testing
- [ ] Set API withdrawal limit to 0
- [ ] Whitelist IP addresses (if available)
- [ ] Use strong passwords
- [ ] Enable 2FA on account
- [ ] Never log API keys
- [ ] Rotate keys every 3 months
- [ ] Monitor account activity regularly
- [ ] Set rate limit alerts

---

## Fee Structure

```
Maker Fee:  0.2%
Taker Fee:  0.2%

INR Withdrawal: 0 (free)
Crypto Withdrawal: Variable (e.g., 0.0005 BTC for Bitcoin)

Volume discounts available for high-volume traders
```

---

## Support & Documentation

- **API Docs:** https://docs.wazirx.com
- **Support:** https://support.wazirx.com
- **Status:** https://status.wazirx.com
- **Community:** https://discord.gg/wazirx

---

## Next Steps

1. **Complete KYC** (if not done yet)
2. **Create API key** with Trading permission
3. **Save credentials** in setup_wazirx.sh
4. **Run test script** → test_wazirx_api.py
5. **Start trading** (when ready)

Ready to test? Run: `python test_wazirx_api.py`
