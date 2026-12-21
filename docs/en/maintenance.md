# Maintenance

[English](../en/maintenance.md) · [Հայերեն](../hy/maintenance.md) · [Русский](../ru/maintenance.md)

## Setup

Python 3.10+.

```bash
make install        # creates .venv (with uv if available) and installs the package with dev extras
make install EXTRAS=dev,notebook   # also JupyterLab, pandas and matplotlib (`make lab` does this on first use)
make help           # all targets
```

## Updating the data

```bash
make update INSECURE=1   # first 3 list pages (new reports) -> fetch -> build -> docs
make all INSECURE=1      # full crawl of all list pages -> fetch -> build -> docs
```

`INSECURE=1` (or `--insecure`, or `POLICE_REPORTS_INSECURE=1`) switches off TLS verification, needed while the
certificate of old.police.am is expired (see [sources](sources.md)). Without it the collector verifies certificates.

Only missing pages are downloaded; `fetch --force` downloads everything again. `build` always rebuilds the database
from the raw pages (about 20 seconds) into `data/police_reports.building.duckdb` and replaces the database only when
it has finished.

Commands of the CLI (`python -m police_reports <command>`): `catalog`, `fetch`, `build`, `docs`, `notebooks`, `all`,
`pack`, `release`, `download`.

## Improving the extraction

1. Build, then look at what was not interpreted:
   ```sql
   SELECT * FROM qc_unparsed_top LIMIT 50;
   SELECT alias_hy, crime_code, n_used FROM dim_crime_alias WHERE match_kind = 'keyword' ORDER BY n_used DESC;
   ```
2. Add a pattern to an existing type in `src/police_reports/reference.py`, or a new type with names in Armenian,
   English and Russian (`T(code, parent, group, hy, en, ru, *patterns)`). Patterns match the whole cleaned phrase;
   use `W` inside a wording (does not cross a comma or a conjunction) and `WC` only between two fixed words.
3. `make build test docs`; check that `unparsed_share` did not grow and that the new wording appears in
   `dim_crime_alias`.

Rules for the extractor itself (new sentence forms) are in `src/police_reports/extract.py`; add a test with the
sentence to `tests/test_extract.py` first.

## Tests and lint

```bash
make test     # parsers, extraction on real sentences, database checks (skipped without the database), docs
make lint     # ruff
```

The documentation tests check that every document exists in English, Armenian and Russian and that relative links
resolve.

## Generated files

`make docs` regenerates `docs/data_dictionary.md` (from the comments in the database) and `docs/<lang>/indicators.md`,
`docs/<lang>/coverage.md`. Comments of tables and columns are edited in `sql/schema.sql`, `sql/views.sql`,
`sql/qc.sql`; names of types and indicators in `reference.py`.

`make notebooks` regenerates the [example notebooks](../../notebooks/README.md) `notebooks/<lang>/*.ipynb` and
`notebooks/README.md` from `src/police_reports/notebooks/` (one module per notebook: the text of the cells in three
languages, the code shared by all of them) and runs them against `data/police_reports.duckdb`, so the files in git
carry their tables and charts. It takes about half a minute; run it after `make build`.

`make lab` opens the notebooks in JupyterLab for interactive work: `make lab NB=notebooks/ru/02_crime.ipynb` opens
one notebook, `LAB_FLAGS=--no-browser` passes options to JupyterLab. JupyterLab saves what you run into the `.ipynb`
files; `make notebooks` brings them back to the generated state, so lasting changes belong in the source modules.
The notebook tests check that the files match their source and, when the database and Jupyter are installed, run
the English notebooks.

## Data releases

The database and the raw pages are not stored in git (`data/catalog/` is). Snapshots are published as GitHub
releases `data-YYYY-MM-DD` with the assets `police_reports.duckdb.xz`, `police_reports-parquet.zip`,
`police_reports-raw.tar.xz` and `SHA256SUMS`:

```bash
make pack        # build the assets in data/release/<tag>/ (local only)
make release     # pack and publish with `gh release create` (needs a clean, pushed working tree)
make download    # download and verify the latest database into data/
```

## Layout of `data/`

```
data/catalog/reports.json      list of reports, all languages (in git)
data/catalog/fetched.json      download log: status, size, SHA-256, time (in git)
data/raw/list/<lang>/          list pages (gzip)
data/raw/reports/<lang>/       report pages (gzip)
data/police_reports.duckdb     database
data/release/                  release assets
```
