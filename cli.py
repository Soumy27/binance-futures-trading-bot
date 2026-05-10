#!/usr/bin/env python3
"""
CLI Entry Point — Binance Futures Testnet Trading Bot

Provides a command-line interface for placing MARKET, LIMIT, and STOP_LIMIT
orders on Binance Futures Testnet (USDT-M).

Usage examples:
    # Market order
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

    # Limit order
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

    # Stop-Limit order (bonus)
    python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 99000 --stop-price 99500
"""

import argparse
import sys

from bot.logging_config import setup_logging
from bot.validators import validate_all, ValidationError
from bot.client import BinanceClient, BinanceClientError, NetworkError
from bot.orders import place_order


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot — Place MARKET, LIMIT, and STOP_LIMIT orders.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit SELL:
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

  Stop-Limit SELL:
    python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 99000 --stop-price 99500
        """,
    )

    parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol (e.g. BTCUSDT, ETHUSDT)",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
        help="Order type: MARKET, LIMIT, or STOP_LIMIT",
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        help="Order quantity (e.g. 0.001)",
    )
    parser.add_argument(
        "--price", "-p",
        default=None,
        help="Limit price (required for LIMIT and STOP_LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        default=None,
        help="Stop trigger price (required for STOP_LIMIT orders)",
    )

    return parser


def main():
    """Main entry point for the trading bot CLI."""
    # Set up logging
    logger = setup_logging()

    # Parse arguments
    parser = build_parser()
    args = parser.parse_args()

    logger.info("=" * 55)
    logger.info("Trading Bot CLI started")
    logger.info("=" * 55)

    # ── Step 1: Validate inputs ───────────────────────────────────────────
    try:
        validated = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"\n  ✗ VALIDATION ERROR: {exc}\n")
        sys.exit(1)

    # ── Step 2: Initialise client ─────────────────────────────────────────
    client = BinanceClient()

    # Quick connectivity check
    if not client.ping():
        print("\n  ✗ Cannot reach Binance Futures Testnet. Check your network.\n")
        sys.exit(1)

    # ── Step 3: Place the order ───────────────────────────────────────────
    try:
        response = place_order(
            client=client,
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
            stop_price=validated["stop_price"],
        )
    except (BinanceClientError, NetworkError):
        # Error already logged and printed in place_order
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        print(f"\n  ✗ UNEXPECTED ERROR: {exc}\n")
        sys.exit(1)

    logger.info("Trading Bot CLI finished successfully.")


if __name__ == "__main__":
    main()
