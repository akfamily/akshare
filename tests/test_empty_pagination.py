#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/23
Desc: 上游返回空数据时不再因 pd.concat(空列表) 报错的离线测试

不联网：用 monkeypatch 顶替各模块用到的 http.get，返回空数据的预设响应。
"""

from types import SimpleNamespace

import pandas as pd
import pytest

from akshare.bond import bond_em
from akshare.bond import bond_gb_sina
from akshare.energy import energy_oil_em
from akshare.exceptions import APIError, InvalidParameterError
from akshare.fund import fund_em
from akshare.fund import fund_etf_sse
from akshare.futures import futures_basis
from akshare.futures import futures_inventory_99 as inventory_99
from akshare.macro import macro_china
from akshare.option import option_current_sse
from akshare.option import option_daily_stats_sse_szse
from akshare.option import option_finance_sina
from akshare.stock.finance import stock_finance_hk_em
from akshare.stock.finance import stock_finance_us_em
from akshare.stock.finance import stock_yjbb_em as yjbb_module
from akshare.stock.finance import stock_yjyg_em as yjyg_module
from akshare.stock.flow import stock_dzjy_em
from akshare.stock.flow import stock_fund_em
from akshare.stock.flow import stock_hsgt_em as hsgt_module
from akshare.stock.flow import stock_hsgt_exchange_rate
from akshare.stock.flow import stock_lhb_em
from akshare.stock.flow import stock_margin_sse
from akshare.stock.holder import stock_gdhs
from akshare.stock.holder import stock_gpzy_em
from akshare.stock.issue import stock_info
from akshare.stock.issue import stock_register_em
from akshare.stock.other import stock_esg_sina
from akshare.stock.quote import stock_summary
from akshare.stock.valuation import stock_hk_valuation_baidu
from akshare.stock.valuation import stock_us_valuation_baidu
from akshare.stock.valuation import stock_zh_valuation_baidu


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


def test_futures_spot_price_daily_reversed_dates():
    with pytest.raises(ValueError, match="start_date 不能大于 end_date"):
        futures_basis.futures_spot_price_daily(
            start_date="20240103", end_date="20240102", symbols="CU"
        )


def test_futures_spot_price_daily_all_non_trading(monkeypatch):
    monkeypatch.setattr(
        futures_basis, "futures_spot_price", lambda *args, **kwargs: None
    )
    df = futures_basis.futures_spot_price_daily(
        start_date="20240106", end_date="20240107", symbols="CU"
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


def test_stock_dzjy_mrmx_empty(monkeypatch):
    _patch_get(monkeypatch, stock_dzjy_em, {"result": None, "success": False})
    df = stock_dzjy_em.stock_dzjy_mrmx(
        symbol="A股", start_date="20991231", end_date="20991231"
    )
    assert df.empty
    assert len(df.columns) == 13
    assert df.columns[0] == "序号"


def test_stock_gpzy_pledge_ratio_em_empty(monkeypatch):
    _patch_get(monkeypatch, stock_gpzy_em, {"result": None, "success": False})
    df = stock_gpzy_em.stock_gpzy_pledge_ratio_em(date="20991231")
    assert df.empty
    assert len(df.columns) == 13


def test_macro_china_gdp_empty(monkeypatch):
    _patch_get(monkeypatch, macro_china, {"result": None, "success": False})
    df = macro_china.macro_china_gdp()
    assert df.empty
    assert len(df.columns) == 9
    assert df.columns[0] == "季度"


def test_bond_zh_us_yield_em_empty(monkeypatch):
    _patch_get(monkeypatch, bond_em, {"result": None, "success": False})
    df = bond_em.bond_zh_us_yield_em()
    assert df.empty
    assert len(df.columns) == 13
    assert df.columns[0] == "日期"


def test_stock_register_em_empty(monkeypatch):
    _patch_get(monkeypatch, stock_register_em, {"result": None, "success": False})
    df = stock_register_em.stock_register_all_em()
    assert df.empty
    assert len(df.columns) == 12


def test_stock_lhb_stock_detail_em_empty(monkeypatch):
    _patch_get(monkeypatch, stock_lhb_em, {"result": None, "success": False})
    df = stock_lhb_em.stock_lhb_stock_detail_em(
        symbol="000001", date="20991231", flag="买入"
    )
    assert df.empty
    assert list(df.columns) == [
        "序号",
        "交易营业部名称",
        "买入金额",
        "买入金额-占总成交比例",
        "卖出金额",
        "卖出金额-占总成交比例",
        "净额",
        "类型",
    ]


def test_option_sse_min_sina_empty(monkeypatch):
    _patch_get(monkeypatch, option_finance_sina, {"result": None})
    df = option_finance_sina.option_sse_min_sina(symbol="10003720")
    assert df.empty
    assert list(df.columns) == ["日期", "时间", "价格", "成交", "持仓", "均价"]


def test_option_sse_list_sina_empty(monkeypatch):
    _patch_get(monkeypatch, option_finance_sina, {"result": None})
    df = option_finance_sina.option_sse_list_sina(symbol="50ETF")
    assert df.empty
    assert list(df.columns) == ["到期月份"]


def test_bond_gb_zh_sina_invalid_symbol():
    try:
        bond_gb_sina.bond_gb_zh_sina(symbol="不存在的国债")
    except InvalidParameterError as exc:
        assert "不存在的国债" in str(exc)
    else:
        raise AssertionError("应当抛出 InvalidParameterError")


def test_option_daily_stats_sse_empty(monkeypatch):
    _patch_get(monkeypatch, option_daily_stats_sse_szse, {"result": None})
    df = option_daily_stats_sse_szse.option_daily_stats_sse(date="20991231")
    assert df.empty
    assert len(df.columns) == 12
    assert df.columns[0] == "合约标的代码"


def test_stock_margin_sse_empty(monkeypatch):
    _patch_get(monkeypatch, stock_margin_sse, {"result": None})
    df = stock_margin_sse.stock_margin_sse(start_date="20990101", end_date="20990102")
    assert df.empty
    assert len(df.columns) == 7
    assert df.columns[0] == "信用交易日期"


def test_fund_etf_scale_sse_empty(monkeypatch):
    _patch_get(monkeypatch, fund_etf_sse, {"result": None})
    df = fund_etf_sse.fund_etf_scale_sse(date="20991231")
    assert df.empty
    assert list(df.columns) == [
        "序号",
        "基金代码",
        "基金简称",
        "ETF类型",
        "统计日期",
        "基金份额",
    ]


def test_stock_deal_daily_sse_empty(monkeypatch):
    _patch_get(monkeypatch, stock_summary, {"result": None})
    df = stock_summary.stock_deal_daily_sse(date="20991231")
    assert df.empty
    assert list(df.columns) == [
        "单日情况",
        "股票",
        "主板A",
        "主板B",
        "科创板",
        "股票回购",
    ]


def test_stock_financial_us_report_em_invalid_symbol(monkeypatch):
    _patch_get(monkeypatch, stock_finance_us_em, {"result": None, "success": False})
    try:
        stock_finance_us_em.stock_financial_us_report_em(symbol="ZZZZ")
    except InvalidParameterError as exc:
        assert "ZZZZ" in str(exc)
    else:
        raise AssertionError("应当抛出 InvalidParameterError")


def test_stock_financial_hk_report_em_invalid_symbol(monkeypatch):
    _patch_get(monkeypatch, stock_finance_hk_em, {"result": None, "success": False})
    try:
        stock_finance_hk_em.stock_financial_hk_report_em(symbol="99999")
    except APIError:
        pass
    else:
        raise AssertionError("应当抛出 APIError")


def test_baidu_valuation_empty(monkeypatch):
    _patch_get(monkeypatch, stock_zh_valuation_baidu, {"Result": None})
    df = stock_zh_valuation_baidu.stock_zh_valuation_baidu(symbol="999999")
    assert df.empty
    assert list(df.columns) == ["date", "value"]

    _patch_get(monkeypatch, stock_hk_valuation_baidu, {"Result": None})
    df = stock_hk_valuation_baidu.stock_hk_valuation_baidu(symbol="99999")
    assert df.empty
    assert list(df.columns) == ["date", "value"]

    _patch_get(monkeypatch, stock_us_valuation_baidu, {"Result": None})
    df = stock_us_valuation_baidu.stock_us_valuation_baidu(symbol="ZZZZ")
    assert df.empty
    assert list(df.columns) == ["date", "value"]


def test_stock_info_sh_invalid_symbol():
    for func in (stock_info.stock_info_sh_name_code, stock_info.stock_info_sh_delist):
        try:
            func(symbol="不存在的板块")
        except InvalidParameterError as exc:
            assert "不存在的板块" in str(exc)
        else:
            raise AssertionError(f"{func.__name__} 应当抛出 InvalidParameterError")


def test_stock_info_sh_name_code_empty(monkeypatch):
    _patch_get(monkeypatch, stock_info, {"result": []})
    df = stock_info.stock_info_sh_name_code(symbol="主板A股")
    assert df.empty
    assert list(df.columns) == [
        "证券代码",
        "证券简称",
        "证券全称",
        "公司简称",
        "公司全称",
        "上市日期",
    ]


def test_option_current_day_sse_empty(monkeypatch):
    _patch_get(monkeypatch, option_current_sse, {"result": None})
    df = option_current_sse.option_current_day_sse()
    assert df.empty
    assert len(df.columns) == 11
    assert df.columns[0] == "合约编码"


def test_stock_sgt_exchange_rate_sse_empty(monkeypatch):
    _patch_get(monkeypatch, stock_hsgt_exchange_rate, {"result": None})
    df = stock_hsgt_exchange_rate.stock_sgt_reference_exchange_rate_sse()
    assert df.empty
    assert list(df.columns) == [
        "适用日期",
        "参考汇率买入价",
        "参考汇率卖出价",
        "货币种类",
    ]
    df = stock_hsgt_exchange_rate.stock_sgt_settlement_exchange_rate_sse()
    assert df.empty
    assert list(df.columns) == [
        "适用日期",
        "买入结算汇兑比率",
        "卖出结算汇兑比率",
        "货币种类",
    ]


def test_stock_summary_sse_empty(monkeypatch):
    _patch_get(monkeypatch, stock_summary, {"result": {}})
    df = stock_summary.stock_summary_sse()
    assert df.empty
    assert list(df.columns) == ["项目", "股票", "主板", "科创板"]
