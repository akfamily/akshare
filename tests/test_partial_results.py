#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/12
Desc: 上游出错或分页受限时不返回残缺数据的离线测试

不联网：用 monkeypatch 顶替各模块用到的 http.get / http.post，按请求内容返回预设的响应。
覆盖 1.20.78 修复的同花顺、腾讯、东财公告、上证 e 互动、金十与央视网共 8 处。
"""

import datetime
import json

import pandas as pd
import pytest
import requests

from akshare.alternative import alternative_news_cctv as news_cctv
from akshare.exceptions import APIError, DataParsingError, InvalidParameterError
from akshare.fund import fund_etf_holding_js
from akshare.stock.board import stock_board_concept_ths, stock_sns_sseinfo
from akshare.stock.quote import stock_zh_a_tick_tx, stock_zh_ah_tx
from akshare.stock.research import stock_notice
from akshare.utils import http


class _Resp:
    def __init__(self, text="", status_code=200, payload=None):
        self.text = text
        self.status_code = status_code
        self._payload = payload
        self.encoding = "utf-8"

    def json(self):
        if self._payload is not None:
            return self._payload
        return json.loads(self.text)

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


# ---- stock_zh_a_tick_tx ----


def _tick_page(page, rows):
    body = "|".join(
        f"{page * 10 + i}/09:3{i}:00/12.1{i}/0.01/100/121000/B" for i in range(rows)
    )
    return f'v_detail_data_sz000001=[{page},"{body}"]'


def test_tick_tx_stops_at_empty_page(monkeypatch):
    pages = {0: _tick_page(0, 2), 1: _tick_page(1, 1)}
    requested = []

    def fake_get(url, params=None, **kwargs):
        requested.append(params["p"])
        return _Resp(pages.get(params["p"], ""))

    monkeypatch.setattr(http, "get", fake_get)
    with pytest.warns(UserWarning):
        df = stock_zh_a_tick_tx.stock_zh_a_tick_tx(symbol="sz000001")
    assert requested == [0, 1, 2]
    assert len(df) == 3
    assert df.columns.tolist() == [
        "成交时间",
        "成交价格",
        "价格变动",
        "成交量",
        "成交金额",
        "性质",
    ]
    assert df["性质"].tolist() == ["买盘"] * 3


def test_tick_tx_raises_on_failure_midway(monkeypatch):
    def fake_get(url, params=None, **kwargs):
        if params["p"] == 0:
            return _Resp(_tick_page(0, 2))
        raise requests.ConnectionError("connection reset")

    monkeypatch.setattr(http, "get", fake_get)
    with pytest.warns(UserWarning), pytest.raises(requests.ConnectionError):
        stock_zh_a_tick_tx.stock_zh_a_tick_tx(symbol="sz000001")


def test_tick_tx_raises_on_garbage(monkeypatch):
    monkeypatch.setattr(
        http, "get", lambda url, params=None, **kwargs: _Resp("<html>busy</html>")
    )
    with pytest.warns(UserWarning), pytest.raises(DataParsingError):
        stock_zh_a_tick_tx.stock_zh_a_tick_tx(symbol="sz000001")


# ---- 同花顺 ----

_BLOCKED = '<script type="text/javascript" src="//s.thsi.cn/js/chameleon/chameleon.1.7.min.js"></script>'


def _summary_page(page, total):
    rows = "".join(
        f"<tr><td>2026-10-{page:02d}</td>"
        f'<td><a href="http://q.10jqka.com.cn/gn/detail/code/30{page}{i}/">概念{page}{i}</a></td>'
        f"<td>事件</td><td>--</td><td>{10 + i}</td></tr>"
        for i in range(2)
    )
    return (
        "<table><thead><tr><th>日期</th><th>概念名称</th><th>驱动事件</th>"
        f"<th>龙头股</th><th>成分股数量</th></tr></thead><tbody>{rows}</tbody></table>"
        f'<span class="page_info">{page}/{total}</span>'
    )


@pytest.fixture
def ths_js(monkeypatch):
    monkeypatch.setattr(
        stock_board_concept_ths,
        "_get_file_content_ths",
        lambda file="ths.js": "function v() { return 'test'; }",
    )


def test_concept_summary_stops_at_blocked_page(monkeypatch, ths_js):
    requested = []

    def fake_get(url, **kwargs):
        page = int(url.split("/page/")[1].split("/")[0])
        requested.append(page)
        return _Resp(_summary_page(page, 39) if page <= 2 else _BLOCKED)

    monkeypatch.setattr(http, "get", fake_get)
    with pytest.warns(UserWarning, match="匿名访问只能取到前 2 页"):
        df = stock_board_concept_ths.stock_board_concept_summary_ths()
    # 第 3 页被拦截后不再请求后面的页
    assert requested == [1, 2, 3]
    assert len(df) == 4
    assert df["成分股数量"].tolist() == [10, 11, 10, 11]
    assert df["日期"].iloc[0] == datetime.date(2026, 10, 1)


def test_concept_summary_no_warning_when_complete(monkeypatch, ths_js):
    def fake_get(url, **kwargs):
        page = int(url.split("/page/")[1].split("/")[0])
        return _Resp(_summary_page(page, 2))

    monkeypatch.setattr(http, "get", fake_get)
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        df = stock_board_concept_ths.stock_board_concept_summary_ths()
    assert len(df) == 4


def test_concept_summary_first_page_blocked(monkeypatch, ths_js):
    monkeypatch.setattr(http, "get", lambda url, **kwargs: _Resp(_BLOCKED))
    with pytest.raises(APIError):
        stock_board_concept_ths.stock_board_concept_summary_ths()


def test_parse_ths_year_line():
    ok = _Resp('quotebridge_v4_line_bk_885611_01_2026({"data":"20260105,1,2,3,4,5,6"})')
    assert stock_board_concept_ths._parse_ths_year_line(ok, 2026)["data"].startswith(
        "20260105"
    )
    with pytest.raises(DataParsingError, match="2026"):
        stock_board_concept_ths._parse_ths_year_line(_Resp(_BLOCKED), 2026)


# ---- stock_zh_ah_daily_tx ----


def test_ah_daily_tx_dedupes_and_clips_years(monkeypatch):
    def fake_get(url, params=None, **kwargs):
        year = int(params["param"].split(",")[2][:4])
        # 前复权接口按“截至年底最近 N 根”返回，会带出开始年份之前的数据
        rows = [
            [f"{year - 1}-12-31", "1", "2", "3", "0.5", "100", "", "", ""],
            [f"{year}-06-30", "1", "2", "3", "0.5", "100", "", "", ""],
            [f"{year}-12-31", "1", "2", "3", "0.5", "100", "", "", ""],
        ]
        payload = {"code": 0, "data": {"hk02318": {"qfqday": rows}}}
        return _Resp(f"kline_dayqfq{year}={json.dumps(payload)}")

    monkeypatch.setattr(http, "get", fake_get)
    df = stock_zh_ah_tx.stock_zh_ah_daily_tx(
        symbol="02318", start_year="2022", end_year="2023", adjust="qfq"
    )
    assert df["日期"].tolist() == [
        datetime.date(2022, 6, 30),
        datetime.date(2022, 12, 31),
        datetime.date(2023, 6, 30),
        datetime.date(2023, 12, 31),
    ]


def test_ah_daily_tx_skips_years_before_listing(monkeypatch):
    def fake_get(url, params=None, **kwargs):
        year = int(params["param"].split(",")[2][:4])
        node = (
            {"qt": {}}
            if year < 2004
            else {
                "qfqday": [[f"{year}-06-24", "1", "2", "3", "0.5", "100", "", "", ""]]
            }
        )
        return _Resp(json.dumps({"code": 0, "data": {"hk02318": node}}))

    monkeypatch.setattr(http, "get", fake_get)
    df = stock_zh_ah_tx.stock_zh_ah_daily_tx(
        symbol="02318", start_year="2002", end_year="2004", adjust="qfq"
    )
    assert df["日期"].tolist() == [datetime.date(2004, 6, 24)]


def test_ah_daily_tx_raises_without_data_node(monkeypatch):
    monkeypatch.setattr(
        http,
        "get",
        lambda url, params=None, **kwargs: _Resp(
            json.dumps({"code": -1, "msg": "param error", "data": []})
        ),
    )
    with pytest.raises(APIError, match="param error"):
        stock_zh_ah_tx.stock_zh_ah_daily_tx(
            symbol="02318", start_year="2022", end_year="2022"
        )


# ---- stock_notice_report ----


def _notice(art_code, codes, columns):
    return {
        "art_code": art_code,
        "display_time": "",
        "eiTime": "",
        "notice_date": "2026-12-11 00:00:00",
        "title": f"公告{art_code}",
        "columns": columns,
        "codes": codes,
    }


def _code(stock_code, ann_type):
    return {
        "stock_code": stock_code,
        "short_name": f"名称{stock_code}",
        "ann_type": ann_type,
        "inner_code": "",
        "market_code": "",
    }


def test_notice_rows_keep_codes_aligned(monkeypatch):
    items = [
        # 多个代码且没有 A 股代码：原先不产生代码记录，后面的公告全部错位
        _notice(
            "AN1",
            [_code("01234", "H"), _code("900901", "B")],
            [{"column_code": "1", "column_name": "类型1"}],
        ),
        # 缺少类型：原先整页丢弃
        _notice("AN2", [_code("600000", "A")], []),
        _notice(
            "AN3",
            [_code("000001", "H"), _code("000002", "A,SZA")],
            [{"column_code": "3", "column_name": "类型3"}],
        ),
    ]
    payload = {"data": {"total_hits": len(items), "list": items}}
    monkeypatch.setattr(
        http, "get", lambda url, params=None, **kwargs: _Resp(payload=payload)
    )
    df = stock_notice.stock_notice_report(symbol="全部", date="20261211")
    assert df["代码"].tolist() == ["01234", "600000", "000002"]
    assert df["公告标题"].tolist() == ["公告AN1", "公告AN2", "公告AN3"]
    assert df["公告类型"].tolist()[0] == "类型1"
    assert pd.isna(df["公告类型"].tolist()[1])
    assert df["网址"].tolist()[2].endswith("/000002/AN3.html")


# ---- stock_sns_sseinfo ----


def _sse_page():
    return (
        '<div class="m_feed_txt">:浙江大学(603119)请问公司的研发进展如何？'
        + "补足长度" * 40
        + "</div>"
        '<div class="m_feed_txt">感谢关注，研发进展顺利。</div>'
        '<div class="m_feed_from">2026-12-01\n\n来自 网站</div>'
        '<div class="m_feed_from">2026-12-02\n\n来自 网站</div>'
        '<a rel="face" title="投资者"></a>'
    )


def test_sns_sseinfo_requests_each_page_once(monkeypatch):
    monkeypatch.setattr(stock_sns_sseinfo, "_fetch_stock_uid", lambda: {"603119": "1"})
    requested = []

    def fake_post(url, params=None, **kwargs):
        requested.append(params["page"])
        return _Resp(_sse_page() if params["page"] == 1 else "<div></div>")

    monkeypatch.setattr(http, "post", fake_post)
    with pytest.warns(UserWarning):
        df = stock_sns_sseinfo.stock_sns_sseinfo(symbol="603119")
    assert requested == [1, 2]
    assert len(df) == 1
    assert df["股票代码"].iloc[0] == "603119"
    assert df["回答"].iloc[0] == "感谢关注，研发进展顺利。"


# ---- fund_gold_etf_holding_js ----


def test_etf_holding_stops_when_cursor_does_not_move(monkeypatch):
    calls = []

    def fake_get(url, params=None, **kwargs):
        calls.append(params["max_date"])
        if len(calls) > 5:
            raise AssertionError("循环没有停下")
        # 上游忽略 max_date，总是返回同一页
        return _Resp(payload={"data": {"values": [["2026-12-10", 1, 2, 3]]}})

    monkeypatch.setattr(http, "get", fake_get)
    with pytest.raises(APIError, match="max_date"):
        fund_etf_holding_js.fund_gold_etf_holding_js()
    assert calls == ["", "2026-12-09"]


# ---- alternative_news_cctv ----


def test_news_cctv_rejects_dates_before_2016(monkeypatch):
    def fake_get(*args, **kwargs):
        raise AssertionError("不应发出请求")

    monkeypatch.setattr(http, "get", fake_get)
    with pytest.raises(InvalidParameterError, match="20160203"):
        news_cctv.alternative_news_cctv(date="20150105")


def test_news_cctv_warns_on_skipped_article(monkeypatch):
    index_html = (
        '<ul><li><a href="https://tv.cctv.com/full.shtml">完整版</a></li>'
        '<li><a href="https://tv.cctv.com/a1.shtml">a1</a></li>'
        '<li><a href="https://tv.cctv.com/a2.shtml">a2</a></li></ul>'
    )
    article = (
        '<h3>[视频]标题二</h3><div class="cnt_bd">央视网消息（新闻联播）：正文二</div>'
    )

    def fake_get(url, **kwargs):
        if "/day/" in url:
            return _Resp(index_html)
        if url.endswith("a1.shtml"):
            return _Resp("CCTV.com - ERROR", status_code=404)
        return _Resp(article)

    monkeypatch.setattr(http, "get", fake_get)
    with pytest.warns(UserWarning, match="1 篇"):
        df = news_cctv.alternative_news_cctv(date="20211015")
    assert df.columns.tolist() == ["date", "title", "content"]
    assert df.to_dict("records") == [
        {"date": "20211015", "title": "标题二", "content": "正文二"}
    ]


def test_news_cctv_raises_when_every_article_fails(monkeypatch):
    index_html = (
        "<ul><li><a href='https://tv.cctv.com/full.shtml'>完整版</a></li>"
        "<li><a href='https://tv.cctv.com/a1.shtml'>a1</a></li></ul>"
    )

    def fake_get(url, **kwargs):
        return _Resp(index_html if "/day/" in url else "<html>改版</html>")

    monkeypatch.setattr(http, "get", fake_get)
    with pytest.raises(DataParsingError):
        news_cctv.alternative_news_cctv(date="20211015")
