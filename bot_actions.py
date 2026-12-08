# -*- coding: utf-8 -*-
"""Bot actions for Stablecoin Payment Gateway — invoicing, payment links, webhooks, x402 paywalls, settlement monitoring and key management.

Realistic simulation layer with Rich output.
"""

import random
import time
from datetime import datetime

from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich import box

from pipeline.ui import (
    console,
    print_info,
    print_success,
    print_warning,
    print_error,
    separator,
)
import logging
logger = logging.getLogger(__name__)


_CHAINS = [
    ("Ethereum", "ETH", 12), ("Base", "ETH", 12), ("BNB Chain", "BNB", 15),
    ("Polygon", "POL", 64), ("Arbitrum", "ETH", 12), ("Tron", "TRX", 19),
    ("Solana", "SOL", 32), ("TON", "TON", 12),
]

_TOKENS = [("USDC", 6), ("USDT", 6), ("PYUSD", 6), ("DAI", 18)]

_EVENTS = [
    "invoice.created", "invoice.paid", "invoice.settled",
    "invoice.expired", "invoice.underpaid", "payout.completed",
]

_SCOPES = ["invoices:write", "invoices:read", "links:write", "webhooks:read", "reports:read"]


def _random_address() -> str:
    logger.debug(">>> Entering _random_address()", extra={"event.action": "_random_address"})
    logger.debug("<<< Exiting _random_address()", extra={"event.action": "_random_address"})
    return f"0x{random.randbytes(20).hex()}"


def _invoice_id() -> str:
    logger.debug(">>> Entering _invoice_id()", extra={"event.action": "_invoice_id"})
    logger.debug("<<< Exiting _invoice_id()", extra={"event.action": "_invoice_id"})
    return f"inv_{random.randbytes(8).hex()}"


def _link_slug() -> str:
    logger.debug(">>> Entering _link_slug()", extra={"event.action": "_link_slug"})
    logger.debug("<<< Exiting _link_slug()", extra={"event.action": "_link_slug"})
    return f"pay_{random.randbytes(5).hex()}"


def _amount() -> str:
    logger.debug(">>> Entering _amount()", extra={"event.action": "_amount"})
    logger.debug("<<< Exiting _amount()", extra={"event.action": "_amount"})
    return f"{random.uniform(5, 2500):,.2f}"


def _state_badge(state: str) -> str:
    logger.debug(">>> Entering _state_badge(state=%s)", state, extra={"event.action": "_state_badge", "logrite.state": state})
    colors = {
        "pending": "yellow", "confirming": "bright_blue",
        "settled": "bright_green", "expired": "dim",
    }
    logger.debug("<<< Exiting _state_badge(state=%s)", state, extra={"event.action": "_state_badge", "logrite.state": state})
    return f"[{colors.get(state, 'white')}]{state}[/{colors.get(state, 'white')}]"


def _invoice_card(cfg):
    logger.debug(">>> Entering _invoice_card(cfg=%s)", cfg, extra={"event.action": "_invoice_card", "logrite.cfg": cfg})
    chain = random.choice(_CHAINS)
    logger.debug("_invoice_card(cfg=%s): chain → %s", cfg, chain, extra={"event.action": "_invoice_card", "logrite.cfg": cfg})
    token = random.choice(_TOKENS)
    logger.warning("_invoice_card(cfg=%s): token → <redacted>", cfg, extra={"event.action": "_invoice_card", "logrite.cfg": cfg})
    inv = _invoice_id()
    logger.debug("_invoice_card(cfg=%s): inv → %s", cfg, inv, extra={"event.action": "_invoice_card", "logrite.cfg": cfg})
    amt = _amount()
    logger.debug("_invoice_card(cfg=%s): amt → %s", cfg, amt, extra={"event.action": "_invoice_card", "logrite.cfg": cfg})
    addr = _random_address()
    logger.debug("_invoice_card(cfg=%s): addr → %s", cfg, addr, extra={"event.action": "_invoice_card", "logrite.cfg": cfg})
    ttl = cfg.get("invoice", {}).get("ttl_minutes", 30)
    logger.debug("_invoice_card(cfg=%s): ttl → %s", cfg, ttl, extra={"event.action": "_invoice_card", "logrite.cfg": cfg})
    logger.debug("<<< Exiting _invoice_card(cfg=%s)", cfg, extra={"event.action": "_invoice_card", "logrite.cfg": cfg})
    return [
        ("Invoice ID", inv),
        ("Amount", f"{amt} {token[0]}"),
        ("Chain", chain[0]),
        ("Deposit Address", addr),
        ("Confirmations", f"0/{chain[2]}"),
        ("Expires In", f"{ttl} min"),
        ("Checkout URL", f"https://pay.example.com/i/{inv}"),
    ]


