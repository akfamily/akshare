#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/11
Desc: stock_ebs_lg 的离线测试

不联网：用 monkeypatch 顶替乐咕乐股的 token、cookie 与 http.get。
上游自 2026 年 12 月起不再返回 peSpreadAverage，均线在本地按近 30 个月计算。
"""

import datetime

import pandas as pd

from akshare.stock.valuation import stock_ebs_lg as module
from akshare.utils import http


class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


def _rows(items):
    return [
        {"date": d, "close": c, "peSpread": s, "dvSpread": 0.0, "code": "000300.SH"}
        for d, c, s in items
    ]


def test_rolling_mean_window_includes_boundary_day():
    dates = pd.Series(
        pd.to_datetime(["2021-10-22", "2021-10-23", "2021-10-25", "2024-04-23"]).date
    )
    values = pd.Series([1.0, 2.0, 4.0, 8.0])
    result = module._rolling_mean_by_months(dates, values, months=30)
    # 2024-04-23 往前 30 个月是 2021-10-23，该日计入，2021-10-22 不计
    assert result.tolist() == [1.0, 1.5, 2.333333, 4.666667]


def test_rolling_mean_clamps_to_month_end():
    dates = pd.Series(pd.to_datetime(["2021-11-29", "2021-11-30", "2024-05-31"]).date)
    values = pd.Series([1.0, 3.0, 5.0])
    result = module._rolling_mean_by_months(dates, values, months=30)
    # 2024-05-31 往前 30 个月落在 2021 年 11 月，该月没有 31 日，取月末 11-30
    assert result.tolist() == [1.0, 2.0, 4.0]


def test_rolling_mean_skips_missing_values():
    dates = pd.Series(pd.to_datetime(["2024-01-02", "2024-01-03"]).date)
    values = pd.Series([None, 0.05])
    result = module._rolling_mean_by_months(dates, values, months=30)
    assert pd.isna(result.iloc[0])
    assert result.iloc[1] == 0.05


def test_stock_ebs_lg_computes_average_locally(monkeypatch):
    payload = {
        "data": _rows(
            [
                ("2005-04-12", 978.70, 0.024697),
                ("2005-04-08", 1003.45, 0.022656),
                ("2005-04-11", 995.42, 0.021938),
            ]
        ),
        "vip": False,
    }
    monkeypatch.setattr(module, "get_token_lg", lambda: "token")
    monkeypatch.setattr(module, "get_cookie_csrf", lambda url: {})
    monkeypatch.setattr(http, "get", lambda *args, **kwargs: _Resp(payload))

    df = module.stock_ebs_lg()

    assert df.columns.tolist() == ["日期", "沪深300指数", "股债利差", "股债利差均线"]
    assert df["日期"].tolist() == [
        datetime.date(2005, 4, 8),
        datetime.date(2005, 4, 11),
        datetime.date(2005, 4, 12),
    ]
    # 与上游下线 peSpreadAverage 之前返回的值一致
    assert df["股债利差均线"].tolist() == [0.022656, 0.022297, 0.023097]
    assert df["股债利差"].dtype == "float64"
    assert df["股债利差均线"].dtype == "float64"
