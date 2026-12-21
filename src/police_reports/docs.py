"""Generate the documentation that is derived from the database:

* ``docs/data_dictionary.md``  every table, view and column with its comment (from the DuckDB catalog);
* ``docs/<lang>/indicators.md`` crime groups, crime types and indicators with names in that language
  and their coverage;
* ``docs/<lang>/coverage.md``   reports per year, languages, templates, extraction and quality checks.

Run ``python -m police_reports docs`` after ``build``. Do not edit the generated files by hand.
"""

from __future__ import annotations

import logging
from pathlib import Path

import duckdb

from . import config

log = logging.getLogger(__name__)

LANGS = ("en", "hy", "ru")

PREFIX_TITLES = [
    ("meta_", "Metadata / provenance"),
    ("report", "Reports"),
    ("dim_", "Dimensions"),
    ("fact_", "Facts"),
    ("stg_", "Staging"),
    ("qc_", "Data quality"),
    ("v_", "Views"),
]

T = {
    "en": {
        "gen": "Generated automatically by `python -m police_reports docs` from the database — do not edit by hand.",
        "ind_title": "Indicators and crime types",
        "ind_intro": ("Every crime type found in the reports, grouped, with the period in which it occurs and the number of "
                      "reports that give a value for it. A type with a *parent* is a narrower wording of the parent type: "
                      "use the parent (`v_crime_series`) for long series. Names follow the official English versions of "
                      "the reports where they exist."),
        "other_ind": "Totals, persons and road traffic accidents",
        "cols_type": ["code", "name", "parent", "first", "last", "reports", "wordings"],
        "cols_ind": ["indicator_code", "name", "unit", "first", "last", "reports"],
        "measures": "Measures",
        "cols_meas": ["measure", "name", "description"],
        "cov_title": "Coverage",
        "by_year": "Reports per year",
        "cols_year": ["year", "reports", "daily summaries", "with data", "Russian", "English", "templates", "observations", "unparsed"],
        "by_source": "Reports per source site",
        "cols_source": ["site", "reports", "daily summaries", "first published", "last published", "copies not loaded"],
        "qc": "Data quality checks",
        "cols_qc": ["check", "status", "issues", "details"],
        "build": "Build",
        "cols_build": ["property", "value"],
    },
    "hy": {
        "gen": "Ստեղծվում է ավտոմատ `python -m police_reports docs` հրամանով տվյալների բազայից․ ձեռքով մի խմբագրեք։",
        "ind_title": "Ցուցանիշներ և հանցագործությունների տեսակներ",
        "ind_intro": ("Ամփոփագրերում հանդիպող հանցագործությունների բոլոր տեսակները՝ ըստ խմբերի, այն ժամանակահատվածով, երբ "
                      "դրանք հանդիպում են, և այն ամփոփագրերի թվով, որոնցում տրված է դրանց արժեքը։ *Ծնող* ունեցող տեսակը "
                      "ծնող տեսակի ավելի նեղ ձևակերպումն է․ երկար շարքերի համար օգտագործեք ծնող տեսակը (`v_crime_series`)։"),
        "other_ind": "Ընդհանուր թվեր, անձինք և ճանապարհատրանսպորտային պատահարներ",
        "cols_type": ["կոդ", "անվանում", "ծնող", "առաջին", "վերջին", "ամփոփագրեր", "ձևակերպումներ"],
        "cols_ind": ["indicator_code", "անվանում", "միավոր", "առաջին", "վերջին", "ամփոփագրեր"],
        "measures": "Չափումներ",
        "cols_meas": ["measure", "անվանում", "նկարագրություն"],
        "cov_title": "Ընդգրկում",
        "by_year": "Ամփոփագրեր ըստ տարիների",
        "cols_year": ["տարի", "հրապարակումներ", "օրական ամփոփագրեր", "տվյալներով", "ռուսերեն", "անգլերեն", "կաղապարներ",
                      "դիտարկումներ", "չմշակված"],
        "by_source": "Ամփոփագրեր ըստ աղբյուր կայքի",
        "cols_source": ["կայք", "հրապարակումներ", "օրական ամփոփագրեր", "առաջին հրապարակում", "վերջին հրապարակում",
                        "չբեռնված կրկնօրինակներ"],
        "qc": "Տվյալների որակի ստուգումներ",
        "cols_qc": ["ստուգում", "կարգավիճակ", "խնդիրներ", "մանրամասներ"],
        "build": "Կառուցում",
        "cols_build": ["հատկություն", "արժեք"],
    },
    "ru": {
        "gen": "Генерируется автоматически командой `python -m police_reports docs` из базы данных — не редактировать вручную.",
        "ind_title": "Показатели и виды преступлений",
        "ind_intro": ("Все виды преступлений, встречающиеся в сводках, по группам, с периодом, в котором они встречаются, и "
                      "числом сводок, где для них указано значение. Вид с *родителем* — более узкая формулировка "
                      "родительского вида: для длинных рядов используйте родительский вид (`v_crime_series`). Названия "
                      "следуют официальным русским версиям сводок, где они есть."),
        "other_ind": "Итоги, лица и дорожно-транспортные происшествия",
        "cols_type": ["код", "название", "родитель", "с", "по", "сводок", "формулировок"],
        "cols_ind": ["indicator_code", "название", "единица", "с", "по", "сводок"],
        "measures": "Меры",
        "cols_meas": ["measure", "название", "описание"],
        "cov_title": "Охват",
        "by_year": "Сводки по годам",
        "cols_year": ["год", "публикаций", "ежедневных сводок", "с данными", "на русском", "на английском", "шаблоны",
                      "наблюдений", "не разобрано"],
        "by_source": "Сводки по сайтам-источникам",
        "cols_source": ["сайт", "публикаций", "ежедневных сводок", "первая публикация", "последняя публикация",
                        "незагруженных копий"],
        "qc": "Проверки качества данных",
        "cols_qc": ["проверка", "статус", "проблем", "подробности"],
        "build": "Сборка",
        "cols_build": ["свойство", "значение"],
    },
}


