#!/usr/bin/env python3
"""
Demonstration: Wallet Balance Tracking System

Shows how the bot now fetches real wallet balance on startup
instead of relying on --amount parameter.
"""

import sys
import os

# Add src to path
sys.path.insert(0, str(os.path.dirname(os.path.abspath(__file__))))

from src.config_new import Config
from src.api_client import CoinDCXClient
from src.wallet_tracker import WalletTracker

def main():
    print("\n" + "=" * 80)
    print("🏦 WALLET BALANCE TRACKER - LIVE ACCOUNT CHECK")
    print("=" * 80)
    
    # Load config
    config = Config()
    config.validate()
    
    # Create API client and wallet tracker
    api_client = CoinDCXClient(config.COINDCX_API_KEY, config.COINDCX_API_SECRET)
    wallet = WalletTracker(api_client)
    
    # Fetch wallet balance from CoinDCX
    print("\n🔄 Fetching wallet balance from CoinDCX API...")
    success, error = wallet.fetch_wallet_balance()
    
    if not success:
        print(f"❌ ERROR: {error}")
        return 1
    
    # Print wallet summary
    wallet.print_wallet_summary()
    
    # Show individual holdings
    print("\n📊 DETAILED COIN HOLDINGS:")
    print("-" * 80)
    holdings = wallet.get_all_holdings()
    for currency, coin in sorted(holdings.items()):
        print(f"  {coin}")
    
    # Test balance validation
    print("\n" + "=" * 80)
    print("💰 TRADING BALANCE VALIDATION:")
    print("-" * 80)
    
    test_amounts = [1000, 3600, 10000, 15000]
    for amount in test_amounts:
        is_valid, msg = wallet.validate_trading_balance(amount, 'TEST_PAIR')
        status = "✅" if is_valid else "❌"
        print(f"  {status} {msg}")
    
    print("\n" + "=" * 80)
    print("✅ Wallet tracking system working correctly!")
    print("=" * 80 + "\n")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
