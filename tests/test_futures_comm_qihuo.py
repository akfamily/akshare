#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/10/30
Desc: futures_fee_9qihuo 的请求次数与响应校验测试

九期网限流较严。早先 symbol="所有" 时每处理一个交易所就重新取一次页面，
一次调用共发 14 个请求，自身就会触发 429；而 429 页面里没有表格，
最终报出 ValueError: No tables found 或 AttributeError: 'NoneType' object
has no attribute 'previous'，用户无从判断是被限流了。

本测试全程不联网：用 monkeypatch 顶替 requests.Session.get，与
test_legu_csrf.py 的做法一致。
"""

import pytest
import requests

from akshare.exceptions import APIError, DataParsingError, RateLimitError
from akshare.futures.futures_comm_qihuo import futures_fee_9qihuo

NGINX_429_BODY = (
    "<html>\r\n<head><title>429 Too Many Requests</title></head>\r\n"
    "<body>\r\n<center><h1>429 Too Many Requests</h1></center>\r\n"
    "<hr><center>nginx</center>\r\n</body>\r\n</html>\r\n"
)


def _fake_response(status_code: int, text: str) -> requests.Response:
    """
    造一个只带状态码与正文的响应对象
    """
    response = requests.Response()
    response.status_code = status_code
    response._content = text.encode("utf-8")
    response.encoding = "utf-8"
    return response


@pytest.fixture
def respond(monkeypatch):
    """
    让所有 Session.get 返回同一个响应，并记录请求次数
    """
    calls = []

    def install(status_code: int, text: str):
        def fake_get(self, url, **kwargs):
            calls.append(url)
            return _fake_response(status_code, text)

        monkeypatch.setattr(requests.Session, "get", fake_get)
        return calls

    return install


def test_429_raises_rate_limit_error(respond):
    respond(429, NGINX_429_BODY)
    with pytest.raises(RateLimitError, match="429"):
        futures_fee_9qihuo(symbol="所有")


def test_other_error_status_raises_api_error(respond):
    respond(503, "<html><body>Service Unavailable</body></html>")
    with pytest.raises(APIError) as excinfo:
        futures_fee_9qihuo(symbol="所有")
    assert excinfo.value.status_code == 503


def test_page_without_update_time_raises_parsing_error(respond):
    calls = respond(200, "<html><body><p>改版后的页面</p></body></html>")
    with pytest.raises(DataParsingError, match="更新时间"):
        futures_fee_9qihuo(symbol="所有")
    # 首页取 Cookie 一次、手续费页一次，不再按交易所重复取页
    assert len(calls) == 2


def _sample_fee_row(open_fee: str, close_yesterday: str, close_today: str) -> dict:
    """构造一行手续费表数据"""
    return {
        "合约品种": "沪银2701 (ag2701)",
        "现价": "14800",
        "涨/跌停板": "16280/13320",
        "保证金-买开": "17%",
        "保证金-卖开": "17%",
        "保证金-保证金/每手": "25160元",
        "手续费标准-开仓": open_fee,
        "手续费标准-平昨": close_yesterday,
        "手续费标准-平今": close_today,
        "每跳毛利": "15",
        "手续费(开+平)": "14.8元",
        "每跳净利": "0.2",
        "备注": "主力合约",
    }


def test_fee_ratio_with_new_permille_symbol():
    """页面改用 ‱ 写法后，比例列仍应取到数值，如 0.5‱ 对应 0.00005"""
    import pandas as pd

    from akshare.futures.futures_comm_qihuo import _futures_comm_qihuo_process

    df = pd.DataFrame(
        [
            _sample_fee_row("0.5‱ (7.4元)", "0.5‱ (7.4元)", "0.5‱ (7.4元)"),
            _sample_fee_row("0.1‱ (1.5元)", "0.1‱ (1.5元)", "0.1‱ (1.5元)"),
            _sample_fee_row("20元", "10元", "0元"),
        ]
    )
    result = _futures_comm_qihuo_process(
        df, name="上海期货交易所", update_time=("t1", "t2")
    )
    assert result["手续费标准-开仓-万分之"].tolist()[:2] == [0.00005, 0.00001]
    assert result["手续费标准-平昨-万分之"].tolist()[:2] == [0.00005, 0.00001]
    assert result["手续费标准-平今-万分之"].tolist()[:2] == [0.00005, 0.00001]
    # 按手收取的合约没有比例，金额列保留元数
    assert pd.isna(result["手续费标准-开仓-万分之"].iloc[2])
    assert result["手续费标准-开仓-元"].tolist() == ["7.4", "1.5", "20"]
    assert result["手续费标准-平今-元"].iloc[2] == "0"


def test_fee_ratio_with_old_text_format():
    """旧写法 0.5/万分之 (4元) 也应继续识别"""
    from akshare.futures.futures_comm_qihuo import _futures_comm_qihuo_parse_fee

    import pandas as pd

    ratio, yuan = _futures_comm_qihuo_parse_fee(
        pd.Series(["0.5/万分之 (4元)", "0.5‱ (7.4元)", "20元"])
    )
    assert ratio.tolist()[:2] == [0.00005, 0.00005]
    assert pd.isna(ratio.iloc[2])
    assert yuan.tolist() == ["4", "7.4", "20"]
