# База данных

[English](../en/database.md) · [Հայերեն](../hy/database.md) · [Русский](../ru/database.md)

Один файл DuckDB, `data/police_reports.duckdb` (около 35 МБ). У каждой таблицы и столбца есть описание, хранящееся в
самой базе (`COMMENT ON`); полный список — в [словаре данных](../data_dictionary.md).

## Таблицы

```
report (1 строка на сводку) ──┬── report_page   (сводка × язык: hy всегда, ru/en где есть перевод; полный текст)
                              ├── report_copy   (повторные публикации сводки, не загружаемые дважды)
                              ├── report_sentence (предложения армянского текста и их разделы)
                              ├── fact_observation (значения) ── dim_indicator ── dim_measure
                              │                                    └── dim_crime_type ── dim_crime_group
                              │                                           └── dim_crime_alias (формулировки)
                              └── stg_unparsed (неинтерпретированные числа)
meta_language, meta_build (происхождение данных); qc_* (проверки качества)
```

| таблица | содержимое |
|---|---|
| `report` | id, сайт-источник (`source`), slug, время публикации, тип (`daily_summary` / `other`), шаблон, период (`period_start`, `period_end`, `period_days`, `period_source`), число дней из предложения о ДТП, наличие переводов, счётчики извлечения |
| `report_page` | страница на каждом языке: URL, заголовок, полный текст, размер, SHA-256, время загрузки |
| `report_copy` | повторные публикации сводки (сводки февраля–апреля 2026, повторённые новым сайтом; двойные публикации на новом сайте): сайт, URL, заголовок, время, текст, `same_values` |
| `report_sentence` | каждое предложение армянского текста, его раздел, найденные и использованные числа |
| `fact_observation` | одна строка на значение: сводка, предложение, показатель, вид преступления, мера, значение, период, флаги `distributive`, `is_implicit`, `match_kind`, армянская фраза |
| `dim_indicator` | 266 показателей с названиями и описаниями на hy/en/ru и охватом (первая и последняя дата, число сводок) |
| `dim_crime_type`, `dim_crime_group` | 167 видов преступлений в 19 группах, hy/en/ru, с `parent_code` |
| `dim_measure` | зарегистрировано, раскрыто, раскрыто ранее совершённых, количество |
| `dim_crime_alias` | каждая найденная армянская формулировка и вид, к которому она отнесена |
| `stg_unparsed` | числа, не превращённые в наблюдения, с причиной |

## Представления

| представление | назначение |
|---|---|
| `v_observation` | наблюдения с названиями на трёх языках и исходным предложением |
| `v_report_indicator` | значение каждого показателя в каждой сводке (сумма по предложениям) |
| `v_daily_summary` | строка на ежедневную сводку с ключевыми числами (итоги, ДТП, лица) |
| `v_monthly_indicator`, `v_annual_indicator` | суммы по месяцу / году `period_end`, число сводок, покрытые дни, значение на покрытый день |
| `v_crime_series`, `v_crime_series_monthly` | значения, свёрнутые до родительского вида, для длинных рядов |
| `v_coverage_month`, `v_coverage_calendar` | дни, покрытые сводками; пропуски и пересечения |
| `v_report_languages` | заголовки и ссылки каждой сводки на hy/ru/en |

## Соглашения

* **Период.** Значение — число событий отчётного периода (`period_start`, `period_end`]. Месячные и годовые
  представления группируют сводки по месяцу `period_end` и дают `days_covered`; деление на него (`value_per_day`)
  позволяет сравнивать месяцы с разным охватом.
* **Отсутствие ≠ ноль, кроме оговорённых случаев.** Вид, отсутствующий в разбивке, означает, что раскрытых случаев за
  период не названо; в 2013–2017 годах назывались лишь отдельные виды. Предложение о ДТП без упоминания погибших
  означает 0 погибших (`v_daily_summary.rta_killed` это учитывает).
* **Нижние границы.** `is_implicit = TRUE` (2025–2026): вид назван без числа, `value = 1` означает «не меньше
  одного».
* **Языки.** Названия — в столбцах `name_hy`, `name_en`, `name_ru` (и `description_*`).

## Примеры

```sql
-- ключевые числа каждой ежедневной сводки
SELECT period_end, period_days, total_solved, rta_accidents, rta_killed, rta_injured
FROM v_daily_summary ORDER BY period_end;

-- самые частые раскрытые виды преступлений в 2024 году, названия по-русски
SELECT t.name_ru, sum(f.value) AS solved
FROM fact_observation f JOIN dim_crime_type t USING (crime_code)
WHERE f.measure = 'solved' AND year(f.period_end) = 2024
GROUP BY ALL ORDER BY solved DESC LIMIT 20;

-- мошенничество по месяцам в расчёте на покрытый день
SELECT month, value, days_covered, value_per_day
FROM v_monthly_indicator WHERE indicator_code = 'crime.fraud.solved' ORDER BY month;

-- длинный ряд раскрытых краж во всех формулировках
SELECT month, value_per_day FROM v_crime_series_monthly
WHERE series_code = 'theft' AND measure = 'solved' ORDER BY month;

-- как вид формулировался в текстах
SELECT alias_hy, match_kind, n_used, first_date, last_date
FROM dim_crime_alias WHERE crime_code = 'driving_without_license' ORDER BY n_used DESC;

-- сверить значение с предложением
SELECT published_at, indicator_ru, value, sentence_hy
FROM v_observation WHERE indicator_code = 'crime.murder.solved' ORDER BY published_at DESC LIMIT 5;
```

Из Python:

```python
import duckdb
con = duckdb.connect("data/police_reports.duckdb", read_only=True)
df = con.sql("SELECT * FROM v_annual_indicator WHERE indicator_group = 'rta'").df()
```

Выгрузка всех таблиц и представлений в Parquet входит в релиз данных (`police_reports-parquet.zip`, см.
[сопровождение](maintenance.md)).

Больше примеров, с результатами и графиками, — в [тетрадках](../../notebooks/README.md):
[быстрый старт](../../notebooks/ru/01_quickstart.ipynb), [виды преступлений и длинные ряды](../../notebooks/ru/02_crime.ipynb), [ДТП и розыск лиц](../../notebooks/ru/03_road_traffic.ipynb), [тексты, охват и качество данных](../../notebooks/ru/04_texts_quality.ipynb).
`make lab` открывает их в JupyterLab.
