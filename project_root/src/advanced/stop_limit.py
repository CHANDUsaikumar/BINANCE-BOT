# src/advanced/stop_limit.py
"""
Simulated Binance Futures Stop-Limit Order (dry-run)
"""
import argparse
import json
import os
import sys

# --- make sure "project_root" is visible to Python ---
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# now you can import via the src package
from src.utils import (
    validate_symbol,
    validate_side,
    validate_quantity,
    validate_price,
    log_info,
    log_error,
)

def place_stop_limit_order(symbol: str, side: str, quantity: float, stop_price: float, limit_price: float, dry_run=True):
    """
    Simulate placing a Stop-Limit Order.
    """
    order_payload = {
        "symbol": symbol.upper(),
        "side": side.upper(),
        "type": "STOP_LIMIT",
        "quantity": quantity,
        "stopPrice": stop_price,
        "limitPrice": limit_price,
        "timeInForce": "GTC",
    }

    if dry_run:
        log_info("Stop-Limit order (dry run)", payload=order_payload)
        print("💡 Dry-run: order not actually sent!")
        return {"status": "dry_run", "payload": order_payload}

    try:
        # Real API integration placeholder
        response = {"status": "success", "orderId": 100001}
        log_info("Stop-Limit order placed", payload=order_payload, response=response)
        return response
    except Exception as e:
        log_error("Error placing Stop-Limit order", error=str(e), payload=order_payload)
        raise


def main():
    parser = argparse.ArgumentParser(description="Place a Stop-Limit order (dry-run safe)")
    parser.add_argument("symbol", help="Trading pair symbol, e.g., BTCUSDT")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float, help="Order quantity")
    parser.add_argument("stop_price", type=float, help="Stop trigger price")
    parser.add_argument("limit_price", type=float, help="Limit execution price")
    parser.add_argument("--no-dry-run", action="store_true", help="Actually send order (requires API integration)")
    args = parser.parse_args()

    # validations
    if not validate_symbol(args.symbol):
        print("❌ Invalid symbol.")
        return
    if not validate_side(args.side):
        print("❌ Side must be BUY or SELL.")
        return
    if not validate_quantity(args.quantity):
        print("❌ Quantity must be positive.")
        return
    if not validate_price(args.stop_price) or not validate_price(args.limit_price):
        print("❌ Stop and limit prices must be positive.")
        return

    dry_run = not args.no_dry_run
    result = place_stop_limit_order(args.symbol, args.side, args.quantity, args.stop_price, args.limit_price, dry_run)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()