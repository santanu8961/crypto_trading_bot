#!/bin/bash

# WazirX API Credentials Setup Script
# Instructions: 
# 1. Get credentials from https://wazirx.com/settings/api
# 2. Replace the placeholders below with your actual credentials
# 3. Run: source setup_wazirx.sh
# 4. Test: python test_wazirx_api.py

# ⚠️  IMPORTANT SECURITY NOTES:
# - Never commit this file to git
# - Never share these credentials
# - Restrict this file permissions: chmod 600 setup_wazirx.sh
# - Use read-only API key for testing first

export WAZIRX_API_KEY="your_wazirx_api_key_here"
export WAZIRX_API_SECRET="your_wazirx_api_secret_here"

echo "✓ WazirX API credentials loaded"
echo "Ready to: python test_wazirx_api.py"
