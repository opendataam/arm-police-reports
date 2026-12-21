"""New site police.mia.gov.am: parsers of the JSON API, catalog, download, and loading without duplicates."""

import datetime as dt
import json
from pathlib import Path

import pytest

from police_reports import build, config, mia
from police_reports.extract import extract
from police_reports.http import NotFound
from police_reports.parsers.mia import local_time, parse_article, parse_cards, parse_search
from police_reports.parsers.report import parse_report_page
from police_reports.parsers.text import parse_period
from police_reports.utils import read_gz_text, read_json, write_gz, write_json

FIX = Path(__file__).parent / "fixtures"
SITE = "5c8fb520-a4e4-41fa-b0f0-d3b401b26af2"
BLOCK = "03e90ff1-0466-4750-b1e0-02a93846c9bb"
JULY = "c21211bf-2fc8-4d05-9e50-9d167a6e2c04"       # summary of 17-20 July 2026 (hy, ru, en)
HEROES = "8e9c58c8-6dfe-4b53-ae86-5dd4e8990811"     # summary of 11-12 June 2026, filed under "heroes"


def fixture(name: str) -> dict:
    return json.loads(read_gz_text(FIX / name))


# ---------------------------------------------------------------------------
# parsers
# ---------------------------------------------------------------------------


def test_local_time_is_yerevan():
    assert local_time("2026-07-20T11:11:25.000Z") == "2026-07-20T15:11:25"
    assert local_time("2026-12-31T21:30:00.000Z") == "2027-01-01T01:30:00"


def test_article_hy():
    p = parse_article(fixture("mia_article_hy_2026-07-20.json.gz"))
    assert p.title == "Օպերատիվ իրավիճակը հանրապետությունում հուլիսի 17-ից-20-ը"
    assert p.published_at == "2026-07-20T15:11:25"
    assert p.category == "Համակարգի լրատու"
    lines = p.text.split("\n")
    assert lines[0] == "Բացահայտվել է 308 հանցագործություն, որոնցից 5-ը՝ նախկինում կատարված:"   # the alert block
    assert lines[1] == "Մասնավորապես՝"                                                          # the rich-text block
    assert lines[-1].startswith("Անցած 3 օրում գրանցվել է 54 ավտովթար")
    assert "\xa0" not in p.text and "<" not in p.text


def test_article_en_translation():
    p = parse_article(fixture("mia_article_en_2026-07-20.json.gz"))
    assert p.title.startswith("Operational Situation in the Republic")
    assert "308 crimes were detected" in p.text


def test_article_without_id_is_refused():
    with pytest.raises(ValueError):
        parse_article({"article": None})


def test_period_with_hyphen_before_the_second_day():
    assert parse_period("Օպերատիվ իրավիճակը հանրապետությունում հուլիսի 17-ից-20-ը", dt.date(2026, 7, 20)) == (
        dt.date(2026, 7, 17), dt.date(2026, 7, 20))


def test_same_values_as_the_page_of_the_old_site():
    """The summary of 9-10 March 2026 is on both sites: the extraction gives the same values."""
    old = extract(parse_report_page(read_gz_text(FIX / "report_hy_2026-03-10.html.gz")).text)
    new = extract(parse_article(fixture("mia_article_hy_2026-03-10.json.gz")).text)
    assert len(new.observations) > 30
    assert build._values(new) == build._values(old)
    assert new.days_stated == old.days_stated == 1


def test_cards_of_the_news_list():
    cards, total = parse_cards(fixture("mia_list_hy.json.gz"))
    assert total == 4 and [c.slug for c in cards] == ["drug-80", "operativ-87", "police-64", "operativ-86"]
    c = cards[1]
    assert (c.article_id, c.content_type, c.published_at) == (JULY, "news", "2026-07-20T15:11:25")
    assert mia.is_summary(c.title) and not mia.is_summary(cards[0].title)


