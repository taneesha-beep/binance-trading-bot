# Binance Futures Testnet Trading Bot

![CI](https://github.com/taneesha-beep/binance-trading-bot/actions/workflows/ci.yml/badge.svg)

A Python CLI application to place MARKET, LIMIT, and STOP_MARKET orders on the
**Binance Futures Testnet**. It validates every input before sending anything over the
wire, signs each request with HMAC-SHA256 as required by the Binance API, and logs both
to the console and to a dated log file.

---

## -> Features

- Supported order types: **MARKET**, **LIMIT**, **STOP_MARKET**
- Request signing via HMAC-SHA256 (API secret + timestamp), as required by Binance's
  signed endpoints
- A dedicated input-validation layer that rejects malformed symbols, sides, order types,
  and non-positive quantities/prices before any network call is made
- Secrets (API signature) are masked before being written to logs
- Console + dated log file output (`logs/trading_bot_YYYYMMDD.log`), a fresh file per day

---

## -> Project structure

| File                     | Responsibility                                                          |
|---------------------------|--------------------------------------------------------------------------|
| `cli.py`                  | Argument parsing (`argparse`) and orchestration of the whole CLI flow    |
| `bot/client.py`            | Signed REST wrapper around the Binance Futures Testnet API + error parsing |
| `bot/orders.py`            | Per-order-type placement functions and human-readable request/response output |
| `bot/validators.py`        | Pure, network-free input validation (symbol, side, order type, numeric fields) |
| `bot/logging_config.py`    | Console + file logging setup                                             |

---

## -> How it works

1. CLI arguments are parsed and passed through `bot/validators.py`, which normalizes and
   validates the symbol, side, order type, quantity, and (if applicable) price/stop price.
2. API credentials are loaded from a local `.env` file.
3. `BinanceClient` signs the request by appending a `timestamp` and an HMAC-SHA256
   `signature` computed from the API secret and the query string.
4. The signed request is POSTed to `/fapi/v1/order` on the **Testnet** base URL
   (`https://testnet.binancefuture.com`) — no other environment is used.
5. The response is parsed for a Binance error envelope (a negative `code`); on success,
   the key fields are printed as a summary.

---

## -> Setup

### 1. Clone the repository

```bash
git clone https://github.com/taneesha-beep/binance-trading-bot.git
cd binance-trading-bot
```

### 2. Create and activate virtual environment

```bash
python -m venv venv
```

**Activate:**

- Mac/Linux:

```bash
source venv/bin/activate
```

- Windows:

```bash
venv\Scripts\activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Or install the package itself (exposes the `trading-bot` command from anywhere):

```bash
pip install -e .
```

---

### 4. Add API credentials

Create a `.env` file and add:

```
BINANCE_API_KEY=your_api_key
BINANCE_API_SECRET=your_secret_key
```

Get keys from: https://testnet.binancefuture.com

---

## -> Run the Bot

Run from project root with `python cli.py`, or, after `pip install -e .`, use the
`trading-bot` command from anywhere.

### Market Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.004
# or, once installed:
trading-bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.004
```

### Limit Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.004 --price 30000
```

### Stop-Market Order

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.004 --stop-price 28000
```

---

## -> Sample output

Illustrative only — order ID, quantities, and prices below are placeholders, not a real
trade:

```
         📋  ORDER REQUEST SUMMARY
=======================================================
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.004
=======================================================

         ✅  ORDER RESPONSE
=======================================================
  Order ID     : 123456789
  Client OID   : x-XXXXXXXXXXXXXXXXXXXXXX
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Status       : NEW
  Orig Qty     : 0.004
  Executed Qty : 0.000
  Time in Force: GTC
=======================================================

  🎉 SUCCESS — Market order placed! Order ID: 123456789
```

---

## -> Limitations / roadmap

- **Testnet only** — the base URL is hardcoded to `https://testnet.binancefuture.com`;
  there is no mainnet mode.
- **Offline symbol validation** — `validate_symbol` checks format
  (`[A-Z0-9_]+`) only; it does not call `/fapi/v1/exchangeInfo` to confirm the symbol is
  actually listed. Next step: validate against live exchange info.
- **No OCO or trailing-stop orders** — only MARKET, LIMIT, and STOP_MARKET are
  implemented.
- **No WebSocket streaming** — order status is read once from the REST response; there's
  no live fill/position tracking.

---

## -> Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for commit-message conventions, local test/lint
commands, and the branch/PR flow.

---

## -> Notes

- Use Binance Futures **Testnet only**
- Minimum order value: **100 USDT**
- Logs are saved in the `logs/` folder
