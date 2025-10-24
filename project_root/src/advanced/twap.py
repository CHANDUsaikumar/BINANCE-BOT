"""
Simulated TWAP (Time-Weighted Average Price) order executor.
Splits a large order into smaller slices distributed over time.
"""

import argparse
import json
import sys
import os
import time
from datetime import datetime
from typing import List, Dict, Any

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils import (
    validate_symbol,
    validate_side,
    validate_quantity,
    validate_price,
    log_info,
    log_error,
)
from limit_orders import place_limit_order


def generate_twap_schedule(symbol: str, side: str, total_quantity: float, slices: int) -> List[Dict[str, Any]]:
    """
    Split the total quantity into nearly equal slices.
    Keeps the final slice as a remainder to ensure the totals match.
    """
    base_quantity = round(total_quantity / slices, 8)
    schedule: List[Dict[str, Any]] = []
    distributed = 0.0

    for idx in range(slices):
        if idx == slices - 1:
            quantity = round(total_quantity - distributed, 8)
        else:
            quantity = base_quantity
            distributed += base_quantity

        schedule.append(
            {
                "sequence": idx + 1,
                "symbol": symbol.upper(),
                "side": side.upper(),
                "quantity": quantity,
                "planned_time": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            }
        )

    return schedule


def execute_twap_schedule(
    schedule: List[Dict[str, Any]],
    interval_seconds: int,
    price: float | None,
    time_in_force: str,
    dry_run: bool,
    wait_between_slices: bool,
) -> List[Dict[str, Any]]:
    """
    Iterate through the schedule, emitting or placing each slice.
    """
    results: List[Dict[str, Any]] = []

    for index, slice_info in enumerate(schedule):
        payload = {
            "symbol": slice_info["symbol"],
            "side": slice_info["side"],
            "quantity": slice_info["quantity"],
            "timeInForce": time_in_force,
            "price": price,
        }

        try:
            if dry_run:
                log_info("TWAP slice (dry run)", payload=payload)
                results.append({"status": "dry_run", "payload": payload})
            else:
                if price is None:
                    raise ValueError("price is required for live TWAP orders")
                response = place_limit_order(
                    slice_info["symbol"],
                    slice_info["side"],
                    slice_info["quantity"],
                    price,
                    time_in_force=time_in_force,
                    dry_run=False,
                )
                results.append({"status": "submitted", "payload": payload, "response": response})

            if wait_between_slices and index < len(schedule) - 1 and interval_seconds > 0:
                time.sleep(interval_seconds)

        except Exception as exc:  # noqa: BLE001
            log_error("TWAP slice failed", error=str(exc), payload=payload)
            results.append({"status": "error", "payload": payload, "error": str(exc)})
            break

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate a TWAP strategy over Binance Futures limit orders.")
    parser.add_argument("symbol", help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float, help="Total order quantity")
    parser.add_argument("--slices", type=int, default=5, help="Number of slices to split the order into (default: 5)")
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="Seconds to wait between slices when --wait is supplied (default: 60)",
    )
    parser.add_argument("--price", type=float, help="Limit price to use for each slice")
    parser.add_argument("--time-in-force", default="GTC", help="Binance timeInForce value (default: GTC)")
    parser.add_argument(
        "--wait",
        action="store_true",
        help="Sleep between slices to match the requested interval",
    )
    parser.add_argument(
        "--no-dry-run",
        action="store_true",
        help="Actually send orders (requires valid API integration in limit_orders.py)",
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
        print("❌ Total quantity must be positive.")
        return
    if args.slices <= 0:
        print("❌ Number of slices must be greater than zero.")
        return
    if args.price is not None and not validate_price(args.price):
        print("❌ Price must be positive whenever provided.")
        return
    if args.interval < 0:
        print("❌ Interval must be zero or positive.")
        return

    dry_run = not args.no_dry_run
    if not dry_run and args.price is None:
        print("❌ Provide --price when running without dry-run.")
        return

    schedule = generate_twap_schedule(args.symbol, args.side, args.quantity, args.slices)
    results = execute_twap_schedule(
        schedule,
        interval_seconds=args.interval,
        price=args.price,
        time_in_force=args.time_in_force,
        dry_run=dry_run,
        wait_between_slices=args.wait,
    )
    print(json.dumps({"dry_run": dry_run, "results": results}, indent=2))


if __name__ == "__main__":
    main()