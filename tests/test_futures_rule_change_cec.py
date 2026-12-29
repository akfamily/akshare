#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/29
Desc: futures_rule_change_cec 的单位换算与筛选测试

本测试全程不联网：用 monkeypatch 顶替 http.get_buffer，样本行取自数据源文件。
"""

import datetime
import io

import pytest

from akshare.exceptions import DataParsingError
from akshare.futures.futures_rule_change_cec import futures_rule_change_cec
from akshare.utils import http

SAMPLE = """trade_date,previous_date,exchange,product,contract,field,old,old_unit,new,new_unit
2026-12-17,2026-12-16,DCE,PG,PG2702,margin_spec_short,0.11,ratio,0.14,ratio
2026-12-01,2026-11-27,SHFE,HC,HC2702,fee_close,0.00002,ratio,0.0001,ratio
2026-10-28,2026-10-27,DCE,LH,LH2701,trade_limit,1000,lots,500,lots
2026-10-27,2026-10-26,CZCE,MA,MA701,fee_open,2,CNY_per_lot,0.0001,ratio
"""

MISSING_COLUMN = """trade_date,previous_date,exchange,product,contract,field,old,old_unit,new
2026-12-17,2026-12-16,DCE,PG,PG2702,margin_spec_short,0.11,ratio,0.14
"""

UNKNOWN_FIELD_AND_UNIT = """trade_date,previous_date,exchange,product,contract,field,old,old_unit,new,new_unit
2026-12-17,2026-12-16,DCE,PG,PG2702,position_limit,100,foo,200,foo
"""


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(
        http, "get_buffer", lambda url, **kwargs: io.BytesIO(SAMPLE.encode("utf-8"))
    )


def test_units_are_converted_by_parameter():
    df = futures_rule_change_cec()
    assert df["参数"].tolist() == [
        "投机保证金-空头",
        "平仓手续费",
        "日内开仓限额",
        "开仓手续费",
    ]
    assert df["变更前"].tolist() == [11, 0.2, 1000, 2]
    assert df["变更后"].tolist() == [14, 1, 500, 1]
    assert df["变更前单位"].tolist() == ["%", "万分之", "手", "元/手"]
    assert df["变更后单位"].tolist() == ["%", "万分之", "手", "万分之"]
    assert df["交易日期"].iloc[0] == datetime.date(2026, 12, 17)
    assert df["变更前"].dtype == df["变更后"].dtype == "float64"


def test_symbol_is_case_insensitive():
    df = futures_rule_change_cec(symbol="pg")
    assert df["合约代码"].tolist() == ["PG2702"]


def test_unknown_symbol_returns_empty_table_with_columns():
    df = futures_rule_change_cec(symbol="ZZZ")
    assert df.empty
    assert df.columns.tolist() == futures_rule_change_cec().columns.tolist()


def test_missing_required_column_raises_data_parsing_error(monkeypatch):
    monkeypatch.setattr(
        http,
        "get_buffer",
        lambda *args, **kwargs: io.BytesIO(MISSING_COLUMN.encode("utf-8")),
    )
    with pytest.raises(DataParsingError, match="new_unit"):
        futures_rule_change_cec()


def test_unknown_field_and_unit_are_preserved(monkeypatch):
    monkeypatch.setattr(
        http,
        "get_buffer",
        lambda *args, **kwargs: io.BytesIO(UNKNOWN_FIELD_AND_UNIT.encode("utf-8")),
    )
    with pytest.warns(UserWarning, match="未映射"):
        df = futures_rule_change_cec()
    assert df["参数"].tolist() == ["position_limit"]
    assert df["变更前单位"].tolist() == ["foo"]
    assert df["变更后单位"].tolist() == ["foo"]
    assert df["变更前"].tolist() == [100.0]
    assert df["变更后"].tolist() == [200.0]
