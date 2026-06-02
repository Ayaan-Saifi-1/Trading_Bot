from enum import Enum
from typing import Optional

class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"

def validate_symbol(symbol: str) -> str:
    """Ensure symbol is uppercase and seems valid (basic check)."""
    symbol = symbol.upper().strip()
    if not symbol.endswith("USDT"):
        raise ValueError("Symbol must end with USDT (e.g., BTCUSDT) for USDT-M Futures.")
    return symbol

def validate_quantity(quantity: float) -> float:
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")
    return quantity

def validate_price(price: Optional[float], order_type: OrderType) -> Optional[float]:
    """Validates that price is provided and strictly positive for LIMIT orders."""
    if order_type == OrderType.LIMIT:
        if price is None:
            raise ValueError("Price must be provided for LIMIT orders.")
        if price <= 0:
            raise ValueError("Price must be strictly positive.")
    return price
