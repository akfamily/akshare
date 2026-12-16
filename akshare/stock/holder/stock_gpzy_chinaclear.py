#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/16 15:00
Desc: 中国证券登记结算有限责任公司-股票质押信息
https://www.chinaclear.cn/zdjs/gpzyshg/center_scsj_gpztxx.shtml
"""

import json
from datetime import date as date_cls, timedelta
from io import BytesIO

import pandas as pd

from akshare.exceptions import APIError, InvalidParameterError
from akshare.utils import http

_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/142.0.0.0 Safari/537.36"
)
_QUERY_URL = "https://biz.chinaclear.cn/gpzy/queryInfo"
_EXPORT_URL = "https://biz.chinaclear.cn/gpzy/exportStockPledgeInfoFile"
# 中登的股票质押比例自 2018-03-09 起每周公布一次，数据文件缺失时接口返回空模板
_EARLIEST_DATE = "20180309"


def _headers() -> dict:
    """
    中登业务子站的请求头，缺少 Referer 时无法取得数据文件
    :return: 请求头
    :rtype: dict
    """
    return {
        "User-Agent": _UA,
        "Referer": "https://biz.chinaclear.cn/gpzy/helloGpzy",
        "Origin": "https://biz.chinaclear.cn",
        "Content-Type": "application/json;charset=utf-8",
        "X-Requested-With": "XMLHttpRequest",
    }


def _to_value_date(date: str) -> str:
    """
    把 YYYYMMDD 转成上游要求的点分日期
    :param date: 日期，格式 YYYYMMDD
    :type date: str
    :return: 日期，格式 YYYY.MM.DD
    :rtype: str
    :raises InvalidParameterError: 日期格式不对或早于 2018-03-09
    """
    if len(date) != 8 or not date.isdigit():
        raise InvalidParameterError(f"日期 {date} 格式不对，应为 YYYYMMDD，如 20261211")
    value_date = f"{date[:4]}.{date[4:6]}.{date[6:]}"
    if date < _EARLIEST_DATE:
        raise InvalidParameterError(
            f"中登的股票质押比例自 2018-03-09 起公布，{date} 早于该日期"
        )
    return value_date


def _has_data(value_date: str) -> bool:
    """
    查询指定日期是否有数据文件
    :param value_date: 日期，格式 YYYY.MM.DD
    :type value_date: str
    :return: 是否有数据
    :rtype: bool
    """
    r = http.post(
        _QUERY_URL,
        data=json.dumps({"queryDate": value_date, "secCode": ""}),
        headers=_headers(),
    )
    if not r.ok:
        raise APIError("中登股票质押比例查询接口请求失败", status_code=r.status_code)
    data_json = r.json()
    return data_json.get("rtnCode") == "0000"


def _latest_value_date() -> str:
    """
    数据按周公布，从当天往前找最近一个有数据的日期
    :return: 日期，格式 YYYYMMDD
    :rtype: str
    :raises APIError: 近两周都没有数据文件
    """
    today = date_cls.today()
    for offset in range(15):
        candidate = (today - timedelta(days=offset)).strftime("%Y%m%d")
        if _has_data(_to_value_date(candidate)):
            return candidate
    raise APIError("中登近两周没有股票质押比例数据文件，上游可能已改版")


def _parse_export(content: bytes) -> pd.DataFrame:
    """
    解析中登导出的股票质押比例 Excel
    文件第 1 行是标题、第 2 行才是表头，第 1 列是标题合并单元格留下的空列
    :param content: Excel 文件内容
    :type content: bytes
    :return: 股票质押比例
    :rtype: pandas.DataFrame
    """
    temp_df = pd.read_excel(BytesIO(content), header=1, dtype={"证券代码": str})
    temp_df = temp_df.rename(
        columns={
            "统计日期": "统计日期",
            "证券代码": "股票代码",
            "证券简称": "股票简称",
            "质押笔数(笔)": "质押笔数",
            "无限售股份质押数量(万)": "无限售股份质押数量",
            "有限售股份质押数量(万)": "有限售股份质押数量",
            "A股总股本(万)": "A股总股本",
            "质押比例（%）": "质押比例",
        }
    )
    temp_df = temp_df[temp_df["股票代码"].notna()]
    temp_df = temp_df.reset_index(drop=True)
    temp_df["序号"] = temp_df.index + 1
    temp_df["统计日期"] = pd.to_datetime(
        temp_df["统计日期"].astype(str), format="%Y%m%d", errors="coerce"
    ).dt.date
    for column in [
        "质押笔数",
        "无限售股份质押数量",
        "有限售股份质押数量",
        "A股总股本",
        "质押比例",
    ]:
        # 统一成 float64，上游的质押笔数全是整数时不会变成 int64
        temp_df[column] = pd.to_numeric(temp_df[column], errors="coerce").astype(
            "float64"
        )
    temp_df = temp_df[
        [
            "序号",
            "统计日期",
            "股票代码",
            "股票简称",
            "质押笔数",
            "无限售股份质押数量",
            "有限售股份质押数量",
            "A股总股本",
            "质押比例",
        ]
    ]
    return temp_df


def stock_gpzy_pledge_ratio_chinaclear(date: str = "") -> pd.DataFrame:
    """
    中国证券登记结算有限责任公司-股票质押信息-股票质押比例
    https://www.chinaclear.cn/zdjs/gpzyshg/center_scsj_gpztxx.shtml
    :param date: 每周最后一个交易日，格式 YYYYMMDD；默认为空，取最近一个有数据的日期
    :type date: str
    :return: 全部 A 股的股票质押比例
    :rtype: pandas.DataFrame
    :raises InvalidParameterError: 日期格式不对、早于 2018-03-09 或该日期没有数据
    """
    if not date:
        date = _latest_value_date()
    value_date = _to_value_date(date)
    if not _has_data(value_date):
        raise InvalidParameterError(
            f"{date} 没有股票质押比例数据；中登按周公布，请用每周最后一个交易日"
        )
    r = http.get(
        _EXPORT_URL,
        params={"queryDate": value_date, "type": "proportion"},
        headers=_headers(),
    )
    if not r.ok:
        raise APIError("中登股票质押比例数据文件下载失败", status_code=r.status_code)
    return _parse_export(r.content)


if __name__ == "__main__":
    stock_gpzy_pledge_ratio_chinaclear_df = stock_gpzy_pledge_ratio_chinaclear(
        date="20261211"
    )
    print(stock_gpzy_pledge_ratio_chinaclear_df)
