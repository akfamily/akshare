#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/12/12 15:00
Desc: 新闻联播文字稿
https://tv.cctv.com/lm/xwlb
"""

import warnings

import pandas as pd
from bs4 import BeautifulSoup

from akshare.exceptions import DataParsingError, InvalidParameterError
from akshare.utils import http
from akshare.utils.tqdm import get_tqdm


# 正文开头的固定前缀，按原文的全角与半角括号两种写法都匹配
_CONTENT_PREFIXES = (
    "央视网消息(新闻联播)：",
    "央视网消息（新闻联播）：",
    "(新闻联播)：",
    "（新闻联播）：",
)


def _clean_title(title: str) -> str:
    """
    去掉标题开头的 [视频] 标记
    原先用 strip("[视频]")，会按字符集合删除两端所有的 [、视、频、]，
    以“视频”结尾的标题会被截掉末尾两个字
    """
    return title.strip().removeprefix("[视频]").strip().replace("\n", " ")


def _clean_content(content: str) -> str:
    """
    去掉正文开头的“央视网消息（新闻联播）：”等前缀
    原先用 strip 按字符集合删除，正文若以“新”“央”“视”等字开头会被误删
    """
    content = content.strip()
    for prefix in _CONTENT_PREFIXES:
        if content.startswith(prefix):
            content = content[len(prefix) :]
            break
    return content.strip().replace("\n", " ")


_EARLIEST_DATE = "20160203"


def alternative_news_cctv(date: str = "20240424") -> pd.DataFrame:
    """
    新闻联播文字稿
    https://tv.cctv.com/lm/xwlb
    :param date: 需要获取数据的日期；20160203 及以后
    :type date: str
    :return: 新闻联播文字稿
    :rtype: pandas.DataFrame
    """
    date = str(date).replace("-", "")
    if len(date) != 8 or not date.isdigit():
        raise InvalidParameterError(
            f"date 应为 YYYYMMDD 格式的日期，如 '20240424'，收到 {date!r}"
        )
    if date < _EARLIEST_DATE:
        # 2016-02-03 以前的目录页仍在，但文章页已只剩空壳或域名已停用，
        # 原先会逐篇请求几十秒后返回空表
        raise InvalidParameterError(
            f"央视网已无法获取 {_EARLIEST_DATE} 以前的新闻联播文字稿，收到 {date}"
        )
    url = f"https://tv.cctv.com/lm/xwlb/day/{date}.shtml"
    r = http.get(url)
    r.encoding = "utf-8"
    soup = BeautifulSoup(r.text, "lxml")
    # 第一项是整期节目的视频，不是单条新闻
    page_url = [
        item.find("a")["href"]
        for item in soup.find_all("li")[1:]
        if item.find("a", href=True)
    ]
    headers = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,"
        "image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
        "Accept-Encoding": "gzip, deflate",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Cache-Control": "no-cache",
        "Host": "tv.cctv.com",
        "Pragma": "no-cache",
        "Proxy-Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/92.0.4515.159 Safari/537.36",
    }
    title_list = []
    content_list = []
    skipped = []
    tqdm = get_tqdm()
    for page in tqdm(page_url, leave=False):
        r = http.get(page, headers=headers)
        if r.status_code == 404:
            # 个别文章在上游已被删除
            skipped.append(page)
            continue
        r.encoding = "utf-8"
        soup = BeautifulSoup(r.text, features="lxml")
        title_tag = soup.find("h3") or soup.find(name="div", attrs={"class": "tit"})
        content_tag = soup.find(name="div", attrs={"class": "cnt_bd"}) or soup.find(
            name="div", attrs={"class": "content_area"}
        )
        if title_tag is None or content_tag is None:
            skipped.append(page)
            continue
        title_list.append(_clean_title(title_tag.text))
        content_list.append(_clean_content(content_tag.text))
    if page_url and not title_list:
        raise DataParsingError(
            f"{date} 的 {len(page_url)} 篇新闻联播文字稿都没能取到，"
            f"页面结构可能已改变，如 {skipped[0]}"
        )
    if skipped:
        warnings.warn(
            f"{date} 的新闻联播有 {len(skipped)} 篇文字稿取不到（上游已删除或没有正文），"
            f"已跳过：{', '.join(skipped)}",
            stacklevel=2,
        )
    temp_df = pd.DataFrame(
        {
            "date": [date] * len(title_list),
            "title": title_list,
            "content": content_list,
        }
    )
    return temp_df


if __name__ == "__main__":
    alternative_news_cctv_df = alternative_news_cctv(date="20240424")
    print(alternative_news_cctv_df)
