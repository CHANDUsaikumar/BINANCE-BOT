"""
Simulated Grid Trading CLI.
Creates staggered buy-low/sell-high limit orders across a price band.
"""
import argparse
import json
import os
import sys
from typing import List, Dict, Any

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils import (
    validate_symbol,
    validate_quantity,
    validate_price,
    log_info,
    log_error,
)
from limit_orders import place_limit_order


def generate_grid_schedule(
    symbol: str,
    quantity_per_order: float,
    lower_price: float,
    upper_price: float,
    levels: int,
) -> Dict[str, List[Dict[str, Any]]]:
    price_span = upper_price - lower_price
    step = round(price_span / levels, 8)
    buys: List[Dict[str, Any]] = []
    sells: List[Dict[str, Any]] = []

    for idx in range(levels):
        buy_price = round(lower_price + step * idx, 8)
        sell_price = round(upper_price - step * idx, 8)

        buys.append(
            {
                "sequence": idx + 1,
                "side": "BUY",
                "symbol": symbol.upper(),
                "price": buy_price,
                "quantity": quantity_per_order,
            }
        )
        sells.append(
            {
                "sequence": idx + 1,
                "side": "SELL",
                "symbol": symbol.upper(),
                "price": sell_price,
                "quantity": quantity_per_order,
            }
        )

    return {"buy_orders": buys, "sell_orders": sells}


def execute_grid_schedule(
    orders: List[Dict[str, Any]],
    time_in_force: str,
    dry_run: bool,
) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []

    for order in orders:
        payload = {
            "symbol": order["symbol"],
            "side": order["side"],
            "quantity": order["quantity"],
            "price": order["price"],
            "timeInForce": time_in_force,
        }
        try:
            if dry_run:
                log_info("Grid order (dry run)", payload=payload)
                results.append({"status": "dry_run", "payload": payload})
            else:
                response = place_limit_order(
                    order["symbol"],
                    order["side"],
                    order["quantity"],
                    order["price"],
                    time_in_force=time_in_force,
                    dry_run=False,
                )
                results.append({"status": "submitted", "payload": payload, "response": response})
        except Exception as exc:  # noqa: BLE001
            log_error("Grid order failed", error=str(exc), payload=payload)
            results.append({"status": "error", "payload": payload, "error": str(exc)})
            break
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate a grid strategy with staggered limit orders.")
    parser.add_argument("symbol", help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("quantity", type=float, help="Quantity per grid order")
    parser.add_argument("lower_price", type=float, help="Lower bound of the grid range")
    parser.add_argument("upper_price", type=float, help="Upper bound of the grid range")
    parser.add_argument("--levels", type=int, default=5, help="Number of buy/sell levels (default: 5)")
    parser.add_argument("--time-in-force", default="GTC", help="Binance timeInForce value (default: GTC)")
    parser.add_argument(
        "--no-dry-run",
        action="store_true",
        help="Actually send orders (requires live integration in limit_orders.py)",
    )
    args = parser.parse_args()

    if not validate_symbol(args.symbol):
        print("❌ Invalid symbol format (e.g., BTCUSDT).")
        return
    if not validate_quantity(args.quantity):
        print("❌ Quantity must be positive.")
        return
    if not validate_price(args.lower_price) or not validate_price(args.upper_price):
        print("❌ Prices must be positive.")
        return
    if args.upper_price <= args.lower_price:
        print("❌ Upper price must be greater than lower price.")
        return
    if args.levels <= 0:
        print("❌ Levels must be greater than zero.")
        return

    dry_run = not args.no_dry_run
    schedule = generate_grid_schedule(
        args.symbol,
        args.quantity,
        args.lower_price,
        args.upper_price,
        args.levels,
    )

    results = {
        "dry_run": dry_run,
        "buy_results": execute_grid_schedule(schedule["buy_orders"], args.time_in_force, dry_run),
        "sell_results": execute_grid_schedule(schedule["sell_orders"], args.time_in_force, dry_run),
    }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()