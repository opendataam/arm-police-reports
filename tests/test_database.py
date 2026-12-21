"""Checks of the built database (skipped when data/police_reports.duckdb does not exist)."""

import pytest

from police_reports import config

duckdb = pytest.importorskip("duckdb")

pytestmark = pytest.mark.skipif(not config.DUCKDB_PATH.exists(), reason="database not built")

BASE_PREFIXES = ("meta_", "report", "dim_", "fact_", "stg_")


@pytest.fixture(scope="module")
def con():
    c = duckdb.connect(str(config.DUCKDB_PATH), read_only=True)
    yield c
    c.close()


def one(con, sql):
    return con.execute(sql).fetchone()


def test_counts(con):
    assert one(con, "SELECT count(*) FROM report")[0] >= 3111
    assert one(con, "SELECT count(*) FROM report_page WHERE lang = 'hy'")[0] == one(con, "SELECT count(*) FROM report")[0]
    assert one(con, "SELECT count(*) FROM report_page WHERE lang IN ('ru', 'en')")[0] > 3000
    assert one(con, "SELECT count(*) FROM fact_observation")[0] > 70000


def test_every_column_is_documented(con):
    missing = con.execute(f"""
        SELECT table_name || '.' || column_name FROM duckdb_columns()
        WHERE schema_name = 'main' AND comment IS NULL
          AND table_name IN (SELECT table_name FROM duckdb_tables())
          AND ({' OR '.join(f"starts_with(table_name, '{p}')" for p in BASE_PREFIXES)})""").fetchall()
    assert not missing
    assert not con.execute("SELECT table_name FROM duckdb_tables() WHERE comment IS NULL").fetchall()
    assert not con.execute("SELECT view_name FROM duckdb_views() WHERE NOT internal AND comment IS NULL").fetchall()


def test_referential_integrity(con):
    assert one(con, "SELECT count(*) FROM fact_observation f ANTI JOIN dim_indicator USING (indicator_code)")[0] == 0
    assert one(con, "SELECT count(*) FROM fact_observation f WHERE crime_code IS NOT NULL AND crime_code NOT IN "
                    "(SELECT crime_code FROM dim_crime_type)")[0] == 0
    assert one(con, "SELECT count(*) FROM dim_indicator WHERE name_hy IS NULL OR name_en IS NULL OR name_ru IS NULL")[0] == 0
    assert one(con, "SELECT count(*) FROM dim_crime_type WHERE description_ru IS NULL")[0] == 0


def test_known_report_values(con):
    # 2022-01-10: total 161, of which 12 committed earlier; 27 accidents, 5 killed, 46 injured
    r = one(con, """SELECT total_solved, total_solved_prev, rta_accidents, rta_killed, rta_injured, period_days
                    FROM v_daily_summary WHERE period_end = DATE '2022-01-10'""")
    assert r == (161, 12, 27, 5, 46, 3)
    v = one(con, """SELECT value FROM v_report_indicator ri JOIN report r USING (report_id)
                    WHERE r.slug = 'օպերատիվ_190516' AND indicator_code = 'crime.fraud.solved'""")
    assert v == (10,)


def test_periods(con):
    assert one(con, "SELECT count(*) FROM report WHERE report_type = 'daily_summary' AND period_end IS NULL")[0] == 0
    assert one(con, "SELECT count(*) FROM report WHERE period_days NOT BETWEEN 1 AND 15")[0] == 0


def test_quality(con):
    status = dict(con.execute("SELECT check_name, status FROM qc_summary").fetchall())
    assert status["unparsed_share"] == "OK"
    assert status["summaries_without_observations"] == "OK"


def test_views_work(con):
    for v in ("v_observation", "v_report_indicator", "v_daily_summary", "v_monthly_indicator", "v_annual_indicator",
              "v_crime_series", "v_crime_series_monthly", "v_coverage_month", "v_coverage_calendar", "v_report_languages"):
        assert one(con, f"SELECT count(*) FROM {v}")[0] > 0, v


def test_sources(con):
    rows = dict(con.execute("SELECT source, count(*) FROM report GROUP BY source").fetchall())
    assert set(rows) <= {config.SOURCE_OLD, config.SOURCE_MIA} and rows[config.SOURCE_OLD] >= 3111
    # every page lives on the site of its report
    assert one(con, "SELECT count(*) FROM report_page p JOIN report r USING (report_id) WHERE NOT contains(p.url, r.source)")[0] == 0


def test_new_site_adds_no_period_twice(con):
    """A summary of the new site is loaded only if no other report has its reporting period."""
    assert one(con, f"""
        SELECT count(*) FROM report a JOIN report b
          ON a.period_start = b.period_start AND a.period_end = b.period_end AND a.report_id <> b.report_id
        WHERE a.source = '{config.SOURCE_MIA}' AND a.report_type = 'daily_summary' AND b.report_type = 'daily_summary'""")[0] == 0
    assert one(con, "SELECT count(*) FROM report_copy c ANTI JOIN report r USING (report_id)")[0] == 0
    assert one(con, """
        SELECT count(*) FROM report_copy c JOIN report_page p ON p.report_id = c.report_id AND p.lang = 'hy'
        WHERE c.url = p.url""")[0] == 0