def _md(s) -> str:
    return "" if s is None else str(s).replace("|", "\\|").replace("\n", " ")


def _row(cells) -> str:
    return "| " + " | ".join(_md(c) for c in cells) + " |"


def _table(cols, rows) -> list[str]:
    return [_row(cols), "|" + "---|" * len(cols), *(_row(r) for r in rows), ""]


def write_indicators(con, docs_dir: Path) -> None:
    groups = con.execute("SELECT group_code, name_hy, name_en, name_ru FROM dim_crime_group ORDER BY sort_order").fetchall()
    types = con.execute("""
        SELECT t.group_code, t.crime_code, t.name_hy, t.name_en, t.name_ru, t.parent_code,
               min(f.period_end), max(f.period_end), count(DISTINCT f.report_id),
               (SELECT count(*) FROM dim_crime_alias a WHERE a.crime_code = t.crime_code)
        FROM dim_crime_type t LEFT JOIN fact_observation f USING (crime_code)
        GROUP BY t.sort_order, t.group_code, t.crime_code, t.name_hy, t.name_en, t.name_ru, t.parent_code
        ORDER BY t.sort_order""").fetchall()
    others = con.execute("""
        SELECT indicator_code, name_hy, name_en, name_ru, unit, first_date, last_date, n_reports
        FROM dim_indicator WHERE indicator_group <> 'crime' ORDER BY sort_order""").fetchall()
    measures = con.execute("SELECT * FROM dim_measure").fetchall()
    for lang in LANGS:
        tx = T[lang]
        k = {"hy": 0, "en": 1, "ru": 2}[lang]
        lines = [f"# {tx['ind_title']}", "", tx["gen"], "", tx["ind_intro"], "", f"## {tx['measures']}", ""]
        lines += _table(tx["cols_meas"], [(m[0], m[1 + k], m[4 + k]) for m in measures])
        lines += [f"## {tx['other_ind']}", ""]
        lines += _table(tx["cols_ind"], [(f"`{o[0]}`", o[1 + k], o[4], o[5], o[6], o[7]) for o in others])
        for g in groups:
            rows = [(f"`{t[1]}`", t[2 + k], f"`{t[5]}`" if t[5] else "", t[6] or "", t[7] or "", t[8], t[9])
                    for t in types if t[0] == g[0]]
            if rows:
                lines += [f"## {g[1 + k]}", ""] + _table(tx["cols_type"], rows)
        out = docs_dir / lang / "indicators.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(lines), encoding="utf-8")


