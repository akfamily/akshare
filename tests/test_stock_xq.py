"""雪球个股行情的时间和发行日期应与接口文档中的北京时间一致。"""

import pandas as pd
import pytest

from akshare.stock.quote import stock_xq


@pytest.mark.parametrize(
    ("field", "item", "timestamp", "expected"),
    [
        ("time", "时间", 1744095600000, "2025-04-08 15:00:00"),
        ("issue_date", "发行日期", 942163200000, "1999-11-10 00:00:00"),
        ("issue_date", "发行日期", None, None),
    ],
)
def test_stock_individual_spot_xq_beijing_time(
    monkeypatch, field, item, timestamp, expected
):
    quote = {"symbol": "SH600000", field: timestamp}
    monkeypatch.setattr(stock_xq, "_get_xq_quote_data", lambda **kwargs: quote)
    result = stock_xq.stock_individual_spot_xq("SH600000").set_index("item")
    value = result.at[item, "value"]
    if expected is None:
        assert pd.isna(value)
    else:
        assert value == expected
