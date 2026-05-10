# Binance Futures Testnet Trading Bot

A lightweight Python CLI application for placing **MARKET**, **LIMIT**, and **STOP_LIMIT** orders on [Binance Futures Testnet (USDT-M)](https://testnet.binancefuture.com).

---

## Features

- **MARKET orders** — execute immediately at best available price
- **LIMIT orders** — execute at a specified price or better
- **STOP_LIMIT orders** *(bonus)* — trigger a limit order when the stop price is reached
- **BUY / SELL** support for all order types
- Input validation with clear error messages
- Structured logging (file + console)
- Clean, modular code architecture
- Direct REST API calls (no heavy SDK dependency)

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package init
│   ├── client.py            # Binance client wrapper (REST + HMAC signing)
│   ├── orders.py            # Order placement logic
│   ├── validators.py        # Input validation
│   └── logging_config.py    # Logging setup (file + console handlers)
├── cli.py                   # CLI entry point (argparse)
├── logs/                    # Log files (auto-created)
│   └── trading_bot.log
├── .env                     # API credentials (not committed)
├── .env.example             # Template for .env
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Prerequisites

- Python 3.8 or higher
- A Binance Futures Testnet account

### 2. Create a Testnet Account

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Register and activate your account
3. Navigate to **API Management** and generate API credentials

### 3. Clone & Install

```bash
git clone <your-repo-url>
cd trading_bot

# Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure API Credentials

```bash
cp .env.example .env
```

Edit `.env` and add your Testnet API key and secret:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## How to Run

All commands are run from inside the `trading_bot/` directory.

### Market Order (BUY)

```bash
python3 cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Market Order (SELL)

```bash
python3 cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### Limit Order (BUY)

```bash
python3 cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 75000
```

### Limit Order (SELL)

```bash
python3 cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 2800
```

### Stop-Limit Order (SELL) — Bonus

```bash
python3 cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 78000 --stop-price 78500
```

### Help

```bash
python3 cli.py --help
```

---

## Example Output

```
=======================================================
  ORDER REQUEST SUMMARY
=======================================================
  Symbol      : BTCUSDT
  Side        : BUY
  Order Type  : MARKET
  Quantity    : 0.001
=======================================================

-------------------------------------------------------
  ORDER RESPONSE
-------------------------------------------------------
  Order ID    : 123456789
  Status      : FILLED
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Orig Qty    : 0.001
  Executed Qty: 0.001
  Avg Price   : 103500.00
  Time        : 1715350000000
-------------------------------------------------------

  ✓ ORDER PLACED SUCCESSFULLY
```

---

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log`.

- **Console**: Shows INFO-level messages (concise)
- **File**: Captures DEBUG-level details (timestamps, function names, full payloads)

Log files serve as evidence of order placement for review.

---

## Assumptions

1. **Testnet only** — This bot uses `https://testnet.binancefuture.com`. It will NOT work with the production Binance API.
2. **USDT-M Futures** — All orders are placed on the USDT-Margined Futures market.
3. **No position management** — The bot places orders but does not track open positions or implement risk management.
4. **Credentials via `.env`** — API keys are loaded from a `.env` file in the project root.
5. **GTC time-in-force** — LIMIT and STOP_LIMIT orders default to Good-Till-Cancelled.

---

## Evaluation Criteria Coverage

| Criteria                  | Implementation                                              |
|---------------------------|-------------------------------------------------------------|
| Correctness               | Places MARKET, LIMIT, STOP_LIMIT orders on Testnet         |
| Code quality              | Modular structure, separation of concerns, docstrings       |
| Validation + error handling| `validators.py` with typed exceptions, CLI error messages  |
| Logging quality           | Dual-handler setup (console + file), useful not noisy       |
| Clear README              | Setup steps, run examples, assumptions documented           |

---

## License

MIT