def write_coverage(con, docs_dir: Path) -> None:
    years = con.execute("""
        SELECT year(r.published_at) AS y, count(*), count(*) FILTER (WHERE report_type = 'daily_summary'),
               count(*) FILTER (WHERE report_type = 'daily_summary' AND n_observations > 0), count(*) FILTER (WHERE has_ru), count(*) FILTER (WHERE has_en),
               string_agg(DISTINCT template, ', ' ORDER BY template), sum(n_observations), sum(n_unparsed)
        FROM report r GROUP BY ALL ORDER BY y""").fetchall()
    sources = con.execute("""
        SELECT r.source, count(*), count(*) FILTER (WHERE report_type = 'daily_summary'),
               min(published_at)::DATE, max(published_at)::DATE,
               (SELECT count(*) FROM report_copy c WHERE c.source = r.source)
        FROM report r GROUP BY r.source ORDER BY min(published_at)""").fetchall()
    qc = con.execute("SELECT * FROM qc_summary ORDER BY check_name").fetchall()
    meta = con.execute("SELECT key, value FROM meta_build ORDER BY key").fetchall()
    for lang in LANGS:
        tx = T[lang]
        lines = [f"# {tx['cov_title']}", "", tx["gen"], "", f"## {tx['by_year']}", ""]
        lines += _table(tx["cols_year"], years)
        lines += [f"## {tx['by_source']}", ""] + _table(tx["cols_source"], sources)
        lines += [f"## {tx['qc']}", ""] + _table(tx["cols_qc"], qc)
        lines += [f"## {tx['build']}", ""] + _table(tx["cols_build"], meta)
        (docs_dir / lang / "coverage.md").write_text("\n".join(lines), encoding="utf-8")


def write_data_dictionary(con, out: Path) -> None:
    objects = con.execute("""
        SELECT table_name, 'table' AS kind, comment FROM duckdb_tables() WHERE schema_name = 'main'
        UNION ALL
        SELECT view_name, 'view', comment FROM duckdb_views() WHERE schema_name = 'main' AND NOT internal
        ORDER BY 1""").fetchall()
    cols = con.execute("""
        SELECT table_name, column_name, data_type, comment FROM duckdb_columns()
        WHERE schema_name = 'main' ORDER BY table_name, column_index""").fetchall()
    by_table: dict[str, list] = {}
    for t, c, typ, com in cols:
        by_table.setdefault(t, []).append((c, typ, com))
    lines = [
        "# Data dictionary", "",
        ("Generated automatically from the DuckDB catalog by `python -m police_reports docs` — do not edit by hand. "
         "The descriptions are stored in the database itself (`duckdb_tables()`, `duckdb_columns()`, `duckdb_views()`) and "
         "are defined in `sql/schema.sql`, `sql/views.sql` and `sql/qc.sql` (`COMMENT ON`). Overview of the schema: "
         "[database.md](en/database.md) ([hy](hy/database.md), [ru](ru/database.md))."), "",
    ]
    done = set()
    for prefix, title in PREFIX_TITLES:
        group = [o for o in objects if o[0].startswith(prefix) and o[0] not in done]
        if not group:
            continue
        lines += [f"## {title}", ""]
        for name, kind, comment in group:
            done.add(name)
            n = con.execute(f'SELECT count(*) FROM "{name}"').fetchone()[0]
            lines += [f"### `{name}` ({kind}, {n:,} rows)", "", _md(comment) or "_no description_", "",
                      "| column | type | description |", "|---|---|---|"]
            lines += [f"| `{c}` | {typ} | {_md(com)} |" for c, typ, com in by_table.get(name, [])]
            lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")


def write_all(db_path: str | Path | None = None) -> None:
    db_path = Path(db_path) if db_path else config.DUCKDB_PATH
    if not db_path.exists():
        raise SystemExit(f"{db_path} not found: run `python -m police_reports build` first")
    docs_dir = config.DOCS_DIR
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        write_data_dictionary(con, docs_dir / "data_dictionary.md")
        write_indicators(con, docs_dir)
        write_coverage(con, docs_dir)
    finally:
        con.close()
    log.info("written docs/data_dictionary.md and docs/{%s}/{indicators,coverage}.md", ",".join(LANGS))
