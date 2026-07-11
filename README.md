# Binance Futures Testnet Trading Bot

A simple Python CLI application to place Market and Limit orders on Binance Futures Testnet.

---

## -> Setup:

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

---

### 4. Add API credentials

Create a `.env` file and add:

```
BINANCE_API_KEY=your_api_key
BINANCE_API_SECRET=your_secret_key
```

Get keys from: https://testnet.binancefuture.com

---

## -> Run the Bot:

Run from project root (where `cli.py` is located)

### Market Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.004
```

### Limit Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.004 --price 30000
```

---

## -> Notes:

- Use Binance Futures **Testnet only**
- Minimum order value: **100 USDT**
- Logs are saved in the `logs/` folder
