"""Target-weight portfolio rebalancing with lots and cash constraints."""

from __future__ import annotations

import math


def holdings_value(holdings):
    total = 0.0
    for _ticker, holding in (holdings or {}).items():
        total += float(holding.get("shares", 0)) * float(holding.get("price", 0))
    return total


def rebalance(holdings, target_weights, cash_inflow=0.0, lot_size=1):
    tickers = sorted(set(holdings or {}) | set(target_weights or {}))
    if not tickers:
        raise ValueError("no tickers to rebalance")
    weight_sum = sum(float(target_weights.get(t, 0)) for t in tickers)
    if weight_sum <= 0:
        raise ValueError("target weights must sum positive")
    total_value = holdings_value(holdings) + float(cash_inflow)
    trades = []
    post = {}
    cash_left = float(cash_inflow)
    pending = []
    for ticker in tickers:
        weight = float(target_weights.get(ticker, 0)) / weight_sum
        target_value = total_value * weight
        holding = (holdings or {}).get(ticker, {})
        shares = float(holding.get("shares", 0))
        price = float(holding.get("price", 0))
        if price <= 0:
            raise ValueError(f"missing price for {ticker}")
        current_value = shares * price
        delta_value = target_value - current_value
        lot = int(lot_size.get(ticker, 1)) if isinstance(lot_size, dict) else int(lot_size)
        lots = math.floor(abs(delta_value) / (price * lot)) if lot else 0
        shares_traded = lots * lot
        if delta_value >= 0:
            pending.append(
                {
                    "ticker": ticker,
                    "side": "buy",
                    "shares": shares_traded,
                    "price": price,
                    "value": round(shares_traded * price, 2),
                }
            )
            post[ticker] = shares
        else:
            sell_shares = min(shares_traded, shares)
            trades.append(
                {
                    "ticker": ticker,
                    "side": "sell",
                    "shares": sell_shares,
                    "price": price,
                    "value": round(sell_shares * price, 2),
                }
            )
            cash_left += sell_shares * price
            post[ticker] = shares - sell_shares
    for buy in pending:
        affordable = int(cash_left // buy["price"]) if buy["price"] else 0
        lot = int(lot_size.get(buy["ticker"], 1)) if isinstance(lot_size, dict) else int(lot_size)
        affordable = (affordable // lot) * lot if lot else affordable
        bought = min(buy["shares"], affordable)
        if bought > 0:
            trades.append({**buy, "shares": bought, "value": round(bought * buy["price"], 2)})
            cash_left -= bought * buy["price"]
            post[buy["ticker"]] = post.get(buy["ticker"], 0) + bought
        else:
            post.setdefault(buy["ticker"], (holdings or {}).get(buy["ticker"], {}).get("shares", 0))
    post_weights = {}
    post_total = (
        sum(post.get(t, 0) * float((holdings or {}).get(t, {}).get("price", 0)) for t in tickers)
        + cash_left
    )
    for ticker in tickers:
        value = post.get(ticker, 0) * float((holdings or {}).get(ticker, {}).get("price", 0))
        post_weights[ticker] = round(value / post_total, 6) if post_total else 0.0
    trades.sort(key=lambda tr: (0 if tr["side"] == "sell" else 1, tr["ticker"]))
    return {
        "trades": trades,
        "post_shares": post,
        "cash_left": round(cash_left, 2),
        "pre_value": round(holdings_value(holdings), 2),
        "post_total": round(post_total, 2),
        "post_weights": post_weights,
    }