def test_search_results():
    cards, total = parse_search(fixture("mia_search.json.gz"))
    assert total == 4
    by_slug = {c.slug: c for c in cards}
    assert by_slug["operativ-59"].content_type == "heroes"
    assert by_slug["operativ-87"].urls["en"] == "/articles/news/operational-situation-in-the-republic-july-1720"
    assert by_slug["operativ-87"].urls["ru"].endswith("оперативная-обстановка-в-республике-1720-июля")


# ---------------------------------------------------------------------------
# catalog and download (no network: a fake client answers from the fixtures)
# ---------------------------------------------------------------------------


class Response:
    def __init__(self, obj):
        self.content = json.dumps(obj, ensure_ascii=False).encode("utf-8")

    def json(self):
        return json.loads(self.content)


class FakeClient:
    """Answers the API calls of ``mia.crawl`` / ``mia.download`` from the fixtures."""

    def __init__(self):
        self.calls: list[str] = []
        self.articles = {
            ("hy", "operativ-87"): fixture("mia_article_hy_2026-07-20.json.gz"),
            ("en", "operational-situation-in-the-republic-july-1720"): fixture("mia_article_en_2026-07-20.json.gz"),
        }
        # slug of a translation -> article id, for the articles that the fake site has no text of
        self.ids = {u["url"].rsplit("/", 1)[-1]: r["id"] for r in fixture("mia_search.json.gz")["results"] for u in r["urls"]}

    def get(self, url, params=None):
        self.calls.append(url)
        if url.endswith("/content/site-context"):
            return Response({"site": {"id": SITE}})
        if url.endswith("/content/page"):
            return Response({"page": {"content_blocks": [{"collection": "block_content_display", "item": {"id": BLOCK}}]}})
        from urllib.parse import parse_qs, urlparse

        q = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
        key = (q["lang"], q["slug"])
        if key in self.articles:
            return Response(self.articles[key])
        if q["lang"] != "hy":   # no translation: the API answers with the Armenian text of the article
            a = dict(self.articles[("hy", "operativ-87")]["article"], id=self.ids[q["slug"]], isUnTranslated=True)
            return Response({"article": a})
        raise NotFound(url)

    def post_json(self, url, body, params=None):
        self.calls.append(url)
        if url.endswith("/search"):
            assert body["itemsPerPage"] <= 12 and body["pageMetadata"]["pageUrl"]
            return Response(fixture("mia_search.json.gz") if body["pageNumber"] == 1 else {"results": [], "total": 4})
        assert url.endswith(f"/content-display/{BLOCK}") and params == {"site_id": SITE}
        if body["pageNumber"] > 1:
            return Response({"cards": [], "total": 0})
        if body["language"] == "hy":
            return Response(fixture("mia_list_hy.json.gz"))
        if body["language"] == "en":
            return Response(fixture("mia_list_en.json.gz"))
        return Response({"cards": [], "total": 0})


@pytest.fixture
def site(tmp_path, monkeypatch):
    """Empty data directories for the new site."""
    monkeypatch.setattr(config, "MIA_DIR", tmp_path / "raw" / "mia")
    monkeypatch.setattr(config, "REPORTS_DIR", tmp_path / "raw" / "reports")
    monkeypatch.setattr(config, "CATALOG_DIR", tmp_path / "catalog")
    monkeypatch.setattr(mia, "CATALOG_FILE", tmp_path / "catalog" / "mia_reports.json")
    monkeypatch.setattr(mia, "FETCH_LOG", tmp_path / "catalog" / "mia_fetched.json")
    return tmp_path