def _invoice_row():
    logger.debug(">>> Entering _invoice_row()", extra={"event.action": "_invoice_row"})
    chain = random.choice(_CHAINS)
    logger.debug("_invoice_row(): chain → %s", chain, extra={"event.action": "_invoice_row"})
    token = random.choice(_TOKENS)
    logger.warning("_invoice_row(): token → <redacted>", extra={"event.action": "_invoice_row"})
    state = random.choice(["pending", "confirming", "settled", "settled", "expired"])
    logger.debug("_invoice_row(): state → %s", state, extra={"event.action": "_invoice_row"})
    confs = chain[2] if state == "settled" else (0 if state in ("pending", "expired") else random.randint(1, chain[2] - 1))
    logger.debug("_invoice_row(): confs → %s", confs, extra={"event.action": "_invoice_row"})
    logger.debug("<<< Exiting _invoice_row()", extra={"event.action": "_invoice_row"})
    return (_invoice_id(), chain[0], token[0], _amount(),
            f"{confs}/{chain[2]}", _state_badge(state))


def _link_row():
    logger.debug(">>> Entering _link_row()", extra={"event.action": "_link_row"})
    clicks = random.randint(5, 400)
    logger.debug("_link_row(): clicks → %s", clicks, extra={"event.action": "_link_row"})
    conv = random.randint(0, clicks)
    logger.debug("_link_row(): conv → %s", conv, extra={"event.action": "_link_row"})
    state = random.choice(["active", "active", "active", "disabled"])
    logger.debug("_link_row(): state → %s", state, extra={"event.action": "_link_row"})
    badge = "[bright_green]active[/]" if state == "active" else "[dim]disabled[/]"
    logger.debug("_link_row(): badge → %s", badge, extra={"event.action": "_link_row"})
    logger.debug("<<< Exiting _link_row()", extra={"event.action": "_link_row"})
    return (f"https://pay.example.com/l/{_link_slug()}",
            f"{_amount()} USDC", str(clicks), str(conv), badge)


def _webhook_rows(cfg):
    logger.debug(">>> Entering _webhook_rows(cfg=%s)", cfg, extra={"event.action": "_webhook_rows", "logrite.cfg": cfg})
    out = []
    for event in _EVENTS:
        attempts = random.randint(1, 3)
        logger.debug("_webhook_rows(cfg=%s): attempts → %s", cfg, attempts, extra={"event.action": "_webhook_rows", "logrite.cfg": cfg})
        status = "[bright_green]200 OK[/]" if random.random() > 0.12 else "[red]Timeout[/]"
        logger.debug("_webhook_rows(cfg=%s): status → %s", cfg, status, extra={"event.action": "_webhook_rows", "logrite.cfg": cfg})
        latency = f"{random.randint(60, 480)} ms"
        logger.debug("_webhook_rows(cfg=%s): latency → %s", cfg, latency, extra={"event.action": "_webhook_rows", "logrite.cfg": cfg})
        out.append((event, f"https://merchant.example.com/hooks/{event.split('.')[0]}",
                    str(attempts), status, latency))
    logger.debug("<<< Exiting _webhook_rows(cfg=%s)", cfg, extra={"event.action": "_webhook_rows", "logrite.cfg": cfg})
    return out


def _key_rows():
    logger.debug(">>> Entering _key_rows()", extra={"event.action": "_key_rows"})
    out = []
    for i in range(random.randint(3, 5)):
        kid = f"mk_live_{random.randbytes(6).hex()}"
        logger.debug("_key_rows(): kid → %s", kid, extra={"event.action": "_key_rows"})
        created = "2026-0%d-%02d" % (random.randint(1, 9), random.randint(1, 28))
        logger.debug("_key_rows(): created → %s", created, extra={"event.action": "_key_rows"})
        scopes = ", ".join(random.sample(_SCOPES, random.randint(2, 4)))
        logger.debug("_key_rows(): scopes → %s", scopes, extra={"event.action": "_key_rows"})
        status = "[bright_green]Active[/]" if i else "[dim]Rotated[/]"
        logger.debug("_key_rows(): status → %s", status, extra={"event.action": "_key_rows"})
        out.append((kid, created, scopes, status))
    logger.debug("<<< Exiting _key_rows()", extra={"event.action": "_key_rows"})
    return out


