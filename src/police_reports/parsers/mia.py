"""JSON of the new site police.mia.gov.am: news list, search results, articles.

The front end of the site reads everything from a JSON API (see ``police_reports.mia``):

* the news list and the search return *cards*: id, slug, title, creation time, categories;
* an article is a list of content blocks. A daily summary has an alert block (the headline
  "N crimes solved, of which M committed earlier") followed by a rich-text block (HTML) with
  the breakdown. The blocks are joined into the same plain text as the body of a report page
  of the old site, so the same extraction applies.

Times of the API are UTC; they are converted to the local time of Yerevan, as on the old site.
"""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass, field
from urllib.parse import unquote

from .. import config
from .report import ReportPage, html_to_text, normalize

# Fields of a content block that carry text: plain strings and HTML fragments
PLAIN_FIELDS = ("title", "subtitle", "caption")
HTML_FIELDS = ("content", "text", "description")


@dataclass
class Card:
    """A news item as listed by the news page or by the search."""

    article_id: str
    slug: str
    title: str
    content_type: str                 # path of the content type: news (a few items are misfiled, e.g. heroes)
    published_at: str                 # ISO 8601 local time (Asia/Yerevan), e.g. 2026-07-20T15:11:25
    updated_at: str | None            # last change, UTC, as given by the API
    category: str | None
    urls: dict[str, str] = field(default_factory=dict)   # language -> site-relative URL (search results only)


def local_time(value: str) -> str:
    """``2026-07-20T11:11:25.000Z`` (UTC) -> ``2026-07-20T15:11:25`` (Yerevan)."""
    t = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    return t.astimezone(config.YEREVAN_TZ).replace(tzinfo=None, microsecond=0).isoformat()


def _load(payload) -> dict:
    return json.loads(payload) if isinstance(payload, (str, bytes, bytearray)) else payload


def _category(categories) -> str | None:
    for c in categories or []:
        c = c.get("categories_id") or c   # an article nests the category, a card does not
        if c.get("title"):
            return c["title"].strip()
    return None


def _card(item: dict, created: str, updated: str) -> Card:
    return Card(
        article_id=item["id"],
        slug=item["slug"],
        title=normalize(item.get("title") or ""),
        content_type=(item.get("contentType") or item.get("content_type") or {}).get("path") or "news",
        published_at=local_time(item[created]),
        updated_at=item.get(updated),
        category=_category(item.get("categories")),
        urls={u["languages_code"]: unquote(u["url"]) for u in item.get("urls") or [] if u.get("languages_code") and u.get("url")},
    )


def parse_cards(payload) -> tuple[list[Card], int]:
    """Cards of one page of the news list (``content-display``) and the total number of items."""
    d = _load(payload)
    return [_card(c, "dateCreated", "dateUpdated") for c in d.get("cards") or []], int(d.get("total") or 0)


def parse_search(payload) -> tuple[list[Card], int]:
    """Articles of one page of search results and the total number of results."""
    d = _load(payload)
    items = [r for r in d.get("results") or [] if r.get("item_type", "article") == "article" and r.get("slug")]
    return [_card(r, "date_created", "date_updated") for r in items], int(d.get("total") or 0)


def blocks_text(blocks: list[dict]) -> tuple[str, int]:
    """Plain text of the content blocks, in their order, and the number of images."""
    lines: list[str] = []
    n_images = 0
    for b in blocks or []:
        item = b.get("item")
        if not isinstance(item, dict):
            continue
        collection = b.get("collection") or ""
        if "image" in collection or "gallery" in collection:
            n_images += 1
        for key in PLAIN_FIELDS:
            if isinstance(item.get(key), str) and item[key].strip():
                lines.append(item[key])
        for key in HTML_FIELDS:
            if isinstance(item.get(key), str) and item[key].strip():
                n_images += item[key].count("<img")
                lines.append(html_to_text(item[key]))
    return normalize("\n".join(lines)), n_images


def parse_article(payload) -> ReportPage:
    """An article of the API (``content/article``) as a report page."""
    d = _load(payload)
    a = d.get("article") or d
    if not a.get("id"):
        raise ValueError("no article in the response")
    text, n_images = blocks_text(a.get("content_blocks") or [])
    created = a.get("publication_date") or a.get("date_created")
    return ReportPage(
        title=normalize(a.get("title") or ""),
        published_at=local_time(created) if created else None,
        category=_category(a.get("categories")),
        text=text,
        n_images=n_images,
    )