def test_crawl_merges_list_and_search(site):
    rows = mia.crawl(cl=FakeClient())
    assert rows == read_json(mia.CATALOG_FILE)
    hy = {r["slug"]: r for r in rows if r["lang"] == "hy"}
    assert set(hy) == {"operativ-86", "operativ-87", "operativ-59"}        # other news items are left out
    assert hy["operativ-87"]["found_in"] == "list+search"
    assert hy["operativ-59"]["found_in"] == "search" and hy["operativ-59"]["content_type"] == "heroes"
    assert hy["operativ-59"]["url"] == "https://police.mia.gov.am/articles/heroes/operativ-59"
    assert hy["operativ-87"]["published_at"] == "2026-07-20T15:11:25"
    assert f"site_id={SITE}" in hy["operativ-87"]["api_url"] and "slug=operativ-87" in hy["operativ-87"]["api_url"]
    en = [r for r in rows if r["lang"] == "en"]
    # 17-20 July is in the English news list; 16-17 July is known as translated only from the search
    assert {(r["article_id"] == JULY, r["found_in"]) for r in en} == {(True, "list"), (False, "search")}
    july = next(r for r in en if r["article_id"] == JULY)
    assert july["url"] == "https://police.mia.gov.am/en/articles/news/operational-situation-in-the-republic-july-1720"
    assert {r["lang"] for r in rows} == {"hy", "en", "ru"}                # Russian: from the search only


def test_crawl_keeps_known_entries(site):
    write_json(mia.CATALOG_FILE, [{"source": config.SOURCE_MIA, "lang": "hy", "article_id": "gone", "slug": "operativ-0",
                                   "content_type": "news", "url": "u", "api_url": "a", "title": "t",
                                   "published_at": "2026-02-01T10:00:00", "updated_at": None, "category": None,
                                   "found_in": "list", "listed_at": "2026-02-01T00:00:00+00:00"}])
    rows = mia.crawl(cl=FakeClient())
    assert "gone" in {r["article_id"] for r in rows}
    first = {r["article_id"]: r["listed_at"] for r in rows}
    again = mia.crawl(cl=FakeClient())
    assert {r["article_id"]: r["listed_at"] for r in again} == first     # the first listing time is kept


def test_download_and_untranslated(site):
    cl = FakeClient()
    mia.crawl(langs=("hy", "en"), cl=cl)
    mia.download(cl=cl)
    log = read_json(mia.FETCH_LOG)
    assert log[f"hy/{JULY}"]["status"] == "ok" and mia.raw_path("hy", JULY).exists()
    assert log[f"en/{JULY}"]["status"] == "ok"
    assert parse_article(read_gz_text(mia.raw_path("en", JULY))).title.startswith("Operational")
    assert log[f"hy/{HEROES}"]["status"] == "not_found"                   # not served by the fake client
    untranslated = [k for k, v in log.items() if v["status"] == "untranslated"]
    assert len(untranslated) == 1 and not mia.raw_path("en", untranslated[0].split("/")[1]).exists()
    # a second run downloads only what failed; a change on the site (updated_at) triggers a new download
    n = len(cl.calls)
    mia.download(cl=cl)
    assert len(cl.calls) == n + 2                                          # the two missing Armenian articles
    rows = read_json(mia.CATALOG_FILE)
    next(r for r in rows if r["lang"] == "hy" and r["article_id"] == JULY)["updated_at"] = "2027-01-01T00:00:00.000Z"
    write_json(mia.CATALOG_FILE, rows)
    n = len(cl.calls)
    mia.download(langs=("en",), cl=cl)
    assert len(cl.calls) == n
    mia.download(langs=("hy",), cl=cl)
    assert len(cl.calls) == n + 3


def test_new_site_client_always_verifies_tls(monkeypatch):
    monkeypatch.setattr(config, "TLS_VERIFY", False)                       # POLICE_REPORTS_INSECURE=1
    assert mia.client().verify is True


# ---------------------------------------------------------------------------
# build: one report per reporting period
# ---------------------------------------------------------------------------


