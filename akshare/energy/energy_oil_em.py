#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2024/1/20 23:00
Desc: 东方财富-数据中心-中国油价
https://data.eastmoney.com/cjsj/oil_default.html
"""

import pandas as pd

from akshare.utils import http


def energy_oil_hist() -> pd.DataFrame:
    """
    汽柴油历史调价信息
    https://data.eastmoney.com/cjsj/oil_default.html
    :return: 汽柴油历史调价信息
    :rtype: pandas.DataFrame
    """
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "reportName": "RPTA_WEB_YJ_BD",
        "columns": "ALL",
        "sortColumns": "dim_date",
        "sortTypes": "-1",
        "token": "894050c76af8597a853f5b408b759f5d",
        "pageNumber": "1",
        "pageSize": "1000",
        "source": "WEB",
        "p": "1",
        "pageNo": "1",
        "pageNum": "1",
    }
    r = http.get(url, params=params)
    data_json = r.json()
    rows = (data_json.get("result") or {}).get("data") or []
    if not rows:
        return pd.DataFrame(
            columns=["调整日期", "汽油价格", "柴油价格", "汽油涨跌", "柴油涨跌"]
        )
    temp_df = pd.DataFrame(rows)
    temp_df = temp_df.rename(
        columns={
            "DIM_DATE": "调整日期",
            "VALUE": "汽油价格",
            "CY_JG": "柴油价格",
            "QY_FD": "汽油涨跌",
            "CY_FD": "柴油涨跌",
        }
    )
    temp_df = temp_df[["调整日期", "汽油价格", "柴油价格", "汽油涨跌", "柴油涨跌"]]
    temp_df["调整日期"] = pd.to_datetime(temp_df["调整日期"], errors="coerce").dt.date
    temp_df["汽油价格"] = pd.to_numeric(temp_df["汽油价格"], errors="coerce")
    temp_df["柴油价格"] = pd.to_numeric(temp_df["柴油价格"], errors="coerce")
    temp_df["汽油涨跌"] = pd.to_numeric(temp_df["汽油涨跌"], errors="coerce")
    temp_df["柴油涨跌"] = pd.to_numeric(temp_df["柴油涨跌"], errors="coerce")
    temp_df = temp_df.sort_values(by=["调整日期"])
    temp_df = temp_df.reset_index(drop=True)
    return temp_df


def energy_oil_detail(date: str = "20261113") -> pd.DataFrame:
    """
    全国各地区的汽油和柴油油价
    https://data.eastmoney.com/cjsj/oil_default.html
    :param date: 可以调用 ak.energy_oil_hist() 得到可以获取油价的调整时间
    :type date: str
    :return: oil price at specific date
    :rtype: pandas.DataFrame
    """
    date = "-".join([date[:4], date[4:6], date[6:]])
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "reportName": "RPTA_WEB_YJ_JH",
        "columns": "ALL",
        "filter": f"(dim_date='{date}')",
        "sortColumns": "cityname",
        "sortTypes": "1",
        "token": "894050c76af8597a853f5b408b759f5d",
        "pageNumber": "1",
        "pageSize": "1000",
        "source": "WEB",
    }
    columns = [
        "日期",
        "地区",
        "0号柴油",
        "92号汽油",
        "95号汽油",
        "89号汽油",
        "0号柴油涨跌",
        "92号汽油涨跌",
        "95号汽油涨跌",
        "89号汽油涨跌",
        "0号柴油调整前价格",
        "92号汽油调整前价格",
        "95号汽油调整前价格",
        "89号汽油调整前价格",
    ]
    r = http.get(url, params=params)
    data_json = r.json()
    result = data_json.get("result") or {}
    if not result.get("data"):
        return pd.DataFrame(columns=columns)
    temp_df = pd.DataFrame(result["data"]).iloc[:, 1:]
    temp_df = temp_df.rename(
        columns={
            "DIM_DATE": "日期",
            "CITYNAME": "地区",
            "V0": "V_0",
            "V95": "V_92",
            "V92": "V_95",
            "V89": "V_89",
            "ZDE0": "ZDE_0",
            "ZDE92": "ZDE_92",
            "ZDE95": "ZDE_95",
            "ZDE89": "ZDE_89",
            "QE0": "QE_0",
            "QE92": "QE_92",
            "QE95": "QE_95",
            "QE89": "QE_89",
            "FIRST_LETTER": "首字母",
        }
    )
    temp_df = temp_df[
        [
            "日期",
            "地区",
            "V_0",
            "V_92",
            "V_95",
            "V_89",
            "ZDE_0",
            "ZDE_92",
            "ZDE_95",
            "ZDE_89",
            "QE_0",
            "QE_92",
            "QE_95",
            "QE_89",
            "首字母",
        ]
    ]
    del temp_df["首字母"]
    temp_df["日期"] = pd.to_datetime(temp_df["日期"], errors="coerce").dt.date
    temp_df["V_0"] = pd.to_numeric(temp_df["V_0"], errors="coerce")
    temp_df["V_92"] = pd.to_numeric(temp_df["V_92"], errors="coerce")
    temp_df["V_95"] = pd.to_numeric(temp_df["V_95"], errors="coerce")
    temp_df["V_89"] = pd.to_numeric(temp_df["V_89"], errors="coerce")
    temp_df["ZDE_0"] = pd.to_numeric(temp_df["ZDE_0"], errors="coerce")
    temp_df["ZDE_92"] = pd.to_numeric(temp_df["ZDE_92"], errors="coerce")
    temp_df["ZDE_95"] = pd.to_numeric(temp_df["ZDE_95"], errors="coerce")
    temp_df["ZDE_89"] = pd.to_numeric(temp_df["ZDE_89"], errors="coerce")
    temp_df["QE_0"] = pd.to_numeric(temp_df["QE_0"], errors="coerce")
    temp_df["QE_92"] = pd.to_numeric(temp_df["QE_92"], errors="coerce")
    temp_df["QE_95"] = pd.to_numeric(temp_df["QE_95"], errors="coerce")
    temp_df["QE_89"] = pd.to_numeric(temp_df["QE_89"], errors="coerce")
    temp_df = temp_df.rename(
        columns={
            "V_0": "0号柴油",
            "V_92": "92号汽油",
            "V_95": "95号汽油",
            "V_89": "89号汽油",
            "ZDE_0": "0号柴油涨跌",
            "ZDE_92": "92号汽油涨跌",
            "ZDE_95": "95号汽油涨跌",
            "ZDE_89": "89号汽油涨跌",
            "QE_0": "0号柴油调整前价格",
            "QE_92": "92号汽油调整前价格",
            "QE_95": "95号汽油调整前价格",
            "QE_89": "89号汽油调整前价格",
        }
    )
    return temp_df


if __name__ == "__main__":
    energy_oil_hist_df = energy_oil_hist()
    print(energy_oil_hist_df)

    energy_oil_detail_df = energy_oil_detail(date="20240118")
    print(energy_oil_detail_df)
