# Source and collection

[English](../en/sources.md) · [Հայերեն](../hy/sources.md) · [Русский](../ru/sources.md)

## The source

The daily summaries were published by the Police of the Republic of Armenia on its old website in the section
*Նորություններ → Օպերատիվ ամփոփագրեր → Վիճակագրական տվյալներ* (News → Operational summaries → Statistical data):

* Armenian list: <https://old.police.am/am/նորություններ/crime-reports/վիճակագրական-տվյալներ.html>
  (percent-encoded in the browser: `https://old.police.am/%D5%B6%D5%B8%D6%80…`);
* Russian and English lists: the same path under `/ru/` and `/en/`;
* report pages: `https://old.police.am/news/view/<slug>.html` (Armenian), `/ru/news/view/<slug>.html`,
  `/en/news/view/<slug>.html`. A translation has the same slug as the Armenian original.

The section holds 3,111 items, from 2013-06-04 to 2026-04-15. Almost all are daily summaries titled
*Օպերատիվ իրավիճակը հանրապետությունում՝ &lt;dates&gt;* ("Operational situation in the republic"); a few are
press releases about single cases or links to a TV programme (`report.report_type = 'other'`). The new website of
the Ministry of Internal Affairs ([police.mia.gov.am](https://police.mia.gov.am/)) does not host this archive.

### Languages

Armenian is the language of the original and the master list of the database. Russian and English translations
exist for about 1,770 reports each: July 2013 – December 2021 (with gaps) and June – November 2025. The
translations are stored in `report_page` (full text) for reference and for checking terminology; the figures are
extracted from the Armenian text only, so the database is consistent over the whole period. The English and Russian
names of crime types follow the wording of the official translations where one exists (see
[indicators](indicators.md)).

### Structure of the site

* A list page shows 100 items, newest first: `…/վիճակագրական-տվյալներ-N.html`, N = 1…32 (in December 2026).
  Each item (`li.combo_hover`) has the title and link (`a.news_title`), the date and time `dd.mm.yyyy HH:MM`
  (`div.news_date`) and the category.
* The Russian and English list pages are the Armenian page N filtered to the reports that have a translation, so
  they can be empty in the middle of the archive. The collector therefore reads every page number of the Armenian
  list in every language.
* A report page has the title (`h1.news_title`), the date, the category and the text (`div.news_text`). Some
  2017–2018 summaries contain only a video (title marked *ՏԵՍԱՆՅՈՒԹ*, "video") and no text.

### TLS certificate

Since 2026-08-17 the certificate of old.police.am has expired, and the server does not send the intermediate
certificate. HTTPS verification fails in any client. The collector verifies certificates by default; to collect the
data despite the expired certificate, switch verification off explicitly:

```bash
make all INSECURE=1                                  # or
python -m police_reports --insecure catalog
POLICE_REPORTS_INSECURE=1 python -m police_reports fetch
```

The pages are public and only read, but without verification their authenticity cannot be checked by TLS; every
downloaded page is stored with its SHA-256 (`data/catalog/fetched.json`, `report_page.sha256`).

## Collection

1. **Catalog** (`python -m police_reports catalog`): reads all list pages in Armenian, then the same page numbers in
   Russian and English; stores the list pages in `data/raw/list/<lang>/page-NNNN.html.gz` and the list of reports in
   `data/catalog/reports.json` (language, slug, URL, title, publication time, list page). `--max-pages N` reads only
   the first N pages and merges them into the existing catalog (for updates).
2. **Fetch** (`python -m police_reports fetch`): downloads every report page that is not yet on disk into
   `data/raw/reports/<lang>/<slug>.html.gz` and records status, size, SHA-256 and time in
   `data/catalog/fetched.json`. Requests are paced (0.7 s by default) and retried on network errors and 5xx.
3. **Build** (`python -m police_reports build`): parses the pages and builds the database (see
   [methodology](methodology.md) and [database](database.md)).

The snapshot in this repository was collected on 2026-12-21: 3,111 Armenian, 1,776 Russian and 1,770 English pages,
all downloaded without errors (94 MB of compressed HTML).
