from types import SimpleNamespace

import pytest

from akshare.fund import fund_reits as module
from akshare.utils import func

ROWS = [
    {
        "f2": 3.0,
        "f3": float(i % 7),
        "f4": 0.01,
        "f5": 100,
        "f6": 300.0,
        "f12": f"508{i:03d}",
        "f13": 1,
        "f14": f"REIT{i}",
        "f15": 3.1,
        "f16": 2.9,
        "f17": 3.0,
        "f18": 2.99,
    }
    for i in range(103)
]


def _fake_get(url, params=None, **kwargs):
    page = int(params["pn"])
    size = min(int(params["pz"]), 100)
    diff = ROWS[(page - 1) * size : page * size]
    payload = {"data": {"total": len(ROWS), "diff": diff}}
    return SimpleNamespace(json=lambda: payload, raise_for_status=lambda: None)


@pytest.fixture(autouse=True)
def upstream(monkeypatch):
    monkeypatch.setattr(module.http, "get", _fake_get)
    monkeypatch.setattr(
        func.http,
        "request_with_retry",
        lambda method, url, params=None, **kwargs: _fake_get(url, params),
    )
    monkeypatch.setattr(func.time, "sleep", lambda s: None)
    getattr(module, "__reits_code_market_map").cache_clear()


def test_spot_returns_reits_beyond_first_page():
    df = module.fund_reits_spot_em()
    assert len(df) == len(ROWS)
    assert df["序号"].tolist() == list(range(1, len(ROWS) + 1))


def test_code_market_map_covers_reits_beyond_first_page():
    code_map = getattr(module, "__reits_code_market_map")()
    assert code_map["508102"] == 1
