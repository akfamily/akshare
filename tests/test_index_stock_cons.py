#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/23
Desc: index_stock_cons 的离线测试

不联网：用 monkeypatch 顶替 index_cons.http.get，用固定页面验证单页、分页、
分页重叠去重与警告行为。
"""

import warnings

import pytest

from akshare.index import index_cons

COLUMNS = ["品种代码", "品种名称", "纳入日期"]


class FakeResponse:
    def __init__(self, text):
        self.text = text
        self.encoding = "utf-8"


def _component_table(rows):
    body = "".join(
        f"<tr><td>{code}</td><td>{name}</td><td>{date}</td></tr>"
        for code, name, date in rows
    )
    return (
        "<table>"
        "<tr><th colspan='3'>最新成分</th></tr>"
        "<tr><th>品种代码</th><th>品种名称</th><th>纳入日期</th></tr>"
        f"{body}</table>"
    )


def _page_html(rows, last_href):
    # pandas.read_html 会丢掉 skiprows 之后变空的表，夹具里每张表都保留足够行
    fillers = (
        "<table><tr><td>nav</td><td>nav</td></tr>"
        "<tr><td>nav</td><td>nav</td></tr></table>"
    ) * 3
    pager = (
        '<table class="table2">'
        f'<tr><td><a href="{last_href}">尾页</a></td></tr>'
        "<tr><td>pager</td></tr>"
        "</table>"
    )
    return f"<html><body>{fillers}{_component_table(rows)}{pager}</body></html>"


def _install(monkeypatch, handler):
    calls = []

    def fake_get(url, params=None, **kwargs):
        calls.append(url)
        return FakeResponse(handler(url))

    monkeypatch.setattr(index_cons.http, "get", fake_get)
    return calls


def test_single_page_keeps_schema_and_zfill(monkeypatch):
    html = _page_html(
        [("1", "平安银行", "2005-04-08"), ("600000", "浦发银行", "2005-04-08")],
        last_href="#",
    )
    calls = _install(monkeypatch, lambda url: html)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        df = index_cons.index_stock_cons(symbol="399639")
    assert list(df.columns) == COLUMNS
    assert df["品种代码"].tolist() == ["000001", "600000"]
    assert df["纳入日期"].tolist() == ["2005-04-08", "2005-04-08"]
    assert len(calls) == 1


def test_multipage_without_overlap_does_not_warn(monkeypatch):
    page1 = [("600000", "浦发银行", "2024-06-17"), ("000001", "平安银行", "2005-04-08")]
    page2 = [("600519", "贵州茅台", "2005-04-08")]
    pages = {
        "1": _page_html(page1, "vII_NewestComponent.php?page=2&indexid=000300"),
        "2": _page_html(page2, "vII_NewestComponent.php?page=2&indexid=000300"),
    }
    landing = _page_html(page1, "vII_NewestComponent.php?page=2&indexid=000300")
    calls = _install(
        monkeypatch,
        lambda url: (
            landing
            if url.endswith("/indexid/000300.phtml")
            else pages[url.split("page=")[1].split("&")[0]]
        ),
    )
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        df = index_cons.index_stock_cons(symbol="000300")
    assert df["品种代码"].tolist() == ["600000", "000001", "600519"]
    assert len(calls) == 3


def test_multipage_overlap_dedupes_and_warns(monkeypatch):
    page1 = [
        ("688001", "华兴源创", "2024-06-17"),
        ("2202", "金风科技", "2024-06-17"),
        ("600118", "中国卫星", "2024-06-17"),
    ]
    page2 = [
        ("002202", "金风科技", "2024-06-17"),
        ("600118", "中国卫星", "2024-06-17"),
        ("1", "平安银行", "2005-04-08"),
    ]
    pages = {
        "1": _page_html(page1, "vII_NewestComponent.php?page=2&indexid=000300"),
        "2": _page_html(page2, "vII_NewestComponent.php?page=2&indexid=000300"),
    }
    landing = _page_html(page1, "vII_NewestComponent.php?page=2&indexid=000300")
    _install(
        monkeypatch,
        lambda url: (
            landing
            if url.endswith("/indexid/000300.phtml")
            else pages[url.split("page=")[1].split("&")[0]]
        ),
    )
    with pytest.warns(UserWarning, match="index_stock_cons_csindex"):
        df = index_cons.index_stock_cons(symbol="000300")
    assert list(df.columns) == COLUMNS
    # 代码先补零再去重（"2202" 与 "002202" 视为同一只），保留首次出现且顺序不变
    assert df["品种代码"].tolist() == ["688001", "002202", "600118", "000001"]
    assert len(df) == 4
