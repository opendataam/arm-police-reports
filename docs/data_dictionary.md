# Data dictionary

Generated automatically from the DuckDB catalog by `python -m police_reports docs` — do not edit by hand. The descriptions are stored in the database itself (`duckdb_tables()`, `duckdb_columns()`, `duckdb_views()`) and are defined in `sql/schema.sql`, `sql/views.sql` and `sql/qc.sql` (`COMMENT ON`). Overview of the schema: [database.md](en/database.md) ([hy](hy/database.md), [ru](ru/database.md)).

## Metadata / provenance

### `meta_build` (table, 12 rows)

Build information: source URLs of both sites, build time, package version, counts.

| column | type | description |
|---|---|---|
| `key` | VARCHAR | Property name |
| `value` | VARCHAR | Property value |

### `meta_language` (table, 3 rows)

Languages of the source sites and of the reference tables. lang is ISO 639-1; site_code is the URL segment used by old.police.am (Armenian = am).

| column | type | description |
|---|---|---|
| `lang` | VARCHAR | ISO 639-1 language code: hy, ru, en |
| `site_code` | VARCHAR | Language segment of the URLs of old.police.am (am, ru, en) |
| `name_en` | VARCHAR | Language name in English |
| `name_native` | VARCHAR | Language name in the language itself |

## Reports

### `report` (table, 3,175 rows)

One row per report (the Armenian text is the master text): every item of the section "Statistical data" of the old site and every daily summary of the news section of the new site. A summary published on both sites, or twice on the new one, is one row; its other publications are in report_copy. Daily summaries ("Operational situation in the republic") cover the period from period_start to period_end (a working day: 1 day; a Monday report: Friday to Monday, 3 days).

| column | type | description |
|---|---|---|
| `report_id` | INTEGER | Sequential id in the order of publication (1 = oldest); assigned anew by every build |
| `source` | VARCHAR | Site the report was taken from: old.police.am (June 2013 - April 2026) \| police.mia.gov.am (the new site, February 2026 -; only the summaries that the old site does not have) |
| `slug` | VARCHAR | Identifier of the report in the address of its Armenian page: old.police.am/news/view/<slug>.html (the same in every language) or police.mia.gov.am/articles/<type>/<slug> (translations have their own slugs, see report_page.url). Unique within a source |
| `published_at` | TIMESTAMP | Publication time on the site, local time of Yerevan (UTC+4); the new site gives UTC, converted here |
| `report_type` | VARCHAR | daily_summary (operational situation in the republic, statistical) \| other (incident descriptions, videos) |
| `template` | VARCHAR | Text template of the daily summary, see docs/en/methodology.md: t2013 (2013-2018: registered and solved by crime type), t2018 (2018-2025: total solved, of which committed earlier, + breakdown "in particular"), t2025 (2025-: bullet lists "N cases: X, Y"; unnumbered lists), NULL for other items |
| `period_start` | DATE | First day of the reporting period (the period runs from the morning of period_start to the morning of period_end) |
| `period_end` | DATE | Last day of the reporting period (usually the publication date) |
| `period_days` | INTEGER | period_end - period_start, days (1 for an ordinary day) |
| `period_source` | VARCHAR | Where the period was taken from: title \| text \| inferred (no dates in the report: the day before publication, Friday to Monday for a Monday report) |
| `days_stated` | INTEGER | Number of days stated in the road traffic sentence ("in the past N days"), NULL if absent; compared with period_days in qc_period_days |
| `has_ru` | BOOLEAN | A Russian translation of the report is published on the site |
| `has_en` | BOOLEAN | An English translation of the report is published on the site |
| `n_sentences` | INTEGER | Sentences of the Armenian text (report_sentence) |
| `n_observations` | INTEGER | Rows of fact_observation extracted from the report |
| `n_unparsed` | INTEGER | Numbers of the statistical sentences that were not turned into observations (rows of stg_unparsed) |

### `report_copy` (table, 25 rows)

Second publications of a report, which are not loaded as reports (their values would be counted twice): the summaries of February-April 2026 that the new site repeats after the old one, and summaries published twice on the new site (the item of the news section, and of two such items the later one, is the report). A copy is matched to its report by the reporting period.

