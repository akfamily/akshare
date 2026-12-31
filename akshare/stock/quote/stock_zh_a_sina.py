#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/1/9 22:00
Desc: 新浪财经-A股-实时行情数据和历史行情数据（包含前复权和后复权因子）
https://finance.sina.com.cn/realstock/company/sh689009/nc.shtml
"""

import ast
import json
import re
import warnings

import pandas as pd
import py_mini_racer

from akshare.stock.cons import (
    zh_sina_a_stock_payload,
    zh_sina_a_stock_url,
    zh_sina_a_stock_count_url,
    zh_sina_a_stock_hist_url,
    hk_js_decode,
    zh_sina_a_stock_hfq_url,
    zh_sina_a_stock_qfq_url,
    zh_sina_a_stock_amount_url,
)
from akshare.exceptions import InvalidParameterError
from akshare.utils import jsonish
from akshare.utils import http
from akshare.utils.func import (
    check_kline_period,
    ffill_to_index,
    resample_kline,
)
from akshare.utils.tqdm import get_tqdm


def _get_zh_a_page_count() -> int:
    """
    所有股票的总页数
    https://vip.stock.finance.sina.com.cn/mkt/#hs_a
    :return: 需要采集的股票总页数
    :rtype: int
    """
    res = http.get(zh_sina_a_stock_count_url)
    page_count = int(re.findall(re.compile(r"\d+"), res.text)[0]) / 80
    if isinstance(page_count, int):
        return page_count
    else:
        return int(page_count) + 1


def stock_zh_a_spot_sina() -> pd.DataFrame:
    """
    新浪财经-所有 A 股的实时行情数据；重复运行本函数会被新浪暂时封 IP
    https://vip.stock.finance.sina.com.cn/mkt/#hs_a
    :return: 所有股票的实时行情数据
    :rtype: pandas.DataFrame
    """
    big_df = pd.DataFrame()
    page_count = _get_zh_a_page_count()
    zh_sina_stock_payload_copy = zh_sina_a_stock_payload.copy()
    tqdm = get_tqdm()
    for page in tqdm(
        range(1, page_count + 1), leave=False, desc="Please wait for a moment"
    ):
        zh_sina_stock_payload_copy.update({"page": page})
        r = http.get(
            zh_sina_a_stock_url,
            params=zh_sina_stock_payload_copy,
        )
        data_json = jsonish.loads(r.text)
        big_df = pd.concat(objs=[big_df, pd.DataFrame(data_json)], ignore_index=True)

    big_df = big_df.astype(
        {
            "trade": "float",
            "pricechange": "float",
            "changepercent": "float",
            "buy": "float",
            "sell": "float",
            "settlement": "float",
            "open": "float",
            "high": "float",
            "low": "float",
            "volume": "float",
            "amount": "float",
            "per": "float",
            "pb": "float",
            "mktcap": "float",
            "nmc": "float",
            "turnoverratio": "float",
        }
    )
    big_df = big_df.rename(
        columns={
            "symbol": "代码",
            "name": "名称",
            "trade": "最新价",
            "pricechange": "涨跌额",
            "changepercent": "涨跌幅",
            "buy": "买入",
            "sell": "卖出",
            "settlement": "昨收",
            "open": "今开",
            "high": "最高",
            "low": "最低",
            "volume": "成交量",
            "amount": "成交额",
            "ticktime": "时间戳",
        }
    )
    big_df = big_df[
        [
            "代码",
            "名称",
            "最新价",
            "涨跌额",
            "涨跌幅",
            "买入",
            "卖出",
            "昨收",
            "今开",
            "最高",
            "最低",
            "成交量",
            "成交额",
            "时间戳",
        ]
    ]
    return big_df


def _sina_fq_factor_df(text: str) -> pd.DataFrame:
    """
    解析新浪复权因子文本。A 股每条记录为 {"d", "f"}；ETF/LOF 多出 s、u 两列，且 f 恒为 1，
    直接按两列命名会报 Length mismatch（#7117）
    """
    factor_df = pd.DataFrame(
        ast.literal_eval(text.split("=")[1].split("\n")[0])["data"]
    )
    if {"s", "u"} <= set(factor_df.columns):
        factor_df = (
            factor_df[["d", "s", "u"]]
            .astype({"s": float, "u": float})
            .rename(columns={"d": "date"})
        )
    return factor_df


def _is_fund_fq_factor(factor_df: pd.DataFrame) -> bool:
    return {"s", "u"} <= set(factor_df.columns)


def _stock_zh_a_daily_sina(
    symbol: str = "sh603843",
    start_date: str = "19900101",
    end_date: str = "21000118",
    adjust: str = "",
) -> pd.DataFrame:
    """
    新浪财经-A 股-个股的历史行情数据，大量抓取容易封 IP
    https://finance.sina.com.cn/realstock/company/sh603843/nc.shtml
    :param symbol: sh600000
    :type symbol: str
    :param start_date: 20201103；开始日期
    :type start_date: str
    :param end_date: 20201103；结束日期
    :type end_date: str
    :param adjust: 默认为空：返回不复权的数据；qfq: 返回前复权后的数据；hfq: 返回后复权后的数据；hfq-factor: 返回后复权因子；qfq-factor: 返回前复权因子。ETF/LOF 的复权因子使用 s、u 计算，qfq-factor/hfq-factor 返回 date、s、u 三列；复权因子为空时 qfq、hfq 返回不复权数据
    :type adjust: str
    :return: 行情数据
    :rtype: pandas.DataFrame
    """

    def _fq_factor(method: str) -> pd.DataFrame:
        if method == "hfq":
            r = http.get(zh_sina_a_stock_hfq_url.format(symbol))
            hfq_factor_df = _sina_fq_factor_df(r.text)
            if hfq_factor_df.shape[0] == 0:
                raise ValueError("sina hfq factor not available")
            if not _is_fund_fq_factor(hfq_factor_df):
                hfq_factor_df = hfq_factor_df.rename(
                    columns={"d": "date", "f": "hfq_factor"}
                )
                hfq_factor_df = hfq_factor_df[["date", "hfq_factor"]]
            hfq_factor_df.index = pd.to_datetime(hfq_factor_df.date)
            del hfq_factor_df["date"]
            hfq_factor_df = hfq_factor_df.reset_index()
            return hfq_factor_df
        else:
            r = http.get(zh_sina_a_stock_qfq_url.format(symbol))
            qfq_factor_df = _sina_fq_factor_df(r.text)
            if qfq_factor_df.shape[0] == 0:
                raise ValueError("sina qfq factor not available")
            if not _is_fund_fq_factor(qfq_factor_df):
                qfq_factor_df = qfq_factor_df.rename(
                    columns={"d": "date", "f": "qfq_factor"}
                )
                qfq_factor_df = qfq_factor_df[["date", "qfq_factor"]]
            qfq_factor_df.index = pd.to_datetime(qfq_factor_df.date)
            del qfq_factor_df["date"]
            qfq_factor_df = qfq_factor_df.reset_index()
            return qfq_factor_df

    if adjust in ("hfq-factor", "qfq-factor"):
        return _fq_factor(adjust.split("-")[0])

    r = http.get(zh_sina_a_stock_hist_url.format(symbol))
    if r.status_code == 404:
        raise InvalidParameterError(
            f"新浪财经没有 {symbol} 的历史行情，请检查股票代码，格式如 sh600000、sz000001、bj920000"
        )
    js_code = py_mini_racer.MiniRacer()
    js_code.eval(hk_js_decode)
    dict_list = js_code.call(
        "d", r.text.split("=")[1].split(";")[0].replace('"', "")
    )  # 执行js解密代码
    data_df = pd.DataFrame(dict_list)
    # 与股本、复权因子表一样用不带时区的 Timestamp 作索引；混用 datetime.date 时 pandas 合并会
    # 发出 Pandas4Warning，pandas 4 起将报错。上游日期形如 1999-11-10T00:00:00.000Z（UTC 零点），
    # 去掉时区后日期不变。返回前 reset_index 后再转为 date，结果类型不变
    data_df.index = pd.to_datetime(data_df["date"], errors="coerce").dt.tz_localize(
        None
    )
    del data_df["date"]
    try:
        del data_df["prevclose"]
    except Exception:
        pass
    try:
        del data_df["postVol"]
        del data_df["postAmt"]
    except Exception:
        pass
    data_df = data_df.astype("float")
    # 同一日期只保留一行；不能按开高低收量去重，冷门股不同交易日的价量常常完全相同（#7477）
    data_df = data_df[~data_df.index.duplicated(keep="first")].sort_index()
    r = http.get(zh_sina_a_stock_amount_url.format(symbol, symbol))
    # 已退市的股票有历史行情，但股本接口返回 (null)；此时照常返回行情，股本与换手率留空。
    # 原先直接解析空文本，报出与原因无关的 JSONDecodeError
    if "[" in r.text:
        amount_data_json = jsonish.loads(
            r.text[r.text.find("[") : r.text.rfind("]") + 1]
        )
        price_columns = None
    else:
        warnings.warn(
            f"新浪财经没有 {symbol} 的股本数据（通常是已退市的股票），"
            "outstanding_share 与 turnover 为空"
        )
        amount_data_json = []
        price_columns = ["open", "high", "low", "close", "volume", "amount"]
    # 上游每条记录为 {"date": ..., "amount": ...}，amount 为股本（万股）
    amount_data_df = pd.DataFrame(amount_data_json, columns=["date", "amount"]).rename(
        columns={"amount": "outstanding_share"}
    )
    amount_data_df.index = pd.to_datetime(amount_data_df.date)
    del amount_data_df["date"]
    # 股本按变动日期记录，对齐到交易日；不再 outer merge，以免带进非交易日的行
    temp_df = data_df.join(ffill_to_index(amount_data_df, data_df.index))
    temp_df = temp_df.astype(float)
    temp_df["outstanding_share"] = temp_df["outstanding_share"] * 10000
    temp_df["turnover"] = temp_df["volume"] / temp_df["outstanding_share"]
    temp_df.columns = [
        "open",
        "high",
        "low",
        "close",
        "volume",
        "amount",
        "outstanding_share",
        "turnover",
    ]
    if adjust == "":
        temp_df = temp_df[start_date:end_date]
        temp_df["open"] = round(temp_df["open"], 2)
        temp_df["high"] = round(temp_df["high"], 2)
        temp_df["low"] = round(temp_df["low"], 2)
        temp_df["close"] = round(temp_df["close"], 2)
        temp_df = temp_df.dropna(subset=price_columns)
        temp_df = temp_df.reset_index()
        temp_df["date"] = pd.to_datetime(temp_df["date"], errors="coerce").dt.date
        return temp_df
    if adjust == "hfq":
        res = http.get(zh_sina_a_stock_hfq_url.format(symbol))
        hfq_factor_df = _sina_fq_factor_df(res.text)
        fund_factor = _is_fund_fq_factor(hfq_factor_df)
        if not fund_factor:
            if hfq_factor_df.shape[0] == 0:
                # 没有复权因子（如从未分红的基金返回 data=[]），按不复权返回
                hfq_factor_df = pd.DataFrame(
                    {"date": ["1900-01-01"], "hfq_factor": [1.0]}
                )
            else:
                hfq_factor_df = hfq_factor_df.rename(
                    columns={"d": "date", "f": "hfq_factor"}
                )
                hfq_factor_df = hfq_factor_df[["date", "hfq_factor"]]
        hfq_factor_df.index = pd.to_datetime(hfq_factor_df.date)
        del hfq_factor_df["date"]
        temp_df = temp_df.join(ffill_to_index(hfq_factor_df, temp_df.index))
        temp_df = temp_df.astype(float)
        if fund_factor:
            temp_df = temp_df.dropna(
                subset=None if price_columns is None else price_columns + ["s", "u"]
            )
            for col in ["open", "high", "low", "close"]:
                temp_df[col] = (temp_df[col] + temp_df["u"]) * temp_df["s"]
            temp_df = temp_df.iloc[:, :-2]
        else:
            temp_df = temp_df.dropna(
                subset=None if price_columns is None else price_columns + ["hfq_factor"]
            )
            temp_df["open"] = temp_df["open"] * temp_df["hfq_factor"]
            temp_df["high"] = temp_df["high"] * temp_df["hfq_factor"]
            temp_df["close"] = temp_df["close"] * temp_df["hfq_factor"]
            temp_df["low"] = temp_df["low"] * temp_df["hfq_factor"]
            temp_df = temp_df.iloc[:, :-1]
        temp_df = temp_df[start_date:end_date]
        temp_df["open"] = round(temp_df["open"], 2)
        temp_df["high"] = round(temp_df["high"], 2)
        temp_df["low"] = round(temp_df["low"], 2)
        temp_df["close"] = round(temp_df["close"], 2)
        temp_df = temp_df.dropna(subset=price_columns)
        temp_df = temp_df.reset_index()
        temp_df["date"] = pd.to_datetime(temp_df["date"], errors="coerce").dt.date
        return temp_df

    if adjust == "qfq":
        res = http.get(zh_sina_a_stock_qfq_url.format(symbol))
        qfq_factor_df = _sina_fq_factor_df(res.text)
        fund_factor = _is_fund_fq_factor(qfq_factor_df)
        if not fund_factor:
            if qfq_factor_df.shape[0] == 0:
                # 没有复权因子（如从未分红的基金返回 data=[]），按不复权返回
                qfq_factor_df = pd.DataFrame(
                    {"date": ["1900-01-01"], "qfq_factor": [1.0]}
                )
            else:
                qfq_factor_df = qfq_factor_df.rename(
                    columns={"d": "date", "f": "qfq_factor"}
                )
                qfq_factor_df = qfq_factor_df[["date", "qfq_factor"]]
        qfq_factor_df.index = pd.to_datetime(qfq_factor_df.date)
        del qfq_factor_df["date"]
        temp_df = temp_df.join(ffill_to_index(qfq_factor_df, temp_df.index))
        temp_df = temp_df.astype(float)
        if fund_factor:
            temp_df = temp_df.dropna(
                subset=None if price_columns is None else price_columns + ["s", "u"]
            )
            for col in ["open", "high", "low", "close"]:
                temp_df[col] = temp_df[col] / temp_df["s"] - temp_df["u"]
            temp_df = temp_df.iloc[:, :-2]
        else:
            temp_df = temp_df.dropna(
                subset=None if price_columns is None else price_columns + ["qfq_factor"]
            )
            temp_df["open"] = temp_df["open"] / temp_df["qfq_factor"]
            temp_df["high"] = temp_df["high"] / temp_df["qfq_factor"]
            temp_df["close"] = temp_df["close"] / temp_df["qfq_factor"]
            temp_df["low"] = temp_df["low"] / temp_df["qfq_factor"]
            temp_df = temp_df.iloc[:, :-1]
        temp_df = temp_df[start_date:end_date]
        temp_df["open"] = round(temp_df["open"], 2)
        temp_df["high"] = round(temp_df["high"], 2)
        temp_df["low"] = round(temp_df["low"], 2)
        temp_df["close"] = round(temp_df["close"], 2)
        temp_df = temp_df.dropna(subset=price_columns)
        temp_df = temp_df.reset_index()
        temp_df["date"] = pd.to_datetime(temp_df["date"], errors="coerce").dt.date
        return temp_df
    return pd.DataFrame()


def stock_zh_a_hist_sina(
    symbol: str = "sh603843",
    period: str = "daily",
    start_date: str = "19900101",
    end_date: str = "21000118",
    adjust: str = "",
) -> pd.DataFrame:
    """
    新浪财经-A 股-个股的历史行情数据，大量抓取容易封 IP
    https://finance.sina.com.cn/realstock/company/sh603843/nc.shtml
    :param symbol: sh600000
    :type symbol: str
    :param period: daily: 日线；weekly: 周线；monthly: 月线。周线、月线由日线合成，日期为周期内最后一个交易日
    :type period: str
    :param start_date: 20201103；开始日期
    :type start_date: str
    :param end_date: 20201103；结束日期
    :type end_date: str
    :param adjust: 默认为空：返回不复权的数据；qfq: 返回前复权后的数据；hfq: 返回后复权后的数据；hfq-factor: 返回后复权因子；qfq-factor: 返回前复权因子。ETF/LOF 的复权因子使用 s、u 计算，qfq-factor/hfq-factor 返回 date、s、u 三列；复权因子为空时 qfq、hfq 返回不复权数据
    :type adjust: str
    :return: 行情数据
    :rtype: pandas.DataFrame
    """
    check_kline_period(period, adjust)
    if period == "daily":
        return _stock_zh_a_daily_sina(
            symbol=symbol, start_date=start_date, end_date=end_date, adjust=adjust
        )
    temp_df = _stock_zh_a_daily_sina(symbol=symbol, adjust=adjust)
    return resample_kline(temp_df, period, start_date, end_date)


def _stock_zh_a_cdr_daily_sina(
    symbol: str = "sh689009",
    start_date: str = "19900101",
    end_date: str = "22201116",
) -> pd.DataFrame:
    """
    新浪财经-A股-CDR个股的历史行情数据，大量抓取容易封 IP
    https://finance.sina.com.cn/realstock/company/sh689009/nc.shtml
    :param start_date: 20201103；开始日期
    :type start_date: str
    :param end_date: 20201103；结束日期
    :type end_date: str
    :param symbol: sh689009
    :type symbol: str
    :return: specific data
    :rtype: pandas.DataFrame
    """
    res = http.get(zh_sina_a_stock_hist_url.format(symbol))
    js_code = py_mini_racer.MiniRacer()
    js_code.eval(hk_js_decode)
    dict_list = js_code.call(
        "d", res.text.split("=")[1].split(";")[0].replace('"', "")
    )  # 执行js解密代码
    data_df = pd.DataFrame(dict_list)
    data_df.index = pd.to_datetime(data_df["date"])
    del data_df["date"]
    data_df = data_df.astype("float")
    temp_df = data_df[start_date:end_date].copy()
    temp_df["open"] = pd.to_numeric(temp_df["open"])
    temp_df["high"] = pd.to_numeric(temp_df["high"])
    temp_df["low"] = pd.to_numeric(temp_df["low"])
    temp_df["close"] = pd.to_numeric(temp_df["close"])
    temp_df = temp_df.reset_index()
    temp_df["date"] = temp_df["date"].dt.date
    return temp_df


def stock_zh_a_cdr_hist_sina(
    symbol: str = "sh689009",
    period: str = "daily",
    start_date: str = "19900101",
    end_date: str = "22201116",
) -> pd.DataFrame:
    """
    新浪财经-A股-CDR个股的历史行情数据，大量抓取容易封 IP
    https://finance.sina.com.cn/realstock/company/sh689009/nc.shtml
    :param symbol: sh689009
    :type symbol: str
    :param period: daily: 日线；weekly: 周线；monthly: 月线。周线、月线由日线合成，日期为周期内最后一个交易日
    :type period: str
    :param start_date: 20201103；开始日期
    :type start_date: str
    :param end_date: 20201103；结束日期
    :type end_date: str
    :return: 行情数据
    :rtype: pandas.DataFrame
    """
    check_kline_period(period)
    if period == "daily":
        return _stock_zh_a_cdr_daily_sina(
            symbol=symbol, start_date=start_date, end_date=end_date
        )
    temp_df = _stock_zh_a_cdr_daily_sina(symbol=symbol)
    return resample_kline(temp_df, period, start_date, end_date)


def stock_zh_a_hist_min_sina(
    symbol: str = "sh600519", period: str = "1", adjust: str = ""
) -> pd.DataFrame:
    """
    股票及股票指数历史行情数据-分钟数据
    https://finance.sina.com.cn/realstock/company/sh600519/nc.shtml
    :param symbol: sh000300
    :type symbol: str
    :param period: 1, 5, 15, 30, 60 分钟的数据
    :type period: str
    :param adjust: 默认为空：返回不复权的数据；qfq: 返回前复权后的数据；hfq: 返回后复权后的数据；
    :type adjust: str
    :return: specific data
    :rtype: pandas.DataFrame
    """
    url = (
        "https://quotes.sina.cn/cn/api/jsonp_v2.php/=/CN_MarketDataService.getKLineData"
    )
    params = {
        "symbol": symbol,
        "scale": period,
        "ma": "no",
        "datalen": "1970",
    }
    r = http.get(url, params=params)
    data_text = r.text
    try:
        data_json = json.loads(data_text.split("=(")[1].split(");")[0])
        temp_df = pd.DataFrame(data_json).iloc[:, :7]
    except Exception:
        url = f"https://quotes.sina.cn/cn/api/jsonp_v2.php/var%20_{symbol}_{period}_1658852984203=/CN_MarketDataService.getKLineData"
        params = {
            "symbol": symbol,
            "scale": period,
            "ma": "no",
            "datalen": "1970",
        }
        r = http.get(url, params=params)
        data_text = r.text
        data_json = json.loads(data_text.split("=(")[1].split(");")[0])
        temp_df = pd.DataFrame(data_json).iloc[:, :7]
    if temp_df.empty:
        warnings.warn(f"{symbol} 股票数据不存在，请检查是否已退市")
        return pd.DataFrame()
    if adjust == "":
        return temp_df
    if adjust not in ("qfq", "hfq"):
        return pd.DataFrame()
    # 只在需要复权时取一次对应口径的日线；原先无论 adjust 为何都先多取一次前复权日线，
    # 白白多发 3 个请求并新建一个解密用的 V8 实例（#7478）
    try:
        daily_df = stock_zh_a_hist_sina(symbol=symbol, adjust=adjust)
    except Exception as e:
        # 指数等没有复权数据的品种取不到复权日线，此时照旧返回不复权的分钟数据
        warnings.warn(f"{symbol} 没有复权日线数据（{e}），返回不复权的分钟数据")
        return temp_df
    temp_df[["date", "time"]] = temp_df["day"].str.split(" ", expand=True)
    # 处理没有最后一分钟的情况
    need_df = temp_df[
        [
            True if "09:31:00" <= item <= "15:00:00" else False
            for item in temp_df["time"]
        ]
    ]
    need_df = need_df.drop_duplicates(subset=["date"], keep="last")
    need_df.index = pd.to_datetime(need_df["date"])
    daily_df.index = pd.to_datetime(daily_df["date"])
    # 分钟线可能缺少中间的交易日，按日期匹配日线，缺少当日收盘价时保留空值
    daily_close = daily_df.loc[~daily_df.index.duplicated(keep="last"), "close"]
    result_df = daily_close.reindex(need_df.index).astype(float) / need_df[
        "close"
    ].astype(float)
    temp_df.index = pd.to_datetime(temp_df["date"])
    merged_df = pd.merge(temp_df, result_df, left_index=True, right_index=True)
    merged_df["open"] = merged_df["open"].astype(float) * merged_df["close_y"]
    merged_df["high"] = merged_df["high"].astype(float) * merged_df["close_y"]
    merged_df["low"] = merged_df["low"].astype(float) * merged_df["close_y"]
    merged_df["close"] = merged_df["close_x"].astype(float) * merged_df["close_y"]
    temp_df = merged_df[["day", "open", "high", "low", "close", "volume", "amount"]]
    temp_df = temp_df.reset_index(drop=True)
    return temp_df


if __name__ == "__main__":
    stock_zh_a_daily_hfq_df_one = stock_zh_a_hist_sina(
        symbol="sz000002",
        start_date="19910403",
        end_date="20260109",
        adjust="hfq",
    )
    print(stock_zh_a_daily_hfq_df_one)

    stock_zh_a_daily_hfq_df_three = stock_zh_a_hist_sina(
        symbol="sz000001",
        start_date="19900103",
        end_date="20210118",
        adjust="qfq",
    )
    print(stock_zh_a_daily_hfq_df_three)

    stock_zh_a_daily_hfq_df_two = stock_zh_a_hist_sina(
        symbol="sh000001", start_date="20101103", end_date="20210510"
    )
    print(stock_zh_a_daily_hfq_df_two)

    qfq_factor_df = stock_zh_a_hist_sina(symbol="sz000002", adjust="qfq-factor")
    print(qfq_factor_df)

    hfq_factor_df = stock_zh_a_hist_sina(symbol="sz000002", adjust="hfq-factor")
    print(hfq_factor_df)

    stock_zh_a_daily_hfq_factor_df = stock_zh_a_hist_sina(
        symbol="sz000002", adjust="hfq-factor"
    )
    print(stock_zh_a_daily_hfq_factor_df)

    stock_zh_a_daily_sina_df = stock_zh_a_hist_sina(
        symbol="sz300798", start_date="20200601", end_date="20231101", adjust="hfq"
    )
    print(stock_zh_a_daily_sina_df)

    stock_zh_a_cdr_daily_sina_df = stock_zh_a_cdr_hist_sina(
        symbol="sh689009", start_date="20201103", end_date="20201116"
    )
    print(stock_zh_a_cdr_daily_sina_df)

    stock_zh_a_spot_sina_df = stock_zh_a_spot_sina()
    print(stock_zh_a_spot_sina_df)

    stock_zh_a_hist_min_sina_df = stock_zh_a_hist_min_sina(
        symbol="sh600751", period="1", adjust="qfq"
    )
    print(stock_zh_a_hist_min_sina_df)

    stock_zh_a_hist_min_sina_df = stock_zh_a_hist_min_sina(
        symbol="sh600519", period="1", adjust="hfq"
    )
    print(stock_zh_a_hist_min_sina_df)

    stock_zh_a_hist_min_sina_df = stock_zh_a_hist_min_sina(
        symbol="sh600751", period="1", adjust=""
    )
    print(stock_zh_a_hist_min_sina_df)

    stock_zh_a_cdr_daily_sina_df = stock_zh_a_cdr_hist_sina(
        symbol="sh689009", start_date="19900101", end_date="22201116"
    )
    print(stock_zh_a_cdr_daily_sina_df)
