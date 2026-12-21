-- DuckDB schema of the database of the daily operational summaries of the Police of Armenia
-- (old.police.am, section "News -> Operational summaries -> Statistical data", 2013 - April 2026;
-- police.mia.gov.am, news section, February 2026 -).
-- Table prefixes:
--   meta_    provenance and build information
--   report*  the reports themselves: one row per report, its pages in every language, its sentences,
--            its second publications (copies)
--   dim_     reference dimensions, multilingual (hy / en / ru)
--   fact_    indicator values extracted from the report texts
--   stg_     extraction leftovers (numbers that were not turned into observations)
--   qc_      data quality checks (created by the build from sql/qc.sql)
-- Views (v_*) are in sql/views.sql.
-- Comments on every table and column are stored in the database catalog
-- (duckdb_tables() / duckdb_columns()) and rendered into docs/data_dictionary.md.

------------------------------------------------------------------------------
-- metadata / provenance
------------------------------------------------------------------------------
CREATE TABLE meta_language (
    lang        VARCHAR PRIMARY KEY,
    site_code   VARCHAR NOT NULL,
    name_en     VARCHAR,
    name_native VARCHAR
);
COMMENT ON TABLE meta_language IS 'Languages of the source sites and of the reference tables. lang is ISO 639-1; site_code is the URL segment used by old.police.am (Armenian = am).';

CREATE TABLE meta_build (
    key   VARCHAR PRIMARY KEY,
    value VARCHAR
);
COMMENT ON TABLE meta_build IS 'Build information: source URLs of both sites, build time, package version, counts.';

------------------------------------------------------------------------------
-- reports
------------------------------------------------------------------------------
CREATE TABLE report (
    report_id      INTEGER PRIMARY KEY,
    source         VARCHAR NOT NULL,
    slug           VARCHAR NOT NULL,
    published_at   TIMESTAMP NOT NULL,
    report_type    VARCHAR NOT NULL,
    template       VARCHAR,
    period_start   DATE,
    period_end     DATE,
    period_days    INTEGER,
    period_source  VARCHAR,
    days_stated    INTEGER,
    has_ru         BOOLEAN,
    has_en         BOOLEAN,
    n_sentences    INTEGER,
    n_observations INTEGER,
    n_unparsed     INTEGER,
    UNIQUE (source, slug)
);
COMMENT ON TABLE report IS 'One row per report (the Armenian text is the master text): every item of the section "Statistical data" of the old site and every daily summary of the news section of the new site. A summary published on both sites, or twice on the new one, is one row; its other publications are in report_copy. Daily summaries ("Operational situation in the republic") cover the period from period_start to period_end (a working day: 1 day; a Monday report: Friday to Monday, 3 days).';
COMMENT ON COLUMN report.report_id IS 'Sequential id in the order of publication (1 = oldest); assigned anew by every build';
COMMENT ON COLUMN report.source IS 'Site the report was taken from: old.police.am (June 2013 - April 2026) | police.mia.gov.am (the new site, February 2026 -; only the summaries that the old site does not have)';
COMMENT ON COLUMN report.slug IS 'Identifier of the report in the address of its Armenian page: old.police.am/news/view/<slug>.html (the same in every language) or police.mia.gov.am/articles/<type>/<slug> (translations have their own slugs, see report_page.url). Unique within a source';
COMMENT ON COLUMN report.published_at IS 'Publication time on the site, local time of Yerevan (UTC+4); the new site gives UTC, converted here';
COMMENT ON COLUMN report.report_type IS 'daily_summary (operational situation in the republic, statistical) | other (incident descriptions, videos)';
COMMENT ON COLUMN report.template IS 'Text template of the daily summary, see docs/en/methodology.md: t2013 (2013-2018: registered and solved by crime type), t2018 (2018-2025: total solved, of which committed earlier, + breakdown "in particular"), t2025 (2025-: bullet lists "N cases: X, Y"; unnumbered lists), NULL for other items';
COMMENT ON COLUMN report.period_start IS 'First day of the reporting period (the period runs from the morning of period_start to the morning of period_end)';
COMMENT ON COLUMN report.period_end IS 'Last day of the reporting period (usually the publication date)';
COMMENT ON COLUMN report.period_days IS 'period_end - period_start, days (1 for an ordinary day)';
COMMENT ON COLUMN report.period_source IS 'Where the period was taken from: title | text | inferred (no dates in the report: the day before publication, Friday to Monday for a Monday report)';
COMMENT ON COLUMN report.days_stated IS 'Number of days stated in the road traffic sentence ("in the past N days"), NULL if absent; compared with period_days in qc_period_days';
COMMENT ON COLUMN report.has_ru IS 'A Russian translation of the report is published on the site';
COMMENT ON COLUMN report.has_en IS 'An English translation of the report is published on the site';
COMMENT ON COLUMN report.n_observations IS 'Rows of fact_observation extracted from the report';
COMMENT ON COLUMN report.n_unparsed IS 'Numbers of the statistical sentences that were not turned into observations (rows of stg_unparsed)';

