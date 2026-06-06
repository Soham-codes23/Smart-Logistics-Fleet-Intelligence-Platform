"""
Custom exception classes for the trading bot.

Provides specific exception types for API errors, validation failures,
and network issues to enable precise error handling in the CLI layer.
"""


class TradingBotError(Exception):
    """Base exception for all trading bot errors."""

    pass


class BinanceAPIError(TradingBotError):
    """Raised when the Binance API returns an error response.

    Attributes:
        code: Binance error code (e.g., -1121 for invalid symbol).
        message: Human-readable error message from the API.
        status_code: HTTP status code of the response.
    """

    def __init__(self, code: int, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(f"Binance API Error [{code}]: {message}")


class ValidationError(TradingBotError):
    """Raised when user input fails validation.

    Attributes:
        field: The name of the invalid field.
        detail: Description of what went wrong.
    """

    def __init__(self, field: str, detail: str):
        self.field = field
        self.detail = detail
        super().__init__(f"Validation error on '{field}': {detail}")


class NetworkError(TradingBotError):
    """Raised when a network-level failure occurs (timeout, connection refused, etc.).

    Attributes:
        detail: Description of the network failure.
    """

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(f"Network error: {detail}")