def _x402_rows(cfg):
    logger.debug(">>> Entering _x402_rows(cfg=%s)", cfg, extra={"event.action": "_x402_rows", "logrite.cfg": cfg})
    x = cfg.get("x402", {})
    logger.debug("_x402_rows(cfg=%s): x → %s", cfg, x, extra={"event.action": "_x402_rows", "logrite.cfg": cfg})
    routes = x.get("paywall_routes", ["/api/premium"])
    logger.debug("_x402_rows(cfg=%s): routes → %s", cfg, routes, extra={"event.action": "_x402_rows", "logrite.cfg": cfg})
    logger.debug("<<< Exiting _x402_rows(cfg=%s)", cfg, extra={"event.action": "_x402_rows", "logrite.cfg": cfg})
    return [
        ("Facilitator", x.get("facilitator_url", "https://x402.org/facilitator"), "Verification & settlement"),
        ("Scheme", x.get("scheme", "exact"), "exact / upto / batch-settlement"),
        ("Paywall Routes", ", ".join(routes), "402-gated endpoints"),
    ("Payment Header", "X-PAYMENT", "Client → server payload"),
        ("Response Header", "PAYMENT-RESPONSE", "Settlement receipt"),
        ("Networks", "base, ethereum, polygon, arbitrum", "Server-controlled allowlist"),
    ]


def _chain_rows(cfg):
    logger.debug(">>> Entering _chain_rows(cfg=%s)", cfg, extra={"event.action": "_chain_rows", "logrite.cfg": cfg})
    out = []
    chains = cfg.get("chains", {})
    logger.debug("_chain_rows(cfg=%s): chains → %s", cfg, chains, extra={"event.action": "_chain_rows", "logrite.cfg": cfg})
    for name, native, confs in _CHAINS:
        key = name.lower().replace(" ", "_").replace("bnb_chain", "bsc")
        logger.warning("_chain_rows(cfg=%s): key → %s", cfg, key, extra={"event.action": "_chain_rows", "logrite.cfg": cfg})
        ccfg = chains.get(key, {})
        logger.debug("_chain_rows(cfg=%s): ccfg → %s", cfg, ccfg, extra={"event.action": "_chain_rows", "logrite.cfg": cfg})
        enabled = ccfg.get("enabled", True)
        logger.debug("_chain_rows(cfg=%s): enabled → %s", cfg, enabled, extra={"event.action": "_chain_rows", "logrite.cfg": cfg})
        rpc = ccfg.get("rpc", "public RPC")
        rpc = rpc[:28] + "..." if len(rpc) > 31 else rpc
        logger.debug("_chain_rows(cfg=%s): rpc → %s", cfg, rpc, extra={"event.action": "_chain_rows", "logrite.cfg": cfg})
        status = "[bright_green]Enabled[/]" if enabled else "[dim]Disabled[/]"
        logger.debug("_chain_rows(cfg=%s): status → %s", cfg, status, extra={"event.action": "_chain_rows", "logrite.cfg": cfg})
        tokens = ", ".join(t for t, _ in _TOKENS[:2]) if enabled else "—"
        logger.debug("_chain_rows(cfg=%s): tokens → <redacted>", cfg, extra={"event.action": "_chain_rows", "logrite.cfg": cfg})
        out.append((name, tokens, str(confs), rpc, status))
    logger.debug("<<< Exiting _chain_rows(cfg=%s)", cfg, extra={"event.action": "_chain_rows", "logrite.cfg": cfg})
    return out