CREATE TABLE report_page (
    report_id    INTEGER NOT NULL,
    lang         VARCHAR NOT NULL,
    url          VARCHAR NOT NULL,
    title        VARCHAR,
    published_at TIMESTAMP,
    list_page    INTEGER,
    text         VARCHAR,
    n_chars      INTEGER,
    bytes        INTEGER,
    sha256       VARCHAR,
    fetched_at   TIMESTAMP,
    PRIMARY KEY (report_id, lang)
);
COMMENT ON TABLE report_page IS 'Report pages in every language in which they are published (Armenian always; Russian and English translations exist for about 1,770 reports of 2013-2021 and of June-November 2025 on the old site and for the summaries of 6-20 July 2026 on the new site), with the full plain text.';
COMMENT ON COLUMN report_page.list_page IS 'Page of the report list of the old site (100 reports per page, newest first) where the report was found; NULL for the new site';
COMMENT ON COLUMN report_page.text IS 'Plain text of the report body, one paragraph per line';
COMMENT ON COLUMN report_page.bytes IS 'Size of the downloaded HTML page (old site) or JSON of the article (new site)';
COMMENT ON COLUMN report_page.sha256 IS 'Hash of the downloaded HTML page or JSON';

CREATE TABLE report_copy (
    report_id      INTEGER NOT NULL,
    source         VARCHAR NOT NULL,
    slug           VARCHAR NOT NULL,
    content_type   VARCHAR,
    url            VARCHAR PRIMARY KEY,
    title          VARCHAR,
    published_at   TIMESTAMP,
    same_values    BOOLEAN,
    n_observations INTEGER,
    text           VARCHAR,
    n_chars        INTEGER,
    bytes          INTEGER,
    sha256         VARCHAR,
    fetched_at     TIMESTAMP
);
COMMENT ON TABLE report_copy IS 'Second publications of a report, which are not loaded as reports (their values would be counted twice): the summaries of February-April 2026 that the new site repeats after the old one, and summaries published twice on the new site (the item of the news section, and of two such items the later one, is the report). A copy is matched to its report by the reporting period.';
COMMENT ON COLUMN report_copy.report_id IS 'Report with the same reporting period (report)';
COMMENT ON COLUMN report_copy.source IS 'Site of the copy: police.mia.gov.am';
COMMENT ON COLUMN report_copy.slug IS 'Slug of the Armenian article of the copy';
COMMENT ON COLUMN report_copy.content_type IS 'Content type of the article on the new site: news; a few summaries are misfiled by the editors (heroes) and are found only by the site search';
COMMENT ON COLUMN report_copy.url IS 'Address of the copy';
COMMENT ON COLUMN report_copy.title IS 'Title of the copy';
COMMENT ON COLUMN report_copy.published_at IS 'Publication time of the copy, local time of Yerevan';
COMMENT ON COLUMN report_copy.same_values IS 'TRUE if the text of the copy gives exactly the same indicator values as the report; FALSE: the texts differ (a correction or a typo in one of them), compare text with report_page.text';
COMMENT ON COLUMN report_copy.n_observations IS 'Values that would be extracted from the copy';
COMMENT ON COLUMN report_copy.text IS 'Plain text of the copy, one paragraph per line';
COMMENT ON COLUMN report_copy.n_chars IS 'Length of the text, characters';
COMMENT ON COLUMN report_copy.bytes IS 'Size of the downloaded JSON of the article';
COMMENT ON COLUMN report_copy.sha256 IS 'Hash of the downloaded JSON';
COMMENT ON COLUMN report_copy.fetched_at IS 'When the copy was downloaded (UTC)';

CREATE TABLE report_sentence (
    report_id   INTEGER NOT NULL,
    sentence_no INTEGER NOT NULL,
    section     VARCHAR,
    text        VARCHAR,
    n_numbers   INTEGER,
    n_parsed    INTEGER,
    PRIMARY KEY (report_id, sentence_no)
);
COMMENT ON TABLE report_sentence IS 'Sentences of the Armenian text of every report, with the section they were assigned to; every observation refers to its sentence.';
COMMENT ON COLUMN report_sentence.section IS 'crime (crimes of the period), crime_prev (crimes committed earlier), total, persons, weapons, rta (road traffic accidents), intro, notice, narrative, other';
COMMENT ON COLUMN report_sentence.n_numbers IS 'Count numbers found in the sentence';
COMMENT ON COLUMN report_sentence.n_parsed IS 'Count numbers turned into observations';

