#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/23
Desc: 真气网加密密钥读取的离线测试

不联网：用 monkeypatch 顶替 http.get，模拟新旧页面返回。
"""

from types import SimpleNamespace

import pytest

from akshare.alternative import alternative_air_zhenqi as zhenqi_module
from akshare.exceptions import DataParsingError

_KEYS_HTML = """
<script>
    var akb33 = "1323";
    var akb34 = "Xl1HFZpUnNjmi3QD";
    var akb35 = "35JW0LGsB=7URanw";
    var akb36 = "J8i=pk0Nb6s9qoAg";
    var akb48 = "HWrc69u0"
</script>
"""


def test_zhenqi_page_keys_reads_history_page(monkeypatch):
    urls = []

    def fake_get(url, **kwargs):
        urls.append(url)
        if url.endswith("/history"):
            return SimpleNamespace(text=_KEYS_HTML)
        return SimpleNamespace(text="<html></html>")

    monkeypatch.setattr(zhenqi_module.http, "get", fake_get)
    keys = zhenqi_module._zhenqi_page_keys()
    assert keys["akb33"] == "1323"
    assert keys["akb48"] == "HWrc69u0"
    assert urls == ["https://www.zq12369.com/history"]


def test_zhenqi_page_keys_falls_back_to_homepage(monkeypatch):
    urls = []

    def fake_get(url, **kwargs):
        urls.append(url)
        if url == "https://www.zq12369.com/":
            return SimpleNamespace(text=_KEYS_HTML)
        return SimpleNamespace(text="<html></html>")

    monkeypatch.setattr(zhenqi_module.http, "get", fake_get)
    keys = zhenqi_module._zhenqi_page_keys()
    assert keys["akb36"] == "J8i=pk0Nb6s9qoAg"
    assert urls == [
        "https://www.zq12369.com/history",
        "https://www.zq12369.com/",
    ]


def test_zhenqi_page_keys_missing_raises(monkeypatch):
    monkeypatch.setattr(
        zhenqi_module.http,
        "get",
        lambda url, **kwargs: SimpleNamespace(text="<html></html>"),
    )
    with pytest.raises(DataParsingError):
        zhenqi_module._zhenqi_page_keys()


class _ApiResp:
    def __init__(self, status_code=200, json_data=None, text=""):
        self.status_code = status_code
        self._json = json_data
        self.text = text

    def json(self):
        return self._json


def _rsc_html(payload_text):
    import json

    return f"<script>self.__next_f.push([1,{json.dumps(payload_text)}])</script>"


def test_air_city_list_zhenqi(monkeypatch):
    def fake_get(url, **kwargs):
        if "api/token" in url:
            return _ApiResp(json_data={"token": "t"})
        return _ApiResp(
            json_data={
                "cities": [
                    {
                        "name": "上海",
                        "slug": "shanghai",
                        "province": "上海",
                        "is168": True,
                    }
                ]
            }
        )

    monkeypatch.setattr(zhenqi_module.http, "get", fake_get)
    df = zhenqi_module.alternative_air_city_list_zhenqi()
    assert df.shape == (1, 4)
    assert list(df.columns) == ["城市", "拼音", "省份", "是否168城"]
    assert bool(df.loc[0, "是否168城"]) is True


def test_air_city_list_zhenqi_token_error(monkeypatch):
    monkeypatch.setattr(
        zhenqi_module.http,
        "get",
        lambda url, **kwargs: _ApiResp(json_data={"error": "缺少访问令牌"}),
    )
    with pytest.raises(zhenqi_module.APIError):
        zhenqi_module.alternative_air_city_list_zhenqi()


def test_air_quality_point_zhenqi(monkeypatch):
    row = [
        "顺义新城",
        "北京",
        "顺义区",
        40.1438,
        116.72,
        41,
        24,
        41,
        4,
        35,
        0.5,
        52,
        "PM10",
        "晴",
        7.3,
        18,
    ]

    def fake_get(url, **kwargs):
        if "api/token" in url:
            return _ApiResp(json_data={"token": "t"})
        return _ApiResp(
            json_data={
                "ok": True,
                "time": "2026-12-23 18:00:00",
                "total": 1,
                "rows": [row],
            }
        )

    monkeypatch.setattr(zhenqi_module.http, "get", fake_get)
    df = zhenqi_module.alternative_air_quality_point_zhenqi()
    assert df.shape == (1, 17)
    assert df.loc[0, "站点名称"] == "顺义新城"
    assert df.loc[0, "AQI"] == 41
    assert df.loc[0, "首要污染物"] == "PM10"


def test_air_quality_point_zhenqi_empty(monkeypatch):
    def fake_get(url, **kwargs):
        if "api/token" in url:
            return _ApiResp(json_data={"token": "t"})
        return _ApiResp(
            json_data={"ok": True, "time": "2026-12-23 18:00:00", "rows": []}
        )

    monkeypatch.setattr(zhenqi_module.http, "get", fake_get)
    df = zhenqi_module.alternative_air_quality_point_zhenqi()
    assert df.empty
    assert df.columns[0] == "数据时间"
    assert len(df.columns) == 17


def test_air_quality_realtime_zhenqi(monkeypatch):
    payload = (
        '"time":"2026-12-23 20:00",'
        '"cities":[{"city":"包头","slug":"baotou","lat":40.6,"lon":109.8,'
        '"aqi":211,"level":"重度污染","quality":"重度污染","primary":"PM2.5",'
        '"pm25":161,"pm10":161,"so2":12,"no2":86,"co":1.4,"o3":11,'
        '"weather":{"temp":null,"wind":"东风","windLevel":3,"windAngle":90,"text":null}}]'
    )
    monkeypatch.setattr(
        zhenqi_module.http,
        "get",
        lambda url, **kwargs: SimpleNamespace(text=_rsc_html(payload)),
    )
    df = zhenqi_module.alternative_air_quality_realtime_zhenqi()
    assert df.shape == (1, 18)
    assert df.loc[0, "城市"] == "包头"
    assert df.loc[0, "数据时间"] == "2026-12-23 20:00"
    assert df.loc[0, "空气质量等级"] == "重度污染"
    assert df.loc[0, "风向"] == "东风"


def test_air_quality_forecast_zhenqi(monkeypatch):
    day_rows = [
        '{"city":"衡水","min":180,"max":230,"mid":205,"primary":"PM2.5",'
        '"weather":"阴","wind":"东北风","windLevel":"2","temp":"-3~7℃",'
        '"level":"重度污染","lat":37.7,"lon":115.6}'
    ]
    payload = (
        '"dates":["2026-12-23","2026-12-24"],'
        '"labels":["今天","明天"],'
        f'"rows":[{day_rows[0]}],'
        f'"rows":[{day_rows[0]}]'
    )
    monkeypatch.setattr(
        zhenqi_module.http,
        "get",
        lambda url, **kwargs: SimpleNamespace(text=_rsc_html(payload)),
    )
    df = zhenqi_module.alternative_air_quality_forecast_zhenqi()
    assert df.shape == (2, 14)
    assert list(df["日期"]) == ["2026-12-23", "2026-12-24"]
    assert list(df["标签"]) == ["今天", "明天"]
    assert df.loc[0, "AQI下限"] == 180
    assert df.loc[0, "AQI上限"] == 230


def test_air_quality_realtime_rsc_missing(monkeypatch):
    monkeypatch.setattr(
        zhenqi_module.http,
        "get",
        lambda url, **kwargs: SimpleNamespace(text="<html></html>"),
    )
    with pytest.raises(zhenqi_module.DataParsingError):
        zhenqi_module.alternative_air_quality_realtime_zhenqi()
