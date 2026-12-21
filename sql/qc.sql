-- Data quality checks, materialised as qc_* tables by the build.
-- Every check adds a row to qc_summary (check, status, number of issues, details).
-- OK: as expected; WARN: needs review; INFO: a known property of the source, for information.

CREATE TABLE qc_summary (check_name VARCHAR, status VARCHAR, n_issues BIGINT, details VARCHAR);
COMMENT ON TABLE qc_summary IS 'Result of all data quality checks (OK / WARN / INFO).';

-- 1. Period of the report vs the number of days stated in the road traffic sentence
CREATE TABLE qc_period_days AS
SELECT report_id, slug, published_at, period_start, period_end, period_days, period_source, days_stated
FROM report
WHERE report_type = 'daily_summary' AND days_stated IS NOT NULL AND period_days IS DISTINCT FROM days_stated
ORDER BY published_at;
COMMENT ON TABLE qc_period_days IS 'Daily summaries whose period (from the title or the text) differs from the number of days stated in the road traffic sentence ("in the past N days").';
INSERT INTO qc_summary
SELECT 'period_vs_days_stated', CASE WHEN count(*) = 0 THEN 'OK' ELSE 'INFO' END, count(*),
       'reports whose period length differs from "in the past N days"; the period of the title is kept (see qc_period_days)'
FROM qc_period_days;

INSERT INTO qc_summary
SELECT 'period_inferred', CASE WHEN count(*) = 0 THEN 'OK' ELSE 'INFO' END, count(*),
       'daily summaries without dates in the title or text: period inferred from the publication date'
FROM report WHERE report_type = 'daily_summary' AND period_source = 'inferred';

-- 2. Calendar coverage: gaps and overlaps
CREATE TABLE qc_calendar AS
SELECT year(day) AS year, count(*) AS n_days,
       count(*) FILTER (WHERE n_reports = 0) AS days_without_report,
       count(*) FILTER (WHERE n_reports > 1) AS days_with_overlap,
       list(day ORDER BY day) FILTER (WHERE n_reports = 0) AS gap_days,
       list(day ORDER BY day) FILTER (WHERE n_reports > 1) AS overlap_days
FROM v_coverage_calendar GROUP BY ALL ORDER BY year;
COMMENT ON TABLE qc_calendar IS 'Per year: calendar days not covered by any daily summary and days covered by more than one (duplicate or overlapping periods).';
INSERT INTO qc_summary
SELECT 'calendar_gaps', CASE WHEN sum(days_without_report) = 0 THEN 'OK' ELSE 'INFO' END, sum(days_without_report),
       'days not covered by any daily summary (see qc_calendar)'
FROM qc_calendar;
INSERT INTO qc_summary
SELECT 'calendar_overlaps', CASE WHEN sum(days_with_overlap) = 0 THEN 'OK' ELSE 'WARN' END, sum(days_with_overlap),
       'days covered by more than one daily summary (see qc_calendar)'
FROM qc_calendar;

-- 3. Total solved vs the sum of the breakdown
CREATE TABLE qc_total_vs_breakdown AS
SELECT d.report_id, d.slug, d.published_at, d.template, d.total_solved, d.total_solved_prev,
       d.crimes_solved_listed,
       (SELECT sum(value) FROM fact_observation f WHERE f.report_id = d.report_id AND f.indicator_group = 'crime'
                                                    AND f.measure = 'solved_prev' AND NOT f.is_implicit) AS crimes_solved_prev_listed,
       (SELECT count(*) FROM stg_unparsed u WHERE u.report_id = d.report_id) AS n_unparsed
FROM v_daily_summary d
WHERE d.total_solved IS NOT NULL;
COMMENT ON TABLE qc_total_vs_breakdown IS 'Reports with a stated total of solved crimes (2018-) and the sum of the numbered breakdown by type. The breakdown is expected to equal the total minus earlier-committed crimes, or the total itself, depending on the year (see docs/en/data_quality.md); a breakdown larger than the total is an extraction or source error.';
INSERT INTO qc_summary
SELECT 'breakdown_exceeds_total', CASE WHEN count(*) FILTER (WHERE crimes_solved_listed > total_solved + 2) = 0 THEN 'OK' ELSE 'WARN' END,
       count(*), 'reports whose numbered breakdown exceeds the stated total (WARN if by more than 2; see qc_total_vs_breakdown)'
FROM qc_total_vs_breakdown
WHERE crimes_solved_listed > total_solved;
INSERT INTO qc_summary
SELECT 'breakdown_matches_total', 'INFO', count(*),
       'reports whose numbered breakdown equals the total or the total minus earlier-committed crimes, of '
       || (SELECT count(*) FROM qc_total_vs_breakdown) || ' with a total'
FROM qc_total_vs_breakdown
WHERE crimes_solved_listed = total_solved OR crimes_solved_listed = total_solved - coalesce(total_solved_prev, 0);

-- 4. Extraction completeness
CREATE TABLE qc_unparsed_top AS
SELECT reason, fragment, count(*) AS n, min(r.published_at)::DATE AS first_seen, max(r.published_at)::DATE AS last_seen
FROM stg_unparsed u JOIN report r USING (report_id)
GROUP BY ALL ORDER BY n DESC, fragment;
COMMENT ON TABLE qc_unparsed_top IS 'Fragments that were not turned into observations, most frequent first: candidates for new wordings in src/police_reports/reference.py.';

