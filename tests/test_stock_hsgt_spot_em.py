"""Offline regression tests for Eastmoney A/H quote pagination."""

from types import SimpleNamespace

import pytest

import akshare as ak
from akshare.exceptions import DataParsingError
from akshare.utils import func


def _quote(code, change):
    return {
        "f12": code,
        "f3": change,
        "f193": "样本",
        **dict.fromkeys(("f2", "f191", "f186", "f187", "f189", "f188"), 1),
    }


def _page(total, *rows):
    return {"data": {"total": total, "diff": list(rows)}}


def _mock_pages(monkeypatch, *responses):
    requests = []

    def get(url, params):
        requests.append((int(params["pn"]), params["fid"]))
        response = responses[len(requests) - 1]
        return SimpleNamespace(json=lambda: response)

    monkeypatch.setattr(func, "_get_page", get)
    monkeypatch.setattr(func.time, "sleep", lambda _: None)
    return requests


def test_ah_fetches_by_code_and_displays_by_change(monkeypatch):
    requests = _mock_pages(
        monkeypatch,
        _page(3, _quote("00003", -10), _quote("00002", 200)),
        _page(3, _quote("00001", 50)),
    )
    result = ak.stock_zh_ah_spot_em()
    assert result["H股代码"].tolist() == ["00002", "00001", "00003"]
    assert result["H股-涨跌幅"].tolist() == [2, 0.5, -0.1]
    assert requests == [(1, "f12"), (2, "f12")]


@pytest.mark.parametrize(
    ("second", "message"),
    [
        (_page(3), "第 2 页"),
        (_page(3, _quote("00002", 10)), "重复"),
        (_page(2, _quote("00001", 10)), "总数"),
        ({"data": None}, "第 2 页"),
        (_page(3, _quote("", 10)), "缺少"),
    ],
)
def test_ah_rejects_incomplete_pagination(monkeypatch, second, message):
    _mock_pages(monkeypatch, _page(3, _quote("00003", 15), _quote("00002", 11)), second)
    with pytest.raises(DataParsingError, match=message):
        ak.stock_zh_ah_spot_em()


@pytest.mark.parametrize("diff", [[], None])
def test_ah_returns_a_shaped_empty_frame_for_explicit_zero_total(monkeypatch, diff):
    requests = _mock_pages(monkeypatch, {"data": {"total": 0, "diff": diff}})
    result = ak.stock_zh_ah_spot_em()
    assert result.empty
    assert result.columns.tolist() == [
        "序号",
        "名称",
        "H股代码",
        "最新价-HKD",
        "H股-涨跌幅",
        "A股代码",
        "最新价-RMB",
        "A股-涨跌幅",
        "比价",
        "溢价",
    ]
    assert requests == [(1, "f12")]


def test_ah_rejects_empty_first_page_with_remaining_rows(monkeypatch):
    _mock_pages(monkeypatch, _page(3))
    with pytest.raises(DataParsingError, match="第 1 页"):
        ak.stock_zh_ah_spot_em()


def test_ah_rejects_short_nonempty_last_page(monkeypatch):
    _mock_pages(
        monkeypatch,
        _page(4, _quote("00004", 15), _quote("00003", 11)),
        _page(4, _quote("00002", 10)),
    )
    with pytest.raises(DataParsingError, match="预计 4 条，实际收到 3 条"):
        ak.stock_zh_ah_spot_em()


def test_ah_sequence_starts_at_one(monkeypatch):
    """序号从 1 开始：fetch_paginated_data 已经给出序号，接口里不应再加 1"""
    _mock_pages(
        monkeypatch,
        _page(3, _quote("00003", -10), _quote("00002", 200)),
        _page(3, _quote("00001", 50)),
    )
    assert ak.stock_zh_ah_spot_em()["序号"].tolist() == [1, 2, 3]
