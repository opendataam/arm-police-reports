"""Build the DuckDB database from the downloaded report pages.

Steps: read the catalogs and the raw pages of both sites in every language -> parse the Armenian
text of every report (period, sentences, observations) -> drop the second publications of a report
(the new site repeats the summaries of February-April 2026 of the old one) -> load the reference
dimensions (src/police_reports/reference.py) -> load reports, pages, sentences, facts -> views
(sql/views.sql) -> data quality checks (sql/qc.sql).

The database is written to ``data/police_reports.building.duckdb`` and replaces
``data/police_reports.duckdb`` only when the build has finished, so a failed build never leaves a
half-built database behind.
"""

from __future__ import annotations

import datetime as dt
import json
import logging
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import duckdb

from . import __version__, config, mia, reference
from .extract import Extraction, extract
from .fetch import raw_path
from .parsers.mia import parse_article
from .parsers.report import parse_report_page
from .parsers.text import parse_period
from .utils import read_gz_text, read_json, utc_now

log = logging.getLogger(__name__)

LANG_NAMES = {"hy": ("am", "Armenian", "Հայերեն"), "ru": ("ru", "Russian", "Русский"), "en": ("en", "English", "English")}


# ---------------------------------------------------------------------------
# parsing
# ---------------------------------------------------------------------------


def _date(iso: str) -> dt.date:
    return dt.date.fromisoformat(iso[:10])


def _inferred_period(published: dt.date) -> tuple[dt.date, dt.date]:
    """No dates in the report: the period ends on the publication day and starts on the previous
    working day (Friday for a Monday report)."""
    back = 3 if published.weekday() == 0 else 1
    return published - dt.timedelta(days=back), published


def _report_row(source: str, slug: str, published_at: str, page, ex: Extraction) -> dict:
    """Row of ``report`` for one Armenian page: type, template, reporting period, counts."""
    published = _date(published_at)
    period, psource = parse_period(page.title, published), "title"
    if period is None:
        period, psource = parse_period(page.text[:400], published), "text"
    statistical = "Օպերատիվ իրավիճակ" in page.title or len(ex.observations) >= 5
    if not statistical:
        period, psource = None, None
    if period is None and statistical:
        period, psource = _inferred_period(published), "inferred"
    if period is None:
        psource = None
    return {
        "source": source,
        "slug": slug,
        "published_at": published_at,
        "report_type": "daily_summary" if statistical else "other",
        "template": ex.template if statistical else None,
        "period_start": period[0].isoformat() if period else None,
        "period_end": period[1].isoformat() if period else None,
        "period_days": (period[1] - period[0]).days if period else None,
        "period_source": psource,
        "days_stated": ex.days_stated,
        "has_ru": False,
        "has_en": False,
        "n_sentences": len(ex.sentences),
        "n_observations": len(ex.observations),
        "n_unparsed": len(ex.unparsed),
    }


def _page_row(report_key: tuple[str, str], e: dict, page, f: dict) -> dict:
    """Row of ``report_page``; ``f`` is the record of the download log."""
    return {
        "_report": report_key, "lang": e["lang"], "url": e["url"], "title": page.title,
        "published_at": e["published_at"], "list_page": e.get("list_page"), "text": page.text,
        "n_chars": len(page.text), "bytes": f.get("bytes"), "sha256": f.get("sha256"),
        "fetched_at": (f.get("fetched_at") or "").replace("Z", "") or None,
    }


