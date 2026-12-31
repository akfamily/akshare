#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2025/7/16 17:40
Desc: 中国期货各合约展期收益率
日线数据从 daily_bar 函数获取，需要在收盘后运行
"""

import datetime
import re
import warnings

import math
import pandas as pd

from akshare.utils.http import DceBlockedError
from akshare.futures import cons
from akshare.futures.futures_daily_bar import futures_daily
from akshare.futures.symbol_var import symbol_market, symbol_varieties

calendar = cons.get_calendar()


def _futures_roll_yield(date=None, symbol="BB", symbol1=None, symbol2=None, df=None):
    """
    指定交易日指定品种（主力和次主力）或任意两个合约的展期收益率，供库内使用
    http://www.shfe.com.cn/reports/tradedata/dailyandweeklydata/
    :param date: 交易日，如 20261113；默认为空，取当天
    :type date: str
    :param symbol: 品种代码，如 RB、AL
    :type symbol: str
    :param symbol1: 合约 1，如 rb2701；与 symbol2 同时指定时计算这两个合约的展期收益率
    :type symbol1: str
    :param symbol2: 合约 2，如 rb2705
    :type symbol2: str
    :param df: 已取得的日行情数据；有 date 列时仅使用指定交易日，无 date 列时视为当日行情；默认为空，由接口自行获取
    :type df: pandas.DataFrame
    :return: 展期收益率、近月合约、远月合约；非交易日或合约不足两个时返回 None，收盘价为 0 时返回 False
    :rtype: tuple
    """
    # date = "20100104"
    date = cons.convert_date(date) if date is not None else datetime.date.today()
    if date.strftime("%Y%m%d") not in calendar:
        warnings.warn("%s非交易日" % date.strftime("%Y%m%d"))
        return None
    if symbol1:
        symbol = symbol_varieties(symbol1)
    if not isinstance(df, pd.DataFrame):
        market = symbol_market(symbol)
        df = futures_daily(start_date=date, end_date=date, market=market)
    elif "date" in df.columns:
        # 复用多日行情时，先限定交易日，避免用其他日期的持仓量选合约或取错收盘价。
        days = pd.to_datetime(df["date"].astype(str), format="mixed", errors="coerce")
        df = df[days.dt.date == pd.Timestamp(date).date()]
    if df.empty:
        return None
    if symbol:
        df = df[
            ~df["symbol"].str.contains("efp")
        ]  # 20200304 由于交易所获取的数据中会有比如 "CUefp"，所以在这里过滤
        df = df[df["variety"] == symbol].sort_values(
            by=["open_interest"], ascending=False
        )
        # df["close"] = df["close"].astype("float")
        df["close"] = pd.to_numeric(df["close"])
        if len(df["close"]) < 2:
            return None
        if not (symbol1 and symbol2):
            symbol1 = df["symbol"].tolist()[0]
            symbol2 = df["symbol"].tolist()[1]

    if not {symbol1, symbol2}.issubset(df["symbol"]):
        return None

    close1 = df["close"][df["symbol"] == symbol1].tolist()[0]
    close2 = df["close"][df["symbol"] == symbol2].tolist()[0]

    a = re.sub(r"\D", "", symbol1)
    a_1 = int(a[:-2])
    a_2 = int(a[-2:])
    b = re.sub(r"\D", "", symbol2)
    b_1 = int(b[:-2])
    b_2 = int(b[-2:])
    c = (a_1 - b_1) * 12 + (a_2 - b_2)
    if close1 == 0 or close2 == 0:
        return False
    if c > 0:
        return math.log(close2 / close1) / c * 12, symbol2, symbol1
    else:
        return math.log(close2 / close1) / c * 12, symbol1, symbol2


def futures_roll_yield(
    date: str = None,
    symbol: str = "BB",
    symbol1: str = None,
    symbol2: str = None,
    df: pd.DataFrame = None,
) -> pd.DataFrame:
    """
    指定交易日指定品种（主力和次主力）或任意两个合约的展期收益率
    http://www.shfe.com.cn/reports/tradedata/dailyandweeklydata/
    :param date: 交易日，如 20261113；默认为空，取当天
    :type date: str
    :param symbol: 品种代码，如 RB、AL
    :type symbol: str
    :param symbol1: 合约 1，如 rb2701；与 symbol2 同时指定时计算这两个合约的展期收益率
    :type symbol1: str
    :param symbol2: 合约 2，如 rb2705
    :type symbol2: str
    :param df: 已取得的日行情数据；有 date 列时仅使用指定交易日，无 date 列时视为当日行情；默认为空，由接口自行获取
    :type df: pandas.DataFrame
    :return: 展期收益率、近月合约、远月合约；非交易日或取不到行情时返回空表
    :rtype: pandas.DataFrame
    """
    columns = ["roll_yield", "near_by", "deferred"]
    ry = _futures_roll_yield(
        date=date, symbol=symbol, symbol1=symbol1, symbol2=symbol2, df=df
    )
    if not ry:
        return pd.DataFrame(columns=columns)
    return pd.DataFrame([ry], columns=columns)


def futures_roll_yield_bar(
    type_method: str = "var",
    symbol: str = "RB",
    date: str = "20201030",
    start_date: str = None,
    end_date: str = None,
) -> pd.DataFrame:
    """
    展期收益率
    :param type_method: 'symbol': 获取指定交易日指定品种所有交割月合约的收盘价；'var': 获取指定交易日所有品种两个主力合约的展期收益率（展期收益率横截面）；'date': 获取指定品种每天的两个主力合约的展期收益率（展期收益率时间序列）
    :param symbol: 合约品种如 "RB", "AL" 等
    :param date: 指定交易日 format: YYYYMMDD
    :param start_date: 开始日期 format: YYYYMMDD
    :param end_date: 结束日期 format: YYYYMMDD
    :return: pandas.DataFrame
    展期收益率数据(DataFrame)
    ry      展期收益率
    index   日期或品种
    """
    date = cons.convert_date(date) if date is not None else datetime.date.today()
    start_date = (
        cons.convert_date(start_date)
        if start_date is not None
        else datetime.date.today()
    )
    end_date = (
        cons.convert_date(end_date)
        if end_date is not None
        else cons.convert_date(cons.get_latest_data_date(datetime.datetime.now()))
    )

    if type_method == "symbol":
        df = futures_daily(start_date=date, end_date=date, market=symbol_market(symbol))
        if df.empty:
            return df
        df = df[df["variety"] == symbol]
        return df

    if type_method == "var":
        df = pd.DataFrame()
        for market in ["dce", "cffex", "shfe", "czce", "gfex"]:
            df = pd.concat(
                [
                    df,
                    futures_daily(start_date=date, end_date=date, market=market),
                ]
            )
        columns = ["roll_yield", "near_by", "deferred", "date"]
        if df.empty:
            return pd.DataFrame(columns=columns)
        var_list = list(dict.fromkeys(df["variety"]))
        for i_remove in ["IO", "MO", "HO"]:
            if i_remove in var_list:
                var_list.remove(i_remove)
        df_l = pd.DataFrame()
        for symbol in var_list:
            ry = _futures_roll_yield(date, symbol, df=df)
            if ry:
                df_l = pd.concat(
                    [
                        df_l,
                        pd.DataFrame(
                            [ry],
                            index=[symbol],
                            columns=["roll_yield", "near_by", "deferred"],
                        ),
                    ]
                )
        if df_l.empty:
            return pd.DataFrame(columns=columns)
        df_l["date"] = date
        df_l = df_l.sort_values("roll_yield")
        return df_l

    if type_method == "date":
        df_l = pd.DataFrame()
        while start_date <= end_date:
            try:
                ry = _futures_roll_yield(start_date, symbol)
                if ry:
                    df_l = pd.concat(
                        [
                            df_l,
                            pd.DataFrame(
                                [ry],
                                index=[start_date],
                                columns=["roll_yield", "near_by", "deferred"],
                            ),
                        ]
                    )
            except DceBlockedError:
                # 大商所拒绝访问时逐日都会失败，直接报错而不是返回空表
                raise
            except Exception as exc:
                # 单日失败时保留其他日期的数据，但要明确提示，不能静默跳过
                warnings.warn(
                    f"{start_date.strftime('%Y%m%d')} 展期收益率获取失败，已跳过: {exc}"
                )
            start_date += datetime.timedelta(days=1)
        return df_l


if __name__ == "__main__":
    futures_roll_yield_bar_range_df = futures_roll_yield_bar(
        type_method="date",
        symbol="RB",
        start_date="20230801",
        end_date="20230810",
    )
    print(futures_roll_yield_bar_range_df)

    futures_roll_yield_bar_range_df = futures_roll_yield_bar(
        type_method="var",
        date="20191008",
    )
    print(futures_roll_yield_bar_range_df)

    futures_roll_yield_bar_symbol = futures_roll_yield_bar(
        type_method="var", date="20210201"
    )
    print(futures_roll_yield_bar_symbol)

    futures_roll_yield_df = futures_roll_yield(date="20261113", symbol="RB")
    print(futures_roll_yield_df)
