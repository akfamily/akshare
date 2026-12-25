#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/25
Desc: 同花顺技术选股接口的离线测试

不联网：用 monkeypatch 顶替模块用到的 http.get，按请求的 URL 返回预设的 HTML。
覆盖请求地址不再带已失效的 /free/1/，正常解析与分页，以及找不到表格时不再 exit()。
"""

from types import SimpleNamespace

import pandas as pd
import pytest

from akshare.stock.other import stock_technology_ths as ths

_READ_HTML_HEADER = {
    "cxg": [
        "序号",
        "股票代码",
        "股票简称",
        "涨跌幅",
        "换手率",
        "最新价(元)",
        "前期高点",
        "前期高点日期",
    ],
    "cxd": [
        "序号",
        "股票代码",
        "股票简称",
        "涨跌幅",
        "换手率",
        "最新价(元)",
        "前期低点",
        "前期低点日期",
    ],
    "lxsz": [
        "序号",
        "股票代码",
        "股票简称",
        "收盘价",
        "最高价",
        "最低价",
        "连涨天数",
        "连续涨跌幅",
        "累计换手率",
        "所属行业",
    ],
    "lxxd": [
        "序号",
        "股票代码",
        "股票简称",
        "收盘价",
        "最高价",
        "最低价",
        "连跌天数",
        "连续涨跌幅",
        "累计换手率",
        "所属行业",
    ],
}


def _read_html_page(kind, page, total, code):
    header = "".join(f"<th>{h}</th>" for h in _READ_HTML_HEADER[kind])
    if kind in ("cxg", "cxd"):
        cells = [
            str(page),
            code,
            "测试股",
            "1.50%",
            "2.50%",
            "10.00",
            "9.00",
            "2026-12-24",
        ]
    else:
        cells = [
            str(page),
            code,
            "测试股",
            "10.00",
            "10.50",
            "9.50",
            "3",
            "4.00%",
            "5.00%",
            "银行",
        ]
    row = "".join(f"<td>{c}</td>" for c in cells)
    return (
        f'<table class="m-table J-ajax-table"><thead><tr>{header}</tr></thead>'
        f"<tbody><tr>{row}</tr></tbody></table>"
        f'<span class="page_info">{page}/{total}</span>'
    )


def _cell_page(kind, page, total, code):
    if kind in ("cxfl", "cxsl"):
        cells = [
            "1",
            code,
            "测试股",
            "1.50%",
            "10.00",
            "1000",
            "800",
            "3",
            "4.00%",
            "银行",
        ]
    elif kind in ("xstp", "xxtp"):
        cells = ["1", code, "测试股", "10.00", "7.39亿", "1405.80万", "-1.50%", "2.50%"]
    elif kind == "ljqs":
        cells = ["1", code, "测试股", "10.00", "3", "4.00%", "5.00%", "银行"]
    else:  # ljqd
        cells = ["1", code, "测试股", "10.00", "3", "-4.00%", "5.00%", "银行"]
    row = "".join(f"<td>{c}</td>" for c in cells)
    return (
        f'<table class="m-table J-ajax-table"><tbody><tr>{row}</tr></tbody></table>'
        f'<span class="page_info">{page}/{total}</span>'
    )


def _xzjp_page():
    cells = [
        "1",
        "2026-12-25",
        "000932",
        "华菱钢铁",
        "3.27",
        "3.48%",
        "举牌方",
        "210.45万",
        "3.15",
        "0.03%",
        "5.48亿",
        "8.00%",
        "历史数据",
    ]
    row = "".join(f"<td>{c}</td>" for c in cells)
    return f'<table class="m-table J-ajax-table"><tbody><tr>{row}</tr></tbody></table>'


_NO_TABLE = "<html><body>Invalid report parameters</body></html>"

# (函数名, 调用参数, 页面类型, URL 中的路径片段)
_CASES = [
    ("stock_rank_cxg_ths", {}, "cxg"),
    ("stock_rank_cxd_ths", {}, "cxd"),
    ("stock_rank_lxsz_ths", {}, "lxsz"),
    ("stock_rank_lxxd_ths", {}, "lxxd"),
    ("stock_rank_cxfl_ths", {}, "cxfl"),
    ("stock_rank_cxsl_ths", {}, "cxsl"),
    ("stock_rank_xstp_ths", {}, "xstp"),
    ("stock_rank_xxtp_ths", {}, "xxtp"),
    ("stock_rank_ljqs_ths", {}, "ljqs"),
    ("stock_rank_ljqd_ths", {}, "ljqd"),
]


@pytest.fixture(autouse=True)
def ths_js(monkeypatch):
    monkeypatch.setattr(
        ths,
        "_get_file_content_ths",
        lambda file="ths.js": "function v() { return 'test'; }",
    )


def _install(monkeypatch, kind, total=2, missing_from=None):
    requested = []

    def fake_get(url, **kwargs):
        requested.append(url)
        page = 1
        if "/page/" in url:
            page = int(url.split("/page/")[1].split("/")[0])
        if missing_from is not None and page >= missing_from:
            return SimpleNamespace(text=_NO_TABLE, status_code=200)
        if kind == "xzjp":
            return SimpleNamespace(text=_xzjp_page(), status_code=200)
        if kind in _READ_HTML_HEADER:
            html = _read_html_page(kind, page, total, f"00000{page}")
        else:
            html = _cell_page(kind, page, total, f"00000{page}")
        return SimpleNamespace(text=html, status_code=200)

    monkeypatch.setattr(ths.http, "get", fake_get)
    return requested


@pytest.mark.parametrize("name,kwargs,kind", _CASES)
def test_rank_urls_drop_free_segment_and_parse_pages(monkeypatch, name, kwargs, kind):
    requested = _install(monkeypatch, kind, total=2)
    df = getattr(ths, name)(**kwargs)
    assert requested, name
    assert all("/free/1/" not in url for url in requested)
    assert all("/ajax/1/" in url for url in requested)
    pages = sorted(
        int(url.split("/page/")[1].split("/")[0])
        for url in requested
        if "/page/" in url
    )
    assert pages[-1] == 2
    assert len(df) == 2
    assert df["股票代码"].tolist() == ["000001", "000002"]
    assert not df.empty


def test_xzjp_still_parses(monkeypatch):
    requested = _install(monkeypatch, "xzjp")
    df = ths.stock_rank_xzjp_ths()
    assert len(requested) == 1
    assert len(df) == 1
    assert df["股票代码"].tolist() == ["000932"]
    assert "历史数据" not in df.columns


@pytest.mark.parametrize(
    "name",
    [
        "stock_rank_cxfl_ths",
        "stock_rank_cxsl_ths",
        "stock_rank_xstp_ths",
        "stock_rank_xxtp_ths",
        "stock_rank_ljqs_ths",
        "stock_rank_ljqd_ths",
        "stock_rank_xzjp_ths",
    ],
)
def test_missing_table_returns_empty_frame(monkeypatch, name):
    kind = name.removeprefix("stock_rank_").removesuffix("_ths")
    _install(monkeypatch, kind, missing_from=1)
    with pytest.warns(UserWarning, match="未找到表格"):
        df = getattr(ths, name)()
    assert isinstance(df, pd.DataFrame)
    assert df.empty
    assert "股票代码" in df.columns


def test_missing_table_on_later_page_keeps_earlier_rows(monkeypatch):
    _install(monkeypatch, "cxfl", total=3, missing_from=2)
    with pytest.warns(UserWarning, match="未找到表格"):
        df = ths.stock_rank_cxfl_ths()
    assert df["股票代码"].tolist() == ["000001"]
