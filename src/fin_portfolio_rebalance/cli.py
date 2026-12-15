"""CLI for fin-portfolio-rebalance."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import rebalance


def build_parser():
    p = argparse.ArgumentParser(
        prog="fin-portfolio-rebalance", description="Compute rebalancing trades."
    )
    p.add_argument("--holdings", type=Path, required=True, help="JSON {ticker: {shares, price}}")
    p.add_argument("--targets", required=True, help="JSON {ticker: weight}")
    p.add_argument("--cash-inflow", type=float, default=0)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        holdings = json.loads(args.holdings.read_text(encoding="utf-8"))
        result = rebalance(holdings, json.loads(args.targets), cash_inflow=args.cash_inflow)
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"trades={result['trades']} cash_left={result['cash_left']}"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
