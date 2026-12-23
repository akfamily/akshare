#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/10/30
Desc: 真气网-空气质量
https://www.zq12369.com/environment.php
空气质量在线监测分析平台的空气质量数据
https://www.aqistudy.cn/
"""

from akshare.datasets import get_data_file
import json
import re
import warnings
from io import StringIO

import pandas as pd
from py_mini_racer import MiniRacer

from akshare.exceptions import APIError, DataParsingError
from akshare.utils import jsonish
from akshare.utils import http


def _get_js_path(name: str = None, module_file: str = None) -> str:
    """
    获取 JS 文件的路径（从模块所在目录查找）
    :param name: 文件名
    :type name: str
    :param module_file: 模块路径
    :type module_file: str
    :return: 路径
    :rtype: str
    """
    module_json_path = str(get_data_file(name))
    return module_json_path


def _get_file_content(file_name: str = "crypto.js") -> str:
    """
    获取 JS 文件的内容
    :param file_name:  JS 文件名
    :type file_name: str
    :return: 文件内容
    :rtype: str
    """
    setting_file_name = file_name
    setting_file_path = _get_js_path(setting_file_name, __file__)
    with open(setting_file_path, encoding="utf-8") as f:
        file_data = f.read()
    return file_data


def has_month_data(href):
    """
    Deal with href node
    :param href: href
    :type href: str
    :return: href result
    :rtype: str
    """
    return href and re.compile("monthdata.php").search(href)


# 真气网对不带浏览器 User-Agent 的请求返回 403
_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
}

# 2026-12 起新版站点的页面与接口
_NEW_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
    "Referer": "https://www.zq12369.com/",
}


def alternative_air_city_table_zhenqi() -> pd.DataFrame:
    """
    真气网-空气质量历史数据查询-全部城市列表
    https://www.zq12369.com/environment.php?date=2019-06-05&tab=rank&order=DESC&type=DAY#rank
    :return: 城市映射
    :rtype: pandas.DataFrame
    """
    url = "https://www.zq12369.com/environment.php"
    date = "2020-05-01"
    temp_df = None
    if len(date.split("-")) == 3:
        params = {
            "date": date,
            "tab": "rank",
            "order": "DESC",
            "type": "DAY",
        }
        r = http.get(url, params=params, headers=_HEADERS)
        temp_df = pd.read_html(StringIO(r.text))[1].iloc[1:, :]
        del temp_df["降序"]
        temp_df = temp_df.reset_index()
        temp_df["index"] = temp_df.index + 1
        temp_df.columns = [
            "序号",
            "省份",
            "城市",
            "AQI",
            "空气质量",
            "PM2.5浓度",
            "首要污染物",
        ]
        temp_df["AQI"] = pd.to_numeric(temp_df["AQI"])
    return temp_df


def alternative_air_quality_watch_point_zhenqi(
    city: str = "杭州", start_date: str = "20261112", end_date: str = "20261113"
) -> pd.DataFrame:
    """
    真气网-监测点空气质量-细化到具体城市的每个监测点
    指定之间段之间的空气质量数据
    https://www.zq12369.com/
    :param city: 调用 ak.alternative_air_city_table_zhenqi() 接口获取
    :type city: str
    :param start_date: e.g., "20190327"
    :type start_date: str
    :param end_date: e.g., ""20200327""
    :type end_date: str
    :return: 指定城市指定日期区间的观测点空气质量
    :rtype: pandas.DataFrame
    """
    start_date = "-".join([start_date[:4], start_date[4:6], start_date[6:]])
    end_date = "-".join([end_date[:4], end_date[4:6], end_date[6:]])
    url = "https://www.zq12369.com/api/zhenqiapi.php"
    file_data = _get_file_content(file_name="crypto.js")
    ctx = MiniRacer()
    ctx.eval(file_data)
    method = "GETCITYPOINTAVG"
    city_param = ctx.call("encode_param", city)
    payload = {
        "appId": "a01901d3caba1f362d69474674ce477f",
        "method": ctx.call("encode_param", method),
        "city": city_param,
        "startTime": ctx.call("encode_param", start_date),
        "endTime": ctx.call("encode_param", end_date),
        "secret": ctx.call("encode_secret", method, city_param, start_date, end_date),
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/81.0.4044.122 Safari/537.36"
    }
    r = http.post(url, data=payload, headers=headers)
    data_text = r.text
    data_json = jsonish.loads(ctx.call("decode_result", data_text))
    rows = data_json.get("rows") or []
    if not rows:
        return pd.DataFrame()
    temp_df = pd.DataFrame(rows)
    return temp_df


def _zhenqi_page_keys() -> dict:
    """
    读取真气网首页内联脚本中的加解密密钥 akb33、akb34、akb35、akb36、akb48
    站点会更换这些值，因此每次调用时读取，不写死在代码中
    :return: 变量名到值的映射
    :rtype: dict
    :raises DataParsingError: 页面中未找到密钥
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/142.0.0.0 Safari/537.36",
    }
    # 2026-12 起首页改为新版 Next.js 页面，不再内联密钥；旧版 /history 页面仍保留
    keys = {}
    for page_url in ("https://www.zq12369.com/history", "https://www.zq12369.com/"):
        r = http.get(page_url, headers=headers)
        keys = dict(re.findall(r'var (akb\d+)\s*=\s*"([^"]*)"', r.text))
        if not ({"akb33", "akb34", "akb35", "akb36", "akb48"} - keys.keys()):
            return keys
    missing = {"akb33", "akb34", "akb35", "akb36", "akb48"} - keys.keys()
    raise DataParsingError(
        f"真气网页面中未找到加密密钥 {sorted(missing)}，上游可能已改版"
    )


