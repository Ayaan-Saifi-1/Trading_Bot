from binance.client import Client
from .logging_config import BINANCE_API_KEY, BINANCE_API_SECRET, get_logger

logger = get_logger(__name__)

def get_binance_client(require_auth: bool = True) -> Client:
    """Initializes and returns the Binance client for the Futures Testnet."""
    if require_auth and (not BINANCE_API_KEY or not BINANCE_API_SECRET):
        logger.error("API Keys are missing. Please check your .env file.")
        raise ValueError("API Keys are missing. Please check your .env file.")
    
    try:
        # Initialize client. Testnet must be explicitly set to True
        client = Client(BINANCE_API_KEY or "", BINANCE_API_SECRET or "", testnet=True)
        
        # Verify connection by pinging the server
        client.futures_ping()
        logger.info("Successfully connected to Binance Futures Testnet.")
        
        return client
    except Exception as e:
        logger.error(f"Failed to connect to Binance Futures Testnet: {e}")
        raise

def get_current_price(client: Client, symbol: str) -> float:
    """Fetches the live current price for a given symbol."""
    try:
        response = client.futures_symbol_ticker(symbol=symbol)
        return float(response['price'])
    except Exception as e:
        logger.error(f"Failed to fetch live price for {symbol}: {e}")
        return 0.0

def get_available_balance(client: Client, asset: str = "USDT") -> float:
    """Fetches the available balance for a specific asset."""
    try:
        account_info = client.futures_account()
        for asset_info in account_info.get('assets', []):
            if asset_info['asset'] == asset:
                return float(asset_info['availableBalance'])
        return 0.0
    except Exception as e:
        logger.error(f"Failed to fetch balance for {asset}: {e}")
        return 0.0
