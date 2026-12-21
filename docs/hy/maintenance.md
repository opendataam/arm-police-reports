# Սպասարկում

[English](../en/maintenance.md) · [Հայերեն](../hy/maintenance.md) · [Русский](../ru/maintenance.md)

## Տեղադրում

Python 3.10+։

```bash
make install        # ստեղծում է .venv (uv-ով, եթե առկա է) և տեղադրում փաթեթը dev կախվածություններով
make install EXTRAS=dev,notebook   # նաև JupyterLab, pandas, matplotlib (`make lab`-ը դա անում է առաջին գործարկման ժամանակ)
make help           # բոլոր թիրախները
```

## Տվյալների թարմացում

```bash
make update SOURCE=mia   # միայն նոր կայքը. նորությունների ցանկ (առաջին 3 էջերը) + որոնում -> fetch -> build -> docs
make update INSECURE=1   # երկու կայքերը. ցանկի առաջին 3 էջերը (նոր ամփոփագրեր) -> fetch -> build -> docs
make all INSECURE=1      # երկու կայքերի ցանկերի բոլոր էջերի ամբողջական շրջանցում -> fetch -> build -> docs
```

`INSECURE=1`-ը (կամ `--insecure`, կամ `POLICE_REPORTS_INSECURE=1`) անջատում է TLS ստուգումը. դա անհրաժեշտ է, քանի
դեռ old.police.am-ի վկայականի ժամկետն անցած է (տե՛ս [աղբյուր](sources.md))։ Առանց այդ դրոշի հավաքիչը ստուգում է
վկայականները։

`SOURCE=mia`-ն (CLI-ում՝ `--source mia`) կարդում է միայն նոր կայքը՝ police.mia.gov.am, `SOURCE=old`-ը՝ միայն
old.police.am-ը. առանց դրա կարդացվում են երկուսն էլ։ Հին կայքը 2026 թ. ապրիլից չի թարմացվում, ուստի սովորական
թարմացումը `make update SOURCE=mia`-ն է. `INSECURE` դրան պետք չէ, և այն նոր կայքի վրա երբեք չի ազդում։ Նոր կայքում
վերջին ամփոփագիրը հրապարակվել է 2026-07-20-ին. եթե ամփոփագրերը վերադառնան այլ վերնագրով, փոխեք `MIA_TITLE_MARK` և
`MIA_SEARCH_QUERY` արժեքները `src/police_reports/config.py` ֆայլում։

Ներբեռնվում են միայն բացակայող էջերը. `fetch --force`-ը ամեն ինչ ներբեռնում է նորից։ `build`-ը միշտ վերակառուցում է
բազան սկզբնական էջերից (մոտ 20 վայրկյան) `data/police_reports.building.duckdb` ֆայլում և բազան փոխարինում է միայն
հաջող ավարտից հետո։

CLI հրամաններ (`python -m police_reports <հրաման>`). `catalog`, `fetch`, `build`, `docs`, `notebooks`, `posters`, `all`, `pack`,
`release`, `download`։

## Դուրսբերման բարելավում

1. Կառուցեք բազան և նայեք, թե ինչը չի ճանաչվել.
   ```sql
   SELECT * FROM qc_unparsed_top LIMIT 50;
   SELECT alias_hy, crime_code, n_used FROM dim_crime_alias WHERE match_kind = 'keyword' ORDER BY n_used DESC;
   ```
2. `src/police_reports/reference.py`-ում ավելացրեք կաղապար առկա տեսակին կամ նոր տեսակ՝ հայերեն, անգլերեն և ռուսերեն
   անվանումներով (`T(code, parent, group, hy, en, ru, *patterns)`)։ Կաղապարը պետք է համընկնի ամբողջ մաքրված
   արտահայտության հետ. ձևակերպման ներսում օգտագործեք `W` (չի անցնում ստորակետի և շաղկապի վրայով), իսկ `WC`-ն՝ միայն
   երկու ֆիքսված բառերի միջև։
3. `make build test docs`. ստուգեք, որ `unparsed_share`-ը չի աճել, իսկ նոր ձևակերպումը հայտնվել է
   `dim_crime_alias`-ում։

Դուրսբերման կանոնները (նախադասությունների նոր ձևեր) `src/police_reports/extract.py`-ում են. նախ այդ նախադասությամբ
թեստ ավելացրեք `tests/test_extract.py`-ում։

## Թեստեր և lint

```bash
make test     # վերլուծիչներ, դուրսբերում իրական նախադասությունների վրա, բազայի ստուգումներ (բաց են թողնվում առանց բազայի), փաստաթղթեր
make lint     # ruff
```

Փաստաթղթերի թեստերը ստուգում են, որ յուրաքանչյուր փաստաթուղթ առկա է անգլերեն, հայերեն և ռուսերեն, և որ հարաբերական
հղումները գործում են։

## Ավտոմատ ստեղծվող ֆայլեր

