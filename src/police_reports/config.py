"""Project-wide constants: paths, source pages, languages, HTTP settings."""

from __future__ import annotations

import datetime as dt
import os
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
LIST_DIR = RAW_DIR / "list"            # HTML of the paginated report lists, per language (gzip)
REPORTS_DIR = RAW_DIR / "reports"      # HTML of the individual reports, per language (gzip)
CATALOG_DIR = DATA_DIR / "catalog"     # small JSON manifests (committed to git)
SQL_DIR = ROOT / "sql"
DOCS_DIR = ROOT / "docs"
DUCKDB_PATH = DATA_DIR / "police_reports.duckdb"
RELEASE_DIR = DATA_DIR / "release"     # packed data snapshots (not in git)

# GitHub repository whose releases carry the data snapshots (override: env POLICE_REPORTS_REPO)
GITHUB_REPO = "opendataam/arm-police-reports"

# Two sources: the old site (2013 - April 2026) and the new site of the Police (February 2026 -).
SOURCE_OLD = "old.police.am"
SOURCE_MIA = "police.mia.gov.am"

BASE_URL = "https://old.police.am"

# ISO 639-1 language code -> path segment used by old.police.am
LANGS: dict[str, str] = {"hy": "am", "ru": "ru", "en": "en"}

# Section "News -> Operational summaries -> Statistical data"
# (Նորություններ -> Օպերատիվ ամփոփագրեր -> Վիճակագրական տվյալներ).
CATEGORY_PATH = "/նորություններ/crime-reports/վիճակագրական-տվյալներ"
CATEGORY_TITLE_HY = "Վիճակագրական տվյալներ"


def list_url(lang: str, page: int) -> str:
    """URL of page ``page`` (1-based) of the report list in language ``lang``."""
    return f"{BASE_URL}/{LANGS[lang]}{quote(CATEGORY_PATH)}-{page}.html"


def absolute_url(href: str) -> str:
    """Absolute, percent-encoded URL for a site-relative link."""
    if href.startswith("http"):
        return href
    return BASE_URL + quote(href, safe="/%-._~?=&")


# ---------------------------------------------------------------------------
# New site: https://police.mia.gov.am (Nuxt front end over a JSON API, valid TLS certificate)
# ---------------------------------------------------------------------------
MIA_BASE_URL = "https://police.mia.gov.am"
MIA_DOMAIN = "police.mia.gov.am"
MIA_API = MIA_BASE_URL + "/api/v1"
MIA_DIR = RAW_DIR / "mia"              # raw JSON of the new site: list/, search/, articles/<lang>/ (gzip)
MIA_NEWS_PAGE = "all-news"             # page "All news" (Բոլոր նորությունները): lists every news item
# The new site has no section for the summaries: they are ordinary news items recognised by the title.
MIA_TITLE_MARK = "Օպերատիվ իրավիճակ"
MIA_SEARCH_QUERY = "Օպերատիվ իրավիճակը հանրապետությունում"
MIA_SEARCH_PAGE_SIZE = 12              # the API refuses more than 12 results per page
# URL prefix of a language on the new site (Armenian is the default language, no prefix)
MIA_LANG_PREFIX: dict[str, str] = {"hy": "", "ru": "/ru", "en": "/en"}

# The new site gives times in UTC; reports carry the local time of Yerevan like on the old site.
# Armenia has had no daylight saving time since 2012, so a fixed offset is enough.
YEREVAN_TZ = dt.timezone(dt.timedelta(hours=4))


def mia_article_url(lang: str, content_type: str, slug: str) -> str:
    """Public address of an article of the new site."""
    return f"{MIA_BASE_URL}{MIA_LANG_PREFIX[lang]}/articles/{quote(content_type)}/{quote(slug)}"


USER_AGENT = "arm-police-reports-collector/0.1 (open data research; python-requests)"
HTTP_TIMEOUT = 60
HTTP_RETRIES = 4
HTTP_DELAY = 0.7  # seconds between requests (be polite)

# TLS verification for old.police.am (police.mia.gov.am is always verified). Since 2026-08-17 the server presents an expired
# certificate (CN=*.police.am, notAfter=2026-08-17) with an incomplete chain, so a
# verified connection fails. Verification stays ON by default; it can be switched off
# explicitly with the CLI flag --insecure or the environment variable
# POLICE_REPORTS_INSECURE=1 (see docs/en/sources.md).
TLS_VERIFY = os.environ.get("POLICE_REPORTS_INSECURE", "") not in ("1", "true", "yes")
