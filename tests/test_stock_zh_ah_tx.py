"""腾讯 A+H 股行情和名称共用同一套分页规则。"""

import json
from types import SimpleNamespace

import pandas as pd
import pytest

import akshare as ak
from akshare.exceptions import DataParsingError
from akshare.stock.quote import stock_zh_ah_tx as ah


def _mock_pages(monkeypatch, *pages, total=None):
    requests = []

    def get(url, params, headers):
        page = int(params["reqPage"])
        requests.append(page)
        payload = {
            "page": page - 1,
            "page_count": len(pages),
            "stock_count": sum(map(len, pages)) if total is None else total,
            "page_data": pages[page - 1],
        }
        return SimpleNamespace(
            text="var list_data=" + json.dumps({"data": payload}) + ";"
        )

    monkeypatch.setattr(ah.http, "get", get)
    return requests


@pytest.mark.parametrize("fetch", [ak.stock_zh_ah_spot_tx, ak.stock_zh_ah_name_tx])
def test_ah_pagination_starts_at_one_and_includes_last_page(monkeypatch, fetch):
    # reqPage=0 返回末尾的整页，会与倒数第二页重叠。
    calls = _mock_pages(
        monkeypatch,
        [
            "00123~甲~8~1~0.1~7~9~100~800~7~6~9~5~0",
            "00234~乙~7~0~0~7~7~200~1400~7~7~7~7~0",
        ],
        ["00345~丙~6~-1~-0.1~5~7~300~1800~7~8~9~4~0"],
    )
    before = ah.hk_payload.copy()
    result = fetch()

    assert calls == [1, 2]
    assert ah.hk_payload == before
    assert result["代码"].tolist() == ["00123", "00234", "00345"]
    assert result["名称"].tolist() == ["甲", "乙", "丙"]
    if fetch is ak.stock_zh_ah_name_tx:
        assert result.columns.tolist() == ["代码", "名称"]
    else:
        assert result["最新价"].tolist() == [8, 7, 6]
        assert result["最低"].tolist() == [5, 7, 4]


def test_ah_single_page_is_not_requested_twice(monkeypatch):
    calls = _mock_pages(
        monkeypatch, ["02318~中国平安~65.1~-~0~65~66~100~6510~64~65~66~64~1"]
    )
    result = ak.stock_zh_ah_spot_tx()

    assert calls == [1]
    assert result.shape == (1, 13)
    assert result.at[0, "最新价"] == 65.1
    assert pd.isna(result.at[0, "涨跌幅"])


def test_ah_rejects_repeated_stock_across_pages(monkeypatch):
    row = "02318~中国平安~65.1~0~0~65~66~100~6510~64~65~66~64~1"
    _mock_pages(monkeypatch, [row], [row])
    with pytest.raises(DataParsingError, match="重复"):
        ak.stock_zh_ah_name_tx()


def test_ah_checks_reported_total(monkeypatch):
    _mock_pages(
        monkeypatch,
        ["02318~中国平安~65.1~0~0~65~66~100~6510~64~65~66~64~1"],
        [],
        total=2,
    )
    with pytest.raises(DataParsingError, match="数量"):
        ak.stock_zh_ah_spot_tx()


def test_ah_no_stocks_keeps_columns(monkeypatch):
    _mock_pages(monkeypatch, None, total=0)
    assert ak.stock_zh_ah_spot_tx().shape == (0, 13)
    assert ak.stock_zh_ah_name_tx().columns.tolist() == ["代码", "名称"]
