#!/usr/bin/env python3
"""
Test the updated order creation with proper formatting
"""

import sys
sys.path.insert(0, '.')

from src.api_client import CoinDCXClient
from src.config import Config
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(".env"))
api_key = os.getenv("COINDCX_API_KEY", "").strip()
api_secret = os.getenv("COINDCX_API_SECRET", "").strip()

if not api_key or not api_secret:
    print("ERROR: No credentials")
    exit(1)

client = CoinDCXClient(api_key, api_secret)

print("Testing order creation with updated api_client...")
print("=" * 70 + "\n")

# Test with small quantity (should work now with string formatting)
for qty in [0.000071, 0.000099, 0.000100]:
    print(f"\nTesting qty={qty}...")
    
    order_result, error = client.create_limit_order(
        side='buy',
        market='BTCINR',
        price=7043675,
        quantity=qty,
        client_order_id=f"test-{str(qty).replace('.', '_')}"
    )
    
    if error:
        print(f"  ❌ Error: {error}")
    else:
        print(f"  ✅ Success: {order_result}")
        break
