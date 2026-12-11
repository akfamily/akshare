#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/11 10:30
Desc: 乐咕乐股-股债利差
https://legulegu.com/stockdata/equity-bond-spread
"""

import math

import numpy as np
import pandas as pd

from akshare.stock.valuation.stock_a_indicator import get_token_lg, get_cookie_csrf
from akshare.utils import http


def _rolling_mean_by_months(
    dates: pd.Series, values: pd.Series, months: int = 30
) -> pd.Series:
    """
    按乐咕乐股网页的算法计算近 N 个月的算术平均
    窗口为“当日往前 N 个月的同一天（含）”到当日（含）之间的全部数据，
    不足 N 个月时用已有的数据求平均；结果保留 6 位小数
    :param dates: 升序排列的日期
    :type dates: pandas.Series
    :param values: 与 dates 对应的数值
    :type values: pandas.Series
    :param months: 窗口长度，单位为月
    :type months: int
    :return: 与 dates 对应的均值
    :rtype: pandas.Series
    """
    ts = pd.to_datetime(dates, errors="coerce")
    start = ts - pd.DateOffset(months=months)
    left = np.searchsorted(ts.to_numpy(), start.to_numpy(), side="left")
    numeric = pd.to_numeric(values, errors="coerce").to_numpy(dtype="float64")
    # 逐个窗口用 fsum 求和，避免累计和的浮点误差把恰好落在半值上的结果舍错
    mean = []
    for i, begin in enumerate(left):
        window = numeric[begin : i + 1]
        window = window[~np.isnan(window)]
        if window.size == 0:
            mean.append(np.nan)
        else:
            mean.append(round(math.fsum(window) / window.size, 6))
    return pd.Series(mean, index=dates.index, dtype="float64")


def stock_ebs_lg() -> pd.DataFrame:
    """
    乐咕乐股-股债利差
    https://legulegu.com/stockdata/equity-bond-spread
    :return: 股债利差
    :rtype: pandas.DataFrame
    """
    url = "https://legulegu.com/api/stockdata/equity-bond-spread"
    token = get_token_lg()
    params = {"token": token, "code": "000300.SH"}
    r = http.get(
        url,
        params=params,
        **get_cookie_csrf(url="https://legulegu.com/stockdata/equity-bond-spread"),
    )
    data_json = r.json()
    temp_df = pd.DataFrame(data_json["data"])
    temp_df = temp_df.rename(
        columns={
            "date": "日期",
            "close": "沪深300指数",
            "peSpread": "股债利差",
        },
    )
    temp_df["日期"] = pd.to_datetime(temp_df["日期"], errors="coerce").dt.date
    temp_df["沪深300指数"] = pd.to_numeric(temp_df["沪深300指数"], errors="coerce")
    temp_df["股债利差"] = pd.to_numeric(temp_df["股债利差"], errors="coerce")
    temp_df = temp_df.sort_values("日期", ignore_index=True)
    # 2026 年 12 月起上游不再返回 peSpreadAverage，均线改由网页前端计算，这里按同样的算法得出
    temp_df["股债利差均线"] = _rolling_mean_by_months(
        temp_df["日期"], temp_df["股债利差"], months=30
    )
    temp_df = temp_df[
        [
            "日期",
            "沪深300指数",
            "股债利差",
            "股债利差均线",
        ]
    ]
    return temp_df


if __name__ == "__main__":
    stock_ebs_lg_df = stock_ebs_lg()
    print(stock_ebs_lg_df)
