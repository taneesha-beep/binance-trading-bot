import pytest

from bot.validators import (
    ValidationError,
    validate_order_inputs,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)


# --------------------------------------------------------------------- #
#  validate_symbol
# --------------------------------------------------------------------- #

def test_validate_symbol_normalizes_case():
    assert validate_symbol("btcusdt") == "BTCUSDT"


def test_validate_symbol_accepts_digits():
    assert validate_symbol("1000SHIBUSDT") == "1000SHIBUSDT"


def test_validate_symbol_accepts_underscore():
    assert validate_symbol("BTCUSDT_240628") == "BTCUSDT_240628"


@pytest.mark.parametrize("bad_symbol", ["", "   ", "BTC-USDT", "BTC/USDT"])
def test_validate_symbol_rejects_invalid(bad_symbol):
    with pytest.raises(ValidationError):
        validate_symbol(bad_symbol)


# --------------------------------------------------------------------- #
#  validate_side
# --------------------------------------------------------------------- #

def test_validate_side_normalizes():
    assert validate_side("buy") == "BUY"
    assert validate_side("SELL") == "SELL"


def test_validate_side_rejects_unknown():
    with pytest.raises(ValidationError):
        validate_side("HOLD")


# --------------------------------------------------------------------- #
#  validate_order_type
# --------------------------------------------------------------------- #

def test_validate_order_type_normalizes():
    assert validate_order_type("market") == "MARKET"


def test_validate_order_type_rejects_unknown():
    with pytest.raises(ValidationError):
        validate_order_type("TRAILING")


# --------------------------------------------------------------------- #
#  validate_quantity / validate_price / validate_stop_price
# --------------------------------------------------------------------- #

@pytest.mark.parametrize(
    "func", [validate_quantity, validate_price, validate_stop_price]
)
def test_numeric_validators_accept_positive_value(func):
    assert func("0.5") == 0.5


@pytest.mark.parametrize(
    "func", [validate_quantity, validate_price, validate_stop_price]
)
def test_numeric_validators_reject_zero(func):
    with pytest.raises(ValidationError):
        func("0")


@pytest.mark.parametrize(
    "func", [validate_quantity, validate_price, validate_stop_price]
)
def test_numeric_validators_reject_negative(func):
    with pytest.raises(ValidationError):
        func("-1")


@pytest.mark.parametrize(
    "func", [validate_quantity, validate_price, validate_stop_price]
)
def test_numeric_validators_reject_non_numeric(func):
    with pytest.raises(ValidationError):
        func("abc")


def test_validate_quantity_error_message():
    with pytest.raises(ValidationError, match=r"Quantity must be a valid number\. Got: 'abc'"):
        validate_quantity("abc")


def test_validate_price_error_message():
    with pytest.raises(ValidationError, match=r"Price must be greater than 0\. Got: 0\.0"):
        validate_price("0")


def test_validate_stop_price_error_message():
    with pytest.raises(
        ValidationError, match=r"Stop price must be a valid number\. Got: 'xyz'"
    ):
        validate_stop_price("xyz")


# --------------------------------------------------------------------- #
#  validate_order_inputs
# --------------------------------------------------------------------- #

def test_validate_order_inputs_limit_requires_price():
    with pytest.raises(ValidationError, match="Price is required for LIMIT orders."):
        validate_order_inputs("btcusdt", "buy", "limit", "1")


def test_validate_order_inputs_stop_market_requires_stop_price():
    with pytest.raises(
        ValidationError, match="Stop price is required for STOP_MARKET orders."
    ):
        validate_order_inputs("btcusdt", "buy", "stop_market", "1")


def test_validate_order_inputs_valid_market_order():
    result = validate_order_inputs("btcusdt", "buy", "market", "1.5")
    assert result == {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "MARKET",
        "quantity": 1.5,
    }
