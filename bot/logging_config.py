import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BINANCE_API_KEY = os.getenv("BINANCE_API_KEY")
BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET")

# Ensure logs directory exists relative to the current working directory
os.makedirs("logs", exist_ok=True)

# Configure logging to write to a file so the CLI output remains clean
logger = logging.getLogger("trading_bot")
logger.setLevel(logging.INFO)

# Prevent adding multiple handlers if logger is imported multiple times
if not logger.handlers:
    file_handler = logging.FileHandler("logs/bot.log")
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

def get_logger(module_name: str) -> logging.Logger:
    """Returns a logger instance specifically for the module calling it."""
    return logger.getChild(module_name)
