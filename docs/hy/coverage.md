# Ընդգրկում

Ստեղծվում է ավտոմատ `python -m police_reports docs` հրամանով տվյալների բազայից․ ձեռքով մի խմբագրեք։

## Ամփոփագրեր ըստ տարիների

| տարի | հրապարակումներ | օրական ամփոփագրեր | տվյալներով | ռուսերեն | անգլերեն | կաղապարներ | դիտարկումներ | չմշակված |
|---|---|---|---|---|---|---|---|---|
| 2013 | 133 | 132 | 132 | 100 | 100 | t2013 | 1739 | 4 |
| 2014 | 237 | 236 | 236 | 205 | 205 | t2013 | 3311 | 4 |
| 2015 | 241 | 241 | 241 | 207 | 207 | t2013, t2018 | 2886 | 4 |
| 2016 | 238 | 237 | 237 | 208 | 207 | t2013, t2018 | 2813 | 5 |
| 2017 | 260 | 259 | 244 | 207 | 206 | t2013, t2018 | 3227 | 7 |
| 2018 | 240 | 237 | 236 | 138 | 137 | t2013, t2018 | 4905 | 73 |
| 2019 | 230 | 227 | 227 | 211 | 210 | t2018 | 6685 | 76 |
| 2020 | 227 | 226 | 226 | 214 | 214 | t2018 | 6320 | 79 |
| 2021 | 248 | 248 | 248 | 219 | 217 | t2018 | 7444 | 95 |
| 2022 | 254 | 254 | 254 | 0 | 0 | t2018 | 7566 | 102 |
| 2023 | 246 | 246 | 246 | 0 | 0 | t2018 | 7483 | 62 |
| 2024 | 249 | 249 | 249 | 0 | 0 | t2018 | 8660 | 173 |
| 2025 | 248 | 248 | 248 | 67 | 67 | t2018, t2025 | 8440 | 99 |
| 2026 | 124 | 124 | 124 | 11 | 11 | t2025 | 4369 | 75 |

## Ամփոփագրեր ըստ աղբյուր կայքի

| կայք | հրապարակումներ | օրական ամփոփագրեր | առաջին հրապարակում | վերջին հրապարակում | չբեռնված կրկնօրինակներ |
|---|---|---|---|---|---|
| old.police.am | 3111 | 3100 | 2013-06-04 | 2026-04-15 | 0 |
| police.mia.gov.am | 64 | 64 | 2026-02-16 | 2026-07-20 | 25 |

## Տվյալների որակի ստուգումներ

| ստուգում | կարգավիճակ | խնդիրներ | մանրամասներ |
|---|---|---|---|
| breakdown_exceeds_total | WARN | 62 | reports whose numbered breakdown exceeds the stated total (WARN if by more than 2; see qc_total_vs_breakdown) |
| breakdown_matches_total | INFO | 829 | reports whose numbered breakdown equals the total or the total minus earlier-committed crimes, of 2011 with a total |
| calendar_gaps | INFO | 249 | days not covered by any daily summary (see qc_calendar) |
| calendar_overlaps | WARN | 28 | days covered by more than one daily summary (see qc_calendar) |
| copies | INFO | 4 | second publications of a report whose text gives other values than the report, of 25 second publications that are not loaded twice (see report_copy) |
| implicit_items | INFO | 2794 | crime types listed without a number (2025-2026), counted as 1 (lower bound) |
| keyword_matches | INFO | 1074 | crime items classified by keyword into a broad type (not an exact dictionary wording) |
| period_inferred | INFO | 2 | daily summaries without dates in the title or text: period inferred from the publication date |
| period_vs_days_stated | INFO | 34 | reports whose period length differs from "in the past N days"; the period of the title is kept (see qc_period_days) |
| summaries_without_observations | OK | 16 | daily summaries without any extracted value (see qc_summary_without_observations) |
| summaries_without_rta | INFO | 18 | daily summaries without road traffic figures (see qc_key_indicator_gaps) |
| translations | INFO | 3568 | translated pages: 1787 Russian, 1781 English (see qc_languages) |
| unparsed_share | OK | 858 | unparsed numbers: 1.12% of all extracted items (see qc_unparsed_top) |

## Կառուցում

| հատկություն | արժեք |
|---|---|
| built_at | 2026-12-21T05:52:53+00:00 |
| duckdb_version | 2.0.1 |
| first_published | 2013-06-04T16:01:00 |
| last_published | 2026-07-20T15:11:25 |
| n_daily_summaries | 3164 |
| n_reports | 3175 |
| n_reports_new_site | 64 |
| n_reports_old_site | 3111 |
| package_version | 0.1.0 |
| source | https://old.police.am/am/%D5%B6%D5%B8%D6%80%D5%B8%D6%82%D5%A9%D5%B5%D5%B8%D6%82%D5%B6%D5%B6%D5%A5%D6%80/crime-reports/%D5%BE%D5%AB%D5%B3%D5%A1%D5%AF%D5%A1%D5%A3%D6%80%D5%A1%D5%AF%D5%A1%D5%B6-%D5%BF%D5%BE%D5%B5%D5%A1%D5%AC%D5%B6%D5%A5%D6%80.html |
| source_new_site | https://police.mia.gov.am/all-news |
| source_title_hy | Վիճակագրական տվյալներ |
