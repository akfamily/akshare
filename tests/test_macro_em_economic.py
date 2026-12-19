#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/19
Desc: 东方财富海外宏观数据接口（macro_usa_*_em、macro_euro_*_em）的离线测试

不联网：用 monkeypatch 顶替 http.get，检查参数、列名、排序、占位行与按名称过滤。
"""

import pandas as pd

from akshare.macro import _em_economic, macro_euro, macro_usa


class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


def _resp(rows):
    return _Resp({"success": True, "result": {"data": rows}})


def _row(indicator_id, name, date_ch, report_date, publish_date, value, pre):
    return {
        "COUNTRY": "美国",
        "INDICATOR_ID": indicator_id,
        "INDICATOR_NAME": name,
        "REPORT_DATE_CH": date_ch,
        "REPORT_DATE": report_date,
        "PUBLISH_DATE": publish_date,
        "VALUE": value,
        "PRE_VALUE": pre,
    }


def test_maps_columns_and_sorts_ascending_keeping_placeholder(monkeypatch):
    rows = [
        _row(
            "EMG00001039",
            "美国:失业率:季调",
            "2026年12月",
            "2026-12-01 00:00:00",
            "2027-01-08 00:00:00",
            None,
            4,
        ),
        _row(
            "EMG00001039",
            "美国:失业率:季调",
            "2026年10月",
            "2026-10-01 00:00:00",
            "2026-11-06 00:00:00",
            "4.2",
            "4.1",
        ),
    ]
    calls = []

    def fake_get(url, params=None, **kwargs):
        calls.append(params)
        return _resp(rows)

    monkeypatch.setattr(_em_economic.http, "get", fake_get)
    df = macro_usa.macro_usa_unemployment_rate_em()
    assert calls[0]["reportName"] == "RPT_ECONOMICVALUE_USA"
    assert calls[0]["filter"] == '(INDICATOR_ID="EMG00001039")'
    assert list(df.columns) == ["时间", "前值", "现值", "发布日期"]
    assert df["时间"].tolist() == ["2026年10月", "2026年12月"]
    assert df["现值"].tolist()[0] == 4.2
    assert pd.isna(df["现值"].tolist()[1])
    assert df["前值"].tolist() == [4.1, 4]
    assert str(df["发布日期"].tolist()[0]) == "2026-11-06"
    assert df["现值"].dtype == "float64"


def test_filters_by_indicator_name_on_shared_id(monkeypatch):
    rows = [
        _row(
            "EMG01340964",
            "欧盟27国:贸易净额:季调",
            "2026年10月",
            "2026-10-01 00:00:00",
            "2026-12-16 00:00:00",
            "-24634.5",
            "-15359",
        ),
        _row(
            "EMG01340964",
            "欧盟28国:贸易净额:季调",
            "2019年05月",
            "2019-05-01 00:00:00",
            "2019-07-16 00:00:00",
            "2729.4",
            "465.3",
        ),
    ]

    def fake_get(url, params=None, **kwargs):
        assert params["reportName"] == "RPT_ECONOMICVALUE_EURO"
        assert params["filter"] == '(INDICATOR_ID="EMG01340964")'
        return _resp(rows)

    monkeypatch.setattr(_em_economic.http, "get", fake_get)
    df = macro_euro.macro_euro_trade_balance_em()
    assert len(df) == 1
    assert df["时间"].tolist() == ["2026年10月"]
    assert df["现值"].tolist() == [-24634.5]


def test_empty_result_returns_empty_frame_with_columns(monkeypatch):
    monkeypatch.setattr(_em_economic.http, "get", lambda *a, **k: _resp([]))
    df = macro_usa.macro_usa_trade_balance_em()
    assert df.empty
    assert list(df.columns) == ["时间", "前值", "现值", "发布日期"]


def test_every_wrapper_uses_its_own_indicator_id(monkeypatch):
    seen = {}

    def fake_get(url, params=None, **kwargs):
        seen[params["filter"]] = True
        return _resp([])

    monkeypatch.setattr(_em_economic.http, "get", fake_get)
    for name in macro_usa._USA_INDICATORS:
        getattr(macro_usa, name)()
    for name in macro_euro._EURO_INDICATORS:
        getattr(macro_euro, name)()
    assert len(seen) == len(macro_usa._USA_INDICATORS) + len(
        macro_euro._EURO_INDICATORS
    )
    assert '(INDICATOR_ID="EMG00002790")' in seen
    assert '(INDICATOR_ID="EMG00008252")' in seen
