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
