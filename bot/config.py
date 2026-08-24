"""Loads config.yaml and .env into a plain settings object."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.yaml"


@dataclass
class ScannerSettings:
    min_funding_apr_pct: float
    min_24h_volume_usd: float
    min_open_interest_usd: float
    top_n: int
    include_predicted_funding: bool


@dataclass
class Settings:
    network_default: str
    scanner: ScannerSettings


def load_settings(config_path: Path = CONFIG_PATH) -> Settings:
    # .env has nothing this step needs yet, but loading it now means step 2's
    # API wallet key plugs into an already-working pattern.
    load_dotenv(PROJECT_ROOT / ".env")

    try:
        with open(config_path, "r") as f:
            raw = yaml.safe_load(f)
    except (OSError, yaml.YAMLError) as e:
        print(f"Error: could not load config file {config_path}: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        network_default = raw["network"]["default"]
        scanner_raw = raw["scanner"]
        scanner = ScannerSettings(
            min_funding_apr_pct=float(scanner_raw["min_funding_apr_pct"]),
            min_24h_volume_usd=float(scanner_raw["min_24h_volume_usd"]),
            min_open_interest_usd=float(scanner_raw["min_open_interest_usd"]),
            top_n=int(scanner_raw["top_n"]),
            include_predicted_funding=bool(scanner_raw["include_predicted_funding"]),
        )
    except (KeyError, TypeError, ValueError) as e:
        print(f"Error: config file {config_path} is missing or has an invalid value: {e}", file=sys.stderr)
        sys.exit(1)

    if network_default not in ("testnet", "mainnet"):
        print(
            f"Error: config.yaml network.default must be 'testnet' or 'mainnet', got {network_default!r}",
            file=sys.stderr,
        )
        sys.exit(1)

    return Settings(network_default=network_default, scanner=scanner)
