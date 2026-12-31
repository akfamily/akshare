#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2024/2/21 11:00
Desc: 新浪财经-股票-机构持股
https://vip.stock.finance.sina.com.cn/q/go.php/vComStockHold/kind/jgcg/index.phtml
"""

from io import StringIO

import pandas as pd

from akshare.utils import jsonish
from akshare.utils import http


def stock_institute_hold(symbol: str = "20051") -> pd.DataFrame:
    """
    新浪财经-股票-机构持股一览表
    https://vip.stock.finance.sina.com.cn/q/go.php/vComStockHold/kind/jgcg/index.phtml
    :param symbol: 从 2005 年开始，{"一季报":1, "中报":2 "三季报":3 "年报":4}, e.g., "20191"，其中的 1 表示一季报；"20193"，其中的 3 表示三季报；
    :type symbol: str
    :return: 机构持股一览表
    :rtype: pandas.DataFrame
    """
    url = "https://vip.stock.finance.sina.com.cn/q/go.php/vComStockHold/kind/jgcg/index.phtml"
    params = {
        "p": "1",
        "num": "10000",
        "reportdate": symbol[:-1],
        "quarter": symbol[-1],
    }
    r = http.get(url, params=params)
    temp_df = pd.read_html(StringIO(r.text))[0]
    temp_df["证券代码"] = temp_df["证券代码"].astype(str).str.zfill(6)
    del temp_df["明细"]
    temp_df = temp_df.rename(
        columns={
            "持股比例(%)": "持股比例",
            "持股比例增幅(%)": "持股比例增幅",
            "占流通股比例(%)": "占流通股比例",
            "占流通股比例增幅(%)": "占流通股比例增幅",
        }
    )
    temp_df = temp_df[
        [
            "证券代码",
            "证券简称",
            "机构数",
            "机构数变化",
            "持股比例",
            "持股比例增幅",
            "占流通股比例",
            "占流通股比例增幅",
        ]
    ]
    temp_df["机构数"] = pd.to_numeric(temp_df["机构数"], errors="coerce")
    temp_df["机构数变化"] = pd.to_numeric(temp_df["机构数变化"], errors="coerce")
    temp_df["持股比例"] = pd.to_numeric(temp_df["持股比例"], errors="coerce")
    temp_df["持股比例增幅"] = pd.to_numeric(temp_df["持股比例增幅"], errors="coerce")
    temp_df["占流通股比例"] = pd.to_numeric(temp_df["占流通股比例"], errors="coerce")
    temp_df["占流通股比例增幅"] = pd.to_numeric(
        temp_df["占流通股比例增幅"], errors="coerce"
    )
    return temp_df


def stock_institute_hold_detail(
    symbol: str = "600433", quarter: str = "20201"
) -> pd.DataFrame:
    """
    新浪财经-股票-机构持股详情
    https://vip.stock.finance.sina.com.cn/q/go.php/vComStockHold/kind/jgcg/index.phtml
    :param symbol: 股票代码
    :type symbol: str
    :param quarter: 从 2005 年开始，{"一季报":1, "中报":2 "三季报":3 "年报":4}, e.g., "20191"，其中的 1 表示一季报；"20193"，其中的 3 表示三季报；
    :type quarter: str
    :return: 指定股票和财报时间的机构持股数据
    :rtype: pandas.DataFrame
    """
    url = "https://vip.stock.finance.sina.com.cn/q/api/jsonp.php/var%20details=/ComStockHoldService.getJGCGDetail"
    params = {
        "symbol": symbol,
        "quarter": quarter,
    }
    r = http.get(url, params=params)
    text_data = r.text
    json_data = jsonish.loads(text_data[text_data.find("{") : -2])
    big_df = pd.DataFrame()
    for item in json_data["data"].keys():
        inner_temp_df = pd.DataFrame(json_data["data"][item]).T.iloc[:-1, :]
        inner_temp_df = inner_temp_df.reset_index()
        big_df = pd.concat(objs=[big_df, inner_temp_df], ignore_index=True)
    if not big_df.empty:
        big_df["index"] = big_df["index"].str.split("_", expand=True)[0]
        big_df = big_df.rename(columns={"index": "institute"})
        big_df = big_df.iloc[:, :12]
        big_df = big_df.rename(
            columns={
                "institute": "持股机构类型",
                "orgCode": "持股机构代码",
                "orgName": "持股机构简称",
                "orgFullName": "持股机构全称",
                "stockAmount": "持股数",
                "stockAmountLast": "最新持股数",
                "stockPercent": "持股比例",
                "stockPercentLast": "最新持股比例",
                "currentPercent": "占流通股比例",
                "lastCurrentPercent": "最新占流通股比例",
                "stockPercentBalance": "持股比例增幅",
                "currentPercentBalance": "占流通股比例增幅",
            }
        )
        big_df = big_df[
            [
                "持股机构类型",
                "持股机构代码",
                "持股机构简称",
                "持股机构全称",
                "持股数",
                "最新持股数",
                "持股比例",
                "最新持股比例",
                "占流通股比例",
                "最新占流通股比例",
                "持股比例增幅",
                "占流通股比例增幅",
            ]
        ]
        big_df["持股机构类型"] = big_df["持股机构类型"].str.replace("fund", "基金")
        big_df["持股机构类型"] = big_df["持股机构类型"].str.replace(
            "socialSecurity", "全国社保"
        )
        big_df["持股机构类型"] = big_df["持股机构类型"].str.replace("qfii", "QFII")
        big_df["持股机构类型"] = big_df["持股机构类型"].str.replace("insurance", "保险")

        big_df["持股数"] = pd.to_numeric(big_df["持股数"], errors="coerce")
        big_df["最新持股数"] = pd.to_numeric(big_df["最新持股数"], errors="coerce")
        big_df["持股比例"] = pd.to_numeric(big_df["持股比例"], errors="coerce")
        big_df["最新持股比例"] = pd.to_numeric(big_df["最新持股比例"], errors="coerce")
        big_df["占流通股比例"] = pd.to_numeric(big_df["占流通股比例"], errors="coerce")
        big_df["最新占流通股比例"] = pd.to_numeric(
            big_df["最新占流通股比例"], errors="coerce"
        )
        big_df["持股比例增幅"] = pd.to_numeric(big_df["持股比例增幅"], errors="coerce")
        big_df["占流通股比例增幅"] = pd.to_numeric(
            big_df["占流通股比例增幅"], errors="coerce"
        )
        return big_df
    else:
        return pd.DataFrame()


if __name__ == "__main__":
    stock_institute_hold_df = stock_institute_hold(symbol="20201")
    print(stock_institute_hold_df)

    stock_institute_hold_detail_df = stock_institute_hold_detail(
        symbol="300003", quarter="20201"
    )
    print(stock_institute_hold_detail_df)
