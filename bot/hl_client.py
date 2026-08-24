"""Builds a read-only Hyperliquid Info client for testnet or mainnet."""

from hyperliquid.info import Info
from hyperliquid.utils import constants

_BASE_URLS = {
    "testnet": constants.TESTNET_API_URL,
    "mainnet": constants.MAINNET_API_URL,
}


def build_info_client(network: str) -> Info:
    """network must be 'testnet' or 'mainnet'. No wallet or key is used —
    every call this client makes is an unauthenticated public info request."""
    base_url = _BASE_URLS[network]
    return Info(base_url, skip_ws=True)
