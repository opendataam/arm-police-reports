"""Notebook 01: what is in the database and how to query it."""

from .cells import Notebook, code, md

NOTEBOOK = Notebook(
    name="01_quickstart",
    title={
        "en": "Getting started with the database",
        "hy": "Տվյալների բազա. արագ մեկնարկ",
        "ru": "База данных: быстрый старт",
    },
    intro=md(
        en="""
        The daily operational summaries of the Police of Armenia (old.police.am and police.mia.gov.am, June 2013 –
        July 2026) are collected in one DuckDB file. This notebook connects to it and shows what is inside: tables and
        views with their descriptions, the key figures of every summary, indicators with names in three languages,
        annual and monthly series, and export to files.

        The figures are operational data from press summaries, not official crime statistics.
        """,
        hy="""
        ՀՀ ոստիկանության օպերատիվ իրավիճակի օրական ամփոփագրերը (old.police.am և police.mia.gov.am, 2013 թ. հունիս –
        2026 թ. հուլիս) հավաքված են մեկ DuckDB ֆայլում։ Այս տետրը միանում է բազային և ցույց տալիս դրա բովանդակությունը՝
        աղյուսակներն ու դիտումներն իրենց նկարագրություններով, յուրաքանչյուր ամփոփագրի հիմնական թվերը, ցուցանիշները՝
        երեք լեզվով անվանումներով, տարեկան և ամսական շարքերը, ինչպես նաև արտահանումը ֆայլերի մեջ։

        Թվերը մամուլի ամփոփագրերի օպերատիվ տվյալներ են, ոչ թե հանցավորության պաշտոնական վիճակագրություն։
        """,
        ru="""
        Ежедневные сводки оперативной обстановки Полиции Армении (old.police.am и police.mia.gov.am, июнь 2013 –
        июль 2026) собраны в один файл DuckDB. Эта тетрадка подключается к базе и показывает, что в ней есть: таблицы и представления с
        описаниями, ключевые числа каждой сводки, показатели с названиями на трёх языках, годовые и месячные ряды,
        экспорт в файлы.

        Числа — оперативные данные из сводок для прессы, а не официальная статистика преступности.
        """,
    ),
    cells=(
        md(
            en="""
            ## What was built

            `meta_build` records the two source sites, the build time and the number of reports taken from each site.
            """,
            hy="""
            ## Ինչ է կառուցվել

            `meta_build` աղյուսակում գրանցված են երկու աղբյուր կայքերը, կառուցման ժամանակը և յուրաքանչյուր կայքից վերցված
            ամփոփագրերի թիվը։
            """,
            ru="""
            ## Что собрано

            В `meta_build` записаны оба сайта-источника, время сборки и число сводок, взятых с каждого сайта.
            """,
        ),
        code('''
            q("SELECT key, value FROM meta_build")
        '''),
        md(
            en="""
            ## Tables and views

            Every table, view and column has a description stored in the database itself (`COMMENT ON`), so the
            catalog can be read with a query. The descriptions are in English.
            """,
            hy="""
            ## Աղյուսակներ և դիտումներ

            Յուրաքանչյուր աղյուսակ, դիտում և սյունակ ունի նկարագրություն, որը պահվում է հենց բազայում
            (`COMMENT ON`), ուստի կատալոգը կարելի է կարդալ հարցումով։ Նկարագրությունները անգլերեն են։
            """,
            ru="""
            ## Таблицы и представления

            У каждой таблицы, представления и столбца есть описание, которое хранится в самой базе (`COMMENT ON`),
            поэтому каталог можно прочитать запросом. Описания — на английском.
            """,
        ),
        code('''
            q("""
                SELECT table_name AS name, 'table' AS kind, estimated_size AS n_rows, comment FROM duckdb_tables()
                UNION ALL
                SELECT view_name, 'view', NULL, comment FROM duckdb_views() WHERE NOT internal
                ORDER BY kind, name
            """)
        '''),
        md(
            en="The columns of one table, here `report`:",
            hy="Մեկ աղյուսակի սյունակները, այստեղ՝ `report`.",
            ru="Столбцы одной таблицы, здесь — `report`:",
        ),
        code('''
            q("""
                SELECT column_name, data_type, comment
                FROM duckdb_columns() WHERE table_name = $table ORDER BY column_index
            """, table="report")
        '''),
        md(
            en="""
            ## Reports

            `report` has one row per report. `source` names the site it was taken from: the archive of old.police.am
            (June 2013 – April 2026) or the news of police.mia.gov.am (the summaries that the old site does not have, up
            to July 2026). A daily summary covers the period from `period_start` to `period_end`: one day on ordinary
            days, three days in a Monday summary (Friday to Monday).
            """,
            hy="""
            ## Ամփոփագրեր

            `report` աղյուսակում յուրաքանչյուր ամփոփագրի համար կա մեկ տող։ `source` սյունակը ցույց է տալիս կայքը,
            որտեղից այն վերցվել է՝ old.police.am-ի արխիվը (2013 թ. հունիս – 2026 թ. ապրիլ) կամ police.mia.gov.am-ի
            նորությունները (այն ամփոփագրերը, որոնք հին կայքում չկան՝ մինչև 2026 թ. հուլիս)։ Օրական ամփոփագիրն
            ընդգրկում է `period_start`-ից `period_end` ժամանակահատվածը՝ սովորական օրերին մեկ օր, երկուշաբթի օրվա
            ամփոփագրում՝ երեք օր (ուրբաթից երկուշաբթի)։
            """,
            ru="""
            ## Сводки

            В `report` — одна строка на сводку. `source` называет сайт, с которого она взята: архив old.police.am
            (июнь 2013 – апрель 2026) или новости police.mia.gov.am (сводки, которых нет на старом сайте, до июля
            2026). Ежедневная сводка охватывает период от `period_start` до `period_end`: один день в обычные дни, три
            дня в сводке понедельника (с пятницы по понедельник).
            """,
        ),
        code('''
            q("""
                SELECT report_id, source, published_at, report_type, template, period_start, period_end, period_days,
                       has_ru, has_en, n_observations
                FROM report ORDER BY published_at DESC LIMIT 5
            """)
        '''),
        md(
            en="""
            Reports by site. A summary published on both sites is loaded once; its second publication is kept in
            `report_copy` (see [Texts, languages, coverage and data quality](04_texts_quality.ipynb)).
            """,
            hy="""
            Ամփոփագրերն ըստ կայքերի։ Երկու կայքում էլ հրապարակված ամփոփագիրը բեռնվում է մեկ անգամ, իսկ դրա երկրորդ
            հրապարակումը պահվում է `report_copy` աղյուսակում (տե՛ս
            [Տեքստեր, լեզուներ, ընդգրկում և տվյալների որակ](04_texts_quality.ipynb))։
            """,
            ru="""
            Сводки по сайтам. Сводка, опубликованная на обоих сайтах, загружается один раз; её вторая публикация
            хранится в `report_copy` (см. [Тексты, языки, охват и качество данных](04_texts_quality.ipynb)).
            """,
        ),
        code('''
            q("""
                SELECT source, count(*) AS reports, count(*) FILTER (WHERE report_type = 'daily_summary') AS daily_summaries,
                       min(published_at)::DATE AS first_published, max(published_at)::DATE AS last_published,
                       min(period_end) AS first_period_end, max(period_end) AS last_period_end
                FROM report GROUP BY ALL ORDER BY first_published
            """)
        '''),
        md(
            en="""
            The wording of the summaries changed twice, so three text templates are recognised (`t2013`, `t2018`,
            `t2025`). Publications per year by template, with DuckDB's `PIVOT`:
            """,
            hy="""
            Ամփոփագրերի ձևակերպումը փոխվել է երկու անգամ, ուստի տարբերակվում է տեքստի երեք կաղապար (`t2013`,
            `t2018`, `t2025`)։ Հրապարակումներն ըստ տարիների և կաղապարների՝ DuckDB-ի `PIVOT`-ի միջոցով.
            """,
            ru="""
            Формулировки сводок менялись дважды, поэтому различаются три шаблона текста (`t2013`, `t2018`, `t2025`).
            Публикации по годам и шаблонам с помощью `PIVOT` в DuckDB:
            """,
        ),
        code('''
            q("""
                PIVOT (SELECT year(published_at) AS year, coalesce(template, report_type) AS template FROM report)
                ON template USING count(*) GROUP BY year ORDER BY year
            """)
        '''),
        md(
            en="""
            ## Key figures of every summary

            `v_daily_summary` has one row per daily summary: the total of solved crimes (published since 2018), road
            traffic accidents with persons killed and injured, wanted and missing persons found.
            """,
            hy="""
            ## Յուրաքանչյուր ամփոփագրի հիմնական թվերը

            `v_daily_summary` դիտումում յուրաքանչյուր օրական ամփոփագրի համար կա մեկ տող՝ բացահայտված
            հանցագործությունների ընդհանուր թիվը (հրապարակվում է 2018 թ.-ից), ճանապարհատրանսպորտային պատահարները՝
            զոհվածներով և վիրավորներով, հայտնաբերված հետախուզվողներն ու անհետ կորածները։
            """,
            ru="""
            ## Ключевые числа каждой сводки

            В `v_daily_summary` — одна строка на ежедневную сводку: общее число раскрытых преступлений (публикуется с
            2018 года), ДТП с погибшими и ранеными, найденные разыскиваемые и пропавшие без вести.
            """,
        ),
        code('''
            q("""
                SELECT period_start, period_end, period_days, total_solved, total_solved_prev,
                       rta_accidents, rta_killed, rta_injured, wanted_found, wanted_surrendered, missing_found
                FROM v_daily_summary ORDER BY period_end DESC LIMIT 10
            """)
        '''),
        md(
            en="""
            ## Indicators

            Everything that has a value is an indicator, `<group>.<item>.<measure>`: 258 crime indicators (crime type ×
            measure) and 8 others. Names and descriptions are stored in Armenian, English and Russian
            (`name_hy`, `name_en`, `name_ru`).
            """,
            hy="""
            ## Ցուցանիշներ

            Այն ամենը, ինչ ունի արժեք, ցուցանիշ է՝ `<խումբ>.<տարր>.<չափում>` կոդով. հանցագործությունների 258 ցուցանիշ
            (տեսակ × չափում) և 8 այլ ցուցանիշ։ Անվանումները և նկարագրությունները պահվում են հայերեն, անգլերեն և
            ռուսերեն (`name_hy`, `name_en`, `name_ru`)։
            """,
            ru="""
            ## Показатели

            Всё, у чего есть значение, — показатель с кодом `<группа>.<элемент>.<мера>`: 258 показатель преступлений
            (вид × мера) и 8 прочих. Названия и описания хранятся на армянском, английском и русском
            (`name_hy`, `name_en`, `name_ru`).
            """,
        ),
        code('''
            q("""
                SELECT indicator_code, name_@LANG@ AS name, unit, first_date, last_date, n_reports
                FROM dim_indicator WHERE indicator_group <> 'crime' ORDER BY sort_order
            """)
        '''),
        code('''
            q("""
                SELECT indicator_group, measure, count(*) AS indicators, min(first_date) AS first_date, max(last_date) AS last_date
                FROM dim_indicator GROUP BY ALL ORDER BY ALL
            """)
        '''),
        md(
            en="Crime types in the three languages:",
            hy="Հանցագործությունների տեսակները երեք լեզվով.",
            ru="Виды преступлений на трёх языках:",
        ),
        code('''
            q("SELECT crime_code, name_hy, name_en, name_ru FROM dim_crime_type ORDER BY sort_order LIMIT 10")
        '''),
        md(
            en="""
            ## Observations

            `fact_observation` holds one row per value extracted from the text. `v_observation` adds the names and
            the source sentence, so every number can be checked against the summary it comes from. Below: all
            observations of the latest summary.
            """,
            hy="""
            ## Դիտարկումներ

            `fact_observation` աղյուսակում տեքստից դուրս բերված յուրաքանչյուր արժեքի համար կա մեկ տող։
            `v_observation` դիտումն ավելացնում է անվանումները և սկզբնական նախադասությունը, ուստի յուրաքանչյուր թիվ
            կարելի է համեմատել այն ամփոփագրի հետ, որից այն վերցված է։ Ստորև՝ վերջին ամփոփագրի բոլոր դիտարկումները։
            """,
            ru="""
            ## Наблюдения

            В `fact_observation` — одна строка на каждое значение, извлечённое из текста. `v_observation` добавляет
            названия и исходное предложение, так что любое число можно сверить со сводкой, из которой оно взято. Ниже —
            все наблюдения последней сводки.
            """,
        ),
        code('''
            q("""
                SELECT sentence_no, indicator_@LANG@ AS indicator, value, is_implicit, phrase_hy
                FROM v_observation WHERE report_id = (SELECT max(report_id) FROM report)
                ORDER BY sentence_no, item_no
            """)
        '''),
        md(
            en="""
            ## Annual series

            `v_annual_indicator` sums every indicator by the year of `period_end` and gives `days_covered`, the
            number of days covered by the summaries of that year. The summaries start in June 2013 and stop in July
            2026, and some days are missing in between, so compare years by `value_per_day`, not by `value`.
            """,
            hy="""
            ## Տարեկան շարքեր

            `v_annual_indicator` դիտումը գումարում է յուրաքանչյուր ցուցանիշն ըստ `period_end`-ի տարվա և տալիս
            `days_covered`՝ տվյալ տարվա ամփոփագրերով ընդգրկված օրերի թիվը։ Ամփոփագրերը սկսվում են 2013 թ. հունիսից և
            ավարտվում 2026 թ. հուլիսին, իսկ միջանկյալ որոշ օրեր բացակայում են, ուստի տարիները համեմատեք
            `value_per_day`-ով, ոչ թե `value`-ով։
            """,
            ru="""
            ## Годовые ряды

            `v_annual_indicator` суммирует каждый показатель по году `period_end` и даёт `days_covered` — число дней,
            покрытых сводками этого года. Сводки начинаются в июне 2013 и заканчиваются в июле 2026, а часть дней
            между ними пропущена, поэтому сравнивайте годы по `value_per_day`, а не по `value`.
            """,
        ),
        code('''
            q("""
                SELECT year, value, days_covered, value_per_day, name_@LANG@ AS name
                FROM v_annual_indicator WHERE indicator_code = 'rta.killed.count' ORDER BY year
            """)
        '''),
        md(
            en="Several indicators side by side (pandas `pivot`):",
            hy="Մի քանի ցուցանիշ կողք կողքի (pandas-ի `pivot`).",
            ru="Несколько показателей рядом (`pivot` в pandas):",
        ),
        code('''
            annual = q("""
                SELECT year, days_covered, indicator_code, value
                FROM v_annual_indicator WHERE indicator_group IN ('total', 'rta', 'persons')
            """)
            annual.pivot(index=["year", "days_covered"], columns="indicator_code", values="value").astype("Int64")
        '''),
        md(
            en="""
            ## Monthly series and a first chart

            `v_monthly_indicator` works the same way by month. The chart shows the total of solved crimes per covered
            day. "Solved" counts what the police detected in the period, so the series measures police activity and
            reporting practice rather than the level of crime.
            """,
            hy="""
            ## Ամսական շարքեր և առաջին գծապատկերը

            `v_monthly_indicator` դիտումը նույն կերպ աշխատում է ըստ ամիսների։ Գծապատկերը ցույց է տալիս բացահայտված
            հանցագործությունների ընդհանուր թիվը մեկ ընդգրկված օրվա հաշվով։ «Բացահայտված» նշանակում է այն, ինչ
            ոստիկանությունը հայտնաբերել է տվյալ ժամանակահատվածում, ուստի շարքը չափում է ոստիկանության գործունեությունը
            և հաշվետվության պրակտիկան, ոչ թե հանցավորության մակարդակը։
            """,
            ru="""
            ## Месячные ряды и первый график

            `v_monthly_indicator` устроено так же, но по месяцам. На графике — общее число раскрытых преступлений в
            расчёте на покрытый день. «Раскрыто» — это то, что полиция выявила за период, поэтому ряд измеряет
            активность полиции и практику отчётности, а не уровень преступности.
            """,
        ),
        code('''
            monthly = q("""
                SELECT month, value, n_reports, days_covered, value_per_day
                FROM v_monthly_indicator
                WHERE indicator_code = 'total.all.solved' AND month >= DATE '2018-07-01' ORDER BY month
            """)

            fig, ax = plt.subplots()
            ax.plot(monthly["month"], monthly["value_per_day"])
            ax.set_ylim(0)
            ax.set_title("⟦Crimes solved per day covered by the summaries, by month¦Բացահայտված հանցագործությունները մեկ ընդգրկված օրվա հաշվով՝ ըստ ամիսների¦Раскрытые преступления в расчёте на покрытый день, по месяцам⟧")
            plt.show()

            monthly.tail()
        '''),
        md(
            en="""
            ## Export

            Any query can be written to CSV or Parquet with `COPY`, and a Parquet file can be queried in place. The
            data release also carries a Parquet export of every table and view (`police_reports-parquet.zip`).
            """,
            hy="""
            ## Արտահանում

            Ցանկացած հարցման արդյունք կարելի է `COPY` հրամանով գրել CSV կամ Parquet ֆայլում, իսկ Parquet ֆայլին կարելի է
            հարցում անել անմիջապես։ Տվյալների թողարկումը ներառում է նաև բոլոր աղյուսակների և դիտումների Parquet
            արտահանումը (`police_reports-parquet.zip`)։
            """,
            ru="""
            ## Экспорт

            Результат любого запроса можно записать в CSV или Parquet командой `COPY`, а к файлу Parquet — обращаться
            запросом напрямую. В релиз данных входит и выгрузка всех таблиц и представлений в Parquet
            (`police_reports-parquet.zip`).
            """,
        ),
        code('''
            import tempfile

            out = Path(tempfile.mkdtemp())
            con.execute(f"COPY (SELECT * FROM v_daily_summary ORDER BY period_end) TO '{out / 'daily_summary.csv'}' (HEADER)")
            con.execute(f"COPY (SELECT * FROM v_monthly_indicator ORDER BY month, indicator_code) TO '{out / 'monthly_indicator.parquet'}' (FORMAT parquet)")

            for file in sorted(out.iterdir()):
                print(f"{file.name}: {file.stat().st_size / 1024:,.0f} KB")

            duckdb.sql(f"SELECT count(*) AS n_rows, min(month) AS first_month, max(month) AS last_month FROM '{out / 'monthly_indicator.parquet'}'").df()
        '''),
        md(
            en="""
            Without Python, the same file opens in the DuckDB command line: `duckdb -readonly data/police_reports.duckdb`.
            """,
            hy="""
            Առանց Python-ի նույն ֆայլը բացվում է DuckDB-ի հրամանային տողում՝ `duckdb -readonly data/police_reports.duckdb`։
            """,
            ru="""
            Без Python тот же файл открывается в командной строке DuckDB: `duckdb -readonly data/police_reports.duckdb`.
            """,
        ),
    ),
)
