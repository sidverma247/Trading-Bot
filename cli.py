#!/usr/bin/env python3
"""
cli.py – Binance Futures Testnet Trading Bot
=============================================

Usage examples:

  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit SELL:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 30000

  Stop-Market BUY (bonus):
    python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.001 --stop-price 25000

  Custom log file:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file market_order.log
"""

import argparse
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logging
from bot.orders import OrderError, format_response, place_order
from bot.validators import ValidationError, validate_order

load_dotenv()  # Load .env before anything else


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--symbol",
        required=True,
        metavar="SYMBOL",
        help="Trading pair, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        type=str.upper,
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP"],
        type=str.upper,
        help="Order type: MARKET | LIMIT | STOP",
    )
    parser.add_argument(
        "--quantity",
        type=float,
        required=True,
        metavar="QTY",
        help="Order quantity (base asset units)",
    )
    parser.add_argument(
        "--price",
        type=float,
        default=None,
        metavar="PRICE",
        help="Limit price (required for LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        type=float,
        default=None,
        dest="stop_price",
        metavar="STOP_PRICE",
        help="Stop trigger price (required for STOP orders)",
    )
    parser.add_argument(
        "--log-file",
        default="trading_bot.log",
        dest="log_file",
        metavar="FILE",
        help="Path to log file (default: trading_bot.log)",
    )
    return parser


def print_request_summary(args: argparse.Namespace) -> None:
    print("\n┌─────────────────────────────────────────┐")
    print("│           ORDER REQUEST                 │")
    print("├─────────────────────────────────────────┤")
    print(f"│  Symbol     : {args.symbol:<26}│")
    print(f"│  Side       : {args.side:<26}│")
    print(f"│  Type       : {args.order_type:<26}│")
    print(f"│  Quantity   : {str(args.quantity):<26}│")
    price_str = str(args.price) if args.price is not None else "N/A"
    stop_str  = str(args.stop_price) if args.stop_price is not None else "N/A"
    print(f"│  Price      : {price_str:<26}│")
    print(f"│  Stop Price : {stop_str:<26}│")
    print("└─────────────────────────────────────────┘\n")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    setup_logging(args.log_file)
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("Trading Bot started")
    logger.info(
        "Request  symbol=%s  side=%s  type=%s  qty=%s  price=%s  stop=%s",
        args.symbol, args.side, args.order_type,
        args.quantity, args.price, args.stop_price,
    )

    # ── Validate ──────────────────────────────────────────────────
    try:
        validate_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        print(f"\n❌  {exc}\n")
        logger.error("Validation error: %s", exc)
        return 1

    print_request_summary(args)

    # ── Connect ───────────────────────────────────────────────────
    try:
        client = BinanceClient().get_client()
    except BinanceClientError as exc:
        print(f"\n❌  Client init failed: {exc}\n")
        logger.error("Client init error: %s", exc)
        return 1

    # ── Place order ───────────────────────────────────────────────
    try:
        order = place_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except OrderError as exc:
        print(f"\n❌  Order failed: {exc}\n")
        logger.error("Order error: %s", exc)
        return 1

    # ── Print result ──────────────────────────────────────────────
    print(format_response(order))
    print("\n✅  Order placed successfully!\n")
    logger.info("Order placed successfully  |  orderId=%s", order.get("orderId"))
    logger.info("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())