------------------------------------------------------------------------------
-- dimensions
------------------------------------------------------------------------------
CREATE TABLE dim_measure (
    measure        VARCHAR PRIMARY KEY,
    name_hy        VARCHAR,
    name_en        VARCHAR,
    name_ru        VARCHAR,
    description_hy VARCHAR,
    description_en VARCHAR,
    description_ru VARCHAR
);
COMMENT ON TABLE dim_measure IS 'What a number counts: registered crimes, solved (detected) crimes of the period, solved crimes committed earlier, persons, accidents.';

CREATE TABLE dim_crime_group (
    group_code VARCHAR PRIMARY KEY,
    sort_order INTEGER,
    name_hy    VARCHAR,
    name_en    VARCHAR,
    name_ru    VARCHAR
);
COMMENT ON TABLE dim_crime_group IS 'Broad groups of crime types (against the person, property, drugs, weapons, ...).';

CREATE TABLE dim_crime_type (
    crime_code     VARCHAR PRIMARY KEY,
    parent_code    VARCHAR,
    group_code     VARCHAR,
    sort_order     INTEGER,
    name_hy        VARCHAR,
    name_en        VARCHAR,
    name_ru        VARCHAR,
    description_hy VARCHAR,
    description_en VARCHAR,
    description_ru VARCHAR
);
COMMENT ON TABLE dim_crime_type IS 'Crime (and incident) types named in the reports, with names in Armenian, English and Russian. Wording in the reports changed over time (e.g. "theft" until 2017, then "theft of personal property", "residential theft", ...); parent_code links a detailed type to the broader type, so long series can be built for the broader one (see v_crime_series).';
COMMENT ON COLUMN dim_crime_type.crime_code IS 'Stable English identifier of the type';
COMMENT ON COLUMN dim_crime_type.parent_code IS 'Broader type that includes this one (NULL for top-level types)';
COMMENT ON COLUMN dim_crime_type.name_hy IS 'Name in Armenian (nominative), as in the Criminal Code / reports';

CREATE TABLE dim_crime_alias (
    alias_hy   VARCHAR NOT NULL,
    crime_code VARCHAR NOT NULL,
    match_kind VARCHAR NOT NULL,
    pattern    VARCHAR,
    n_used     INTEGER,
    first_date DATE,
    last_date  DATE,
    PRIMARY KEY (alias_hy, crime_code)
);
COMMENT ON TABLE dim_crime_alias IS 'Every distinct wording of a crime type found in the reports (normalised Armenian phrase, genitive case as in the text) and the type it was mapped to.';
COMMENT ON COLUMN dim_crime_alias.alias_hy IS 'Normalised wording: lower case, punctuation removed, commas kept';
COMMENT ON COLUMN dim_crime_alias.crime_code IS 'Crime type (dim_crime_type)';
COMMENT ON COLUMN dim_crime_alias.match_kind IS 'pattern: matched a regular expression of the dictionary (exact wording); keyword: not in the dictionary, classified by a keyword into a broad *_other type (review candidates)';
COMMENT ON COLUMN dim_crime_alias.pattern IS 'Regular expression of the reference dictionary that matched the phrase (NULL for keyword matches)';
COMMENT ON COLUMN dim_crime_alias.n_used IS 'Number of observations with this wording';
COMMENT ON COLUMN dim_crime_alias.first_date IS 'End of the period of the first report with this wording';
COMMENT ON COLUMN dim_crime_alias.last_date IS 'End of the period of the last report with this wording';

