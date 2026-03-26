"""
cli.py – Command-line entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
  python cli.py --symbol BTCUSDT --side BUY  --type MARKET      --quantity 0.001
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT        --quantity 0.001 --price 80000
  python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET  --quantity 0.001 --stop-price 78000
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logging
from bot.orders import place_market_order, place_limit_order, place_stop_market_order
from bot.validators import validate_order_inputs, ValidationError


def load_credentials():
    """Load API key and secret from .env file or environment variables."""
    load_dotenv()
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print("\n❌  ERROR: API credentials not found.")
        print("   Create a .env file with:")
        print("     BINANCE_API_KEY=your_key_here")
        print("     BINANCE_API_SECRET=your_secret_here\n")
        sys.exit(1)

    return api_key, api_secret


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="📈  Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  # Place a MARKET BUY order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Place a LIMIT SELL order at $80,000
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000

  # Place a STOP_MARKET SELL order that triggers at $78,000
  python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 78000
        """,
    )

    parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol, e.g. BTCUSDT, ETHUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        help="Order quantity (e.g., 0.001 for BTC)",
    )
    parser.add_argument(
        "--price", "-p",
        default=None,
        help="Limit price — required for LIMIT orders",
    )
    parser.add_argument(
        "--stop-price",
        default=None,
        dest="stop_price",
        help="Stop trigger price — required for STOP_MARKET orders",
    )

    return parser


def main():
    logger = setup_logging()
    parser = build_parser()
    args = parser.parse_args()

    logger.info(
        f"CLI invoked: symbol={args.symbol} side={args.side} "
        f"type={args.order_type} qty={args.quantity} "
        f"price={args.price} stop_price={args.stop_price}"
    )

    # ── 1. Validate inputs ──────────────────────────────────────────────
    try:
        validated = validate_order_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        logger.error(f"Validation failed: {exc}")
        print(f"\n❌  Validation Error: {exc}\n")
        sys.exit(1)

    # ── 2. Load credentials & create client ────────────────────────────
    api_key, api_secret = load_credentials()
    client = BinanceClient(api_key, api_secret)

    # ── 3. Verify connectivity ─────────────────────────────────────────
    try:
        server_time = client.get_server_time()
        logger.info(f"Connected to Binance Testnet. Server time: {server_time}")
    except (ConnectionError, TimeoutError) as exc:
        logger.error(f"Cannot connect to Binance: {exc}")
        print(f"\n❌  Connection Error: {exc}\n")
        sys.exit(1)

    # ── 4. Place the order ─────────────────────────────────────────────
    try:
        order_type = validated["order_type"]

        if order_type == "MARKET":
            place_market_order(
                client=client,
                symbol=validated["symbol"],
                side=validated["side"],
                quantity=validated["quantity"],
            )

        elif order_type == "LIMIT":
            place_limit_order(
                client=client,
                symbol=validated["symbol"],
                side=validated["side"],
                quantity=validated["quantity"],
                price=validated["price"],
            )

        elif order_type == "STOP_MARKET":
            place_stop_market_order(
                client=client,
                symbol=validated["symbol"],
                side=validated["side"],
                quantity=validated["quantity"],
                stop_price=validated["stop_price"],
            )

    except (BinanceAPIError, ConnectionError, TimeoutError):
        sys.exit(1)
    except Exception as exc:
        logger.critical(f"Unhandled exception: {exc}", exc_info=True)
        print(f"\n❌  An unexpected error occurred: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
