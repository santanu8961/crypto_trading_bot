#!/usr/bin/env bash
set -euo pipefail

# santanu.sh — backup + reset trading_bot DB and .env, stop bots
# Usage: ./santanu.sh

ts=$(date +%Y%m%dT%H%M%S)
mkdir -p backups/db
DB=data/trading_bot.db

if [ -f "$DB" ]; then
  cp "$DB" "backups/db/trading_bot.db.$ts"
  echo "DB backed up to backups/db/trading_bot.db.$ts"
else
  echo "No DB file found at $DB"
fi

if [ -f .env ]; then
  cp .env "backups/db/.env.$ts"
  echo ".env backed up to backups/db/.env.$ts"
fi

# Kill processes holding the DB
pids=$(lsof -t "$DB" 2>/dev/null || true)
if [ -n "$pids" ]; then
  echo "Killing PIDs using DB: $pids"
  kill -9 $pids || true
fi

# Kill known bot processes (safe to ignore errors)
pkill -f "python .*main.py" 2>/dev/null || true
pkill -f "python .*supervisor.py" 2>/dev/null || true
pkill -f "python .*enhanced_paper_test.py" 2>/dev/null || true
sleep 1

# Remove DB and recreate clean schema
rm -f "$DB"
echo "Removed $DB"

# Activate venv if present
if [ -f venv/bin/activate ]; then
  # shellcheck disable=SC1091
  source venv/bin/activate
fi

python - <<'PY'
from src.database import Database
Database(db_path='data/trading_bot.db')
print('Created fresh DB at data/trading_bot.db')
PY

echo "SQLite tables:"
sqlite3 data/trading_bot.db ".tables" || true

ls -l data/trading_bot.db backups/db/trading_bot.db.* 2>/dev/null || true

echo "Done. To start the bot, run: source venv/bin/activate && python main.py ..."
