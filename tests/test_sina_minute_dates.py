"""新浪 A、B 股分钟线复权应匹配同一交易日的日线收盘价。"""

import json
from types import SimpleNamespace

import pandas as pd
import pytest

from akshare.stock.quote import stock_zh_a_sina, stock_zh_b_sina


@pytest.mark.parametrize(
    "market, module, symbol",
    [("a", stock_zh_a_sina, "sh600000"), ("b", stock_zh_b_sina, "sh900901")],
    ids=["A", "B"],
)
@pytest.mark.parametrize("adjust", ["qfq", "hfq"])
@pytest.mark.parametrize(
    "days",
    [
        [5, 7],
        [5, 6, 7],
        [5, 7, 8],
        [5, 7, 7],
        [5, 6],
    ],
    ids=["aligned", "gap_in_minutes", "newer_daily", "duplicate_daily", "no_close"],
)
def test_minute_adjustment_matches_trading_date(
    monkeypatch, market, module, symbol, adjust, days
):
    bars = [
        ("2026-01-05 14:59:00", 9),
        ("2026-01-05 15:00:00", 10),
        ("2026-01-07 15:00:00", 12),
    ]
    rows = []
    for day, price in bars:
        row = dict(day=day, open=price, high=price, low=price, close=price, volume=100)
        if market == "a":
            row["amount"] = price * 100
        rows.append(row)

    def fake_get(*args, **kwargs):
        return SimpleNamespace(text=f"data=({json.dumps(rows)});")

    def fake_daily(**kwargs):
        prices = {5: 5, 6: 11, 7: 9, 8: 13}
        return pd.DataFrame(
            {
                "date": [f"2026-01-{day:02}" for day in days],
                "close": [prices[day] for day in days],
            }
        )

    monkeypatch.setattr(module.http, "get", fake_get)
    monkeypatch.setattr(module, f"stock_zh_{market}_hist_sina", fake_daily)
    fetch = getattr(module, f"stock_zh_{market}_hist_min_sina")
    result = fetch(symbol=symbol, period="1", adjust=adjust)
    assert result["day"].tolist() == [day for day, _ in bars]
    assert result["volume"].tolist() == [100, 100, 100]
    # 5 日的比例为 5 / 10，7 日为 9 / 12。缺少 7 日日线时保留空值。
    expected = [4.5, 5.0, 9.0 if 7 in days else float("nan")]
    for field in ("open", "high", "low", "close"):
        assert result[field].tolist() == pytest.approx(expected, nan_ok=True)
