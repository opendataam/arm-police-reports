"""Collector of the new site of the Police, https://police.mia.gov.am (February 2026 -).

The new site has no section for the daily summaries: they are ordinary news items titled
"Օպերատիվ իրավիճակը հանրապետությունում <period>" ("Operational situation in the republic").
The pages are rendered from a JSON API, which is read directly:

``GET  /api/v1/content/site-context?domain=...``   id of the site
``GET  /api/v1/content/page?slug=all-news``        the page "All news" -> id of its list block
``POST /api/v1/content-display/<block>``           one page of the news list (12 items, newest first)
``POST /api/v1/search``                            full-text search (12 results per page)
``GET  /api/v1/content/article?lang=..&slug=..``   an article with its content blocks

Step 1, ``crawl``: the summaries are found in two ways and the results are merged
(data/catalog/mia_reports.json):

* the **news list** in Armenian, filtered by the title: the complete list of the news section;
* the **search** for the title: it also returns the few summaries that the editors filed under
  another content type (e.g. ``heroes``), which never appear in the news list.

Russian and English translations (published for a few weeks only) are the items of the Russian
and English news lists with the same article id.

Step 2, ``download``: the JSON of every catalogued article -> data/raw/mia/articles/<lang>/<id>.json.gz,
with the download log in data/catalog/mia_fetched.json. An article is downloaded again when the
site reports a later change (``updated_at``).

Unlike old.police.am, the site has a valid TLS certificate: it is always verified.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from urllib.parse import urlencode

import requests

from . import config
from .http import Client, NotFound
from .parsers.mia import Card, parse_cards, parse_search
from .utils import read_json, sha256_bytes, utc_now, write_gz, write_json

log = logging.getLogger(__name__)

CATALOG_FILE = config.CATALOG_DIR / "mia_reports.json"
FETCH_LOG = config.CATALOG_DIR / "mia_fetched.json"
MASTER_LANG = "hy"
MAX_LIST_PAGES = 2000   # safety limit of the paging loops


def client() -> Client:
    """HTTP client for the new site: TLS verification is always on, whatever --insecure says."""
    return Client(verify=True)


def raw_path(lang: str, article_id: str) -> Path:
    return config.MIA_DIR / "articles" / lang / f"{article_id}.json.gz"


def is_summary(title: str) -> bool:
    return config.MIA_TITLE_MARK.casefold() in title.casefold()


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------


def site_id(cl: Client) -> str:
    d = cl.get(f"{config.MIA_API}/content/site-context", params={"domain": config.MIA_DOMAIN}).json()
    sid = (d.get("site") or {}).get("id")
    if not sid:
        raise RuntimeError(f"site-context of {config.MIA_DOMAIN} has no site id: {str(d)[:200]}")
    return sid


def news_block_id(cl: Client, sid: str) -> str:
    """Id of the list block of the page "All news"."""
    d = cl.get(f"{config.MIA_API}/content/page", params={"lang": MASTER_LANG, "site_id": sid, "slug": config.MIA_NEWS_PAGE}).json()
    for b in (d.get("page") or {}).get("content_blocks") or []:
        if b.get("collection") == "block_content_display" and (b.get("item") or {}).get("id"):
            return b["item"]["id"]
    raise RuntimeError(f"page {config.MIA_NEWS_PAGE!r} of {config.MIA_DOMAIN} has no news list block")


def article_api_url(sid: str, lang: str, content_type: str, slug: str) -> str:
    return f"{config.MIA_API}/content/article?" + urlencode({"lang": lang, "site_id": sid, "type": content_type, "slug": slug})


def _list_pages(cl: Client, sid: str, block: str, lang: str, max_pages: int | None):
    """Pages of the news list in ``lang``: yields (page number, cards)."""
    seen = 0
    for page in range(1, MAX_LIST_PAGES + 1):
        if max_pages is not None and page > max_pages:
            break
        body = {"language": lang, "pageNumber": page, "filters": {"categories": [], "date_from": None, "date_to": None}}
        r = cl.post_json(f"{config.MIA_API}/content-display/{block}", body, params={"site_id": sid})
        cards, total = parse_cards(r.content)
        if not cards:
            break
        write_gz(config.MIA_DIR / "list" / lang / f"page-{page:04d}.json.gz", r.content)
        yield page, cards
        seen += len(cards)
        if seen >= total:
            break


def _search_pages(cl: Client, sid: str, query: str):
    """Pages of the search results for ``query`` (Armenian): yields (page number, cards)."""
    seen = 0
    for page in range(1, MAX_LIST_PAGES + 1):
        body = {
            "query": query, "language": MASTER_LANG, "filters": {}, "pageNumber": page,
            "itemsPerPage": config.MIA_SEARCH_PAGE_SIZE,
            # the API insists on the page description that the site's own search page sends
            "pageMetadata": {"pageUrl": f"{config.MIA_BASE_URL}/search", "pageTitle": "search", "pageLanguage": MASTER_LANG,
                             "userAgent": config.USER_AGENT, "scrollDepth": 0},
        }
        r = cl.post_json(f"{config.MIA_API}/search", body, params={"site_id": sid})
        cards, total = parse_search(r.content)
        if not cards:
            break
        write_gz(config.MIA_DIR / "search" / f"page-{page:04d}.json.gz", r.content)
        yield page, cards
        seen += len(cards)
        if seen >= total:
            break


# ---------------------------------------------------------------------------
# step 1: catalog
# ---------------------------------------------------------------------------


def _entry(sid: str, lang: str, card: Card, found_in: str, slug: str | None = None, title: str | None = None) -> dict:
    slug = slug or card.slug
    return {
        "source": config.SOURCE_MIA,
        "lang": lang,
        "article_id": card.article_id,
        "slug": slug,
        "content_type": card.content_type,
        "url": config.mia_article_url(lang, card.content_type, slug),
        "api_url": article_api_url(sid, lang, card.content_type, slug),
        "title": card.title if title is None else title,
        "published_at": card.published_at,
        "updated_at": card.updated_at,
        "category": card.category,
        "found_in": found_in,
        "listed_at": utc_now(),
    }


def _merge(found: dict, key: tuple[str, str], entry: dict) -> None:
    """Add an entry; an article found both in the list and by the search is marked ``list+search``."""
    prev = found.get(key)
    if prev is None:
        found[key] = entry
    elif entry["found_in"] not in prev["found_in"].split("+"):
        prev["found_in"] = "+".join(sorted({*prev["found_in"].split("+"), entry["found_in"]}))


def crawl(langs: tuple[str, ...] = tuple(config.LANGS), max_pages: int | None = None, cl: Client | None = None) -> list[dict]:
    """Find the summaries of the new site and merge them into data/catalog/mia_reports.json.

    ``max_pages`` limits the news lists to their first N pages (update mode); the search is always
    read in full (a few requests). Entries known before are kept even if the site no longer lists them.
    """
    cl = cl or client()
    sid = site_id(cl)
    block = news_block_id(cl, sid)
    log.info("%s: site %s, news list block %s", config.MIA_DOMAIN, sid, block)

    found: dict[tuple[str, str], dict] = {}          # (lang, article id) -> entry
    translations: dict[str, dict[str, str]] = {}     # article id -> {lang: site-relative URL}, from the search
    n_listed = 0
    for page, cards in _list_pages(cl, sid, block, MASTER_LANG, max_pages):
        n_listed += len(cards)
        hits = [c for c in cards if is_summary(c.title)]
        for c in hits:
            _merge(found, (MASTER_LANG, c.article_id), _entry(sid, MASTER_LANG, c, "list"))
        log.debug("%s list page %d: %d items, %d summaries", MASTER_LANG, page, len(cards), len(hits))
    n_search = 0
    for _page, cards in _search_pages(cl, sid, config.MIA_SEARCH_QUERY):
        for c in cards:
            if not is_summary(c.title):
                continue
            n_search += 1
            _merge(found, (MASTER_LANG, c.article_id), _entry(sid, MASTER_LANG, c, "search"))
            translations[c.article_id] = {k: v for k, v in c.urls.items() if k != MASTER_LANG}
    log.info("%s: %d news items listed, %d summaries in the list or the search (%d by the search)",
             MASTER_LANG, n_listed, sum(1 for k in found if k[0] == MASTER_LANG), n_search)

    old = {(r["lang"], r["article_id"]): r for r in read_json(CATALOG_FILE, [])}
    master_ids = {k[1] for k in (*found, *old) if k[0] == MASTER_LANG}
    master_cards = {k[1]: e for k, e in {**old, **found}.items() if k[0] == MASTER_LANG}
    for lang in langs:
        if lang == MASTER_LANG:
            continue
        for _page, cards in _list_pages(cl, sid, block, lang, None):   # translated lists are short: read in full
            for c in cards:
                if c.article_id in master_ids:
                    _merge(found, (lang, c.article_id), _entry(sid, lang, c, "list"))
        # translations known only from the search (articles that are not in the news list)
        for aid, urls in translations.items():
            if lang in urls and (lang, aid) not in found:
                m = master_cards[aid]
                slug = urls[lang].rstrip("/").rsplit("/", 1)[-1]
                card = Card(article_id=aid, slug=slug, title="", content_type=m["content_type"], published_at=m["published_at"],
                            updated_at=m.get("updated_at"), category=m.get("category"))
                _merge(found, (lang, aid), _entry(sid, lang, card, "search"))
        log.info("%s: %d translations", lang, sum(1 for k in found if k[0] == lang))

    if MASTER_LANG not in langs:
        found = {k: v for k, v in found.items() if k[0] != MASTER_LANG}
    for key, rec in old.items():   # keep what was known before; keep the time of the first listing
        if key in found:
            found[key]["listed_at"] = rec.get("listed_at") or found[key]["listed_at"]
            if max_pages is not None:   # a partial crawl sees only part of the list: do not lose "list"
                found[key]["found_in"] = "+".join(sorted({*found[key]["found_in"].split("+"), *rec.get("found_in", "").split("+")} - {""}))
        else:
            found[key] = rec
    rows = sorted(found.values(), key=lambda r: (r["lang"], r["published_at"], r["article_id"]))
    write_json(CATALOG_FILE, rows)
    log.info("catalog: %d entries of %s (%d new) -> %s", len(rows), config.MIA_DOMAIN, len(rows) - len(old), CATALOG_FILE)
    return rows


# ---------------------------------------------------------------------------
# step 2: download
# ---------------------------------------------------------------------------


def download(force: bool = False, langs: tuple[str, ...] | None = None, cl: Client | None = None) -> None:
    """Download the JSON of the catalogued articles that are missing or changed on the site."""
    cl = cl or client()
    reports = read_json(CATALOG_FILE, [])
    done = read_json(FETCH_LOG, {})

    def needed(r: dict) -> bool:
        rec = done.get(f"{r['lang']}/{r['article_id']}", {})
        if rec.get("status") == "untranslated" and rec.get("updated_at") == r.get("updated_at"):
            return False   # checked before: the site has no text in this language
        return not raw_path(r["lang"], r["article_id"]).exists() or rec.get("status") != "ok" or rec.get("updated_at") != r.get("updated_at")

    todo = [r for r in reports if (langs is None or r["lang"] in langs) and (force or needed(r))]
    log.info("articles of %s to download: %d of %d", config.MIA_DOMAIN, len(todo), len(reports))
    for n, r in enumerate(todo, 1):
        key = f"{r['lang']}/{r['article_id']}"
        try:
            resp = cl.get(r["api_url"])
            article = resp.json().get("article") or {}
        except NotFound:
            log.warning("404 %s", r["api_url"])
            done[key] = {"status": "not_found", "fetched_at": utc_now()}
            continue
        except (requests.RequestException, RuntimeError, json.JSONDecodeError) as exc:   # keep going; retried on the next run
            log.error("failed %s: %s", r["api_url"], exc)
            done[key] = {"status": "error", "error": str(exc)[:200], "fetched_at": utc_now()}
            continue
        if article.get("id") != r["article_id"]:
            log.error("unexpected article in the answer to %s", r["api_url"])
            done[key] = {"status": "error", "error": "another article in the answer", "fetched_at": utc_now()}
        elif article.get("isUnTranslated"):   # the API falls back to the Armenian text
            log.warning("no %s text for %s", r["lang"], r["url"])
            done[key] = {"status": "untranslated", "updated_at": r.get("updated_at"), "fetched_at": utc_now()}
        else:
            write_gz(raw_path(r["lang"], r["article_id"]), resp.content)
            done[key] = {"status": "ok", "bytes": len(resp.content), "sha256": sha256_bytes(resp.content),
                         "updated_at": r.get("updated_at"), "fetched_at": utc_now()}
        if n % 50 == 0:
            write_json(FETCH_LOG, dict(sorted(done.items())))
            log.info("downloaded %d / %d", n, len(todo))
    write_json(FETCH_LOG, dict(sorted(done.items())))
    bad = sum(1 for v in done.values() if v.get("status") != "ok")
    log.info("done: %d ok, %d not ok", len(done) - bad, bad)
