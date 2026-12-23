#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/23
Desc: 上游返回空数据时不再因 pd.concat(空列表) 报错的离线测试

不联网：用 monkeypatch 顶替各模块用到的 http.get，返回空数据的预设响应。
"""

from types import SimpleNamespace

import pandas as pd

from akshare.energy import energy_oil_em
from akshare.fund import fund_em
from akshare.futures import futures_basis
from akshare.futures import futures_inventory_99 as inventory_99
from akshare.stock.finance import stock_yjbb_em as yjbb_module
from akshare.stock.finance import stock_yjyg_em as yjyg_module
from akshare.stock.flow import stock_fund_em
from akshare.stock.flow import stock_hsgt_em as hsgt_module
from akshare.stock.holder import stock_gdhs
from akshare.stock.other import stock_esg_sina


class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


def _lsjz_payload(total_count, rows=None):
    return {
        "Data": {"LSJZList": rows or []},
        "TotalCount": total_count,
    }


def _patch_get(monkeypatch, module, payload):
    monkeypatch.setattr(module.http, "get", lambda url, **kwargs: _Resp(payload))


def test_fund_money_yield_hist_em_empty(monkeypatch):
    _patch_get(monkeypatch, fund_em, _lsjz_payload(0))
    df = fund_em.fund_money_yield_hist_em(symbol="000009")
    assert df.empty
    assert list(df.columns) == [
        "净值日期",
        "每万份收益",
        "7日年化收益率",
        "申购状态",
        "赎回状态",
    ]
    assert df["每万份收益"].dtype == "float64"
    assert df["7日年化收益率"].dtype == "float64"


def test_fund_financial_nav_hist_em_empty(monkeypatch):
    _patch_get(monkeypatch, fund_em, _lsjz_payload(0))
    df = fund_em.fund_financial_nav_hist_em(symbol="000134")
    assert df.empty
    assert list(df.columns) == [
        "净值日期",
        "单位净值",
        "累计净值",
        "日增长率",
        "申购状态",
        "赎回状态",
        "分红送配",
    ]
    assert df["单位净值"].dtype == "float64"
    assert df["日增长率"].dtype == "float64"


def test_fund_graded_nav_hist_em_empty(monkeypatch):
    _patch_get(monkeypatch, fund_em, _lsjz_payload(0))
    df = fund_em.fund_graded_nav_hist_em(symbol="150232")
    assert df.empty
    assert list(df.columns) == [
        "净值日期",
        "单位净值",
        "累计净值",
        "日增长率",
        "申购状态",
        "赎回状态",
    ]
    assert df["单位净值"].dtype == "float64"


def test_stock_yjbb_em_empty(monkeypatch):
    _patch_get(monkeypatch, yjbb_module, {"result": None, "success": False})
    df = yjbb_module.stock_yjbb_em(date="20260331")
    assert df.empty
    assert list(df.columns) == [
        "序号",
        "股票代码",
        "股票简称",
        "每股收益",
        "营业总收入-营业总收入",
        "营业总收入-同比增长",
        "营业总收入-季度环比增长",
        "净利润-净利润",
        "净利润-同比增长",
        "净利润-季度环比增长",
        "每股净资产",
        "净资产收益率",
        "每股经营现金流量",
        "销售毛利率",
        "所处行业",
        "最新公告日期",
    ]


def test_stock_fund_flow_individual_rank_em_empty(monkeypatch):
    _patch_get(monkeypatch, stock_fund_em, {"data": {"total": 0, "diff": None}})
    df = stock_fund_em.stock_fund_flow_individual_rank_em(indicator="今日")
    assert df.empty
    assert len(df.columns) == 15
    assert list(df.columns[:5]) == ["序号", "代码", "名称", "最新价", "今日涨跌幅"]


def test_stock_fund_flow_sector_rank_em_empty(monkeypatch):
    _patch_get(monkeypatch, stock_fund_em, {"data": {"total": 0, "diff": None}})
    df = stock_fund_em.stock_fund_flow_sector_rank_em(indicator="今日")
    assert df.empty
    assert len(df.columns) == 14
    assert list(df.columns[:3]) == ["序号", "名称", "今日涨跌幅"]


def test_stock_hsgt_hist_em_empty(monkeypatch):
    _patch_get(monkeypatch, hsgt_module, {"result": None, "success": False})
    df = hsgt_module.stock_hsgt_hist_em(symbol="北向资金")
    assert df.empty
    assert "日期" in df.columns
    assert "沪深300" in df.columns
    assert len(df.columns) == 13


def test_stock_hsgt_individual_em_empty(monkeypatch):
    _patch_get(monkeypatch, hsgt_module, {"result": None, "success": False})
    hk_df = hsgt_module.stock_hsgt_individual_em(symbol="00700")
    assert hk_df.empty
    assert "持股日期" in hk_df.columns
    assert len(hk_df.columns) == 9
    a_df = hsgt_module.stock_hsgt_individual_em(symbol="002008")
    assert a_df.empty
    assert "今日持股市值变化" in a_df.columns
    assert len(a_df.columns) == 9


def test_stock_esg_zd_sina_empty(monkeypatch):
    _patch_get(
        monkeypatch,
        stock_esg_sina,
        {"result": {"data": {"total": 0, "data": None}}},
    )
    df = stock_esg_sina.stock_esg_zd_sina()
    assert df.empty
    assert list(df.columns) == [
        "股票代码",
        "ESG评分",
        "环境总评",
        "社会责任总评",
        "治理总评",
        "评分日期",
    ]


def test_futures_spot_price_daily_empty(monkeypatch):
    monkeypatch.setattr(
        futures_basis, "futures_spot_price", lambda *args, **kwargs: False
    )
    df = futures_basis.futures_spot_price_daily(
        start_date="20240102", end_date="20240103", symbols="CU"
    )
    assert isinstance(df, pd.DataFrame)
    assert df.empty


def test_inventory_99_symbol_map_empty(monkeypatch):
    html = (
        '<html><body><script id="__NEXT_DATA__">'
        '{"props":{"pageProps":{"data":{"varietyListData":[]}}}}'
        "</script></body></html>"
    )
    monkeypatch.setattr(
        inventory_99.http, "get", lambda url, **kwargs: SimpleNamespace(text=html)
    )
    func = getattr(inventory_99, "__get_99_symbol_map")
    func.cache_clear()
    df = func()
    assert df.empty
    assert list(df.columns) == ["name", "code", "productId"]


def test_energy_oil_detail_empty(monkeypatch):
    _patch_get(monkeypatch, energy_oil_em, {"result": None, "success": False})
    df = energy_oil_em.energy_oil_detail(date="20991231")
    assert df.empty
    assert list(df.columns) == [
        "日期",
        "地区",
        "0号柴油",
        "92号汽油",
        "95号汽油",
        "89号汽油",
        "0号柴油涨跌",
        "92号汽油涨跌",
        "95号汽油涨跌",
        "89号汽油涨跌",
        "0号柴油调整前价格",
        "92号汽油调整前价格",
        "95号汽油调整前价格",
        "89号汽油调整前价格",
    ]


def test_stock_yjkb_em_empty(monkeypatch):
    _patch_get(monkeypatch, yjyg_module, {"result": None, "success": False})
    df = yjyg_module.stock_yjkb_em(date="20991231")
    assert df.empty
    assert len(df.columns) == 16
    assert list(df.columns[:3]) == ["序号", "股票代码", "股票简称"]


def test_stock_yjyg_em_empty(monkeypatch):
    _patch_get(monkeypatch, yjyg_module, {"result": None, "success": False})
    df = yjyg_module.stock_yjyg_em(date="20991231")
    assert df.empty
    assert list(df.columns) == [
        "序号",
        "股票代码",
        "股票简称",
        "预测指标",
        "业绩变动",
        "预测数值",
        "业绩变动幅度",
        "业绩变动原因",
        "预告类型",
        "上年同期值",
        "公告日期",
    ]


def test_stock_yysj_em_empty(monkeypatch):
    _patch_get(monkeypatch, yjyg_module, {"result": None, "success": False})
    df = yjyg_module.stock_yysj_em(symbol="沪深A股", date="20991231")
    assert df.empty
    assert list(df.columns) == [
        "序号",
        "股票代码",
        "股票简称",
        "首次预约时间",
        "一次变更日期",
        "二次变更日期",
        "三次变更日期",
        "实际披露时间",
    ]


def test_stock_zh_a_gdhs_empty(monkeypatch):
    _patch_get(monkeypatch, stock_gdhs, {"result": None, "success": False})
    df = stock_gdhs.stock_zh_a_gdhs(symbol="20991231")
    assert df.empty
    assert len(df.columns) == 16
    assert list(df.columns[:3]) == ["代码", "名称", "最新价"]


def test_stock_zh_a_gdhs_detail_em_empty(monkeypatch):
    _patch_get(monkeypatch, stock_gdhs, {"result": None, "success": False})
    df = stock_gdhs.stock_zh_a_gdhs_detail_em(symbol="999999")
    assert df.empty
    assert len(df.columns) == 15
    assert df.columns[0] == "股东户数统计截止日"