| column | type | description |
|---|---|---|
| `report_id` | INTEGER | Report with the same reporting period (report) |
| `source` | VARCHAR | Site of the copy: police.mia.gov.am |
| `slug` | VARCHAR | Slug of the Armenian article of the copy |
| `content_type` | VARCHAR | Content type of the article on the new site: news; a few summaries are misfiled by the editors (heroes) and are found only by the site search |
| `url` | VARCHAR | Address of the copy |
| `title` | VARCHAR | Title of the copy |
| `published_at` | TIMESTAMP | Publication time of the copy, local time of Yerevan |
| `same_values` | BOOLEAN | TRUE if the text of the copy gives exactly the same indicator values as the report; FALSE: the texts differ (a correction or a typo in one of them), compare text with report_page.text |
| `n_observations` | INTEGER | Values that would be extracted from the copy |
| `text` | VARCHAR | Plain text of the copy, one paragraph per line |
| `n_chars` | INTEGER | Length of the text, characters |
| `bytes` | INTEGER | Size of the downloaded JSON of the article |
| `sha256` | VARCHAR | Hash of the downloaded JSON |
| `fetched_at` | TIMESTAMP | When the copy was downloaded (UTC) |

### `report_page` (table, 6,743 rows)

Report pages in every language in which they are published (Armenian always; Russian and English translations exist for about 1,770 reports of 2013-2021 and of June-November 2025 on the old site and for the summaries of 6-20 July 2026 on the new site), with the full plain text.

| column | type | description |
|---|---|---|
| `report_id` | INTEGER | Report (report) |
| `lang` | VARCHAR | Language of the page: hy, ru, en |
| `url` | VARCHAR | Address of the page on old.police.am or police.mia.gov.am |
| `title` | VARCHAR | Title of the page |
| `published_at` | TIMESTAMP | Publication time shown in the list of the section or of the news (local time of Yerevan) |
| `list_page` | INTEGER | Page of the report list of the old site (100 reports per page, newest first) where the report was found; NULL for the new site |
| `text` | VARCHAR | Plain text of the report body, one paragraph per line |
| `n_chars` | INTEGER | Length of the text, characters |
| `bytes` | INTEGER | Size of the downloaded HTML page (old site) or JSON of the article (new site) |
| `sha256` | VARCHAR | Hash of the downloaded HTML page or JSON |
| `fetched_at` | TIMESTAMP | When the page was downloaded (UTC) |

### `report_sentence` (table, 27,388 rows)

Sentences of the Armenian text of every report, with the section they were assigned to; every observation refers to its sentence.

| column | type | description |
|---|---|---|
| `report_id` | INTEGER | Report (report) |
| `sentence_no` | INTEGER | Position of the sentence in the text, from 1 |
| `section` | VARCHAR | crime (crimes of the period), crime_prev (crimes committed earlier), total, persons, weapons, rta (road traffic accidents), intro, notice, narrative, other |
| `text` | VARCHAR | Sentence text (Armenian, Unicode NFC) |
| `n_numbers` | INTEGER | Count numbers found in the sentence |
| `n_parsed` | INTEGER | Count numbers turned into observations |

## Dimensions

### `dim_crime_alias` (table, 2,028 rows)

Every distinct wording of a crime type found in the reports (normalised Armenian phrase, genitive case as in the text) and the type it was mapped to.

| column | type | description |
|---|---|---|
| `alias_hy` | VARCHAR | Normalised wording: lower case, punctuation removed, commas kept |
| `crime_code` | VARCHAR | Crime type (dim_crime_type) |
| `match_kind` | VARCHAR | pattern: matched a regular expression of the dictionary (exact wording); keyword: not in the dictionary, classified by a keyword into a broad *_other type (review candidates) |
| `pattern` | VARCHAR | Regular expression of the reference dictionary that matched the phrase (NULL for keyword matches) |
| `n_used` | INTEGER | Number of observations with this wording |
| `first_date` | DATE | End of the period of the first report with this wording |
| `last_date` | DATE | End of the period of the last report with this wording |

### `dim_crime_group` (table, 19 rows)

Broad groups of crime types (against the person, property, drugs, weapons, ...).

| column | type | description |
|---|---|---|
| `group_code` | VARCHAR | Group code |
| `sort_order` | INTEGER | Display order |
| `name_hy` | VARCHAR | Name in Armenian |
| `name_en` | VARCHAR | Name in English |
| `name_ru` | VARCHAR | Name in Russian |

### `dim_crime_type` (table, 160 rows)

