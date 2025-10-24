# src/limit_orders.py
"""
Simulated Binance Futures Limit Order CLI (dry-run safe)
"""

import argparse
import json
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils import (
    validate_symbol,
    validate_side,
    validate_quantity,
    validate_price,
    log_info,
    log_error,
)


def place_limit_order(symbol: str, side: str, quantity: float, price: float, time_in_force="GTC", dry_run=True):
    """
    Simulate placing a Binance Futures Limit Order.
    Replace with real API call later.
    """
    order_payload = {
        "symbol": symbol.upper(),
        "side": side.upper(),
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }

    if dry_run:
        log_info("Limit order (dry run)", payload=order_payload)
        print("💡 Dry-run: order not actually sent!")
        return {"status": "dry_run", "payload": order_payload}

    try:
        # In real implementation, integrate Binance SDK/API call here
        response = {"status": "success", "orderId": 789012}  # placeholder
        log_info("Limit order placed", payload=order_payload, response=response)
        return response
    except Exception as e:
        log_error("Error placing limit order", error=str(e), payload=order_payload)
        raise


def main():
    parser = argparse.ArgumentParser(description="Place a Binance Futures limit order")
    parser.add_argument("symbol", help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float, help="Order quantity")
    parser.add_argument("price", type=float, help="Limit price")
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
        print("❌ Quantity must be positive.")
        return
    if not validate_price(args.price):
        print("❌ Price must be positive.")
        return

    dry_run = not args.no_dry_run
    result = place_limit_order(args.symbol, args.side, args.quantity, args.price, dry_run=dry_run)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()