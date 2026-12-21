# Data quality and limitations

[English](../en/data_quality.md) · [Հայերեն](../hy/data_quality.md) · [Русский](../ru/data_quality.md)

The build runs the checks of `sql/qc.sql`; results are in `qc_summary` and the `qc_*` tables, and are listed in
[coverage](coverage.md).

## What the figures are

* **Operational data from press summaries**, compiled daily from police reports and published within hours. They
  are not the official crime statistics (registered crimes by the Criminal Code, published by the Statistical
  Committee and the Prosecutor's Office) and are not revised later.
* **"Solved" (բացահայտված)** counts crimes detected or solved in the period, including — from 2019 — crimes
  committed earlier. It is a measure of police activity, not of crime incidence. Drug detection, weapons seizure or
  driving without a licence are recorded when the police find them.
* **Registered crimes** are given only by the t2013 template (2013–2018) and only for the serious types listed there.
* **Road traffic accidents** are accidents with injured or killed persons registered by the police in the period.

## Known issues of the source

| issue | effect | how to handle |
|---|---|---|
| Wording changed in 2018 and 2025, and with the new Criminal Code (July 2022) | the same crime appears under different names | use the parent types (`v_crime_series`) and check `dim_crime_alias` |
| 2013–2017 lists only selected types | crime totals before 2018 are not comparable with later years | compare types, not totals, across 2018 |
| The total of solved crimes includes crimes committed earlier from 2019, not in 2018 | the relation between total and breakdown varies (`qc_total_vs_breakdown`) | use `total.all.solved` minus `total.all.solved_prev` for crimes of the period |
| Arithmetic errors in the texts | in ~60 reports the numbered breakdown exceeds the stated total (e.g. 2024-02-12: total 65, breakdown 171) | treat totals and breakdowns as separate series |
| Types listed without numbers (2025–2026) | counts are lower bounds | `is_implicit`, `is_lower_bound` |
| Title period vs "in the past N days" | 34 reports disagree; the title period is kept (it chains with the previous report in 98 % of cases) | `qc_period_days` |
| Video-only summaries (16, Nov 2017 – Jun 2018) | no figures for those periods | excluded from `days_covered` |
| Gaps | about 250 days in 13 years are not covered by any summary (missing reports, holidays) | `v_coverage_calendar`, `qc_calendar`; normalise by `days_covered` |
| Overlaps | 28 days are covered twice (a holiday summary next to the daily ones, duplicates) | `qc_calendar` |
| Translations | Russian and English exist only for part of the reports | figures come from Armenian only |
| Two sites in 2026 | the summaries of 13 February – 20 July 2026 that the old site lacks come from police.mia.gov.am (`report.source`); none was published after 20 July 2026 | the series end in July 2026 |
| Summaries published twice | 23 summaries of February – April 2026 are on both sites and 2 were published twice on the new site; one publication is loaded (the old site; on the new site the later one). In 4 cases the two texts differ (a typo or a correction) | `report_copy`, `same_values` |

## Extraction quality

* 98.9 % of the numbers of statistical sentences become observations (`qc_extraction_by_year`); the rest is in
  `stg_unparsed` (most frequent fragments: `qc_unparsed_top`).
* About 1,000 items (1.4 %) are not exact dictionary wordings and were classified by keyword into a broad type
  (`match_kind = 'keyword'`, types `*_other`).
* About 90 numbers are ambiguous in the source ("X and Y — 2" without "each") and are not recorded.
* Spot checks of totals, traffic figures and breakdowns against the texts are part of the tests
  (`tests/test_extract.py`, `tests/test_database.py`).

## Checks

| check | meaning |
|---|---|
| `period_vs_days_stated` | period length differs from "in the past N days" |
| `period_inferred` | summaries without dates; period from the publication date |
| `calendar_gaps`, `calendar_overlaps` | days not covered / covered twice |
| `breakdown_exceeds_total`, `breakdown_matches_total` | total of solved crimes vs the numbered breakdown |
| `unparsed_share` | share of numbers not interpreted (OK below 3 %) |
| `keyword_matches`, `implicit_items` | items classified by keyword; items without a number |
| `summaries_without_observations`, `summaries_without_rta` | summaries without figures / without traffic figures |
| `translations` | number of Russian and English pages |
| `copies` | second publications whose text gives other values than the loaded report |
