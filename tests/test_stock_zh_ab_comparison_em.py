"""东方财富 AB 股比价的价格和涨跌幅应与各自的股票代码对应。"""

from types import SimpleNamespace

import pandas as pd

from akshare import stock_zh_ab_comparison_em
from akshare.utils import func


def test_ab_quotes_match_codes_and_price_precision(monkeypatch):
    # 沪市 B 股报价保留三位小数，深市 B 股保留两位。
    rows = [
        {
            "f12": "600818",
            "f14": "ST中路",
            "f2": 8.34,
            "f3": -0.36,
            "f201": "900915",
            "f203": "ST中路B",
            "f196": 0.187,
            "f197": 0.54,
            "f199": 6.69,
        },
        {
            "f12": "000020",
            "f14": "深华发Ａ",
            "f2": 10.54,
            "f3": 9.22,
            "f201": "200020",
            "f203": "深华发Ｂ",
            "f196": 1.83,
            "f197": 0.55,
            "f199": 6.78,
        },
        {
            "f12": "600190",
            "f14": "*ST锦港",
            "f2": "-",
            "f3": "-",
            "f201": "900952",
            "f203": "*ST锦港B",
            "f196": "-",
            "f197": "-",
            "f199": 2.82,
        },
    ]

    def get_page(url, params):
        assert params["fltt"] == "2"
        return SimpleNamespace(
            json=lambda: {"data": {"total": len(rows), "diff": rows}}
        )

    monkeypatch.setattr(func, "_get_page", get_page)
    result = stock_zh_ab_comparison_em()
    expected = pd.DataFrame(
        {
            "序号": [1, 2, 3],
            "B股代码": ["200020", "900915", "900952"],
            "B股名称": ["深华发Ｂ", "ST中路B", "*ST锦港B"],
            "最新价B": [1.83, 0.187, None],
            "涨跌幅B": [0.55, 0.54, None],
            "A股代码": ["000020", "600818", "600190"],
            "A股名称": ["深华发Ａ", "ST中路", "*ST锦港"],
            "最新价A": [10.54, 8.34, None],
            "涨跌幅A": [9.22, -0.36, None],
            "比价": [6.78, 6.69, 2.82],
        }
    )
    pd.testing.assert_frame_equal(result, expected)