Crime (and incident) types named in the reports, with names in Armenian, English and Russian. Wording in the reports changed over time (e.g. "theft" until 2017, then "theft of personal property", "residential theft", ...); parent_code links a detailed type to the broader type, so long series can be built for the broader one (see v_crime_series).

| column | type | description |
|---|---|---|
| `crime_code` | VARCHAR | Stable English identifier of the type |
| `parent_code` | VARCHAR | Broader type that includes this one (NULL for top-level types) |
| `group_code` | VARCHAR | Group (dim_crime_group) |
| `sort_order` | INTEGER | Display order (and order of the patterns in the dictionary) |
| `name_hy` | VARCHAR | Name in Armenian (nominative), as in the Criminal Code / reports |
| `name_en` | VARCHAR | Name in English (following the official English versions of the reports where they exist) |
| `name_ru` | VARCHAR | Name in Russian (following the official Russian versions of the reports where they exist) |
| `description_hy` | VARCHAR | Description in Armenian: group and the narrower types it includes |
| `description_en` | VARCHAR | Description in English: group and the narrower types it includes |
| `description_ru` | VARCHAR | Description in Russian: group and the narrower types it includes |

### `dim_indicator` (table, 259 rows)

Indicators = everything that has a value in fact_observation: crime type x measure, totals, persons, road traffic accidents. Names and descriptions in three languages; coverage columns are filled by the build.

| column | type | description |
|---|---|---|
| `indicator_code` | VARCHAR | <group>.<crime_code or item>.<measure>, e.g. crime.fraud.solved, rta.accidents.count |
| `indicator_group` | VARCHAR | crime \| total \| persons \| weapons \| rta |
| `crime_code` | VARCHAR | Crime type for crime indicators (dim_crime_type), NULL otherwise |
| `measure` | VARCHAR | Measure (dim_measure) |
| `unit` | VARCHAR | cases \| persons \| accidents |
| `sort_order` | INTEGER | Display order |
| `name_hy` | VARCHAR | Name in Armenian |
| `name_en` | VARCHAR | Name in English |
| `name_ru` | VARCHAR | Name in Russian |
| `description_hy` | VARCHAR | Description in Armenian |
| `description_en` | VARCHAR | Description in English |
| `description_ru` | VARCHAR | Description in Russian |
| `first_date` | DATE | period_end of the first report with a value |
| `last_date` | DATE | period_end of the last report with a value |
| `n_reports` | INTEGER | Number of reports with a value |

### `dim_measure` (table, 4 rows)

What a number counts: registered crimes, solved (detected) crimes of the period, solved crimes committed earlier, persons, accidents.

| column | type | description |
|---|---|---|
| `measure` | VARCHAR | Code: registered \| solved \| solved_prev \| count |
| `name_hy` | VARCHAR | Name in Armenian |
| `name_en` | VARCHAR | Name in English |
| `name_ru` | VARCHAR | Name in Russian |
| `description_hy` | VARCHAR | Description in Armenian |
| `description_en` | VARCHAR | Description in English |
| `description_ru` | VARCHAR | Description in Russian |

## Facts

### `fact_observation` (table, 75,793 rows)

Indicator values extracted from the Armenian report texts: one row per number of a statistical sentence (a number shared by several crime types, "1 case each", gives one row per type). The period columns are copied from report for convenience. Sum value by (report_id, indicator_code) for the report value (v_report_indicator).

| column | type | description |
|---|---|---|
| `report_id` | INTEGER | Report (report) |
| `sentence_no` | INTEGER | Sentence of the report the value comes from (report_sentence) |
| `item_no` | INTEGER | Position of the value in the sentence |
| `indicator_code` | VARCHAR | Indicator (dim_indicator): <group>.<crime type or item>.<measure> |
| `indicator_group` | VARCHAR | crime \| total \| persons \| rta |
| `crime_code` | VARCHAR | Crime type (dim_crime_type) for the crime group, NULL otherwise |
| `measure` | VARCHAR | Measure (dim_measure) |
| `value` | INTEGER | Count as stated in the report |
| `period_start` | DATE | Copy of report.period_start |
| `period_end` | DATE | Copy of report.period_end |
| `period_days` | INTEGER | Copy of report.period_days |
| `distributive` | BOOLEAN | TRUE if the number applied to several types at once ("X and Y, 1 case each", Armenian -ական) |
| `is_implicit` | BOOLEAN | TRUE if the type was listed without a number ("solved were also X, Y and other cases", 2025-2026): value = 1 is a lower bound, the true count is at least 1 |
| `match_kind` | VARCHAR | For crime types: pattern (exact dictionary wording) or keyword (broad type assigned by a keyword); NULL for other groups |
| `phrase_hy` | VARCHAR | Wording of the item in the text (normalised), see dim_crime_alias |