CREATE TABLE dim_indicator (
    indicator_code  VARCHAR PRIMARY KEY,
    indicator_group VARCHAR NOT NULL,
    crime_code      VARCHAR,
    measure         VARCHAR NOT NULL,
    unit            VARCHAR,
    sort_order      INTEGER,
    name_hy         VARCHAR,
    name_en         VARCHAR,
    name_ru         VARCHAR,
    description_hy  VARCHAR,
    description_en  VARCHAR,
    description_ru  VARCHAR,
    first_date      DATE,
    last_date       DATE,
    n_reports       INTEGER
);
COMMENT ON TABLE dim_indicator IS 'Indicators = everything that has a value in fact_observation: crime type x measure, totals, persons, road traffic accidents. Names and descriptions in three languages; coverage columns are filled by the build.';
COMMENT ON COLUMN dim_indicator.indicator_code IS '<group>.<crime_code or item>.<measure>, e.g. crime.fraud.solved, rta.accidents.count';
COMMENT ON COLUMN dim_indicator.indicator_group IS 'crime | total | persons | weapons | rta';
COMMENT ON COLUMN dim_indicator.unit IS 'cases | persons | accidents';
COMMENT ON COLUMN dim_indicator.first_date IS 'period_end of the first report with a value';
COMMENT ON COLUMN dim_indicator.last_date IS 'period_end of the last report with a value';
COMMENT ON COLUMN dim_indicator.n_reports IS 'Number of reports with a value';

------------------------------------------------------------------------------
-- facts
------------------------------------------------------------------------------
CREATE TABLE fact_observation (
    report_id      INTEGER NOT NULL,
    sentence_no    INTEGER NOT NULL,
    item_no        INTEGER NOT NULL,
    indicator_code VARCHAR NOT NULL,
    indicator_group VARCHAR NOT NULL,
    crime_code     VARCHAR,
    measure        VARCHAR NOT NULL,
    value          INTEGER NOT NULL,
    period_start   DATE,
    period_end     DATE,
    period_days    INTEGER,
    distributive   BOOLEAN,
    is_implicit    BOOLEAN,
    match_kind     VARCHAR,
    phrase_hy      VARCHAR,
    PRIMARY KEY (report_id, sentence_no, item_no)
);
COMMENT ON TABLE fact_observation IS 'Indicator values extracted from the Armenian report texts: one row per number of a statistical sentence (a number shared by several crime types, "1 case each", gives one row per type). The period columns are copied from report for convenience. Sum value by (report_id, indicator_code) for the report value (v_report_indicator).';
COMMENT ON COLUMN fact_observation.item_no IS 'Position of the value in the sentence';
COMMENT ON COLUMN fact_observation.value IS 'Count as stated in the report';
COMMENT ON COLUMN fact_observation.distributive IS 'TRUE if the number applied to several types at once ("X and Y, 1 case each", Armenian -ական)';
COMMENT ON COLUMN fact_observation.is_implicit IS 'TRUE if the type was listed without a number ("solved were also X, Y and other cases", 2025-2026): value = 1 is a lower bound, the true count is at least 1';
COMMENT ON COLUMN fact_observation.match_kind IS 'For crime types: pattern (exact dictionary wording) or keyword (broad type assigned by a keyword); NULL for other groups';
COMMENT ON COLUMN fact_observation.phrase_hy IS 'Wording of the item in the text (normalised), see dim_crime_alias';

CREATE TABLE stg_unparsed (
    report_id   INTEGER NOT NULL,
    sentence_no INTEGER NOT NULL,
    section     VARCHAR,
    number      VARCHAR,
    fragment    VARCHAR,
    reason      VARCHAR
);
COMMENT ON TABLE stg_unparsed IS 'Numbers in statistical sentences that were not turned into observations (unknown wording, ambiguous construction), for review and for extending the dictionary in src/police_reports/reference.py.';
COMMENT ON COLUMN stg_unparsed.fragment IS 'Text before the number (since the previous number)';
COMMENT ON COLUMN stg_unparsed.reason IS 'unknown_phrase | no_phrase | ambiguous | other';

