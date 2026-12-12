#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/12 15:00
Desc: 腾讯-股票-实时行情-成交明细
成交明细-每个交易日 16:00 提供当日数据
港股报价延时 15 分钟
"""

import ast
import warnings

import pandas as pd

from akshare.exceptions import DataParsingError
from akshare.utils import http


def stock_zh_a_tick_tx(symbol: str = "sz000001") -> pd.DataFrame:
    """
    腾讯财经-历史分笔数据
    https://gu.qq.com/sz300494/gp/detail
    :param symbol: 股票代码
    :type symbol: str
    :return: 历史分笔数据
    :rtype: pandas.DataFrame
    """
    url = "http://stock.gtimg.cn/data/index.php"
    frames = []
    page = 0
    warnings.warn("正在下载数据，请稍等", stacklevel=2)
    while True:
        params = {
            "appn": "detail",
            "action": "data",
            "c": symbol,
            "p": page,
        }
        r = http.get(url, params=params)
        r.raise_for_status()
        text_data = r.text.strip()
        # 翻过最后一页时上游返回空文本；只有这种情况算取完，其他异常照常抛出，
        # 不把中途失败当成数据结束、返回残缺的明细
        if not text_data:
            break
        try:
            payload = ast.literal_eval(text_data[text_data.find("[") :].rstrip(";"))
            records = payload[1]
        except (ValueError, SyntaxError, IndexError, TypeError) as exc:
            raise DataParsingError(
                f"无法解析腾讯分笔数据第 {page} 页：{text_data[:100]!r}"
            ) from exc
        if not records:
            break
        frames.append(pd.Series(records.split("|")).str.split("/", expand=True))
        page += 1
    big_df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    if not big_df.empty:
        big_df = big_df.iloc[:, 1:].copy()
        big_df.columns = [
            "成交时间",
            "成交价格",
            "价格变动",
            "成交量",
            "成交金额",
            "性质",
        ]
        big_df = big_df.reset_index(drop=True)
        property_map = {
            "S": "卖盘",
            "B": "买盘",
            "M": "中性盘",
        }
        big_df["性质"] = big_df["性质"].map(property_map)
        big_df = big_df.astype(
            {
                "成交时间": str,
                "成交价格": float,
                "价格变动": float,
                "成交量": int,
                "成交金额": int,
                "性质": str,
            }
        )
    return big_df


if __name__ == "__main__":
    stock_zh_a_tick_tx_df = stock_zh_a_tick_tx(symbol="sz000001")
    print(stock_zh_a_tick_tx_df)