## Staging

### `stg_unparsed` (table, 858 rows)

Numbers in statistical sentences that were not turned into observations (unknown wording, ambiguous construction), for review and for extending the dictionary in src/police_reports/reference.py.

| column | type | description |
|---|---|---|
| `report_id` | INTEGER | Report (report) |
| `sentence_no` | INTEGER | Sentence (report_sentence) |
| `section` | VARCHAR | Section of the sentence (report_sentence.section) |
| `number` | VARCHAR | The number that was not used (NULL for a list without numbers) |
| `fragment` | VARCHAR | Text before the number (since the previous number) |
| `reason` | VARCHAR | unknown_phrase \| no_phrase \| ambiguous \| other |

## Data quality

### `qc_calendar` (table, 14 rows)

Per year: calendar days not covered by any daily summary and days covered by more than one (duplicate or overlapping periods).

| column | type | description |
|---|---|---|
| `year` | BIGINT |  |
| `n_days` | BIGINT |  |
| `days_without_report` | BIGINT |  |
| `days_with_overlap` | BIGINT |  |
| `gap_days` | DATE[] |  |
| `overlap_days` | DATE[] |  |

### `qc_extraction_by_year` (table, 14 rows)

Observations, keyword-classified items and unparsed numbers per year of publication.

| column | type | description |
|---|---|---|
| `year` | BIGINT |  |
| `n_reports` | BIGINT |  |
| `n_observations` | BIGINT |  |
| `n_keyword_matches` | BIGINT |  |
| `n_unparsed` | BIGINT |  |

### `qc_key_indicator_gaps` (table, 14 rows)

Per year: daily summaries without road traffic figures, without a total of solved crimes (stated only since 2018) and without wanted persons found.

| column | type | description |
|---|---|---|
| `year` | BIGINT |  |
| `n_reports` | BIGINT |  |
| `without_rta` | BIGINT |  |
| `without_total` | BIGINT |  |
| `without_wanted_found` | BIGINT |  |

### `qc_languages` (table, 14 rows)

Reports per year and how many of them have a Russian or English translation on the site.

| column | type | description |
|---|---|---|
| `year` | BIGINT |  |
| `n_reports` | BIGINT |  |
| `with_ru` | BIGINT |  |
| `with_en` | BIGINT |  |

### `qc_period_days` (table, 34 rows)

Daily summaries whose period (from the title or the text) differs from the number of days stated in the road traffic sentence ("in the past N days").

| column | type | description |
|---|---|---|
| `report_id` | INTEGER |  |
| `slug` | VARCHAR |  |
| `published_at` | TIMESTAMP |  |
| `period_start` | DATE |  |
| `period_end` | DATE |  |
| `period_days` | INTEGER |  |
| `period_source` | VARCHAR |  |
| `days_stated` | INTEGER |  |

### `qc_summary` (table, 13 rows)

Result of all data quality checks (OK / WARN / INFO).

| column | type | description |
|---|---|---|
| `check_name` | VARCHAR |  |
| `status` | VARCHAR |  |
| `n_issues` | BIGINT |  |
| `details` | VARCHAR |  |

### `qc_summary_without_observations` (table, 16 rows)

Daily summaries from which no value was extracted (video-only summaries of 2017-2018, marked ՏԵՍԱՆՅՈՒԹ, whose page has no text).

| column | type | description |
|---|---|---|
| `report_id` | INTEGER |  |
| `slug` | VARCHAR |  |
| `published_at` | TIMESTAMP |  |
| `template` | VARCHAR |  |
| `n_sentences` | INTEGER |  |
| `n_unparsed` | INTEGER |  |
| `title` | VARCHAR |  |

### `qc_total_vs_breakdown` (table, 2,011 rows)

Reports with a stated total of solved crimes (2018-) and the sum of the numbered breakdown by type. The breakdown is expected to equal the total minus earlier-committed crimes, or the total itself, depending on the year (see docs/en/data_quality.md); a breakdown larger than the total is an extraction or source error.

