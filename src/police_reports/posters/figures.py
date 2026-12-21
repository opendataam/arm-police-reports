"""Figures of the posters, taken from the database: values per day covered by the summaries, by year and by month.

``collect`` reads the database; the result is stored in ``posters/data.json`` (JSON: every key is a string), so the
posters can be rebuilt without the database. ``Figures`` wraps that dictionary with years as numbers.
"""

from __future__ import annotations

from pathlib import Path

# Crime series of the posters (codes of v_crime_series). "violence" adds up two codes: physical violence (with
# beating) and domestic violence, which the summaries listed apart in 2018-2024.
SERIES: dict[str, tuple[str, ...]] = {
    "theft": ("theft",),
    "bodily_injury": ("bodily_injury",),
    "fraud": ("fraud",),
    "hooliganism": ("hooliganism",),
    "drug_detection": ("drug_detection",),
    "driving_without_license": ("driving_without_license",),
    "violence": ("physical_violence", "domestic_violence"),
    "weapons_seizure": ("weapons_seizure",),
    "document_forgery": ("document_forgery",),
}
# Types listed by the summaries since 2013; the others appear with the detailed template of 2018.
SINCE_2013 = ("theft", "bodily_injury", "fraud", "hooliganism")
# The overall total of solved crimes is published since March 2018 (two stray values before are not totals).
TOTAL_FROM = "2018-03"


def collect(db_path: str | Path) -> dict:
    """Read the figures of the posters from the database."""
    import duckdb

    con = duckdb.connect(str(db_path), read_only=True)
    try:
        def rows(sql: str) -> list[tuple]:
            return con.execute(sql).fetchall()

        cov_y = dict(rows("SELECT year(period_end), sum(period_days) FROM report "
                          "WHERE report_type = 'daily_summary' AND n_observations > 0 GROUP BY 1"))
        cov_m = dict(rows("SELECT strftime(month, '%Y-%m'), days_covered FROM v_coverage_month"))
        first, last = min(cov_m), max(cov_m)
        months, (y, m) = [], (int(first[:4]), int(first[5:]))
        while f"{y}-{m:02d}" <= last:
            months.append(f"{y}-{m:02d}")
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
        years = range(int(first[:4]), int(last[:4]) + 1)

        total = ("FROM v_report_indicator i JOIN report r USING (report_id) "
                 f"WHERE i.indicator_code = 'total.all.solved' AND r.period_end >= '{TOTAL_FROM}-01' GROUP BY 1 ORDER BY 1")
        tot_y = rows("SELECT year(r.period_end), sum(i.value), sum(r.period_days) " + total)
        tot_m = rows("SELECT strftime(r.period_end, '%Y-%m'), sum(i.value), sum(r.period_days) " + total)

        ser_y, ser_m = {}, {}
        for name, codes in SERIES.items():
            where = "series_code IN ({}) AND measure = 'solved'".format(", ".join(f"'{c}'" for c in codes))
            by_year = dict(rows(f"SELECT year(period_end), sum(value) FROM v_crime_series WHERE {where} GROUP BY 1"))
            by_month = dict(rows(f"SELECT strftime(period_end, '%Y-%m'), sum(value) FROM v_crime_series WHERE {where} GROUP BY 1"))
            if name in SINCE_2013:
                month0, year0 = first, years[0]
            else:
                # No data before the type is first listed. Driving without a licence appears in February 2024:
                # the months from March 2018 on are true zeros.
                month0 = TOTAL_FROM if name == "driving_without_license" else min(k for k in by_month if k >= TOTAL_FROM)
                year0 = 2018 if month0 <= "2018-04" else 2019
            ser_y[name] = {str(k): (round(by_year.get(k, 0) / cov_y[k], 3) if k >= year0 else None) for k in years}
            ser_m[name] = {k: (round(by_month.get(k, 0) / cov_m[k], 3) if k in cov_m and k >= month0 else None) for k in months}

        return {
            "first_published": rows("SELECT value FROM meta_build WHERE key = 'first_published'")[0][0],
            "last_published": rows("SELECT value FROM meta_build WHERE key = 'last_published'")[0][0],
            "n_summaries": rows("SELECT count(*) FROM report WHERE report_type = 'daily_summary'")[0][0],
            "total_solved": int(sum(v for _, v, _ in tot_y)),
            "months": months,
            "cov_m": {k: int(v) for k, v in sorted(cov_m.items())},
            "tot_y": {str(k): {"value": int(v), "days": int(d), "per_day": round(v / d, 2)} for k, v, d in tot_y},
            "tot_m": {k: round(v / d, 2) for k, v, d in tot_m},
            "tot_m_days": {k: int(d) for k, _, d in tot_m},
            "ser_y": ser_y,
            "ser_m": ser_m,
        }
    finally:
        con.close()


class Figures:
    """The figures of ``collect`` (or of ``posters/data.json``) with years as numbers."""

    def __init__(self, raw: dict):
        self.raw = raw
        self.n_summaries: int = raw["n_summaries"]
        self.total_solved: int = raw["total_solved"]
        self.months: list[str] = raw["months"]
        self.cov_m: dict[str, int] = raw["cov_m"]
        self.tot_y: dict[int, float] = {int(y): v["per_day"] for y, v in raw["tot_y"].items()}
        self.tot_m: dict[str, float | None] = {m: raw["tot_m"].get(m) for m in self.months}
        self.tot_m_days: dict[str, int] = raw["tot_m_days"]
        self.ser_y: dict[str, dict[int, float | None]] = {s: {int(y): v for y, v in d.items()} for s, d in raw["ser_y"].items()}
        self.ser_m: dict[str, dict[str, float | None]] = raw["ser_m"]

    def monthly(self, series: str) -> dict[str, float | None]:
        return self.tot_m if series == "total" else self.ser_m[series]

    def peak_month(self, series: str) -> tuple[float, str]:
        """Highest monthly value and its month, among the months with at least 10 days covered."""
        values = self.monthly(series)
        days = self.tot_m_days if series == "total" else self.cov_m
        return max((v, m) for m, v in values.items() if v is not None and days.get(m, 0) >= 10)

    def low_month(self, series: str) -> tuple[float, str]:
        values = self.monthly(series)
        days = self.tot_m_days if series == "total" else self.cov_m
        return min((v, m) for m, v in values.items() if v is not None and days.get(m, 0) >= 10)
