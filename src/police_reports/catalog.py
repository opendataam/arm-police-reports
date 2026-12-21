"""Step 1: crawl the paginated report list in every language -> data/catalog/reports.json.

The Armenian list is the master list: 100 reports per page, newest first. Its pager is a
sliding window, so pages are requested one after another until a page has no items (or
repeats the previous one).

The Russian and English lists are the *same pages filtered to the reports that have a
translation*: page N of /ru/ shows the translated reports among those of page N of the
Armenian list, so a ru/en page can be empty while later pages are not. They are crawled
over the full range of Armenian page numbers.

Raw list pages are kept in data/raw/list/<lang>/page-NNNN.html.gz.
"""

from __future__ import annotations

import logging

from . import config
from .http import Client, NotFound
from .parsers.listing import parse_list_page
from .utils import read_json, utc_now, write_gz, write_json

log = logging.getLogger(__name__)

CATALOG_FILE = config.CATALOG_DIR / "reports.json"
MASTER_LANG = "hy"


def _crawl_lang(client: Client, lang: str, found: dict, max_pages: int | None, last_page: int | None) -> int:
    """Crawl one language; returns the number of the last page with items.

    ``last_page`` given: read pages 1..last_page regardless of empty pages (translations);
    otherwise stop at the first empty/repeated page.
    """
    prev_slugs: list[str] | None = None
    last_with_items = 0
    page = 1
    while True:
        if max_pages is not None and page > max_pages:
            break
        if last_page is not None and page > last_page:
            break
        url = config.list_url(lang, page)
        try:
            r = client.get(url)
        except NotFound:
            log.info("%s page %d: 404, stop", lang, page)
            break
        items, _ = parse_list_page(r.content)
        slugs = [i.slug for i in items]
        if last_page is None and (not items or slugs == prev_slugs):
            log.info("%s page %d: no new items, stop", lang, page)
            break
        write_gz(config.LIST_DIR / lang / f"page-{page:04d}.html.gz", r.content)
        for it in items:
            found.setdefault((lang, it.slug), {
                "lang": lang,
                "slug": it.slug,
                "url": config.absolute_url(it.href),
                "title": it.title,
                "published_at": it.published_at,
                "category": it.category,
                "list_page": page,
                "listed_at": utc_now(),
            })
        if items:
            last_with_items = page
            log.info("%s page %d: %d items (%s .. %s)", lang, page, len(items), items[0].published_at, items[-1].published_at)
        else:
            log.debug("%s page %d: empty", lang, page)
        prev_slugs = slugs
        page += 1
    return last_with_items


def crawl(langs: tuple[str, ...] = tuple(config.LANGS), max_pages: int | None = None, client: Client | None = None) -> list[dict]:
    """Crawl list pages; with ``max_pages`` only the first N pages are read (update mode) and merged
    into the existing catalog."""
    client = client or Client()
    old = {(r["lang"], r["slug"]): r for r in read_json(CATALOG_FILE, [])}
    found: dict[tuple[str, str], dict] = {}
    # the Armenian list defines the page range of the translated lists
    n_pages = _crawl_lang(client, MASTER_LANG, found if MASTER_LANG in langs else {}, max_pages, None)
    for lang in langs:
        if lang != MASTER_LANG:
            _crawl_lang(client, lang, found, max_pages, n_pages)
    if max_pages is not None or set(langs) != set(config.LANGS):  # partial crawl: keep everything known before
        for key, rec in old.items():
            found.setdefault(key, rec)
    rows = sorted(found.values(), key=lambda r: (r["lang"], r["published_at"], r["slug"]))
    write_json(CATALOG_FILE, rows)
    log.info("catalog: %d reports -> %s", len(rows), CATALOG_FILE)
    return rows