| column | type | description |
|---|---|---|
| `report_id` | INTEGER |  |
| `slug` | VARCHAR |  |
| `published_at` | TIMESTAMP |  |
| `template` | VARCHAR |  |
| `total_solved` | HUGEINT |  |
| `total_solved_prev` | HUGEINT |  |
| `crimes_solved_listed` | HUGEINT |  |
| `crimes_solved_prev_listed` | HUGEINT |  |
| `n_unparsed` | BIGINT |  |

### `qc_unparsed_top` (table, 733 rows)

Fragments that were not turned into observations, most frequent first: candidates for new wordings in src/police_reports/reference.py.

| column | type | description |
|---|---|---|
| `reason` | VARCHAR |  |
| `fragment` | VARCHAR |  |
| `n` | BIGINT |  |
| `first_seen` | DATE |  |
| `last_seen` | DATE |  |

## Views

### `v_annual_indicator` (view, 1,733 rows)

Annual sums of every indicator with the number of days covered by the daily summaries of the year.

| column | type | description |
|---|---|---|
| `year` | BIGINT |  |
| `indicator_code` | VARCHAR |  |
| `indicator_group` | VARCHAR |  |
| `crime_code` | VARCHAR |  |
| `measure` | VARCHAR |  |
| `value` | BIGINT |  |
| `n_reports` | BIGINT |  |
| `is_lower_bound` | BOOLEAN |  |
| `n_reports_in_year` | INTEGER |  |
| `days_covered` | INTEGER |  |
| `value_per_day` | DOUBLE |  |
| `name_hy` | VARCHAR |  |
| `name_en` | VARCHAR |  |
| `name_ru` | VARCHAR |  |

### `v_coverage_calendar` (view, 4,798 rows)

Every calendar day and the daily summaries with data whose period covers it: 0 = gap (no report), 2+ = overlapping periods.

| column | type | description |
|---|---|---|
| `day` | DATE |  |
| `n_reports` | BIGINT |  |
| `report_ids` | INTEGER[] |  |

### `v_coverage_month` (view, 157 rows)

Daily summaries with data per month (by the end of their period) and the number of days they cover (video-only summaries without text are not counted).

| column | type | description |
|---|---|---|
| `month` | DATE |  |
| `n_reports` | BIGINT |  |
| `days_covered` | INTEGER |  |
| `days_in_month` | INTEGER |  |

### `v_crime_series` (view, 56,734 rows)

Crime values rolled up to the broader type (parent_code): e.g. theft = theft + theft of personal property + residential theft + theft of state property + car theft. Use it for long series across changes of wording.

| column | type | description |
|---|---|---|
| `report_id` | INTEGER |  |
| `period_start` | DATE |  |
| `period_end` | DATE |  |
| `period_days` | INTEGER |  |
| `series_code` | VARCHAR |  |
| `measure` | VARCHAR |  |
| `value` | INTEGER |  |
| `is_lower_bound` | BOOLEAN |  |
| `crime_codes` | VARCHAR[] |  |

### `v_crime_series_monthly` (view, 9,655 rows)

Monthly sums of the rolled-up crime series (v_crime_series) with days covered and value per covered day.

| column | type | description |
|---|---|---|
| `month` | DATE |  |
| `series_code` | VARCHAR |  |
| `measure` | VARCHAR |  |
| `value` | BIGINT |  |
| `n_reports` | BIGINT |  |
| `is_lower_bound` | BOOLEAN |  |
| `days_covered` | INTEGER |  |
| `value_per_day` | DOUBLE |  |
| `name_hy` | VARCHAR |  |
| `name_en` | VARCHAR |  |
| `name_ru` | VARCHAR |  |

### `v_daily_summary` (view, 3,164 rows)

One row per daily summary with its key indicators. rta_killed is 0 when the road traffic sentence names no deaths. crimes_solved_listed is the sum of the numbered breakdown (without types listed without a number).

