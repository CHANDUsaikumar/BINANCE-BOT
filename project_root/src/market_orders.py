# src/market_orders.py
"""
Simulated Binance Futures Market Order CLI (dry-run safe)
"""

import argparse
import json
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils import (
    validate_symbol,
    validate_side,
    validate_quantity,
    log_info,
    log_error,
)

def place_market_order(symbol: str, side: str, quantity: float, dry_run: bool = True):
    """
    Simulate a Binance Futures Market Order.
    Replace with real SDK call later (Binance Futures API).
    """
    order_payload = {
        "symbol": symbol.upper(),
        "side": side.upper(),
        "type": "MARKET",
        "quantity": quantity,
    }

    if dry_run:
        log_info("Market order (dry run)", payload=order_payload)
        print("💡 Dry-run: order not actually sent!")
        return {"status": "dry_run", "payload": order_payload}

    # When ready to use real API, integrate here
    try:
        # response = client.futures_create_order(**order_payload)
        response = {"status": "success", "orderId": 123456}  # placeholder
        log_info("Market order placed", payload=order_payload, response=response)
        return response
    except Exception as e:
        log_error("Error placing market order", error=str(e), payload=order_payload)
        raise


def main():
    parser = argparse.ArgumentParser(description="Place a Binance Futures market order")
    parser.add_argument("symbol", help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float, help="Order quantity")
    parser.add_argument(
        "--no-dry-run",
        action="store_true",
        help="Actually send order (requires API integration)",
    )
    args = parser.parse_args()

    # --- validations ---
    if not validate_symbol(args.symbol):
        print("❌ Invalid symbol format (e.g., BTCUSDT).")
        return
    if not validate_side(args.side):
        print("❌ Side must be BUY or SELL.")
        return
    if not validate_quantity(args.quantity):
        print("❌ Quantity must be a positive number.")
        return

    # --- place order ---
    dry_run = not args.no_dry_run
    result = place_market_order(args.symbol, args.side, args.quantity, dry_run)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()