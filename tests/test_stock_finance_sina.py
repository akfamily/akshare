"""新浪财务报表的同名科目和更新时间。"""

from types import SimpleNamespace

import pandas as pd

from akshare.stock.issue import stock_finance_sina


def _item(title, field, value):
    return {"item_title": title, "item_field": field, "item_value": value}


def _report(items, published="20261024", timestamp=1792754286):
    return {
        "data": items,
        "data_source": "定期报告",
        "is_audit": "是",
        "publish_date": published,
        "rCurrency": "CNY",
        "rType": "合并期末",
        "update_time": timestamp,
    }


def _mock_reports(monkeypatch, reports):
    data = {
        "report_date": [{"date_value": day} for day in reports],
        "report_list": reports,
    }
    response = SimpleNamespace(json=lambda: {"result": {"data": data}})
    monkeypatch.setattr(stock_finance_sina.http, "get", lambda *a, **kw: response)


def test_report_update_time_in_beijing(monkeypatch):
    # 2021 年年报的更新时间在北京时间凌晨，按 UTC 取值会早一天。
    items = [{"item_title": "货币资金", "item_value": "100"}]
    _mock_reports(
        monkeypatch,
        {
            "20230331": _report(items, "20230425", 1682330705),
            "20211231": _report(items, "20230323", 1648487106),
        },
    )

    result = stock_finance_sina.stock_financial_report_sina()

    assert result["更新日期"].tolist() == ["2023-04-24T18:05:05", "2022-03-29T01:05:06"]


def test_equity_uses_amount_instead_of_section_heading(monkeypatch):
    heading = _item("股东权益", "", "")
    capital = _item("股本", "CAPISTOCK", "19406000000")
    equity = _item("股东权益", "TOTSHAREQUI", "556701000000.000000")
    _mock_reports(
        monkeypatch,
        {
            "20260930": _report([heading, capital, equity]),
            "20260630": _report([capital, _item("股东权益", "TOTSHAREQUI", "0")]),
            "20260331": _report(
                [heading, capital, _item("股东权益", "TOTSHAREQUI", None)]
            ),
        },
    )

    result = stock_finance_sina.stock_financial_report_sina(symbol="sz000001")

    assert result.columns.is_unique
    assert result.columns[:3].tolist() == ["报告日", "股东权益", "股本"]
    assert result["股东权益"].iloc[:2].tolist() == [556701000000, 0]
    assert pd.isna(result["股东权益"].iloc[2])
    assert result["股本"].tolist() == [19406000000] * 3


def test_interest_income_does_not_fall_back_to_a_different_account(monkeypatch):
    # 营业收入和财务费用下都有“利息收入”，两者不能互相填补。
    items = [
        _item("利息收入", "INTEINCO", None),
        _item("利息收入", "INTEINCOOPCOST", "23"),
    ]
    _mock_reports(monkeypatch, {"20260930": _report(items)})

    result = stock_finance_sina.stock_financial_report_sina(indicator="利润表")

    assert result.columns.is_unique
    assert pd.isna(result["利息收入"].iloc[0])