def _mia_entry(article: dict, article_id: str, slug: str, published_at: str, content_type: str = "news", lang: str = "hy") -> dict:
    """Catalog entry and raw file of an article (a copy of a fixture under another id)."""
    a = dict(article["article"], id=article_id, slug=slug)
    write_gz(mia.raw_path(lang, article_id), json.dumps({"article": a}, ensure_ascii=False).encode("utf-8"))
    return {"source": config.SOURCE_MIA, "lang": lang, "article_id": article_id, "slug": slug, "content_type": content_type,
            "url": config.mia_article_url(lang, content_type, slug), "api_url": "", "title": a["title"],
            "published_at": published_at, "updated_at": None, "category": None, "found_in": "list", "listed_at": ""}


def test_build_loads_a_period_once(site):
    # old site: the summary of 9-10 March 2026
    write_gz(config.REPORTS_DIR / "hy" / "operativ100326.html.gz", read_gz_text(FIX / "report_hy_2026-03-10.html.gz").encode("utf-8"))
    old = [{"lang": "hy", "slug": "operativ100326", "url": "https://old.police.am/news/view/operativ100326.html", "title": "",
            "published_at": "2026-03-10T10:21:00", "category": None, "list_page": 1, "listed_at": ""}]
    march, july = fixture("mia_article_hy_2026-03-10.json.gz"), fixture("mia_article_hy_2026-07-20.json.gz")
    edited = json.loads(json.dumps(july, ensure_ascii=False).replace("308 հանցագործություն", "309 հանցագործություն"))
    new = [
        _mia_entry(march, "a-march", "operativ-6", "2026-03-11T10:39:00"),                      # same period as the old site
        _mia_entry(july, "a-july-1", "operativ-86", "2026-07-20T10:00:00"),                     # published twice:
        _mia_entry(edited, "a-july-2", "operativ-87", "2026-07-20T15:11:25"),                   # ... the later one is kept
        _mia_entry(july, "a-july-3", "operativ-88", "2026-07-20T16:00:00", content_type="heroes"),   # misfiled: never preferred
        _mia_entry(fixture("mia_article_en_2026-07-20.json.gz"), "a-july-2", "en-slug", "2026-07-20T15:11:25", lang="en"),
    ]
    reports, extractions, pages, copies = build.parse_reports(old, new)
    assert [(r["source"], r["slug"], r["report_id"]) for r in reports] == [
        (config.SOURCE_OLD, "operativ100326", 1), (config.SOURCE_MIA, "operativ-87", 2)]
    july_report = reports[1]
    assert (july_report["period_start"], july_report["period_end"], july_report["period_source"]) == ("2026-07-17", "2026-07-20", "title")
    assert july_report["has_en"] and not july_report["has_ru"]
    assert sorted((p["report_id"], p["lang"]) for p in pages) == [(1, "hy"), (2, "en"), (2, "hy")]
    assert {(c["slug"], c["report_id"], c["same_values"]) for c in copies} == {
        ("operativ-6", 1, True), ("operativ-86", 2, False), ("operativ-88", 2, False)}
    assert set(extractions) == {(config.SOURCE_OLD, "operativ100326"), (config.SOURCE_MIA, "operativ-87")}
    # totals of the loaded report come from the kept (later) text
    total = [o.value for o in extractions[(config.SOURCE_MIA, "operativ-87")].observations if o.indicator_code == "total.all.solved"]
    assert total == [309]


def test_build_without_the_new_site(site):
    write_gz(config.REPORTS_DIR / "hy" / "operativ100326.html.gz", read_gz_text(FIX / "report_hy_2026-03-10.html.gz").encode("utf-8"))
    old = [{"lang": "hy", "slug": "operativ100326", "url": "u", "title": "", "published_at": "2026-03-10T10:21:00",
            "category": None, "list_page": 1, "listed_at": ""}]
    reports, _extractions, pages, copies = build.parse_reports(old)
    assert len(reports) == 1 and reports[0]["source"] == config.SOURCE_OLD and len(pages) == 1 and copies == []
