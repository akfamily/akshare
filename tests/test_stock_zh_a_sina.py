#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/25
Desc: stock_zh_a_hist_sina 复权因子解析测试（#7117）

新浪的 ETF/LOF 复权因子每条记录为 {"d", "f", "s", "u"}，且 f 恒为 1，原先按两列命名
["date", "qfq_factor"] 会报 Length mismatch；从未分红的基金则返回 data=[]。
全程不联网：用 monkeypatch 顶替 http.get，并跳过 JS 解密。
"""

import pandas as pd
import pytest

from akshare.stock.quote import stock_zh_a_sina

COLUMNS = [
    "date",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "amount",
    "outstanding_share",
    "turnover",
]

# 新浪解密后的日期带 UTC 时区，形如 1999-11-10T00:00:00.000Z
DATES = ["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05", "2024-01-08"]
ROWS = [
    {
        "date": f"{d}T00:00:00.000Z",
        "open": o,
        "high": h,
        "low": lo,
        "close": c,
        "volume": 1000,
        "amount": 10000,
    }
    for d, (o, h, lo, c) in zip(
        DATES,
        [
            (10.0, 10.5, 9.8, 10.2),
            (10.2, 10.6, 10.0, 10.4),
            (5.1, 5.3, 5.0, 5.2),
            (5.2, 5.4, 5.1, 5.3),
            (5.0, 5.2, 4.9, 5.1),
        ],
    )
]
AMOUNT = (
    "/*<script>location.href='//sina.com';</script>*/\n"
    'var KKE_ShareAmount_sh600000=([{"date":"2023-06-30","amount":100}]);'
)

# A 股：每条记录 {"d", "f"}，2024-01-04 起为新因子
A_QFQ = (
    'var sh600000qfq={"total":3,"data":[{"d":"2024-01-04", "f":"1.0000000000000000"},'
    '{"d":"2023-06-01", "f":"1.2500000000000000"},{"d":"1900-01-01", "f":"2.0000000000000000"}]}'
)
A_HFQ = (
    'var sh600000hfq={"total":3,"data":[{"d":"2024-01-04", "f":"4.0000000000000000"},'
    '{"d":"2023-06-01", "f":"3.2000000000000000"},{"d":"1900-01-01", "f":"2.0000000000000000"}]}'
)
# ETF/LOF：每条记录 {"d", "f", "s", "u"}；2024-01-04 拆分，2024-01-08 分红
ETF_QFQ = (
    'var sh510500qfq={"total":4,"data":[{"d":"2024-01-08", "f":"1", "s":"1.0000000000000000", "u":"0.0000000000000000"},'
    '{"d":"2024-01-04", "f":"1", "s":"1.0000000000000000", "u":"0.1000000000000000"},'
    '{"d":"2023-06-01", "f":"1", "s":"2.0000000000000000", "u":"0.3000000000000000"},'
    '{"d":"1900-01-01", "f":"1", "s":"2.0000000000000000", "u":"0.5000000000000000"}]}'
)
ETF_HFQ = (
    'var sh510500hfq={"total":4,"data":[{"d":"2024-01-08", "f":"1", "s":"0.5000000000000000", "u":"1.0000000000000000"},'
    '{"d":"2024-01-04", "f":"1", "s":"0.5000000000000000", "u":"0.8000000000000000"},'
    '{"d":"2023-06-01", "f":"1", "s":"1.0000000000000000", "u":"0.4000000000000000"},'
    '{"d":"1900-01-01", "f":"1", "s":"1.0000000000000000", "u":"0.0000000000000000"}]}'
)
EMPTY = 'var sz159915qfq={"total":0,"data":[]}'


class _Resp:
    def __init__(self, text=""):
        self.status_code = 200
        self.text = text


class _Racer:
    def eval(self, code):
        pass

    def call(self, name, payload):
        return [dict(r) for r in ROWS]


@pytest.fixture
def fake_sina(monkeypatch):
    def install(qfq_text, hfq_text):
        def fake_get(url, *args, **kwargs):
            if "ShareAmount" in url:
                return _Resp(AMOUNT)
            if url.endswith("/qfq.js"):
                return _Resp(qfq_text)
            if url.endswith("/hfq.js"):
                return _Resp(hfq_text)
            return _Resp('var x="payload";')

        monkeypatch.setattr(stock_zh_a_sina.http, "get", fake_get)
        monkeypatch.setattr(stock_zh_a_sina.py_mini_racer, "MiniRacer", _Racer)

    return install


def _hist(adjust):
    return stock_zh_a_sina.stock_zh_a_hist_sina(
        symbol="sh600000", start_date="20240101", end_date="20240110", adjust=adjust
    )


def _raw_prices():
    return pd.DataFrame(ROWS)[["open", "high", "low", "close"]].astype(float)


# ---------------------------------------------------------------- A 股两列因子


def test_a_share_no_adjust(fake_sina):
    fake_sina(A_QFQ, A_HFQ)
    df = _hist("")
    assert list(df.columns) == COLUMNS
    pd.testing.assert_frame_equal(
        df[["open", "high", "low", "close"]], _raw_prices(), check_dtype=False
    )


def test_a_share_qfq(fake_sina):
    fake_sina(A_QFQ, A_HFQ)
    df = _hist("qfq")
    factors = [1.25, 1.25, 1.0, 1.0, 1.0]
    expected = _raw_prices().div(factors, axis=0).round(2)
    assert list(df.columns) == COLUMNS
    pd.testing.assert_frame_equal(
        df[["open", "high", "low", "close"]], expected, check_dtype=False
    )


def test_a_share_qfq_keeps_two_decimals(fake_sina, monkeypatch):
    fake_sina(A_QFQ, A_HFQ)
    monkeypatch.setitem(ROWS[0], "close", 10.23)
    assert _hist("qfq").at[0, "close"] == 8.18  # 10.23 / 1.25 = 8.184


def test_a_share_hfq(fake_sina):
    fake_sina(A_QFQ, A_HFQ)
    df = _hist("hfq")
    factors = [3.2, 3.2, 4.0, 4.0, 4.0]
    expected = _raw_prices().mul(factors, axis=0).round(2)
    assert list(df.columns) == COLUMNS
    pd.testing.assert_frame_equal(
        df[["open", "high", "low", "close"]], expected, check_dtype=False
    )


@pytest.mark.parametrize(
    "adjust, text, column, values",
    [
        (
            "qfq-factor",
            A_QFQ,
            "qfq_factor",
            ["1.0000000000000000", "1.2500000000000000", "2.0000000000000000"],
        ),
        (
            "hfq-factor",
            A_HFQ,
            "hfq_factor",
            ["4.0000000000000000", "3.2000000000000000", "2.0000000000000000"],
        ),
    ],
)
def test_a_share_factor(fake_sina, adjust, text, column, values):
    fake_sina(text, text)
    df = _hist(adjust)
    assert list(df.columns) == ["date", column]
    assert [str(pd.Timestamp(d).date()) for d in df["date"]] == [
        "2024-01-04",
        "2023-06-01",
        "1900-01-01",
    ]
    assert df[column].tolist() == values


# ---------------------------------------------------------------- ETF/LOF 四列因子


@pytest.mark.parametrize(
    "symbol, adjust, expected",
    [
        ("sz161725", "", [0.626, 0.634, 0.622, 0.628]),
        ("sh510300", "qfq", [0.526, 0.534, 0.522, 0.528]),
        ("sh501018", "hfq", [0.713, 0.717, 0.711, 0.714]),
        ("sz180101", "", [0.626, 0.634, 0.622, 0.628]),
    ],
)
def test_fund_price_precision(fake_sina, monkeypatch, symbol, adjust, expected):
    fake_sina(ETF_QFQ, ETF_HFQ)
    cols = ["open", "high", "low", "close"]
    for col, value in zip(cols, [0.626, 0.634, 0.622, 0.628]):
        monkeypatch.setitem(ROWS[2], col, value)
    df = stock_zh_a_sina.stock_zh_a_hist_sina(
        symbol=symbol, start_date="20240104", end_date="20240104", adjust=adjust
    )
    assert df[cols].values.tolist() == [expected]


@pytest.mark.parametrize("adjust", ["", "qfq", "hfq"])
def test_fund_without_factors_preserves_price_move(fake_sina, monkeypatch, adjust):
    fake_sina(EMPTY, EMPTY)
    # 两个交易日的收盘价只差 0.001 元，保留两位小数会把两天都记成 5.13。
    monkeypatch.setitem(ROWS[2], "close", 5.128)
    monkeypatch.setitem(ROWS[3], "close", 5.129)
    df = stock_zh_a_sina.stock_zh_a_hist_sina(
        symbol="sz159915", start_date="20240104", end_date="20240105", adjust=adjust
    )
    assert df["close"].tolist() == [5.128, 5.129]


def test_etf_qfq_uses_s_and_u(fake_sina):
    fake_sina(ETF_QFQ, ETF_HFQ)
    df = _hist("qfq")
    # 前复权价 = 价格 / s - u
    s = [2.0, 2.0, 1.0, 1.0, 1.0]
    u = [0.3, 0.3, 0.1, 0.1, 0.0]
    expected = _raw_prices().div(s, axis=0).sub(u, axis=0).round(2)
    assert list(df.columns) == COLUMNS
    pd.testing.assert_frame_equal(
        df[["open", "high", "low", "close"]], expected, check_dtype=False
    )
    assert df["close"].tolist() == [4.8, 4.9, 5.1, 5.2, 5.1]


def test_etf_hfq_uses_s_and_u(fake_sina):
    fake_sina(ETF_QFQ, ETF_HFQ)
    df = _hist("hfq")
    # 后复权价 = (价格 + u) * s
    s = [1.0, 1.0, 0.5, 0.5, 0.5]
    u = [0.4, 0.4, 0.8, 0.8, 1.0]
    expected = _raw_prices().add(u, axis=0).mul(s, axis=0).round(2)
    assert list(df.columns) == COLUMNS
    pd.testing.assert_frame_equal(
        df[["open", "high", "low", "close"]], expected, check_dtype=False
    )
    assert df["close"].tolist() == [10.6, 10.8, 3.0, 3.05, 3.05]


@pytest.mark.parametrize(
    "adjust, text, rows",
    [
        (
            "qfq-factor",
            ETF_QFQ,
            [
                ("2024-01-08", 1.0, 0.0),
                ("2024-01-04", 1.0, 0.1),
                ("2023-06-01", 2.0, 0.3),
                ("1900-01-01", 2.0, 0.5),
            ],
        ),
        (
            "hfq-factor",
            ETF_HFQ,
            [
                ("2024-01-08", 0.5, 1.0),
                ("2024-01-04", 0.5, 0.8),
                ("2023-06-01", 1.0, 0.4),
                ("1900-01-01", 1.0, 0.0),
            ],
        ),
    ],
)
def test_etf_factor_returns_s_and_u(fake_sina, adjust, text, rows):
    fake_sina(text, text)
    df = _hist(adjust)
    assert list(df.columns) == ["date", "s", "u"]
    assert [str(pd.Timestamp(d).date()) for d in df["date"]] == [r[0] for r in rows]
    assert df["s"].tolist() == [r[1] for r in rows]
    assert df["u"].tolist() == [r[2] for r in rows]


# ---------------------------------------------------------------- 空因子 data=[]


@pytest.mark.parametrize("adjust", ["qfq", "hfq"])
def test_empty_factor_returns_unadjusted(fake_sina, adjust):
    fake_sina(EMPTY, EMPTY)
    df = _hist(adjust)
    raw = _hist("")
    assert list(df.columns) == COLUMNS
    pd.testing.assert_frame_equal(df, raw)


@pytest.mark.parametrize("adjust", ["qfq-factor", "hfq-factor"])
def test_empty_factor_mode_raises_clear_error(fake_sina, adjust):
    fake_sina(EMPTY, EMPTY)
    with pytest.raises(ValueError, match="factor not available"):
        _hist(adjust)
