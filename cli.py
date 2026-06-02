import typer
from typing import Optional

from bot.client import get_binance_client, get_current_price, get_available_balance
from bot.validators import Side, OrderType, validate_symbol, validate_quantity, validate_price
from bot.orders import place_market_order, place_limit_order, cancel_all_orders
from binance.exceptions import BinanceAPIException, BinanceRequestException

app = typer.Typer(help="Binance Futures Testnet Trading Bot CLI", rich_markup_mode=None)

def execute_trade(symbol: str, side: Side, order_type: OrderType, quantity: float, price: Optional[float] = None):
    try:
        valid_symbol = validate_symbol(symbol)
        valid_quantity = validate_quantity(quantity)
        valid_price = validate_price(price, order_type)

        typer.secho("Fetching live market data...", fg=typer.colors.BLUE)
        
        auth_client = None
        balance = 0.0
        live_price = 0.0
        try:
            # Try to connect once with auth to get both balance and price
            auth_client = get_binance_client(require_auth=True)
            balance = get_available_balance(auth_client, "USDT")
            live_price = get_current_price(auth_client, valid_symbol)
        except Exception:
            # Fallback to public client if keys are missing
            public_client = get_binance_client(require_auth=False)
            live_price = get_current_price(public_client, valid_symbol)

        # Summary before execution
        typer.secho("\n--- Order Summary ---", fg=typer.colors.CYAN, bold=True)
        typer.echo(f"Symbol:     {valid_symbol}")
        if live_price > 0:
            typer.echo(f"Live Price: ${live_price:,.2f}")
        typer.echo(f"Available:  ${balance:,.2f} USDT")
        typer.echo(f"Side:       {side.value}")
        typer.echo(f"Type:       {order_type.value}")
        typer.echo(f"Quantity:   {valid_quantity}")
        if order_type == OrderType.LIMIT:
            typer.echo(f"Target Px:  {valid_price}")
        typer.echo("-" * 21)
        
        confirm = typer.confirm("Do you want to proceed with this order?", default=True)
        if not confirm:
            typer.secho("Order cancelled by user.", fg=typer.colors.YELLOW)
            raise typer.Exit()

        typer.secho("Connecting to Binance Testnet...", fg=typer.colors.BLUE)
        if not auth_client:
            auth_client = get_binance_client(require_auth=True)
        
        if order_type == OrderType.MARKET:
            response = place_market_order(auth_client, valid_symbol, side, valid_quantity)
        elif order_type == OrderType.LIMIT:
            response = place_limit_order(auth_client, valid_symbol, side, valid_quantity, valid_price)

        # Success Output
        typer.secho("\n[SUCCESS] Order placed successfully!", fg=typer.colors.GREEN, bold=True)
        typer.echo(f"Order ID:     {response.get('orderId', 'N/A')}")
        typer.echo(f"Status:       {response.get('status', 'N/A')}")
        typer.echo(f"Executed Qty: {response.get('executedQty', 'N/A')}")
        typer.echo(f"Avg Price:    {response.get('avgPrice', 'N/A')}")

    except ValueError as ve:
        typer.secho(f"\nValidation Error: {ve}", fg=typer.colors.RED, bold=True)
    except BinanceAPIException as e:
        typer.secho(f"\nBinance API Error: {e.message}", fg=typer.colors.RED, bold=True)
    except BinanceRequestException as e:
        typer.secho(f"\nNetwork Error: Could not connect to Binance.", fg=typer.colors.RED, bold=True)
    except typer.Exit:
        pass
    except Exception as e:
        typer.secho(f"\nUnexpected Error: {e}", fg=typer.colors.RED, bold=True)

@app.command()
def trade(
    symbol: str = typer.Argument(..., help="Trading pair symbol, e.g., BTCUSDT"),
    side: Side = typer.Argument(..., help="Side of the trade: BUY or SELL"),
    order_type: OrderType = typer.Argument(..., help="Type of order: MARKET or LIMIT"),
    quantity: float = typer.Argument(..., help="Amount to trade"),
    price: Optional[float] = typer.Option(None, "--price", "-p", help="Required for LIMIT orders")
):
    """Place an order on the Binance Futures Testnet."""
    execute_trade(symbol, side, order_type, quantity, price)

@app.command(name="cancel-all")
def cancel_all(symbol: str = typer.Argument(..., help="Trading pair symbol, e.g., BTCUSDT")):
    """Cancels all open orders for a specific symbol."""
    try:
        auth_client = get_binance_client(require_auth=True)
        response = cancel_all_orders(auth_client, symbol)
        typer.secho(f"[SUCCESS] Successfully cancelled all open orders for {symbol}.", fg=typer.colors.GREEN, bold=True)
    except Exception as e:
        typer.secho(f"Failed to cancel orders: {e}", fg=typer.colors.RED)

@app.command()
def interactive():
    """Launch the interactive trading wizard."""
    typer.secho("Welcome to the Interactive Trading Wizard!", fg=typer.colors.CYAN, bold=True)
    
    symbol = typer.prompt("Which symbol do you want to trade?", default="BTCUSDT").upper()
    
    side_str = typer.prompt("Do you want to BUY or SELL?", default="BUY").upper()
    try:
        side = Side(side_str)
    except ValueError:
        typer.secho("Invalid side. Must be BUY or SELL.", fg=typer.colors.RED)
        return

    order_type_str = typer.prompt("Order Type? (MARKET, LIMIT)", default="MARKET").upper()
    try:
        order_type = OrderType(order_type_str)
    except ValueError:
        typer.secho("Invalid order type. Must be MARKET or LIMIT.", fg=typer.colors.RED)
        return

    quantity = typer.prompt("Quantity to trade?", type=float)
    
    price = None
    if order_type == OrderType.LIMIT:
        price = typer.prompt("What is your target price?", type=float)

    execute_trade(symbol, side, order_type, quantity, price)

if __name__ == "__main__":
    app()
