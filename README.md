# Daily operational summaries of the Police of Armenia: a database

**English** · [Հայերեն](README.hy.md) · [Русский](README.ru.md)

The Police of the Republic of Armenia published a daily summary of the operational situation on its old website,
[old.police.am](https://old.police.am/), in the section
*News → Operational summaries → Statistical data* (*Վիճակագրական տվյալներ*), from June 2013 to April 2026, and among
the news of its new website, [police.mia.gov.am](https://police.mia.gov.am/all-news), from February to July 2026. Each
summary is a short Armenian text that gives, for the previous day (or weekend), the number of crimes solved by
type, wanted and missing persons found, and road traffic accidents with their casualties. Part of the summaries
were also published in Russian and English.

This repository collects all the summaries, extracts the figures from the texts and builds a
[DuckDB](https://duckdb.org/) database designed for **long time series of indicators**, with the names and
descriptions of indicators in Armenian, English and Russian.

| | |
|---|---|
| Reports | 3,175 in Armenian (2013-06-04 … 2026-07-20), of which 3,164 daily summaries: 3,111 reports from old.police.am and 64 from police.mia.gov.am; 1,787 Russian and 1,781 English translations |
| Observations | ~76,000 values of 266 indicators (crime types × measure, totals, persons, road traffic accidents) |
| Crime types | 167 types in 19 groups, with a hierarchy for series that survive changes of wording |
| Extraction | 99.0 % of the numbers of statistical sentences are turned into observations; the rest is kept for review |

## Quick start

```bash
make install            # virtualenv + package (uv if available)
make download           # the latest published database, if a data release exists
# or build everything from the source site:
make all INSECURE=1     # catalog, fetch, build, docs (INSECURE: the certificate of old.police.am has expired)
make lab                # example notebooks in JupyterLab (installs Jupyter into .venv on first use)
```

```sql
-- road traffic deaths per year, with the number of days covered by the reports
SELECT year, value, days_covered, value_per_day
FROM v_annual_indicator WHERE indicator_code = 'rta.killed.count' ORDER BY year;

-- solved thefts per month across all wordings (theft, theft of personal property, burglary, …)
SELECT month, value, days_covered, name_en, name_ru
FROM v_crime_series_monthly WHERE series_code = 'theft' AND measure = 'solved' ORDER BY month;
```

## Documentation

| | English | Հայերեն | Русский |
|---|---|---|---|
| Source, collection, languages | [sources](docs/en/sources.md) | [sources](docs/hy/sources.md) | [sources](docs/ru/sources.md) |
| How figures are extracted from the texts | [methodology](docs/en/methodology.md) | [methodology](docs/hy/methodology.md) | [methodology](docs/ru/methodology.md) |
| Database schema, views, examples | [database](docs/en/database.md) | [database](docs/hy/database.md) | [database](docs/ru/database.md) |
| Indicators and crime types (generated) | [indicators](docs/en/indicators.md) | [indicators](docs/hy/indicators.md) | [indicators](docs/ru/indicators.md) |
| Data quality and limitations | [data quality](docs/en/data_quality.md) | [data quality](docs/hy/data_quality.md) | [data quality](docs/ru/data_quality.md) |
| Coverage by year, checks (generated) | [coverage](docs/en/coverage.md) | [coverage](docs/hy/coverage.md) | [coverage](docs/ru/coverage.md) |
| Updating and maintenance | [maintenance](docs/en/maintenance.md) | [maintenance](docs/hy/maintenance.md) | [maintenance](docs/ru/maintenance.md) |

Every table and column: [data dictionary](docs/data_dictionary.md) (generated from the comments stored in the database).

## Example notebooks

Jupyter notebooks with example queries, tables and charts, in English, Armenian and Russian. They are stored with
their results, so they can be read on GitHub as they are; `make lab` opens them in JupyterLab for interactive work
([list of notebooks](notebooks/README.md)).

| | English | Հայերեն | Русский |
|---|---|---|---|
| The database: tables, views, indicators, series, export | [01_quickstart](notebooks/en/01_quickstart.ipynb) | [01_quickstart](notebooks/hy/01_quickstart.ipynb) | [01_quickstart](notebooks/ru/01_quickstart.ipynb) |
| Crime types and groups, long series, wordings, measures | [02_crime](notebooks/en/02_crime.ipynb) | [02_crime](notebooks/hy/02_crime.ipynb) | [02_crime](notebooks/ru/02_crime.ipynb) |
| Road traffic accidents and casualties, seasons, wanted and missing persons | [03_road_traffic](notebooks/en/03_road_traffic.ipynb) | [03_road_traffic](notebooks/hy/03_road_traffic.ipynb) | [03_road_traffic](notebooks/ru/03_road_traffic.ipynb) |
| Texts in three languages, search, the two source sites, coverage of the calendar, quality checks | [04_texts_quality](notebooks/en/04_texts_quality.ipynb) | [04_texts_quality](notebooks/hy/04_texts_quality.ipynb) | [04_texts_quality](notebooks/ru/04_texts_quality.ipynb) |

## Posters

Infographic posters on the crimes solved by the police: three designs in Armenian, Russian and English (A3, PNG) —
[posters](posters/README.md). They are generated from `src/police_reports/posters/` by `make posters`.

## Repository layout

```
src/police_reports/   Python package
  catalog.py            crawl the report lists (hy, ru, en) -> data/catalog/reports.json
  fetch.py              download the report pages -> data/raw/reports/<lang>/<slug>.html.gz
  mia.py                the new site police.mia.gov.am (JSON API): catalog and download -> data/catalog/mia_reports.json, data/raw/mia/
  parsers/              HTML of list and report pages; JSON of the new site; sentences, sections, periods
  extract.py            figures from the Armenian text (observations)
  reference.py          crime groups and types (hy/en/ru) with the dictionary of Armenian wordings
  build.py              DuckDB database
  docs.py               generated documentation
  release.py            data releases on GitHub (pack, publish, download)
  notebooks/            cells of the example notebooks (text in en / hy / ru, shared code)
  posters/              figures, copy (hy / ru / en) and designs of the posters
sql/                  schema.sql (tables + comments), views.sql, qc.sql (quality checks)
data/catalog/         list of reports and download log (in git)
data/raw/, data/*.duckdb  raw pages and database (not in git; published as release assets)
docs/                 documentation in en / hy / ru
notebooks/            example notebooks in en / hy / ru (generated, stored with their results)
posters/              infographic posters in hy / ru / en (generated: PNG, source pages, figures)
tests/                tests (pytest)
```

## Licence and attribution

The source texts are published by the Police of the Republic of Armenia. The code of this repository is open; when
you use the data, cite the sources (old.police.am, police.mia.gov.am) and this repository. The figures are operational data as
published in daily press summaries, not official crime statistics: read [data quality](docs/en/data_quality.md)
before drawing conclusions.
