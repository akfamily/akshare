#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2025/1/13 22:30
Desc: 东方财富网-数据中心-大宗交易-市场统计
https://data.eastmoney.com/dzjy/
"""

import pandas as pd

from akshare.exceptions import APIError, InvalidParameterError
from akshare.utils import http


def stock_dzjy_sctj() -> pd.DataFrame:
    """
    东方财富网-数据中心-大宗交易-市场统计
    https://data.eastmoney.com/dzjy/dzjy_sctj.html
    :return: 市场统计表
    :rtype: pandas.DataFrame
    """
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "TRADE_DATE",
        "sortTypes": "-1",
        "pageSize": "500",
        "pageNumber": "1",
        "reportName": "PRT_BLOCKTRADE_MARKET_STA",
        "columns": "TRADE_DATE,SZ_INDEX,SZ_CHANGE_RATE,BLOCKTRADE_DEAL_AMT,PREMIUM_DEAL_AMT,"
        "PREMIUM_RATIO,DISCOUNT_DEAL_AMT,DISCOUNT_RATIO",
        "source": "WEB",
        "client": "WEB",
    }
    r = http.get(url, params=params)
    data_json = r.json()
    total_page = int((data_json.get("result") or {}).get("pages") or 0)
    big_df = pd.DataFrame()
    for page in range(1, total_page + 1):
        params.update({"pageNumber": page})
        r = http.get(url, params=params)
        data_json = r.json()
        temp_df = pd.DataFrame((data_json.get("result") or {}).get("data") or [])
        big_df = pd.concat(objs=[big_df, temp_df], ignore_index=True)
    if big_df.empty:
        return pd.DataFrame(
            columns=[
                "序号",
                "交易日期",
                "上证指数",
                "上证指数涨跌幅",
                "大宗交易成交总额",
                "溢价成交总额",
                "溢价成交总额占比",
                "折价成交总额",
                "折价成交总额占比",
            ]
        )
    big_df = big_df.reset_index()
    big_df["index"] = big_df["index"] + 1
    big_df = big_df.rename(
        columns={
            "index": "序号",
            "TRADE_DATE": "交易日期",
            "SZ_INDEX": "上证指数",
            "SZ_CHANGE_RATE": "上证指数涨跌幅",
            "BLOCKTRADE_DEAL_AMT": "大宗交易成交总额",
            "PREMIUM_DEAL_AMT": "溢价成交总额",
            "PREMIUM_RATIO": "溢价成交总额占比",
            "DISCOUNT_DEAL_AMT": "折价成交总额",
            "DISCOUNT_RATIO": "折价成交总额占比",
        }
    )
    big_df = big_df[
        [
            "序号",
            "交易日期",
            "上证指数",
            "上证指数涨跌幅",
            "大宗交易成交总额",
            "溢价成交总额",
            "溢价成交总额占比",
            "折价成交总额",
            "折价成交总额占比",
        ]
    ]
    big_df["交易日期"] = pd.to_datetime(big_df["交易日期"], errors="coerce").dt.date
    big_df["上证指数"] = pd.to_numeric(big_df["上证指数"], errors="coerce")
    big_df["上证指数涨跌幅"] = pd.to_numeric(big_df["上证指数涨跌幅"], errors="coerce")
    big_df["大宗交易成交总额"] = pd.to_numeric(
        big_df["大宗交易成交总额"], errors="coerce"
    )
    big_df["溢价成交总额"] = pd.to_numeric(big_df["溢价成交总额"], errors="coerce")
    big_df["溢价成交总额占比"] = pd.to_numeric(
        big_df["溢价成交总额占比"], errors="coerce"
    )
    big_df["折价成交总额"] = pd.to_numeric(big_df["折价成交总额"], errors="coerce")
    big_df["折价成交总额占比"] = pd.to_numeric(
        big_df["折价成交总额占比"], errors="coerce"
    )
    return big_df


def stock_dzjy_mrmx(
    symbol: str = "基金", start_date: str = "20261113", end_date: str = "20261113"
) -> pd.DataFrame:
    """
    东方财富网-数据中心-大宗交易-每日明细
    https://data.eastmoney.com/dzjy/dzjy_mrmx.html
    :param symbol: choice of {'A股', 'B股', '基金', '债券'}
    :type symbol: str
    :param start_date: 开始日期
    :type start_date: str
    :param end_date: 结束日期
    :type end_date: str
    :return: 每日明细
    :rtype: pandas.DataFrame
    """
    symbol_map = {
        "A股": "1",
        "B股": "2",
        "基金": "3",
        "债券": "4",
    }
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "SECURITY_CODE",
        "sortTypes": "1",
        "pageSize": "5000",
        "pageNumber": "1",
        "reportName": "RPT_DATA_BLOCKTRADE",
        "columns": "TRADE_DATE,SECURITY_CODE,SECUCODE,SECURITY_NAME_ABBR,CHANGE_RATE,CLOSE_PRICE,"
        "DEAL_PRICE,PREMIUM_RATIO,DEAL_VOLUME,DEAL_AMT,TURNOVER_RATE,BUYER_NAME,SELLER_NAME,"
        "CHANGE_RATE_1DAYS,CHANGE_RATE_5DAYS,CHANGE_RATE_10DAYS,CHANGE_RATE_20DAYS,BUYER_CODE,SELLER_CODE",
        "source": "WEB",
        "client": "WEB",
        "filter": f"""(SECURITY_TYPE_WEB={symbol_map[symbol]})(TRADE_DATE>=
        '{"-".join([start_date[:4], start_date[4:6], start_date[6:]])}')(TRADE_DATE<=
        '{"-".join([end_date[:4], end_date[4:6], end_date[6:]])}')""",
    }
    r = http.get(url, params=params)
    data_json = r.json()
    result = data_json.get("result") or {}
    if not result.get("data"):
        if symbol in {"A股"}:
            columns = [
                "序号",
                "交易日期",
                "证券代码",
                "证券简称",
                "涨跌幅",
                "收盘价",
                "成交价",
                "折溢率",
                "成交量",
                "成交额",
                "成交额/流通市值",
                "买方营业部",
                "卖方营业部",
            ]
        else:
            columns = [
                "序号",
                "交易日期",
                "证券代码",
                "证券简称",
                "成交价",
                "成交量",
                "成交额",
                "买方营业部",
                "卖方营业部",
            ]
        return pd.DataFrame(columns=columns)
    temp_df = pd.DataFrame(result["data"])
    temp_df = temp_df.reset_index()
    temp_df["index"] = temp_df.index + 1
    if symbol in {"A股"}:
        temp_df.columns = [
            "序号",
            "交易日期",
            "证券代码",
            "-",
            "证券简称",
            "涨跌幅",
            "收盘价",
            "成交价",
            "折溢率",
            "成交量",
            "成交额",
            "成交额/流通市值",
            "买方营业部",
            "卖方营业部",
            "_",
            "_",
            "_",
            "_",
            "_",
            "_",
        ]
        temp_df["交易日期"] = pd.to_datetime(
            temp_df["交易日期"], errors="coerce"
        ).dt.date
        temp_df = temp_df[
            [
                "序号",
                "交易日期",
                "证券代码",
                "证券简称",
                "涨跌幅",
                "收盘价",
                "成交价",
                "折溢率",
                "成交量",
                "成交额",
                "成交额/流通市值",
                "买方营业部",
                "卖方营业部",
            ]
        ]
        temp_df["涨跌幅"] = pd.to_numeric(temp_df["涨跌幅"], errors="coerce")
        temp_df["收盘价"] = pd.to_numeric(temp_df["收盘价"], errors="coerce")
        temp_df["成交价"] = pd.to_numeric(temp_df["成交价"], errors="coerce")
        temp_df["折溢率"] = pd.to_numeric(temp_df["折溢率"], errors="coerce")
        temp_df["成交量"] = pd.to_numeric(temp_df["成交量"], errors="coerce")
        temp_df["成交额"] = pd.to_numeric(temp_df["成交额"], errors="coerce")
        temp_df["成交额/流通市值"] = pd.to_numeric(
            temp_df["成交额/流通市值"], errors="coerce"
        )
    if symbol in {"B股", "基金", "债券"}:
        temp_df = temp_df.rename(
            columns={
                "index": "序号",
                "TRADE_DATE": "交易日期",
                "SECURITY_CODE": "证券代码",
                "SECURITY_NAME_ABBR": "证券简称",
                "DEAL_PRICE": "成交价",
                "DEAL_VOLUME": "成交量",
                "DEAL_AMT": "成交额",
                "BUYER_NAME": "买方营业部",
                "SELLER_NAME": "卖方营业部",
            }
        )
        temp_df = temp_df[
            [
                "序号",
                "交易日期",
                "证券代码",
                "证券简称",
                "成交价",
                "成交量",
                "成交额",
                "买方营业部",
                "卖方营业部",
            ]
        ]
        temp_df["交易日期"] = pd.to_datetime(
            temp_df["交易日期"], errors="coerce"
        ).dt.date
        temp_df = temp_df[
            [
                "序号",
                "交易日期",
                "证券代码",
                "证券简称",
                "成交价",
                "成交量",
                "成交额",
                "买方营业部",
                "卖方营业部",
            ]
        ]
        temp_df["成交价"] = pd.to_numeric(temp_df["成交价"], errors="coerce")
        temp_df["成交量"] = pd.to_numeric(temp_df["成交量"], errors="coerce")
        temp_df["成交额"] = pd.to_numeric(temp_df["成交额"], errors="coerce")
    return temp_df


def stock_dzjy_detail_em(symbol: str = "601318") -> pd.DataFrame:
    """
    东方财富网-数据中心-大宗交易-个股大宗交易明细
    https://data.eastmoney.com/dzjy/detail/601318.html
    :param symbol: 6 位证券代码，如 601318；A 股、B 股、基金的代码均可，北交所暂未提供数据
    :type symbol: str
    :return: 指定证券的全部大宗交易记录，同一交易日的多笔成交各占一行
    :rtype: pandas.DataFrame
    """
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "TRADE_DATE",
        "sortTypes": "1",
        "pageSize": "5000",
        "pageNumber": "1",
        "reportName": "RPT_DATA_BLOCKTRADE",
        "columns": "TRADE_DATE,SECURITY_CODE,SECURITY_NAME_ABBR,CHANGE_RATE,CLOSE_PRICE,"
        "DEAL_PRICE,PREMIUM_RATIO,DEAL_VOLUME,DEAL_AMT,TURNOVER_RATE,BUYER_NAME,SELLER_NAME",
        "source": "WEB",
        "client": "WEB",
        "filter": f'(SECURITY_CODE="{symbol}")',
    }

    def fetch_page(page: int) -> tuple[list, int, int]:
        params["pageNumber"] = str(page)
        response = http.get(url, params=params)
        info = f"东方财富 {symbol} 大宗交易第 {page} 页"
        status = response.status_code
        if not 200 <= status < 300:
            raise APIError(f"{info}请求失败", status_code=status)
        try:
            payload = response.json()
        except ValueError as exc:
            raise APIError(f"{info}返回的不是有效 JSON", status_code=status) from exc
        if not isinstance(payload, dict):
            raise APIError(f"{info}返回格式无效", status_code=status)
        code = payload.get("code")
        if page == 1 and code == 9201:
            # 数据中心的 9201 表示查询条件下确实没有数据。
            raise InvalidParameterError(
                f"东方财富没有 {symbol} 的大宗交易记录，请检查证券代码；北交所的证券暂未提供"
            )
        if payload.get("success") is not True:
            raise APIError(
                f"{info}查询失败（代码：{code}，上游提示：{payload.get('message')}）",
                status_code=status,
            )
        result = payload.get("result")
        if not isinstance(result, dict):
            raise APIError(f"{info}缺少分页数据", status_code=status)
        try:
            pages, count = int(result["pages"]), int(result["count"])
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            raise APIError(f"{info}缺少有效分页信息", status_code=status) from exc
        rows = result.get("data")
        if page == 1 and count == 0 and (rows is None or rows == []):
            raise InvalidParameterError(
                f"东方财富没有 {symbol} 的大宗交易记录，请检查证券代码；北交所的证券暂未提供"
            )
        if pages <= 0 or count <= 0 or not isinstance(rows, list) or not rows:
            raise APIError(f"{info}没有有效记录，无法完成分页", status_code=status)
        return rows, pages, count

    rows, total_pages, expected_count = fetch_page(1)
    deals = list(rows)
    for page in range(2, total_pages + 1):
        rows, pages, count = fetch_page(page)
        if pages != total_pages or count != expected_count:
            raise APIError(
                f"东方财富 {symbol} 大宗交易第 {page} 页的总数或总页数发生变化"
            )
        deals.extend(rows)
    if len(deals) != expected_count:
        raise APIError(
            f"东方财富 {symbol} 大宗交易预计 {expected_count} 条，实际收到 {len(deals)} 条，"
            "无法返回完整记录"
        )
    big_df = pd.DataFrame(deals)
    big_df = big_df.rename(
        columns={
            "TRADE_DATE": "交易日期",
            "SECURITY_CODE": "证券代码",
            "SECURITY_NAME_ABBR": "证券简称",
            "CHANGE_RATE": "涨跌幅",
            "CLOSE_PRICE": "收盘价",
            "DEAL_PRICE": "成交价",
            "PREMIUM_RATIO": "折溢率",
            "DEAL_VOLUME": "成交量",
            "DEAL_AMT": "成交额",
            "TURNOVER_RATE": "成交额/流通市值",
            "BUYER_NAME": "买方营业部",
            "SELLER_NAME": "卖方营业部",
        }
    )
    big_df = big_df[
        [
            "交易日期",
            "证券代码",
            "证券简称",
            "涨跌幅",
            "收盘价",
            "成交价",
            "折溢率",
            "成交量",
            "成交额",
            "成交额/流通市值",
            "买方营业部",
            "卖方营业部",
        ]
    ]
    big_df["交易日期"] = pd.to_datetime(big_df["交易日期"], errors="coerce").dt.date
    big_df = big_df.sort_values("交易日期", kind="stable").reset_index(drop=True)
    big_df.insert(0, "序号", big_df.index + 1)
    for column in [
        "涨跌幅",
        "收盘价",
        "成交价",
        "折溢率",
        "成交量",
        "成交额",
        "成交额/流通市值",
    ]:
        # 统一为 float64：各证券的成交额可能被上游给成整数
        big_df[column] = pd.to_numeric(big_df[column], errors="coerce").astype("float")
    return big_df


def stock_dzjy_mrtj(
    start_date: str = "20261113", end_date: str = "20261113"
) -> pd.DataFrame:
    """
    东方财富网-数据中心-大宗交易-每日统计
    https://data.eastmoney.com/dzjy/dzjy_mrtj.html
    :param start_date: 开始日期
    :type start_date: str
    :param end_date: 结束日期
    :type end_date: str
    :return: 每日统计
    :rtype: pandas.DataFrame
    """
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "TURNOVERRATE",
        "sortTypes": "-1",
        "pageSize": "5000",
        "pageNumber": "1",
        "reportName": "RPT_BLOCKTRADE_STA",
        "columns": "TRADE_DATE,SECURITY_CODE,SECUCODE,SECURITY_NAME_ABBR,CHANGE_RATE,"
        "CLOSE_PRICE,AVERAGE_PRICE,PREMIUM_RATIO,DEAL_NUM,VOLUME,DEAL_AMT,"
        "TURNOVERRATE,D1_CLOSE_ADJCHRATE,D5_CLOSE_ADJCHRATE,D10_CLOSE_ADJCHRATE,D20_CLOSE_ADJCHRATE",
        "source": "WEB",
        "client": "WEB",
        "filter": f"(TRADE_DATE>='{'-'.join([start_date[:4], start_date[4:6], start_date[6:]])}')(TRADE_DATE<="
        f"'{'-'.join([end_date[:4], end_date[4:6], end_date[6:]])}')",
    }
    r = http.get(url, params=params)
    data_json = r.json()
    result = data_json.get("result") or {}
    if not result.get("data"):
        return pd.DataFrame(
            columns=[
                "序号",
                "交易日期",
                "证券代码",
                "证券简称",
                "涨跌幅",
                "收盘价",
                "成交价",
                "折溢率",
                "成交笔数",
                "成交总量",
                "成交总额",
                "成交总额/流通市值",
            ]
        )
    temp_df = pd.DataFrame(result["data"])
    temp_df = temp_df.reset_index()
    temp_df["index"] = temp_df.index + 1
    temp_df = temp_df.rename(
        columns={
            "index": "序号",
            "TRADE_DATE": "交易日期",
            "SECURITY_CODE": "证券代码",
            "SECURITY_NAME_ABBR": "证券简称",
            "CHANGE_RATE": "涨跌幅",
            "CLOSE_PRICE": "收盘价",
            "AVERAGE_PRICE": "成交价",
            "PREMIUM_RATIO": "折溢率",
            "DEAL_NUM": "成交笔数",
            "VOLUME": "成交总量",
            "DEAL_AMT": "成交总额",
            "TURNOVERRATE": "成交总额/流通市值",
        }
    )
    temp_df = temp_df[
        [
            "序号",
            "交易日期",
            "证券代码",
            "证券简称",
            "涨跌幅",
            "收盘价",
            "成交价",
            "折溢率",
            "成交笔数",
            "成交总量",
            "成交总额",
            "成交总额/流通市值",
        ]
    ]
    temp_df["交易日期"] = pd.to_datetime(temp_df["交易日期"], errors="coerce").dt.date
    temp_df = temp_df[
        [
            "序号",
            "交易日期",
            "证券代码",
            "证券简称",
            "涨跌幅",
            "收盘价",
            "成交价",
            "折溢率",
            "成交笔数",
            "成交总量",
            "成交总额",
            "成交总额/流通市值",
        ]
    ]
    temp_df["涨跌幅"] = pd.to_numeric(temp_df["涨跌幅"], errors="coerce")
    temp_df["收盘价"] = pd.to_numeric(temp_df["收盘价"], errors="coerce")
    temp_df["成交价"] = pd.to_numeric(temp_df["成交价"], errors="coerce")
    temp_df["折溢率"] = pd.to_numeric(temp_df["折溢率"], errors="coerce")
    temp_df["成交笔数"] = pd.to_numeric(temp_df["成交笔数"], errors="coerce")
    temp_df["成交总量"] = pd.to_numeric(temp_df["成交总量"], errors="coerce")
    temp_df["成交总额"] = pd.to_numeric(temp_df["成交总额"], errors="coerce")
    temp_df["成交总额/流通市值"] = pd.to_numeric(
        temp_df["成交总额/流通市值"], errors="coerce"
    )
    return temp_df


def stock_dzjy_hygtj(symbol: str = "近三月") -> pd.DataFrame:
    """
    东方财富网-数据中心-大宗交易-活跃 A 股统计
    https://data.eastmoney.com/dzjy/dzjy_hygtj.html
    :param symbol: choice of {'近一月', '近三月', '近六月', '近一年'}
    :type symbol: str
    :return: 活跃 A 股统计
    :rtype: pandas.DataFrame
    """
    period_map = {
        "近一月": "1",
        "近三月": "3",
        "近六月": "6",
        "近一年": "12",
    }
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "DEAL_NUM,SECURITY_CODE",
        "sortTypes": "-1,-1",
        "pageSize": "5000",
        "pageNumber": "1",
        "reportName": "RPT_BLOCKTRADE_ACSTA",
        "columns": "SECURITY_CODE,SECUCODE,SECURITY_NAME_ABBR,CLOSE_PRICE,CHANGE_RATE,TRADE_DATE,"
        "DEAL_AMT,PREMIUM_RATIO,SUM_TURNOVERRATE,DEAL_NUM,PREMIUM_TIMES,DISCOUNT_TIMES,"
        "D1_AVG_ADJCHRATE,D5_AVG_ADJCHRATE,D10_AVG_ADJCHRATE,D20_AVG_ADJCHRATE,DATE_TYPE_CODE",
        "source": "WEB",
        "client": "WEB",
        "filter": f"(DATE_TYPE_CODE={period_map[symbol]})",
    }
    r = http.get(url, params=params)
    data_json = r.json()
    total_page = int((data_json.get("result") or {}).get("pages") or 0)
    big_df = pd.DataFrame()
    for page in range(1, total_page + 1):
        params.update({"pageNumber": page})
        r = http.get(url, params=params)
        data_json = r.json()
        temp_df = pd.DataFrame((data_json.get("result") or {}).get("data") or [])
        big_df = pd.concat(objs=[big_df, temp_df], ignore_index=True)
    if big_df.empty:
        return pd.DataFrame(
            columns=[
                "序号",
                "证券代码",
                "证券简称",
                "最新价",
                "涨跌幅",
                "最近上榜日",
                "上榜次数-总计",
                "上榜次数-溢价",
                "上榜次数-折价",
                "总成交额",
                "折溢率",
                "成交总额/流通市值",
                "上榜日后平均涨跌幅-1日",
                "上榜日后平均涨跌幅-5日",
                "上榜日后平均涨跌幅-10日",
                "上榜日后平均涨跌幅-20日",
            ]
        )
    big_df = big_df.reset_index()
    big_df["index"] = big_df.index + 1
    big_df = big_df.rename(
        columns={
            "index": "序号",
            "SECURITY_CODE": "证券代码",
            "SECURITY_NAME_ABBR": "证券简称",
            "CLOSE_PRICE": "最新价",
            "CHANGE_RATE": "涨跌幅",
            "TRADE_DATE": "最近上榜日",
            "DEAL_AMT": "总成交额",
            "PREMIUM_RATIO": "折溢率",
            "SUM_TURNOVERRATE": "成交总额/流通市值",
            "DEAL_NUM": "上榜次数-总计",
            "PREMIUM_TIMES": "上榜次数-溢价",
            "DISCOUNT_TIMES": "上榜次数-折价",
            "D1_AVG_ADJCHRATE": "上榜日后平均涨跌幅-1日",
            "D5_AVG_ADJCHRATE": "上榜日后平均涨跌幅-5日",
            "D10_AVG_ADJCHRATE": "上榜日后平均涨跌幅-10日",
            "D20_AVG_ADJCHRATE": "上榜日后平均涨跌幅-20日",
        }
    )
    big_df = big_df[
        [
            "序号",
            "证券代码",
            "证券简称",
            "最新价",
            "涨跌幅",
            "最近上榜日",
            "上榜次数-总计",
            "上榜次数-溢价",
            "上榜次数-折价",
            "总成交额",
            "折溢率",
            "成交总额/流通市值",
            "上榜日后平均涨跌幅-1日",
            "上榜日后平均涨跌幅-5日",
            "上榜日后平均涨跌幅-10日",
            "上榜日后平均涨跌幅-20日",
        ]
    ]
    big_df["最近上榜日"] = pd.to_datetime(big_df["最近上榜日"], errors="coerce").dt.date
    big_df["最新价"] = pd.to_numeric(big_df["最新价"], errors="coerce")
    big_df["涨跌幅"] = pd.to_numeric(big_df["涨跌幅"], errors="coerce")
    big_df["上榜次数-总计"] = pd.to_numeric(big_df["上榜次数-总计"], errors="coerce")
    big_df["上榜次数-溢价"] = pd.to_numeric(big_df["上榜次数-溢价"], errors="coerce")
    big_df["上榜次数-折价"] = pd.to_numeric(big_df["上榜次数-折价"], errors="coerce")
    big_df["总成交额"] = pd.to_numeric(big_df["总成交额"], errors="coerce")
    big_df["折溢率"] = pd.to_numeric(big_df["折溢率"], errors="coerce")
    big_df["成交总额/流通市值"] = pd.to_numeric(
        big_df["成交总额/流通市值"], errors="coerce"
    )
    big_df["上榜日后平均涨跌幅-1日"] = pd.to_numeric(
        big_df["上榜日后平均涨跌幅-1日"], errors="coerce"
    )
    big_df["上榜日后平均涨跌幅-5日"] = pd.to_numeric(
        big_df["上榜日后平均涨跌幅-5日"], errors="coerce"
    )
    big_df["上榜日后平均涨跌幅-10日"] = pd.to_numeric(
        big_df["上榜日后平均涨跌幅-10日"], errors="coerce"
    )
    big_df["上榜日后平均涨跌幅-20日"] = pd.to_numeric(
        big_df["上榜日后平均涨跌幅-20日"], errors="coerce"
    )
    return big_df


def stock_dzjy_hyyybtj(symbol: str = "近3日") -> pd.DataFrame:
    """
    东方财富网-数据中心-大宗交易-活跃营业部统计
    https://data.eastmoney.com/dzjy/dzjy_hyyybtj.html
    :param symbol: choice of {'当前交易日', '近3日', '近5日', '近10日', '近30日'}
    :type symbol: str
    :return: 活跃营业部统计
    :rtype: pandas.DataFrame
    """
    period_map = {
        "当前交易日": "1",
        "近3日": "3",
        "近5日": "5",
        "近10日": "10",
        "近30日": "30",
    }
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "BUYER_NUM,TOTAL_BUYAMT",
        "sortTypes": "-1,-1",
        "pageSize": "5000",
        "pageNumber": "1",
        "reportName": "RPT_BLOCKTRADE_OPERATEDEPTSTATISTICS",
        "columns": "OPERATEDEPT_CODE,OPERATEDEPT_NAME,ONLIST_DATE,STOCK_DETAILS,"
        "BUYER_NUM,SELLER_NUM,TOTAL_BUYAMT,TOTAL_SELLAMT,TOTAL_NETAMT,N_DATE",
        "source": "WEB",
        "client": "WEB",
        "filter": f"(N_DATE=-{period_map[symbol]})",
    }
    r = http.get(url, params=params)
    data_json = r.json()
    total_page = int((data_json.get("result") or {}).get("pages") or 0)
    big_df = pd.DataFrame()
    for page in range(1, total_page + 1):
        params.update({"pageNumber": page})
        r = http.get(url, params=params)
        data_json = r.json()
        temp_df = pd.DataFrame((data_json.get("result") or {}).get("data") or [])
        big_df = pd.concat(objs=[big_df, temp_df], ignore_index=True)
    if big_df.empty:
        return pd.DataFrame(
            columns=[
                "序号",
                "最近上榜日",
                "营业部名称",
                "次数总计-买入",
                "次数总计-卖出",
                "成交金额统计-买入",
                "成交金额统计-卖出",
                "成交金额统计-净买入额",
                "买入的股票",
            ]
        )
    big_df = big_df.reset_index()
    big_df["index"] = big_df.index + 1
    big_df = big_df.rename(
        columns={
            "index": "序号",
            "OPERATEDEPT_NAME": "营业部名称",
            "ONLIST_DATE": "最近上榜日",
            "STOCK_DETAILS": "买入的股票",
            "BUYER_NUM": "次数总计-买入",
            "SELLER_NUM": "次数总计-卖出",
            "TOTAL_BUYAMT": "成交金额统计-买入",
            "TOTAL_SELLAMT": "成交金额统计-卖出",
            "TOTAL_NETAMT": "成交金额统计-净买入额",
        }
    )
    big_df = big_df[
        [
            "序号",
            "最近上榜日",
            "营业部名称",
            "次数总计-买入",
            "次数总计-卖出",
            "成交金额统计-买入",
            "成交金额统计-卖出",
            "成交金额统计-净买入额",
            "买入的股票",
        ]
    ]
    big_df["最近上榜日"] = pd.to_datetime(big_df["最近上榜日"], errors="coerce").dt.date
    big_df["次数总计-买入"] = pd.to_numeric(big_df["次数总计-买入"], errors="coerce")
    big_df["次数总计-卖出"] = pd.to_numeric(big_df["次数总计-卖出"], errors="coerce")
    big_df["成交金额统计-买入"] = pd.to_numeric(
        big_df["成交金额统计-买入"], errors="coerce"
    )
    big_df["成交金额统计-卖出"] = pd.to_numeric(
        big_df["成交金额统计-卖出"], errors="coerce"
    )
    big_df["成交金额统计-净买入额"] = pd.to_numeric(
        big_df["成交金额统计-净买入额"], errors="coerce"
    )
    return big_df


def stock_dzjy_yybph(symbol: str = "近三月") -> pd.DataFrame:
    """
    东方财富网-数据中心-大宗交易-营业部排行
    https://data.eastmoney.com/dzjy/dzjy_yybph.html
    :param symbol: choice of {'近一月', '近三月', '近六月', '近一年'}
    :type symbol: str
    :return: 营业部排行
    :rtype: pandas.DataFrame
    """
    period_map = {
        "近一月": "30",
        "近三月": "90",
        "近六月": "180",
        "近一年": "360",
    }
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "D5_BUYER_NUM,D1_AVERAGE_INCREASE",
        "sortTypes": "-1,-1",
        "pageSize": "5000",
        "pageNumber": "1",
        "reportName": "RPT_BLOCKTRADE_OPERATEDEPT_RANK",
        "columns": "OPERATEDEPT_CODE,OPERATEDEPT_NAME,D1_BUYER_NUM,D1_AVERAGE_INCREASE,"
        "D1_RISE_PROBABILITY,D5_BUYER_NUM,D5_AVERAGE_INCREASE,D5_RISE_PROBABILITY,"
        "D10_BUYER_NUM,D10_AVERAGE_INCREASE,D10_RISE_PROBABILITY,D20_BUYER_NUM,"
        "D20_AVERAGE_INCREASE,D20_RISE_PROBABILITY,N_DATE,RELATED_ORG_CODE",
        "source": "WEB",
        "client": "WEB",
        "filter": f"(N_DATE=-{period_map[symbol]})",
    }
    r = http.get(url, params=params)
    data_json = r.json()
    total_page = int((data_json.get("result") or {}).get("pages") or 0)
    big_df = pd.DataFrame()
    for page in range(1, total_page + 1):
        params.update({"pageNumber": page})
        r = http.get(url, params=params)
        data_json = r.json()
        temp_df = pd.DataFrame((data_json.get("result") or {}).get("data") or [])
        big_df = pd.concat(objs=[big_df, temp_df], ignore_index=True)
    if big_df.empty:
        return pd.DataFrame(
            columns=[
                "序号",
                "营业部名称",
                "上榜后1天-买入次数",
                "上榜后1天-平均涨幅",
                "上榜后1天-上涨概率",
                "上榜后5天-买入次数",
                "上榜后5天-平均涨幅",
                "上榜后5天-上涨概率",
                "上榜后10天-买入次数",
                "上榜后10天-平均涨幅",
                "上榜后10天-上涨概率",
                "上榜后20天-买入次数",
                "上榜后20天-平均涨幅",
                "上榜后20天-上涨概率",
            ]
        )

    big_df = big_df.reset_index()
    big_df["index"] = big_df.index + 1
    big_df = big_df.rename(
        columns={
            "index": "序号",
            "OPERATEDEPT_NAME": "营业部名称",
            "D1_BUYER_NUM": "上榜后1天-买入次数",
            "D1_AVERAGE_INCREASE": "上榜后1天-平均涨幅",
            "D1_RISE_PROBABILITY": "上榜后1天-上涨概率",
            "D5_BUYER_NUM": "上榜后5天-买入次数",
            "D5_AVERAGE_INCREASE": "上榜后5天-平均涨幅",
            "D5_RISE_PROBABILITY": "上榜后5天-上涨概率",
            "D10_BUYER_NUM": "上榜后10天-买入次数",
            "D10_AVERAGE_INCREASE": "上榜后10天-平均涨幅",
            "D10_RISE_PROBABILITY": "上榜后10天-上涨概率",
            "D20_BUYER_NUM": "上榜后20天-买入次数",
            "D20_AVERAGE_INCREASE": "上榜后20天-平均涨幅",
            "D20_RISE_PROBABILITY": "上榜后20天-上涨概率",
        }
    )
    big_df = big_df[
        [
            "序号",
            "营业部名称",
            "上榜后1天-买入次数",
            "上榜后1天-平均涨幅",
            "上榜后1天-上涨概率",
            "上榜后5天-买入次数",
            "上榜后5天-平均涨幅",
            "上榜后5天-上涨概率",
            "上榜后10天-买入次数",
            "上榜后10天-平均涨幅",
            "上榜后10天-上涨概率",
            "上榜后20天-买入次数",
            "上榜后20天-平均涨幅",
            "上榜后20天-上涨概率",
        ]
    ]
    big_df["上榜后1天-买入次数"] = pd.to_numeric(
        big_df["上榜后1天-买入次数"], errors="coerce"
    )
    big_df["上榜后1天-平均涨幅"] = pd.to_numeric(
        big_df["上榜后1天-平均涨幅"], errors="coerce"
    )
    big_df["上榜后1天-上涨概率"] = pd.to_numeric(
        big_df["上榜后1天-上涨概率"], errors="coerce"
    )
    big_df["上榜后5天-买入次数"] = pd.to_numeric(
        big_df["上榜后5天-买入次数"], errors="coerce"
    )
    big_df["上榜后5天-平均涨幅"] = pd.to_numeric(
        big_df["上榜后5天-平均涨幅"], errors="coerce"
    )
    big_df["上榜后5天-上涨概率"] = pd.to_numeric(
        big_df["上榜后5天-上涨概率"], errors="coerce"
    )
    big_df["上榜后10天-买入次数"] = pd.to_numeric(
        big_df["上榜后10天-买入次数"], errors="coerce"
    )
    big_df["上榜后10天-平均涨幅"] = pd.to_numeric(
        big_df["上榜后10天-平均涨幅"], errors="coerce"
    )
    big_df["上榜后10天-上涨概率"] = pd.to_numeric(
        big_df["上榜后10天-上涨概率"], errors="coerce"
    )
    big_df["上榜后20天-买入次数"] = pd.to_numeric(
        big_df["上榜后20天-买入次数"], errors="coerce"
    )
    big_df["上榜后20天-平均涨幅"] = pd.to_numeric(
        big_df["上榜后20天-平均涨幅"], errors="coerce"
    )
    big_df["上榜后20天-上涨概率"] = pd.to_numeric(
        big_df["上榜后20天-上涨概率"], errors="coerce"
    )
    return big_df


if __name__ == "__main__":
    stock_dzjy_sctj_df = stock_dzjy_sctj()
    print(stock_dzjy_sctj_df)

    stock_dzjy_mrmx_df = stock_dzjy_mrmx(
        symbol="债券", start_date="20220104", end_date="20220104"
    )
    print(stock_dzjy_mrmx_df)

    stock_dzjy_mrtj_df = stock_dzjy_mrtj(start_date="20220105", end_date="20220105")
    print(stock_dzjy_mrtj_df)

    stock_dzjy_detail_em_df = stock_dzjy_detail_em(symbol="601318")
    print(stock_dzjy_detail_em_df)

    stock_dzjy_hygtj_df = stock_dzjy_hygtj(symbol="近三月")
    print(stock_dzjy_hygtj_df)

    stock_dzjy_hyyybtj_df = stock_dzjy_hyyybtj(symbol="近3日")
    print(stock_dzjy_hyyybtj_df)

    stock_dzjy_yybph_df = stock_dzjy_yybph(symbol="近三月")
    print(stock_dzjy_yybph_df)
