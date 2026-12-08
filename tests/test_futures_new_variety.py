#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/8
Desc: 新上市品种不应让整张表取不到数据（#7523）

2026-11-26 广期所上市氢氧化锂（LI），生意社的现货基差页面多出一行“氢氧化锂”，
品种对照表里没有它，futures_spot_price 因此对 11 月 26 日以后的所有日期返回空表。
全程不联网。
"""

import warnings

import pandas as pd
import pytest

import akshare as ak
from akshare.futures import cons, futures_basis, futures_receipt
from akshare.futures.symbol_var import chinese_to_english, symbol_market

DATE = "20261204"


def _page(*rows):
    """生意社页面的两张表：第一张含日期，第二张是现货与期货价格"""
    head = pd.DataFrame([["", ""], ["", "生意社 100ppi 2026-12-04 现期表"]])
    body = pd.DataFrame(
        [
            ["商品", "现货价格", "代码", "价格", "基差", "代码", "价格", "基差"],
            ["上海期货交易所", *[""] * 7],
            *rows,
        ]
    )
    return [head, body]


COPPER = ["铜", "100303.33", "2612", "100000", "0.30%", "2701", "100500", "-0.20%"]
LITHIUM = ["氢氧化锂", "77000.00", "2706", "74140", "3.71%", "2706", "74140", "3.71%"]
UNKNOWN = ["某个新品种", "1000.00", "2706", "900", "10%", "2706", "900", "10%"]


@pytest.fixture
def fake_page(monkeypatch):
    def install(*rows):
        calls = []

        def fake(url, **kwargs):
            calls.append(url)
            return _page(*rows)

        monkeypatch.setattr(futures_basis, "pandas_read_html_link", fake)
        monkeypatch.setattr(futures_basis.time, "sleep", lambda _: None)
        return calls

    return install


def test_lithium_hydroxide_is_registered():
    assert chinese_to_english("氢氧化锂") == "LI"
    assert {"SI", "LC", "PS", "PT", "PD", "LI"} <= set(
        cons.market_exchange_symbols["gfex"]
    )
    assert symbol_market("LI2706") == "gfex"
    assert "LI" in cons.contract_symbols


def test_spot_price_includes_lithium_hydroxide(fake_page):
    fake_page(COPPER, LITHIUM)
    df = ak.futures_spot_price(date=DATE)
    assert df["symbol"].tolist() == ["CU", "LI"]
    row = df[df["symbol"] == "LI"].iloc[0]
    assert row["spot_price"] == 77000.0
    assert row["dominant_contract"] == "LI2706"
    assert row["dom_basis"] == pytest.approx(-2860.0)
    assert row["date"] == DATE


def test_unregistered_variety_is_skipped_with_a_warning(fake_page):
    """对照表里没有的品种只跳过那一行，其余品种照常返回"""
    calls = fake_page(COPPER, UNKNOWN)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        df = ak.futures_spot_price(date=DATE)
    assert df["symbol"].tolist() == ["CU"]
    messages = [str(w.message) for w in caught]
    assert any("某个新品种" in m and "尚未登记" in m for m in messages)
    # 不是连接问题：只请求一次，也不报“连接失败”
    assert len(calls) == 1
    assert not any("连接失败" in m for m in messages)


def test_parse_error_is_not_retried_as_a_connection_failure(fake_page):
    """页面内容解析出错时直接抛出，而不是重试 5 次后返回空表"""
    calls = fake_page(["铜", "不是数字", "2612", "100000", "", "2701", "100500", ""])
    with pytest.raises(ValueError):
        ak.futures_spot_price(date=DATE)
    assert len(calls) == 1


def test_connection_failure_still_gives_up_after_five_tries(monkeypatch):
    calls = []

    def broken(url, **kwargs):
        calls.append(url)
        raise ConnectionError("boom")

    monkeypatch.setattr(futures_basis, "pandas_read_html_link", broken)
    monkeypatch.setattr(futures_basis.time, "sleep", lambda _: None)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        df = ak.futures_spot_price(date=DATE)
    assert df.empty and len(calls) == 5
    assert any("连接失败" in str(w.message) for w in caught)


class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


def test_gfex_receipt_skips_varieties_without_receipts(monkeypatch):
    """新上市的品种在出现第一张仓单之前不在交易所的表里，不应报 KeyError"""
    data = [
        {"variety": "工业硅小计", "varietyOrder": "si", "wbillQty": 3175, "diff": 332},
        {"variety": "工业硅", "varietyOrder": "si", "wbillQty": 100, "diff": 1},
        {"variety": "碳酸锂小计", "varietyOrder": "lc", "wbillQty": 9183, "diff": 2202},
    ]
    monkeypatch.setattr(
        futures_receipt.http, "post", lambda *a, **k: _Resp({"data": data})
    )
    wanted = ["SI", "LC", "PS", "LI"]
    df = futures_receipt.get_gfex_receipt(date=DATE, vars_list=wanted)
    assert df["var"].tolist() == ["SI", "LC"]
    assert df["receipt"].tolist() == [3175, 9183]
    # 调用方传入的列表（默认是全局的品种列表）不能被就地改掉
    assert wanted == ["SI", "LC", "PS", "LI"]