def _parse_old(catalog: list[dict]) -> tuple[list[dict], dict[tuple[str, str], Extraction], list[dict]]:
    """Reports of old.police.am: the Armenian page of every report and its translations."""
    src = config.SOURCE_OLD
    reports: list[dict] = []
    extractions: dict[tuple[str, str], Extraction] = {}
    pages: list[dict] = []
    fetched = read_json(config.CATALOG_DIR / "fetched.json", default={}) or {}
    entries = sorted(catalog, key=lambda e: (e["published_at"], e["slug"]))
    hy = [e for e in entries if e["lang"] == "hy"]
    other = defaultdict(dict)
    for e in entries:
        if e["lang"] != "hy":
            other[e["slug"]][e["lang"]] = e
    missing = 0
    known = set()
    for e in hy:
        path = raw_path("hy", e["slug"])
        if not path.exists():
            missing += 1
            continue
        page = parse_report_page(read_gz_text(path))
        ex = extract(page.text)
        row = _report_row(src, e["slug"], e["published_at"], page, ex)
        row["has_ru"], row["has_en"] = "ru" in other[e["slug"]], "en" in other[e["slug"]]
        known.add(e["slug"])
        extractions[(src, e["slug"])] = ex
        reports.append(row)
        pages.append(_page_row((src, e["slug"]), e, page, fetched.get(f"hy/{e['slug']}", {})))
    orphans = 0
    for slug, langs in other.items():
        for lang, e in langs.items():
            path = raw_path(lang, slug)
            if slug not in known or not path.exists():
                orphans += 1
                continue
            pages.append(_page_row((src, slug), e, parse_report_page(read_gz_text(path)), fetched.get(f"{lang}/{slug}", {})))
    if missing or orphans:
        log.warning("%s: Armenian pages not downloaded: %d; translations without an Armenian report or page: %d", src, missing, orphans)
    return reports, extractions, pages


def _values(ex: Extraction) -> list[tuple[str, int]]:
    return sorted((o.indicator_code, o.value) for o in ex.observations)


def _parse_mia(catalog: list[dict], reports: list[dict], extractions: dict[tuple[str, str], Extraction]
               ) -> tuple[list[dict], dict[tuple[str, str], Extraction], list[dict], list[dict]]:
    """Summaries of police.mia.gov.am. Returns (new reports, their extractions, pages, copies).

    The new site repeats summaries that are already known: those of February-April 2026 are on the
    old site too, and a few were published twice on the new site itself. A summary is loaded once
    per reporting period:

    * a period already covered by a report of the old site: the report of the old site stays
      (the database does not change for the years it covered), the new publication is a copy;
    * a period published twice on the new site: the item of the news section, and of two such items
      the later one (a corrected text), is the report; the other one is a copy.

    Copies are not parsed into observations; they are listed in ``report_copy``.
    """
    src = config.SOURCE_MIA
    fetched = read_json(mia.FETCH_LOG, default={}) or {}
    hy = [e for e in catalog if e["lang"] == "hy"]
    other = defaultdict(dict)
    for e in catalog:
        if e["lang"] != "hy":
            other[e["article_id"]][e["lang"]] = e
    by_period: dict[tuple[str, str], dict] = {}
    for r in reports:
        if r["report_type"] == "daily_summary" and r["period_end"]:
            by_period.setdefault((r["period_start"], r["period_end"]), r)
    new: list[dict] = []
    new_ex: dict[tuple[str, str], Extraction] = {}
    pages: list[dict] = []
    copies: list[dict] = []
    missing = lost_translations = 0
    order = sorted(hy, key=lambda e: (e["published_at"], e["article_id"]), reverse=True)
    order.sort(key=lambda e: e["content_type"] != "news")   # stable: news first, then the latest
    for e in order:
        path = mia.raw_path("hy", e["article_id"])
        if not path.exists():
            missing += 1
            continue
        f = fetched.get(f"hy/{e['article_id']}", {})
        page = parse_article(read_gz_text(path))
        ex = extract(page.text)
        row = _report_row(src, e["slug"], e["published_at"], page, ex)
        period = (row["period_start"], row["period_end"])
        first = by_period.get(period) if row["report_type"] == "daily_summary" else None
        if first is not None:
            first_ex = {**extractions, **new_ex}[(first["source"], first["slug"])]
            copies.append({
                "_report": (first["source"], first["slug"]), "source": src, "slug": e["slug"], "content_type": e["content_type"],
                "url": e["url"], "title": page.title, "published_at": e["published_at"],
                "same_values": _values(ex) == _values(first_ex), "n_observations": len(ex.observations),
                "text": page.text, "n_chars": len(page.text), "bytes": f.get("bytes"), "sha256": f.get("sha256"),
                "fetched_at": (f.get("fetched_at") or "").replace("Z", "") or None,
            })
            lost_translations += len(other[e["article_id"]])
            continue
        if (src, e["slug"]) in new_ex:
            raise ValueError(f"two articles of {src} share the slug {e['slug']!r}")
        by_period[period] = row
        new_ex[(src, e["slug"])] = ex
        new.append(row)
        pages.append(_page_row((src, e["slug"]), e, page, f))
        for lang, te in other[e["article_id"]].items():
            tpath = mia.raw_path(lang, te["article_id"])
            if not tpath.exists():
                continue
            row[f"has_{lang}"] = True
            pages.append(_page_row((src, e["slug"]), te, parse_article(read_gz_text(tpath)), fetched.get(f"{lang}/{te['article_id']}", {})))
    if missing or lost_translations:
        log.warning("%s: Armenian articles not downloaded: %d; translations of copies (not loaded): %d", src, missing, lost_translations)
    log.info("%s: %d new reports, %d copies of reports known before (%d with the same values)",
             src, len(new), len(copies), sum(c["same_values"] for c in copies))
    return new, new_ex, pages, copies