def _export_rows(cfg):
    logger.debug(">>> Entering _export_rows(cfg=%s)", cfg, extra={"event.action": "_export_rows", "logrite.cfg": cfg})
    exp = cfg.get("export", {})
    logger.debug("_export_rows(cfg=%s): exp → %s", cfg, exp, extra={"event.action": "_export_rows", "logrite.cfg": cfg})
    fmt = exp.get("default_format", "csv")
    logger.debug("_export_rows(cfg=%s): fmt → %s", cfg, fmt, extra={"event.action": "_export_rows", "logrite.cfg": cfg})
    out_dir = exp.get("output_directory", "./exports")
    logger.debug("_export_rows(cfg=%s): out_dir → %s", cfg, out_dir, extra={"event.action": "_export_rows", "logrite.cfg": cfg})
    fname = "settlements_%s.%s" % (datetime.now().strftime("%Y%m%d_%H%M%S"), fmt)
    logger.debug("_export_rows(cfg=%s): fname → %s", cfg, fname, extra={"event.action": "_export_rows", "logrite.cfg": cfg})
    logger.debug("<<< Exiting _export_rows(cfg=%s)", cfg, extra={"event.action": "_export_rows", "logrite.cfg": cfg})
    return [
        ("Filename", fname),
        ("Format", fmt.upper()),
        ("Invoices", str(random.randint(40, 900))),
        ("Size", f"{random.randint(12, 480)} KB"),
        ("Path", f"{out_dir}/{fname}"),
    ]


def action_create_invoice(cfg: dict):
    """Create a fixed-amount invoice with a unique deposit address (simulation)."""
    logger.debug(">>> Entering action_create_invoice(cfg=%s)", cfg, extra={"event.action": "action_create_invoice", "logrite.cfg": cfg})
    console.print()
    print_info('Merchant: demo store · Mode: live')
    print_info('Non-custodial: funds settle directly to your wallet')
    separator()
    with Progress(
        SpinnerColumn(style="bright_green"),
        TextColumn("[bright_green]{task.description}"),
        BarColumn(bar_width=40, style="green", complete_style="bright_green"),
        console=console,
    ) as progress:
        task = progress.add_task('Creating invoice...', total=4)
        logger.debug("action_create_invoice(cfg=%s): task → %s", cfg, task, extra={"event.action": "action_create_invoice", "logrite.cfg": cfg})
        for step_label in ['Deriving unique deposit address (xpub)...',
         'Registering invoice on the gateway...',
         'Starting confirmation watcher...',
         'Building checkout page & QR payload...']:
            progress.update(task, description=step_label)
            time.sleep(0.35)
            progress.advance(task)

    table = Table(
        show_header=True,
        header_style="bold bright_green",
        border_style="green",
        box=box.ROUNDED,
        title="[bold bright_green]  INVOICE  [/]",
    )
    table.add_column('Property', style='bright_blue')
    table.add_column('Value', justify='right', style='bright_white')

    for row in _invoice_card(cfg):
        table.add_row(*row)


    console.print()
    console.print(table)
    console.print()
    print_success('Invoice created. Watcher is live.')
    print_info('Customer pays to the deposit address — webhook fires on confirmation.')
    logger.debug("<<< Exiting action_create_invoice(cfg=%s)", cfg, extra={"event.action": "action_create_invoice", "logrite.cfg": cfg})


def action_payment_links(cfg: dict):
    """List shareable payment links with conversion stats (simulation)."""
    logger.debug(">>> Entering action_payment_links(cfg=%s)", cfg, extra={"event.action": "action_payment_links", "logrite.cfg": cfg})
    console.print()
    count = random.randint(4, 7)
    logger.debug("action_payment_links(cfg=%s): count → %s", cfg, count, extra={"event.action": "action_payment_links", "logrite.cfg": cfg})
    print_info('Payment links are reusable checkout URLs for products or donations')
    separator()
    with Progress(
        SpinnerColumn(style="bright_green"),
        TextColumn("[bright_green]{task.description}"),
        BarColumn(bar_width=40, style="green", complete_style="bright_green"),
        console=console,
    ) as progress:
        task = progress.add_task('Loading links...', total=2)
        logger.debug("action_payment_links(cfg=%s): task → %s", cfg, task, extra={"event.action": "action_payment_links", "logrite.cfg": cfg})
        for step_label in ['Loading payment links...', 'Aggregating click & conversion stats...']:
            progress.update(task, description=step_label)
            time.sleep(0.4)
            progress.advance(task)

    table = Table(
        show_header=True,
        header_style="bold bright_green",
        border_style="green",
        box=box.ROUNDED,
        title="[bold bright_green]  PAYMENT LINKS  [/]",
    )
    table.add_column('URL', style='bright_cyan')
    table.add_column('Amount', justify='right', style='bright_white')
    table.add_column('Clicks', justify='right', style='dim')
    table.add_column('Paid', justify='right', style='bright_green')
    table.add_column('Status', justify='center')

    for row in [_link_row() for _ in range(count)]:
        table.add_row(*row)


    console.print()
    console.print(table)
    console.print()
    print_success('Links loaded.')
    print_info('Create links programmatically via POST /v1/links.')
    logger.debug("<<< Exiting action_payment_links(cfg=%s)", cfg, extra={"event.action": "action_payment_links", "logrite.cfg": cfg})


