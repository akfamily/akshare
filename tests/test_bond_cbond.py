"""中债指数：period 不是“总值”时也要返回 date、value 两列（#7512）。"""

import datetime
from types import SimpleNamespace

import pytest

from akshare.bond import bond_cbond as module
from akshare.exceptions import APIError

# 2026-12-01 实测 singleIndexQueryResult 的返回：只含所请求期限的一列，
# 键为 "<指标代码>_<期限代码>"，dqcName 给出期限代码对应的名称
RESPONSE_7_10Y = {
    "CFZS_05": {"1010073600000": 99.877, "1010332800000": 99.9062},
    "name": "",
    "dqcName": {"05": "7-10年"},
    "dqcList": ["05"],
}
RESPONSE_TOTAL = {
    "QJZS_00": {"1010073600000": 99.9731, "1010332800000": 99.9871},
    "name": "",
    "dqcName": {"00": "总值"},
    "dqcList": ["00"],
}
# 该指数没有所请求的期限时的返回
RESPONSE_EMPTY = {"emsg": "未查询到数据"}


def _serve(monkeypatch, payload):
    calls = []

    def fake_post(url, params=None, **kwargs):
        calls.append(dict(params))
        return SimpleNamespace(json=lambda: payload)

    monkeypatch.setattr(module.http, "post", fake_post)
    return calls


def test_general_index_returns_value_for_non_total_period(monkeypatch):
    calls = _serve(monkeypatch, RESPONSE_7_10Y)
    df = module.bond_index_general_cbond(
        index_category="新综合指数", indicator="财富", period="7-10年"
    )
    assert calls[0]["qxlxt"] == "05"
    assert calls[0]["zslxt"] == "CFZS"
    assert list(df.columns) == ["date", "value"]
    assert df["date"].tolist() == [datetime.date(2002, 1, 4), datetime.date(2002, 1, 7)]
    assert df["value"].tolist() == [99.877, 99.9062]


def test_general_index_total_period_unchanged(monkeypatch):
    _serve(monkeypatch, RESPONSE_TOTAL)
    df = module.bond_index_general_cbond(
        index_category="新综合指数", indicator="全价", period="总值"
    )
    assert list(df.columns) == ["date", "value"]
    assert df["date"].tolist() == [datetime.date(2002, 1, 4), datetime.date(2002, 1, 7)]
    assert df["value"].tolist() == [99.9731, 99.9871]


def test_general_index_reports_missing_period(monkeypatch):
    # 过去在这里抛 KeyError: 'dqcName'
    _serve(monkeypatch, RESPONSE_EMPTY)
    with pytest.raises(APIError, match="未查询到数据") as excinfo:
        module.bond_index_general_cbond(
            index_category="新综合指数", indicator="财富", period="0-3个月"
        )
    assert "0-3个月" in str(excinfo.value)
