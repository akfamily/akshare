"""基金业协会私募基金公示的分页测试。"""

from datetime import date

import pytest

from akshare.fund import fund_amac


def _mock_pages(monkeypatch, total_pages):
    requested = []

    class Response:
        def __init__(self, page):
            self.page = page

        def json(self):
            row = {
                "fundName": f"基金{self.page + 1}",
                "managerName": "管理人",
                "managerType": "证券投资",
                "workingState": "正在运作",
                "putOnRecordDate": 1704153600000,
                "establishDate": 1704067200000,
                "mandatorName": "托管人",
            }
            return {
                "totalPages": total_pages,
                "content": [row] if 0 <= self.page < total_pages else [],
            }

    def post(url, *, params, **kwargs):
        page = int(params["page"])
        requested.append(page)
        return Response(page)

    monkeypatch.setattr(fund_amac, "_post", post)
    return requested


def test_default_end_page_includes_records_after_page_2000(monkeypatch):
    requested = _mock_pages(monkeypatch, 2002)
    df = fund_amac.fund_private_fund_info_amac(start_page="2000")
    assert df["基金名称"].tolist() == ["基金2000", "基金2001", "基金2002"]
    assert df["建立时间"].iat[0] == date(2024, 1, 1)
    assert df["备案时间"].iat[0] == date(2024, 1, 2)
    assert requested[-3:] == [1999, 2000, 2001]


def test_explicit_end_page_is_inclusive(monkeypatch):
    _mock_pages(monkeypatch, 2002)
    df = fund_amac.fund_private_fund_info_amac(start_page="1999", end_page="2000")
    assert df["基金名称"].tolist() == ["基金1999", "基金2000"]


def test_stop_at_last_page_and_fetch_each_page_once(monkeypatch):
    requested = _mock_pages(monkeypatch, 2)
    df = fund_amac.fund_private_fund_info_amac(end_page="3")
    assert df["基金名称"].tolist() == ["基金1", "基金2"]
    assert requested == [0, 1]


@pytest.mark.parametrize(("total", "start"), [(0, "1"), (2, "3")])
def test_empty_page_range_preserves_columns(monkeypatch, total, start):
    _mock_pages(monkeypatch, total)
    df = fund_amac.fund_private_fund_info_amac(start_page=start)
    assert df.empty
    assert list(df.columns) == [
        "基金名称",
        "私募基金管理人名称",
        "私募基金管理人类型",
        "运行状态",
        "备案时间",
        "建立时间",
        "托管人名称",
    ]
