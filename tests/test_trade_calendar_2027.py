"""内置交易日历 calendar.json 的 2027 年数据，离线检查"""

import datetime

from akshare.futures import cons


def test_calendar_is_sorted_and_covers_2027():
    calendar = cons.get_calendar()
    assert calendar == sorted(set(calendar))
    days = [day for day in calendar if day.startswith("2027")]
    assert len(days) == 243
    assert (days[0], days[-1]) == ("20270104", "20271231")
    assert all(datetime.datetime.strptime(day, "%Y%m%d").weekday() < 5 for day in days)


def test_first_trading_day_of_2027():
    assert cons.last_trading_day("20270104") == "20261231"
    assert cons.get_latest_data_date(datetime.datetime(2027, 1, 5, 18, 0)) == "20270105"


def test_spring_festival_2027():
    calendar = cons.get_calendar()
    assert "20270204" in calendar
    assert not [day for day in calendar if "20270205" <= day <= "20270214"]
    assert cons.last_trading_day("20270215") == "20270204"
