import pytest

from bot.client import BinanceAPIError, BinanceClient


class FakeResponse:
    """Minimal stand-in for requests.Response, no network involved."""

    def __init__(self, json_data, status_code=200, text=""):
        self._json_data = json_data
        self.status_code = status_code
        self.text = text

    def json(self):
        return self._json_data


@pytest.fixture
def client():
    return BinanceClient("key", "secret")


# --------------------------------------------------------------------- #
#  place_order param building (via a fake _request)
# --------------------------------------------------------------------- #

def _install_fake_request(client, monkeypatch):
    calls = []

    def fake_request(method, endpoint, params=None, sign=False):
        calls.append(
            {"method": method, "endpoint": endpoint, "params": params, "sign": sign}
        )
        return {"orderId": 1, "status": "NEW"}

    monkeypatch.setattr(client, "_request", fake_request)
    return calls


def test_place_order_market_params(client, monkeypatch):
    calls = _install_fake_request(client, monkeypatch)

    client.place_order("BTCUSDT", "BUY", "MARKET", 1.0)

    assert len(calls) == 1
    call = calls[0]
    assert call["method"] == "POST"
    assert call["endpoint"] == "/fapi/v1/order"
    assert call["sign"] is True
    params = call["params"]
    assert params["symbol"] == "BTCUSDT"
    assert params["side"] == "BUY"
    assert params["type"] == "MARKET"
    assert params["quantity"] == 1.0
    assert "price" not in params
    assert "stopPrice" not in params


def test_place_order_limit_params(client, monkeypatch):
    calls = _install_fake_request(client, monkeypatch)

    client.place_order("BTCUSDT", "BUY", "LIMIT", 1.0, price=25000.0)

    params = calls[0]["params"]
    assert params["price"] == 25000.0
    assert params["timeInForce"] == "GTC"
    assert "stopPrice" not in params


def test_place_order_stop_market_params(client, monkeypatch):
    calls = _install_fake_request(client, monkeypatch)

    client.place_order("BTCUSDT", "SELL", "STOP_MARKET", 1.0, stop_price=24000.0)

    params = calls[0]["params"]
    assert params["stopPrice"] == 24000.0
    assert "price" not in params
    assert "timeInForce" not in params


# --------------------------------------------------------------------- #
#  Error path: negative-code envelope raises BinanceAPIError
# --------------------------------------------------------------------- #

def test_binance_api_error_construction():
    err = BinanceAPIError(-2019, "Margin is insufficient.")
    assert err.code == -2019
    assert err.message == "Margin is insufficient."


def test_get_server_time_raises_on_negative_code(client, monkeypatch):
    fake_response = FakeResponse(
        {"code": -1102, "msg": "Mandatory param missing"}, status_code=400, text=""
    )

    def fake_session_request(method, url, params=None, timeout=None):
        return fake_response

    monkeypatch.setattr(client.session, "request", fake_session_request)

    with pytest.raises(BinanceAPIError) as exc_info:
        client.get_server_time()

    assert exc_info.value.code == -1102
    assert exc_info.value.message == "Mandatory param missing"


def test_place_order_raises_on_negative_code(client, monkeypatch):
    fake_response = FakeResponse(
        {"code": -1102, "msg": "Mandatory param missing"}, status_code=400, text=""
    )

    def fake_session_request(method, url, params=None, timeout=None):
        return fake_response

    monkeypatch.setattr(client.session, "request", fake_session_request)

    with pytest.raises(BinanceAPIError):
        client.place_order("BTCUSDT", "BUY", "MARKET", 1.0)