def parse_reports(catalog: list[dict], mia_catalog: list[dict] | None = None
                  ) -> tuple[list[dict], dict[tuple[str, str], Extraction], list[dict], list[dict]]:
    """Parse the Armenian page of every report of both sites.

    Returns (reports, extraction by (source, slug), pages in every language, copies)."""
    reports, extractions, pages = _parse_old(catalog)
    copies: list[dict] = []
    if mia_catalog:
        new, new_ex, new_pages, copies = _parse_mia(mia_catalog, reports, extractions)
        reports += new
        extractions.update(new_ex)
        pages += new_pages
    reports.sort(key=lambda r: (r["published_at"], r["source"], r["slug"]))
    for i, r in enumerate(reports, 1):
        r["report_id"] = i
    ids = {(r["source"], r["slug"]): r["report_id"] for r in reports}
    for row in (*pages, *copies):
        row["report_id"] = ids[row.pop("_report")]
    return reports, extractions, pages, copies


# ---------------------------------------------------------------------------
# dimensions
# ---------------------------------------------------------------------------


def dim_rows() -> dict[str, list[dict]]:
    groups = [{"group_code": c, "sort_order": i, "name_hy": hy, "name_en": en, "name_ru": ru}
              for i, (c, hy, en, ru) in enumerate(reference.CRIME_GROUPS, 1)]
    gname = {c: (hy, en, ru) for c, hy, en, ru in reference.CRIME_GROUPS}
    children = defaultdict(list)
    for t in reference.CRIME_TYPES:
        if t["parent"]:
            children[t["parent"]].append(t)
    words = {"hy": ("Խումբ", "Ներառում է"), "en": ("Group", "Includes"), "ru": ("Группа", "Включает")}
    types = []
    for t in reference.CRIME_TYPES:
        row = {"crime_code": t["code"], "parent_code": t["parent"], "group_code": t["group"], "sort_order": t["sort_order"],
               "name_hy": t["hy"], "name_en": t["en"], "name_ru": t["ru"]}
        for k, lang in enumerate(("hy", "en", "ru")):
            group_word, incl_word = words[lang]
            text = f"{t[lang]}. {group_word}: {gname[t['group']][k].lower() if lang != 'hy' else gname[t['group']][k]}."
            if children[t["code"]]:
                text += f" {incl_word}: " + "; ".join(c[lang].lower() if lang != "hy" else c[lang] for c in children[t["code"]]) + "."
            row[f"description_{lang}"] = text
        types.append(row)
    measures = [dict(zip(("measure", "name_hy", "name_en", "name_ru", "description_hy", "description_en", "description_ru"), m))
                for m in reference.MEASURES]
    return {"dim_crime_group": groups, "dim_crime_type": types, "dim_measure": measures}


