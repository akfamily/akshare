"""同花顺财务接口的市场代码判断：301、302、689 开头的代码也要能识别。"""

import pytest

from akshare.exceptions import InvalidParameterError
from akshare.stock.finance import stock_finance_ths as module


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("000063", 33),
        ("300750", 33),
        ("301269", 33),
        ("302132", 33),
        ("600000", 17),
        ("688981", 17),
        ("689009", 17),
        ("920599", 151),
    ],
)
def test_market_code_covers_all_prefixes(code, expected):
    assert module.__get_market_code(code) == expected


def test_short_code_raises_invalid_parameter():
    # 过去是 raise 一个字符串，只会抛出 TypeError
    with pytest.raises(InvalidParameterError):
        module.__get_market_code("6000")
