#!/usr/bin/env python3
"""CLI entry point for the read-only Hyperliquid funding rate scanner.

Usage:
    python scan.py                    # uses config.yaml's network default
    python scan.py --network testnet  # override for a single run
    python scan.py --network mainnet
"""

import argparse
import sys

from bot.config import load_settings
from bot.hl_client import build_info_client
from bot.scanner import build_records, fetch_market_data, format_predicted_block, format_table, rank_opportunities


def main():
    if sys.version_info[:2] != (3, 10):
        print(
            f"Warning: this project targets Python 3.10; running on {sys.version.split()[0]}.",
            file=sys.stderr,
        )

    parser = argparse.ArgumentParser(description="Read-only Hyperliquid funding rate scanner.")
    parser.add_argument(
        "--network",
        choices=["testnet", "mainnet"],
        default=None,
        help="Override config.yaml's network.default for this run.",
    )
    args = parser.parse_args()

    settings = load_settings()
    network = args.network or settings.network_default

    info = build_info_client(network)
    meta, asset_ctxs, predicted_raw = fetch_market_data(info, settings.scanner.include_predicted_funding)
    records = build_records(meta, asset_ctxs)
    ranked = rank_opportunities(records, settings.scanner)

    print(format_table(ranked, network, settings.scanner, total_scanned=len(records)))

    if settings.scanner.include_predicted_funding and predicted_raw:
        block = format_predicted_block(ranked, predicted_raw, settings.scanner.top_n)
        if block:
            print(block)


if __name__ == "__main__":
    main()