def indicator_row(code: str, group: str, crime_code: str | None, item: str | None, measure: str) -> dict:
    m = {r[0]: r for r in reference.MEASURES}[measure]
    if group == "crime":
        t = reference.TYPE_BY_CODE[crime_code]
        g = {c: i for i, (c, *_rest) in enumerate(reference.CRIME_GROUPS)}[t["group"]]
        mi = [r[0] for r in reference.MEASURES].index(measure)
        return {
            "indicator_code": code, "indicator_group": group, "crime_code": crime_code, "measure": measure, "unit": "cases",
            "sort_order": 1000 + g * 10000 + t["sort_order"] * 10 + mi,
            "name_hy": f"{t['hy']}․ {m[1].lower()}", "name_en": f"{t['en']}: {m[2].lower()}", "name_ru": f"{t['ru']}: {m[3].lower()}",
            "description_hy": f"{t['hy']} ({m[4]})", "description_en": f"{t['en']} ({m[5]})", "description_ru": f"{t['ru']} ({m[6]})",
        }
    unit, sort, hy, en, ru, dhy, den, dru = reference.ITEMS[(group, item)]
    if group == "total" and measure == "solved_prev":
        hy, en, ru = (f"{hy}․ {m[1].lower()}", f"{en}: {m[2].lower()}", f"{ru}: {m[3].lower()}")
        dhy, den, dru = (f"{dhy}. {m[4]}", f"{den}. {m[5]}", f"{dru}. {m[6]}")
        sort += 1
    elif group == "total":
        hy, en, ru = (f"{hy}․ {m[1].lower()}", f"{en}: {m[2].lower()}", f"{ru}: {m[3].lower()}")
    return {"indicator_code": code, "indicator_group": group, "crime_code": None, "measure": measure, "unit": unit,
            "sort_order": sort, "name_hy": hy, "name_en": en, "name_ru": ru,
            "description_hy": dhy, "description_en": den, "description_ru": dru}


# ---------------------------------------------------------------------------
# loading
# ---------------------------------------------------------------------------


def _insert(con: duckdb.DuckDBPyConnection, table: str, rows: list[dict], tmpdir: Path) -> None:
    """Bulk insert through a temporary JSON-lines file, with the column types of the target table."""
    if not rows:
        return
    cols = con.execute(f"SELECT column_name, data_type FROM duckdb_columns() WHERE table_name = '{table}' ORDER BY column_index").fetchall()
    path = tmpdir / f"{table}.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({c: r.get(c) for c, _ in cols}, ensure_ascii=False, default=str) + "\n")
    spec = "{" + ", ".join(f"'{c}': '{t}'" for c, t in cols) + "}"
    con.execute(f"INSERT INTO {table} SELECT * FROM read_json('{path.as_posix()}', format = 'newline_delimited', columns = {spec})")


def load(con: duckdb.DuckDBPyConnection, reports: list[dict], extractions: dict[tuple[str, str], Extraction], pages: list[dict],
         copies: list[dict] | None = None) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        _insert(con, "meta_language", [{"lang": k, "site_code": v[0], "name_en": v[1], "name_native": v[2]} for k, v in LANG_NAMES.items()], tmpdir)
        for table, rows in dim_rows().items():
            _insert(con, table, rows, tmpdir)
        _insert(con, "report", reports, tmpdir)
        _insert(con, "report_page", pages, tmpdir)
        _insert(con, "report_copy", copies or [], tmpdir)

        sentences, facts, unparsed = [], [], []
        indicators: dict[str, dict] = {}
        aliases: dict[tuple[str, str], dict] = {}
        for r in reports:
            ex = extractions[(r["source"], r["slug"])]
            sec = {}
            for s in ex.sentences:
                sec[s.sentence_no] = s.section
                sentences.append({"report_id": r["report_id"], "sentence_no": s.sentence_no, "section": s.section, "text": s.text,
                                  "n_numbers": s.n_numbers, "n_parsed": s.n_parsed})
            for u in ex.unparsed:
                unparsed.append({"report_id": r["report_id"], "sentence_no": u.sentence_no, "section": u.section, "number": u.number,
                                 "fragment": u.fragment, "reason": u.reason})
            for o in ex.observations:
                code = o.indicator_code
                if code not in indicators:
                    indicators[code] = indicator_row(code, o.indicator_group, o.crime_code, o.item, o.measure)
                facts.append({
                    "report_id": r["report_id"], "sentence_no": o.sentence_no, "item_no": o.item_no, "indicator_code": code,
                    "indicator_group": o.indicator_group, "crime_code": o.crime_code, "measure": o.measure, "value": o.value,
                    "period_start": r["period_start"], "period_end": r["period_end"], "period_days": r["period_days"],
                    "distributive": o.distributive, "is_implicit": o.implicit, "match_kind": o.match_kind, "phrase_hy": o.phrase,
                })
                if o.indicator_group == "crime" and o.phrase:
                    a = aliases.setdefault((o.phrase, o.crime_code), {
                        "alias_hy": o.phrase, "crime_code": o.crime_code, "match_kind": o.match_kind, "pattern": o.pattern,
                        "n_used": 0, "first_date": r["period_end"], "last_date": r["period_end"]})
                    a["n_used"] += 1
                    d = r["period_end"] or r["published_at"][:10]
                    a["first_date"] = min(filter(None, (a["first_date"], d)))
                    a["last_date"] = max(filter(None, (a["last_date"], d)))
        _insert(con, "report_sentence", sentences, tmpdir)
        _insert(con, "dim_indicator", sorted(indicators.values(), key=lambda x: x["sort_order"]), tmpdir)
        _insert(con, "dim_crime_alias", list(aliases.values()), tmpdir)
        _insert(con, "fact_observation", facts, tmpdir)
        _insert(con, "stg_unparsed", unparsed, tmpdir)
    con.execute("""
        UPDATE dim_indicator d SET first_date = s.first_date, last_date = s.last_date, n_reports = s.n_reports
        FROM (SELECT indicator_code, min(period_end) AS first_date, max(period_end) AS last_date,
                     count(DISTINCT report_id) AS n_reports
              FROM fact_observation GROUP BY indicator_code) s
        WHERE d.indicator_code = s.indicator_code""")
    log.info("loaded: %d reports, %d pages, %d copies, %d sentences, %d observations, %d unparsed, %d indicators, %d aliases",
             len(reports), len(pages), len(copies or []), len(sentences), len(facts), len(unparsed), len(indicators), len(aliases))


