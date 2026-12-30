"""上海金、上海银基准价的日期应为北京时间的交易日。"""

import datetime
from types import SimpleNamespace

import pytest

from akshare.spot import spot_sge


@pytest.mark.parametrize(
    "fetch, first_day, late, early",
    [
        # 首个交易日与当日公布的基准价
        (
            spot_sge.spot_golden_benchmark_sge,
            datetime.date(2016, 4, 19),
            257.29,
            256.92,
        ),
        (
            spot_sge.spot_silver_benchmark_sge,
            datetime.date(2019, 10, 14),
            4286.0,
            4284.0,
        ),
    ],
)
def test_benchmark_trade_date(monkeypatch, fetch, first_day, late, early):
    # 用北京时间零点的毫秒时间戳表示交易日，对应 UTC 前一日的 16:00。
    beijing = datetime.timezone(datetime.timedelta(hours=8))
    midnight = datetime.datetime.combine(first_day, datetime.time(), tzinfo=beijing)
    timestamp = int(midnight.timestamp() * 1000)
    payload = {"wp": [[timestamp, late]], "zp": [[timestamp, early]]}
    response = SimpleNamespace(json=lambda: payload)
    monkeypatch.setattr(spot_sge.http, "post", lambda *args, **kwargs: response)

    result = fetch()

    assert list(result.columns) == ["交易时间", "晚盘价", "早盘价"]
    assert result.values.tolist() == [[first_day, late, early]]
