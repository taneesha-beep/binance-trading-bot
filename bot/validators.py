import logging

logger = logging.getLogger("trading_bot.validators")

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol or not symbol.isalpha():
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Must be alphabetic (e.g., BTCUSDT, ETHUSDT)."
        )
    logger.debug(f"Symbol validated: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        )
    logger.debug(f"Side validated: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    logger.debug(f"Order type validated: {order_type}")
    return order_type


def validate_quantity(quantity: str) -> float:
    try:
        qty = float(quantity)
        if qty <= 0:
            raise ValidationError(f"Quantity must be greater than 0. Got: {qty}")
        logger.debug(f"Quantity validated: {qty}")
        return qty
    except ValueError:
        raise ValidationError(f"Quantity must be a valid number. Got: '{quantity}'")


def validate_price(price: str) -> float:
    try:
        p = float(price)
        if p <= 0:
            raise ValidationError(f"Price must be greater than 0. Got: {p}")
        logger.debug(f"Price validated: {p}")
        return p
    except ValueError:
        raise ValidationError(f"Price must be a valid number. Got: '{price}'")


def validate_stop_price(stop_price: str) -> float:
    try:
        sp = float(stop_price)
        if sp <= 0:
            raise ValidationError(f"Stop price must be greater than 0. Got: {sp}")
        logger.debug(f"Stop price validated: {sp}")
        return sp
    except ValueError:
        raise ValidationError(f"Stop price must be a valid number. Got: '{stop_price}'")


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str = None,
    stop_price: str = None,
) -> dict:
    """
    Validates all order inputs and returns a cleaned dict.
    Raises ValidationError on any failure.
    """
    validated = {}
    validated["symbol"] = validate_symbol(symbol)
    validated["side"] = validate_side(side)
    validated["order_type"] = validate_order_type(order_type)
    validated["quantity"] = validate_quantity(quantity)

    if validated["order_type"] == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        validated["price"] = validate_price(price)

    if validated["order_type"] == "STOP_MARKET":
        if stop_price is None:
            raise ValidationError("Stop price is required for STOP_MARKET orders.")
        validated["stop_price"] = validate_stop_price(stop_price)

    logger.info(f"All inputs validated successfully: {validated}")
    return validated
