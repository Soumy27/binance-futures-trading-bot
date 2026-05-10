"""
Binance Futures Testnet Client Wrapper

Encapsulates all communication with the Binance Futures Testnet API.
Uses direct REST calls via the `requests` library for transparency and control.
"""

import hashlib
import hmac
import logging
import os
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

logger = logging.getLogger("trading_bot")

# ── Load environment variables ────────────────────────────────────────────────
load_dotenv()

# ── Testnet base URL ──────────────────────────────────────────────────────────
TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, error_code: int, message: str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        super().__init__(f"Binance API Error [{error_code}]: {message} (HTTP {status_code})")


class NetworkError(Exception):
    """Raised when a network-level failure occurs."""
    pass


class BinanceClient:
    """
    Low-level client for Binance Futures Testnet REST API.

    Handles authentication (HMAC-SHA256 signing), request construction,
    and error handling for all API calls.
    """

    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """
        Initialise the client.

        Args:
            api_key: Binance Testnet API key. Falls back to BINANCE_API_KEY env var.
            api_secret: Binance Testnet API secret. Falls back to BINANCE_API_SECRET env var.
        """
        self.api_key = api_key or os.getenv("BINANCE_API_KEY", "")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET", "")
        self.base_url = TESTNET_BASE_URL

        if not self.api_key or not self.api_secret:
            logger.warning(
                "API credentials not set. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "in a .env file or pass them directly."
            )

        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

        logger.debug("BinanceClient initialised — base URL: %s", self.base_url)

    # ── Signing ───────────────────────────────────────────────────────────────

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add timestamp and HMAC-SHA256 signature to the request parameters.

        Args:
            params: The query/body parameters to sign.

        Returns:
            Parameters dict with 'timestamp' and 'signature' appended.
        """
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    # ── HTTP helpers ──────────────────────────────────────────────────────────

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        """
        Execute an HTTP request against the Binance Futures Testnet API.

        Args:
            method: HTTP method ('GET', 'POST', 'DELETE').
            endpoint: API endpoint path (e.g. '/fapi/v1/order').
            params: Query/body parameters.
            signed: Whether to sign the request (default: True).

        Returns:
            Parsed JSON response as a dict.

        Raises:
            BinanceClientError: If the API returns an error.
            NetworkError: If a network-level failure occurs.
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        if signed:
            params = self._sign(params)

        logger.debug("API Request: %s %s | params=%s", method, url, params)

        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params, timeout=30)
            elif method.upper() == "POST":
                response = self.session.post(url, data=params, timeout=30)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, params=params, timeout=30)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network connection error: %s", exc)
            raise NetworkError(f"Connection failed: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out: %s", exc)
            raise NetworkError(f"Request timed out: {exc}") from exc
        except requests.exceptions.RequestException as exc:
            logger.error("Request failed: %s", exc)
            raise NetworkError(f"Request failed: {exc}") from exc

        logger.debug("API Response: HTTP %s | body=%s", response.status_code, response.text)

        # Parse response
        try:
            data = response.json()
        except ValueError:
            logger.error("Failed to parse JSON response: %s", response.text)
            raise BinanceClientError(
                status_code=response.status_code,
                error_code=-1,
                message=f"Non-JSON response: {response.text[:200]}",
            )

        # Check for API-level errors
        if response.status_code >= 400 or "code" in data and data.get("code", 0) < 0:
            error_code = data.get("code", -1)
            error_msg = data.get("msg", "Unknown error")
            logger.error(
                "API error — code=%s, msg=%s, HTTP=%s",
                error_code, error_msg, response.status_code,
            )
            raise BinanceClientError(
                status_code=response.status_code,
                error_code=error_code,
                message=error_msg,
            )

        return data

    # ── Public API Methods ────────────────────────────────────────────────────

    def ping(self) -> bool:
        """
        Test connectivity to the Binance Futures Testnet.

        Returns:
            True if the server responds successfully.
        """
        try:
            self._request("GET", "/fapi/v1/ping", signed=False)
            logger.info("Ping successful — Testnet is reachable.")
            return True
        except (BinanceClientError, NetworkError) as exc:
            logger.error("Ping failed: %s", exc)
            return False

    def get_server_time(self) -> int:
        """
        Get the server time from Binance Futures Testnet.

        Returns:
            Server time in milliseconds.
        """
        data = self._request("GET", "/fapi/v1/time", signed=False)
        return data.get("serverTime", 0)

    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get exchange information (trading rules, symbol info).

        Args:
            symbol: Optional symbol to filter by.

        Returns:
            Exchange information dict.
        """
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._request("GET", "/fapi/v1/exchangeInfo", params=params, signed=False)

    def get_ticker_price(self, symbol: str) -> Dict[str, Any]:
        """
        Get the latest price for a symbol.

        Args:
            symbol: Trading pair symbol (e.g. 'BTCUSDT').

        Returns:
            Dict with 'symbol' and 'price'.
        """
        return self._request(
            "GET", "/fapi/v1/ticker/price", params={"symbol": symbol}, signed=False
        )
