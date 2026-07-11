import hashlib
import hmac
import logging
import time
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message}")


class BinanceClient:
    """
    Lightweight wrapper around Binance Futures Testnet REST API.
    Handles request signing, error parsing, and logging.
    """

    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/json",
        })
        logger.info("BinanceClient initialized for Testnet.")

    # ------------------------------------------------------------------ #
    #  Private helpers
    # ------------------------------------------------------------------ #

    def _sign(self, params: dict) -> dict:
        """Append timestamp and HMAC-SHA256 signature to params."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, endpoint: str, params: dict = None, sign: bool = False):
        """
        Generic request dispatcher.
        Logs request details and parses Binance error envelopes.
        """
        params = params or {}
        if sign:
            params = self._sign(params)

        url = f"{BASE_URL}{endpoint}"
        logger.debug(f"REQUEST  {method.upper()} {url}  params={self._safe_params(params)}")

        try:
            response = self.session.request(method, url, params=params, timeout=10)
        except requests.exceptions.ConnectionError as exc:
            logger.error(f"Network error connecting to Binance: {exc}")
            raise ConnectionError(
                "Could not reach Binance Testnet. Check your internet connection."
            ) from exc
        except requests.exceptions.Timeout:
            logger.error("Request to Binance timed out.")
            raise TimeoutError("Request timed out. Try again.")

        logger.debug(f"RESPONSE {response.status_code} {response.text[:500]}")

        data = response.json()

        # Binance wraps errors as {"code": -XXXX, "msg": "..."}
        code = data.get("code") if isinstance(data, dict) else None
        if isinstance(code, (int, float)) and code < 0:
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        return data

    @staticmethod
    def _safe_params(params: dict) -> dict:
        """Return params with sensitive fields masked for logging."""
        masked = dict(params)
        if "signature" in masked:
            masked["signature"] = "***"
        return masked

    # ------------------------------------------------------------------ #
    #  Public API methods
    # ------------------------------------------------------------------ #

    def get_server_time(self) -> dict:
        """Check server time (also used to verify connectivity)."""
        return self._request("GET", "/fapi/v1/time")

    def get_exchange_info(self, symbol: str = None) -> dict:
        """Fetch exchange info (symbol rules, filters, etc.)."""
        params = {"symbol": symbol} if symbol else {}
        return self._request("GET", "/fapi/v1/exchangeInfo", params=params)

    def get_account(self) -> dict:
        """Fetch account details (balances, positions)."""
        return self._request("GET", "/fapi/v2/account", sign=True)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        stop_price: float = None,
        time_in_force: str = "GTC",
    ) -> dict:
        """
        Place a futures order on Binance Testnet.

        Args:
            symbol:        Trading pair (e.g., BTCUSDT)
            side:          BUY or SELL
            order_type:    MARKET | LIMIT | STOP_MARKET
            quantity:      Order size
            price:         Required for LIMIT orders
            stop_price:    Required for STOP_MARKET orders
            time_in_force: GTC / IOC / FOK (only for LIMIT)

        Returns:
            Full Binance order response dict.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        if order_type == "STOP_MARKET":
            params["stopPrice"] = stop_price

        logger.info(f"Placing order: {self._safe_params(params)}")
        result = self._request("POST", "/fapi/v1/order", params=params, sign=True)
        logger.info(f"Order placed successfully. orderId={result.get('orderId')}")
        return result
