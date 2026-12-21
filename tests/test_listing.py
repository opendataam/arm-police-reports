"""List page parser: items, dates, pager (fixture: first Armenian list page, saved 2026-12-21)."""

import gzip
from pathlib import Path

from police_reports import config
from police_reports.parsers.listing import parse_date, parse_list_page, slug_of

FIXTURES = Path(__file__).parent / "fixtures"


def test_list_page():
    items, max_page = parse_list_page(gzip.decompress((FIXTURES / "list_hy_page1.html.gz").read_bytes()))
    assert len(items) == 100
    assert max_page == 10
    first = items[0]
    assert first.slug == "operativ150426"
    assert first.published_at == "2026-04-15T10:08:00"
    assert first.title.startswith("Օպերատիվ իրավիճակը հանրապետությունում")
    assert {i.category for i in items} == {config.CATEGORY_TITLE_HY}


def test_helpers():
    assert parse_date("05.11.2025 10:35") == "2025-11-05T10:35:00"
    assert slug_of("/news/view/1or141125.html") == "1or141125"
    assert config.list_url("ru", 3).startswith("https://old.police.am/ru/%D5%B6")
    assert config.list_url("ru", 3).endswith("-3.html")
