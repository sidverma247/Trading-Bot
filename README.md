# Trading Bot – Binance Futures Testnet (USDT-M)

A clean, production-style Python CLI for placing orders on Binance Futures Testnet.  
Supports **Market**, **Limit**, and **Stop-Market** order types with full validation, structured logging, and proper error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance client wrapper (Testnet)
│   ├── orders.py          # Order placement + response formatting
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logging setup
├── cli.py                 # CLI entry point (argparse)
├── requirements.txt
├── .env.example
├── market_order.log       # Sample log – MARKET order
├── limit_order.log        # Sample log – LIMIT order
└── README.md
```

---

## Setup

### 1. Clone & install dependencies

```bash
git clone <repo-url>
cd trading_bot
pip install -r requirements.txt
```

### 2. Get Testnet credentials

1. Register at [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Generate an API key + secret from the account dashboard.

### 3. Configure environment

Create a `.env` file in the project root:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> **Never commit your `.env` file.** It is already listed in `.gitignore`.

---

## Usage

```
python cli.py --symbol SYMBOL --side {BUY,SELL} --type {MARKET,LIMIT,STOP} \
              --quantity QTY [--price PRICE] [--stop-price STOP_PRICE] \
              [--log-file FILE]
```

### Examples

**Market BUY**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Limit SELL**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 45000
```

**Stop-Market BUY** *(bonus order type)*
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.001 --stop-price 25000
```

**Custom log file**
```bash
python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.01 --log-file logs/eth_market.log
```

### Sample output

```
┌─────────────────────────────────────────┐
│           ORDER REQUEST                 │
├─────────────────────────────────────────┤
│  Symbol     : BTCUSDT                   │
│  Side       : BUY                       │
│  Type       : MARKET                    │
│  Quantity   : 0.001                     │
│  Price      : N/A                       │
│  Stop Price : N/A                       │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│           ORDER RESPONSE                │
├─────────────────────────────────────────┤
│  Order ID   : 3928475610                │
│  Symbol     : BTCUSDT                   │
│  Side       : BUY                       │
│  Type       : MARKET                    │
│  Status     : FILLED                    │
│  Orig Qty   : 0.001                     │
│  Exec Qty   : 0.001                     │
│  Avg Price  : 42815.30                  │
└─────────────────────────────────────────┘

✅  Order placed successfully!
```

---

## Features

| Feature | Details |
|---|---|
| **Order types** | MARKET, LIMIT, STOP-MARKET (bonus) |
| **Sides** | BUY and SELL |
| **Validation** | Symbol, side, type, quantity, price/stop-price rules |
| **Logging** | Timestamped file + console; level INFO; noisy libs silenced |
| **Error handling** | API errors, network failures, invalid input — all caught and reported cleanly |
| **Config** | `.env` via `python-dotenv`; no hardcoded secrets |
| **Testnet URL** | `https://testnet.binancefuture.com` |

---

## Assumptions

- All orders are placed on **USDT-M Futures Testnet** only.  
- Quantity precision must match Binance symbol filters (e.g. BTCUSDT minimum 0.001).  
- For LIMIT orders `timeInForce` is set to `GTC` (Good Till Cancelled) by default.  
- For STOP orders the `STOP_MARKET` type is used (triggers a market order at the stop price).

---

## Log files

Two sample log files are included in the repo:

- `market_order.log` – output from a successful MARKET BUY
- `limit_order.log` – output from a successful LIMIT SELL (status `NEW`, awaiting fill)