------------------------------------------------------------------------------
-- column comments (remaining)
------------------------------------------------------------------------------
COMMENT ON COLUMN meta_language.lang IS 'ISO 639-1 language code: hy, ru, en';
COMMENT ON COLUMN meta_language.site_code IS 'Language segment of the URLs of old.police.am (am, ru, en)';
COMMENT ON COLUMN meta_language.name_en IS 'Language name in English';
COMMENT ON COLUMN meta_language.name_native IS 'Language name in the language itself';
COMMENT ON COLUMN meta_build.key IS 'Property name';
COMMENT ON COLUMN meta_build.value IS 'Property value';
COMMENT ON COLUMN report.n_sentences IS 'Sentences of the Armenian text (report_sentence)';
COMMENT ON COLUMN report_page.report_id IS 'Report (report)';
COMMENT ON COLUMN report_page.lang IS 'Language of the page: hy, ru, en';
COMMENT ON COLUMN report_page.url IS 'Address of the page on old.police.am or police.mia.gov.am';
COMMENT ON COLUMN report_page.title IS 'Title of the page';
COMMENT ON COLUMN report_page.published_at IS 'Publication time shown in the list of the section or of the news (local time of Yerevan)';
COMMENT ON COLUMN report_page.n_chars IS 'Length of the text, characters';
COMMENT ON COLUMN report_page.fetched_at IS 'When the page was downloaded (UTC)';
COMMENT ON COLUMN report_sentence.report_id IS 'Report (report)';
COMMENT ON COLUMN report_sentence.sentence_no IS 'Position of the sentence in the text, from 1';
COMMENT ON COLUMN report_sentence.text IS 'Sentence text (Armenian, Unicode NFC)';
COMMENT ON COLUMN dim_measure.measure IS 'Code: registered | solved | solved_prev | count';
COMMENT ON COLUMN dim_measure.name_hy IS 'Name in Armenian';
COMMENT ON COLUMN dim_measure.name_en IS 'Name in English';
COMMENT ON COLUMN dim_measure.name_ru IS 'Name in Russian';
COMMENT ON COLUMN dim_measure.description_hy IS 'Description in Armenian';
COMMENT ON COLUMN dim_measure.description_en IS 'Description in English';
COMMENT ON COLUMN dim_measure.description_ru IS 'Description in Russian';
COMMENT ON COLUMN dim_crime_group.group_code IS 'Group code';
COMMENT ON COLUMN dim_crime_group.sort_order IS 'Display order';
COMMENT ON COLUMN dim_crime_group.name_hy IS 'Name in Armenian';
COMMENT ON COLUMN dim_crime_group.name_en IS 'Name in English';
COMMENT ON COLUMN dim_crime_group.name_ru IS 'Name in Russian';
COMMENT ON COLUMN dim_crime_type.group_code IS 'Group (dim_crime_group)';
COMMENT ON COLUMN dim_crime_type.sort_order IS 'Display order (and order of the patterns in the dictionary)';
COMMENT ON COLUMN dim_crime_type.name_en IS 'Name in English (following the official English versions of the reports where they exist)';
COMMENT ON COLUMN dim_crime_type.name_ru IS 'Name in Russian (following the official Russian versions of the reports where they exist)';
COMMENT ON COLUMN dim_crime_type.description_hy IS 'Description in Armenian: group and the narrower types it includes';
COMMENT ON COLUMN dim_crime_type.description_en IS 'Description in English: group and the narrower types it includes';
COMMENT ON COLUMN dim_crime_type.description_ru IS 'Description in Russian: group and the narrower types it includes';
COMMENT ON COLUMN dim_indicator.crime_code IS 'Crime type for crime indicators (dim_crime_type), NULL otherwise';
COMMENT ON COLUMN dim_indicator.measure IS 'Measure (dim_measure)';
COMMENT ON COLUMN dim_indicator.sort_order IS 'Display order';
COMMENT ON COLUMN dim_indicator.name_hy IS 'Name in Armenian';
COMMENT ON COLUMN dim_indicator.name_en IS 'Name in English';
COMMENT ON COLUMN dim_indicator.name_ru IS 'Name in Russian';
COMMENT ON COLUMN dim_indicator.description_hy IS 'Description in Armenian';
COMMENT ON COLUMN dim_indicator.description_en IS 'Description in English';
COMMENT ON COLUMN dim_indicator.description_ru IS 'Description in Russian';
COMMENT ON COLUMN fact_observation.report_id IS 'Report (report)';
COMMENT ON COLUMN fact_observation.sentence_no IS 'Sentence of the report the value comes from (report_sentence)';
COMMENT ON COLUMN fact_observation.indicator_code IS 'Indicator (dim_indicator): <group>.<crime type or item>.<measure>';
COMMENT ON COLUMN fact_observation.indicator_group IS 'crime | total | persons | rta';
COMMENT ON COLUMN fact_observation.crime_code IS 'Crime type (dim_crime_type) for the crime group, NULL otherwise';
COMMENT ON COLUMN fact_observation.measure IS 'Measure (dim_measure)';
COMMENT ON COLUMN fact_observation.period_start IS 'Copy of report.period_start';
COMMENT ON COLUMN fact_observation.period_end IS 'Copy of report.period_end';
COMMENT ON COLUMN fact_observation.period_days IS 'Copy of report.period_days';
COMMENT ON COLUMN stg_unparsed.report_id IS 'Report (report)';
COMMENT ON COLUMN stg_unparsed.sentence_no IS 'Sentence (report_sentence)';
COMMENT ON COLUMN stg_unparsed.section IS 'Section of the sentence (report_sentence.section)';
COMMENT ON COLUMN stg_unparsed.number IS 'The number that was not used (NULL for a list without numbers)';
