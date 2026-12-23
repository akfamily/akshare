#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/23
Desc: futures_zh_daily_sina / futures_zh_min_sina 的离线测试

不联网：用 monkeypatch 顶替 http.get，模拟新浪对无效合约返回 (null) 及正常响应。
"""

from types import SimpleNamespace

import pytest

from akshare.futures import futures_zh_sina as module


def _patch_text(monkeypatch, text):
    monkeypatch.setattr(
        module.http, "get", lambda url, **kwargs: SimpleNamespace(text=text)
    )


def test_daily_invalid_symbol_raises_value_error(monkeypatch):
    _patch_text(
        monkeypatch,
        "/*<script>location.href='//sina.com';</script>*/\nvar _V21052021_4_12=(null);",
    )
    with pytest.raises(ValueError, match="未获取到 XX0 的日频数据"):
        module.futures_zh_daily_sina(symbol="XX0")


def test_daily_malformed_response_raises_value_error(monkeypatch):
    _patch_text(monkeypatch, "<html>unexpected</html>")
    with pytest.raises(ValueError, match="未获取到 RB0 的日频数据"):
        module.futures_zh_daily_sina(symbol="RB0")


def test_daily_normal_response(monkeypatch):
    _patch_text(
        monkeypatch,
        "var _V21052021_4_12=(["
        '{"d":"2024-04-02","o":"3459.000","h":"3493.000","l":"3431.000",'
        '"c":"3463.000","v":"1217107","p":"1026768","s":"3463.000"}'
        "]);",
    )
    df = module.futures_zh_daily_sina(symbol="RB0")
    assert list(df.columns) == [
        "date",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "hold",
        "settle",
    ]
    assert df.loc[0, "date"] == "2024-04-02"
    assert df.loc[0, "close"] == 3463.0
    assert df["close"].dtype == "float64"


def test_min_invalid_symbol_raises_value_error(monkeypatch):
    _patch_text(
        monkeypatch,
        "/*<script>location.href='//sina.com';</script>*/\n=(null);",
    )
    with pytest.raises(ValueError, match="未获取到 RB0,HC0 的分时数据"):
        module.futures_zh_min_sina(symbol="RB0,HC0")


def test_min_normal_response(monkeypatch):
    _patch_text(
        monkeypatch,
        'var x=([{"d":"2025-01-14 21:13:00","o":"3278.000","h":"3280.000",'
        '"l":"3278.000","c":"3279.000","v":"3485","p":"1739947"}]);',
    )
    df = module.futures_zh_min_sina(symbol="RB0", period="1")
    assert list(df.columns) == [
        "datetime",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "hold",
    ]
    assert df.loc[0, "datetime"] == "2025-01-14 21:13:00"
    assert df.loc[0, "close"] == 3279.0