def alternative_air_quality_hist_zhenqi(
    city: str = "杭州",
    period: str = "day",
    start_date: str = "20260901",
    end_date: str = "20261028",
) -> pd.DataFrame:
    """
    真气网-空气历史数据
    https://www.zq12369.com/
    上游只提供最近约一年的数据，更早的日期返回空表
    :param city: 调用 ak.alternative_air_city_table_zhenqi() 接口获取所有城市列表
    :type city: str
    :param period: "hour": 每小时一个数据，由于数据量比较大，下载较慢；"day": 每天一个数据；"month": 每个月一个数据，上游目前返回其他城市的数据，会报错
    :type period: str
    :param start_date: e.g., "20260901"
    :type start_date: str
    :param end_date: e.g., "20261028"
    :type end_date: str
    :return: 指定城市和数据频率下在指定时间段内的空气质量数据
    :rtype: pandas.DataFrame
    """
    start_date = "-".join([start_date[:4], start_date[4:6], start_date[6:]])
    end_date = "-".join([end_date[:4], end_date[4:6], end_date[6:]])
    # 2026-10 起站点改为按 akb33 决定加密顺序、密钥写在页面里；原先内置的
    # encode_param 写死了旧顺序与旧密钥，服务端无法解密请求，返回的内容也解不开
    keys = _zhenqi_page_keys()
    ctx = MiniRacer()
    ctx.eval(_get_file_content(file_name="crypto.js"))
    ctx.eval("".join(f'var {k} = "{v}";\n' for k, v in keys.items()))
    ctx.eval("var b = new Base64();\n" + _get_file_content(file_name="outcrypto.js"))
    obj = {
        "city": city,
        "type": period.upper(),
        "startTime": f"{start_date} 00:00:00",
        "endTime": f"{end_date} 23:45:39",
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/142.0.0.0 Safari/537.36",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": "https://www.zq12369.com/",
    }
    r = http.post(
        "https://www.zq12369.com/api/newzhenqiapi.php",
        data={"param": ctx.call("getParam", "CETCITYPERIOD", obj)},
        headers=headers,
    )
    data_json = jsonish.loads(ctx.call("b.decode", ctx.call("decryptData", r.text)))
    if not data_json.get("success"):
        raise APIError(f"真气网返回错误：{data_json.get('errmsg')}")
    rows = data_json["result"]["data"]["rows"]
    if not rows:
        warnings.warn(
            "真气网未返回数据；上游只提供最近约一年的数据，请检查日期范围与城市名称"
        )
        return pd.DataFrame()
    temp_df = pd.DataFrame(rows)
    # 2026-10 实测月度数据无论请求哪个城市、哪个时段，都返回郑州 2021-08～2022-08，
    # 返回其他城市的数据比报错更糟，因此城市名不符时直接报错
    if "cityname" in temp_df.columns and not (temp_df["cityname"] == city).all():
        returned = "、".join(temp_df["cityname"].astype(str).unique()[:3])
        raise APIError(
            f"真气网返回的是{returned}的数据而非{city}，上游数据有误；"
            "月度数据可改用 period='day' 后自行按月汇总"
        )
    temp_df.index = temp_df["time"]
    del temp_df["time"]
    temp_df = temp_df.astype(float, errors="ignore")
    return temp_df


