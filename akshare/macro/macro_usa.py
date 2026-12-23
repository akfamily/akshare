#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2024/4/4 18:00
Desc: 金十数据中心-经济指标-美国
https://datacenter.jin10.com/economic
"""

import time

import pandas as pd

from akshare.macro._em_economic import fetch_em_economic_value
from akshare.utils import http


# 东方财富-美国-未决房屋销售月率
def macro_usa_pending_home_sales_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-未决房屋销售月率
    https://data.eastmoney.com/cjsj/foreign_0_5.html
    :return: 未决房屋销售月率
    :rtype: pandas.DataFrame
    """
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "reportName": "RPT_ECONOMICVALUE_USA",
        "columns": "ALL",
        "filter": '(INDICATOR_ID="EMG00342249")',
        "pageNumber": "1",
        "pageSize": "2000",
        "sortColumns": "REPORT_DATE",
        "sortTypes": "-1",
        "source": "WEB",
        "client": "WEB",
        "p": "1",
        "pageNo": "1",
        "pageNum": "1",
    }
    r = http.get(url, params=params)
    data_json = r.json()
    rows = (data_json.get("result") or {}).get("data") or []
    if not rows:
        return pd.DataFrame(
            columns=[
                "时间",
                "前值",
                "现值",
                "发布日期",
            ]
        )
    temp_df = pd.DataFrame(rows)
    temp_df = temp_df.rename(
        columns={
            "REPORT_DATE_CH": "时间",
            "PUBLISH_DATE": "发布日期",
            "VALUE": "现值",
            "PRE_VALUE": "前值",
        }
    )
    temp_df = temp_df[
        [
            "时间",
            "前值",
            "现值",
            "发布日期",
        ]
    ]
    temp_df["前值"] = pd.to_numeric(temp_df["前值"], errors="coerce")
    temp_df["现值"] = pd.to_numeric(temp_df["现值"], errors="coerce")
    temp_df["发布日期"] = pd.to_datetime(temp_df["发布日期"], errors="coerce").dt.date
    return temp_df


