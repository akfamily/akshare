"""新浪财务报表的更新时间按北京时间展示。"""

from types import SimpleNamespace

from akshare.stock.issue import stock_finance_sina


def test_report_update_time_in_beijing(monkeypatch):
    # 2021 年年报的更新时间在北京时间凌晨，按 UTC 取值会早一天。
    def report(published, timestamp):
        return {
            "data": [{"item_title": "货币资金", "item_value": "100"}],
            "data_source": "定期报告",
            "is_audit": "是",
            "publish_date": published,
            "rCurrency": "CNY",
            "rType": "合并期末",
            "update_time": timestamp,
        }

    data = {
        "report_date": [{"date_value": "20230331"}, {"date_value": "20211231"}],
        "report_list": {
            "20230331": report("20230425", 1682330705),
            "20211231": report("20230323", 1648487106),
        },
    }
    response = SimpleNamespace(json=lambda: {"result": {"data": data}})
    monkeypatch.setattr(stock_finance_sina.http, "get", lambda *a, **kw: response)

    result = stock_finance_sina.stock_financial_report_sina()

    assert result["更新日期"].tolist() == ["2023-04-24T18:05:05", "2022-03-29T01:05:06"]