def _zhenqi_api_get(path: str) -> dict:
    """
    请求真气网新版站点的令牌保护接口
    :param path: 接口路径，如 "/api/cities"
    :type path: str
    :return: 接口返回的 JSON 数据
    :rtype: dict
    """
    token_resp = http.get(
        "https://www.zq12369.com/api/token?scope=all", headers=_NEW_HEADERS
    )
    try:
        token_json = token_resp.json()
    except ValueError as exc:
        raise APIError(
            f"真气网访问令牌接口返回非 JSON 数据（HTTP {token_resp.status_code}）"
        ) from exc
    token = token_json.get("token")
    if not token:
        raise APIError(
            f"真气网访问令牌获取失败：{token_json.get('error') or token_json}"
        )
    headers = dict(_NEW_HEADERS)
    headers["x-zq-token"] = token
    r = http.get(f"https://www.zq12369.com{path}", headers=headers)
    try:
        data_json = r.json()
    except ValueError as exc:
        raise APIError(
            f"真气网接口 {path} 返回非 JSON 数据（HTTP {r.status_code}）"
        ) from exc
    if r.status_code != 200 or data_json.get("ok") is False:
        message = data_json.get("error") or data_json.get("message") or r.text[:200]
        raise APIError(f"真气网接口 {path} 返回错误（HTTP {r.status_code}）：{message}")
    return data_json


def _zhenqi_rsc_text(path: str) -> str:
    """
    获取真气网新版页面中 Next.js 服务端渲染的数据文本
    :param path: 页面路径，如 "/map"
    :type path: str
    :return: 拼接并解码后的 RSC 数据文本
    :rtype: str
    """
    r = http.get(f"https://www.zq12369.com{path}", headers=_NEW_HEADERS)
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', r.text, re.S)
    if not chunks:
        raise DataParsingError(f"真气网页面 {path} 中未找到页面数据，上游可能已改版")
    try:
        return json.loads('"' + "".join(chunks) + '"')
    except json.JSONDecodeError as exc:
        raise DataParsingError(f"真气网页面 {path} 数据解析失败") from exc


def _zhenqi_rsc_value(text: str, key: str):
    """
    从真气网 RSC 数据文本中取出指定键对应的 JSON 值
    :param text: RSC 数据文本
    :type text: str
    :param key: 键名
    :type key: str
    :return: 解析后的值
    :rtype: Any
    """
    marker = f'"{key}":'
    index = text.find(marker)
    if index < 0:
        raise DataParsingError(f"真气网页面数据中未找到 {key}")
    try:
        value, _ = json.JSONDecoder().raw_decode(text[index + len(marker) :])
    except json.JSONDecodeError as exc:
        raise DataParsingError(f"真气网页面数据中 {key} 解析失败") from exc
    return value


def _zhenqi_rsc_list_values(text: str, key: str) -> list:
    """
    从真气网 RSC 数据文本中取出指定键对应的所有 JSON 数组值
    :param text: RSC 数据文本
    :type text: str
    :param key: 键名
    :type key: str
    :return: 数组值列表
    :rtype: list
    """
    values = []
    for match in re.finditer(rf'"{re.escape(key)}":', text):
        try:
            value, _ = json.JSONDecoder().raw_decode(text[match.end() :])
        except json.JSONDecodeError:
            continue
        if isinstance(value, list):
            values.append(value)
    return values


def alternative_air_city_list_zhenqi() -> pd.DataFrame:
    """
    真气网-城市列表
    https://www.zq12369.com/
    :return: 城市名称、拼音、省份及是否为 168 重点城市
    :rtype: pandas.DataFrame
    """
    data_json = _zhenqi_api_get("/api/cities")
    rows = data_json.get("cities") or []
    columns = ["城市", "拼音", "省份", "是否168城"]
    if not rows:
        return pd.DataFrame(columns=columns)
    temp_df = pd.DataFrame(rows)
    temp_df = temp_df.rename(
        columns={
            "name": "城市",
            "slug": "拼音",
            "province": "省份",
            "is168": "是否168城",
        }
    )
    temp_df = temp_df[columns]
    temp_df["是否168城"] = temp_df["是否168城"].astype(bool)
    return temp_df


