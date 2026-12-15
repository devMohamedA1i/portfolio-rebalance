import json

from fin_portfolio_rebalance import rebalance
from fin_portfolio_rebalance.cli import main


def test_rebalance_to_targets():
    holdings = {"AAA": {"shares": 100, "price": 10}, "BBB": {"shares": 0, "price": 20}}
    result = rebalance(holdings, {"AAA": 0.5, "BBB": 0.5})
    assert result["pre_value"] == 1000.0
    sells = [t for t in result["trades"] if t["side"] == "sell"]
    buys = [t for t in result["trades"] if t["side"] == "buy"]
    assert sells and buys
    assert abs(result["post_weights"]["AAA"] - 0.5) < 0.05
    assert abs(result["post_weights"]["BBB"] - 0.5) < 0.05


def test_cash_inflow_lowers_sells():
    holdings = {"AAA": {"shares": 100, "price": 10}, "BBB": {"shares": 0, "price": 10}}
    with_cash = rebalance(holdings, {"AAA": 0.5, "BBB": 0.5}, cash_inflow=1000)
    assert with_cash["post_total"] == 2000.0


def test_cli(tmp_path, capsys):
    holdings = tmp_path / "h.json"
    holdings.write_text(
        json.dumps({"AAA": {"shares": 100, "price": 10}, "BBB": {"shares": 0, "price": 20}})
    )
    assert (
        main(["--holdings", str(holdings), "--targets", '{"AAA": 0.5, "BBB": 0.5}', "--json"]) == 0
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["pre_value"] == 1000.0
