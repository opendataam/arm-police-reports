# Տվյալների բազա

[English](../en/database.md) · [Հայերեն](../hy/database.md) · [Русский](../ru/database.md)

Մեկ DuckDB ֆայլ՝ `data/police_reports.duckdb` (մոտ 35 ՄԲ)։ Յուրաքանչյուր աղյուսակ և սյունակ ունի նկարագրություն,
որը պահվում է հենց բազայում (`COMMENT ON`). ամբողջական ցանկը՝ [տվյալների բառարանում](../data_dictionary.md)։

## Աղյուսակներ

```
report (1 տող՝ 1 ամփոփագրի համար) ──┬── report_page   (ամփոփագիր × լեզու. hy՝ միշտ, ru/en՝ թարգմանության դեպքում)
                                    ├── report_copy   (ամփոփագրի կրկնակի հրապարակումներ, որոնք երկրորդ անգամ չեն բեռնվում)
                                    ├── report_sentence (հայերեն տեքստի նախադասություններն իրենց բաժիններով)
                                    ├── fact_observation (արժեքներ) ── dim_indicator ── dim_measure
                                    │                                    └── dim_crime_type ── dim_crime_group
                                    │                                           └── dim_crime_alias (ձևակերպումներ)
                                    └── stg_unparsed (չմեկնաբանված թվեր)
meta_language, meta_build (ծագում). qc_* (որակի ստուգումներ)
```

| աղյուսակ | բովանդակություն |
|---|---|
| `report` | id, աղբյուր կայք (`source`), slug, հրապարակման ժամ, տեսակ (`daily_summary` / `other`), կաղապար, ժամանակահատված (`period_start`, `period_end`, `period_days`, `period_source`), ՃՏՊ նախադասության մեջ նշված օրերի թիվ, թարգմանությունների առկայություն, դուրսբերման հաշվիչներ |
| `report_page` | էջը յուրաքանչյուր լեզվով. URL, վերնագիր, ամբողջական տեքստ, չափ, SHA-256, ներբեռնման ժամ |
| `report_copy` | ամփոփագրի կրկնակի հրապարակումներ (2026 թ. փետրվար–ապրիլի ամփոփագրերը, որոնք կրկնում է նոր կայքը. նոր կայքի կրկնակի հրապարակումները). կայք, URL, վերնագիր, ժամ, տեքստ, `same_values` |
| `report_sentence` | հայերեն տեքստի յուրաքանչյուր նախադասություն, բաժինը, գտնված և օգտագործված թվերը |
| `fact_observation` | մեկ տող՝ մեկ արժեքի համար. ամփոփագիր, նախադասություն, ցուցանիշ, հանցագործության տեսակ, չափում, արժեք, ժամանակահատված, `distributive`, `is_implicit`, `match_kind` դրոշներ, հայերեն արտահայտություն |
| `dim_indicator` | 259 ցուցանիշ՝ hy/en/ru անվանումներով և նկարագրություններով, ընդգրկմամբ (առաջին և վերջին ամսաթիվ, ամփոփագրերի թիվ) |
| `dim_crime_type`, `dim_crime_group` | 160 տեսակ 19 խմբում, hy/en/ru, `parent_code`-ով |
| `dim_measure` | արձանագրված, բացահայտված, բացահայտված նախկինում կատարված, քանակ |
| `dim_crime_alias` | հայտնաբերված յուրաքանչյուր հայերեն ձևակերպում և այն տեսակը, որին այն դասվել է |
| `stg_unparsed` | դիտարկումների չվերածված թվերը՝ պատճառով |

## Դիտումներ (views)

| դիտում | նշանակություն |
|---|---|
| `v_observation` | դիտարկումներ՝ երեք լեզվով անվանումներով և սկզբնական նախադասությամբ |
| `v_report_indicator` | յուրաքանչյուր ցուցանիշի արժեքը յուրաքանչյուր ամփոփագրում (գումարված ըստ նախադասությունների) |
| `v_daily_summary` | մեկ տող՝ յուրաքանչյուր օրական ամփոփագրի համար, հիմնական թվերով (ընդհանուր, ՃՏՊ, անձինք) |
| `v_monthly_indicator`, `v_annual_indicator` | գումարներ ըստ `period_end`-ի ամսվա / տարվա, ամփոփագրերի թիվ, ընդգրկված օրեր, արժեք մեկ ընդգրկված օրվա համար |
| `v_crime_series`, `v_crime_series_monthly` | ծնող տեսակին ամփոփված արժեքներ՝ երկար շարքերի համար |
| `v_coverage_month`, `v_coverage_calendar` | ամփոփագրերով ընդգրկված օրեր, բացթողումներ և վերադրումներ |
| `v_report_languages` | յուրաքանչյուր ամփոփագրի վերնագրերը և հղումները hy/ru/en |

