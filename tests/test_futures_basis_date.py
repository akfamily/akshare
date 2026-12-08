import pandas as pd
import pytest

import akshare as ak
from akshare.futures import futures_basis


def _page(date):
    return [
        pd.DataFrame([["", ""], ["", f"生意社 100ppi {date} 现期表"]]),
        pd.DataFrame(
            [["铜", "100303.33", "2612", "100000", "", "2701", "100500", ""]]
        ),
    ]


def test_stale_spot_basis_pages_stop_after_five_attempts(monkeypatch):
    calls = []

    def stale_page(url, **kwargs):
        calls.append(url)
        return _page("2026-12-03")

    def bounded_sleep(_):
        # Fail the old implementation quickly instead of leaving the test hanging.
        assert len(calls) < 6, "stale data caused more than five attempts"

    monkeypatch.setattr(futures_basis, "pandas_read_html_link", stale_page)
    monkeypatch.setattr(futures_basis.time, "sleep", bounded_sleep)
    with pytest.warns(UserWarning, match="数据日期不匹配"):
        result = ak.futures_spot_price("20261204", "CU")
    assert result.empty
    assert len(calls) == 5


def test_spot_basis_uses_homepage_only_if_its_date_matches(monkeypatch):
    calls = []

    def page(url, **kwargs):
        calls.append(url)
        return _page("2026-12-03" if "day-" in url else "2026-12-04")

    monkeypatch.setattr(futures_basis, "pandas_read_html_link", page)
    monkeypatch.setattr(futures_basis.time, "sleep", lambda _: None)
    result = ak.futures_spot_price("20261204", "CU")
    assert result["symbol"].tolist() == ["CU"]
    assert result["date"].tolist() == ["20261204"]
    assert len(calls) == 2


def test_spot_basis_connection_failures_also_stop_after_five_attempts(monkeypatch):
    calls = []

    def broken_connection(url, **kwargs):
        calls.append(url)
        raise OSError("simulated connection failure")

    monkeypatch.setattr(futures_basis, "pandas_read_html_link", broken_connection)
    with pytest.warns(UserWarning, match="连接失败") as warnings:
        result = ak.futures_spot_price("20261204", "CU")
    assert result.empty
    assert len(calls) == 5
    assert not any("数据日期不匹配" in str(w.message) for w in warnings)
