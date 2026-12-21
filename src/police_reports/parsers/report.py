"""Report page of old.police.am (/news/view/<slug>.html): title, publication time, body text.

The body (``div.news_text``) is converted to plain text with one paragraph per line:
block elements (div, p, br, li, tr, h*) end a line, ``&nbsp;`` and repeated spaces are
collapsed, and the separators between incident descriptions (``***``) are kept.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from lxml import html as lxml_html

from .listing import parse_date

BLOCK_TAGS = {"div", "p", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "table", "ul", "ol", "blockquote"}


@dataclass
class ReportPage:
    title: str
    published_at: str | None
    category: str | None
    text: str           # plain text, paragraphs separated by "\n"
    n_images: int


def normalize(text: str) -> str:
    """Unicode NFC, unify spaces and dashes, collapse whitespace (keeps newlines)."""
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\xa0", " ").replace("\u200b", "").replace("\ufeff", "")
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def _text_with_breaks(el) -> str:
    parts: list[str] = []

    def walk(node):
        tag = node.tag if isinstance(node.tag, str) else ""
        if tag in ("script", "style"):
            if node.tail:
                parts.append(node.tail)
            return
        if tag in BLOCK_TAGS:
            parts.append("\n")
        if node.text:
            parts.append(node.text)
        for child in node:
            walk(child)
        if tag in BLOCK_TAGS:
            parts.append("\n")
        if node.tail:
            parts.append(node.tail)

    for child in el:
        walk(child)
    return (el.text or "") + "".join(parts)


def html_to_text(fragment: str) -> str:
    """Plain text of an HTML fragment, one paragraph per line (same rules as for the report body)."""
    if not fragment or not fragment.strip():
        return ""
    return normalize(_text_with_breaks(lxml_html.fromstring(f"<div>{fragment}</div>")))


def parse_report_page(html: str | bytes) -> ReportPage:
    doc = lxml_html.fromstring(html)
    box = doc.xpath("//div[contains(@class,'news_content')]")
    if not box:
        raise ValueError("no div.news_content on the page")
    box = box[0]
    title = box.xpath(".//h1[contains(@class,'news_title')]")
    date = box.xpath(".//*[contains(@class,'about_news')]//*[contains(@class,'news_date')]/text()")
    cat = box.xpath(".//*[contains(@class,'about_news')]//a[contains(@class,'news_category')]/text()")
    body = box.xpath(".//div[contains(@class,'news_text')]")
    text = normalize(_text_with_breaks(body[0])) if body else ""
    return ReportPage(
        title=normalize(title[0].text_content()) if title else "",
        published_at=parse_date(date[0]) if date and date[0].strip() else None,
        category=cat[0].strip() if cat else None,
        text=text,
        n_images=len(body[0].xpath(".//img")) if body else 0,
    )
