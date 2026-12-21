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
press releases about single cases or links to a TV programme (`report.report_type = 'other'`). The section has not been
updated since April 2026. The new website of the Police ([police.mia.gov.am](https://police.mia.gov.am/)) does not
host this archive, but it carried the summaries from February to July 2026 (see *The new site* below).

### Languages

Armenian is the language of the original and the master list of the database. Russian and English translations
exist for about 1,780 reports each: July 2013 – December 2021 (with gaps), June – November 2025 and July 2026. The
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

## The new site (February – July 2026)

In February 2026 the Police moved to <https://police.mia.gov.am>, a subsite of the Ministry of Internal Affairs. It
has no section for the summaries: they are ordinary news items (*Բոլոր նորությունները*, All news:
<https://police.mia.gov.am/all-news>) of the category *Համակարգի լրատու*, recognised by the title
*Օպերատիվ իրավիճակը հանրապետությունում &lt;dates&gt;*. The text has the same form as on the old site.

* The site carries 89 summaries, published from 2026-02-12 to 2026-07-20. No summary was published after
  20 July 2026 (checked on 2026-12-21 in the news list, the site search, mia.gov.am and the Telegram channel of the
  Police).
* 23 of them repeat summaries of the old site (11 February – 15 April 2026; the old site is the more complete one
  for that time: 17 of its summaries are not on the new site), and 2 were published twice on the new site. A
  reporting period is loaded once: 64 reports come from the new site (`report.source = 'police.mia.gov.am'`), the
  25 second publications are listed in `report_copy` (see [data quality](data_quality.md)).
* 2 summaries were filed by the editors under another content type (`/articles/heroes/…` instead of
  `/articles/news/…`). They are not in the news list and are found only by the search of the site.
* Russian and English translations exist for 11 summaries (published 6 – 20 July 2026). A translation has its own
  slug and the same article id as the Armenian original.
* The TLS certificate is valid and always verified (`--insecure` applies to old.police.am only).

### API of the new site

The pages are rendered from a JSON API, which the collector reads directly (`src/police_reports/mia.py`):

| request | answer |
|---|---|
| `GET /api/v1/content/site-context?domain=police.mia.gov.am` | id of the site (`site_id` in the other requests) |
| `GET /api/v1/content/page?lang=hy&slug=all-news` | the page "All news" with the id of its list block |
| `POST /api/v1/content-display/<block>`, body `{"language", "pageNumber", "filters"}` | a page of the news list, newest first: 12 cards with id, slug, title, creation time, categories |
| `POST /api/v1/search`, body `{"query", "language", "pageNumber", "itemsPerPage", "pageMetadata"}` | full-text search, at most 12 results per page, with the addresses of an item in every language |
| `GET /api/v1/content/article?lang=…&type=…&slug=…` | an article: content blocks `block_alert` (the headline with the total) and `block_richtext` (HTML with the breakdown) |

The times of the API are UTC; the collector converts them to the time of Yerevan (UTC+4), which the old site showed.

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

The new site is collected by the same commands; `--source mia` limits them to the new site and `--source old` to
the old one (`make … SOURCE=mia`):

* **catalog** reads the Armenian news list and the search results for the title, keeps the items titled as
  summaries, and adds the items of the Russian and English news lists with the same article id. The answers are
  stored in `data/raw/mia/list/` and `data/raw/mia/search/`, the list of summaries in
  `data/catalog/mia_reports.json`. `--max-pages N` limits the news lists to their first N pages; the search is
  always read in full.
* **fetch** downloads the JSON of every article into `data/raw/mia/articles/<lang>/<article id>.json.gz` (log:
  `data/catalog/mia_fetched.json`). An article that changed on the site (`updated_at`) is downloaded again.
* **build** joins the content blocks of an article into the same plain text as a report page of the old site and
  loads a summary only if no report has its reporting period yet.

The snapshot in this repository was collected on 2026-12-21: 3,111 Armenian, 1,776 Russian and 1,770 English pages,
all downloaded without errors (94 MB of compressed HTML).

From the new site the snapshot holds 89 Armenian, 11 Russian and 11 English articles (0.8 MB of compressed JSON),
collected on the same day.
