# -*- coding: utf-8 -*-
"""
Rich console UI components for Stablecoin Payment Gateway.
"""
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich import box
import logging
logger = logging.getLogger(__name__)

console = Console()

VERSION = "2.6.0"
TITLE = "Stablecoin Payment Gateway"


def print_banner():
    logger.debug(">>> Entering print_banner()", extra={"event.action": "print_banner"})
    console.print()
    console.print(
        Panel(
            f"[bold white]{TITLE}[/bold white] [dim]v{VERSION}[/dim]\n"
            "[dim]Self-Hosted x402 Stablecoin Payment Gateway[/dim]",
            border_style="bright_green",
            box=box.DOUBLE,
            padding=(1, 2),
        )
    )
    console.print()
    logger.debug("<<< Exiting print_banner()", extra={"event.action": "print_banner"})


def show_menu_table(menu_items):
    """Display menu table and return user choice."""
    logger.debug(">>> Entering show_menu_table(menu_items=%s)", menu_items, extra={"event.action": "show_menu_table", "logrite.menu_items": menu_items})
    table = Table(
        title=f"[bold bright_green]{TITLE}[/bold bright_green]",
        box=box.DOUBLE_EDGE,
        border_style="bright_green",
        title_style="bold white",
        show_header=True,
        header_style="bold bright_white",
        padding=(0, 2),
    )
    table.add_column("#", style="bold yellow", justify="center", width=4)
    table.add_column("Icon", style="white", justify="center", width=4)
    table.add_column("Action", style="white", min_width=30)
    table.add_column("Description", style="dim", min_width=30)

    for idx, icon, action, desc in menu_items:
        style = "bold red" if action.lower() == "exit" else "white"
        logger.debug("show_menu_table(menu_items=%s): style → %s", menu_items, style, extra={"event.action": "show_menu_table", "logrite.menu_items": menu_items})
        table.add_row(idx, icon, f"[{style}]{action}[/{style}]", desc)

    console.print()
    console.print(table)
    console.print()

    choice = console.input("[bold bright_green]  Select option >[/] ").strip()
    logger.debug("show_menu_table(menu_items=%s): choice → %s", menu_items, choice, extra={"event.action": "show_menu_table", "logrite.menu_items": menu_items})
    logger.debug("<<< Exiting show_menu_table(menu_items=%s)", menu_items, extra={"event.action": "show_menu_table", "logrite.menu_items": menu_items})
    return choice


def print_success(message):
    logger.debug(">>> Entering print_success(message=%s)", message, extra={"event.action": "print_success", "logrite.message": message})
    console.print(f"  [bold green]✓[/bold green] {message}")
    logger.debug("<<< Exiting print_success(message=%s)", message, extra={"event.action": "print_success", "logrite.message": message})


def print_error(message):
    logger.debug(">>> Entering print_error(message=%s)", message, extra={"event.action": "print_error", "logrite.message": message})
    console.print(f"  [bold red]✗[/bold red] {message}")
    logger.debug("<<< Exiting print_error(message=%s)", message, extra={"event.action": "print_error", "logrite.message": message})


def print_info(message):
    logger.debug(">>> Entering print_info(message=%s)", message, extra={"event.action": "print_info", "logrite.message": message})
    console.print(f"  [bold blue]ℹ[/bold blue] {message}")
    logger.debug("<<< Exiting print_info(message=%s)", message, extra={"event.action": "print_info", "logrite.message": message})


def print_warning(message):
    logger.debug(">>> Entering print_warning(message=%s)", message, extra={"event.action": "print_warning", "logrite.message": message})
    console.print(f"  [bold yellow]⚠[/bold yellow] {message}")
    logger.debug("<<< Exiting print_warning(message=%s)", message, extra={"event.action": "print_warning", "logrite.message": message})


def separator():
    logger.debug(">>> Entering separator()", extra={"event.action": "separator"})
    console.print("[dim]─" * 60 + "[/dim]")
    logger.debug("<<< Exiting separator()", extra={"event.action": "separator"})


def progress_bar(description, total=100, transient=False):
    logger.debug(">>> Entering progress_bar(description=%s,total=%s,transient=%s)", description, total, transient, extra={"event.action": "progress_bar", "logrite.description": description, "logrite.total": total, "logrite.transient": transient})
    logger.debug("<<< Exiting progress_bar(description=%s,total=%s,transient=%s)", description, total, transient, extra={"event.action": "progress_bar", "logrite.description": description, "logrite.total": total, "logrite.transient": transient})
    return Progress(
        SpinnerColumn(),
        TextColumn("[bold bright_green]{task.description}"),
        BarColumn(bar_width=40, complete_style="bright_green", finished_style="bright_green"),
        TextColumn("[bold]{task.percentage:>3.0f}%"),
        console=console,
        transient=transient,
    )


def show_simple_list(title, items):
    """Display a simple list of items with a title."""
    logger.debug(">>> Entering show_simple_list(title=%s,items=%s)", title, items, extra={"event.action": "show_simple_list", "logrite.title": title, "logrite.items": items})
    if title:
        console.print(f"\n[bold bright_green]{title}[/bold bright_green]")
    for item in items:
        console.print(f"  [bright_white]•[/] {item}")
    logger.debug("<<< Exiting show_simple_list(title=%s,items=%s)", title, items, extra={"event.action": "show_simple_list", "logrite.title": title, "logrite.items": items})
    console.print()
