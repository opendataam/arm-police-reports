# ՀՀ ոստիկանության օպերատիվ իրավիճակի օրական ամփոփագրեր. տվյալների բազա

[English](README.md) · **Հայերեն** · [Русский](README.ru.md)

Հայաստանի Հանրապետության ոստիկանությունն իր հին կայքում՝ [old.police.am](https://old.police.am/), *Նորություններ →
Օպերատիվ ամփոփագրեր → Վիճակագրական տվյալներ* բաժնում, 2013 թվականի հունիսից մինչև 2026 թվականի ապրիլ հրապարակում էր
օպերատիվ իրավիճակի օրական ամփոփագիր, իսկ 2026 թվականի փետրվարից հուլիս՝ նոր կայքի՝
[police.mia.gov.am](https://police.mia.gov.am/all-news) նորությունների շարքում։ Յուրաքանչյուր ամփոփագիր հայերեն կարճ տեքստ է՝ նախորդ օրվա (կամ հանգստյան
օրերի) ընթացքում ըստ տեսակների բացահայտված հանցագործությունների, հայտնաբերված հետախուզվողների և անհետ կորածների,
ճանապարհատրանսպորտային պատահարների, զոհվածների և վիրավորների թվերով։ Ամփոփագրերի մի մասը հրապարակվել է նաև ռուսերեն
և անգլերեն։

Այս պահոցը հավաքում է բոլոր ամփոփագրերը, տեքստերից դուրս է բերում թվերը և կառուցում [DuckDB](https://duckdb.org/)
տվյալների բազա՝ կողմնորոշված **ցուցանիշների երկար ժամանակային շարքերի** վրա, ցուցանիշների անվանումներով և
նկարագրություններով հայերեն, անգլերեն և ռուսերեն։

| | |
|---|---|
| Ամփոփագրեր | 3 175 հայերեն (2013-06-04 … 2026-07-20), որից 3 164-ը՝ օրական ամփոփագրեր. 3 111 հրապարակում old.police.am-ից և 64-ը՝ police.mia.gov.am-ից. 1 787 ռուսերեն և 1 781 անգլերեն թարգմանություն |
| Դիտարկումներ | ~76 000 արժեք 266 ցուցանիշի համար (հանցագործության տեսակ × չափում, ընդհանուր թվեր, անձինք, ՃՏՊ) |
| Հանցագործությունների տեսակներ | 167 տեսակ 19 խմբում՝ հիերարխիայով, որը թույլ է տալիս շարքերը պահպանել ձևակերպումների փոփոխության դեպքում |
| Դուրսբերում | վիճակագրական նախադասությունների թվերի 99,0 %-ը վերածված է դիտարկումների, մնացածը պահպանված է վերանայման համար |

## Արագ մեկնարկ

```bash
make install            # վիրտուալ միջավայր և փաթեթ (uv-ով, եթե առկա է)
make download           # վերջին հրապարակված բազան, եթե կա տվյալների թողարկում
# կամ ամբողջը կառուցել աղբյուր կայքից.
make all INSECURE=1     # catalog, fetch, build, docs (INSECURE. old.police.am-ի վկայականի ժամկետն անցել է)
make lab                # օրինակներով տետրերը JupyterLab-ում (առաջին անգամ Jupyter-ը տեղադրվում է .venv-ում)
```

```sql
-- ՃՏՊ-ում զոհվածներն ըստ տարիների և ամփոփագրերով ընդգրկված օրերի թիվը
SELECT year, value, days_covered, value_per_day
FROM v_annual_indicator WHERE indicator_code = 'rta.killed.count' ORDER BY year;

-- բացահայտված գողություններն ըստ ամիսների՝ բոլոր ձևակերպումներով (գողություն, անձնական ունեցվածքի գողություն, …)
SELECT month, value, days_covered, name_hy
FROM v_crime_series_monthly WHERE series_code = 'theft' AND measure = 'solved' ORDER BY month;
```

## Փաստաթղթեր

| | Հայերեն | English | Русский |
|---|---|---|---|
| Աղբյուր, հավաքում, լեզուներ | [sources](docs/hy/sources.md) | [sources](docs/en/sources.md) | [sources](docs/ru/sources.md) |
| Ինչպես են թվերը դուրս բերվում տեքստերից | [methodology](docs/hy/methodology.md) | [methodology](docs/en/methodology.md) | [methodology](docs/ru/methodology.md) |
| Բազայի կառուցվածք, դիտումներ, օրինակներ | [database](docs/hy/database.md) | [database](docs/en/database.md) | [database](docs/ru/database.md) |
| Ցուցանիշներ և հանցագործությունների տեսակներ (ավտոմատ) | [indicators](docs/hy/indicators.md) | [indicators](docs/en/indicators.md) | [indicators](docs/ru/indicators.md) |
| Տվյալների որակ և սահմանափակումներ | [data quality](docs/hy/data_quality.md) | [data quality](docs/en/data_quality.md) | [data quality](docs/ru/data_quality.md) |
| Ընդգրկում ըստ տարիների, ստուգումներ (ավտոմատ) | [coverage](docs/hy/coverage.md) | [coverage](docs/en/coverage.md) | [coverage](docs/ru/coverage.md) |
| Թարմացում և սպասարկում | [maintenance](docs/hy/maintenance.md) | [maintenance](docs/en/maintenance.md) | [maintenance](docs/ru/maintenance.md) |

Բոլոր աղյուսակներն ու սյունակները. [տվյալների բառարան](docs/data_dictionary.md) (անգլերեն, ստեղծվում է բազայում
պահվող մեկնաբանություններից)։

## Օրինակներով տետրեր

Jupyter տետրեր՝ հարցումների, աղյուսակների և գծապատկերների օրինակներով, հայերեն, անգլերեն և ռուսերեն։ Դրանք պահվում
են արդյունքների հետ միասին, ուստի կարելի է կարդալ հենց GitHub-ում. `make lab` հրամանը բացում է դրանք JupyterLab-ում՝
ինտերակտիվ աշխատանքի համար ([տետրերի ցանկը](notebooks/README.md))։

| | Հայերեն | English | Русский |
|---|---|---|---|
| Բազան՝ աղյուսակներ, դիտումներ, ցուցանիշներ, շարքեր, արտահանում | [01_quickstart](notebooks/hy/01_quickstart.ipynb) | [01_quickstart](notebooks/en/01_quickstart.ipynb) | [01_quickstart](notebooks/ru/01_quickstart.ipynb) |
| Հանցագործությունների տեսակներ և խմբեր, երկար շարքեր, ձևակերպումներ, չափումներ | [02_crime](notebooks/hy/02_crime.ipynb) | [02_crime](notebooks/en/02_crime.ipynb) | [02_crime](notebooks/ru/02_crime.ipynb) |
| ՃՏՊ-ներ և տուժածներ, սեզոնայնություն, հետախուզվողներ և անհետ կորածներ | [03_road_traffic](notebooks/hy/03_road_traffic.ipynb) | [03_road_traffic](notebooks/en/03_road_traffic.ipynb) | [03_road_traffic](notebooks/ru/03_road_traffic.ipynb) |
| Տեքստեր երեք լեզվով, որոնում, երկու աղբյուր կայքերը, օրացույցի ընդգրկում, որակի ստուգումներ | [04_texts_quality](notebooks/hy/04_texts_quality.ipynb) | [04_texts_quality](notebooks/en/04_texts_quality.ipynb) | [04_texts_quality](notebooks/ru/04_texts_quality.ipynb) |

## Պաստառներ

Ինֆոգրաֆիկական պաստառներ ոստիկանության բացահայտած հանցագործությունների մասին. երեք ձևավորում՝ հայերեն, ռուսերեն և
անգլերեն (A3, PNG)՝ [պաստառներ](posters/README.md)։ Դրանք ստեղծվում են `src/police_reports/posters/` պանակից
`make posters` հրամանով։

## Պահոցի կառուցվածքը

```
src/police_reports/   Python փաթեթ
  catalog.py            ամփոփագրերի ցանկերի շրջանցում (hy, ru, en) -> data/catalog/reports.json
  fetch.py              ամփոփագրերի էջերի ներբեռնում -> data/raw/reports/<lang>/<slug>.html.gz
  mia.py                նոր կայքը՝ police.mia.gov.am (JSON API). կատալոգ և ներբեռնում -> data/catalog/mia_reports.json, data/raw/mia/
  parsers/              ցանկերի և ամփոփագրերի HTML, նոր կայքի JSON, նախադասություններ, բաժիններ, ժամանակահատվածներ
  extract.py            թվեր հայերեն տեքստից (դիտարկումներ)
  reference.py          հանցագործությունների խմբեր և տեսակներ (hy/en/ru)՝ հայերեն ձևակերպումների բառարանով
  build.py              DuckDB բազա
  docs.py               ավտոմատ ստեղծվող փաստաթղթեր
  release.py            տվյալների թողարկումներ GitHub-ում (pack, publish, download)
  notebooks/            օրինակներով տետրերի բջիջները (տեքստը՝ en / hy / ru, ընդհանուր կոդ)
  posters/              պաստառների թվերը, տեքստերը (hy / ru / en) և ձևավորումները
sql/                  schema.sql (աղյուսակներ և մեկնաբանություններ), views.sql, qc.sql (որակի ստուգումներ)
data/catalog/         ամփոփագրերի ցանկ և ներբեռնման մատյան (git-ում)
data/raw/, data/*.duckdb  սկզբնական էջեր և բազա (git-ում չեն, հրապարակվում են որպես թողարկման ֆայլեր)
docs/                 փաստաթղթեր en / hy / ru
notebooks/            օրինակներով տետրեր en / hy / ru (ստեղծվում են ավտոմատ, պահվում են արդյունքներով)
posters/              ինֆոգրաֆիկական պաստառներ hy / ru / en (ստեղծվում են ավտոմատ. PNG, սկզբնական էջեր, թվեր)
tests/                թեստեր (pytest)
```

## Լիցենզիա և աղբյուրի հղում

Սկզբնական տեքստերը հրապարակել է ՀՀ ոստիկանությունը։ Պահոցի կոդը բաց է. տվյալներն օգտագործելիս հղում կատարեք
աղբյուրներին (old.police.am, police.mia.gov.am) և այս պահոցին։ Թվերը մամուլի օրական ամփոփագրերի օպերատիվ տվյալներ են, ոչ թե
հանցավորության պաշտոնական վիճակագրություն. եզրակացություններ անելուց առաջ կարդացեք [տվյալների
որակը](docs/hy/data_quality.md)։
