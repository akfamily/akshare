#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/5/18 18:22
Desc: 乐咕乐股网-赚钱效应分析
https://www.legulegu.com/stockdata/market-activity
"""

import pandas as pd
from bs4 import BeautifulSoup

from akshare.utils import http
from akshare.utils.cons import headers


def stock_market_activity_legu() -> pd.DataFrame:
    """
    乐咕乐股网-赚钱效应分析
    https://www.legulegu.com/stockdata/market-activity
    :return: 乐咕乐股网-赚钱效应分析
    :rtype: pandas.DataFrame
    """
    url = "https://legulegu.com/stockdata/market-activity"
    r = http.get(url, headers=headers)
    soup = BeautifulSoup(r.text, features="lxml")

    metrics = {
        card.select_one(".ma-metric-label").get_text(strip=True): float(
            card.select_one(".ma-metric-value").get_text(strip=True).replace(",", "")
        )
        for card in soup.select(".ma-metric-card")
    }
    kpis = {
        card.select_one(".ma-kpi-label").get_text(strip=True): card.select_one(
            ".ma-kpi-value"
        ).get_text(strip=True)
        for card in soup.select(".ma-kpi-card")
    }
    meta_text = soup.select_one(".ma-meta-line").get_text(strip=True)

    rows = [
        ("上涨", metrics["上涨"]),
        ("涨停", metrics["涨停"]),
        ("真实涨停", metrics["真实涨停"]),
        ("st st*涨停", metrics["ST涨停"]),
        ("下跌", metrics["下跌"]),
        ("跌停", metrics["跌停"]),
        ("真实跌停", metrics["真实跌停"]),
        ("st st*跌停", metrics["ST跌停"]),
        ("平盘", metrics["平盘"]),
        ("停牌", metrics["停牌"]),
        ("活跃度", kpis["上涨占比"]),
        ("统计日期", meta_text.split("更新时间：", 1)[1].strip()),
    ]
    return pd.DataFrame(rows, columns=["item", "value"])


if __name__ == "__main__":
    stock_market_activity_legu_df = stock_market_activity_legu()
    print(stock_market_activity_legu_df)
