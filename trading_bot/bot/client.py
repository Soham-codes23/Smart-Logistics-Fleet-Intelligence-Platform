"""
Binance Futures Testnet API client.

Handles authentication (HMAC-SHA256 signing), request execution,
and response parsing for the Binance Futures Testnet (USDT-M) API.
"""

import hashlib
import hmac
import logging
import os
import time
from typing import Any, Optional
from urllib.parse import urlencode

import httpx
from dotenv import load_dotenv

from bot.exceptions import BinanceAPIError, NetworkError

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)

# Binance Futures Testnet base URL
BASE_URL = "https://testnet.binancefuture.com"

# API endpoints
ENDPOINTS = {
    "order": "/fapi/v1/order",
    "exchange_info": "/fapi/v1/exchangeInfo",
    "ticker_price": "/fapi/v1/ticker/price",
}

# Request timeout in seconds
DEFAULT_TIMEOUT = 10.0

# Maximum retries on network failure
MAX_RETRIES = 1


class BinanceClient:
    """Client for interacting with Binance Futures Testnet API.

    Handles request signing, execution, and error handling for all
    API interactions with the Binance Futures Testnet.

    Attributes:
        api_key: Binance testnet API key.
        api_secret: Binance testnet API secret.
        base_url: API base URL.
        timeout: Request timeout in seconds.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        base_url: str = BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
    ):
        """Initialize the Binance client.

        Args:
            api_key: API key. Defaults to BINANCE_API_KEY env var.
            api_secret: API secret. Defaults to BINANCE_API_SECRET env var.
            base_url: API base URL. Defaults to testnet URL.
            timeout: Request timeout in seconds.

        Raises:
            ValueError: If API key or secret is not provided.
        """
        self.api_key = api_key or os.getenv("BINANCE_API_KEY", "")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET", "")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API key and secret are required. "
                "Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables "
                "or pass them directly."
            )

        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            headers={
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            },
        )

        logger.info("BinanceClient initialized (base_url=%s)", self.base_url)

    def _get_timestamp(self) -> int:
        """Get current timestamp in milliseconds for API requests."""
        return int(time.time() * 1000)

    def _sign(self, params: dict) -> str:
        """Generate HMAC-SHA256 signature for request parameters.

        Args:
            params: Query parameters to sign.

        Returns:
            Hex-encoded signature string.
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        """Execute an API request with optional signing and retry logic.

        Args:
            method: HTTP method (GET, POST, DELETE).
            endpoint: API endpoint path.
            params: Query parameters.
            signed: Whether to sign the request.

        Returns:
            Parsed JSON response as a dictionary.

        Raises:
            BinanceAPIError: If the API returns an error response.
            NetworkError: If a network-level failure occurs.
        """
        params = params or {}

        if signed:
            params["timestamp"] = self._get_timestamp()
            params["signature"] = self._sign(params)

        # Log request (exclude signature for security)
        log_params = {k: v for k, v in params.items() if k != "signature"}
        logger.debug(
            "API Request: %s %s | params=%s",
            method,
            endpoint,
            log_params,
        )

        last_error = None

        for attempt in range(1 + MAX_RETRIES):
            try:
                if method.upper() == "GET":
                    response = self._client.get(endpoint, params=params)
                elif method.upper() == "POST":
                    response = self._client.post(endpoint, data=params)
                elif method.upper() == "DELETE":
                    response = self._client.delete(endpoint, params=params)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")

                logger.debug(
                    "API Response: status=%d | body=%s",
                    response.status_code,
                    response.text[:500],
                )

                # Parse response
                data = response.json()

                # Check for API error
                if response.status_code >= 400 or "code" in data:
                    error_code = data.get("code", response.status_code)
                    error_msg = data.get("msg", "Unknown API error")
                    logger.error(
                        "Binance API error: code=%s, msg=%s",
                        error_code,
                        error_msg,
                    )
                    raise BinanceAPIError(
                        code=error_code,
                        message=error_msg,
                        status_code=response.status_code,
                    )

                return data

            except httpx.TimeoutException as e:
                last_error = e
                logger.warning(
                    "Request timeout (attempt %d/%d): %s",
                    attempt + 1,
                    1 + MAX_RETRIES,
                    str(e),
                )
            except httpx.ConnectError as e:
                last_error = e
                logger.warning(
                    "Connection error (attempt %d/%d): %s",
                    attempt + 1,
                    1 + MAX_RETRIES,
                    str(e),
                )
            except BinanceAPIError:
                raise  # Don't retry API errors
            except httpx.HTTPError as e:
                last_error = e
                logger.warning(
                    "HTTP error (attempt %d/%d): %s",
                    attempt + 1,
                    1 + MAX_RETRIES,
                    str(e),
                )

        # All retries exhausted
        raise NetworkError(f"Request failed after {1 + MAX_RETRIES} attempts: {last_error}")

    # --- Public API methods ---

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> dict[str, Any]:
        """Place an order on Binance Futures Testnet.

        Args:
            symbol: Trading pair (e.g., BTCUSDT).
            side: Order side (BUY or SELL).
            order_type: Order type (MARKET, LIMIT, STOP).
            quantity: Order quantity.
            price: Limit price (required for LIMIT and STOP orders).
            stop_price: Stop trigger price (required for STOP orders).
            time_in_force: Time in force (default GTC for limit orders).

        Returns:
            Order response dict from Binance API.

        Raises:
            BinanceAPIError: On API error.
            NetworkError: On network failure.
        """
        # Binance API uses "STOP" not "STOP_LIMIT" for futures stop-limit orders
        api_order_type = "STOP" if order_type == "STOP_LIMIT" else order_type

        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": api_order_type,
            "quantity": str(quantity),
        }

        # Add price for LIMIT and STOP orders
        if order_type in ("LIMIT", "STOP_LIMIT"):
            if price is not None:
                params["price"] = str(price)
            params["timeInForce"] = time_in_force

        # Add stop price for STOP orders
        if order_type == "STOP_LIMIT" and stop_price is not None:
            params["stopPrice"] = str(stop_price)

        logger.info(
            "Placing %s %s order: symbol=%s, qty=%s, price=%s, stop=%s",
            side,
            order_type,
            symbol,
            quantity,
            price,
            stop_price,
        )

        return self._request("POST", ENDPOINTS["order"], params=params, signed=True)

    def get_exchange_info(self) -> dict[str, Any]:
        """Fetch exchange information including available symbols and filters.

        Returns:
            Exchange info response dict.
        """
        logger.debug("Fetching exchange info")
        return self._request("GET", ENDPOINTS["exchange_info"])

    def get_ticker_price(self, symbol: str) -> dict[str, Any]:
        """Fetch the current price for a symbol.

        Args:
            symbol: Trading pair (e.g., BTCUSDT).

        Returns:
            Ticker price response dict with 'symbol' and 'price' keys.
        """
        logger.debug("Fetching ticker price for %s", symbol)
        return self._request("GET", ENDPOINTS["ticker_price"], params={"symbol": symbol})

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._client.close()
        logger.debug("BinanceClient closed")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
