"""Paginated report list of old.police.am: items (link, title, publication time) and pagination."""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from urllib.parse import unquote

from lxml import html as lxml_html


@dataclass
class ListItem:
    slug: str            # file name of /news/view/<slug>.html, e.g. operativ150426
    href: str            # site-relative link as on the page
    title: str
    published_at: str    # ISO 8601 local time (Asia/Yerevan), e.g. 2026-04-15T10:08:00
    category: str | None


SLUG_RE = re.compile(r"/news/view/([^/]+)\.html$")


def parse_date(text: str) -> str:
    """``15.04.2026 10:08`` -> ``2026-04-15T10:08:00``."""
    return dt.datetime.strptime(text.strip(), "%d.%m.%Y %H:%M").isoformat()


def slug_of(href: str) -> str:
    m = SLUG_RE.search(unquote(href))
    if not m:
        raise ValueError(f"not a report link: {href}")
    return m.group(1)


def parse_list_page(html: str | bytes) -> tuple[list[ListItem], int | None]:
    """Items of one list page and the highest page number shown in the pager (None without a pager)."""
    doc = lxml_html.fromstring(html)
    items: list[ListItem] = []
    for li in doc.xpath("//li[contains(@class,'combo_hover')][.//a[contains(@class,'news_title')]]"):
        a = li.xpath(".//a[contains(@class,'news_title')]")[0]
        href = a.get("href")
        date = li.xpath(".//div[@class='news_date']/text()")
        cat = li.xpath(".//div[@class='news_category']//a/text()")
        items.append(
            ListItem(
                slug=slug_of(href),
                href=unquote(href),
                title=" ".join(a.text_content().split()),
                published_at=parse_date(date[0]) if date else "",
                category=cat[0].strip() if cat else None,
            )
        )
    pages = [int(x) for x in doc.xpath("//div[@class='paging']//a/@rel") if x.isdigit()]
    return items, (max(pages) if pages else None)
