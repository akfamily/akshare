"""同一条快讯在不同时区运行时应显示相同的北京时间。"""

from types import SimpleNamespace

import pytest

from akshare.stock.research import stock_info


@pytest.mark.parametrize("source", ["futu", "ths"])
def test_global_news_publication_time(monkeypatch, source):
    # 北京时间跨年的前后一秒，UTC 下仍是同一天。
    timestamps = [1735660800, 1735660799]
    if source == "futu":
        rows = [
            {"title": "快讯", "content": "正文", "time": t, "detailUrl": "链接"}
            for t in timestamps
        ]
        payload = {"data": {"data": {"news": rows}}}
        fetch = stock_info.stock_news_global_futu
    else:
        rows = [
            {"title": "快讯", "digest": "正文", "rtime": str(t), "url": "链接"}
            for t in timestamps
        ]
        payload = {"data": {"list": rows}}
        fetch = stock_info.stock_news_global_ths

    response = SimpleNamespace(json=lambda: payload)
    monkeypatch.setattr(stock_info.http, "get", lambda *args, **kwargs: response)

    result = fetch()

    assert list(result.columns) == ["标题", "内容", "发布时间", "链接"]
    assert result["发布时间"].tolist() == [
        "2025-01-01 00:00:00",
        "2024-12-31 23:59:59",
    ]
