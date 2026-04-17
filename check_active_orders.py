#!/usr/bin/env python3
"""Quick test to see what active orders exist on CoinDCX"""

import sys
import os
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent))

from src.api_client import CoinDCXClient
from src.config_new import Config

config = Config()
client = CoinDCXClient(config.COINDCX_API_KEY, config.COINDCX_API_SECRET)

pairs = ['BTCINR', 'ETHINR', 'XRPINR', 'SOLINR']

print("\n" + "="*70)
print("ACTIVE ORDERS ON COINDCX")
print("="*70)

for pair in pairs:
    orders, err = client.get_active_orders(pair)
    print(f"\n{pair}:")
    if orders:
        print(f"  Found {len(orders)} order(s)")
        for i, order in enumerate(orders):
            print(f"\n  Order {i+1}:")
            if isinstance(order, dict):
                for key, value in order.items():
                    print(f"    {key}: {value}")
            elif isinstance(order, str):
                print(f"    (String): {order}")
            else:
                print(f"    (Type: {type(order).__name__}): {order}")
    else:
        print(f"  No active orders (Error: {err})")

print("\n" + "="*70)
