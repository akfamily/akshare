#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/1
Desc: futures_roll_yield 指定 symbol1 和 symbol2 时的测试
"""

import math

import pytest

import pandas as pd

from akshare.futures import futures_roll_yield as futures_roll_yield_module
from akshare.futures.futures_roll_yield import (
    futures_roll_yield,
    futures_roll_yield_bar,
)

DF = pd.DataFrame(
    {
        "symbol": ["RB2701", "RB2705", "RB2710"],
        "variety": ["RB", "RB", "RB"],
        "close": ["3000", "3100", "3300"],
        "open_interest": [300, 200, 100],
    }
)


def test_futures_roll_yield_uses_given_contracts():
    result = futures_roll_yield(
        date="20261201", symbol1="RB2705", symbol2="RB2710", df=DF
    )
    assert result.iloc[0].tolist() == [
        math.log(3300 / 3100) / -5 * 12,
        "RB2705",
        "RB2710",
    ]


def test_futures_roll_yield_defaults_to_top_open_interest():
    result = futures_roll_yield(date="20261201", symbol="RB", df=DF)
    assert result.iloc[0].tolist() == [
        math.log(3100 / 3000) / -4 * 12,
        "RB2701",
        "RB2705",
    ]


def test_futures_roll_yield_filters_date_before_ranking_contracts():
    later = DF.assign(
        date="20261202", close=["3500", "3700", "3800"], open_interest=[100, 500, 400]
    )
    daily = pd.concat([DF.assign(date="20261201"), later], ignore_index=True)
    result = futures_roll_yield(date="20261201", symbol="RB", df=daily)
    assert result.iloc[0].tolist() == [
        math.log(3100 / 3000) / -4 * 12,
        "RB2701",
        "RB2705",
    ]


def test_futures_roll_yield_uses_requested_date_for_given_contracts():
    daily = pd.concat(
        [
            DF.assign(date=20261201),
            DF.assign(date=20261202, close=["3500", "3700", "3800"]),
        ],
        ignore_index=True,
    )
    result = futures_roll_yield(
        date="20261202", symbol1="RB2705", symbol2="RB2710", df=daily
    )
    assert result.iloc[0].tolist() == [
        math.log(3800 / 3700) / -5 * 12,
        "RB2705",
        "RB2710",
    ]


def test_futures_roll_yield_missing_date_returns_empty_frame():
    result = futures_roll_yield(
        date="20261202", symbol="RB", df=DF.assign(date="20261201")
    )
    assert result.empty
    assert list(result) == ["roll_yield", "near_by", "deferred"]


def test_futures_roll_yield_does_not_borrow_missing_contract_from_another_date():
    daily = pd.concat(
        [
            DF.assign(date="2026-12-01"),
            DF.iloc[:2].assign(date="2026-12-02"),
        ],
        ignore_index=True,
    )
    result = futures_roll_yield(
        date="20261202", symbol1="RB2705", symbol2="RB2710", df=daily
    )
    assert result.empty


def test_futures_roll_yield_empty_symbol_missing_contract_returns_empty_frame():
    result = futures_roll_yield(
        date="20261201", symbol="", symbol1="RB2705", symbol2="RB2799", df=DF
    )
    assert result.empty
    assert list(result) == ["roll_yield", "near_by", "deferred"]


def test_futures_roll_yield_bar_symbol_empty_daily_returns_empty_frame(monkeypatch):
    monkeypatch.setattr(
        futures_roll_yield_module, "futures_daily", lambda **kwargs: pd.DataFrame()
    )
    result = futures_roll_yield_bar(type_method="symbol", symbol="RB", date="20261201")
    assert result.empty


def test_futures_roll_yield_bar_var_empty_daily_returns_empty_frame(monkeypatch):
    monkeypatch.setattr(
        futures_roll_yield_module, "futures_daily", lambda **kwargs: pd.DataFrame()
    )
    result = futures_roll_yield_bar(type_method="var", date="20261201")
    assert result.empty
    assert list(result.columns) == ["roll_yield", "near_by", "deferred", "date"]


def test_futures_roll_yield_bar_var_no_roll_yield_returns_empty_frame(monkeypatch):
    def single_contract_daily(**kwargs):
        if kwargs["market"] == "shfe":
            return DF.iloc[:1].copy()
        return pd.DataFrame()

    monkeypatch.setattr(
        futures_roll_yield_module, "futures_daily", single_contract_daily
    )
    result = futures_roll_yield_bar(type_method="var", date="20261201")
    assert result.empty
    assert list(result.columns) == ["roll_yield", "near_by", "deferred", "date"]


def test_futures_roll_yield_bar_date_warns_on_failed_day(monkeypatch):
    calls = []

    def fake(date=None, symbol="BB", **kwargs):
        calls.append(date)
        if date.strftime("%Y%m%d") == "20261202":
            raise ValueError("上游返回异常")
        return (0.5, "RB2701", "RB2705")

    monkeypatch.setattr(futures_roll_yield_module, "_futures_roll_yield", fake)
    with pytest.warns(UserWarning, match="20261202"):
        result = futures_roll_yield_bar(
            type_method="date",
            symbol="RB",
            start_date="20261201",
            end_date="20261203",
        )
    assert [day.strftime("%Y%m%d") for day in calls] == [
        "20261201",
        "20261202",
        "20261203",
    ]
    assert [day.strftime("%Y%m%d") for day in result.index] == ["20261201", "20261203"]
    assert result["roll_yield"].tolist() == [0.5, 0.5]
