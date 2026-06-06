# 🤖 Binance Futures Testnet Trading Bot

A Python CLI application for placing **MARKET**, **LIMIT**, and **STOP-LIMIT** orders on [Binance Futures Testnet (USDT-M)](https://testnet.binancefuture.com).

## Features

- ✅ Place **Market**, **Limit**, and **Stop-Limit** orders
- ✅ Support for **BUY** and **SELL** sides
- ✅ Rich CLI output with formatted tables and panels
- ✅ Structured logging (file + console) with rotation
- ✅ Comprehensive input validation
- ✅ Error handling for API, network, and validation failures
- ✅ Confirmation prompts before placing orders

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package init
│   ├── client.py            # Binance API client (auth, signing, HTTP)
│   ├── orders.py            # Order placement logic
│   ├── validators.py        # Input validation
│   ├── logging_config.py    # Logging setup (file + console)
│   └── exceptions.py        # Custom exception classes
├── logs/                    # Log files (auto-created)
├── cli.py                   # CLI entry point
├── README.md
├── requirements.txt
├── .env.example
└── .gitignore
```

## Setup

### Prerequisites

- Python 3.10+ (tested on 3.12)
- A [Binance Futures Testnet](https://testnet.binancefuture.com) account with API credentials

### 1. Clone & Navigate

```bash
cd trading_bot
```

### 2. Create Virtual Environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Credentials

Copy the example env file and add your testnet API keys:

```bash
cp .env.example .env
```

Edit `.env`:
```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> **Note:** Get your testnet API keys at https://testnet.binancefuture.com by logging in and generating them from the API Management page.

## Usage

### View Help

```bash
python cli.py --help
python cli.py order --help
python cli.py price --help
```

### Check Current Price

```bash
python cli.py price --symbol BTCUSDT
```

### Place a Market Order

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order

```bash
python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 2500.00
```

### Place a Stop-Limit Order (Bonus)

```bash
python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 65000 --stop-price 65500
```

### Skip Confirmation Prompt

Add `--yes` or `-y` to skip the confirmation prompt:

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --yes
```

### Verbose Logging

Add `--verbose` or `-v` for debug output in the console:

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --verbose
```

## CLI Options Reference

| Option | Short | Description | Required |
|--------|-------|-------------|----------|
| `--symbol` | `-s` | Trading pair (e.g., BTCUSDT) | ✅ |
| `--side` | | BUY or SELL | ✅ |
| `--type` | `-t` | MARKET, LIMIT, or STOP_LIMIT | ✅ |
| `--quantity` | `-q` | Order quantity | ✅ |
| `--price` | `-p` | Limit price | For LIMIT/STOP_LIMIT |
| `--stop-price` | | Stop trigger price | For STOP_LIMIT |
| `--yes` | `-y` | Skip confirmation | ❌ |
| `--verbose` | `-v` | Debug console output | ❌ |

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log`:

- **File**: DEBUG level with rotation (5 MB max, 3 backups)
- **Console**: INFO level (DEBUG with `--verbose`)

Log format:
```
[2026-06-02 14:15:00] INFO     | bot.orders           | Placing MARKET order: ...
[2026-06-02 14:15:01] DEBUG    | bot.client           | API Request: POST /fapi/v1/order | params={...}
[2026-06-02 14:15:01] DEBUG    | bot.client           | API Response: status=200 | body={...}
```

## Error Handling

The bot handles three categories of errors:

| Error Type | Cause | Example |
|------------|-------|---------|
| **ValidationError** | Invalid user input | Missing price for LIMIT order |
| **BinanceAPIError** | API rejection | Invalid symbol, insufficient margin |
| **NetworkError** | Connection failure | Timeout, DNS resolution failure |

All errors are:
1. Logged to the log file with full details
2. Displayed in the CLI with a formatted error panel
3. Exit with code 1

## Assumptions

- This bot is designed **exclusively for the Binance Futures Testnet**. No real funds are at risk.
- The testnet base URL is `https://testnet.binancefuture.com`.
- API credentials are loaded from environment variables or a `.env` file.
- The bot uses HMAC-SHA256 request signing as per the Binance API specification.
- Market orders execute immediately; limit orders remain open until filled or cancelled.
- For Stop-Limit orders, the Binance Futures API type `STOP` is used (which acts as a stop-limit order with `timeInForce=GTC`).
- Quantity precision must match the symbol's lot size filter on Binance (e.g., 0.001 for BTCUSDT).
