"""
Order Placement Module

Contains the high-level logic for placing MARKET, LIMIT, and STOP_LIMIT
orders on Binance Futures Testnet (USDT-M).
"""

import logging
from typing import Any, Dict, Optional

from bot.client import BinanceClient, BinanceClientError, NetworkError

logger = logging.getLogger("trading_bot")


def _build_order_params(symbol, side, order_type, quantity, price=None, stop_price=None, time_in_force="GTC"):
    """Build the parameter dict for the Binance order endpoint."""
    api_type_map = {"MARKET": "MARKET", "LIMIT": "LIMIT", "STOP_LIMIT": "STOP"}

    params = {
        "symbol": symbol,
        "side": side,
        "type": api_type_map.get(order_type, order_type),
        "quantity": str(quantity),
    }

    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is not None:
            params["price"] = str(price)
        params["timeInForce"] = time_in_force

    if order_type == "STOP_LIMIT" and stop_price is not None:
        params["stopPrice"] = str(stop_price)

    return params


def print_order_summary(symbol, side, order_type, quantity, price=None, stop_price=None):
    """Print a human-readable summary of the order request before sending."""
    print("\n" + "=" * 55)
    print("  ORDER REQUEST SUMMARY")
    print("=" * 55)
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Order Type  : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price is not None:
        print(f"  Price       : {price}")
    if stop_price is not None:
        print(f"  Stop Price  : {stop_price}")
    print("=" * 55)


def print_order_response(response):
    """Print a human-readable summary of the API response."""
    print("\n" + "-" * 55)
    print("  ORDER RESPONSE")
    print("-" * 55)
    print(f"  Order ID    : {response.get('orderId', 'N/A')}")
    print(f"  Status      : {response.get('status', 'N/A')}")
    print(f"  Symbol      : {response.get('symbol', 'N/A')}")
    print(f"  Side        : {response.get('side', 'N/A')}")
    print(f"  Type        : {response.get('type', 'N/A')}")
    print(f"  Orig Qty    : {response.get('origQty', 'N/A')}")
    print(f"  Executed Qty: {response.get('executedQty', 'N/A')}")
    print(f"  Avg Price   : {response.get('avgPrice', 'N/A')}")
    if response.get("price"):
        print(f"  Price       : {response.get('price')}")
    if response.get("stopPrice"):
        print(f"  Stop Price  : {response.get('stopPrice')}")
    print(f"  Time        : {response.get('updateTime', 'N/A')}")
    print("-" * 55)


def place_order(client, symbol, side, order_type, quantity, price=None, stop_price=None):
    """
    Place an order on Binance Futures Testnet.

    Prints request summary, sends order, prints response.
    Returns API response dict on success.
    Raises BinanceClientError or NetworkError on failure.
    """
    print_order_summary(symbol, side, order_type, quantity, price, stop_price)

    params = _build_order_params(symbol, side, order_type, quantity, price, stop_price)

    logger.info("Placing %s %s order: %s %s @ %s", side, order_type, quantity, symbol, price if price else "MARKET")
    logger.debug("Order parameters: %s", params)

    try:
        response = client._request("POST", "/fapi/v1/order", params=params)
    except BinanceClientError as exc:
        logger.error("Order failed — API error: %s", exc)
        print(f"\n  ✗ ORDER FAILED: {exc.message} (code: {exc.error_code})")
        raise
    except NetworkError as exc:
        logger.error("Order failed — network error: %s", exc)
        print(f"\n  ✗ ORDER FAILED: Network error — {exc}")
        raise

    logger.info("Order placed — orderId=%s, status=%s", response.get("orderId"), response.get("status"))
    print_order_response(response)
    print("\n  ✓ ORDER PLACED SUCCESSFULLY\n")

    return response
