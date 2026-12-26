#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/1
Desc: futures_roll_yield 指定 symbol1 和 symbol2 时的测试
"""

import math

import pandas as pd

from akshare.futures.futures_roll_yield import futures_roll_yield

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
