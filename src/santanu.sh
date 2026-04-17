#!/usr/bin/env bash
set -euo pipefail

# 1) activate virtualenv
source venv/bin/activate

# 2) safety: ensure .env exists
if [ ! -f .env ]; then
  echo ".env not found. Create .env with COINDCX_API_KEY and COINDCX_API_SECRET"
  exit 1
fi

# 3) backup .env and DB
ts=$(date +%s)
cp .env ".env.bak.$ts"
DB_PATH="data/trading_bot.db"
if [ -f "$DB_PATH" ]; then
  cp "$DB_PATH" "data/trading_bot.db.bak.$ts"
fi
echo "Backups created: .env.bak.$ts, data/trading_bot.db.bak.$ts (if present)"

# 4) live run settings
PAIRS="ETHINR,SOLINR,XRPINR"
STRATEGY="mean_reversion"
INTERVAL=60
MICRO_TP=2.5     # percent
MICRO_SL=1.0     # percent

# 5) Run live (skip confirmations). This WILL place real orders.
#    Use --skip-confirm to bypass interactive confirmations (supervisor mode).
python main.py \
  --mode=live \
  --pairs="$PAIRS" \
  --strategy="$STRATEGY" \
  --interval="$INTERVAL" \
  --micro \
  --micro-tp "$MICRO_TP" \
  --micro-sl "$MICRO_SL" \
  --skip-confirm \
  --cycles 999999 \
  --loglevel INFO