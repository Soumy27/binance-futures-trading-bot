"""
Input Validation Module

Validates all user-supplied trading parameters before they are sent
to the Binance API. Catches errors early to avoid unnecessary API calls.
"""

import logging
from typing import Optional

logger = logging.getLogger("trading_bot")

# ── Supported values ──────────────────────────────────────────────────────────
VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise the trading symbol.

    Args:
        symbol: Trading pair symbol (e.g. 'BTCUSDT').

    Returns:
        Uppercased symbol string.

    Raises:
        ValidationError: If the symbol is empty or contains invalid characters.
    """
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol cannot be empty.")

    symbol = symbol.strip().upper()

    if not symbol.isalpha():
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Symbol must contain only letters (e.g. BTCUSDT)."
        )

    if len(symbol) < 2:
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Symbol is too short."
        )

    logger.debug("Symbol validated: %s", symbol)
    return symbol


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Args:
        side: 'BUY' or 'SELL'.

    Returns:
        Uppercased side string.

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    if not side or not side.strip():
        raise ValidationError("Side cannot be empty.")

    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}"
        )

    logger.debug("Side validated: %s", side)
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT'.

    Returns:
        Uppercased order type string.

    Raises:
        ValidationError: If order type is not supported.
    """
    if not order_type or not order_type.strip():
        raise ValidationError("Order type cannot be empty.")

    order_type = order_type.strip().upper().replace("-", "_")

    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )

    logger.debug("Order type validated: %s", order_type)
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validate the order quantity.

    Args:
        quantity: Quantity as a string (e.g. '0.001').

    Returns:
        Quantity as a positive float.

    Raises:
        ValidationError: If quantity is not a valid positive number.
    """
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid quantity '{quantity}'. Must be a positive number."
        )

    if qty <= 0:
        raise ValidationError(
            f"Invalid quantity '{qty}'. Quantity must be greater than zero."
        )

    logger.debug("Quantity validated: %s", qty)
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate the order price. Required for LIMIT and STOP_LIMIT orders.

    Args:
        price: Price as a string, or None for MARKET orders.
        order_type: The order type (to determine if price is required).

    Returns:
        Price as a positive float, or None for MARKET orders.

    Raises:
        ValidationError: If price is missing for LIMIT/STOP_LIMIT or invalid.
    """
    requires_price = order_type in ("LIMIT", "STOP_LIMIT")

    if requires_price and (price is None or str(price).strip() == ""):
        raise ValidationError(
            f"Price is required for {order_type} orders."
        )

    if price is None or str(price).strip() == "":
        return None

    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid price '{price}'. Must be a positive number."
        )

    if p <= 0:
        raise ValidationError(
            f"Invalid price '{p}'. Price must be greater than zero."
        )

    logger.debug("Price validated: %s", p)
    return p


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate the stop price. Required for STOP_LIMIT orders.

    Args:
        stop_price: Stop price as a string, or None.
        order_type: The order type.

    Returns:
        Stop price as a positive float, or None.

    Raises:
        ValidationError: If stop price is missing for STOP_LIMIT or invalid.
    """
    if order_type == "STOP_LIMIT" and (stop_price is None or str(stop_price).strip() == ""):
        raise ValidationError("Stop price is required for STOP_LIMIT orders.")

    if stop_price is None or str(stop_price).strip() == "":
        return None

    try:
        sp = float(stop_price)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid stop price '{stop_price}'. Must be a positive number."
        )

    if sp <= 0:
        raise ValidationError(
            f"Invalid stop price '{sp}'. Stop price must be greater than zero."
        )

    logger.debug("Stop price validated: %s", sp)
    return sp


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    """
    Validate all order parameters at once.

    Args:
        symbol: Trading pair symbol.
        side: BUY or SELL.
        order_type: MARKET, LIMIT, or STOP_LIMIT.
        quantity: Order quantity.
        price: Order price (required for LIMIT/STOP_LIMIT).
        stop_price: Stop price (required for STOP_LIMIT).

    Returns:
        dict: Validated and normalised parameters.

    Raises:
        ValidationError: If any parameter fails validation.
    """
    validated = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
    }

    validated["price"] = validate_price(price, validated["order_type"])
    validated["stop_price"] = validate_stop_price(stop_price, validated["order_type"])

    logger.info("All parameters validated successfully.")
    return validated
