#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/22 15:00
Desc: 股票指数成份股数据，新浪有两个接口，这里使用老接口：
新接口：https://vip.stock.finance.sina.com.cn/mkt/#zhishu_000001
老接口：https://vip.stock.finance.sina.com.cn/corp/view/vII_NewestComponent.php?page=1&indexid=399639
"""

import math
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO, StringIO

import pandas as pd
from bs4 import BeautifulSoup

from akshare.utils import jsonish
from akshare.utils import http

_CONS_COLUMNS = ["品种代码", "品种名称", "纳入日期"]
_INCLUSION_LOOKUP_WORKERS = 8
_SINA_NEWEST_COMPONENT_PAGE = (
    "https://vip.stock.finance.sina.com.cn/corp/view/"
    "vII_NewestComponent.php?page={page}&indexid={symbol}"
)
_SINA_STOCK_INDEX_PAGE = (
    "https://vip.stock.finance.sina.com.cn/corp/go.php/"
    "vCI_CorpXiangGuan/stockid/{code}.phtml"
)
_EM_INDEX_COMPONENT_URL = "https://datacenter-web.eastmoney.com/api/data/v1/get"
_EM_INDEX_COMPONENT_PAGE_SIZE = 500


def index_stock_cons_sina(symbol: str = "000300") -> pd.DataFrame:
    """
    新浪新版股票指数成份页面，目前该接口可获取指数数量较少
    https://vip.stock.finance.sina.com.cn/mkt/#zhishu_000040
    :param symbol: 指数代码
    :type symbol: str
    :return: 指数的成份股
    :rtype: pandas.DataFrame
    """
    if symbol == "000300":
        symbol = "hs300"
        url = (
            "https://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php"
            "/Market_Center.getHQNodeStockCountSimple"
        )
        params = {"node": f"{symbol}"}
        r = http.get(url, params=params)
        page_num = math.ceil(int(r.json()) / 80) + 1
        temp_df = pd.DataFrame()
        for page in range(1, page_num):
            url = "https://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData"
            params = {
                "page": str(page),
                "num": "80",
                "sort": "symbol",
                "asc": "1",
                "node": "hs300",
                "symbol": "",
                "_s_r_a": "init",
            }
            r = http.get(url, params=params)
            temp_df = pd.concat(
                objs=[temp_df, pd.DataFrame(jsonish.loads(r.text))], ignore_index=True
            )
        return temp_df

    url = "https://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeDataSimple"
    params = {
        "page": 1,
        "num": "3000",
        "sort": "symbol",
        "asc": "1",
        "node": f"zhishu_{symbol}",
        "_s_r_a": "setlen",
    }
    r = http.get(url, params=params)
    temp = pd.DataFrame(jsonish.loads(r.text))
    return temp


def index_stock_info() -> pd.DataFrame:
    """
    聚宽-指数数据-指数列表
    https://www.joinquant.com/data/dict/indexData
    :return: 指数信息的数据框
    :rtype: pandas.DataFrame
    """
    url = "https://www.joinquant.com/data/dict/indexData"
    r = http.get(url)
    r.encoding = "utf-8"
    index_df = pd.read_html(StringIO(r.text))[0]
    index_df["指数代码"] = index_df["指数代码"].str.split(".", expand=True)[0]
    index_df.columns = ["index_code", "display_name", "publish_date", "-", "-"]
    temp_df = index_df[["index_code", "display_name", "publish_date"]].copy()
    return temp_df


def _normalize_cons_codes(temp_df: pd.DataFrame) -> pd.DataFrame:
    """
    统一成份股三列，并把品种代码补齐为 6 位
    :param temp_df: 原始成份股表
    :type temp_df: pandas.DataFrame
    :return: 规范化后的成份股表
    :rtype: pandas.DataFrame
    """
    temp_df = temp_df.iloc[:, :3].copy()
    temp_df.columns = _CONS_COLUMNS
    temp_df["品种代码"] = temp_df["品种代码"].astype(str).str.zfill(6)
    return temp_df.reset_index(drop=True)


def _fetch_sina_index_stock_cons(symbol: str) -> pd.DataFrame:
    """
    抓取新浪最新成份 HTML 分页。该页按纳入日期排序且没有唯一一次序，
    相邻页会在同一纳入日期的边界上重叠，直接拼接会出现重复代码
    :param symbol: 指数代码
    :type symbol: str
    :return: 可能含重复代码的成份股表
    :rtype: pandas.DataFrame
    """
    url = (
        "https://vip.stock.finance.sina.com.cn/corp/go.php/"
        f"vII_NewestComponent/indexid/{symbol}.phtml"
    )
    r = http.get(url)
    r.encoding = "gb2312"
    soup = BeautifulSoup(r.text, "lxml")
    page_num = (
        soup.find(attrs={"class": "table2"})
        .find("td")
        .find_all("a")[-1]["href"]
        .split("page=")[-1]
        .split("&")[0]
    )
    if page_num == "#":
        temp_df = pd.read_html(StringIO(r.text), header=0, skiprows=1)[3]
        return _normalize_cons_codes(temp_df)

    frames = []
    for page in range(1, int(page_num) + 1):
        page_url = _SINA_NEWEST_COMPONENT_PAGE.format(page=page, symbol=symbol)
        r = http.get(page_url)
        r.encoding = "gb2312"
        frames.append(pd.read_html(StringIO(r.text), header=1)[3])
    temp_df = pd.concat(objs=frames, ignore_index=True)
    return _normalize_cons_codes(temp_df)


def _csindex_cons_roster(symbol: str) -> pd.DataFrame | None:
    """
    中证指数网成份券名单，含代码与名称；页面不存在时返回 None
    :param symbol: 指数代码
    :type symbol: str
    :return: 成份券代码与名称，失败时为 None
    :rtype: pandas.DataFrame or None
    """
    url = (
        "https://oss-ch.csindex.com.cn/static/"
        f"html/csindex/public/uploads/file/autofile/cons/{symbol}cons.xls"
    )
    try:
        response = http.get(url)
        content = response.content or b""
        # 未覆盖的指数会返回 JPEG 占位图，而不是 Excel
        if content[:2] not in (b"\xd0\xcf", b"PK"):
            return None
        cons_df = pd.read_excel(BytesIO(content))
    except Exception:
        return None
    if cons_df is None or cons_df.empty or cons_df.shape[1] < 6:
        return None
    roster = pd.DataFrame(
        {
            "品种代码": cons_df.iloc[:, 4].astype(str).str.zfill(6),
            "品种名称": cons_df.iloc[:, 5].astype(str),
        }
    )
    return roster.drop_duplicates(subset=["品种代码"], ignore_index=True)


def _eastmoney_cons_roster(symbol: str) -> pd.DataFrame | None:
    """
    东方财富指数成份代码名单。该报表不含名称与纳入日期，只用于补全代码
    :param symbol: 指数代码
    :type symbol: str
    :return: 成份代码表，失败时为 None
    :rtype: pandas.DataFrame or None
    """
    codes: list[str] = []
    page = 1
    total_pages = 1
    try:
        while page <= total_pages:
            params = {
                "reportName": "RPT_INDEX_COMPONENT",
                "columns": "ALL",
                "filter": f'(INDEX_CODE="{symbol}")',
                "pageNumber": page,
                "pageSize": _EM_INDEX_COMPONENT_PAGE_SIZE,
                "sortColumns": "SECURITY_CODE",
                "sortTypes": "1",
                "source": "WEB",
                "client": "WEB",
            }
            payload = http.get(_EM_INDEX_COMPONENT_URL, params=params).json()
            result = payload.get("result") if isinstance(payload, dict) else None
            if not isinstance(result, dict):
                return None
            rows = result.get("data") or []
            if page == 1:
                total_pages = int(result.get("pages") or 1)
                if not rows:
                    return None
            for row in rows:
                code = str(row.get("SECURITY_CODE", "")).zfill(6)
                if code and code != "000000":
                    codes.append(code)
            page += 1
    except Exception:
        return None
    if not codes:
        return None
    roster = pd.DataFrame({"品种代码": codes})
    return roster.drop_duplicates(subset=["品种代码"], ignore_index=True)


def _complete_cons_roster(symbol: str, min_count: int = 0) -> pd.DataFrame | None:
    """
    优先用中证指数网完整名单；名单缺失或不比当前结果更完整时，再取东方财富成份代码
    :param symbol: 指数代码
    :type symbol: str
    :param min_count: 当前已去重的成份数量，完整名单应不少于该值
    :type min_count: int
    :return: 完整成份名单，均失败时为 None
    :rtype: pandas.DataFrame or None
    """
    roster = _csindex_cons_roster(symbol)
    if roster is not None and len(roster) > min_count:
        return roster
    em_roster = _eastmoney_cons_roster(symbol)
    if em_roster is None or em_roster.empty:
        return roster
    if roster is None or len(em_roster) > len(roster):
        return em_roster
    return roster


def _sina_stock_inclusion(code: str, symbol: str) -> tuple[str, str]:
    """
    从新浪个股所属指数页读取指定指数当前成份的名称与纳入日期
    :param code: 股票代码
    :type code: str
    :param symbol: 指数代码
    :type symbol: str
    :return: (品种名称, 纳入日期)，缺失时对应空字符串
    :rtype: tuple[str, str]
    """
    url = _SINA_STOCK_INDEX_PAGE.format(code=code)
    try:
        r = http.get(url)
        r.encoding = "gb2312"
        soup = BeautifulSoup(r.text, "lxml")
    except Exception:
        return "", ""

    name = ""
    title = soup.title.get_text(strip=True) if soup.title else ""
    if title:
        name = title.split("(", 1)[0].strip()

    table = soup.find("table", attrs={"id": "Table2"})
    if table is None:
        for candidate in soup.find_all("table"):
            header_text = candidate.get_text(" ", strip=True)
            if "指数代码" in header_text and "进入日期" in header_text:
                table = candidate
                break
    if table is None:
        return name, ""

    current_date = ""
    fallback_date = ""
    for row in table.find_all("tr"):
        cells = [cell.get_text(strip=True) for cell in row.find_all(["td", "th"])]
        if len(cells) < 3 or cells[1] != symbol:
            continue
        entry_date = cells[2]
        exit_date = cells[3] if len(cells) > 3 else ""
        if not entry_date:
            continue
        if not exit_date:
            current_date = entry_date
            break
        if entry_date > fallback_date:
            fallback_date = entry_date
    return name, current_date or fallback_date


def _repair_sina_cons_overlap(symbol: str, temp_df: pd.DataFrame) -> pd.DataFrame:
    """
    新浪分页重叠时先按代码去重，再用完整成份名单补回被跳过的股票。
    补回行的纳入日期取自新浪个股所属指数页，以保持原有三列结构
    :param symbol: 指数代码
    :type symbol: str
    :param temp_df: 新浪分页拼接结果
    :type temp_df: pandas.DataFrame
    :return: 去重并补全后的成份股表
    :rtype: pandas.DataFrame
    """
    if temp_df.empty or not temp_df["品种代码"].duplicated().any():
        return temp_df

    repaired = temp_df.drop_duplicates(subset=["品种代码"], keep="first").copy()
    roster = _complete_cons_roster(symbol, min_count=len(repaired))
    if roster is None or roster.empty:
        return repaired.reset_index(drop=True)

    missing_codes = [
        code
        for code in roster["品种代码"].tolist()
        if code not in set(repaired["品种代码"])
    ]
    if not missing_codes:
        return repaired.reset_index(drop=True)

    name_map = {}
    if "品种名称" in roster.columns:
        name_map = dict(zip(roster["品种代码"], roster["品种名称"]))

    def _lookup(code: str) -> tuple[str, str, str]:
        page_name, entry_date = _sina_stock_inclusion(code, symbol)
        return code, page_name, entry_date

    workers = min(_INCLUSION_LOOKUP_WORKERS, len(missing_codes))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        lookups = list(pool.map(_lookup, missing_codes))

    extra_rows = [
        {
            "品种代码": code,
            "品种名称": page_name or name_map.get(code, ""),
            "纳入日期": entry_date,
        }
        for code, page_name, entry_date in lookups
    ]
    repaired = pd.concat(
        objs=[repaired, pd.DataFrame(extra_rows, columns=_CONS_COLUMNS)],
        ignore_index=True,
    )
    repaired = repaired.sort_values(by=["纳入日期"], ascending=False, kind="mergesort")
    return repaired.reset_index(drop=True)


def index_stock_cons(symbol: str = "399639") -> pd.DataFrame:
    """
    最新股票指数的成份股目录
    https://vip.stock.finance.sina.com.cn/corp/view/vII_NewestComponent.php?page=1&indexid=399639
    新浪分页按纳入日期排列且缺少唯一一次序，相邻页可能重叠并漏掉成份股。
    发现重复代码时，用中证指数网或东方财富的完整名单补回缺失成份，
    纳入日期仍取自新浪，输出列保持为品种代码、品种名称、纳入日期
    :param symbol: 指数代码，可以通过 ak.index_stock_info() 函数获取
    :type symbol: str
    :return: 最新股票指数的成份股目录
    :rtype: pandas.DataFrame
    """
    temp_df = _fetch_sina_index_stock_cons(symbol)
    return _repair_sina_cons_overlap(symbol, temp_df)


def index_stock_cons_csindex(symbol: str = "000300") -> pd.DataFrame:
    """
    中证指数网站-成份股目录
    https://www.csindex.com.cn/zh-CN/indices/index-detail/000300
    :param symbol: 指数代码，可以通过 ak.index_stock_info() 函数获取
    :type symbol: str
    :return: 最新指数的成份股
    :rtype: pandas.DataFrame
    """
    url = (
        f"https://oss-ch.csindex.com.cn/static/"
        f"html/csindex/public/uploads/file/autofile/cons/{symbol}cons.xls"
    )
    r = http.get(url)
    temp_df = pd.read_excel(BytesIO(r.content))
    temp_df.columns = [
        "日期",
        "指数代码",
        "指数名称",
        "指数英文名称",
        "成分券代码",
        "成分券名称",
        "成分券英文名称",
        "交易所",
        "交易所英文名称",
    ]
    temp_df["日期"] = pd.to_datetime(
        temp_df["日期"], format="%Y%m%d", errors="coerce"
    ).dt.date
    temp_df["指数代码"] = temp_df["指数代码"].astype(str).str.zfill(6)
    temp_df["成分券代码"] = temp_df["成分券代码"].astype(str).str.zfill(6)
    return temp_df


def index_stock_cons_weight_csindex(symbol: str = "000300") -> pd.DataFrame:
    """
    中证指数网站-样本权重
    https://www.csindex.com.cn/zh-CN/indices/index-detail/000300
    :param symbol: 指数代码，可以通过 ak.index_stock_info() 接口获取
    :type symbol: str
    :return: 最新指数的成份股权重
    :rtype: pandas.DataFrame
    """
    url = (
        f"https://oss-ch.csindex.com.cn/static/html/csindex/"
        f"public/uploads/file/autofile/closeweight/{symbol}closeweight.xls"
    )
    r = http.get(url)
    temp_df = pd.read_excel(BytesIO(r.content))
    temp_df.columns = [
        "日期",
        "指数代码",
        "指数名称",
        "指数英文名称",
        "成分券代码",
        "成分券名称",
        "成分券英文名称",
        "交易所",
        "交易所英文名称",
        "权重",
    ]
    temp_df["日期"] = pd.to_datetime(
        temp_df["日期"], format="%Y%m%d", errors="coerce"
    ).dt.date
    temp_df["指数代码"] = temp_df["指数代码"].astype(str).str.zfill(6)
    temp_df["成分券代码"] = temp_df["成分券代码"].astype(str).str.zfill(6)
    temp_df["权重"] = pd.to_numeric(temp_df["权重"], errors="coerce")
    return temp_df


if __name__ == "__main__":
    index_stock_cons_csindex_df = index_stock_cons_csindex(symbol="000300")
    print(index_stock_cons_csindex_df)

    index_stock_cons_weight_csindex_df = index_stock_cons_weight_csindex(
        symbol="000300"
    )
    print(index_stock_cons_weight_csindex_df)

    index_stock_cons_sina_df = index_stock_cons_sina(symbol="000300")
    print(index_stock_cons_sina_df)

    index_stock_cons_df = index_stock_cons(symbol="000300")
    print(index_stock_cons_df)

    index_stock_info_df = index_stock_info()
    print(index_stock_info_df)
