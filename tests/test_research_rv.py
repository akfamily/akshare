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
    n = len(rows)
    k = 0.34 / (1.34 + (n + 1) / (n - 1))
    return math.sqrt(
        (1 - k) * statistics.mean(rs)
        + statistics.variance(oi)
        + k * statistics.variance(ci)
    )


@pytest.fixture
def data():
    return pd.DataFrame(
        {"Open": OPEN, "High": HIGH, "Low": LOW, "Close": CLOSE}, index=INDEX
    )


def test_research_yz_rv_uses_previous_close_for_overnight_return(data):
    original_columns = list(data.columns)
    result = research_yz_rv(data=data)
    assert list(data.columns) == original_columns
    assert result["date"].astype(str).tolist() == ["2024-01-02", "2024-01-03"]
    expected = [_expected_rv([1, 2]), _expected_rv([3, 4, 5])]
    assert result["rv"].tolist() == pytest.approx(expected)
    # 跳空必须体现在隔夜波动率里，结果约为 0.0716 和 0.0828
    assert expected == pytest.approx([0.0716, 0.0828], abs=1e-4)


def test_later_bars_do_not_change_previous_days(data):
    first_day = research_yz_rv(data.iloc[:3])
    # 次日刚有一根 K 线，前一天的估计仍然有效。
    partial = research_yz_rv(data.iloc[:4])
    pd.testing.assert_frame_equal(first_day, partial.iloc[:1])
    assert pd.isna(partial["rv"].iat[1])


def test_returns_follow_time_order_without_reordering_input(data):
    descending = data.iloc[::-1].copy()
    result = research_yz_rv(descending)
    pd.testing.assert_frame_equal(result, research_yz_rv(data))
    pd.testing.assert_frame_equal(descending, data.iloc[::-1])


@pytest.mark.parametrize("count", [0, 1])
def test_no_previous_close(data, count):
    result = research_yz_rv(data.iloc[:count])
    assert result.empty
    assert list(result.columns) == ["date", "rv"]


@pytest.mark.parametrize(
    ("field", "value"),
    [("High", math.nan), ("Low", 0.0), ("High", math.inf), ("Open", -1.0)],
)
@pytest.mark.filterwarnings("error::RuntimeWarning")
def test_invalid_price_excludes_the_bar_from_all_three_components(data, field, value):
    # 这根 K 线的收盘价仍可作为下一根的前收盘价。
    data.loc[INDEX[4], field] = value
    result = research_yz_rv(data)
    assert result["rv"].tolist() == pytest.approx(
        [_expected_rv([1, 2]), _expected_rv([3, 5])]
    )


@pytest.mark.filterwarnings("error::RuntimeWarning")
def test_invalid_close_also_excludes_the_next_return(data):
    # 当日最后一根收盘价无效，次日首根不能跳过它去取更早的价格。
    data.loc[INDEX[2], "Close"] = 0.0
    result = research_yz_rv(data)
    assert pd.isna(result["rv"].iat[0])
    assert result["rv"].iat[1] == pytest.approx(_expected_rv([4, 5]))
