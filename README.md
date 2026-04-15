# Simplified Trading Bot (Binance Futures Testnet)

Small Python CLI application to place **BUY/SELL MARKET and LIMIT** orders on Binance Futures Testnet (USDT-M).

## Features

- Python 3.x CLI app
- Places MARKET and LIMIT orders
- Supports BUY and SELL
- Input validation and clear failure messages
- Structured code:
  - API client layer
  - order service layer
  - validation layer
  - CLI layer
- Logs API requests, responses, and errors to file

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  cli.py
  logs/
    market_order_example.log
    limit_order_example.log
  README.md
  requirements.txt
```

## Setup

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set your Binance Futures Testnet credentials:

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

## Run Examples

Base URL used by default: `https://testnet.binancefuture.com`

### MARKET order example

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### LIMIT order example

```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 95000
```

### Optional explicit credentials

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001 \
  --api-key "your_testnet_api_key" \
  --api-secret "your_testnet_api_secret"
```

## CLI Arguments

- `--symbol` required, example `BTCUSDT`
- `--side` required, one of `BUY`, `SELL`
- `--type` required, one of `MARKET`, `LIMIT`
- `--quantity` required, must be > 0
- `--price` required only for `LIMIT`, must be > 0
- `--base-url` optional, default `https://testnet.binancefuture.com`
- `--log-file` optional, default `logs/trading_bot.log`

## Output

The CLI prints:

- order request summary
- order response details (`orderId`, `status`, `executedQty`, `avgPrice`)
- success/failure message

## Logs

Runtime logs are written to the path provided by `--log-file` (default: `logs/trading_bot.log`).

Sample logs for one MARKET and one LIMIT order are provided:

- `logs/market_order_example.log`
- `logs/limit_order_example.log`

## Assumptions

- The account is enabled for Binance Futures Testnet.
- The provided API key/secret have permissions to place futures orders.
- Symbol precision and minimum notional constraints are validated by Binance. This app validates only general input shape and positivity.
