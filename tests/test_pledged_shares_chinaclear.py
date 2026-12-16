#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/16
Desc: 中登股票质押比例的离线测试

不联网：构造与中登导出文件同结构的 Excel，检验解析、日期转换与参数校验。
"""

import json
from collections.abc import Callable
from io import BytesIO
from types import SimpleNamespace

import pandas as pd
import pytest
from openpyxl import Workbook

from akshare.exceptions import InvalidParameterError
from akshare.stock.holder import stock_gpzy_chinaclear as module

TITLE = "单一股票质押比例(中国结算每周公布)"
HEADERS = [
    "统计日期",
    "证券代码",
    "证券简称",
    "质押笔数(笔)",
    "无限售股份质押数量(万)",
    "有限售股份质押数量(万)",
    "A股总股本(万)",
    "质押比例（%）",
]
ROWS = [
    ["20261211", "000001", "平安银行", 12, 4493.93, 0.00, 1940591.82, 0.23],
    ["20261211", "600519", "贵州茅台", 23, 186.30, 0.00, 125008.16, 0.15],
]


def _build_export(rows=ROWS) -> bytes:
    """
    构造与中登导出文件相同的版式：第 1 行标题、第 2 行表头、数据从第 2 列开始
    :param rows: 数据行
    :type rows: list
    :return: Excel 文件内容
    :rtype: bytes
    """
    workbook = Workbook()
    sheet = workbook.active
    sheet["A1"] = TITLE
    for column, header in enumerate(HEADERS, start=2):
        sheet.cell(row=2, column=column, value=header)
    for row_index, values in enumerate(rows, start=3):
        for column, value in enumerate(values, start=2):
            sheet.cell(row=row_index, column=column, value=value)
    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def test_parse_export_reads_header_on_second_row():
    df = module._parse_export(_build_export())
    assert df.columns.tolist() == [
        "序号",
        "统计日期",
        "股票代码",
        "股票简称",
        "质押笔数",
        "无限售股份质押数量",
        "有限售股份质押数量",
        "A股总股本",
        "质押比例",
    ]
    assert len(df) == len(ROWS)
    assert df["序号"].tolist() == [1, 2]
    assert df["股票代码"].tolist() == ["000001", "600519"]
    assert df["统计日期"].tolist() == [pd.Timestamp("2026-12-11").date()] * 2
    assert df["质押比例"].tolist() == [0.23, 0.15]
    assert str(df["质押笔数"].dtype) == "float64"


def test_parse_export_keeps_leading_zeros_and_drops_blank_rows():
    rows = ROWS + [[None, None, None, None, None, None, None, None]]
    df = module._parse_export(_build_export(rows))
    assert len(df) == len(ROWS)
    assert "000001" in df["股票代码"].tolist()


def test_parse_export_on_empty_template_returns_no_rows():
    df = module._parse_export(_build_export(rows=[]))
    assert df.empty
    assert df.columns.tolist()[0] == "序号"


def test_to_value_date_converts_to_dotted_format():
    assert module._to_value_date("20261211") == "2026.12.11"
    assert module._to_value_date("20180309") == "2018.03.09"


@pytest.mark.parametrize("date", ["2026-12-11", "2026121", "2026121a", ""])
def test_to_value_date_rejects_bad_format(date):
    with pytest.raises(InvalidParameterError):
        module._to_value_date(date)


def test_to_value_date_rejects_dates_before_first_release():
    with pytest.raises(InvalidParameterError):
        module._to_value_date("20180308")


def _post_returning(found_dates: list) -> Callable:
    """
    构造查询接口的伪响应：只有 found_dates 中的日期返回 0000
    :param found_dates: 有数据的点分日期
    :type found_dates: list
    :return: 伪 http.post
    :rtype: callable
    """

    def fake_post(url, data=None, headers=None, **kwargs):
        query_date = json.loads(data)["queryDate"]
        code = "0000" if query_date in found_dates else "1111"
        return SimpleNamespace(ok=True, json=lambda: {"rtnCode": code})

    return fake_post


def test_interface_returns_rows_for_a_date_with_data(monkeypatch):
    monkeypatch.setattr(module.http, "post", _post_returning(["2026.12.11"]))
    monkeypatch.setattr(
        module.http,
        "get",
        lambda url, params=None, headers=None, **kwargs: SimpleNamespace(
            ok=True, content=_build_export()
        ),
    )
    df = module.stock_gpzy_pledge_ratio_chinaclear(date="20261211")
    assert len(df) == len(ROWS)
    assert df["股票代码"].tolist() == ["000001", "600519"]


def test_interface_rejects_date_without_data(monkeypatch):
    monkeypatch.setattr(module.http, "post", _post_returning(["2026.12.11"]))
    with pytest.raises(InvalidParameterError):
        module.stock_gpzy_pledge_ratio_chinaclear(date="20261210")


def test_interface_without_date_uses_latest_available_day(monkeypatch):
    class _FixedDate:
        @staticmethod
        def today():
            return pd.Timestamp("2026-12-16").date()

    monkeypatch.setattr(module, "date_cls", _FixedDate)
    monkeypatch.setattr(module.http, "post", _post_returning(["2026.12.11"]))
    monkeypatch.setattr(
        module.http,
        "get",
        lambda url, params=None, headers=None, **kwargs: SimpleNamespace(
            ok=True, content=_build_export()
        ),
    )
    df = module.stock_gpzy_pledge_ratio_chinaclear()
    assert len(df) == len(ROWS)
    assert df["统计日期"].tolist() == [pd.Timestamp("2026-12-11").date()] * 2
