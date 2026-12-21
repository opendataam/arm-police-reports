-- Views for analysis. Names of indicators and crime types are available in hy / en / ru.
-- Conventions:
--   * a report covers the period (period_start, period_end]: the days after period_start up to
--     and including period_end; period_days = number of those days (1 on ordinary days, 3 on Mondays);
--   * values are counts for the whole period of a report; monthly / annual views sum the reports
--     whose period ends in the month / year and give the number of days covered, so rates per day
--     can be compared across periods with different coverage;
--   * a crime type that is not mentioned in a daily summary was not reported for that period
--     (0 for the breakdown lists of 2018-2026; for 2013-2017 only selected types were reported).

------------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_observation AS
SELECT f.report_id, r.slug, r.published_at, r.template, f.period_start, f.period_end, f.period_days,
       f.sentence_no, f.item_no, f.indicator_code, f.indicator_group, f.crime_code, t.parent_code, t.group_code,
       f.measure, f.value, f.distributive, f.is_implicit, f.match_kind,
       i.name_hy AS indicator_hy, i.name_en AS indicator_en, i.name_ru AS indicator_ru,
       t.name_hy AS crime_hy, t.name_en AS crime_en, t.name_ru AS crime_ru,
       f.phrase_hy, s.text AS sentence_hy
FROM fact_observation f
JOIN report r USING (report_id)
JOIN dim_indicator i USING (indicator_code)
LEFT JOIN dim_crime_type t ON t.crime_code = f.crime_code
LEFT JOIN report_sentence s ON s.report_id = f.report_id AND s.sentence_no = f.sentence_no;
COMMENT ON VIEW v_observation IS 'Every observation with its report, period, indicator and crime type names in three languages and the source sentence.';

------------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_report_indicator AS
SELECT f.report_id, r.published_at, r.template, f.period_start, f.period_end, f.period_days,
       f.indicator_code, any_value(f.indicator_group) AS indicator_group, any_value(f.crime_code) AS crime_code,
       any_value(f.measure) AS measure, sum(f.value)::INTEGER AS value,
       bool_or(f.is_implicit) AS is_lower_bound, count(*) AS n_items
FROM fact_observation f JOIN report r USING (report_id)
GROUP BY f.report_id, r.published_at, r.template, f.period_start, f.period_end, f.period_days, f.indicator_code;
COMMENT ON VIEW v_report_indicator IS 'Value of every indicator in every report (the same type can be mentioned in several sentences of a report: values are summed). is_lower_bound: at least one item was listed without a number (counted as 1).';

------------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_daily_summary AS
WITH p AS (
    SELECT report_id,
           sum(value) FILTER (WHERE indicator_code = 'total.all.solved')        AS total_solved,
           sum(value) FILTER (WHERE indicator_code = 'total.all.solved_prev')   AS total_solved_prev,
           sum(value) FILTER (WHERE indicator_group = 'crime' AND measure = 'registered') AS crimes_registered,
           sum(value) FILTER (WHERE indicator_group = 'crime' AND measure = 'solved' AND NOT is_implicit) AS crimes_solved_listed,
           sum(value) FILTER (WHERE indicator_code = 'rta.accidents.count')     AS rta_accidents,
           sum(value) FILTER (WHERE indicator_code = 'rta.killed.count')        AS rta_killed,
           sum(value) FILTER (WHERE indicator_code = 'rta.injured.count')       AS rta_injured,
           sum(value) FILTER (WHERE indicator_code = 'persons.wanted_found.count')       AS wanted_found,
           sum(value) FILTER (WHERE indicator_code = 'persons.wanted_surrendered.count') AS wanted_surrendered,
           sum(value) FILTER (WHERE indicator_code = 'persons.missing_found.count')      AS missing_found
    FROM fact_observation GROUP BY report_id
)
SELECT r.report_id, r.slug, r.published_at, r.template, r.period_start, r.period_end, r.period_days, r.period_source,
       p.total_solved, p.total_solved_prev, p.crimes_registered, p.crimes_solved_listed,
       p.rta_accidents,
       CASE WHEN p.rta_accidents IS NOT NULL THEN coalesce(p.rta_killed, 0) END AS rta_killed,
       p.rta_injured, p.wanted_found, p.wanted_surrendered, p.missing_found,
       r.has_ru, r.has_en, r.n_observations, r.n_unparsed
FROM report r LEFT JOIN p USING (report_id)
WHERE r.report_type = 'daily_summary';
COMMENT ON VIEW v_daily_summary IS 'One row per daily summary with its key indicators. rta_killed is 0 when the road traffic sentence names no deaths. crimes_solved_listed is the sum of the numbered breakdown (without types listed without a number).';

------------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_coverage_month AS
SELECT date_trunc('month', period_end)::DATE AS month, count(*) AS n_reports, sum(period_days)::INTEGER AS days_covered,
       day(last_day(date_trunc('month', period_end)))::INTEGER AS days_in_month
FROM report WHERE report_type = 'daily_summary' AND period_end IS NOT NULL AND n_observations > 0
GROUP BY ALL;
COMMENT ON VIEW v_coverage_month IS 'Daily summaries with data per month (by the end of their period) and the number of days they cover (video-only summaries without text are not counted).';

