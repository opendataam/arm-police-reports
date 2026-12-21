VENV ?= .venv
# The project virtualenv is used when it exists: Homebrew/Debian Python forbid
# system-wide `pip install` (PEP 668). Override with `make ... PY=python3`.
PY ?= $(if $(wildcard $(VENV)/bin/python),$(VENV)/bin/python,python3)
UV := $(shell command -v uv 2>/dev/null)
# INSECURE=1 switches off TLS verification for old.police.am (certificate expired 2026-08-17)
# SOURCE=old|mia|all picks the site for catalog/fetch/update/all: old.police.am (2013 - April 2026,
# frozen), police.mia.gov.am (February 2026 -) or both (default)
FLAGS := $(if $(INSECURE),--insecure,) $(if $(SOURCE),--source $(SOURCE),)
RUN = PYTHONPATH=src $(PY) -m police_reports $(FLAGS)
# Extras installed by `make install`; `make lab` adds the notebook extra (JupyterLab, pandas, matplotlib)
EXTRAS ?= dev
# What `make lab` opens (a folder or a notebook) and extra JupyterLab options, e.g. LAB_FLAGS=--no-browser
NB ?= notebooks
LAB_FLAGS ?=
# Options of `make posters`: --from-db (read the figures from the database), --no-render (no PNG), --lang ru,
# --print (also posters/print/: PDF of A3, PDF with a bleed, PNG at 300 dpi)
POSTER_FLAGS ?=

.PHONY: help install all catalog update fetch build docs notebooks lab jupyter-ready posters test lint clean pack release download download-raw

help:
	@echo "make install   create $(VENV) and install the package with dev extras (editable); EXTRAS=dev,notebook adds Jupyter"
	@echo "make all       full pipeline: catalog, fetch, build, docs"
	@echo "make catalog   find the reports in hy/ru/en on both sites -> data/catalog/{reports,mia_reports}.json"
	@echo "make update    read only the first 3 list pages (new reports), then fetch, build, docs"
	@echo "make fetch     download the reports -> data/raw/reports (old site), data/raw/mia (new site)"
	@echo "make build     (re)build data/police_reports.duckdb from the raw pages"
	@echo "make docs      regenerate docs/data_dictionary.md and docs/*/{indicators,coverage}.md"
	@echo "make lab       open the example notebooks (notebooks/en, hy, ru) in JupyterLab; NB=notebooks/ru/02_crime.ipynb opens one"
	@echo "make notebooks regenerate the notebooks from src/police_reports/notebooks and run them"
	@echo "make posters   regenerate the posters (posters/*.png, hy/ru/en) from posters/data.json; POSTER_FLAGS=--from-db reads the database"
	@echo "make test      run tests"
	@echo "make lint      run ruff"
	@echo "make pack      pack release assets into data/release/ (no upload)"
	@echo "make release   pack and publish a GitHub release data-YYYY-MM-DD (needs gh; publishes!)"
	@echo "make download  download the latest published database into data/"
	@echo "make download-raw  download the raw pages of the latest release into data/raw"
	@echo "add SOURCE=mia to catalog/fetch/update/all to read only the new site police.mia.gov.am (old: SOURCE=old)"
	@echo "add INSECURE=1 to catalog/fetch/update/all while the certificate of old.police.am is expired"

install:
ifdef UV
	$(UV) venv --allow-existing $(VENV)
	$(UV) pip install --python $(VENV)/bin/python -e '.[$(EXTRAS)]'
else
	python3 -m venv $(VENV)
	$(VENV)/bin/python -m pip install -e '.[$(EXTRAS)]'
endif

all: catalog fetch build docs

catalog:
	$(RUN) catalog

update:
	$(RUN) catalog --max-pages 3
	$(RUN) fetch
	$(RUN) build
	$(RUN) docs

fetch:
	$(RUN) fetch

build:
	$(RUN) build

docs:
	$(RUN) docs

# Jupyter is installed into $(VENV) on first use; the notebooks read data/police_reports.duckdb
jupyter-ready:
	@$(PY) -c "import jupyterlab, nbclient, matplotlib, pandas" 2>/dev/null || $(MAKE) install EXTRAS=dev,notebook
	@test -f data/police_reports.duckdb || echo "data/police_reports.duckdb is missing: run 'make download' or 'make all INSECURE=1' before running the notebooks"

notebooks: jupyter-ready
	$(RUN) notebooks

lab: jupyter-ready
	$(PY) -m jupyterlab --LabApp.default_url=/lab/tree/$(NB) $(LAB_FLAGS)

# Needs Chrome or Chromium (POLICE_REPORTS_CHROME=<path>) and access to Google Fonts
posters:
	$(RUN) posters $(POSTER_FLAGS)

test:
	PYTHONPATH=src $(PY) -m pytest -q

lint:
	$(PY) -m ruff check src tests

pack:
	$(RUN) pack

release:
	$(RUN) release

download:
	$(RUN) download

download-raw:
	$(RUN) download --parts raw

clean:
	rm -f data/police_reports.duckdb data/*.building.duckdb
