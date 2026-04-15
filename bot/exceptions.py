class TradingBotError(Exception):
    """Base exception for all trading bot errors."""


class ValidationError(TradingBotError):
    """Raised when user input fails validation."""


class NetworkError(TradingBotError):
    """Raised when a network-level error occurs."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance API returns an error response."""

    def __init__(self, status_code: int, code: int | None, message: str, response: dict | None = None):
        self.status_code = status_code
        self.code = code
        self.response = response or {}
        super().__init__(f"Binance API error (HTTP {status_code}, code={code}): {message}")
