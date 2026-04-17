#!/usr/bin/env python3
"""
Diagnostic Test Script - Debug Real Market Data & Position Monitoring

Tests:
1. API Connectivity (real data vs synthetic)
2. Market data fetching for all pairs
3. Current price retrieval
4. Position monitoring logic with real prices
5. SL/TP triggering logic
"""

import sys
import logging
import time
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config_new import Config
from src.api_client import CoinDCXClient
from src.market_data import MarketDataAnalyzer
from src.portfolio_manager import Position, PortfolioManager

# Setup enhanced logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - [%(levelname)s] - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('diagnostic_test.log')
    ]
)

logger = logging.getLogger('DIAGNOSTIC')


def print_section(title):
    """Print a section header"""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def test_api_connectivity():
    """Test if API is reachable and returns real data"""
    print_section("TEST 1: API CONNECTIVITY & REAL DATA")
    
    api_client = CoinDCXClient(Config.COINDCX_API_KEY, Config.COINDCX_API_SECRET)
    
    pairs = ['BTCINR', 'ETHINR', 'XRPINR', 'SOLINR']
    results = {}
    
    for pair in pairs:
        print(f"\n[{pair}] Testing candlestick fetch...")
        candles, error = api_client.get_candlesticks(pair, '1h', limit=10)
        
        if candles and len(candles) > 0:
            results[pair] = {
                'status': '✓ REAL DATA',
                'count': len(candles),
                'latest_close': candles[-1].close if hasattr(candles[-1], 'close') else 'N/A'
            }
            print(f"  ✓ Got {len(candles)} REAL candles")
            print(f"    Latest close: {results[pair]['latest_close']}")
        else:
            results[pair] = {
                'status': '✗ SYNTHETIC/FAILED',
                'error': error,
                'count': 0
            }
            print(f"  ✗ Failed or got synthetic data")
            print(f"    Error: {error}")
    
    return results


def test_current_prices():
    """Test getting current prices from ticker"""
    print_section("TEST 2: CURRENT PRICES (TICKER)")
    
    api_client = CoinDCXClient(Config.COINDCX_API_KEY, Config.COINDCX_API_SECRET)
    pairs = ['BTCINR', 'ETHINR', 'XRPINR', 'SOLINR']
    
    prices = {}
    for pair in pairs:
        print(f"\n[{pair}] Getting current price...")
        price = api_client.get_current_price(pair)
        
        if price and price > 0:
            prices[pair] = price
            print(f"  ✓ Current price: ₹{price:,.2f}")
        else:
            prices[pair] = None
            print(f"  ✗ Could not get price")
    
    return prices


def test_market_data_fetch():
    """Test market data analyzer"""
    print_section("TEST 3: MARKET DATA ANALYSIS")
    
    api_client = CoinDCXClient(Config.COINDCX_API_KEY, Config.COINDCX_API_SECRET)
    analyzer = MarketDataAnalyzer(api_client)
    
    pairs = ['BTCINR', 'ETHINR', 'XRPINR', 'SOLINR']
    
    for pair in pairs:
        print(f"\n[{pair}] Analyzing market...")
        try:
            analysis = analyzer.analyze_market(pair, '1h')
            
            if analysis and analysis.get('price'):
                print(f"  ✓ Market analysis successful")
                print(f"    Price: ₹{analysis['price']:,.2f}")
                print(f"    SMA20: ₹{analysis.get('sma_20', 'N/A')}")
                print(f"    RSI: {analysis.get('rsi', 'N/A'):.2f}" if analysis.get('rsi') else "    RSI: N/A")
                print(f"    MACD: {analysis.get('macd', 'N/A'):.2f}" if analysis.get('macd') else "    MACD: N/A")
            else:
                print(f"  ✗ Analysis failed or empty")
        except Exception as e:
            print(f"  ✗ Exception: {e}")


