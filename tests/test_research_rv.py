#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/22
Desc: research_yz_rv 的测试，不访问网络
"""

import math
import statistics

import pandas as pd
import pytest

from akshare.research.research_rv import research_yz_rv

# 每根 K 线内部走势相同（收盘 = 开盘 * 1.01），波动全部来自 K 线之间的跳空
OPEN = [10.0, 10.5, 10.0, 11.0, 10.5, 11.5]
HIGH = [o * 1.02 for o in OPEN]
LOW = [o * 0.99 for o in OPEN]
CLOSE = [o * 1.01 for o in OPEN]
INDEX = pd.to_datetime(
    [
        "2024-01-02 10:00",
        "2024-01-02 11:00",
        "2024-01-02 14:00",
        "2024-01-03 10:00",
        "2024-01-03 11:00",
        "2024-01-03 14:00",
    ]
)


def _expected_rv(rows):
    """按文档公式逐日计算，oi = ln(Oi / C(i-1))"""
    rs, oi, ci = [], [], []
    for i in rows:
        u = math.log(HIGH[i] / OPEN[i])
        c = math.log(CLOSE[i] / OPEN[i])
        d = math.log(LOW[i] / OPEN[i])
        rs.append(u * (u - c) + d * (d - c))
        oi.append(math.log(OPEN[i] / CLOSE[i - 1]))
        ci.append(c)
    n = 5 // 2
    k = 0.34 / (1.34 + (n + 1) / (n - 1))
    return math.sqrt(
        (1 - k) * statistics.mean(rs)
        + statistics.variance(oi)
        + k * statistics.variance(ci)
    )


def test_research_yz_rv_uses_previous_close_for_overnight_return():
    data = pd.DataFrame(
        {"Open": OPEN, "High": HIGH, "Low": LOW, "Close": CLOSE}, index=INDEX
    )
    original_columns = list(data.columns)
    result = research_yz_rv(data=data)
    assert list(data.columns) == original_columns
    assert result["date"].astype(str).tolist() == ["2024-01-02", "2024-01-03"]
    expected = [_expected_rv([1, 2]), _expected_rv([3, 4, 5])]
    assert result["rv"].tolist() == pytest.approx(expected)
    # 跳空必须体现在隔夜波动率里，结果约为 0.0716 和 0.0829
    assert expected == pytest.approx([0.0716, 0.0829], abs=1e-4)
