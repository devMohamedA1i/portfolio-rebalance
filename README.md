# fin-portfolio-rebalance

Target-weight portfolio rebalancer minimizing trades under whole-lot and available-cash (plus inflow) constraints. Built with Python for fintech, ledgers, pricing, and risk mathematics, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Rebalancing must respect lots and cash: sells fund buys, rounding leaves drift. This rebalancer computes lot-rounded trades sells-first within available cash.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Rebalance from JSON files:

```bash
fin-portfolio-rebalance --holdings holdings.json --targets '{"AAA":0.5,"BBB":0.5}' --json
```

3. With cash inflow:

```bash
fin-portfolio-rebalance --holdings holdings.json --targets '{"AAA":0.6,"BBB":0.4}' --cash-inflow 5000
```

## Architecture

Total value includes inflow; targets normalize to sum 1. Sells execute first (capped at held shares), buys are lot-floored to affordable cash. Post weights reflect rounded trades plus leftover cash.

## Usage

```python
from fin_portfolio_rebalance import rebalance

result = rebalance(holdings, {"AAA": 0.5, "BBB": 0.5})
print(result["trades"])
```

CLI flags: required `--holdings PATH` and `--targets JSON`, `--cash-inflow`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
