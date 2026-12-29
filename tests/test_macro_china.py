"""消费者信心、满意和预期指数应分别取自各自的字段。"""

from unittest.mock import Mock

import pandas as pd

from akshare.macro import macro_china


def test_consumer_expectations_are_independent_of_satisfaction(monkeypatch):
    row = {
        "TIME": "2026年10月份",
        "CONSUMERS_FAITH_INDEX": 89.8,
        "FAITH_INDEX_SAME": 0.45,
        "FAITH_INDEX_SEQUENTIAL": 0.90,
        "CONSUMERS_ASTIS_INDEX": 88.3,
        "ASTIS_INDEX_SAME": -0.23,
        "ASTIS_INDEX_SEQUENTIAL": 0.91,
        "CONSUMERS_EXPECT_INDEX": "90.8",
        "EXPECT_INDEX_SAME": 1.00,
        "EXPECT_INDEX_SEQUENTIAL": 0.89,
    }
    missing = {**row, "TIME": "2026年09月份", "CONSUMERS_EXPECT_INDEX": None}
    response = Mock()
    response.json.return_value = {"result": {"data": [row, missing]}}
    monkeypatch.setattr(macro_china.http, "get", lambda *a, **kw: response)

    result = macro_china.macro_china_consumer_confidence()

    assert result.at[0, "消费者信心指数-指数值"] == 89.8
    assert result.at[0, "消费者满意指数-指数值"] == 88.3
    assert result.at[0, "消费者预期指数-指数值"] == 90.8
    assert pd.isna(result.at[1, "消费者预期指数-指数值"])
