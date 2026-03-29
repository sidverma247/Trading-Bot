"""Order placement logic for Binance Futures Testnet."""

import logging
from typing import Any

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

logger = logging.getLogger(__name__)


class OrderError(Exception):
    """Raised when an order cannot be placed."""

import time

for attempt in range(3):
    try:
        response = client.futures_create_order(**params)
        return response
    except Exception as e:
        if attempt == 2:
            raise
        time.sleep(1)


def _build_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
) -> dict[str, Any]:
    """Build the raw parameter dict for futures_create_order."""
    params: dict[str, Any] = {
        "symbol": symbol.upper(),
        "side": side.upper(),
        "quantity": quantity,
    }

    ot = order_type.upper()

    if ot == "MARKET":
        params["type"] = "MARKET"

    elif ot == "LIMIT":
        params["type"] = "LIMIT"
        params["price"] = price
        params["timeInForce"] = "GTC"

    elif ot == "STOP":
        params["type"] = "STOP_MARKET"
        params["stopPrice"] = stop_price

    return params


def place_order(
    client: Client,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
) -> dict[str, Any]:
    """
    Place a futures order and return the raw API response dict.

    Raises:
        OrderError: on API or network failures.
    """
    params = _build_params(symbol, side, order_type, quantity, price, stop_price)

    logger.info(
        "Sending order request  |  params=%s",
        {k: v for k, v in params.items() if k not in ("type",)} | {"type": params["type"]},
    )

    try:
        response: dict[str, Any] = client.futures_create_order(**params)
        logger.info(
            "Order accepted  |  orderId=%s  status=%s  executedQty=%s  avgPrice=%s",
            response.get("orderId"),
            response.get("status"),
            response.get("executedQty"),
            response.get("avgPrice", "N/A"),
        )
        return response

    except BinanceOrderException as exc:
        logger.error("Order rejected by exchange  |  code=%s  msg=%s", exc.code, exc.message)
        raise OrderError(f"Exchange rejected the order: [{exc.code}] {exc.message}") from exc

    except BinanceAPIException as exc:
        logger.error("Binance API error  |  code=%s  msg=%s", exc.code, exc.message)
        raise OrderError(f"Binance API error: [{exc.code}] {exc.message}") from exc

    except Exception as exc:
        logger.exception("Unexpected error while placing order")
        raise OrderError(f"Unexpected error: {exc}") from exc


def format_response(order: dict[str, Any]) -> str:
    """Return a human-readable summary of an order response."""
    lines = [
        "┌─────────────────────────────────────────┐",
        "│           ORDER RESPONSE                │",
        "├─────────────────────────────────────────┤",
        f"│  Order ID   : {str(order.get('orderId', 'N/A')):<26}│",
        f"│  Symbol     : {str(order.get('symbol', 'N/A')):<26}│",
        f"│  Side       : {str(order.get('side', 'N/A')):<26}│",
        f"│  Type       : {str(order.get('type', 'N/A')):<26}│",
        f"│  Status     : {str(order.get('status', 'N/A')):<26}│",
        f"│  Orig Qty   : {str(order.get('origQty', 'N/A')):<26}│",
        f"│  Exec Qty   : {str(order.get('executedQty', 'N/A')):<26}│",
        f"│  Avg Price  : {str(order.get('avgPrice', 'N/A')):<26}│",
        "└─────────────────────────────────────────┘",
    ]
    return "\n".join(lines)
