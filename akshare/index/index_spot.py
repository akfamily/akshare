#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2024/12/26 18:30
Desc: 商品现货价格指数
https://finance.sina.com.cn/futuremarket/spotprice.shtml#titlePos_0
"""

import pandas as pd

from akshare.exceptions import InvalidParameterError
from akshare.utils import http


def index_commodity_price_sina(symbol: str = "波罗的海干散货指数") -> pd.DataFrame:
    """
    新浪财经-商品现货价格指数
    https://finance.sina.com.cn/futuremarket/spotprice.shtml#titlePos_0
    :param symbol: choice of {"波罗的海干散货指数", "钢坯价格指数", "澳大利亚粉矿价格"}
    :type symbol: str
    :return: 商品现货价格指数
    :rtype: pandas.DataFrame
    """
    url = "https://stock.finance.sina.com.cn/futures/api/openapi.php/GoodsIndexService.get_goods_index"
    symbol_url_dict = {
        "波罗的海干散货指数": "BDI",
        "钢坯价格指数": "GP",
        "澳大利亚粉矿价格": "PB",
    }
    if symbol not in symbol_url_dict:
        raise InvalidParameterError(
            f"不支持的 symbol: {symbol}，可选值为: {list(symbol_url_dict)}"
        )
    params = {"symbol": symbol_url_dict[symbol], "table": "0"}
    r = http.get(url, params=params)
    r.encoding = "gbk"
    data_json = r.json()
    rows = ((data_json.get("result") or {}).get("data") or {}).get("data") or []
    if not rows:
        return pd.DataFrame(columns=["日期", "指数", "涨跌额", "涨跌幅"])
    temp_df = pd.DataFrame(rows)
    temp_df = temp_df[["opendate", "price", "zde", "zdf"]]
    temp_df = temp_df.rename(
        columns={"opendate": "日期", "price": "指数", "zde": "涨跌额", "zdf": "涨跌幅"}
    )
    temp_df = temp_df[["日期", "指数", "涨跌额", "涨跌幅"]]
    temp_df["日期"] = pd.to_datetime(
        temp_df["日期"], format="%Y-%m-%d", errors="coerce"
    ).dt.date
    temp_df["指数"] = pd.to_numeric(temp_df["指数"], errors="coerce")
    temp_df["涨跌额"] = pd.to_numeric(temp_df["涨跌额"], errors="coerce")
    temp_df["涨跌幅"] = pd.to_numeric(temp_df["涨跌幅"], errors="coerce")
    temp_df = temp_df.dropna(ignore_index=True)
    return temp_df


if __name__ == "__main__":
    index_commodity_price_sina_df = index_commodity_price_sina(
        symbol="波罗的海干散货指数"
    )
    print(index_commodity_price_sina_df)
