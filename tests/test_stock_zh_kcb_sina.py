"""科创板股本与复权因子按生效日对齐，行情本身不做前向填充。"""

import datetime
import json
from types import SimpleNamespace

import pandas as pd
import pytest

from akshare.stock.quote import stock_zh_kcb_sina


@pytest.fixture
def kcb_history(monkeypatch):
    # 周五、下周一和周二有行情。周一的盘后成交量、成交额缺失。
    bars = [
        dict(d=date, o=8, h=12, l=4, c=8, v=1000, pv=volume, pa=amount)
        for date, volume, amount in [
            ("2024-01-05", 30, 240),
            ("2024-01-08", None, None),
            ("2024-01-09", 10, 80),
        ]
    ]
    shares = [
        {"date": "2024-01-05", "amount": "2"},
        {"date": "2024-01-06", "amount": "5"},
    ]
    factors = [{"d": "2024-01-06", "f": "4"}, {"d": "2024-01-05", "f": "2"}]

    def fake_get(url):
        if "getKLineData" in url:
            return SimpleNamespace(text=json.dumps(bars))
        if "getAmountBySymbol" in url:
            return SimpleNamespace(text=json.dumps(shares))
        assert url.endswith(("qfq.js", "hfq.js"))
        return SimpleNamespace(text="var factor=" + json.dumps({"data": factors}))

    monkeypatch.setattr(stock_zh_kcb_sina.http, "get", fake_get)


@pytest.mark.parametrize(
    "adjust, close",
    [("", [8, 8, 8]), ("qfq", [4, 2, 2]), ("hfq", [16, 32, 32])],
)
def test_changes_on_non_trading_days_apply_to_next_bar(kcb_history, adjust, close):
    df = stock_zh_kcb_sina.stock_zh_kcb_hist_sina(adjust=adjust)
    assert df["date"].tolist() == [datetime.date(2024, 1, day) for day in (5, 8, 9)]
    assert df["close"].tolist() == close
    assert df["outstanding_share"].tolist() == [20000, 50000, 50000]
    assert df["turnover"].tolist() == pytest.approx([0.05, 0.02, 0.02])


def test_missing_after_hours_data_is_not_carried_into_next_week(kcb_history):
    daily = stock_zh_kcb_sina.stock_zh_kcb_hist_sina()
    assert pd.isna(daily.loc[1, "after_volume"])
    assert pd.isna(daily.loc[1, "after_amount"])

    weekly = stock_zh_kcb_sina.stock_zh_kcb_hist_sina(period="weekly")
    assert weekly["after_volume"].tolist() == [30, 10]
    assert weekly["after_amount"].tolist() == [240, 80]
