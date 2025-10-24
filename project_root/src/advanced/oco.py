# src/advanced/oco.py
"""
Simulated Binance Futures OCO (One Cancels the Other) Order (dry-run safe)
"""

import argparse
import json
import os
import sys

# --- make sure project_root is visible ---
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# now import utilities safely
from src.utils import (
    validate_symbol,
    validate_side,
    validate_quantity,
    validate_price,
    log_info,
    log_error,
)


def place_oco_order(symbol: str, side: str, quantity: float, take_profit: float, stop_price: float, stop_limit: float, dry_run=True):
    """
    Simulate an OCO (One-Cancels-the-Other) Order.
    """
    order_payload = {
        "symbol": symbol.upper(),
        "side": side.upper(),
        "type": "OCO",
        "quantity": quantity,
        "takeProfit": take_profit,
        "stopPrice": stop_price,
        "stopLimit": stop_limit,
        "timeInForce": "GTC",
    }

    if dry_run:
        log_info("OCO order (dry run)", payload=order_payload)
        print("💡 Dry-run: OCO order simulated!")
        return {"status": "dry_run", "payload": order_payload}

    try:
        # Placeholder for real Binance API integration
        response = {"status": "success", "ocoId": 200002}
        log_info("OCO order placed", payload=order_payload, response=response)
        return response
    except Exception as e:
        log_error("Error placing OCO order", error=str(e), payload=order_payload)
        raise


def main():
    parser = argparse.ArgumentParser(description="Simulate a One-Cancels-the-Other (OCO) order")
    parser.add_argument("symbol")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float)
    parser.add_argument("take_profit", type=float, help="Take-profit price")
    parser.add_argument("stop_price", type=float, help="Stop trigger price")
    parser.add_argument("stop_limit", type=float, help="Stop-limit execution price")
    parser.add_argument("--no-dry-run", action="store_true")
    args = parser.parse_args()

    # --- validations ---
    if not validate_symbol(args.symbol):
        print("❌ Invalid symbol.")
        return
    if not validate_side(args.side):
        print("❌ Side must be BUY or SELL.")
        return
    if not validate_quantity(args.quantity):
        print("❌ Quantity must be positive.")
        return
    if not all(validate_price(p) for p in [args.take_profit, args.stop_price, args.stop_limit]):
        print("❌ Prices must be positive.")
        return

    dry_run = not args.no_dry_run
    result = place_oco_order(args.symbol, args.side, args.quantity, args.take_profit, args.stop_price, args.stop_limit, dry_run)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()