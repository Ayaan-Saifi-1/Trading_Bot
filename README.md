# Binance Futures Trading Bot (Testnet)

A Python command-line application to place trades on the Binance Futures Testnet.

## Setup Instructions

1. Clone this repository.
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and add your Binance Testnet API keys:
   ```env
   BINANCE_API_KEY=your_testnet_key_here
   BINANCE_API_SECRET=your_testnet_secret_here
   ```

## Running the Bot

The CLI is built using `typer` to provide a clean, type-safe interface. It supports three primary modes:

### 1. Interactive Mode (Recommended)
Launches a step-by-step wizard, providing real-time market data and balance checks before execution.
```bash
python cli.py interactive
```

### 2. Fast Trading CLI
Executes trades directly via command-line arguments. Supports `MARKET`, `LIMIT`, and `STOP_MARKET` (Bonus) order types.
```bash
python cli.py trade BTCUSDT BUY MARKET 0.01
```

### 3. Order Management
Clears all open orders for a specific symbol on the Testnet.
```bash
python cli.py cancel-all BTCUSDT
```

---

## Code Architecture

The codebase follows a modular design pattern to separate concerns and ensure maintainability.

### 1. `bot/config.py` (Configuration & Logging)
Handles secure loading of API credentials via `python-dotenv` to prevent secret leakage. It configures Python's native `logging` module to output API requests, responses, and errors to `logs/bot.log`.

### 2. `bot/client.py` (API Layer)
Wraps the `python-binance` library. It explicitly routes all requests to the Futures Testnet. It exposes public endpoints (e.g., `get_current_price`) to allow the UI to fetch live market data without requiring authentication.

### 3. `bot/validators.py` (Validation Layer)
Ensures data integrity before any network requests are made. It validates symbol formats, ensures positive quantities, and enforces price requirements for `LIMIT` and `STOP_MARKET` orders, preventing unnecessary API rate-limit consumption.

### 4. `bot/orders.py` (Execution Layer)
Contains the core business logic for executing specific order types. All external API calls are wrapped in strict `try/except` blocks to gracefully handle `BinanceAPIException` and `BinanceRequestException` errors.

### 5. `main.py` (CLI Interface)
The entry point. It orchestrates the validation, market data fetching, user confirmation, and final execution, presenting the user with clear, color-coded terminal output.