def action_webhooks(cfg: dict):
    """Show webhook delivery status for recent events (simulation)."""
    logger.debug(">>> Entering action_webhooks(cfg=%s)", cfg, extra={"event.action": "action_webhooks", "logrite.cfg": cfg})
    console.print()
    print_info('All webhook payloads are HMAC-SHA256 signed (X-Signature-256 header)')
    separator()
    with Progress(
        SpinnerColumn(style="bright_green"),
        TextColumn("[bright_green]{task.description}"),
        BarColumn(bar_width=40, style="green", complete_style="bright_green"),
        console=console,
    ) as progress:
        task = progress.add_task('Checking deliveries...', total=3)
        logger.debug("action_webhooks(cfg=%s): task → %s", cfg, task, extra={"event.action": "action_webhooks", "logrite.cfg": cfg})
        for step_label in ['Querying delivery log...', 'Verifying signatures...', 'Computing latencies...']:
            progress.update(task, description=step_label)
            time.sleep(0.35)
            progress.advance(task)

    table = Table(
        show_header=True,
        header_style="bold bright_green",
        border_style="green",
        box=box.ROUNDED,
        title="[bold bright_green]  WEBHOOK DELIVERIES  [/]",
    )
    table.add_column('Event', style='bright_cyan')
    table.add_column('Endpoint', style='dim')
    table.add_column('Attempts', justify='center', style='yellow')
    table.add_column('Status', justify='center')
    table.add_column('Latency', justify='right', style='yellow')

    for row in _webhook_rows(cfg):
        table.add_row(*row)


    console.print()
    console.print(table)
    console.print()
    print_info('Failed deliveries retry with backoff: 5s → 30s → 120s.')
    print_info('Configure the endpoint in config.json → merchant.callback_url.')
    logger.debug("<<< Exiting action_webhooks(cfg=%s)", cfg, extra={"event.action": "action_webhooks", "logrite.cfg": cfg})


def action_x402_paywall(cfg: dict):
    """Show x402 paywall configuration (HTTP 402 pay-per-request)."""
    logger.debug(">>> Entering action_x402_paywall(cfg=%s)", cfg, extra={"event.action": "action_x402_paywall", "logrite.cfg": cfg})
    console.print()
    table = Table(
        show_header=True,
        header_style="bold bright_green",
        border_style="green",
        box=box.ROUNDED,
        title="[bold bright_green]  X402 PAYWALL  [/]",
    )
    table.add_column('Parameter', style='bright_cyan')
    table.add_column('Value', justify='right', style='bright_white')
    table.add_column('Notes', style='dim')

    for row in _x402_rows(cfg):
        table.add_row(*row)


    console.print()
    console.print(table)
    console.print()
    print_info('Unpaid requests get HTTP 402 with accepted networks & assets.')
    print_info('Paid requests carry X-PAYMENT and are verified via the facilitator.')
    logger.debug("<<< Exiting action_x402_paywall(cfg=%s)", cfg, extra={"event.action": "action_x402_paywall", "logrite.cfg": cfg})


