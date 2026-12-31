#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2025/6/16 18:03
Desc: 东方财富网-数据中心-特色数据-高管持股
https://data.eastmoney.com/executive/gdzjc.html
"""

import pandas as pd

from akshare.utils import http
from akshare.utils.tqdm import get_tqdm


def stock_ggcg_em(symbol: str = "全部") -> pd.DataFrame:
    """
    东方财富网-数据中心-特色数据-高管持股
    https://data.eastmoney.com/executive/gdzjc.html
    :param symbol: choice of {"全部", "股东增持", "股东减持"}
    :type symbol: str
    :return: 高管持股
    :rtype: pandas.DataFrame
    """
    symbol_map = {
        "全部": "",
        "股东增持": '(DIRECTION="增持")',
        "股东减持": '(DIRECTION="减持")',
    }
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "END_DATE,SECURITY_CODE,EITIME",
        "sortTypes": "-1,-1,-1",
        "pageSize": "500",
        "pageNumber": "1",
        "reportName": "RPT_SHARE_HOLDER_INCREASE",
        "quoteColumns": "f2~01~SECURITY_CODE~NEWEST_PRICE,f3~01~SECURITY_CODE~CHANGE_RATE_QUOTES",
        "quoteType": "0",
        "columns": "ALL",
        "source": "WEB",
        "client": "WEB",
        "filter": symbol_map[symbol],
    }
    r = http.get(url, params=params)
    data_json = r.json()
    total_page = (data_json.get("result") or {}).get("pages") or 0
    big_df = pd.DataFrame()
    tqdm = get_tqdm()
    for page in tqdm(range(1, total_page + 1), leave=False):
        params.update(
            {
                "pageNumber": page,
            }
        )
        r = http.get(url, params=params)
        data_json = r.json()
        temp_df = pd.DataFrame((data_json.get("result") or {}).get("data") or [])
        big_df = pd.concat(objs=[big_df, temp_df], ignore_index=True)

    big_df = big_df.rename(
        columns={
            "CHANGE_NUM": "持股变动信息-变动数量",
            "NOTICE_DATE": "公告日",
            "SECURITY_CODE": "代码",
            "HOLDER_NAME": "股东名称",
            "AFTER_CHANGE_RATE": "持股变动信息-占总股本比例",
            "END_DATE": "变动截止日",
            "AFTER_HOLDER_NUM": "变动后持股情况-持股总数",
            "HOLD_RATIO": "变动后持股情况-占总股本比例",
            "FREE_SHARES_RATIO": "变动后持股情况-占流通股比例",
            "FREE_SHARES": "变动后持股情况-持流通股数",
            "SECURITY_NAME_ABBR": "名称",
            "DIRECTION": "持股变动信息-增减",
            "CHANGE_FREE_RATIO": "持股变动信息-占流通股比例",
            "START_DATE": "变动开始日",
            "NEWEST_PRICE": "最新价",
            "CHANGE_RATE_QUOTES": "涨跌幅",
        }
    )
    big_df = big_df[
        [
            "持股变动信息-变动数量",
            "公告日",
            "代码",
            "股东名称",
            "持股变动信息-占总股本比例",
            "变动截止日",
            "变动后持股情况-持股总数",
            "变动后持股情况-占总股本比例",
            "变动后持股情况-占流通股比例",
            "变动后持股情况-持流通股数",
            "名称",
            "持股变动信息-增减",
            "持股变动信息-占流通股比例",
            "变动开始日",
            "最新价",
            "涨跌幅",
        ]
    ]
    if big_df.empty:
        return pd.DataFrame(
            columns=[
                "代码",
                "名称",
                "最新价",
                "涨跌幅",
                "股东名称",
                "持股变动信息-增减",
                "持股变动信息-变动数量",
                "持股变动信息-占总股本比例",
                "持股变动信息-占流通股比例",
                "变动后持股情况-持股总数",
                "变动后持股情况-占总股本比例",
                "变动后持股情况-持流通股数",
                "变动后持股情况-占流通股比例",
                "变动开始日",
                "变动截止日",
                "公告日",
            ]
        )
    big_df = big_df[
        [
            "代码",
            "名称",
            "最新价",
            "涨跌幅",
            "股东名称",
            "持股变动信息-增减",
            "持股变动信息-变动数量",
            "持股变动信息-占总股本比例",
            "持股变动信息-占流通股比例",
            "变动后持股情况-持股总数",
            "变动后持股情况-占总股本比例",
            "变动后持股情况-持流通股数",
            "变动后持股情况-占流通股比例",
            "变动开始日",
            "变动截止日",
            "公告日",
        ]
    ]

    big_df["最新价"] = pd.to_numeric(big_df["最新价"], errors="coerce")
    big_df["涨跌幅"] = pd.to_numeric(big_df["涨跌幅"], errors="coerce")
    big_df["持股变动信息-变动数量"] = pd.to_numeric(big_df["持股变动信息-变动数量"])
    big_df["持股变动信息-占总股本比例"] = pd.to_numeric(
        big_df["持股变动信息-占总股本比例"]
    )
    big_df["持股变动信息-占流通股比例"] = pd.to_numeric(
        big_df["持股变动信息-占流通股比例"]
    )
    big_df["变动后持股情况-持股总数"] = pd.to_numeric(big_df["变动后持股情况-持股总数"])
    big_df["变动后持股情况-占总股本比例"] = pd.to_numeric(
        big_df["变动后持股情况-占总股本比例"]
    )
    big_df["变动后持股情况-持流通股数"] = pd.to_numeric(
        big_df["变动后持股情况-持流通股数"]
    )
    big_df["变动后持股情况-占流通股比例"] = pd.to_numeric(
        big_df["变动后持股情况-占流通股比例"]
    )
    big_df["变动开始日"] = pd.to_datetime(big_df["变动开始日"]).dt.date
    big_df["变动截止日"] = pd.to_datetime(big_df["变动截止日"]).dt.date
    big_df["公告日"] = pd.to_datetime(big_df["公告日"]).dt.date
    return big_df


if __name__ == "__main__":
    stock_ggcg_em_df = stock_ggcg_em(symbol="股东增持")
    print(stock_ggcg_em_df)
