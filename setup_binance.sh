#!/bin/bash
# Quick setup script - uncomment and fill in your credentials

# Binance API Keys (from https://www.binance.com/en/account/apicenter)
export BINANCE_API_KEY="your_key_here"
export BINANCE_API_SECRET="your_secret_here"

# CoinDCX API Keys (already in .env)
# export COINDCX_API_KEY="from_.env"
# export COINDCX_API_SECRET="from_.env"

echo "Environment variables set!"
echo "Now run: python test_binance_api.py"
