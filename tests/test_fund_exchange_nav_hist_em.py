#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/22
Desc: fund_exchange_nav_hist_em 的离线测试

不联网：用 monkeypatch 顶替 http.get，覆盖空区间与正常净值历史解析。
查询范围内没有净值时，东方财富返回 TotalCount=0 且 LSJZList=[]；
TotalCount>0 时后续页也可能给出空的 LSJZList。
"""

from datetime import date

import pandas as pd

from akshare.fund import fund_em as module

COLUMNS = ["净值日期", "单位净值", "累计净值", "日增长率", "申购状态", "赎回状态"]


class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


def _payload(total_count, rows):
    return {
        "Data": {
            "LSJZList": rows,
            "FundType": "003",
            "SYType": None,
            "isNewType": False,
            "Feature": "010,041,050,051,053,100",
        },
        "ErrCode": 0,
        "ErrMsg": None,
        "TotalCount": total_count,
        "Expansion": None,
        "PageSize": 20,
        "PageIndex": 1,
    }


def _row(fsrq, dwjz, ljjz, jzzzl, sgzt="场内买入", shzt="场内卖出"):
    return {
        "FSRQ": fsrq,
        "DWJZ": dwjz,
        "LJJZ": ljjz,
        "SDATE": None,
        "ACTUALSYI": "",
        "NAVTYPE": "1",
        "JZZZL": jzzzl,
        "SGZT": sgzt,
        "SHZT": shzt,
        "FHFCZ": "",
        "FHFCZ10": None,
        "FHFCBZ": "",
        "DTYPE": None,
        "FHSP": "",
    }


def test_empty_range_returns_empty_frame_with_columns(monkeypatch):
    calls = []

    def fake_get(url, params=None, **kwargs):
        calls.append(params.copy())
        assert url == "https://api.fund.eastmoney.com/f10/lsjz"
        assert params["fundCode"] == "511280"
        assert params["startDate"] == "2025-01-01"
        assert params["endDate"] == "2025-01-01"
        return _Resp(_payload(0, []))

    monkeypatch.setattr(module.http, "get", fake_get)
    df = module.fund_exchange_nav_hist_em(
        fund="511280", start_date="20250101", end_date="20250101"
    )
    assert df.empty
    assert list(df.columns) == COLUMNS
    assert df["净值日期"].dtype == "object"
    assert df["单位净值"].dtype == "float64"
    assert df["累计净值"].dtype == "float64"
    assert df["日增长率"].dtype == "float64"
    assert len(calls) == 1


def test_empty_lsjz_list_with_positive_total_count_returns_empty_frame(monkeypatch):
    def fake_get(url, params=None, **kwargs):
        return _Resp(_payload(2, []))

    monkeypatch.setattr(module.http, "get", fake_get)
    df = module.fund_exchange_nav_hist_em(
        fund="511280", start_date="20210727", end_date="20210728"
    )
    assert df.empty
    assert list(df.columns) == COLUMNS
    assert df["单位净值"].dtype == "float64"
    assert df["累计净值"].dtype == "float64"
    assert df["日增长率"].dtype == "float64"


def test_parses_formats_sorts_and_converts_numeric_types(monkeypatch):
    pages = {
        1: [
            _row("2021-07-28", "110.8370", "1.1084", "-0.02"),
            _row("2021-07-27", "110.8586", "1.1086", ""),
        ]
    }

    def fake_get(url, params=None, **kwargs):
        page = int(params["pageIndex"])
        rows = pages.get(page, [])
        return _Resp(_payload(2, rows if page == 1 else []))

    monkeypatch.setattr(module.http, "get", fake_get)
    df = module.fund_exchange_nav_hist_em(
        fund="511280", start_date="20210727", end_date="20210728"
    )
    assert list(df.columns) == COLUMNS
    assert df["净值日期"].tolist() == [date(2021, 7, 27), date(2021, 7, 28)]
    assert df["单位净值"].tolist() == [110.8586, 110.8370]
    assert df["累计净值"].tolist() == [1.1086, 1.1084]
    assert pd.isna(df["日增长率"].tolist()[0])
    assert df["日增长率"].tolist()[1] == -0.02
    assert df["申购状态"].tolist() == ["场内买入", "场内买入"]
    assert df["赎回状态"].tolist() == ["场内卖出", "场内卖出"]
    assert df["单位净值"].dtype == "float64"
    assert df["累计净值"].dtype == "float64"
    assert df["日增长率"].dtype == "float64"
