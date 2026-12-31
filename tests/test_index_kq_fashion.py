"""柯桥时尚指数按发布方的指标目录选择子项。"""

from types import SimpleNamespace

import pytest

from akshare import index_kq_fashion
from akshare.index import index_kq_ss


# http://api.idx365.com/index/project/34/struct?depth=3
@pytest.mark.parametrize(
    ("symbol", "code"),
    [
        ("电商运行数", "0201"),
        ("时尚平台拓展数", "0202"),
        ("新产品销售额占比", "0203"),
        ("企业合作占比", "0204"),
        ("品牌传播费用", "0205"),
        ("企业参展次数", "0302"),
        ("外商驻点数量变化", "0303"),
    ],
)
def test_fashion_subindex_uses_its_own_code(monkeypatch, symbol, code):
    def get(url, params):
        assert params["structCode"] == code
        rows = [{"publishTime": "2026-09-30", "indexValue": 105.0}]
        return SimpleNamespace(json=lambda: {"data": rows})

    monkeypatch.setattr(index_kq_ss.http, "get", get)
    assert index_kq_fashion(symbol)["指数"].tolist() == [105.0]