CREATE TABLE qc_extraction_by_year AS
SELECT year(r.published_at) AS year, count(DISTINCT r.report_id) AS n_reports,
       (SELECT count(*) FROM fact_observation f JOIN report x USING (report_id) WHERE year(x.published_at) = year(r.published_at)) AS n_observations,
       (SELECT count(*) FROM fact_observation f JOIN report x USING (report_id)
         WHERE year(x.published_at) = year(r.published_at) AND f.match_kind = 'keyword') AS n_keyword_matches,
       (SELECT count(*) FROM stg_unparsed u JOIN report x USING (report_id) WHERE year(x.published_at) = year(r.published_at)) AS n_unparsed
FROM report r WHERE r.report_type = 'daily_summary'
GROUP BY ALL ORDER BY year;
COMMENT ON TABLE qc_extraction_by_year IS 'Observations, keyword-classified items and unparsed numbers per year of publication.';

INSERT INTO qc_summary
SELECT 'unparsed_share', CASE WHEN sum(n_unparsed) * 100.0 / nullif(sum(n_observations) + sum(n_unparsed), 0) < 3 THEN 'OK' ELSE 'WARN' END,
       sum(n_unparsed),
       'unparsed numbers: ' || round(sum(n_unparsed) * 100.0 / nullif(sum(n_observations) + sum(n_unparsed), 0), 2)
       || '% of all extracted items (see qc_unparsed_top)'
FROM qc_extraction_by_year;
INSERT INTO qc_summary
SELECT 'keyword_matches', 'INFO', count(*),
       'crime items classified by keyword into a broad type (not an exact dictionary wording)'
FROM fact_observation WHERE match_kind = 'keyword';
INSERT INTO qc_summary
SELECT 'implicit_items', 'INFO', count(*),
       'crime types listed without a number (2025-2026), counted as 1 (lower bound)'
FROM fact_observation WHERE is_implicit;

CREATE TABLE qc_summary_without_observations AS
SELECT r.report_id, r.slug, r.published_at, r.template, r.n_sentences, r.n_unparsed, p.title
FROM report r JOIN report_page p ON p.report_id = r.report_id AND p.lang = 'hy'
WHERE r.report_type = 'daily_summary' AND r.n_observations = 0;
COMMENT ON TABLE qc_summary_without_observations IS 'Daily summaries from which no value was extracted (video-only summaries of 2017-2018, marked ՏԵՍԱՆՅՈՒԹ, whose page has no text).';
INSERT INTO qc_summary
SELECT 'summaries_without_observations', CASE WHEN count(*) FILTER (WHERE title NOT LIKE '%ՏԵՍԱՆՅՈՒԹ%') = 0 THEN 'OK' ELSE 'WARN' END, count(*),
       'daily summaries without any extracted value (see qc_summary_without_observations)'
FROM qc_summary_without_observations;

-- 5. Key indicators present in every daily summary of their era
CREATE TABLE qc_key_indicator_gaps AS
SELECT year(published_at) AS year, count(*) AS n_reports,
       count(*) FILTER (WHERE rta_accidents IS NULL) AS without_rta,
       count(*) FILTER (WHERE total_solved IS NULL) AS without_total,
       count(*) FILTER (WHERE wanted_found IS NULL) AS without_wanted_found
FROM v_daily_summary GROUP BY ALL ORDER BY year;
COMMENT ON TABLE qc_key_indicator_gaps IS 'Per year: daily summaries without road traffic figures, without a total of solved crimes (stated only since 2018) and without wanted persons found.';
INSERT INTO qc_summary
SELECT 'summaries_without_rta', CASE WHEN sum(without_rta) = 0 THEN 'OK' ELSE 'INFO' END, sum(without_rta),
       'daily summaries without road traffic figures (see qc_key_indicator_gaps)'
FROM qc_key_indicator_gaps;

-- 6. Translations
CREATE TABLE qc_languages AS
SELECT year(r.published_at) AS year, count(*) AS n_reports,
       count(*) FILTER (WHERE r.has_ru) AS with_ru, count(*) FILTER (WHERE r.has_en) AS with_en
FROM report r GROUP BY ALL ORDER BY year;
COMMENT ON TABLE qc_languages IS 'Reports per year and how many of them have a Russian or English translation on the site.';
INSERT INTO qc_summary
SELECT 'translations', 'INFO', sum(with_ru) + sum(with_en),
       'translated pages: ' || sum(with_ru) || ' Russian, ' || sum(with_en) || ' English (see qc_languages)'
FROM qc_languages;

-- 7. Second publications (the new site repeats part of the old one; double publications)
INSERT INTO qc_summary
SELECT 'copies', CASE WHEN count(*) FILTER (WHERE NOT same_values) = 0 THEN 'OK' ELSE 'INFO' END, count(*) FILTER (WHERE NOT same_values),
       'second publications of a report whose text gives other values than the report, of ' || count(*)
       || ' second publications that are not loaded twice (see report_copy)'
FROM report_copy;
