import logging
import os

from binance.client import Client
from binance.exceptions import BinanceAPIException

logger = logging.getLogger(__name__)

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when the Binance client cannot be initialised."""


class BinanceClient:
    """Thin wrapper around the python-binance Client pointed at Futures Testnet."""

    def __init__(self, api_key: str | None = None, api_secret: str | None = None) -> None:
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise BinanceClientError(
                "BINANCE_API_KEY and BINANCE_API_SECRET must be set "
                "(either as env vars in .env or passed directly)."
            )

        logger.info("Initialising Binance Futures Testnet client …")
        try:
            self._client = Client(
                api_key=self.api_key,
                api_secret=self.api_secret,
                testnet=True,
            )
            # Override base URLs to force Futures Testnet endpoint
            self._client.FUTURES_URL = f"{TESTNET_BASE_URL}/fapi"
            logger.info("Client ready  |  base_url=%s", TESTNET_BASE_URL)
        except BinanceAPIException as exc:
            logger.error("Failed to create Binance client: %s", exc)
            raise BinanceClientError(str(exc)) from exc

    def get_client(self) -> Client:
        return self._client
