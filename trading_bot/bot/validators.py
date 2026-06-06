"""
Input validation for trading bot commands.

All validators raise ValidationError on failure, making it easy
to catch and display user-friendly messages in the CLI layer.
"""

import re
from typing import Optional

from bot.exceptions import ValidationError

# Allowed values
VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


def validate_symbol(symbol: str) -> str:
    """Validate and normalize a trading symbol.

    Rules:
        - Must be non-empty
        - Must be alphanumeric (e.g., BTCUSDT)
        - Converted to uppercase

    Returns:
        Normalized uppercase symbol.

    Raises:
        ValidationError: If symbol is empty or contains invalid characters.
    """
    if not symbol or not symbol.strip():
        raise ValidationError("symbol", "Symbol cannot be empty.")

    symbol = symbol.strip().upper()

    if not re.match(r"^[A-Z0-9]+$", symbol):
        raise ValidationError(
            "symbol",
            f"Symbol '{symbol}' contains invalid characters. Use alphanumeric only (e.g., BTCUSDT).",
        )

    if len(symbol) < 2:
        raise ValidationError("symbol", "Symbol must be at least 2 characters.")

    return symbol


def validate_side(side: str) -> str:
    """Validate order side.

    Returns:
        Normalized uppercase side ('BUY' or 'SELL').

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    if not side:
        raise ValidationError("side", "Side cannot be empty.")

    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValidationError(
            "side",
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}.",
        )

    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type.

    Returns:
        Normalized uppercase order type.

    Raises:
        ValidationError: If order type is not MARKET, LIMIT, or STOP_LIMIT.
    """
    if not order_type:
        raise ValidationError("order_type", "Order type cannot be empty.")

    order_type = order_type.strip().upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            "order_type",
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}.",
        )

    return order_type


def validate_quantity(quantity: float) -> float:
    """Validate order quantity.

    Returns:
        The validated quantity as a float.

    Raises:
        ValidationError: If quantity is not a positive number.
    """
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError("quantity", f"Quantity '{quantity}' is not a valid number.")

    if qty <= 0:
        raise ValidationError("quantity", f"Quantity must be positive, got {qty}.")

    return qty


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """Validate price based on order type.

    Price is required for LIMIT and STOP_LIMIT orders, ignored for MARKET.

    Returns:
        Validated price or None for MARKET orders.

    Raises:
        ValidationError: If price is missing/invalid for LIMIT/STOP_LIMIT orders.
    """
    requires_price = order_type in {"LIMIT", "STOP_LIMIT"}

    if requires_price:
        if price is None:
            raise ValidationError(
                "price",
                f"Price is required for {order_type} orders.",
            )
        try:
            p = float(price)
        except (TypeError, ValueError):
            raise ValidationError("price", f"Price '{price}' is not a valid number.")

        if p <= 0:
            raise ValidationError("price", f"Price must be positive, got {p}.")

        return p

    # MARKET orders don't use price
    return None


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """Validate stop price for STOP_LIMIT orders.

    Returns:
        Validated stop price or None for non-STOP_LIMIT orders.

    Raises:
        ValidationError: If stop price is missing/invalid for STOP_LIMIT orders.
    """
    if order_type != "STOP_LIMIT":
        return None

    if stop_price is None:
        raise ValidationError(
            "stop_price",
            "Stop price is required for STOP_LIMIT orders.",
        )

    try:
        sp = float(stop_price)
    except (TypeError, ValueError):
        raise ValidationError("stop_price", f"Stop price '{stop_price}' is not a valid number.")

    if sp <= 0:
        raise ValidationError("stop_price", f"Stop price must be positive, got {sp}.")

    return sp


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """Validate all order parameters at once.

    Returns:
        Dict of validated, normalized parameters.

    Raises:
        ValidationError: On first validation failure.
    """
    validated_type = validate_order_type(order_type)

    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_type),
        "stop_price": validate_stop_price(stop_price, validated_type),
    }