## Պայմանավորվածություններ

* **Ժամանակահատված**։ Արժեքը հաշվետու ժամանակահատվածի (`period_start`, `period_end`] իրադարձությունների թիվն է։
  Ամսական և տարեկան դիտումները խմբավորում են ամփոփագրերն ըստ `period_end`-ի ամսվա և տալիս `days_covered`. դրա վրա
  բաժանելը (`value_per_day`) թույլ է տալիս համեմատել տարբեր ընդգրկմամբ ամիսները։
* **Բացակայությունը ≠ զրո, բացառությամբ նշված դեպքերի**։ Մանրամասնումում բացակայող տեսակը նշանակում է, որ
  ժամանակահատվածի համար բացահայտված դեպքեր նշված չեն. 2013–2017 թթ. նշվում էին միայն որոշ տեսակներ։ Զոհվածներ չնշող
  ՃՏՊ նախադասությունը նշանակում է 0 զոհված (`v_daily_summary.rta_killed`-ը դա հաշվի է առնում)։
* **Ստորին սահմաններ**։ `is_implicit = TRUE` (2025–2026). տեսակը նշված է առանց թվի, `value = 1` նշանակում է
  «առնվազն մեկ»։
* **Լեզուներ**։ Անվանումները `name_hy`, `name_en`, `name_ru` (և `description_*`) սյունակներում են։

## Օրինակներ

```sql
-- յուրաքանչյուր օրական ամփոփագրի հիմնական թվերը
SELECT period_end, period_days, total_solved, rta_accidents, rta_killed, rta_injured
FROM v_daily_summary ORDER BY period_end;

-- 2024 թ. ամենահաճախ բացահայտված տեսակները՝ հայերեն անվանումներով
SELECT t.name_hy, sum(f.value) AS solved
FROM fact_observation f JOIN dim_crime_type t USING (crime_code)
WHERE f.measure = 'solved' AND year(f.period_end) = 2024
GROUP BY ALL ORDER BY solved DESC LIMIT 20;

-- խարդախությունն ըստ ամիսների՝ մեկ ընդգրկված օրվա հաշվով
SELECT month, value, days_covered, value_per_day
FROM v_monthly_indicator WHERE indicator_code = 'crime.fraud.solved' ORDER BY month;

-- բացահայտված գողությունների երկար շարքը՝ բոլոր ձևակերպումներով
SELECT month, value_per_day FROM v_crime_series_monthly
WHERE series_code = 'theft' AND measure = 'solved' ORDER BY month;

-- ինչպես է տեսակը ձևակերպվել տեքստերում
SELECT alias_hy, match_kind, n_used, first_date, last_date
FROM dim_crime_alias WHERE crime_code = 'driving_without_license' ORDER BY n_used DESC;

-- արժեքի համեմատումը նախադասության հետ
SELECT published_at, indicator_hy, value, sentence_hy
FROM v_observation WHERE indicator_code = 'crime.murder.solved' ORDER BY published_at DESC LIMIT 5;
```

Python-ից.

```python
import duckdb
con = duckdb.connect("data/police_reports.duckdb", read_only=True)
df = con.sql("SELECT * FROM v_annual_indicator WHERE indicator_group = 'rta'").df()
```

Բոլոր աղյուսակների և դիտումների Parquet արտահանումը ներառված է տվյալների թողարկման մեջ
(`police_reports-parquet.zip`, տե՛ս [սպասարկում](maintenance.md))։

Ավելի շատ օրինակներ՝ արդյունքներով և գծապատկերներով, կան [տետրերում](../../notebooks/README.md).
[արագ մեկնարկ](../../notebooks/hy/01_quickstart.ipynb), [հանցագործությունների տեսակներ և երկար շարքեր](../../notebooks/hy/02_crime.ipynb), [ՃՏՊ-ներ և հայտնաբերված անձինք](../../notebooks/hy/03_road_traffic.ipynb), [տեքստեր, ընդգրկում և տվյալների որակ](../../notebooks/hy/04_texts_quality.ipynb)։
`make lab` հրամանը բացում է դրանք JupyterLab-ում։
