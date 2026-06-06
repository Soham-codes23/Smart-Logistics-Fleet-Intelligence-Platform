"""
Order placement logic for the trading bot.

Provides high-level functions for placing different order types,
with input validation and response formatting.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Optional

from bot.client import BinanceClient
from bot.validators import validate_order_params

logger = logging.getLogger(__name__)


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> dict[str, Any]:
    """Place a MARKET order.

    Args:
        client: Initialized BinanceClient instance.
        symbol: Trading pair (e.g., BTCUSDT).
        side: Order side (BUY or SELL).
        quantity: Order quantity.

    Returns:
        Order response dict from Binance API.

    Raises:
        ValidationError: If input validation fails.
        BinanceAPIError: On API error.
        NetworkError: On network failure.
    """
    params = validate_order_params(symbol, side, "MARKET", quantity)
    logger.info("Placing MARKET order: %s", params)

    response = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="MARKET",
        quantity=params["quantity"],
    )

    logger.info("MARKET order placed successfully: orderId=%s", response.get("orderId"))
    return response


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
) -> dict[str, Any]:
    """Place a LIMIT order.

    Args:
        client: Initialized BinanceClient instance.
        symbol: Trading pair (e.g., BTCUSDT).
        side: Order side (BUY or SELL).
        quantity: Order quantity.
        price: Limit price.

    Returns:
        Order response dict from Binance API.

    Raises:
        ValidationError: If input validation fails.
        BinanceAPIError: On API error.
        NetworkError: On network failure.
    """
    params = validate_order_params(symbol, side, "LIMIT", quantity, price=price)
    logger.info("Placing LIMIT order: %s", params)

    response = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="LIMIT",
        quantity=params["quantity"],
        price=params["price"],
    )

    logger.info("LIMIT order placed successfully: orderId=%s", response.get("orderId"))
    return response


def place_stop_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
) -> dict[str, Any]:
    """Place a STOP-LIMIT order.

    Args:
        client: Initialized BinanceClient instance.
        symbol: Trading pair (e.g., BTCUSDT).
        side: Order side (BUY or SELL).
        quantity: Order quantity.
        price: Limit price (execution price after stop triggers).
        stop_price: Stop trigger price.

    Returns:
        Order response dict from Binance API.

    Raises:
        ValidationError: If input validation fails.
        BinanceAPIError: On API error.
        NetworkError: On network failure.
    """
    params = validate_order_params(
        symbol, side, "STOP_LIMIT", quantity, price=price, stop_price=stop_price
    )
    logger.info("Placing STOP-LIMIT order: %s", params)

    response = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="STOP_LIMIT",
        quantity=params["quantity"],
        price=params["price"],
        stop_price=params["stop_price"],
    )

    logger.info("STOP-LIMIT order placed successfully: orderId=%s", response.get("orderId"))
    return response


def format_order_response(response: dict[str, Any]) -> dict[str, str]:
    """Extract and format key fields from an order response.

    Args:
        response: Raw order response dict from Binance API.

    Returns:
        Dict with formatted key-value pairs for display.
    """
    # Convert timestamp to human-readable format
    update_time = response.get("updateTime", 0)
    if update_time:
        dt = datetime.fromtimestamp(update_time / 1000, tz=timezone.utc)
        formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    else:
        formatted_time = "N/A"

    return {
        "Order ID": str(response.get("orderId", "N/A")),
        "Symbol": response.get("symbol", "N/A"),
        "Side": response.get("side", "N/A"),
        "Type": response.get("type", "N/A"),
        "Status": response.get("status", "N/A"),
        "Price": response.get("price", "N/A"),
        "Avg Price": response.get("avgPrice", "N/A"),
        "Quantity": response.get("origQty", "N/A"),
        "Executed Qty": response.get("executedQty", "N/A"),
        "Stop Price": response.get("stopPrice", "0") if response.get("stopPrice", "0") != "0" else "N/A",
        "Time in Force": response.get("timeInForce", "N/A"),
        "Updated": formatted_time,
    }