# 东方财富-经济指标-美国-物价水平-美国核心CPI月率报告
def macro_usa_cpi_yoy() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-CPI年率，数据区间从 2008-至今
    https://data.eastmoney.com/cjsj/foreign_0_12.html
    :return: 美国 CPI 年率报告
    :rtype: pandas.DataFrame
    """
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "reportName": "RPT_ECONOMICVALUE_USA",
        "columns": "ALL",
        "filter": '(INDICATOR_ID="EMG00000733")',
        "sortColumns": "REPORT_DATE",
        "sortTypes": "-1",
        "source": "WEB",
        "client": "WEB",
    }
    r = http.get(url, params=params)
    data_json = r.json()
    data_list = (data_json.get("result") or {}).get("data") or []
    if not data_list:
        return pd.DataFrame(columns=["时间", "发布日期", "现值", "前值"])
    temp_df = pd.DataFrame(
        data_list, columns=["REPORT_DATE", "PUBLISH_DATE", "VALUE", "PRE_VALUE"]
    )
    temp_df = temp_df.rename(
        columns={
            "REPORT_DATE": "时间",
            "PUBLISH_DATE": "发布日期",
            "VALUE": "现值",
            "PRE_VALUE": "前值",
        }
    )
    temp_df["时间"] = pd.to_datetime(temp_df["时间"], errors="coerce").dt.date
    temp_df["发布日期"] = pd.to_datetime(temp_df["发布日期"], errors="coerce").dt.date
    temp_df["前值"] = pd.to_numeric(temp_df["前值"], errors="coerce")
    temp_df["现值"] = pd.to_numeric(temp_df["现值"], errors="coerce")
    temp_df = temp_df.sort_values(by=["时间"], ignore_index=True)
    return temp_df


# 金十数据中心-经济指标-美国-其他-美国原油产量报告
def macro_usa_crude_production() -> pd.DataFrame:
    """
    美国原油产量报告，数据区间从 19830107-至今
    https://datacenter.jin10.com/reportType/dc_eia_crude_oil_produce
    :return: 美国原油产量报告
    :rtype: pandas.DataFrame
    """
    t = time.time()
    params = {"_": t}
    res = http.get(
        url="https://cdn.jin10.com/data_center/reports/usa_oil.json", params=params
    )
    temp_df = pd.DataFrame(res.json().get("values")).T
    big_df = pd.DataFrame()
    big_df["美国国内原油总量-产量"] = temp_df["美国国内原油总量"].apply(lambda x: x[0])
    big_df["美国国内原油总量-变化"] = temp_df["美国国内原油总量"].apply(lambda x: x[1])
    big_df["美国本土48州原油产量-产量"] = temp_df["美国本土48州原油产量"].apply(
        lambda x: x[0]
    )
    big_df["美国本土48州原油产量-变化"] = temp_df["美国本土48州原油产量"].apply(
        lambda x: x[1]
    )
    big_df["美国阿拉斯加州原油产量-产量"] = temp_df["美国阿拉斯加州原油产量"].apply(
        lambda x: x[0]
    )
    big_df["美国阿拉斯加州原油产量-变化"] = temp_df["美国阿拉斯加州原油产量"].apply(
        lambda x: x[1]
    )
    big_df = big_df.astype("float")
    big_df = big_df.reset_index()
    big_df = big_df.rename(columns={"index": "日期"})
    big_df = big_df.sort_values(by=["日期"], ignore_index=True)
    return big_df


# 东方财富经济数据一览-美国宏观指标的函数清单，供测试核对
_USA_INDICATORS = (
    "macro_usa_ism_pmi_em",
    "macro_usa_ism_services_pmi_em",
    "macro_usa_non_farm_em",
    "macro_usa_trade_balance_em",
    "macro_usa_unemployment_rate_em",
    "macro_usa_ppi_mom_em",
    "macro_usa_core_ppi_mom_em",
    "macro_usa_core_ppi_yoy_em",
    "macro_usa_retail_sales_ex_auto_mom_em",
    "macro_usa_retail_sales_mom_em",
    "macro_usa_cpi_mom_em",
    "macro_usa_core_cpi_mom_em",
    "macro_usa_core_cpi_yoy_em",
    "macro_usa_housing_starts_em",
    "macro_usa_michigan_consumer_sentiment_em",
    "macro_usa_existing_home_sales_em",
    "macro_usa_durable_goods_orders_mom_em",
    "macro_usa_cb_consumer_confidence_em",
    "macro_usa_gdp_mom_em",
    "macro_usa_fed_funds_target_upper_em",
    "macro_usa_fed_funds_target_lower_em",
)


# 东方财富-经济数据一览-美国-ISM 制造业 PMI（季调）
def macro_usa_ism_pmi_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-ISM 制造业 PMI（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_0.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00002790")


# 东方财富-经济数据一览-美国-ISM 服务业 PMI（季调）
def macro_usa_ism_services_pmi_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-ISM 服务业 PMI（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_1.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00002791")


# 东方财富-经济数据一览-美国-新增非农就业人数（季调）
def macro_usa_non_farm_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-新增非农就业人数（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_2.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00152118")


# 东方财富-经济数据一览-美国-贸易差额（季调）
def macro_usa_trade_balance_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-贸易差额（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_3.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00000700")


# 东方财富-经济数据一览-美国-失业率（季调）
def macro_usa_unemployment_rate_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-失业率（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_4.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00001039")


# 东方财富-经济数据一览-美国-PPI 环比（季调）
def macro_usa_ppi_mom_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-PPI 环比（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_6.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00177897")


# 东方财富-经济数据一览-美国-核心 PPI 环比（季调）
def macro_usa_core_ppi_mom_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-核心 PPI 环比（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_7.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00177909")


# 东方财富-经济数据一览-美国-核心 PPI 同比（非季调）
def macro_usa_core_ppi_yoy_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-核心 PPI 同比（非季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_8.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00177799")


# 东方财富-经济数据一览-美国-核心零售销售环比（季调）
def macro_usa_retail_sales_ex_auto_mom_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-核心零售销售环比（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_9.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00003722")


# 东方财富-经济数据一览-美国-零售销售环比（季调）
def macro_usa_retail_sales_mom_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-零售销售环比（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_10.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00003721")


# 东方财富-经济数据一览-美国-CPI 环比（季调）
def macro_usa_cpi_mom_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-CPI 环比（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_11.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00000770")


# 东方财富-经济数据一览-美国-核心 CPI 环比（季调）
def macro_usa_core_cpi_mom_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-核心 CPI 环比（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_13.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00000771")


# 东方财富-经济数据一览-美国-核心 CPI 同比（季调）
def macro_usa_core_cpi_yoy_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-核心 CPI 同比（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_14.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00000746")


# 东方财富-经济数据一览-美国-已开工的新建私人住宅（季调）
def macro_usa_housing_starts_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-已开工的新建私人住宅（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_15.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00003224")


# 东方财富-经济数据一览-美国-密歇根大学消费者信心指数初值
def macro_usa_michigan_consumer_sentiment_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-密歇根大学消费者信心指数初值，数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_16.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00002846")


# 东方财富-经济数据一览-美国-成屋销售（季调）
def macro_usa_existing_home_sales_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-成屋销售（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_17.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00003078")


# 东方财富-经济数据一览-美国-耐用品新增订单环比（季调）
def macro_usa_durable_goods_orders_mom_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-耐用品新增订单环比（季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_18.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00342254")


# 东方财富-经济数据一览-美国-世界大型企业联合会消费者信心指数
def macro_usa_cb_consumer_confidence_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-世界大型企业联合会消费者信心指数，数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_20.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00002847")


# 东方财富-经济数据一览-美国-GDP 环比（2017 价，季调）
def macro_usa_gdp_mom_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-GDP 环比（2017 价，季调），数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_21.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00159633")


# 东方财富-经济数据一览-美国-联邦基金利率目标上限
def macro_usa_fed_funds_target_upper_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-联邦基金利率目标上限，数据区间从 2008 年至今
    https://data.eastmoney.com/cjsj/foreign_0_22.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00342250")


# 东方财富-经济数据一览-美国-联邦基金利率目标下限
def macro_usa_fed_funds_target_lower_em() -> pd.DataFrame:
    """
    东方财富-经济数据一览-美国-联邦基金利率目标下限，数据区间从 2008 年至今（下限没有单独的网页，与上限同属一个报表）
    https://data.eastmoney.com/cjsj/foreign_0_22.html
    :return: 时间、前值、现值、发布日期
    :rtype: pandas.DataFrame
    """
    return fetch_em_economic_value("RPT_ECONOMICVALUE_USA", "EMG00358536")


if __name__ == "__main__":
    macro_usa_pending_home_sales_em_df = macro_usa_pending_home_sales_em()
    print(macro_usa_pending_home_sales_em_df)
    macro_usa_cpi_yoy_df = macro_usa_cpi_yoy()
    print(macro_usa_cpi_yoy_df)
    macro_usa_crude_production_df = macro_usa_crude_production()
    print(macro_usa_crude_production_df)
    macro_usa_ism_pmi_em_df = macro_usa_ism_pmi_em()
    print(macro_usa_ism_pmi_em_df)
    macro_usa_ism_services_pmi_em_df = macro_usa_ism_services_pmi_em()
    print(macro_usa_ism_services_pmi_em_df)
    macro_usa_non_farm_em_df = macro_usa_non_farm_em()
    print(macro_usa_non_farm_em_df)
    macro_usa_trade_balance_em_df = macro_usa_trade_balance_em()
    print(macro_usa_trade_balance_em_df)
    macro_usa_unemployment_rate_em_df = macro_usa_unemployment_rate_em()
    print(macro_usa_unemployment_rate_em_df)
    macro_usa_ppi_mom_em_df = macro_usa_ppi_mom_em()
    print(macro_usa_ppi_mom_em_df)
    macro_usa_core_ppi_mom_em_df = macro_usa_core_ppi_mom_em()
    print(macro_usa_core_ppi_mom_em_df)
    macro_usa_core_ppi_yoy_em_df = macro_usa_core_ppi_yoy_em()
    print(macro_usa_core_ppi_yoy_em_df)
    macro_usa_retail_sales_ex_auto_mom_em_df = macro_usa_retail_sales_ex_auto_mom_em()
    print(macro_usa_retail_sales_ex_auto_mom_em_df)
    macro_usa_retail_sales_mom_em_df = macro_usa_retail_sales_mom_em()
    print(macro_usa_retail_sales_mom_em_df)
    macro_usa_cpi_mom_em_df = macro_usa_cpi_mom_em()
    print(macro_usa_cpi_mom_em_df)
    macro_usa_core_cpi_mom_em_df = macro_usa_core_cpi_mom_em()
    print(macro_usa_core_cpi_mom_em_df)
    macro_usa_core_cpi_yoy_em_df = macro_usa_core_cpi_yoy_em()
    print(macro_usa_core_cpi_yoy_em_df)
    macro_usa_housing_starts_em_df = macro_usa_housing_starts_em()
    print(macro_usa_housing_starts_em_df)
    macro_usa_michigan_consumer_sentiment_em_df = (
        macro_usa_michigan_consumer_sentiment_em()
    )
    print(macro_usa_michigan_consumer_sentiment_em_df)
    macro_usa_existing_home_sales_em_df = macro_usa_existing_home_sales_em()
    print(macro_usa_existing_home_sales_em_df)
    macro_usa_durable_goods_orders_mom_em_df = macro_usa_durable_goods_orders_mom_em()
    print(macro_usa_durable_goods_orders_mom_em_df)
    macro_usa_cb_consumer_confidence_em_df = macro_usa_cb_consumer_confidence_em()
    print(macro_usa_cb_consumer_confidence_em_df)
    macro_usa_gdp_mom_em_df = macro_usa_gdp_mom_em()
    print(macro_usa_gdp_mom_em_df)
    macro_usa_fed_funds_target_upper_em_df = macro_usa_fed_funds_target_upper_em()
    print(macro_usa_fed_funds_target_upper_em_df)
    macro_usa_fed_funds_target_lower_em_df = macro_usa_fed_funds_target_lower_em()
    print(macro_usa_fed_funds_target_lower_em_df)