| column | type | description |
|---|---|---|
| `report_id` | INTEGER |  |
| `slug` | VARCHAR |  |
| `published_at` | TIMESTAMP |  |
| `template` | VARCHAR |  |
| `period_start` | DATE |  |
| `period_end` | DATE |  |
| `period_days` | INTEGER |  |
| `period_source` | VARCHAR |  |
| `total_solved` | HUGEINT |  |
| `total_solved_prev` | HUGEINT |  |
| `crimes_registered` | HUGEINT |  |
| `crimes_solved_listed` | HUGEINT |  |
| `rta_accidents` | HUGEINT |  |
| `rta_killed` | HUGEINT |  |
| `rta_injured` | HUGEINT |  |
| `wanted_found` | HUGEINT |  |
| `wanted_surrendered` | HUGEINT |  |
| `missing_found` | HUGEINT |  |
| `has_ru` | BOOLEAN |  |
| `has_en` | BOOLEAN |  |
| `n_observations` | INTEGER |  |
| `n_unparsed` | INTEGER |  |

### `v_monthly_indicator` (view, 11,183 rows)

Monthly sums of every indicator (reports grouped by the month of period_end), the number of reports that mention it, the days covered by all daily summaries of the month and the value per covered day.

| column | type | description |
|---|---|---|
| `month` | DATE |  |
| `indicator_code` | VARCHAR |  |
| `indicator_group` | VARCHAR |  |
| `crime_code` | VARCHAR |  |
| `measure` | VARCHAR |  |
| `value` | BIGINT |  |
| `n_reports` | BIGINT |  |
| `is_lower_bound` | BOOLEAN |  |
| `n_reports_in_month` | BIGINT |  |
| `days_covered` | INTEGER |  |
| `value_per_day` | DOUBLE |  |
| `name_hy` | VARCHAR |  |
| `name_en` | VARCHAR |  |
| `name_ru` | VARCHAR |  |

### `v_observation` (view, 75,793 rows)

Every observation with its report, period, indicator and crime type names in three languages and the source sentence.

| column | type | description |
|---|---|---|
| `report_id` | INTEGER |  |
| `slug` | VARCHAR |  |
| `published_at` | TIMESTAMP |  |
| `template` | VARCHAR |  |
| `period_start` | DATE |  |
| `period_end` | DATE |  |
| `period_days` | INTEGER |  |
| `sentence_no` | INTEGER |  |
| `item_no` | INTEGER |  |
| `indicator_code` | VARCHAR |  |
| `indicator_group` | VARCHAR |  |
| `crime_code` | VARCHAR |  |
| `parent_code` | VARCHAR |  |
| `group_code` | VARCHAR |  |
| `measure` | VARCHAR |  |
| `value` | INTEGER |  |
| `distributive` | BOOLEAN |  |
| `is_implicit` | BOOLEAN |  |
| `match_kind` | VARCHAR |  |
| `indicator_hy` | VARCHAR |  |
| `indicator_en` | VARCHAR |  |
| `indicator_ru` | VARCHAR |  |
| `crime_hy` | VARCHAR |  |
| `crime_en` | VARCHAR |  |
| `crime_ru` | VARCHAR |  |
| `phrase_hy` | VARCHAR |  |
| `sentence_hy` | VARCHAR |  |

### `v_report_indicator` (view, 74,933 rows)

Value of every indicator in every report (the same type can be mentioned in several sentences of a report: values are summed). is_lower_bound: at least one item was listed without a number (counted as 1).

| column | type | description |
|---|---|---|
| `report_id` | INTEGER |  |
| `published_at` | TIMESTAMP |  |
| `template` | VARCHAR |  |
| `period_start` | DATE |  |
| `period_end` | DATE |  |
| `period_days` | INTEGER |  |
| `indicator_code` | VARCHAR |  |
| `indicator_group` | VARCHAR |  |
| `crime_code` | VARCHAR |  |
| `measure` | VARCHAR |  |
| `value` | INTEGER |  |
| `is_lower_bound` | BOOLEAN |  |
| `n_items` | BIGINT |  |

### `v_report_languages` (view, 3,175 rows)

Titles and links of every report in Armenian, Russian and English (translations exist only for part of the reports).

| column | type | description |
|---|---|---|
| `report_id` | INTEGER |  |
| `slug` | VARCHAR |  |
| `published_at` | TIMESTAMP |  |
| `report_type` | VARCHAR |  |
| `title_hy` | VARCHAR |  |
| `title_ru` | VARCHAR |  |
| `title_en` | VARCHAR |  |
| `url_hy` | VARCHAR |  |
| `url_ru` | VARCHAR |  |
| `url_en` | VARCHAR |  |
