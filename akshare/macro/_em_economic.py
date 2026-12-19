#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/19
Desc: 东方财富-数据中心-经济数据一览-海外宏观数据的公共取数函数
"""

from typing import Optional

import pandas as pd

from akshare.utils import http

_EM_ECONOMIC_URL = "https://datacenter-web.eastmoney.com/api/data/v1/get"


def fetch_em_economic_value(
    report_name: str,
    indicator_id: str,
    indicator_name: Optional[str] = None,
) -> pd.DataFrame:
    """
    东方财富-经济数据一览-按指标编号取一个海外宏观指标的全部历史记录
    :param report_name: 报表名称，如 RPT_ECONOMICVALUE_USA、RPT_ECONOMICVALUE_EURO
    :type report_name: str
    :param indicator_id: 指标编号，如 EMG00001039
    :type indicator_id: str
    :param indicator_name: 指标名称；同一编号在新旧口径下对应多个名称时用于筛选，为 None 时不筛选
    :type indicator_name: str
    :return: 时间、前值、现值、发布日期，按报告期升序排列
    :rtype: pandas.DataFrame
    """
    params = {
        "reportName": report_name,
        "columns": "ALL",
        "filter": f'(INDICATOR_ID="{indicator_id}")',
        "pageNumber": "1",
        "pageSize": "5000",
        "sortColumns": "REPORT_DATE",
        "sortTypes": "-1",
        "source": "WEB",
        "client": "WEB",
        "p": "1",
        "pageNo": "1",
        "pageNum": "1",
    }
    r = http.get(_EM_ECONOMIC_URL, params=params)
    data_json = r.json()
    data_list = (data_json.get("result") or {}).get("data") or []
    columns = ["时间", "前值", "现值", "发布日期"]
    if not data_list:
        return pd.DataFrame(columns=columns)
    temp_df = pd.DataFrame(data_list)
    if indicator_name is not None:
        temp_df = temp_df[temp_df["INDICATOR_NAME"] == indicator_name]
        if temp_df.empty:
            return pd.DataFrame(columns=columns)
    temp_df = temp_df.rename(
        columns={
            "REPORT_DATE_CH": "时间",
            "PUBLISH_DATE": "发布日期",
            "VALUE": "现值",
            "PRE_VALUE": "前值",
        }
    )
    temp_df["前值"] = pd.to_numeric(temp_df["前值"], errors="coerce")
    temp_df["现值"] = pd.to_numeric(temp_df["现值"], errors="coerce")
    temp_df["发布日期"] = pd.to_datetime(temp_df["发布日期"], errors="coerce").dt.date
    temp_df["_sort_key"] = pd.to_datetime(temp_df["REPORT_DATE"], errors="coerce")
    temp_df = temp_df.sort_values(by=["_sort_key"], ignore_index=True)
    temp_df = temp_df[columns]
    return temp_df
