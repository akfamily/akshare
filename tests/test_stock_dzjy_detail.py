#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/4
Desc: stock_dzjy_detail_em 的离线测试

不联网：用 monkeypatch 顶替 http.get，按 pageNumber 返回两条结果。
"""

import datetime

import pandas as pd
import pytest

from akshare.exceptions import InvalidParameterError
from akshare.stock.flow import stock_dzjy_em

ROW = {
    "TRADE_DATE": "2026-11-27 00:00:00",
    "SECURITY_CODE": "601318",
    "SECURITY_NAME_ABBR": "中国平安",
    "CHANGE_RATE": 0.7878,
    "CLOSE_PRICE": 55.01,
    "DEAL_PRICE": 54.58,
    "PREMIUM_RATIO": -0.007816760589,
    "DEAL_VOLUME": 120000,
    "DEAL_AMT": 6549600,
    "TURNOVER_RATE": 0.00111689739,
    "BUYER_NAME": "中国银河证券股份有限公司佛山顺德大良证券营业部",
    "SELLER_NAME": "国投证券股份有限公司深圳宝安海秀路证券营业部",
}
OLD_ROW = {
    **ROW,
    "TRADE_DATE": "2008-03-04 00:00:00",
    "CHANGE_RATE": -4.2933,
    "CLOSE_PRICE": 67.1,
    "DEAL_PRICE": 67.8,
    "PREMIUM_RATIO": 0.01043219076,
    "DEAL_VOLUME": 3491500,
    "DEAL_AMT": 236725200,
    "TURNOVER_RATE": 0.08984766444,
}


class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


def _page(rows, page, pages):
    return _Resp(
        {
            "success": True,
            "result": {
                "data": rows,
                "count": len(rows),
                "pages": pages,
                "pageNumber": page,
            },
        }
    )


def test_merges_pages_and_sorts_by_date(monkeypatch):
    pages = {1: [ROW], 2: [OLD_ROW]}

    def fake_get(url, params=None, **kwargs):
        assert params["reportName"] == "RPT_DATA_BLOCKTRADE"
        assert params["filter"] == '(SECURITY_CODE="601318")'
        return _page(pages[int(params["pageNumber"])], params["pageNumber"], 2)

    monkeypatch.setattr(stock_dzjy_em.http, "get", fake_get)
    df = stock_dzjy_detail_em_call()
    assert len(df) == 2
    assert df["序号"].tolist() == [1, 2]
    assert df["交易日期"].tolist() == [
        datetime.date(2008, 3, 4),
        datetime.date(2026, 11, 27),
    ]
    assert list(df.columns) == [
        "序号",
        "交易日期",
        "证券代码",
        "证券简称",
        "涨跌幅",
        "收盘价",
        "成交价",
        "折溢率",
        "成交量",
        "成交额",
        "成交额/流通市值",
        "买方营业部",
        "卖方营业部",
    ]
    numeric = df.drop(
        columns=["序号", "交易日期", "证券代码", "证券简称", "买方营业部", "卖方营业部"]
    )
    assert all(dtype == "float64" for dtype in numeric.dtypes)


def stock_dzjy_detail_em_call(symbol="601318"):
    return stock_dzjy_em.stock_dzjy_detail_em(symbol=symbol)


def test_identical_deals_are_kept(monkeypatch):
    """同一交易日的多笔成交各占一行，即使买卖营业部、价格、数量完全相同"""
    monkeypatch.setattr(
        stock_dzjy_em.http,
        "get",
        lambda url, params=None, **kwargs: _page([ROW, dict(ROW)], 1, 1),
    )
    df = stock_dzjy_detail_em_call()
    assert len(df) == 2
    assert df["序号"].tolist() == [1, 2]


@pytest.mark.parametrize("payload", [{"result": None}, {"result": {"data": []}}])
def test_no_record_raises_clear_error(monkeypatch, payload):
    monkeypatch.setattr(
        stock_dzjy_em.http,
        "get",
        lambda url, params=None, **kwargs: _Resp({"success": False, **payload}),
    )
    with pytest.raises(InvalidParameterError, match="大宗交易记录"):
        stock_dzjy_detail_em_call(symbol="920000")


def test_b_share_has_no_turnover_rate(monkeypatch):
    row = {**ROW, "SECURITY_CODE": "900901", "TURNOVER_RATE": None}
    monkeypatch.setattr(
        stock_dzjy_em.http,
        "get",
        lambda url, params=None, **kwargs: _page([row], 1, 1),
    )
    df = stock_dzjy_detail_em_call(symbol="900901")
    assert pd.isna(df["成交额/流通市值"].iloc[0])
