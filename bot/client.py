import hashlib
import hmac
import logging
import time
from urllib.parse import urlencode

import requests

from bot.exceptions import BinanceAPIError, NetworkError


class BinanceFuturesClient:
    """Minimal Binance Futures REST client for signed order placement."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: int = 15,
    ):
        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.logger = logging.getLogger(self.__class__.__name__)

    def _sign(self, params: dict) -> str:
        query_string = urlencode(params, doseq=True)
        signature = hmac.new(self.api_secret, query_string.encode("utf-8"), hashlib.sha256).hexdigest()
        return signature

    def _request(self, method: str, path: str, params: dict, signed: bool = True) -> dict:
        request_params = dict(params)
        headers = {"X-MBX-APIKEY": self.api_key}

        if signed:
            request_params["timestamp"] = int(time.time() * 1000)
            request_params["recvWindow"] = 5000
            request_params["signature"] = self._sign(request_params)

        url = f"{self.base_url}{path}"
        self.logger.info("api_request method=%s path=%s params=%s", method, path, request_params)

        try:
            response = self.session.request(
                method=method,
                url=url,
                headers=headers,
                params=request_params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("api_network_error method=%s path=%s error=%s", method, path, str(exc))
            raise NetworkError(f"Network error while calling Binance API: {exc}") from exc

        try:
            data = response.json()
        except ValueError:
            data = {"raw": response.text}

        self.logger.info(
            "api_response method=%s path=%s status=%s body=%s",
            method,
            path,
            response.status_code,
            data,
        )

        if response.status_code >= 400:
            code = data.get("code") if isinstance(data, dict) else None
            message = data.get("msg", "Unknown Binance API error") if isinstance(data, dict) else str(data)
            self.logger.error(
                "api_error method=%s path=%s status=%s code=%s message=%s",
                method,
                path,
                response.status_code,
                code,
                message,
            )
            raise BinanceAPIError(
                status_code=response.status_code,
                code=code,
                message=message,
                response=data if isinstance(data, dict) else None,
            )

        if not isinstance(data, dict):
            raise BinanceAPIError(
                status_code=response.status_code,
                code=None,
                message="Unexpected response format from Binance API",
                response={"raw": data},
            )

        return data

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
    ) -> dict:
        payload = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": "RESULT",
        }

        if order_type == "LIMIT":
            payload["price"] = price
            payload["timeInForce"] = "GTC"

        return self._request(method="POST", path="/fapi/v1/order", params=payload, signed=True)
