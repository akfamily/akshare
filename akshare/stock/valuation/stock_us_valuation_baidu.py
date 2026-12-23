#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2025/12/24 18:26
Desc: 百度股市通-美股-财务报表-估值数据
https://gushitong.baidu.com/stock/us-NVDA
"""

import pandas as pd

from akshare.utils import http


def stock_us_valuation_baidu(
    symbol: str = "NVDA", indicator: str = "总市值", period: str = "近一年"
) -> pd.DataFrame:
    """
    百度股市通-美股-财务报表-估值数据
    https://gushitong.baidu.com/stock/us-NVDA
    :param symbol: 股票代码
    :type symbol: str
    :param indicator: choice of {"总市值", "市盈率(TTM)", "市盈率(静)", "市净率", "市现率"}
    :type indicator: str
    :param period: choice of {"近一年", "近三年", "全部"}
    :type period: str
    :return: 估值数据
    :rtype: pandas.DataFrame
    """
    params = {
        "openapi": "1",
        "dspName": "iphone",
        "tn": "tangram",
        "client": "app",
        "query": indicator,
        "code": symbol,
        "word": "",
        "resource_id": "51171",
        "market": "us",
        "tag": indicator,
        "chart_select": period,
        "industry_select": "",
        "skip_industry": "1",
        "finClientType": "pc",
    }
    # gushitong.baidu.com/opendata 已 301 跳转到 finance.baidu.com
    url = "https://finance.baidu.com/opendata"
    r = http.get(url, params=params)
    data_json = r.json()
    result_list = data_json.get("Result") or []
    chart_info = []
    if result_list:
        display = result_list[0].get("DisplayData") or {}
        tpl_data = (display.get("resultData") or {}).get("tplData") or {}
        chart_info = (tpl_data.get("result") or {}).get("chartInfo") or []
    if not chart_info or not chart_info[0].get("body"):
        return pd.DataFrame(columns=["date", "value"])
    temp_df = pd.DataFrame(chart_info[0]["body"])
    temp_df.columns = ["date", "value"]
    temp_df["date"] = pd.to_datetime(temp_df["date"]).dt.date
    temp_df["value"] = pd.to_numeric(temp_df["value"])
    return temp_df


if __name__ == "__main__":
    stock_us_valuation_baidu_df = stock_us_valuation_baidu(
        symbol="NVDA", indicator="总市值", period="近一年"
    )
    print(stock_us_valuation_baidu_df)
