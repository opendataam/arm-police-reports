# Database

[English](../en/database.md) · [Հայերեն](../hy/database.md) · [Русский](../ru/database.md)

One DuckDB file, `data/police_reports.duckdb` (about 35 MB). Every table and column has a description stored in the
database (`COMMENT ON`), listed in the [data dictionary](../data_dictionary.md).

## Tables

```
report (1 row per report) ──┬── report_page   (report × language: hy always, ru/en where translated; full text)
                            ├── report_copy   (second publications of a report, not loaded twice)
                            ├── report_sentence (sentences of the Armenian text with their section)
                            ├── fact_observation (values) ── dim_indicator ── dim_measure
                            │                                  └── dim_crime_type ── dim_crime_group
                            │                                         └── dim_crime_alias (wordings)
                            └── stg_unparsed (numbers that were not interpreted)
meta_language, meta_build (provenance); qc_* (quality checks)
```

| table | content |
|---|---|
| `report` | id, source site (`source`), slug, publication time, type (`daily_summary` / `other`), template, period (`period_start`, `period_end`, `period_days`, `period_source`), days stated in the traffic sentence, translations available, extraction counts |
| `report_page` | the page in every language: URL, title, full plain text, size, SHA-256, download time |
| `report_copy` | second publications of a report (the summaries of February–April 2026 repeated by the new site, double publications on the new site): site, URL, title, time, text, `same_values` |
| `report_sentence` | every sentence of the Armenian text, its section, numbers found and used |
| `fact_observation` | one row per value: report, sentence, indicator, crime type, measure, value, period, flags `distributive`, `is_implicit`, `match_kind`, the Armenian phrase |
| `dim_indicator` | 259 indicators with names and descriptions in hy/en/ru and coverage (first and last date, number of reports) |
| `dim_crime_type`, `dim_crime_group` | 160 crime types in 19 groups, hy/en/ru, with `parent_code` |
| `dim_measure` | registered, solved, solved committed earlier, count |
| `dim_crime_alias` | every Armenian wording found and the type it was mapped to |
| `stg_unparsed` | numbers not turned into observations, with the reason |

## Views

| view | use |
|---|---|
| `v_observation` | observations with names in three languages and the source sentence |
| `v_report_indicator` | value of every indicator in every report (summed over sentences) |
| `v_daily_summary` | one row per daily summary with the key figures (totals, traffic, persons) |
| `v_monthly_indicator`, `v_annual_indicator` | sums by month / year of `period_end`, number of reports, days covered, value per covered day |
| `v_crime_series`, `v_crime_series_monthly` | crime values rolled up to the parent type, for long series |
| `v_coverage_month`, `v_coverage_calendar` | days covered by the summaries; gaps and overlaps |
| `v_report_languages` | titles and links of each report in hy/ru/en |

## Conventions

* **Period.** A value counts events of the report period, (`period_start`, `period_end`]. Monthly and annual views
  group reports by the month of `period_end` and give `days_covered`; divide by it (`value_per_day`) to compare
  months with different coverage.
* **Missing ≠ zero, except where stated.** A crime type absent from a breakdown had no solved cases reported for the
  period; for 2013–2017 only selected types were reported. A traffic sentence that names no deaths means 0 killed
  (`v_daily_summary.rta_killed` applies this).
* **Lower bounds.** `is_implicit = TRUE` (2025–2026): the type was listed without a number, `value = 1` means "at
  least one".
* **Languages.** Names are in columns `name_hy`, `name_en`, `name_ru` (and `description_*`).

## Examples

```sql
-- key figures of every daily summary
SELECT period_end, period_days, total_solved, rta_accidents, rta_killed, rta_injured
FROM v_daily_summary ORDER BY period_end;

-- top crime types solved in 2024, names in Russian
SELECT t.name_ru, sum(f.value) AS solved
FROM fact_observation f JOIN dim_crime_type t USING (crime_code)
WHERE f.measure = 'solved' AND year(f.period_end) = 2024
GROUP BY ALL ORDER BY solved DESC LIMIT 20;

-- monthly fraud per day of coverage
SELECT month, value, days_covered, value_per_day
FROM v_monthly_indicator WHERE indicator_code = 'crime.fraud.solved' ORDER BY month;

-- long series of solved thefts across all wordings
SELECT month, value_per_day FROM v_crime_series_monthly
WHERE series_code = 'theft' AND measure = 'solved' ORDER BY month;

-- how a type was worded in the texts
SELECT alias_hy, match_kind, n_used, first_date, last_date
FROM dim_crime_alias WHERE crime_code = 'driving_without_license' ORDER BY n_used DESC;

-- check a value against its sentence
SELECT published_at, indicator_en, value, sentence_hy
FROM v_observation WHERE indicator_code = 'crime.murder.solved' ORDER BY published_at DESC LIMIT 5;
```

From Python:

```python
import duckdb
con = duckdb.connect("data/police_reports.duckdb", read_only=True)
df = con.sql("SELECT * FROM v_annual_indicator WHERE indicator_group = 'rta'").df()
```

The Parquet export of every table and view is part of the data release (`police_reports-parquet.zip`, see
[maintenance](maintenance.md)).

More examples, with their results and charts, are in the [notebooks](../../notebooks/README.md):
[getting started](../../notebooks/en/01_quickstart.ipynb), [crime types and long series](../../notebooks/en/02_crime.ipynb), [road traffic accidents and persons found](../../notebooks/en/03_road_traffic.ipynb), [texts, coverage and data quality](../../notebooks/en/04_texts_quality.ipynb).
`make lab` opens them in JupyterLab.