def _meta(con: duckdb.DuckDBPyConnection, reports: list[dict]) -> None:
    kinds = Counter(r["report_type"] for r in reports)
    sources = Counter(r["source"] for r in reports)
    rows = {
        "source": config.absolute_url(f"/{config.LANGS['hy']}{config.CATEGORY_PATH}.html"),
        "source_title_hy": config.CATEGORY_TITLE_HY,
        "source_new_site": f"{config.MIA_BASE_URL}/{config.MIA_NEWS_PAGE}",
        "n_reports_old_site": str(sources[config.SOURCE_OLD]),
        "n_reports_new_site": str(sources[config.SOURCE_MIA]),
        "built_at": utc_now(),
        "package_version": __version__,
        "duckdb_version": duckdb.__version__,
        "n_reports": str(len(reports)),
        "n_daily_summaries": str(kinds["daily_summary"]),
        "first_published": min(r["published_at"] for r in reports),
        "last_published": max(r["published_at"] for r in reports),
    }
    con.executemany("INSERT INTO meta_build VALUES (?, ?)", list(rows.items()))


def build(db_path: str | Path | None = None) -> Path:
    out = Path(db_path) if db_path else config.DUCKDB_PATH
    tmp = out.with_name(out.stem + ".building.duckdb")
    for p in (tmp, tmp.with_name(tmp.name + ".wal")):
        p.unlink(missing_ok=True)
    catalog = read_json(config.CATALOG_DIR / "reports.json")
    if not catalog:
        raise SystemExit("no catalog: run `python -m police_reports catalog` and `fetch` first")
    mia_catalog = read_json(mia.CATALOG_FILE, default=[]) or []
    log.info("parsing %d catalog entries of %s and %d of %s", len(catalog), config.SOURCE_OLD, len(mia_catalog), config.SOURCE_MIA)
    reports, extractions, pages, copies = parse_reports(catalog, mia_catalog)
    con = duckdb.connect(str(tmp))
    con.execute((config.SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
    load(con, reports, extractions, pages, copies)
    _meta(con, reports)
    con.execute((config.SQL_DIR / "views.sql").read_text(encoding="utf-8"))
    con.execute((config.SQL_DIR / "qc.sql").read_text(encoding="utf-8"))
    for check, status, n, details in con.execute("SELECT * FROM qc_summary ORDER BY check_name").fetchall():
        log.info("qc %-32s %-4s %6s  %s", check, status, n, details)
    con.execute("CHECKPOINT")
    con.close()
    tmp.replace(out)
    log.info("database written: %s (%.1f MB)", out, out.stat().st_size / 1e6)
    return out
