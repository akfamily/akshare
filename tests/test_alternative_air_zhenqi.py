#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/23
Desc: 真气网加密密钥读取的离线测试

不联网：用 monkeypatch 顶替 http.get，模拟新旧页面返回。
"""

from types import SimpleNamespace

import pytest

from akshare.alternative import alternative_air_zhenqi as zhenqi_module
from akshare.exceptions import DataParsingError

_KEYS_HTML = """
<script>
    var akb33 = "1323";
    var akb34 = "Xl1HFZpUnNjmi3QD";
    var akb35 = "35JW0LGsB=7URanw";
    var akb36 = "J8i=pk0Nb6s9qoAg";
    var akb48 = "HWrc69u0"
</script>
"""


def test_zhenqi_page_keys_reads_history_page(monkeypatch):
    urls = []

    def fake_get(url, **kwargs):
        urls.append(url)
        if url.endswith("/history"):
            return SimpleNamespace(text=_KEYS_HTML)
        return SimpleNamespace(text="<html></html>")

    monkeypatch.setattr(zhenqi_module.http, "get", fake_get)
    keys = zhenqi_module._zhenqi_page_keys()
    assert keys["akb33"] == "1323"
    assert keys["akb48"] == "HWrc69u0"
    assert urls == ["https://www.zq12369.com/history"]


def test_zhenqi_page_keys_falls_back_to_homepage(monkeypatch):
    urls = []

    def fake_get(url, **kwargs):
        urls.append(url)
        if url == "https://www.zq12369.com/":
            return SimpleNamespace(text=_KEYS_HTML)
        return SimpleNamespace(text="<html></html>")

    monkeypatch.setattr(zhenqi_module.http, "get", fake_get)
    keys = zhenqi_module._zhenqi_page_keys()
    assert keys["akb36"] == "J8i=pk0Nb6s9qoAg"
    assert urls == [
        "https://www.zq12369.com/history",
        "https://www.zq12369.com/",
    ]


def test_zhenqi_page_keys_missing_raises(monkeypatch):
    monkeypatch.setattr(
        zhenqi_module.http,
        "get",
        lambda url, **kwargs: SimpleNamespace(text="<html></html>"),
    )
    with pytest.raises(DataParsingError):
        zhenqi_module._zhenqi_page_keys()
