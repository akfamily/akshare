#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/28
Desc: stock_market_activity_legu 的离线解析测试

乐咕 market-activity 页面已改为指标卡与内嵌 JSON，不再包含 <table> 和
.metric-activity。本测试使用 2026-12-28 真实页面裁剪出的最小 HTML，不联网。
"""

import pytest

from akshare.stock.valuation import stock_market_legu as module

PAGE_HTML = """
<html>
<body>
<div class="data-view market-activity-page">
  <div class="ma-meta-line">
    <span>更新时间：2026-12-28 15:00:00</span>
    <div id="star-btn"></div>
  </div>
  <div class="ma-kpi-cards">
    <div class="ma-kpi-card">
      <div class="ma-kpi-label">上涨占比</div>
      <div class="ma-kpi-value">36.50%</div>
      <div class="ma-kpi-sub">样本 5225 家</div>
    </div>
    <div class="ma-kpi-card">
      <div class="ma-kpi-label">全A中位数涨幅</div>
      <div class="ma-kpi-value is-down">-0.51%</div>
    </div>
  </div>
  <div class="ma-metric-grid">
    <div class="ma-metric-card"><span class="ma-metric-label">上涨</span><strong class="ma-metric-value is-up">1907</strong></div>
    <div class="ma-metric-card"><span class="ma-metric-label">下跌</span><strong class="ma-metric-value is-down">3140</strong></div>
    <div class="ma-metric-card"><span class="ma-metric-label">平盘</span><strong class="ma-metric-value is-flat">168</strong></div>
    <div class="ma-metric-card"><span class="ma-metric-label">停牌</span><strong class="ma-metric-value is-flat">10</strong></div>
    <div class="ma-metric-card"><span class="ma-metric-label">涨停</span><strong class="ma-metric-value is-up">54</strong></div>
    <div class="ma-metric-card"><span class="ma-metric-label">跌停</span><strong class="ma-metric-value is-down">60</strong></div>
    <div class="ma-metric-card"><span class="ma-metric-label">真实涨停</span><strong class="ma-metric-value is-up">48</strong></div>
    <div class="ma-metric-card"><span class="ma-metric-label">真实跌停</span><strong class="ma-metric-value is-down">32</strong></div>
    <div class="ma-metric-card"><span class="ma-metric-label">ST涨停</span><strong class="ma-metric-value is-up">9</strong></div>
    <div class="ma-metric-card"><span class="ma-metric-label">ST跌停</span><strong class="ma-metric-value is-down">14</strong></div>
  </div>
</div>
</body>
</html>
"""

EXPECTED_ITEMS = [
    "上涨",
    "涨停",
    "真实涨停",
    "st st*涨停",
    "下跌",
    "跌停",
    "真实跌停",
    "st st*跌停",
    "平盘",
    "停牌",
    "活跃度",
    "统计日期",
]

EXPECTED_VALUES = [
    1907.0,
    54.0,
    48.0,
    9.0,
    3140.0,
    60.0,
    32.0,
    14.0,
    168.0,
    10.0,
    "36.50%",
    "2026-12-28 15:00:00",
]


class _FakeResponse:
    def __init__(self, text: str) -> None:
        self.text = text


def test_parses_redesigned_market_activity_page(monkeypatch):
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return _FakeResponse(PAGE_HTML)

    monkeypatch.setattr(module.http, "get", fake_get)

    df = module.stock_market_activity_legu()

    assert list(df.columns) == ["item", "value"]
    assert df["item"].tolist() == EXPECTED_ITEMS
    assert df["value"].tolist() == EXPECTED_VALUES
    assert calls[0][0] == "https://legulegu.com/stockdata/market-activity"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