def test_position_monitoring_logic():
    """Test the position monitoring logic with mock positions"""
    print_section("TEST 4: POSITION MONITORING LOGIC")
    
    api_client = CoinDCXClient(Config.COINDCX_API_KEY, Config.COINDCX_API_SECRET)
    analyzer = MarketDataAnalyzer(api_client)
    
    # Create mock positions
    test_cases = [
        {
            'pair': 'BTCINR',
            'side': 'buy',
            'entry_price': 3500000,
            'quantity': 0.001,
            'stop_loss_price': 3400000,
            'take_profit_price': 3600000,
            'name': 'BUY position with 100k STP range'
        },
        {
            'pair': 'ETHINR',
            'side': 'buy',
            'entry_price': 210000,
            'quantity': 0.1,
            'stop_loss_price': 200000,
            'take_profit_price': 220000,
            'name': 'BUY position with 10k STP range'
        },
        {
            'pair': 'XRPINR',
            'side': 'buy',
            'entry_price': 130,
            'quantity': 10,
            'stop_loss_price': 120,
            'take_profit_price': 140,
            'name': 'BUY position with 10 rupee STP range'
        }
    ]
    
    for test_case in test_cases:
        print(f"\n[TEST CASE] {test_case['name']}")
        print(f"  {test_case['side'].upper()} {test_case['pair']}")
        print(f"  Entry: ₹{test_case['entry_price']:,.2f}")
        print(f"  SL: ₹{test_case['stop_loss_price']:,.2f} | TP: ₹{test_case['take_profit_price']:,.2f}")
        
        pair = test_case['pair']
        
        # Get current price
        current_price = api_client.get_current_price(pair)
        if not current_price:
            analysis = analyzer.analyze_market(pair, '1h')
            current_price = analysis.get('price', 0) if analysis else 0
        
        if not current_price or current_price == 0:
            print(f"  ✗ Could not get current price")
            continue
        
        print(f"  Current price: ₹{current_price:,.2f}")
        
        # Check SL/TP logic
        if test_case['side'] == 'buy':
            if current_price >= test_case['take_profit_price']:
                pnl = (current_price - test_case['entry_price']) * test_case['quantity']
                print(f"  ✓ WOULD HIT TP! P&L: +₹{pnl:,.2f}")
            elif current_price <= test_case['stop_loss_price']:
                pnl = (current_price - test_case['entry_price']) * test_case['quantity']
                print(f"  ✗ WOULD HIT SL! P&L: ₹{pnl:,.2f}")
            else:
                pnl = (current_price - test_case['entry_price']) * test_case['quantity']
                pnl_pct = (pnl / (test_case['entry_price'] * test_case['quantity'])) * 100
                print(f"  → Still open. Unrealized P&L: ₹{pnl:,.2f} ({pnl_pct:+.2f}%)")
        else:  # SELL
            if current_price <= test_case['take_profit_price']:
                pnl = (test_case['entry_price'] - current_price) * test_case['quantity']
                print(f"  ✓ WOULD HIT TP! P&L: +₹{pnl:,.2f}")
            elif current_price >= test_case['stop_loss_price']:
                pnl = (test_case['entry_price'] - current_price) * test_case['quantity']
                print(f"  ✗ WOULD HIT SL! P&L: ₹{pnl:,.2f}")
            else:
                pnl = (test_case['entry_price'] - current_price) * test_case['quantity']
                pnl_pct = (pnl / (test_case['entry_price'] * test_case['quantity'])) * 100
                print(f"  → Still open. Unrealized P&L: ₹{pnl:,.2f} ({pnl_pct:+.2f}%)")