def action_settlement_monitor(cfg: dict):
    """Monitor invoice confirmations and settlement status (simulation)."""
    logger.debug(">>> Entering action_settlement_monitor(cfg=%s)", cfg, extra={"event.action": "action_settlement_monitor", "logrite.cfg": cfg})
    console.print()
    count = random.randint(6, 10)
    logger.debug("action_settlement_monitor(cfg=%s): count → %s", cfg, count, extra={"event.action": "action_settlement_monitor", "logrite.cfg": cfg})
    print_info('Watching mempool and confirmed blocks across enabled chains')
    separator()
    with Progress(
        SpinnerColumn(style="bright_blue"),
        TextColumn("[bright_blue]{task.description}"),
        BarColumn(bar_width=40, style="blue", complete_style="bright_green"),
        console=console,
    ) as progress:
        task = progress.add_task('Polling watchers...', total=3)
        logger.debug("action_settlement_monitor(cfg=%s): task → %s", cfg, task, extra={"event.action": "action_settlement_monitor", "logrite.cfg": cfg})
        for step_label in ['Polling chain watchers...',
         'Reconciling confirmations...',
         'Updating settlement states...']:
            progress.update(task, description=step_label)
            time.sleep(0.4)
            progress.advance(task)

    table = Table(
        show_header=True,
        header_style="bold bright_blue",
        border_style="blue",
        box=box.ROUNDED,
        title="[bold bright_blue]  SETTLEMENTS  [/]",
    )
    table.add_column('Invoice', style='bright_cyan')
    table.add_column('Chain', style='bright_blue')
    table.add_column('Token', style='yellow')
    table.add_column('Amount', justify='right', style='bright_white')
    table.add_column('Confs', justify='center', style='dim')
    table.add_column('State', justify='center')

    for row in [_invoice_row() for _ in range(count)]:
        table.add_row(*row)


    console.print()
    console.print(table)
    console.print()
    print_success('Settlement states reconciled.')
    print_info('Settled invoices trigger invoice.settled webhooks automatically.')
    logger.debug("<<< Exiting action_settlement_monitor(cfg=%s)", cfg, extra={"event.action": "action_settlement_monitor", "logrite.cfg": cfg})


def action_api_keys(cfg: dict):
    """Issue and rotate merchant REST API credentials (simulation)."""
    logger.debug(">>> Entering action_api_keys(cfg=%s)", cfg, extra={"event.action": "action_api_keys", "logrite.cfg": cfg})
    console.print()
    print_info('Merchant API keys authenticate REST calls (Authorization: Bearer)')
    separator()
    with Progress(
        SpinnerColumn(style="bright_yellow"),
        TextColumn("[bright_yellow]{task.description}"),
        BarColumn(bar_width=40, style="yellow", complete_style="bright_green"),
        console=console,
    ) as progress:
        task = progress.add_task('Rotating keys...', total=3)
        logger.debug("action_api_keys(cfg=%s): task → %s", cfg, task, extra={"event.action": "action_api_keys", "logrite.cfg": cfg})
        for step_label in ['Loading key registry...', 'Checking rotation policy...', 'Auditing scopes...']:
            progress.update(task, description=step_label)
            time.sleep(0.35)
            progress.advance(task)

    table = Table(
        show_header=True,
        header_style="bold bright_yellow",
        border_style="yellow",
        box=box.ROUNDED,
        title="[bold bright_yellow]  MERCHANT API KEYS  [/]",
    )
    table.add_column('Key ID', style='bright_cyan')
    table.add_column('Created', style='dim')
    table.add_column('Scopes', style='bright_white')
    table.add_column('Status', justify='center')

    for row in _key_rows():
        table.add_row(*row)


    console.print()
    console.print(table)
    console.print()
    print_warning('Store secrets in a password manager — keys are shown once at creation.')
    print_info('Rotate keys every 90 days; old keys enter a 24h grace period.')
    logger.debug("<<< Exiting action_api_keys(cfg=%s)", cfg, extra={"event.action": "action_api_keys", "logrite.cfg": cfg})


def action_chains_tokens(cfg: dict):
    """Show enabled networks, tokens and confirmation policy."""
    logger.debug(">>> Entering action_chains_tokens(cfg=%s)", cfg, extra={"event.action": "action_chains_tokens", "logrite.cfg": cfg})
    console.print()
    table = Table(
        show_header=True,
        header_style="bold bright_green",
        border_style="green",
        box=box.ROUNDED,
        title="[bold bright_green]  CHAINS & TOKENS  [/]",
    )
    table.add_column('Chain', style='bright_cyan')
    table.add_column('Tokens', style='yellow')
    table.add_column('Confs', justify='center', style='dim')
    table.add_column('RPC', style='dim')
    table.add_column('Status', justify='center')

    for row in _chain_rows(cfg):
        table.add_row(*row)


    console.print()
    console.print(table)
    console.print()
    print_info('Edit chain endpoints and tokens in config.json → chains / tokens.')
    logger.debug("<<< Exiting action_chains_tokens(cfg=%s)", cfg, extra={"event.action": "action_chains_tokens", "logrite.cfg": cfg})


__all__ = ['action_create_invoice',
 'action_payment_links',
 'action_webhooks',
 'action_x402_paywall',
 'action_settlement_monitor',
 'action_api_keys',
 'action_chains_tokens']
