#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2024/2/20 14:00
Desc: 电影票房数据
https://ys.endata.cn/BoxOffice/Movie
"""

from akshare.datasets import get_data_file
import datetime
import random

import pandas as pd
import py_mini_racer

from akshare.exceptions import APIError
from akshare.utils import http


def _get_js_path(name: str = "", module_file: str = "") -> str:
    """
    get JS file path
    :param name: file name
    :type name: str
    :param module_file: filename
    :type module_file: str
    :return: 路径
    :rtype: str
    """
    module_json_path = str(get_data_file(name))
    return module_json_path


def _get_file_content(file_name: str = "jm.js"):
    """
    read the file content
    :param file_name: filename
    :type file_name: str
    :return: file content
    :rtype: str
    """
    setting_file_name = file_name
    setting_file_path = _get_js_path(setting_file_name, __file__)
    with open(setting_file_path) as f:
        file_data = f.read()
    return file_data


def get_current_week(date: str = "20201019") -> datetime.date:
    """
    当前周的周一
    :param date: 具体的日期
    :type date: str
    :return: 当前周的周一
    :rtype: datetime.date
    """
    monday = datetime.datetime.strptime(date, "%Y%m%d").date()
    one_day = datetime.timedelta(days=1)
    while monday.weekday() != 0:
        monday -= one_day
    return monday


def decrypt(origin_data: str = "") -> str:
    """
    解密
    :param origin_data: 解密前的字符串
    :type origin_data: str
    :return: 解密后的字符串
    :rtype: str
    """
    file_data = _get_file_content(file_name="jm.js")
    ctx = py_mini_racer.MiniRacer()
    ctx.eval(file_data)
    data = ctx.call("webInstace.shell", origin_data)
    return data


def _get_endata_headers(referer_path: str) -> dict[str, str]:
    """
    获取艺恩新站接口请求头。

    :param referer_path: 请求对应的页面路径
    :type referer_path: str
    :return: 请求头
    :rtype: dict[str, str]
    """
    return {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/x-www-form-urlencoded",
        "Origin": "https://ys.endata.cn",
        "Referer": f"https://ys.endata.cn{referer_path}",
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/138.0.0.0 Safari/537.36"
        ),
    }


def _post_endata_json(
    url: str, payload: dict[str, object], referer_path: str
) -> dict[str, object]:
    """
    请求艺恩新站接口并返回 JSON 数据。

    :param url: 接口地址
    :type url: str
    :param payload: 表单请求参数
    :type payload: dict[str, object]
    :param referer_path: 请求页面路径
    :type referer_path: str
    :return: JSON 响应
    :rtype: dict[str, object]
    """
    response = http.post(
        url,
        data=payload,
        headers=_get_endata_headers(referer_path=referer_path),
    )
    response.raise_for_status()
    data_json = response.json()
    if data_json.get("status") != 1:
        message = str(data_json.get("des", "艺恩接口返回异常"))
        if message == "没有权限":
            # 2026-11-05 实测：日票房、影院日票房只能匿名查询当天及前 2 天，更早的日期需登录
            message = (
                "艺恩返回“没有权限”：日票房、影院日票房只能查询当天及前 2 天的数据，"
                "更早的日期需要登录艺恩账号，请改用最近的日期"
            )
        raise APIError(message=message, status_code=data_json.get("status"))
    return data_json


def _fetch_endata_list(
    url: str, payload: dict[str, object], referer_path: str
) -> pd.DataFrame:
    """
    获取艺恩新站分页列表数据。

    :param url: 接口地址
    :type url: str
    :param payload: 表单请求参数
    :type payload: dict[str, object]
    :param referer_path: 请求页面路径
    :type referer_path: str
    :return: 列表数据
    :rtype: pandas.DataFrame
    """
    data_json = _post_endata_json(url=url, payload=payload, referer_path=referer_path)
    temp_df = pd.DataFrame(data_json["data"].get("table1", []))
    total_page = int(
        data_json["data"].get("table2", [{"TotalPage": 1}])[0]["TotalPage"]
    )
    for page in range(2, total_page + 1):
        payload.update({"pageindex": page, "r": random.random()})
        page_json = _post_endata_json(
            url=url, payload=payload, referer_path=referer_path
        )
        page_df = pd.DataFrame(page_json["data"].get("table1", []))
        temp_df = pd.concat([temp_df, page_df], ignore_index=True)
    return temp_df


def _format_date(date: str) -> str:
    """
    格式化日期参数。

    :param date: 原始日期字符串
    :type date: str
    :return: YYYY-MM-DD 格式日期
    :rtype: str
    """
    return datetime.datetime.strptime(date, "%Y%m%d").strftime("%Y-%m-%d")


def _recent_date(date: str) -> str:
    """
    处理日票房的日期参数：空字符串表示前一天，其余按 YYYYMMDD 解析
    :param date: 日期，如 "20261104"；空字符串表示前一天
    :type date: str
    :return: YYYY-MM-DD 格式日期
    :rtype: str
    """
    if not date:
        return (datetime.date.today() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    return _format_date(date=date)


def _calc_first_week_days(value: object) -> object:
    """
    根据上映日期估算首周天数。

    :param value: 上映日期
    :type value: object
    :return: 首周天数
    :rtype: object
    """
    release_date = pd.to_datetime(value, errors="coerce")
    if pd.isna(release_date):
        return pd.NA
    return 7 - release_date.weekday()


def alternative_movie_boxoffice_realtime_yien() -> pd.DataFrame:
    """
    电影票房-实时票房
    https://ys.endata.cn/BoxOffice/Movie
    :return: 实时票房数据
    :rtype: pandas.DataFrame
    """
    today = datetime.datetime.today().date().strftime("%Y-%m-%d")
    url = "https://ys.endata.cn/enlib-api/api/movie/getMovie_BoxOffice_Day_List.do"
    payload = {
        "r": random.random(),
        "datetype": "Day",
        "date": today,
        "sdate": today,
        "edate": today,
        "bserviceprice": "1",
        "columnslist": "100,102,103,119,105,107,109,106,112,129,142,143,163,164,165",
        "pageindex": 1,
        "pagesize": 20,
        "order": "103",
        "ordertype": "desc",
    }
    temp_df = _fetch_endata_list(
        url=url, payload=payload, referer_path="/BoxOffice/Movie"
    )

    temp_df = temp_df[
        [
            "Irank",
            "MovieName",
            "BoxOffice",
            "BoxOfficePercent",
            "ReleaseDay",
            "TotalBoxOffice",
        ]
    ]
    temp_df = temp_df.rename(
        columns={
            "Irank": "排序",
            "MovieName": "影片名称",
            "BoxOffice": "实时票房",
            "BoxOfficePercent": "票房占比",
            "ReleaseDay": "上映天数",
            "TotalBoxOffice": "累计票房",
        }
    )
    temp_df = temp_df[
        ["排序", "影片名称", "实时票房", "票房占比", "上映天数", "累计票房"]
    ]
    temp_df["实时票房"] = pd.to_numeric(temp_df["实时票房"], errors="coerce") / 10000
    temp_df["累计票房"] = pd.to_numeric(temp_df["累计票房"], errors="coerce") / 10000
    temp_df["票房占比"] = pd.to_numeric(temp_df["票房占比"], errors="coerce")
    temp_df["上映天数"] = pd.to_numeric(temp_df["上映天数"], errors="coerce").astype(
        "Int64"
    )
    temp_df["排序"] = pd.to_numeric(temp_df["排序"], errors="coerce").astype("Int64")
    temp_df = temp_df.sort_values(["排序"])
    temp_df = temp_df.reset_index(drop=True)
    return temp_df


def alternative_movie_boxoffice_daily_yien(date: str = "") -> pd.DataFrame:
    """
    电影票房-单日票房
    https://www.endata.com.cn/BoxOffice/BO/Day/index.html
    :param date: 日期，如 "20261104"，默认为空字符串，表示前一天；只能查询当天及前 2 天，更早的日期需要登录艺恩账号
    :type date: str
    :return: 每日票房
    :rtype: pandas.DataFrame
    """
    date_str = _recent_date(date=date)
    url = "https://ys.endata.cn/enlib-api/api/movie/getMovie_BoxOffice_Day_List.do"
    payload = {
        "r": random.random(),
        "datetype": "Day",
        "date": date_str,
        "sdate": date_str,
        "edate": date_str,
        "bserviceprice": "1",
        "columnslist": "100,102,103,146,105,111,113,112,119",
        "pageindex": 1,
        "pagesize": 500,
        "order": "103",
        "ordertype": "desc",
    }
    temp_df = _fetch_endata_list(
        url=url, payload=payload, referer_path="/BoxOffice/Movie"
    )
    temp_df = temp_df[
        [
            "Irank",
            "MovieName",
            "BoxOffice",
            "BoxOfficeMoM",
            "TotalBoxOffice",
            "AvgBoxOffice",
            "AvgShowAudienceCount",
            "ReleaseDay",
        ]
    ]
    temp_df = temp_df.rename(
        columns={
            "Irank": "排序",
            "MovieName": "影片名称",
            "BoxOffice": "单日票房",
            "BoxOfficeMoM": "环比变化",
            "TotalBoxOffice": "累计票房",
            "AvgBoxOffice": "平均票价",
            "AvgShowAudienceCount": "场均人次",
            "ReleaseDay": "上映天数",
        }
    )
    temp_df = temp_df[
        [
            "排序",
            "影片名称",
            "单日票房",
            "环比变化",
            "累计票房",
            "平均票价",
            "场均人次",
            "上映天数",
        ]
    ]
    temp_df["口碑指数"] = pd.NA
    temp_df = temp_df[
        [
            "排序",
            "影片名称",
            "单日票房",
            "环比变化",
            "累计票房",
            "平均票价",
            "场均人次",
            "口碑指数",
            "上映天数",
        ]
    ]
    temp_df["单日票房"] = pd.to_numeric(temp_df["单日票房"], errors="coerce") / 10000
    temp_df["环比变化"] = pd.to_numeric(temp_df["环比变化"], errors="coerce")
    temp_df["累计票房"] = pd.to_numeric(temp_df["累计票房"], errors="coerce") / 10000
    temp_df["平均票价"] = pd.to_numeric(temp_df["平均票价"], errors="coerce")
    temp_df["场均人次"] = pd.to_numeric(temp_df["场均人次"], errors="coerce")
    temp_df["上映天数"] = pd.to_numeric(temp_df["上映天数"], errors="coerce").astype(
        "Int64"
    )
    temp_df["排序"] = pd.to_numeric(temp_df["排序"], errors="coerce").astype("Int64")
    temp_df = temp_df.sort_values(["排序"])
    temp_df = temp_df.reset_index(drop=True)
    return temp_df


def alternative_movie_boxoffice_monthly_yien(date: str = "20240218") -> pd.DataFrame:
    """
    电影票房-单月票房
    https://www.endata.com.cn/BoxOffice/BO/Month/oneMonth.html
    :param date: 指定日期所在月份的月度票房
    :type date: str
    :return: 单月票房
    :rtype: pandas.DataFrame
    """
    date_obj = datetime.datetime.strptime(date, "%Y%m%d")
    month_start = date_obj.replace(day=1).strftime("%Y-%m-%d")
    month_end = (
        (date_obj.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
        - datetime.timedelta(days=1)
    ).strftime("%Y-%m-%d")
    url = "https://ys.endata.cn/enlib-api/api/movie/getMovie_BoxOffice_Month_List.do"
    month_id = date_obj.month + (date_obj.year - 2026) * 12 + 240
    payload = {
        "r": random.random(),
        "datetype": "Month",
        "date": f"{month_start},{month_end}",
        "sdate": month_start,
        "edate": month_end,
        "dateid": str(month_id),
        "sdateid": str(month_id),
        "edateid": str(month_id),
        "bserviceprice": "1",
        "columnslist": "100,101,102,105,109,110,130,131",
        "pageindex": 1,
        "pagesize": 500,
        "order": "102",
        "ordertype": "desc",
    }
    temp_df = _fetch_endata_list(
        url=url, payload=payload, referer_path="/BoxOffice/Movie"
    )
    temp_df = temp_df[
        [
            "Irank",
            "MovieName",
            "BoxOffice",
            "BoxOfficePercent",
            "AvgBoxOffice",
            "AvgShowAudienceCount",
            "ReleaseDate",
            "ReleaseDay",
        ]
    ]
    temp_df = temp_df.rename(
        columns={
            "Irank": "排序",
            "MovieName": "影片名称",
            "BoxOffice": "单月票房",
            "BoxOfficePercent": "月度占比",
            "AvgBoxOffice": "平均票价",
            "AvgShowAudienceCount": "场均人次",
            "ReleaseDate": "上映日期",
            "ReleaseDay": "月内天数",
        }
    )
    temp_df = temp_df[
        [
            "排序",
            "影片名称",
            "单月票房",
            "月度占比",
            "平均票价",
            "场均人次",
            "上映日期",
            "月内天数",
        ]
    ]
    temp_df["口碑指数"] = pd.NA
    temp_df = temp_df[
        [
            "排序",
            "影片名称",
            "单月票房",
            "月度占比",
            "平均票价",
            "场均人次",
            "上映日期",
            "口碑指数",
            "月内天数",
        ]
    ]
    temp_df["单月票房"] = pd.to_numeric(temp_df["单月票房"], errors="coerce") / 10000
    temp_df["月度占比"] = pd.to_numeric(temp_df["月度占比"], errors="coerce")
    temp_df["平均票价"] = pd.to_numeric(temp_df["平均票价"], errors="coerce")
    temp_df["场均人次"] = pd.to_numeric(temp_df["场均人次"], errors="coerce")
    temp_df["上映日期"] = pd.to_datetime(temp_df["上映日期"], errors="coerce").dt.date
    temp_df["月内天数"] = pd.to_numeric(temp_df["月内天数"], errors="coerce")
    temp_df["排序"] = pd.to_numeric(temp_df["排序"], errors="coerce").astype("Int64")
    temp_df = temp_df.sort_values(["排序"])
    temp_df = temp_df.reset_index(drop=True)
    return temp_df


def alternative_movie_boxoffice_yearly_yien(date: str = "20240218") -> pd.DataFrame:
    """
    电影票房-年度票房
    https://www.endata.com.cn/BoxOffice/BO/Year/index.html
    :param date: 当前日期所在年度的票房数据
    :type date: str
    :return: 年度票房
    :rtype: pandas.DataFrame
    """
    year = int(date[:4])
    url = "https://ys.endata.cn/enlib-api/api/movie/getMovie_BoxOffice_Year_List.do"
    payload = {
        "r": random.random(),
        "datetype": "Year",
        "date": f"{year}-01-01,{year}-12-31",
        "sdate": f"{year}-01-01",
        "edate": f"{year}-12-31",
        "dateid": str(year),
        "sdateid": str(year),
        "edateid": str(year),
        "bserviceprice": "1",
        "columnslist": "100,101,108,115,105,106,109,107",
        "pageindex": 1,
        "pagesize": 500,
        "order": "115",
        "ordertype": "desc",
    }
    temp_df = _fetch_endata_list(
        url=url, payload=payload, referer_path="/BoxOffice/Movie"
    )
    temp_df = temp_df[
        [
            "Irank",
            "MovieName",
            "GenreMain",
            "TotalBoxOffice",
            "AvgBoxOffice",
            "AvgShowAudienceCount",
            "Country",
            "ReleaseDate",
        ]
    ]
    temp_df = temp_df.rename(
        columns={
            "Irank": "排序",
            "MovieName": "影片名称",
            "GenreMain": "类型",
            "TotalBoxOffice": "总票房",
            "AvgBoxOffice": "平均票价",
            "AvgShowAudienceCount": "场均人次",
            "Country": "国家及地区",
            "ReleaseDate": "上映日期",
        }
    )
    temp_df = temp_df[
        [
            "排序",
            "影片名称",
            "类型",
            "总票房",
            "平均票价",
            "场均人次",
            "国家及地区",
            "上映日期",
        ]
    ]
    temp_df["总票房"] = pd.to_numeric(temp_df["总票房"], errors="coerce") / 10000
    temp_df["平均票价"] = pd.to_numeric(temp_df["平均票价"], errors="coerce")
    temp_df["场均人次"] = pd.to_numeric(temp_df["场均人次"], errors="coerce")
    temp_df["上映日期"] = pd.to_datetime(temp_df["上映日期"], errors="coerce").dt.date
    temp_df["排序"] = pd.to_numeric(temp_df["排序"], errors="coerce").astype("Int64")
    temp_df["国家及地区"] = (
        temp_df["国家及地区"].astype("string").str.replace(" ", "", regex=False)
    )
    temp_df = temp_df.sort_values(["排序"])
    temp_df = temp_df.reset_index(drop=True)
    return temp_df


def alternative_movie_boxoffice_yearly_first_week_yien(
    date: str = "20261113",
) -> pd.DataFrame:
    """
    电影票房-年度票房-年度首周票房
    https://www.endata.com.cn/BoxOffice/BO/Year/firstWeek.html
    :param date: 当前日期所在年度的年度首周票房票房数据
    :type date: str
    :return: 年度首周票房
    :rtype: pandas.DataFrame
    """
    year = int(date[:4])
    url = "https://ys.endata.cn/enlib-api/api/movie/getMovie_BoxOffice_Year_List.do"
    payload = {
        "r": random.random(),
        "datetype": "Year",
        "date": f"{year}-01-01,{year}-12-31",
        "sdate": f"{year}-01-01",
        "edate": f"{year}-12-31",
        "dateid": str(year),
        "sdateid": str(year),
        "edateid": str(year),
        "bserviceprice": "1",
        "columnslist": "100,101,108,118,119,106,109,107",
        "pageindex": 1,
        "pagesize": 500,
        "order": "118",
        "ordertype": "desc",
    }
    temp_df = _fetch_endata_list(
        url=url, payload=payload, referer_path="/BoxOffice/Movie"
    )
    temp_df = temp_df[
        [
            "Irank",
            "MovieName",
            "GenreMain",
            "WeekBoxOffice",
            "WeekBoxPercent",
            "AvgShowAudienceCount",
            "Country",
            "ReleaseDate",
        ]
    ]
    temp_df = temp_df.rename(
        columns={
            "Irank": "排序",
            "MovieName": "影片名称",
            "GenreMain": "类型",
            "WeekBoxOffice": "首周票房",
            "WeekBoxPercent": "占总票房比重",
            "AvgShowAudienceCount": "场均人次",
            "Country": "国家及地区",
            "ReleaseDate": "上映日期",
        }
    )
    temp_df = temp_df[
        [
            "排序",
            "影片名称",
            "类型",
            "首周票房",
            "占总票房比重",
            "场均人次",
            "国家及地区",
            "上映日期",
        ]
    ]
    temp_df["首周天数"] = temp_df["上映日期"].map(_calc_first_week_days).astype("Int64")
    temp_df = temp_df[
        [
            "排序",
            "影片名称",
            "类型",
            "首周票房",
            "占总票房比重",
            "场均人次",
            "国家及地区",
            "上映日期",
            "首周天数",
        ]
    ]
    temp_df["首周票房"] = pd.to_numeric(temp_df["首周票房"], errors="coerce") / 10000
    temp_df["占总票房比重"] = pd.to_numeric(temp_df["占总票房比重"], errors="coerce")
    temp_df["场均人次"] = pd.to_numeric(temp_df["场均人次"], errors="coerce")
    temp_df["上映日期"] = pd.to_datetime(temp_df["上映日期"], errors="coerce").dt.date
    temp_df["排序"] = pd.to_numeric(temp_df["排序"], errors="coerce").astype("Int64")
    temp_df["国家及地区"] = (
        temp_df["国家及地区"].astype("string").str.replace(" ", "", regex=False)
    )
    temp_df = temp_df.sort_values(["排序"])
    temp_df = temp_df.reset_index(drop=True)
    return temp_df


def alternative_movie_boxoffice_cinema_daily_yien(date: str = "") -> pd.DataFrame:
    """
    电影票房-影院票房-日票房排行
    https://www.endata.com.cn/BoxOffice/BO/Cinema/day.html
    :param date: 日期，如 "20261104"，默认为空字符串，表示前一天；只能查询当天及前 2 天，更早的日期需要登录艺恩账号
    :type date: str
    :return: 影票房-影院票房-日票房排行
    :rtype: pandas.DataFrame
    """
    date_str = _recent_date(date=date)
    url = "https://ys.endata.cn/enlib-api/api/cinema/getcinemaboxoffice_day_list.do"
    payload = {
        "r": random.random(),
        "bserviceprice": "0",
        "datetype": "Day",
        "date": date_str,
        "sdate": date_str,
        "edate": date_str,
        "citylevel": "",
        "lineid": "",
        "columnslist": "100,101,102,103,109,108,117",
        "pageindex": 1,
        "pagesize": 100,
        "order": "102",
        "ordertype": "desc",
    }
    temp_df = _post_endata_json(url=url, payload=payload, referer_path="/BoxOffice/Org")
    temp_df = pd.DataFrame(temp_df["data"].get("table1", []))
    temp_df = temp_df[
        [
            "Irank",
            "CinemaName",
            "BoxOffice",
            "ShowCount",
            "AvgShowAudienceCount",
            "AvgBoxOffice",
            "Attendance",
        ]
    ]
    temp_df = temp_df.rename(
        columns={
            "Irank": "排序",
            "CinemaName": "影院名称",
            "BoxOffice": "单日票房",
            "ShowCount": "单日场次",
            "AvgShowAudienceCount": "场均人次",
            "AvgBoxOffice": "场均票价",
            "Attendance": "上座率",
        }
    )
    temp_df = temp_df[
        ["排序", "影院名称", "单日票房", "单日场次", "场均人次", "场均票价", "上座率"]
    ]
    temp_df["单日票房"] = pd.to_numeric(temp_df["单日票房"], errors="coerce")
    temp_df["单日场次"] = pd.to_numeric(temp_df["单日场次"], errors="coerce").astype(
        "Int64"
    )
    temp_df["场均人次"] = pd.to_numeric(temp_df["场均人次"], errors="coerce")
    temp_df["场均票价"] = pd.to_numeric(temp_df["场均票价"], errors="coerce")
    temp_df["上座率"] = pd.to_numeric(temp_df["上座率"], errors="coerce")
    temp_df["排序"] = pd.to_numeric(temp_df["排序"], errors="coerce").astype("Int64")
    temp_df = temp_df.sort_values(["排序"])
    temp_df = temp_df.reset_index(drop=True)
    return temp_df


if __name__ == "__main__":
    alternative_movie_boxoffice_realtime_yien_df = (
        alternative_movie_boxoffice_realtime_yien()
    )
    print(alternative_movie_boxoffice_realtime_yien_df)

    alternative_movie_boxoffice_daily_yien_df = alternative_movie_boxoffice_daily_yien()
    print(alternative_movie_boxoffice_daily_yien_df)

    alternative_movie_boxoffice_monthly_yien_df = (
        alternative_movie_boxoffice_monthly_yien(date="20240218")
    )
    print(alternative_movie_boxoffice_monthly_yien_df)

    alternative_movie_boxoffice_yearly_yien_df = (
        alternative_movie_boxoffice_yearly_yien(date="20240218")
    )
    print(alternative_movie_boxoffice_yearly_yien_df)

    alternative_movie_boxoffice_yearly_first_week_yien_df = (
        alternative_movie_boxoffice_yearly_first_week_yien(date="20201018")
    )
    print(alternative_movie_boxoffice_yearly_first_week_yien_df)

    alternative_movie_boxoffice_cinema_daily_yien_df = (
        alternative_movie_boxoffice_cinema_daily_yien()
    )
    print(alternative_movie_boxoffice_cinema_daily_yien_df)
