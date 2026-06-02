from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from .logging_config import get_logger
from .validators import Side

logger = get_logger(__name__)

def place_market_order(client: Client, symbol: str, side: Side, quantity: float) -> dict:
    """Places a MARKET order on Binance Futures Testnet."""
    logger.info(f"Attempting to place MARKET {side.value} order for {quantity} {symbol}")
    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side.value,
            type='MARKET',
            quantity=quantity
        )
        logger.info(f"MARKET order successful. Order ID: {response.get('orderId')}")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception: {e.status_code} - {e.message}")
        raise
    except BinanceRequestException as e:
        logger.error(f"Network error connecting to Binance: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise

def place_limit_order(client: Client, symbol: str, side: Side, quantity: float, price: float) -> dict:
    """Places a LIMIT order on Binance Futures Testnet."""
    logger.info(f"Attempting to place LIMIT {side.value} order for {quantity} {symbol} at {price}")
    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side.value,
            type='LIMIT',
            timeInForce='GTC', # Good Till Canceled is required for LIMIT orders
            quantity=quantity,
            price=price
        )
        logger.info(f"LIMIT order successful. Order ID: {response.get('orderId')}")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception: {e.status_code} - {e.message}")
        raise
    except BinanceRequestException as e:
        logger.error(f"Network error connecting to Binance: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise



def cancel_all_orders(client: Client, symbol: str) -> dict:
    """Cancels all open orders for a specific symbol on Binance Futures Testnet."""
    logger.info(f"Attempting to cancel all orders for {symbol}")
    try:
        response = client.futures_cancel_all_open_orders(symbol=symbol)
        logger.info(f"Successfully cancelled all orders for {symbol}.")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception: {e.status_code} - {e.message}")
        raise
    except BinanceRequestException as e:
        logger.error(f"Network error connecting to Binance: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise
