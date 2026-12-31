"""东方财富限售股解禁汇总应按市场取完指定日期范围内的数据。"""

from datetime import date
from types import SimpleNamespace

import pytest

from akshare import stock_restricted_release_summary_em
from akshare.exceptions import DataParsingError
from akshare.stock.issue import stock_restricted_em as restricted


def _row(day):
    return {
        "FREE_DATE": f"2026-10-{day:02d} 00:00:00",
        "LIFT_ORG_NUM": 4,
        "PLAN_LIFT_NUM": 12451.1,
        "LIFT_NUM": 7978.1,
        "MARKET_CAP": 25,
        "INDEX_PRICE": 3036.6573,
        "CHANGE_RATE": 1.5,
    }


def _mock_results(monkeypatch, *results):
    calls = []

    def get(url, params):
        calls.append(params.copy())
        result = results[int(params["pageNumber"]) - 1]
        return SimpleNamespace(json=lambda: {"result": result})

    monkeypatch.setattr(restricted.http, "get", get)
    return calls


@pytest.mark.parametrize(
    ("market", "code"), [("创业板", "399006"), ("深市A股", "399001")]
)
def test_summary_market_filter(monkeypatch, market, code):
    calls = _mock_results(monkeypatch, {"pages": 1, "data": [_row(8)]})
    stock_restricted_release_summary_em(symbol=market)
    assert len(calls) == 1
    assert f'(INDEX_CODE="{code}")' in calls[0]["filter"]


def test_summary_reads_each_page_once(monkeypatch):
    calls = _mock_results(
        monkeypatch,
        {"pages": 2, "count": 3, "data": [_row(8), _row(9)]},
        {"pages": 2, "count": 3, "data": [_row(12)]},
    )
    result = stock_restricted_release_summary_em(symbol="创业板")
    assert [int(c["pageNumber"]) for c in calls] == [1, 2]
    assert calls[0]["filter"] == calls[1]["filter"]
    assert result["序号"].tolist() == [1, 2, 3]
    assert result["解禁时间"].tolist() == [date(2026, 10, d) for d in (8, 9, 12)]
    assert result.at[2, "实际解禁数量"] == pytest.approx(79781000)
    assert result.at[2, "实际解禁市值"] == 250000


def test_summary_empty_first_page(monkeypatch):
    _mock_results(monkeypatch, None)
    assert stock_restricted_release_summary_em().shape == (0, 8)


def test_summary_missing_second_page(monkeypatch):
    _mock_results(monkeypatch, {"pages": 2, "count": 2, "data": [_row(8)]}, None)
    with pytest.raises(DataParsingError, match="第 2 页"):
        stock_restricted_release_summary_em()


def test_summary_short_last_page(monkeypatch):
    _mock_results(
        monkeypatch,
        {"pages": 2, "count": 4, "data": [_row(8), _row(9)]},
        {"pages": 2, "count": 4, "data": [_row(12)]},
    )
    with pytest.raises(DataParsingError, match="总数"):
        stock_restricted_release_summary_em()