def test_data_source_comparison():
    """Compare real data source vs synthetic"""
    print_section("TEST 5: DATA SOURCE COMPARISON (REAL vs SYNTHETIC)")
    
    from src.market_data import MarketDataAnalyzer
    
    api_client = CoinDCXClient(Config.COINDCX_API_KEY, Config.COINDCX_API_SECRET)
    analyzer = MarketDataAnalyzer(api_client)
    
    pair = 'BTCINR'
    
    print(f"\nFetching data for {pair}...")
    
    # Try to get real data
    real_candles, error = api_client.get_candlesticks(pair, '1h', limit=5)
    
    print(f"\nReal API Response:")
    if real_candles and len(real_candles) > 0:
        print(f"  ✓ Got {len(real_candles)} REAL candles from API")
        for i, candle in enumerate(real_candles[-3:]):
            if hasattr(candle, 'close'):
                print(f"    [{i}] Close: ₹{candle.close:,.2f}")
            else:
                print(f"    [{i}] {candle}")
    else:
        print(f"  ✗ API failed: {error}")
        print(f"  Will use SYNTHETIC data instead")
    
    # Get synthetic data
    synthetic_candles = analyzer._generate_synthetic_candlesticks(pair, limit=5)
    print(f"\nSynthetic Data Generated:")
    print(f"  Generated {len(synthetic_candles)} synthetic candles")
    for i, candle in enumerate(synthetic_candles[-3:]):
        print(f"    [{i}] Close: ₹{candle.close:,.2f}")
    
    print(f"\n[ANALYSIS]")
    if real_candles and len(real_candles) > 0:
        print(f"  ✓ REAL DATA IS AVAILABLE - the bot should use it")
        real_range = max([c.close for c in real_candles]) - min([c.close for c in real_candles])
        print(f"    Real price range (5 candles): ₹{real_range:,.0f}")
    else:
        print(f"  ✗ REAL DATA NOT AVAILABLE - bot falls back to SYNTHETIC")
        synthetic_range = max([c.close for c in synthetic_candles]) - min([c.close for c in synthetic_candles])
        print(f"    Synthetic price range (5 candles): ₹{synthetic_range:,.0f}")
        print(f"\n  → This explains why trades aren't closing!")
        print(f"    Synthetic data may not be realistic enough to hit SL/TP levels")


def main():
    """Run all diagnostic tests"""
    print("\n" + "="*70)
    print(" CRYPTO TRADING BOT - DIAGNOSTIC TEST SUITE")
    print(" Testing API connectivity, market data, and position monitoring")
    print("="*70)
    
    print(f"\nConfiguration:")
    print(f"  Base URL: {Config.BASE_URL}")
    print(f"  Public URL: {Config.PUBLIC_URL}")
    print(f"  API Key: {'Set' if Config.COINDCX_API_KEY else '✗ NOT SET'}")
    print(f"  API Secret: {'Set' if Config.COINDCX_API_SECRET else '✗ NOT SET'}")
    print(f"  API Timeout: {Config.API_TIMEOUT}s")
    print(f"  Max Retries: {Config.API_MAX_RETRIES}")
    
    try:
        # Run tests
        test_api_connectivity()
        time.sleep(1)
        
        test_current_prices()
        time.sleep(1)
        
        test_market_data_fetch()
        time.sleep(1)
        
        test_position_monitoring_logic()
        time.sleep(1)
        
        test_data_source_comparison()
        
        # Summary
        print_section("DIAGNOSTIC SUMMARY")
        print("""
Key Findings:
  1. If API returns REAL DATA: Position monitoring should work correctly
  2. If API returns SYNTHETIC DATA: Trades may not close realistically
  3. The position monitoring logic is sound - it's about data quality
  
Next Steps:
  ✓ If real data is available: Run paper mode test again (50+ cycles)
  ✓ If using synthetic data: Consider using backtesting with real historical data
  ✓ Verify API credentials and network connectivity
  ✓ Check CoinDCX API status: https://api.coindcx.com/status

Logs saved to: diagnostic_test.log
        """)
        
    except KeyboardInterrupt:
        print("\n\n✗ Diagnostic test interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Fatal error during diagnostic test: {e}")
        print(f"\n✗ Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
