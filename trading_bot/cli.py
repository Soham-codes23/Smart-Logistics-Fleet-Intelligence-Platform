#!/usr/bin/env python3
"""
Trading Bot CLI — Entry point for placing orders on Binance Futures Testnet.

Usage:
    python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 2500
    python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 65000 --stop-price 65500
    python cli.py price --symbol BTCUSDT
"""

import sys
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from bot.client import BinanceClient
from bot.exceptions import BinanceAPIError, NetworkError, ValidationError
from bot.logging_config import setup_logging
from bot.orders import (
    format_order_response,
    place_limit_order,
    place_market_order,
    place_stop_limit_order,
)

# --- Rich console for formatted output ---
console = Console()
err_console = Console(stderr=True)

# --- Typer app ---
app = typer.Typer(
    name="trading-bot",
    help="🤖 Binance Futures Testnet Trading Bot — Place MARKET, LIMIT, and STOP-LIMIT orders.",
    add_completion=False,
    rich_markup_mode="rich",
)


def _print_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_price: Optional[float],
) -> None:
    """Print a formatted order request summary table."""
    table = Table(
        title="📋 Order Request Summary",
        show_header=True,
        header_style="bold cyan",
        border_style="bright_blue",
        title_style="bold bright_white",
    )
    table.add_column("Parameter", style="bold white", min_width=12)
    table.add_column("Value", style="bright_yellow", min_width=20)

    table.add_row("Symbol", symbol)
    table.add_row("Side", f"[green]{side}[/green]" if side == "BUY" else f"[red]{side}[/red]")
    table.add_row("Type", order_type)
    table.add_row("Quantity", str(quantity))

    if price is not None:
        table.add_row("Price", str(price))
    if stop_price is not None:
        table.add_row("Stop Price", str(stop_price))

    console.print()
    console.print(table)


def _print_order_response(formatted: dict[str, str], success: bool = True) -> None:
    """Print a formatted order response panel."""
    table = Table(
        show_header=False,
        border_style="green" if success else "red",
        pad_edge=True,
        expand=True,
    )
    table.add_column("Field", style="bold white", min_width=14)
    table.add_column("Value", style="bright_green" if success else "bright_red")

    for key, value in formatted.items():
        if value == "N/A":
            continue
        # Highlight specific fields
        if key == "Status":
            style = "bold bright_green" if value in ("FILLED", "NEW") else "bold bright_yellow"
            table.add_row(key, Text(value, style=style))
        elif key == "Side":
            style = "bold green" if value == "BUY" else "bold red"
            table.add_row(key, Text(value, style=style))
        else:
            table.add_row(key, str(value))

    status = formatted.get("Status", "UNKNOWN")
    emoji = "✅" if status in ("FILLED", "NEW") else "⚠️"
    title = f"{emoji} Order Response — {status}"

    console.print()
    console.print(Panel(table, title=title, border_style="green" if success else "yellow"))


def _print_error(title: str, message: str) -> None:
    """Print a formatted error panel."""
    err_console.print()
    err_console.print(
        Panel(
            f"[bright_red]{message}[/bright_red]",
            title=f"❌ {title}",
            border_style="red",
        )
    )


@app.command()
def order(
    symbol: str = typer.Option(
        ...,
        "--symbol", "-s",
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT).",
    ),
    side: str = typer.Option(
        ...,
        "--side",
        help="Order side: BUY or SELL.",
    ),
    order_type: str = typer.Option(
        ...,
        "--type", "-t",
        help="Order type: MARKET, LIMIT, or STOP_LIMIT.",
    ),
    quantity: float = typer.Option(
        ...,
        "--quantity", "-q",
        help="Order quantity (e.g., 0.001 for BTC).",
    ),
    price: Optional[float] = typer.Option(
        None,
        "--price", "-p",
        help="Limit price (required for LIMIT and STOP_LIMIT orders).",
    ),
    stop_price: Optional[float] = typer.Option(
        None,
        "--stop-price",
        help="Stop trigger price (required for STOP_LIMIT orders).",
    ),
    yes: bool = typer.Option(
        False,
        "--yes", "-y",
        help="Skip confirmation prompt.",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose", "-v",
        help="Enable verbose (DEBUG) logging to console.",
    ),
) -> None:
    """Place an order on Binance Futures Testnet.

    Supports MARKET, LIMIT, and STOP-LIMIT orders for any available
    trading pair on Binance Futures Testnet (USDT-M).
    """
    # Initialize logging
    setup_logging(verbose=verbose)

    # Normalize inputs for display
    symbol = symbol.upper()
    side = side.upper()
    order_type = order_type.upper()

    # Print request summary
    _print_request_summary(symbol, side, order_type, quantity, price, stop_price)

    # Confirmation prompt
    if not yes:
        console.print()
        confirm = typer.confirm("  ➤ Place this order?", default=False)
        if not confirm:
            console.print("\n  [dim]Order cancelled.[/dim]\n")
            raise typer.Exit(code=0)

    # Place order
    try:
        with BinanceClient() as client:
            if order_type == "MARKET":
                response = place_market_order(client, symbol, side, quantity)
            elif order_type == "LIMIT":
                response = place_limit_order(client, symbol, side, quantity, price)
            elif order_type == "STOP_LIMIT":
                response = place_stop_limit_order(
                    client, symbol, side, quantity, price, stop_price
                )
            else:
                _print_error("Invalid Order Type", f"Unknown order type: {order_type}")
                raise typer.Exit(code=1)

        # Format and display response
        formatted = format_order_response(response)
        _print_order_response(formatted, success=True)

        console.print(
            f"\n  [bold bright_green]✅ {order_type} {side} order placed successfully![/bold bright_green]\n"
        )

    except ValidationError as e:
        _print_error("Validation Error", f"{e.field}: {e.detail}")
        raise typer.Exit(code=1)

    except BinanceAPIError as e:
        _print_error(
            "Binance API Error",
            f"Code {e.code}: {e.message}",
        )
        raise typer.Exit(code=1)

    except NetworkError as e:
        _print_error("Network Error", e.detail)
        raise typer.Exit(code=1)

    except ValueError as e:
        _print_error("Configuration Error", str(e))
        raise typer.Exit(code=1)

    except Exception as e:
        _print_error("Unexpected Error", str(e))
        raise typer.Exit(code=1)


@app.command()
def price(
    symbol: str = typer.Option(
        ...,
        "--symbol", "-s",
        help="Trading pair symbol (e.g., BTCUSDT).",
    ),
) -> None:
    """Fetch the current price for a trading pair."""
    setup_logging()

    symbol = symbol.upper()

    try:
        with BinanceClient() as client:
            result = client.get_ticker_price(symbol)

        console.print()
        console.print(
            Panel(
                f"[bold bright_yellow]{result['price']}[/bold bright_yellow]",
                title=f"💰 {result['symbol']} Current Price",
                border_style="bright_yellow",
            )
        )
        console.print()

    except BinanceAPIError as e:
        _print_error("Binance API Error", f"Code {e.code}: {e.message}")
        raise typer.Exit(code=1)

    except NetworkError as e:
        _print_error("Network Error", e.detail)
        raise typer.Exit(code=1)

    except ValueError as e:
        _print_error("Configuration Error", str(e))
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
