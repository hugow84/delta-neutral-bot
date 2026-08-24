# Delta-Neutral Funding Bot — Step 1: Funding Rate Scanner

This is the first of six planned steps toward a bot that goes long spot and
short perpetual on the same asset to earn funding, without taking price risk.
See [CLAUDE.md](CLAUDE.md) for the full plan.

**This step is read-only.** It fetches public Hyperliquid market data, ranks
coins by annualized funding rate, and prints a table. It never places an
order, and it needs no API keys or private keys at all.

## Setup

This project targets Python 3.10, but the `hyperliquid-python-sdk` package
only requires Python 3.9 or later, so any Python 3.9+ interpreter works if
3.10 isn't available on your machine.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Open [config.yaml](config.yaml) and adjust the values there — no code changes
needed. It controls which network is used by default, and the minimum
funding rate, volume, and open interest a coin needs to be shown.

## Running

```bash
python scan.py                    # uses config.yaml's network default (mainnet)
python scan.py --network testnet  # test against Hyperliquid testnet instead
python scan.py --network mainnet  # force mainnet regardless of config.yaml
```

The default network is **mainnet**, because this scanner only reads public
data and can never place an order — there's no real-money risk to guard
against here. Testnet funding rates are synthetic test values and don't
reflect real market conditions; `--network testnet` exists mainly for
exercising the code path itself.

Every run prints a banner stating which network was used, so it's always
clear whether the numbers on screen are real.
