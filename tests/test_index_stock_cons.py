#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/22
Desc: index_stock_cons 的离线测试

新浪最新成份页按纳入日期排序，同一天的成份没有唯一一次序，相邻 HTML 分页会在
边界上重叠：拼接后出现重复代码，同时漏掉真正的成份股。全程不联网，用假页面
固定去重、补全和回退行为。
"""

from io import BytesIO

import pandas as pd

from akshare.index import index_cons


class FakeResponse:
    def __init__(self, text="", content=None, payload=None, status_code=200):
        self.text = text
        self.content = content if content is not None else text.encode("utf-8")
        self._payload = payload
        self.status_code = status_code
        self.encoding = "utf-8"

    def json(self):
        return self._payload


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


def _stock_page(code, name, index_rows):
    body = "".join(
        "<tr>"
        f"<td>{index_name}</td><td>{index_code}</td>"
        f"<td>{entry}</td><td>{exit_date}</td>"
        "</tr>"
        for index_name, index_code, entry, exit_date in index_rows
    )
    return (
        "<html><head>"
        f"<title>{name}({code})相关资料_新浪财经_新浪网</title>"
        "</head><body>"
        '<table id="Table2">'
        "<tr><th colspan='4'>所属指数</th></tr>"
        "<tr><th>指数名称</th><th>指数代码</th><th>进入日期</th><th>退出日期</th></tr>"
        f"{body}</table></body></html>"
    )


def _csindex_xlsx(rows):
    frame = pd.DataFrame(
        [
            [
                "20261221",
                "000300",
                "沪深300",
                "CSI 300",
                code,
                name,
                name,
                "深圳证券交易所",
                "SZSE",
            ]
            for code, name in rows
        ]
    )
    buffer = BytesIO()
    frame.to_excel(buffer, index=False)
    return buffer.getvalue()


def _install(monkeypatch, handler):
    calls = []

    def fake_get(url, params=None, **kwargs):
        calls.append((url, params))
        return handler(url, params)

    monkeypatch.setattr(index_cons.http, "get", fake_get)
    return calls


PAGE1 = [
    ("688001", "华兴源创", "2024-06-17"),
    ("2202", "金风科技", "2024-06-17"),
    ("600118", "中国卫星", "2024-06-17"),
]
PAGE2_OVERLAP = [
    ("2202", "金风科技", "2024-06-17"),
    ("600118", "中国卫星", "2024-06-17"),
    ("1", "平安银行", "2005-04-08"),
]
PAGE2_CLEAN = [
    ("600000", "浦发银行", "2024-06-17"),
    ("1", "平安银行", "2005-04-08"),
]
CSINDEX_ROWS = [
    ("688001", "华兴源创"),
    ("002202", "金风科技"),
    ("600118", "中国卫星"),
    ("600900", "长江电力"),
    ("000001", "平安银行"),
]


def test_single_page_keeps_schema_and_zfill(monkeypatch):
    html = _page_html(
        [("1", "平安银行", "2005-04-08"), ("600000", "浦发银行", "2005-04-08")],
        last_href="#",
    )

    def handler(url, params):
        assert "vII_NewestComponent" in url
        return FakeResponse(text=html)

    calls = _install(monkeypatch, handler)
    df = index_cons.index_stock_cons(symbol="399639")
    assert list(df.columns) == ["品种代码", "品种名称", "纳入日期"]
    assert df["品种代码"].tolist() == ["000001", "600000"]
    assert df["纳入日期"].tolist() == ["2005-04-08", "2005-04-08"]
    assert len(calls) == 1


def test_clean_multipage_does_not_query_fallback(monkeypatch):
    landing = _page_html(
        PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=000300"
    )
    pages = {
        "1": _page_html(
            PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=000300"
        ),
        "2": _page_html(
            PAGE2_CLEAN, last_href="vII_NewestComponent.php?page=2&indexid=000300"
        ),
    }

    def handler(url, params):
        if "indexid/000300.phtml" in url:
            return FakeResponse(text=landing)
        if "vII_NewestComponent.php" in url:
            page = url.split("page=")[1].split("&")[0]
            return FakeResponse(text=pages[page])
        raise AssertionError(f"unexpected url {url}")

    _install(monkeypatch, handler)
    df = index_cons.index_stock_cons(symbol="000300")
    assert df["品种代码"].tolist() == [
        "688001",
        "002202",
        "600118",
        "600000",
        "000001",
    ]
    assert df["品种代码"].is_unique


def test_overlap_uses_csindex_and_restores_missing_constituents(monkeypatch):
    landing = _page_html(
        PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=000300"
    )
    pages = {
        "1": _page_html(
            PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=000300"
        ),
        "2": _page_html(
            PAGE2_OVERLAP, last_href="vII_NewestComponent.php?page=2&indexid=000300"
        ),
    }
    stock_html = _stock_page(
        "600900",
        "长江电力",
        [
            ("沪深300", "000300", "2005-04-08", "2013-12-16"),
            ("沪深300", "000300", "2024-06-17", ""),
        ],
    )

    def handler(url, params):
        if "indexid/000300.phtml" in url:
            return FakeResponse(text=landing)
        if "vII_NewestComponent.php" in url:
            page = url.split("page=")[1].split("&")[0]
            return FakeResponse(text=pages[page])
        if url.endswith("000300cons.xls"):
            return FakeResponse(content=_csindex_xlsx(CSINDEX_ROWS))
        if "stockid/600900.phtml" in url:
            return FakeResponse(text=stock_html)
        raise AssertionError(f"unexpected url {url}")

    _install(monkeypatch, handler)
    df = index_cons.index_stock_cons(symbol="000300")
    assert list(df.columns) == ["品种代码", "品种名称", "纳入日期"]
    assert df["品种代码"].is_unique
    assert set(df["品种代码"]) == {
        "688001",
        "002202",
        "600118",
        "600900",
        "000001",
    }
    restored = df.loc[df["品种代码"] == "600900"].iloc[0]
    assert restored["品种名称"] == "长江电力"
    assert restored["纳入日期"] == "2024-06-17"
    assert df["纳入日期"].tolist() == sorted(df["纳入日期"].tolist(), reverse=True)


def test_overlap_falls_back_to_eastmoney_when_csindex_missing(monkeypatch):
    landing = _page_html(
        PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=399006"
    )
    pages = {
        "1": _page_html(
            PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=399006"
        ),
        "2": _page_html(
            PAGE2_OVERLAP, last_href="vII_NewestComponent.php?page=2&indexid=399006"
        ),
    }
    stock_html = _stock_page(
        "300750",
        "宁德时代",
        [("创业板指", "399006", "2023-12-18", "")],
    )

    def handler(url, params):
        if "indexid/399006.phtml" in url:
            return FakeResponse(text=landing)
        if "vII_NewestComponent.php" in url:
            page = url.split("page=")[1].split("&")[0]
            return FakeResponse(text=pages[page])
        if url.endswith("399006cons.xls"):
            raise ValueError("Excel file format cannot be determined")
        if "datacenter-web.eastmoney.com" in url:
            page = int(params["pageNumber"])
            if page == 1:
                data = [
                    {"SECURITY_CODE": "688001", "INDEX_CODE": "399006"},
                    {"SECURITY_CODE": "002202", "INDEX_CODE": "399006"},
                    {"SECURITY_CODE": "600118", "INDEX_CODE": "399006"},
                ]
            else:
                data = [
                    {"SECURITY_CODE": "000001", "INDEX_CODE": "399006"},
                    {"SECURITY_CODE": "300750", "INDEX_CODE": "399006"},
                ]
            return FakeResponse(
                payload={
                    "success": True,
                    "result": {"pages": 2, "count": 5, "data": data},
                }
            )
        if "stockid/300750.phtml" in url:
            return FakeResponse(text=stock_html)
        raise AssertionError(f"unexpected url {url}")

    _install(monkeypatch, handler)
    df = index_cons.index_stock_cons(symbol="399006")
    assert set(df["品种代码"]) == {
        "688001",
        "002202",
        "600118",
        "000001",
        "300750",
    }
    restored = df.loc[df["品种代码"] == "300750"].iloc[0]
    assert restored["品种名称"] == "宁德时代"
    assert restored["纳入日期"] == "2023-12-18"


def test_overlap_without_roster_only_drops_duplicates(monkeypatch):
    landing = _page_html(
        PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=000300"
    )
    pages = {
        "1": _page_html(
            PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=000300"
        ),
        "2": _page_html(
            PAGE2_OVERLAP, last_href="vII_NewestComponent.php?page=2&indexid=000300"
        ),
    }

    def handler(url, params):
        if "indexid/000300.phtml" in url:
            return FakeResponse(text=landing)
        if "vII_NewestComponent.php" in url:
            page = url.split("page=")[1].split("&")[0]
            return FakeResponse(text=pages[page])
        if url.endswith("000300cons.xls"):
            raise ValueError("csindex unavailable")
        if "datacenter-web.eastmoney.com" in url:
            return FakeResponse(payload={"success": False, "result": None})
        raise AssertionError(f"unexpected url {url}")

    _install(monkeypatch, handler)
    df = index_cons.index_stock_cons(symbol="000300")
    assert df["品种代码"].tolist() == ["688001", "002202", "600118", "000001"]
    assert df["品种代码"].is_unique
    assert "600900" not in set(df["品种代码"])


def test_csindex_roster_not_larger_than_sina_falls_back_to_eastmoney(monkeypatch):
    landing = _page_html(
        PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=000300"
    )
    pages = {
        "1": _page_html(
            PAGE1, last_href="vII_NewestComponent.php?page=2&indexid=000300"
        ),
        "2": _page_html(
            PAGE2_OVERLAP, last_href="vII_NewestComponent.php?page=2&indexid=000300"
        ),
    }
    stock_html = _stock_page(
        "600900",
        "长江电力",
        [("沪深300", "000300", "2024-06-17", "")],
    )

    def handler(url, params):
        if "indexid/000300.phtml" in url:
            return FakeResponse(text=landing)
        if "vII_NewestComponent.php" in url:
            page = url.split("page=")[1].split("&")[0]
            return FakeResponse(text=pages[page])
        if url.endswith("000300cons.xls"):
            # 去重后新浪已有 4 只，这份名单没有更完整
            return FakeResponse(
                content=_csindex_xlsx(
                    [
                        ("688001", "华兴源创"),
                        ("002202", "金风科技"),
                        ("600118", "中国卫星"),
                        ("000001", "平安银行"),
                    ]
                )
            )
        if "datacenter-web.eastmoney.com" in url:
            return FakeResponse(
                payload={
                    "success": True,
                    "result": {
                        "pages": 1,
                        "count": 5,
                        "data": [
                            {"SECURITY_CODE": code, "INDEX_CODE": "000300"}
                            for code, _ in CSINDEX_ROWS
                        ],
                    },
                }
            )
        if "stockid/600900.phtml" in url:
            return FakeResponse(text=stock_html)
        raise AssertionError(f"unexpected url {url}")

    _install(monkeypatch, handler)
    df = index_cons.index_stock_cons(symbol="000300")
    assert "600900" in set(df["品种代码"])
    assert df["品种代码"].nunique() == 5