def alternative_air_quality_point_zhenqi() -> pd.DataFrame:
    """
    真气网-全国监测点实时空气质量
    https://www.zq12369.com/map
    :return: 全国监测点当前小时的空气质量数据
    :rtype: pandas.DataFrame
    """
    data_json = _zhenqi_api_get("/api/points")
    rows = data_json.get("rows") or []
    columns = [
        "数据时间",
        "站点名称",
        "城市",
        "区县",
        "纬度",
        "经度",
        "AQI",
        "PM2.5",
        "PM10",
        "SO2",
        "NO2",
        "CO",
        "O3",
        "首要污染物",
        "天气",
        "温度",
        "湿度",
    ]
    if not rows:
        return pd.DataFrame(columns=columns)
    if any(len(row) < 16 for row in rows):
        raise DataParsingError("真气网监测点接口返回的数据列数不足")
    temp_df = pd.DataFrame(
        [row[:16] for row in rows],
        columns=[
            "站点名称",
            "城市",
            "区县",
            "纬度",
            "经度",
            "AQI",
            "PM2.5",
            "PM10",
            "SO2",
            "NO2",
            "CO",
            "O3",
            "首要污染物",
            "天气",
            "温度",
            "湿度",
        ],
    )
    temp_df.insert(0, "数据时间", data_json.get("time"))
    temp_df = temp_df[columns]
    for col in [
        "纬度",
        "经度",
        "AQI",
        "PM2.5",
        "PM10",
        "SO2",
        "NO2",
        "CO",
        "O3",
        "温度",
        "湿度",
    ]:
        temp_df[col] = pd.to_numeric(temp_df[col], errors="coerce")
    return temp_df


def alternative_air_quality_realtime_zhenqi() -> pd.DataFrame:
    """
    真气网-全国城市实时空气质量
    https://www.zq12369.com/map
    :return: 全国城市当前小时空气质量数据
    :rtype: pandas.DataFrame
    """
    text = _zhenqi_rsc_text("/map")
    cities = _zhenqi_rsc_value(text, "cities")
    try:
        time_value = _zhenqi_rsc_value(text, "time")
    except DataParsingError:
        time_value = None
    columns = [
        "数据时间",
        "城市",
        "拼音",
        "纬度",
        "经度",
        "AQI",
        "空气质量等级",
        "首要污染物",
        "PM2.5",
        "PM10",
        "SO2",
        "NO2",
        "CO",
        "O3",
        "温度",
        "风向",
        "风力",
        "天气",
    ]
    if not cities:
        return pd.DataFrame(columns=columns)
    records = []
    for item in cities:
        weather = item.get("weather") or {}
        records.append(
            {
                "数据时间": time_value,
                "城市": item.get("city"),
                "拼音": item.get("slug"),
                "纬度": item.get("lat"),
                "经度": item.get("lon"),
                "AQI": item.get("aqi"),
                "空气质量等级": item.get("level") or item.get("quality"),
                "首要污染物": item.get("primary"),
                "PM2.5": item.get("pm25"),
                "PM10": item.get("pm10"),
                "SO2": item.get("so2"),
                "NO2": item.get("no2"),
                "CO": item.get("co"),
                "O3": item.get("o3"),
                "温度": weather.get("temp"),
                "风向": weather.get("wind"),
                "风力": weather.get("windLevel"),
                "天气": weather.get("text"),
            }
        )
    temp_df = pd.DataFrame(records, columns=columns)
    for col in [
        "纬度",
        "经度",
        "AQI",
        "PM2.5",
        "PM10",
        "SO2",
        "NO2",
        "CO",
        "O3",
        "温度",
        "风力",
    ]:
        temp_df[col] = pd.to_numeric(temp_df[col], errors="coerce")
    return temp_df


def alternative_air_quality_forecast_zhenqi() -> pd.DataFrame:
    """
    真气网-全国城市空气质量预报
    https://www.zq12369.com/forecast
    :return: 全国城市未来六天空气质量预报
    :rtype: pandas.DataFrame
    """
    text = _zhenqi_rsc_text("/forecast")
    dates = _zhenqi_rsc_value(text, "dates")
    labels = _zhenqi_rsc_value(text, "labels")
    rows_list = _zhenqi_rsc_list_values(text, "rows")
    columns = [
        "城市",
        "日期",
        "标签",
        "AQI下限",
        "AQI上限",
        "AQI均值",
        "空气质量等级",
        "首要污染物",
        "天气",
        "风向",
        "风力",
        "温度",
        "纬度",
        "经度",
    ]
    if not rows_list:
        return pd.DataFrame(columns=columns)
    records = []
    for index, day_rows in enumerate(rows_list):
        date_value = dates[index] if index < len(dates) else None
        label_value = labels[index] if index < len(labels) else None
        for item in day_rows:
            records.append(
                {
                    "城市": item.get("city"),
                    "日期": date_value,
                    "标签": label_value,
                    "AQI下限": item.get("min"),
                    "AQI上限": item.get("max"),
                    "AQI均值": item.get("mid"),
                    "空气质量等级": item.get("level"),
                    "首要污染物": item.get("primary"),
                    "天气": item.get("weather"),
                    "风向": item.get("wind"),
                    "风力": item.get("windLevel"),
                    "温度": item.get("temp"),
                    "纬度": item.get("lat"),
                    "经度": item.get("lon"),
                }
            )
    temp_df = pd.DataFrame(records, columns=columns)
    for col in ["AQI下限", "AQI上限", "AQI均值", "风力", "纬度", "经度"]:
        temp_df[col] = pd.to_numeric(temp_df[col], errors="coerce")
    return temp_df


