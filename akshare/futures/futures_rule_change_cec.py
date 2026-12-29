#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/29 12:00
Desc: 中国期货交易所公告-期货交易参数变更历史
https://chinaexchangecirculars.com/zh/data/parameter-changes/
"""

import pandas as pd

from akshare.utils import http

_FIELD_MAP = {
    "margin_spec": "投机保证金",
    "margin_spec_long": "投机保证金-多头",
    "margin_spec_short": "投机保证金-空头",
    "margin_hedge": "套保保证金",
    "price_limit_up": "涨停板幅度",
    "price_limit_down": "跌停板幅度",
    "fee_open": "开仓手续费",
    "fee_close": "平仓手续费",
    "fee_close_today": "平今仓手续费",
    "trade_limit": "日内开仓限额",
}
_UNIT_MAP = {"ratio": "%", "CNY_per_lot": "元/手", "lots": "手"}
_FEE_UNIT_MAP = {**_UNIT_MAP, "ratio": "万分之"}


def futures_rule_change_cec(symbol: str = "全部") -> pd.DataFrame:
    """
    中国期货交易所公告-期货交易参数变更历史
    https://chinaexchangecirculars.com/zh/data/parameter-changes/
    :param symbol: 品种代码，不区分大小写，例如 "LC"；"全部" 返回所有品种
    :type symbol: str
    :return: 各合约保证金、涨跌停板、手续费、日内开仓限额的逐次变更
    :rtype: pandas.DataFrame
    """
    url = "https://chinaexchangecirculars.com/data/margin-limit-fee-changes.csv"
    temp_df = pd.read_csv(http.get_buffer(url))
    if symbol != "全部":
        temp_df = temp_df[temp_df["product"] == symbol.upper()]
    is_fee = temp_df["field"].str.startswith("fee_")
    for value, unit in (("old", "old_unit"), ("new", "new_unit")):
        is_ratio = temp_df[unit] == "ratio"
        # 比例统一换算：手续费为万分之几，保证金与涨跌停板为百分之几
        scale = is_fee.map({True: 10000, False: 100}).where(is_ratio, 1)
        temp_df[value] = (temp_df[value] * scale).astype("float64").round(6)
        temp_df[unit] = (
            temp_df[unit].map(_FEE_UNIT_MAP).where(is_fee, temp_df[unit].map(_UNIT_MAP))
        )
    temp_df["field"] = temp_df["field"].map(_FIELD_MAP)
    for column in ("trade_date", "previous_date"):
        temp_df[column] = pd.to_datetime(temp_df[column], errors="coerce").dt.date
    temp_df = temp_df.rename(
        columns={
            "trade_date": "交易日期",
            "previous_date": "对比日期",
            "exchange": "交易所",
            "product": "品种代码",
            "contract": "合约代码",
            "field": "参数",
            "old": "变更前",
            "old_unit": "变更前单位",
            "new": "变更后",
            "new_unit": "变更后单位",
        }
    )
    return temp_df[
        [
            "交易日期",
            "对比日期",
            "交易所",
            "品种代码",
            "合约代码",
            "参数",
            "变更前",
            "变更前单位",
            "变更后",
            "变更后单位",
        ]
    ].reset_index(drop=True)


if __name__ == "__main__":
    futures_rule_change_cec_df = futures_rule_change_cec(symbol="PG")
    print(futures_rule_change_cec_df)
