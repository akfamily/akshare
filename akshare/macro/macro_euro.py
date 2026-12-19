#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/19
Desc: 东方财富-欧元区-经济数据
"""

import pandas as pd

from akshare.macro._em_economic import fetch_em_economic_value

_EURO_TRADE_BALANCE_NAME = "欧盟27国:贸易净额:季调"

# 东方财富经济数据一览-欧元区宏观指标的函数清单，供测试核对
_EURO_INDICATORS = (
    "macro_euro_core_hicp_mom_em",
    "macro_euro_ecb_rate_em",
    "macro_euro_trade_balance_em",
    "macro_euro_gdp_yoy_em",
)


# 东方财富-欧元区-欧盟核心 HICP 环比
def macro_euro_core_hicp_mom_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-欧元区-欧盟核心 HICP 环比（剔除能源、食品、酒精和烟草），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_6_0.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_EURO", "EMG00008252")


# 东方财富-欧元区-欧洲央行决议
def macro_euro_ecb_rate_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-欧元区-欧洲央行决议，数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_6_5.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_EURO", "EMG00342251")


# 东方财富-欧元区-欧盟 27 国贸易净额
def macro_euro_trade_balance_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-欧元区-欧盟 27 国贸易净额（季调），数据区间从 2019 年 6 月至今；
    上游同一指标编号下还保留着停更的欧盟 28 国旧口径，这里只取欧盟 27 国的数据
    https://data.eastmoney.com/cjsj/foreign_6_6.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value(
        "RPT_ECONOMICVALUE_EURO", "EMG01340964", _EURO_TRADE_BALANCE_NAME
    )


# 东方财富-欧元区-GDP 当季同比
def macro_euro_gdp_yoy_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-欧元区-GDP 非季调当季同比，数据区间从 2008 年至今年
    https://data.eastmoney.com/cjsj/foreign_6_1.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_EURO", "EMG00007355")


if __name__ == "__main__":
    macro_euro_core_hicp_mom_em_df = macro_euro_core_hicp_mom_em()
    print(macro_euro_core_hicp_mom_em_df)
    macro_euro_ecb_rate_em_df = macro_euro_ecb_rate_em()
    print(macro_euro_ecb_rate_em_df)
    macro_euro_trade_balance_em_df = macro_euro_trade_balance_em()
    print(macro_euro_trade_balance_em_df)
    macro_euro_gdp_yoy_em_df = macro_euro_gdp_yoy_em()
    print(macro_euro_gdp_yoy_em_df)
