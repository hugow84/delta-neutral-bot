"""Fetches Hyperliquid funding-rate data, ranks opportunities, and formats
them for printing.

Split into a network-I/O function (fetch_market_data) and pure data-in/
data-out functions (build_records, rank_opportunities, format_table,
format_predicted_block) so later steps can feed fake payloads straight into
the pure functions in tests, without needing to fake the network layer.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import datetime, timezone

from hyperliquid.info import Info

from bot.config import ScannerSettings

HOURS_PER_YEAR = 24 * 365


@dataclass
class CoinRecord:
    name: str
    funding_apr_pct: float
    hourly_funding_pct: float
    mark_px: float
    day_volume_usd: float
    open_interest_usd: float


def fetch_market_data(info: Info, include_predicted: bool):
    """Network I/O. Returns (meta, asset_ctxs, predicted_raw_or_None)."""
    try:
        meta, asset_ctxs = info.meta_and_asset_ctxs()
    except Exception as e:
        print(f"Error: could not reach Hyperliquid API: {e}", file=sys.stderr)
        sys.exit(1)

    predicted_raw = None
    if include_predicted:
        try:
            predicted_raw = info.post("/info", {"type": "predictedFundings"})
        except Exception as e:
            print(f"Warning: could not fetch predicted fundings, skipping: {e}", file=sys.stderr)

    return meta, asset_ctxs, predicted_raw


def build_records(meta: dict, asset_ctxs: list) -> list[CoinRecord]:
    """Pure function. Zips meta['universe'] with asset_ctxs by index and
    builds one CoinRecord per coin, skipping any coin with malformed data."""
    universe = meta.get("universe", [])

    if not universe or len(universe) != len(asset_ctxs):
        print(
            f"Error: universe/assetCtxs length mismatch ({len(universe)} vs {len(asset_ctxs)}), "
            "cannot safely pair coin data.",
            file=sys.stderr,
        )
        sys.exit(1)

    records = []
    for coin_meta, ctx in zip(universe, asset_ctxs):
        name = coin_meta.get("name", "?")
        try:
            hourly_funding = float(ctx["funding"])
            mark_px = float(ctx["markPx"])
            day_volume_usd = float(ctx["dayNtlVlm"])
            open_interest_usd = float(ctx["openInterest"]) * mark_px
        except (KeyError, TypeError, ValueError) as e:
            print(f"Warning: skipping {name}, missing/invalid field: {e}", file=sys.stderr)
            continue

        records.append(
            CoinRecord(
                name=name,
                funding_apr_pct=hourly_funding * HOURS_PER_YEAR * 100,
                hourly_funding_pct=hourly_funding * 100,
                mark_px=mark_px,
                day_volume_usd=day_volume_usd,
                open_interest_usd=open_interest_usd,
            )
        )

    return records


def rank_opportunities(records: list[CoinRecord], settings: ScannerSettings) -> list[CoinRecord]:
    """Pure function. Filters by the configured minimums, then sorts by
    funding APR descending with 24h volume descending as a tie-break."""
    filtered = [
        r
        for r in records
        if r.funding_apr_pct >= settings.min_funding_apr_pct
        and r.day_volume_usd >= settings.min_24h_volume_usd
        and r.open_interest_usd >= settings.min_open_interest_usd
    ]
    filtered.sort(key=lambda r: (r.funding_apr_pct, r.day_volume_usd), reverse=True)
    return filtered


def _fmt_usd(value: float) -> str:
    return f"${value:,.0f}"


def _fmt_px(value: float) -> str:
    if value >= 1:
        return f"${value:,.4f}"
    return f"${value:.10g}"


def format_table(
    ranked: list[CoinRecord],
    network: str,
    settings: ScannerSettings,
    total_scanned: int,
) -> str:
    """Pure function. Builds the printed table as a single string."""
    lines = []
    banner = f"Delta-Neutral Funding Scanner — Hyperliquid {network.upper()}"
    lines.append(banner)
    lines.append(f"Fetched at {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC")
    lines.append(
        f"Filters: funding APR >= {settings.min_funding_apr_pct}%  |  "
        f"24h volume >= {_fmt_usd(settings.min_24h_volume_usd)}  |  "
        f"open interest >= {_fmt_usd(settings.min_open_interest_usd)}"
    )
    lines.append("")

    if not ranked:
        lines.append("No opportunities passed the current filters.")
        lines.append("")
        lines.append(f"Scanned {total_scanned} coins, 0 passed filters.")
        return "\n".join(lines)

    top = ranked[: settings.top_n]
    header = f"{'Rank':<5} {'Coin':<9} {'Funding APR':<13} {'Hourly Funding':<16} {'Mark Price':<14} {'24h Volume':<15} {'Open Interest':<15}"
    lines.append(header)
    for i, r in enumerate(top, start=1):
        lines.append(
            f"{i:<5} {r.name:<9} {r.funding_apr_pct:>10.1f}%  {r.hourly_funding_pct:>13.5f}%  "
            f"{_fmt_px(r.mark_px):<14} {_fmt_usd(r.day_volume_usd):<15} {_fmt_usd(r.open_interest_usd):<15}"
        )

    lines.append("")
    lines.append(f"Showing top {len(top)} of {total_scanned} coins scanned ({len(ranked)} passed filters).")

    if network == "testnet":
        lines.append("")
        lines.append("*** TESTNET DATA — funding rates here are synthetic test values and do not")
        lines.append("*** reflect real market conditions. Run with --network mainnet to see live")
        lines.append("*** rates (still read-only: no keys required, no orders are ever placed).")

    return "\n".join(lines)


def format_predicted_block(ranked: list[CoinRecord], predicted_raw, top_n: int) -> str:
    """Pure function. Compares Hyperliquid's rate to other venues' predicted
    rates for the top-N ranked coins. Informational only, not part of the
    ranking/sort itself."""
    if not predicted_raw:
        return ""

    predicted_by_coin = {}
    for entry in predicted_raw:
        if not isinstance(entry, list) or len(entry) != 2:
            continue
        coin, venues = entry
        predicted_by_coin[coin] = {
            venue: v.get("fundingRate") for venue, v in venues if isinstance(v, dict)
        }

    top = ranked[:top_n]
    rows = [r for r in top if r.name in predicted_by_coin]
    if not rows:
        return ""

    lines = ["", "Predicted funding across venues (hourly rate):"]
    header = f"{'Coin':<9} {'HlPerp':<12} {'BinPerp':<12} {'BybitPerp':<12}"
    lines.append(header)
    for r in rows:
        venues = predicted_by_coin[r.name]
        cells = []
        for venue in ("HlPerp", "BinPerp", "BybitPerp"):
            rate = venues.get(venue)
            cells.append(f"{float(rate) * 100:.5f}%" if rate is not None else "—")
        lines.append(f"{r.name:<9} {cells[0]:<12} {cells[1]:<12} {cells[2]:<12}")

    return "\n".join(lines)