CREATE OR REPLACE VIEW v_monthly_indicator AS
SELECT date_trunc('month', ri.period_end)::DATE AS month, ri.indicator_code,
       any_value(ri.indicator_group) AS indicator_group, any_value(ri.crime_code) AS crime_code, any_value(ri.measure) AS measure,
       sum(ri.value)::BIGINT AS value, count(*) AS n_reports, bool_or(ri.is_lower_bound) AS is_lower_bound,
       c.n_reports AS n_reports_in_month, c.days_covered,
       round(sum(ri.value) / c.days_covered, 3) AS value_per_day,
       i.name_hy, i.name_en, i.name_ru
FROM v_report_indicator ri
JOIN v_coverage_month c ON c.month = date_trunc('month', ri.period_end)
JOIN dim_indicator i USING (indicator_code)
GROUP BY date_trunc('month', ri.period_end), ri.indicator_code, c.n_reports, c.days_covered, i.name_hy, i.name_en, i.name_ru;
COMMENT ON VIEW v_monthly_indicator IS 'Monthly sums of every indicator (reports grouped by the month of period_end), the number of reports that mention it, the days covered by all daily summaries of the month and the value per covered day.';

CREATE OR REPLACE VIEW v_annual_indicator AS
WITH c AS (SELECT year(month) AS year, sum(days_covered)::INTEGER AS days_covered, sum(n_reports)::INTEGER AS n_reports_in_year
           FROM v_coverage_month GROUP BY ALL)
SELECT year(m.month) AS year, m.indicator_code, any_value(m.indicator_group) AS indicator_group,
       any_value(m.crime_code) AS crime_code, any_value(m.measure) AS measure,
       sum(m.value)::BIGINT AS value, sum(m.n_reports)::BIGINT AS n_reports, bool_or(m.is_lower_bound) AS is_lower_bound,
       c.n_reports_in_year, c.days_covered, round(sum(m.value) / c.days_covered, 3) AS value_per_day,
       any_value(m.name_hy) AS name_hy, any_value(m.name_en) AS name_en, any_value(m.name_ru) AS name_ru
FROM v_monthly_indicator m JOIN c ON c.year = year(m.month)
GROUP BY year(m.month), m.indicator_code, c.n_reports_in_year, c.days_covered;
COMMENT ON VIEW v_annual_indicator IS 'Annual sums of every indicator with the number of days covered by the daily summaries of the year.';

------------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_crime_series AS
SELECT f.report_id, f.period_start, f.period_end, f.period_days,
       coalesce(t.parent_code, t.crime_code) AS series_code, f.measure,
       sum(f.value)::INTEGER AS value, bool_or(f.is_implicit) AS is_lower_bound,
       list(DISTINCT f.crime_code ORDER BY f.crime_code) AS crime_codes
FROM fact_observation f JOIN dim_crime_type t USING (crime_code)
WHERE f.indicator_group = 'crime'
GROUP BY ALL;
COMMENT ON VIEW v_crime_series IS 'Crime values rolled up to the broader type (parent_code): e.g. theft = theft + theft of personal property + residential theft + theft of state property + car theft. Use it for long series across changes of wording.';

CREATE OR REPLACE VIEW v_crime_series_monthly AS
SELECT date_trunc('month', s.period_end)::DATE AS month, s.series_code, s.measure,
       sum(s.value)::BIGINT AS value, count(*) AS n_reports, bool_or(s.is_lower_bound) AS is_lower_bound,
       c.days_covered, round(sum(s.value) / c.days_covered, 3) AS value_per_day,
       t.name_hy, t.name_en, t.name_ru
FROM v_crime_series s
JOIN v_coverage_month c ON c.month = date_trunc('month', s.period_end)
JOIN dim_crime_type t ON t.crime_code = s.series_code
GROUP BY date_trunc('month', s.period_end), s.series_code, s.measure, c.days_covered, t.name_hy, t.name_en, t.name_ru;
COMMENT ON VIEW v_crime_series_monthly IS 'Monthly sums of the rolled-up crime series (v_crime_series) with days covered and value per covered day.';

------------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_coverage_calendar AS
WITH days AS (
    SELECT unnest(generate_series(min(period_end) - INTERVAL 3 DAY, max(period_end), INTERVAL 1 DAY))::DATE AS day
    FROM report WHERE report_type = 'daily_summary'
)
SELECT d.day, count(r.report_id) AS n_reports, list(r.report_id ORDER BY r.report_id) FILTER (WHERE r.report_id IS NOT NULL) AS report_ids
FROM days d
LEFT JOIN report r ON r.report_type = 'daily_summary' AND r.n_observations > 0 AND d.day > r.period_start AND d.day <= r.period_end
GROUP BY d.day;
COMMENT ON VIEW v_coverage_calendar IS 'Every calendar day and the daily summaries with data whose period covers it: 0 = gap (no report), 2+ = overlapping periods.';

------------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_report_languages AS
SELECT r.report_id, r.slug, r.published_at, r.report_type,
       hy.title AS title_hy, ru.title AS title_ru, en.title AS title_en,
       hy.url AS url_hy, ru.url AS url_ru, en.url AS url_en
FROM report r
LEFT JOIN report_page hy ON hy.report_id = r.report_id AND hy.lang = 'hy'
LEFT JOIN report_page ru ON ru.report_id = r.report_id AND ru.lang = 'ru'
LEFT JOIN report_page en ON en.report_id = r.report_id AND en.lang = 'en';
COMMENT ON VIEW v_report_languages IS 'Titles and links of every report in Armenian, Russian and English (translations exist only for part of the reports).';