`make docs`-ը վերստեղծում է `docs/data_dictionary.md`-ը (բազայի մեկնաբանություններից) և `docs/<lang>/indicators.md`,
`docs/<lang>/coverage.md` ֆայլերը։ Աղյուսակների և սյունակների մեկնաբանությունները խմբագրվում են `sql/schema.sql`,
`sql/views.sql`, `sql/qc.sql` ֆայլերում, տեսակների և ցուցանիշների անվանումները՝ `reference.py`-ում։

`make notebooks`-ը վերստեղծում է [օրինակներով տետրերը](../../notebooks/README.md)՝ `notebooks/<lang>/*.ipynb` և
`notebooks/README.md`, `src/police_reports/notebooks/` պանակից (մեկ մոդուլ յուրաքանչյուր տետրի համար. բջիջների տեքստը
երեք լեզվով, կոդը՝ ընդհանուր բոլորի համար) և կատարում դրանք `data/police_reports.duckdb` բազայի վրա, ուստի git-ում
պահվող ֆայլերը պարունակում են աղյուսակներն ու գծապատկերները։ Դա տևում է մոտ կես րոպե. կատարեք `make build`-ից հետո։

`make posters`-ը վերստեղծում է [պաստառները](../../posters/README.md)՝ `posters/html/<design>-<lang>.html` էջերը,
`posters/<design>-<lang>.png` PNG ֆայլերը և `posters/README.md`-ն՝ `src/police_reports/posters/` պանակից և
`posters/data.json`-ում պահված թվերից։ Պետք են Chrome կամ Chromium (`POLICE_REPORTS_CHROME=<ուղի>`-ն ընտրում է
ծրագիրը) և Google Fonts-ի հասանելիություն։ `make posters POSTER_FLAGS=--from-db`-ն նախ թվերը կարդում է բազայից.
պաստառների տեքստերում թվեր են նշված, ուստի հրամանը կանգ է առնում, եթե դրանցից որևէ մեկն այլևս չի համապատասխանում
տվյալներին. այդ դեպքում թարմացրեք `texts.py`-ն։ `POSTER_FLAGS=--no-render`-ը գրում է միայն էջերը։
`POSTER_FLAGS=--print`-ը գրում է նաև տպագրության ֆայլերը `posters/print/` պանակում. A3 չափի վեկտորային PDF, PDF՝
յուրաքանչյուր կողմից 3 մմ կտրման պաշարով (`-bleed.pdf`՝ թերթը կտրող տպարանի համար) և PNG՝ 300 dpi։

`make lab`-ը բացում է տետրերը JupyterLab-ում՝ ինտերակտիվ աշխատանքի համար. `make lab NB=notebooks/hy/02_crime.ipynb`-ը
բացում է մեկ տետր, `LAB_FLAGS=--no-browser`-ը JupyterLab-ին փոխանցում է պարամետրեր։ JupyterLab-ը ձեր գործարկածը
պահում է `.ipynb` ֆայլերում. `make notebooks`-ը դրանք վերադարձնում է ստեղծված վիճակին, ուստի մշտական փոփոխությունները
կատարվում են սկզբնական մոդուլներում։ Տետրերի թեստերը ստուգում են, որ ֆայլերը համապատասխանում են իրենց աղբյուրին, և,
եթե բազան ու Jupyter-ը տեղադրված են, կատարում են անգլերեն տետրերը։

## Տվյալների թողարկումներ

Բազան և սկզբնական էջերը git-ում չեն պահվում (`data/catalog/`-ը պահվում է)։ Պատկերները հրապարակվում են որպես GitHub
թողարկումներ՝ `data-YYYY-MM-DD`, `police_reports.duckdb.xz`, `police_reports-parquet.zip`, `police_reports-raw.tar.xz`
և `SHA256SUMS` ֆայլերով.

```bash
make pack        # ֆայլերը հավաքել data/release/<tag>/-ում (միայն տեղային)
make release     # հավաքել և հրապարակել `gh release create`-ով (անհրաժեշտ է մաքուր, remote ուղարկված ծառ)
make download    # ներբեռնել և ստուգել վերջին բազան data/-ում
```

## `data/`-ի կառուցվածքը

```
data/catalog/reports.json      ամփոփագրերի ցանկը բոլոր լեզուներով (git-ում)
data/catalog/fetched.json      ներբեռնման մատյան. կարգավիճակ, չափ, SHA-256, ժամ (git-ում)
data/catalog/mia_reports.json  նոր կայքի ամփոփագրերը՝ բոլոր լեզուներով (git-ում)
data/catalog/mia_fetched.json  նոր կայքի ներբեռնման մատյան (git-ում)
data/raw/list/<lang>/          ցանկի էջեր (gzip)
data/raw/reports/<lang>/       ամփոփագրերի էջեր (gzip)
data/raw/mia/list/, search/    նոր կայքի նորությունների ցանկի և որոնման պատասխաններ, JSON (gzip)
data/raw/mia/articles/<lang>/  նոր կայքի հոդվածներ, JSON (gzip)
data/police_reports.duckdb     տվյալների բազա
data/release/                  թողարկման ֆայլեր
```