def alternative_air_quality_rank_zhenqi(date: str = "") -> pd.DataFrame:
    """
    真气网-168 城市 AQI 排行榜
    https://www.zq12369.com/environment.php?date=2020-03-12&tab=rank&order=DESC&type=DAY#rank
    :param date: "": 当前时刻空气质量排名；"20200312": 当日空气质量排名；"202003": 当月空气质量排名；"2019": 当年空气质量排名；
    :type date: str
    :return: 指定 date 类型的空气质量排名数据
    :rtype: pandas.DataFrame
    """
    if len(date) == 4:
        date = date
    elif len(date) == 6:
        date = "-".join([date[:4], date[4:6]])
    elif date == "":
        date = "实时"
    else:
        date = "-".join([date[:4], date[4:6], date[6:]])

    url = "https://www.zq12369.com/environment.php"

    if len(date.split("-")) == 3:
        params = {
            "date": date,
            "tab": "rank",
            "order": "DESC",
            "type": "DAY",
        }
        r = http.get(url, params=params, headers=_HEADERS)
        return pd.read_html(StringIO(r.text))[1].iloc[1:, :]
    elif len(date.split("-")) == 2:
        params = {
            "month": date,
            "tab": "rank",
            "order": "DESC",
            "type": "MONTH",
        }
        r = http.get(url, params=params, headers=_HEADERS)
        return pd.read_html(StringIO(r.text))[2].iloc[1:, :]
    elif len(date.split("-")) == 1 and date != "实时":
        params = {
            "year": date,
            "tab": "rank",
            "order": "DESC",
            "type": "YEAR",
        }
        r = http.get(url, params=params, headers=_HEADERS)
        return pd.read_html(StringIO(r.text))[3].iloc[1:, :]
    if date == "实时":
        params = {
            "tab": "rank",
            "order": "DESC",
            "type": "MONTH",
        }
        r = http.get(url, params=params, headers=_HEADERS)
        return pd.read_html(StringIO(r.text))[0].iloc[1:, :]


if __name__ == "__main__":
    alternative_air_city_table_zhenqi_df = alternative_air_city_table_zhenqi()
    print(alternative_air_city_table_zhenqi_df)

    alternative_air_quality_watch_point_zhenqi_df = (
        alternative_air_quality_watch_point_zhenqi(
            city="杭州", start_date="20220408", end_date="20220409"
        )
    )
    print(alternative_air_quality_watch_point_zhenqi_df)

    alternative_air_quality_hist_zhenqi_df = alternative_air_quality_hist_zhenqi(
        city="北京",
        period="day",
        start_date="20260901",
        end_date="20261028",
    )
    print(alternative_air_quality_hist_zhenqi_df)

    alternative_air_quality_rank_zhenqi_df = alternative_air_quality_rank_zhenqi()
    print(alternative_air_quality_rank_zhenqi_df)

    alternative_air_city_list_zhenqi_df = alternative_air_city_list_zhenqi()
    print(alternative_air_city_list_zhenqi_df)

    alternative_air_quality_point_zhenqi_df = alternative_air_quality_point_zhenqi()
    print(alternative_air_quality_point_zhenqi_df)

    alternative_air_quality_realtime_zhenqi_df = (
        alternative_air_quality_realtime_zhenqi()
    )
    print(alternative_air_quality_realtime_zhenqi_df)

    alternative_air_quality_forecast_zhenqi_df = (
        alternative_air_quality_forecast_zhenqi()
    )
    print(alternative_air_quality_forecast_zhenqi_df)
