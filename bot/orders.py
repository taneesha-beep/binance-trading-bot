import logging

from .client import BinanceClient, BinanceAPIError

logger = logging.getLogger("trading_bot.orders")


def print_order_summary(symbol, side, order_type, quantity, price=None, stop_price=None):
    """Print a human-readable summary of what we're about to place."""
    print("\n" + "=" * 55)
    print("         📋  ORDER REQUEST SUMMARY")
    print("=" * 55)
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")
    print("=" * 55)


def print_order_response(response: dict):
    """Print the key fields from Binance's order response."""
    print("\n" + "=" * 55)
    print("         ✅  ORDER RESPONSE")
    print("=" * 55)
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Client OID   : {response.get('clientOrderId', 'N/A')}")
    print(f"  Symbol       : {response.get('symbol', 'N/A')}")
    print(f"  Side         : {response.get('side', 'N/A')}")
    print(f"  Type         : {response.get('type', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Orig Qty     : {response.get('origQty', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', 'N/A')}")
    avg_price = response.get('avgPrice', '0')
    if avg_price and float(avg_price) > 0:
        print(f"  Avg Price    : {avg_price}")
    price = response.get('price', '0')
    if price and float(price) > 0:
        print(f"  Limit Price  : {price}")
    stop_price = response.get('stopPrice', '0')
    if stop_price and float(stop_price) > 0:
        print(f"  Stop Price   : {stop_price}")
    print(f"  Time in Force: {response.get('timeInForce', 'N/A')}")
    print("=" * 55)


def place_market_order(client: BinanceClient, symbol: str, side: str, quantity: float) -> dict:
    """Place a MARKET order and return the response."""
    logger.info(f"MARKET order | {side} {quantity} {symbol}")
    print_order_summary(symbol, side, "MARKET", quantity)

    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type="MARKET",
            quantity=quantity,
        )
        print_order_response(response)
        print(f"\n  🎉 SUCCESS — Market order placed! Order ID: {response.get('orderId')}\n")
        logger.info(f"Market order success: {response}")
        return response

    except BinanceAPIError as exc:
        logger.error(f"Binance API error on market order: {exc}")
        print(f"\n  ❌ FAILED — {exc}\n")
        raise
    except Exception as exc:
        logger.error(f"Unexpected error on market order: {exc}")
        print(f"\n  ❌ FAILED — Unexpected error: {exc}\n")
        raise


def place_limit_order(
    client: BinanceClient, symbol: str, side: str, quantity: float, price: float
) -> dict:
    """Place a LIMIT order and return the response."""
    logger.info(f"LIMIT order | {side} {quantity} {symbol} @ {price}")
    print_order_summary(symbol, side, "LIMIT", quantity, price=price)

    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price,
        )
        print_order_response(response)
        print(f"\n  🎉 SUCCESS — Limit order placed! Order ID: {response.get('orderId')}\n")
        logger.info(f"Limit order success: {response}")
        return response

    except BinanceAPIError as exc:
        logger.error(f"Binance API error on limit order: {exc}")
        print(f"\n  ❌ FAILED — {exc}\n")
        raise
    except Exception as exc:
        logger.error(f"Unexpected error on limit order: {exc}")
        print(f"\n  ❌ FAILED — Unexpected error: {exc}\n")
        raise


def place_stop_market_order(
    client: BinanceClient, symbol: str, side: str, quantity: float, stop_price: float
) -> dict:
    """Place a STOP_MARKET order (bonus type) and return the response."""
    logger.info(f"STOP_MARKET order | {side} {quantity} {symbol} stop@{stop_price}")
    print_order_summary(symbol, side, "STOP_MARKET", quantity, stop_price=stop_price)

    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type="STOP_MARKET",
            quantity=quantity,
            stop_price=stop_price,
        )
        print_order_response(response)
        print(f"\n  🎉 SUCCESS — Stop-Market order placed! Order ID: {response.get('orderId')}\n")
        logger.info(f"Stop-Market order success: {response}")
        return response

    except BinanceAPIError as exc:
        logger.error(f"Binance API error on stop-market order: {exc}")
        print(f"\n  ❌ FAILED — {exc}\n")
        raise
    except Exception as exc:
        logger.error(f"Unexpected error on stop-market order: {exc}")
        print(f"\n  ❌ FAILED — Unexpected error: {exc}\n")
        raise
