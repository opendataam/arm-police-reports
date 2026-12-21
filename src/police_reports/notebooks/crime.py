"""Notebook 02: crime types, groups, long series across changes of wording."""

from .cells import Notebook, code, md

NOTEBOOK = Notebook(
    name="02_crime",
    title={
        "en": "Crime types and long series",
        "hy": "Հանցագործությունների տեսակներ և երկար շարքեր",
        "ru": "Виды преступлений и длинные ряды",
    },
    intro=md(
        en="""
        The summaries name the crimes solved in the period by type: 167 types in 19 groups. This notebook shows how to
        find a type, rank types and groups, build long series when the wording changed, and read the measures
        (registered, solved, solved but committed earlier, lower bounds).

        "Solved" counts crimes detected or solved by the police in the period. Types that the police find themselves
        (drugs, weapons, driving without a licence) depend on police activity, and a type can appear or disappear
        when the law or the wording of the summaries changes.
        """,
        hy="""
        Ամփոփագրերում ժամանակահատվածում բացահայտված հանցագործությունները նշվում են ըստ տեսակների՝ 167 տեսակ 19
        խմբում։ Այս տետրը ցույց է տալիս, թե ինչպես գտնել տեսակը, դասակարգել տեսակներն ու խմբերը, կառուցել երկար
        շարքեր, երբ ձևակերպումը փոխվել է, և ինչպես հասկանալ չափումները (արձանագրված, բացահայտված, բացահայտված՝
        նախկինում կատարված, ստորին սահմաններ)։

        «Բացահայտված» նշանակում է ժամանակահատվածում ոստիկանության հայտնաբերած կամ բացահայտած հանցագործությունները։
        Այն տեսակները, որոնք ոստիկանությունն ինքն է հայտնաբերում (թմրամիջոցներ, զենք, առանց իրավունքի մեքենա վարելը),
        կախված են ոստիկանության գործունեությունից, իսկ տեսակը կարող է հայտնվել կամ անհետանալ, երբ փոխվում է օրենքը
        կամ ամփոփագրերի ձևակերպումը։
        """,
        ru="""
        В сводках раскрытые за период преступления названы по видам: 167 видов в 19 группах. Эта тетрадка показывает,
        как найти вид, ранжировать виды и группы, строить длинные ряды при смене формулировок и как читать меры
        (зарегистрировано, раскрыто, раскрыто из ранее совершённых, нижние границы).

        «Раскрыто» — это преступления, выявленные или раскрытые полицией за период. Виды, которые полиция находит сама
        (наркотики, оружие, вождение без прав), зависят от активности полиции, а вид может появиться или исчезнуть,
        когда меняется закон или формулировки сводок.
        """,
    ),
    cells=(
        md(
            en="""
            ## Finding a type

            `dim_crime_type` lists the types with their code, group and, for a narrower wording, the broader
            `parent_code`. Search by a part of the name:
            """,
            hy="""
            ## Ինչպես գտնել տեսակը

            `dim_crime_type` աղյուսակում տեսակները նշված են իրենց կոդով, խմբով և, ավելի նեղ ձևակերպման դեպքում,
            ավելի լայն տեսակի `parent_code`-ով։ Որոնում անվան մի մասով.
            """,
            ru="""
            ## Как найти вид

            В `dim_crime_type` перечислены виды с кодом, группой и — для более узкой формулировки — кодом более
            широкого вида `parent_code`. Поиск по части названия:
            """,
        ),
        code('''
            q("""
                SELECT crime_code, name_@LANG@ AS name, parent_code, group_code
                FROM dim_crime_type WHERE name_@LANG@ ILIKE $pattern ORDER BY sort_order
            """, pattern="%⟦drug¦թմր¦нарко⟧%")
        '''),
        md(
            en="""
            ## The most frequent types of a year

            The year is a parameter of the query. Names come in the language of the notebook from `name_@LANG@`.
            """,
            hy="""
            ## Տարվա ամենահաճախ հանդիպող տեսակները

            Տարին հարցման պարամետր է։ Անվանումները տետրի լեզվով վերցվում են `name_@LANG@` սյունակից։
            """,
            ru="""
            ## Самые частые виды за год

            Год — параметр запроса. Названия на языке тетрадки берутся из столбца `name_@LANG@`.
            """,
        ),
        code('''
            import textwrap

            top = q("""
                SELECT t.crime_code, t.name_@LANG@ AS crime, sum(f.value)::INTEGER AS solved
                FROM fact_observation f JOIN dim_crime_type t USING (crime_code)
                WHERE f.measure = 'solved' AND year(f.period_end) = $year
                GROUP BY ALL ORDER BY solved DESC, t.crime_code LIMIT 15
            """, year=2025)

            fig, ax = plt.subplots(figsize=(9, 5.2))
            labels = [textwrap.shorten(name, 64, placeholder="…") for name in top["crime"]]
            bars = ax.barh(labels[::-1], top["solved"][::-1], height=0.62)
            ax.bar_label(bars, fmt="{:,.0f}", padding=4, color="#666666")
            ax.xaxis.set_visible(False)
            ax.spines["bottom"].set_visible(False)
            ax.grid(False)
            ax.set_title("⟦Crime types solved most often in 2025, cases¦2025 թ. ամենահաճախ բացահայտված հանցագործությունների տեսակները, դեպք¦Чаще всего раскрываемые виды преступлений в 2025 году, случаев⟧")
            plt.show()
        '''),
        md(
            en="""
            ## The year so far

            The latest year is incomplete. Compare it with the same part of the year before: the summaries from
            1 January to the calendar day of the last summary, per 100 covered days. Types listed without a number
            (`is_implicit`) count as one case, and until April 2025 every type had its number, so read the changes of
            rare types with care.
            """,
            hy="""
            ## Տարվա սկզբից մինչև վերջին ամփոփագիրը

            Վերջին տարին լրիվ չէ։ Համեմատեք այն նախորդ տարվա նույն հատվածի հետ՝ վերցնելով հունվարի 1-ից մինչև վերջին
            ամփոփագրի օրացուցային օրն ընկած ամփոփագրերը՝ 100 ընդգրկված օրվա հաշվով։ Առանց թվի նշված տեսակները
            (`is_implicit`) հաշվվում են որպես մեկ դեպք, իսկ մինչև 2025 թ. ապրիլը յուրաքանչյուր տեսակ ուներ իր թիվը,
            ուստի հազվադեպ տեսակների փոփոխությունները կարդացեք զգուշությամբ։
            """,
            ru="""
            ## Год к текущей дате

            Последний год неполный. Сравнивайте его с той же частью предыдущего года: сводки с 1 января до календарного
            дня последней сводки, в расчёте на 100 покрытых дней. Виды, названные без числа (`is_implicit`), считаются
            как один случай, а до апреля 2025 года число было у каждого вида, поэтому изменения редких видов читайте с
            осторожностью.
            """,
        ),
        code('''
            so_far = q("""
                WITH last AS (SELECT max(period_end) AS day FROM v_daily_summary),
                     days AS (
                         SELECT year(period_end) AS year, sum(period_days) AS days
                         FROM v_daily_summary, last
                         WHERE year(period_end) >= year(day) - 1 AND strftime(period_end, '%m-%d') <= strftime(day, '%m-%d')
                         GROUP BY ALL),
                     solved AS (
                         SELECT year(f.period_end) AS year, f.crime_code, sum(f.value) AS solved
                         FROM fact_observation f, last
                         WHERE f.measure = 'solved' AND f.crime_code IS NOT NULL
                           AND year(f.period_end) >= year(day) - 1 AND strftime(f.period_end, '%m-%d') <= strftime(day, '%m-%d')
                         GROUP BY ALL)
                SELECT t.name_@LANG@ AS crime, s.year, round(100.0 * s.solved / d.days, 1) AS per_100_days, last.day AS last_day
                FROM solved s JOIN days d USING (year) JOIN dim_crime_type t USING (crime_code), last
                ORDER BY s.crime_code, s.year
            """)
            last_day = so_far["last_day"][0]
            table = so_far.pivot(index="crime", columns="year", values="per_100_days")
            previous, current = table.columns
            table["change_pct"] = ((table[current] / table[previous] - 1) * 100).round(0)
            table = table.sort_values(current, ascending=False, kind="stable").head(10)

            fig, ax = plt.subplots(figsize=(9, 5.4))
            rows = list(range(len(table)))[::-1]
            ax.barh([y + 0.19 for y in rows], table[previous], height=0.34, color=GRAY, label=str(previous))
            ax.barh([y - 0.19 for y in rows], table[current], height=0.34, color=BLUE, label=str(current))
            ax.set_yticks(rows, [textwrap.shorten(name, 64, placeholder="…") for name in table.index])
            ax.grid(False)
            ax.xaxis.grid(True)
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2, ncols=2)
            ax.set_title(f"⟦Solved cases per 100 covered days, 1 {MONTHS[0]} – {last_day.day} {MONTHS[last_day.month - 1]}¦Բացահայտված դեպքերը 100 ընդգրկված օրվա հաշվով, 1 {MONTHS[0]} – {last_day.day} {MONTHS[last_day.month - 1]}¦Раскрыто случаев на 100 покрытых дней, 1 {MONTHS[0]} – {last_day.day} {MONTHS[last_day.month - 1]}⟧", pad=30)
            plt.show()

            table
        '''),
        md(
            en="""
            ## Crime groups by year

            Types belong to 19 groups (`dim_crime_group`). The breakdown by type is complete from 2018; for 2013–2017
            only selected types were reported, so earlier totals are not comparable.
            """,
            hy="""
            ## Հանցագործությունների խմբերն ըստ տարիների

            Տեսակները բաժանված են 19 խմբի (`dim_crime_group`)։ Ըստ տեսակների մանրամասնումը լրիվ է 2018 թ.-ից.
            2013–2017 թթ. նշվում էին միայն որոշ տեսակներ, ուստի ավելի վաղ գումարները համեմատելի չեն։
            """,
            ru="""
            ## Группы преступлений по годам

            Виды объединены в 19 групп (`dim_crime_group`). Разбивка по видам полна с 2018 года; в 2013–2017 годах
            назывались лишь отдельные виды, поэтому более ранние суммы несопоставимы.
            """,
        ),
        code('''
            q("""
                PIVOT (
                    SELECT g.sort_order, g.name_@LANG@ AS crime_group, year(f.period_end) AS year, f.value
                    FROM fact_observation f
                    JOIN dim_crime_type t USING (crime_code)
                    JOIN dim_crime_group g USING (group_code)
                    WHERE f.measure = 'solved' AND year(f.period_end) BETWEEN 2019 AND 2025
                )
                ON year USING sum(value) GROUP BY sort_order, crime_group ORDER BY sort_order
            """).drop(columns="sort_order").set_index("crime_group").astype("Int64")
        '''),
        md(
            en="""
            ## Changes of wording: theft

            Until 2018 the summaries wrote "theft"; later they distinguish theft of personal property, residential
            theft, theft of state or public property and car theft. The detailed types have `parent_code = 'theft'`.
            """,
            hy="""
            ## Ձևակերպումների փոփոխություն. գողություն

            Մինչև 2018 թ. ամփոփագրերում գրվում էր «գողություն», իսկ հետագայում տարբերակվում են անձնական ունեցվածքի
            գողությունը, բնակարանային գողությունը, պետական-հասարակական ունեցվածքի գողությունը և ավտոմեքենայի գողությունը։ Մանրամասն
            տեսակներն ունեն `parent_code = 'theft'`։
            """,
            ru="""
            ## Смена формулировок: кража

            До 2018 года в сводках писали «кража», позже различаются кража личного имущества, квартирная кража, кража
            государственного или общественного имущества и кража автомобиля. У детальных видов `parent_code = 'theft'`.
            """,
        ),
        code('''
            q("""
                PIVOT (
                    SELECT year(period_end) AS year, crime_code, value FROM fact_observation
                    WHERE measure = 'solved'
                      AND crime_code IN (SELECT crime_code FROM dim_crime_type WHERE 'theft' IN (crime_code, parent_code))
                )
                ON crime_code USING sum(value) GROUP BY year ORDER BY year
            """).set_index("year").astype("Int64")
        '''),
        md(
            en="""
            `v_crime_series` and `v_crime_series_monthly` add every type to its parent, which gives one series for the
            whole period. The gray line is the wording "theft" alone, the blue line the rolled-up series; a month in which a
            wording is not used counts as zero (`LEFT JOIN` from `v_coverage_month`).
            """,
            hy="""
            `v_crime_series` և `v_crime_series_monthly` դիտումները յուրաքանչյուր տեսակ գումարում են իր ծնող տեսակին,
            ինչը տալիս է մեկ շարք ամբողջ ժամանակահատվածի համար։ Մոխրագույն գիծը միայն «գողություն» ձևակերպումն է,
            կապույտը՝ ամփոփված շարքը. այն ամիսը, երբ ձևակերպումը չի օգտագործվում, հաշվվում է զրո (`LEFT JOIN`՝
            `v_coverage_month`-ից)։
            """,
            ru="""
            `v_crime_series` и `v_crime_series_monthly` прибавляют каждый вид к его родительскому виду, что даёт один
            ряд за весь период. Серая линия — только формулировка «кража», синяя — свёрнутый ряд; месяц, в котором
            формулировка не используется, считается нулём (`LEFT JOIN` от `v_coverage_month`).
            """,
        ),
        code('''
            rolled = q("""
                SELECT month, value_per_day FROM v_crime_series_monthly
                WHERE series_code = 'theft' AND measure = 'solved' ORDER BY month
            """)
            general = q("""
                SELECT c.month, coalesce(m.value_per_day, 0) AS value_per_day
                FROM v_coverage_month c
                LEFT JOIN v_monthly_indicator m ON m.month = c.month AND m.indicator_code = 'crime.theft.solved'
                ORDER BY c.month
            """)

            fig, ax = plt.subplots()
            ax.plot(general["month"], general["value_per_day"], color=GRAY, linewidth=4, label="⟦the wording “theft” alone¦միայն «գողություն» ձևակերպումը¦только формулировка «кража»⟧")
            ax.plot(rolled["month"], rolled["value_per_day"], color=BLUE, label="⟦all theft types (v_crime_series_monthly)¦գողության բոլոր տեսակները (v_crime_series_monthly)¦все виды краж (v_crime_series_monthly)⟧")
            ax.set_ylim(0)
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2, ncols=2)
            ax.set_title("⟦Solved thefts per covered day, by month¦Բացահայտված գողությունները մեկ ընդգրկված օրվա հաշվով՝ ըստ ամիսների¦Раскрытые кражи в расчёте на покрытый день, по месяцам⟧", pad=30)
            plt.show()
        '''),
        md(
            en="""
            ## How a type was worded

            `dim_crime_alias` keeps every Armenian wording found in the texts with the type it was mapped to: the place
            to check a mapping. `match_kind = 'keyword'` marks wordings that are not in the dictionary and were
            classified by a keyword.
            """,
            hy="""
            ## Ինչպես է ձևակերպվել տեսակը

            `dim_crime_alias` աղյուսակում պահվում է տեքստերում հանդիպած յուրաքանչյուր հայերեն ձևակերպում և այն տեսակը,
            որին այն դասվել է. սա դասակարգումը ստուգելու տեղն է։ `match_kind = 'keyword'` նշանակում է, որ ձևակերպումը
            բառարանում չկա և դասակարգվել է բանալի բառով։
            """,
            ru="""
            ## Как вид формулировался

            В `dim_crime_alias` хранится каждая армянская формулировка, найденная в текстах, и вид, к которому она
            отнесена: здесь проверяют сопоставление. `match_kind = 'keyword'` отмечает формулировки, которых нет в
            словаре и которые классифицированы по ключевому слову.
            """,
        ),
        code('''
            q("""
                SELECT alias_hy, match_kind, n_used, first_date, last_date
                FROM dim_crime_alias WHERE crime_code = $code ORDER BY n_used DESC, alias_hy LIMIT 10
            """, code="theft_residential")
        '''),
        md(
            en="""
            ## Comparing series by year

            Annual values of rolled-up series, divided by the days covered in each year (`v_coverage_month`), so that
            the incomplete years 2013 and 2026 and the years with gaps stay comparable.
            """,
            hy="""
            ## Շարքերի համեմատում ըստ տարիների

            Ամփոփված շարքերի տարեկան արժեքները՝ բաժանված յուրաքանչյուր տարվա ընդգրկված օրերի թվի վրա
            (`v_coverage_month`), որպեսզի ոչ լրիվ 2013 և 2026 թվականները և բացթողումներով տարիները մնան համեմատելի։
            """,
            ru="""
            ## Сравнение рядов по годам

            Годовые значения свёрнутых рядов, делённые на число покрытых дней каждого года (`v_coverage_month`), чтобы
            неполные 2013 и 2026 годы и годы с пропусками оставались сопоставимыми.
            """,
        ),
        code('''
            series = q("""
                WITH coverage AS (
                    SELECT year(month) AS year, sum(days_covered)::INTEGER AS days_covered
                    FROM v_coverage_month GROUP BY ALL
                )
                SELECT c.year, s.series_code, t.name_@LANG@ AS name, sum(s.value)::INTEGER AS solved,
                       c.days_covered, round(sum(s.value) / c.days_covered, 2) AS per_day
                FROM v_crime_series s
                JOIN coverage c ON c.year = year(s.period_end)
                JOIN dim_crime_type t ON t.crime_code = s.series_code
                WHERE s.measure = 'solved' AND s.series_code IN ('bodily_injury', 'theft', 'fraud')
                GROUP BY c.year, s.series_code, t.name_@LANG@, c.days_covered
                ORDER BY c.year, s.series_code
            """)

            fig, ax = plt.subplots()
            for series_code in ("bodily_injury", "theft", "fraud"):
                part = series[series["series_code"] == series_code]
                ax.plot(part["year"], part["per_day"], marker="o", markersize=4, label=part["name"].iloc[0])
            ax.set_ylim(0)
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2, ncols=3)
            ax.set_title("⟦Solved cases per covered day, by year¦Բացահայտված դեպքերը մեկ ընդգրկված օրվա հաշվով՝ ըստ տարիների¦Раскрытые случаи в расчёте на покрытый день, по годам⟧", pad=30)
            plt.show()

            series.pivot(index="year", columns="series_code", values="per_day")
        '''),
        md(
            en="""
            ## When a type first appears

            `dim_indicator` keeps the first and the last date of every indicator and the number of summaries that
            mention it. Most types come with the detailed lists of 2018–2019; later ones follow the new Criminal Code
            (July 2022) and new wordings of the summaries. The years come from `generate_series`, so a year without new
            types stays in the chart.
            """,
            hy="""
            ## Երբ է տեսակն առաջին անգամ հայտնվում

            `dim_indicator` աղյուսակում պահվում են յուրաքանչյուր ցուցանիշի առաջին և վերջին ամսաթվերը և այն
            ամփոփագրերի թիվը, որոնցում այն հիշատակվում է։ Տեսակների մեծ մասը հայտնվում է 2018–2019 թթ. մանրամասն
            ցանկերի հետ, իսկ ավելի ուշ հայտնվածները հետևում են նոր Քրեական օրենսգրքին (2022 թ. հուլիս) և
            ամփոփագրերի նոր ձևակերպումներին։ Տարիները ստացվում են `generate_series`-ով, ուստի առանց նոր տեսակների
            տարին մնում է գծապատկերում։
            """,
            ru="""
            ## Когда вид появляется впервые

            В `dim_indicator` хранятся первая и последняя даты каждого показателя и число сводок, где он упомянут.
            Большинство видов приходит с подробными списками 2018–2019 годов; более поздние следуют за новым Уголовным
            кодексом (июль 2022) и новыми формулировками сводок. Годы берутся из `generate_series`, поэтому год без
            новых видов остаётся на графике.
            """,
        ),
        code('''
            first = q("""
                SELECT y.year, count(i.indicator_code) AS new_types
                FROM (SELECT unnest(generate_series(2013, (SELECT year(max(period_end)) FROM report))) AS year) y
                LEFT JOIN dim_indicator i ON year(i.first_date) = y.year AND i.indicator_group = 'crime' AND i.measure = 'solved'
                GROUP BY ALL ORDER BY y.year
            """)

            fig, ax = plt.subplots()
            bars = ax.bar(first["year"], first["new_types"], width=0.5)
            ax.bar_label(bars, padding=2, color="#666666")
            ax.set_xticks(first["year"])
            ax.yaxis.set_visible(False)
            ax.spines["left"].set_visible(False)
            ax.grid(False)
            ax.set_title("⟦Crime types by the year they are first named as solved¦Հանցագործությունների տեսակներն ըստ առաջին հիշատակման տարվա¦Виды преступлений по году, когда они впервые названы раскрытыми⟧")
            plt.show()
        '''),
        md(
            en="The types first named since the new Criminal Code, by the number of summaries that mention them:",
            hy="Նոր Քրեական օրենսգրքից հետո առաջին անգամ նշված տեսակները՝ ըստ դրանք հիշատակող ամփոփագրերի թվի.",
            ru="Виды, впервые названные после нового Уголовного кодекса, по числу сводок, где они упомянуты:",
        ),
        code('''
            q("""
                SELECT t.name_@LANG@ AS crime, i.first_date, i.last_date, i.n_reports
                FROM dim_indicator i JOIN dim_crime_type t USING (crime_code)
                WHERE i.measure = 'solved' AND i.first_date >= DATE '2022-07-01'
                ORDER BY i.n_reports DESC, i.indicator_code LIMIT 12
            """)
        '''),
        md(
            en="""
            ## A type that appears: driving without a licence

            Until 2023 the summaries almost never mention driving by a person deprived of the right to drive; from 2024
            it is the most frequent type. A jump like this comes from a change in the law or in what the summaries list.
            Look at `first_date`, `last_date` and `n_reports` of an indicator before reading a trend.
            """,
            hy="""
            ## Հայտնվող տեսակ. առանց իրավունքի մեքենա վարելը

            Մինչև 2023 թ. ամփոփագրերում գրեթե չի հիշատակվում վարելու իրավունքից զրկված անձի կողմից տրանսպորտային
            միջոց վարելը, իսկ 2024 թ.-ից այն ամենահաճախ հանդիպող տեսակն է։ Նման թռիչքը բացատրվում է օրենքի կամ
            ամփոփագրերում նշվող տեսակների փոփոխությամբ։ Միտումը մեկնաբանելուց առաջ նայեք ցուցանիշի `first_date`,
            `last_date` և `n_reports` արժեքները։
            """,
            ru="""
            ## Появившийся вид: вождение без прав

            До 2023 года сводки почти не упоминают управление транспортным средством лицом, лишённым права управления;
            с 2024 года это самый частый вид. Такой скачок объясняется изменением закона или того, что перечисляют
            сводки. Прежде чем читать тренд, посмотрите `first_date`, `last_date` и `n_reports` показателя.
            """,
        ),
        code('''
            q("""
                SELECT indicator_code, name_@LANG@ AS name, first_date, last_date, n_reports
                FROM dim_indicator WHERE crime_code = 'driving_without_license'
            """)
        '''),
        code('''
            driving = q("""
                SELECT c.month, coalesce(m.value, 0) AS value, c.days_covered, coalesce(m.value_per_day, 0) AS value_per_day
                FROM v_coverage_month c
                LEFT JOIN v_monthly_indicator m
                       ON m.month = c.month AND m.indicator_code = 'crime.driving_without_license.solved'
                WHERE c.month >= DATE '2023-01-01' ORDER BY c.month
            """)

            fig, ax = plt.subplots()
            ax.plot(driving["month"], driving["value_per_day"], marker="o", markersize=4)
            ax.set_ylim(0)
            ax.set_title("⟦Driving without a licence: solved cases per covered day, by month¦Առանց իրավունքի մեքենա վարելը. բացահայտված դեպքերը մեկ ընդգրկված օրվա հաշվով՝ ըստ ամիսների¦Вождение без прав: раскрытые случаи в расчёте на покрытый день, по месяцам⟧")
            plt.show()
        '''),
        md(
            en="""
            ## Seasonality

            A year × month grid of a monthly series shows seasons. Cultivation of plants containing drugs is detected
            in summer, mostly in August. Months in which a type is not mentioned count as zero (the breakdown lists of
            2019–2025 are complete).
            """,
            hy="""
            ## Սեզոնայնություն

            Ամսական շարքի «տարի × ամիս» ցանցը ցույց է տալիս սեզոնները։ Թմրամիջոց պարունակող բույսերի աճեցումը
            հայտնաբերվում է ամռանը, հիմնականում՝ օգոստոսին։ Այն ամիսները, երբ տեսակը չի հիշատակվում, հաշվվում են զրո
            (2019–2025 թթ. մանրամասնման ցանկերը լրիվ են)։
            """,
            ru="""
            ## Сезонность

            Сетка «год × месяц» для месячного ряда показывает сезоны. Выращивание растений, содержащих наркотики,
            выявляют летом, в основном в августе. Месяцы, когда вид не упоминается, считаются нулём (списки разбивки
            2019–2025 годов полны).
            """,
        ),
        code('''
            season = q("""
                SELECT year(month) AS year, month(month) AS month_no, value_per_day
                FROM v_crime_series_monthly
                WHERE series_code = $series AND measure = 'solved' AND year(month) BETWEEN 2019 AND 2025
            """, series="drug_cultivation")
            grid = season.pivot(index="year", columns="month_no", values="value_per_day").reindex(columns=range(1, 13)).fillna(0)

            fig, ax = plt.subplots(figsize=(9, 3.2))
            mesh = ax.pcolormesh(grid.to_numpy(), cmap=SEQUENTIAL, edgecolors="white", linewidth=2)
            ax.set_xticks([i + 0.5 for i in range(12)], MONTHS)
            ax.set_yticks([i + 0.5 for i in range(len(grid))], grid.index)
            ax.invert_yaxis()
            ax.grid(False)
            ax.tick_params(length=0)
            for side in ("left", "bottom"):
                ax.spines[side].set_visible(False)
            fig.colorbar(mesh, ax=ax, pad=0.02).outline.set_visible(False)
            ax.set_title("⟦Cultivation of plants containing drugs: solved cases per covered day¦Թմրամիջոց պարունակող բույսերի աճեցում. բացահայտված դեպքերը մեկ ընդգրկված օրվա հաշվով¦Выращивание наркосодержащих растений: раскрытые случаи в расчёте на покрытый день⟧")
            plt.show()
        '''),
        md(
            en="""
            ## A new Criminal Code: violence

            The new Criminal Code entered into force on 1 July 2022, and the vocabulary of the summaries followed:
            "psychological violence" appears in July 2022, and from early 2023 "physical violence" takes the place of
            "battery" and "domestic violence". Battery is rolled up into physical violence (`parent_code`); domestic
            violence stays a separate series. The chart shows when each wording was in use, not a change in violence.
            """,
            hy="""
            ## Նոր Քրեական օրենսգիրք. բռնություն

            Նոր Քրեական օրենսգիրքն ուժի մեջ է մտել 2022 թ. հուլիսի 1-ին, և ամփոփագրերի բառապաշարը հետևել է դրան.
            «հոգեկան ներգործությունը» հայտնվում է 2022 թ. հուլիսին, իսկ 2023 թ. սկզբից «ֆիզիկական ներգործությունը»
            փոխարինում է «ծեծին» և «ընտանեկան բռնությանը»։ Ծեծը գումարվում է ֆիզիկական ներգործությանը
            (`parent_code`), իսկ ընտանեկան բռնությունը մնում է առանձին շարք։ Գծապատկերը ցույց է տալիս, թե երբ է
            օգտագործվել յուրաքանչյուր ձևակերպում, ոչ թե բռնության մակարդակի փոփոխությունը։
            """,
            ru="""
            ## Новый Уголовный кодекс: насилие

            Новый Уголовный кодекс вступил в силу 1 июля 2022 года, и словарь сводок последовал за ним: «психическое
            насилие» появляется в июле 2022 года, а с начала 2023 года «физическое насилие» занимает место «побоев» и
            «домашнего насилия». Побои сворачиваются в физическое насилие (`parent_code`), домашнее насилие остаётся
            отдельным рядом. График показывает, когда использовалась каждая формулировка, а не изменение уровня
            насилия.
            """,
        ),
        code('''
            violence = q("""
                SELECT month, series_code, name_@LANG@ AS name, value_per_day
                FROM v_crime_series_monthly
                WHERE measure = 'solved' AND month >= DATE '2018-07-01'
                  AND series_code IN ('domestic_violence', 'physical_violence', 'psychological_violence')
            """)
            names = violence.drop_duplicates("series_code").set_index("series_code")["name"]
            wide = violence.pivot(index="month", columns="series_code", values="value_per_day").fillna(0)

            fig, ax = plt.subplots()
            for series_code in ("domestic_violence", "physical_violence", "psychological_violence"):
                ax.plot(wide.index, wide[series_code], label=names[series_code])
            ax.axvline(pd.Timestamp("2022-07-01"), color="#666666", linewidth=1.2, linestyle=(0, (6, 4)))
            ax.annotate("⟦new Criminal Code, 1 July 2022¦նոր Քրեական օրենսգիրք, 01.07.2022¦новый УК, 1 июля 2022⟧", (pd.Timestamp("2022-07-01"), ax.get_ylim()[1]),
                        xytext=(-6, -4), textcoords="offset points", ha="right", va="top", color="#666666")
            ax.set_ylim(0)
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2, ncols=3)
            ax.set_title("⟦Violence: solved cases per covered day, by month¦Բռնություն. բացահայտված դեպքերը մեկ ընդգրկված օրվա հաշվով՝ ըստ ամիսների¦Насилие: раскрытые случаи в расчёте на покрытый день, по месяцам⟧", pad=30)
            plt.show()
        '''),
        md(
            en="""
            ## Registered and solved (2013–2018)

            Only the first template (`t2013`) gives registered cases, and only in sentences of the form "registered N
            cases, of which M solved". Other sentences give solved cases alone, so `registered` is a partial series:
            do not divide one by the other across all types.
            """,
            hy="""
            ## Արձանագրված և բացահայտված (2013–2018)

            Արձանագրված դեպքերը տալիս է միայն առաջին կաղապարը (`t2013`), այն էլ միայն «արձանագրվել է N դեպք, որից
            M-ը բացահայտվել է» ձևի նախադասություններում։ Մյուս նախադասությունները տալիս են միայն բացահայտված դեպքերը,
            ուստի `registered`-ը մասնակի շարք է. բոլոր տեսակների համար մեկը մյուսի վրա մի բաժանեք։
            """,
            ru="""
            ## Зарегистрировано и раскрыто (2013–2018)

            Зарегистрированные случаи даёт только первый шаблон (`t2013`), и только в предложениях вида
            «зарегистрировано N случаев, из них M раскрыто». Остальные предложения дают лишь раскрытые случаи, поэтому
            `registered` — неполный ряд: не делите одно на другое по всем видам.
            """,
        ),
        code('''
            q("""
                PIVOT (
                    SELECT year, measure, value FROM v_annual_indicator
                    WHERE crime_code = 'bodily_injury' AND year <= 2018
                )
                ON measure IN ('registered', 'solved') USING first(value) GROUP BY year ORDER BY year
            """)
        '''),
        md(
            en="""
            ## Crimes committed earlier

            From 2019 the total of solved crimes includes crimes committed before the period
            (`total.all.solved_prev`). Subtract them to get the crimes of the period itself.
            """,
            hy="""
            ## Նախկինում կատարված հանցագործություններ

            2019 թ.-ից բացահայտված հանցագործությունների ընդհանուր թիվը ներառում է նաև մինչև տվյալ ժամանակահատվածը
            կատարվածները (`total.all.solved_prev`)։ Բուն ժամանակահատվածի հանցագործությունները ստանալու համար հանեք
            դրանք։
            """,
            ru="""
            ## Ранее совершённые преступления

            С 2019 года общее число раскрытых преступлений включает совершённые до отчётного периода
            (`total.all.solved_prev`). Чтобы получить преступления самого периода, вычтите их.
            """,
        ),
        code('''
            q("""
                SELECT year,
                       max(value) FILTER (WHERE indicator_code = 'total.all.solved') AS solved,
                       max(value) FILTER (WHERE indicator_code = 'total.all.solved_prev') AS committed_earlier,
                       solved - committed_earlier AS of_the_period,
                       round(100.0 * committed_earlier / solved, 1) AS committed_earlier_pct
                FROM v_annual_indicator WHERE indicator_group = 'total' AND year >= 2019
                GROUP BY year ORDER BY year
            """)
        '''),
        md(
            en="""
            ## Lower bounds (2025–2026)

            The latest template lists some types without a number ("cases of robbery, extortion … were also solved").
            Such an item is stored with `value = 1` and `is_implicit = TRUE`: at least one case. Sums that include
            these rows are lower bounds (`is_lower_bound` in the views).
            """,
            hy="""
            ## Ստորին սահմաններ (2025–2026)

            Վերջին կաղապարում որոշ տեսակներ նշվում են առանց թվի («բացահայտվել են նաև կողոպուտի, շորթման … դեպքեր»)։
            Նման տարրը պահվում է `value = 1` և `is_implicit = TRUE` արժեքներով՝ առնվազն մեկ դեպք։ Այս տողերը ներառող
            գումարները ստորին սահմաններ են (դիտումներում՝ `is_lower_bound`)։
            """,
            ru="""
            ## Нижние границы (2025–2026)

            В последнем шаблоне часть видов перечисляется без числа («раскрыты также случаи грабежа, вымогательства …»).
            Такой элемент хранится с `value = 1` и `is_implicit = TRUE`: не меньше одного случая. Суммы, включающие эти
            строки, — нижние границы (`is_lower_bound` в представлениях).
            """,
        ),
        code('''
            q("""
                SELECT t.name_@LANG@ AS crime, count(*) AS mentions,
                       count(*) FILTER (WHERE f.is_implicit) AS without_number,
                       sum(f.value)::INTEGER AS cases_at_least
                FROM fact_observation f JOIN dim_crime_type t USING (crime_code)
                WHERE f.measure = 'solved' AND f.period_end >= DATE '2025-04-09'
                GROUP BY ALL ORDER BY without_number DESC, mentions DESC, crime LIMIT 10
            """)
        '''),
        md(
            en="""
            ## Weekdays and weekends

            A Monday summary covers Friday to Sunday; the summaries of Tuesday to Friday cover one day each. Dividing by
            `period_days` compares the two.
            """,
            hy="""
            ## Աշխատանքային և հանգստյան օրեր

            Երկուշաբթի օրվա ամփոփագիրն ընդգրկում է ուրբաթից կիրակի օրերը, իսկ երեքշաբթիից ուրբաթ օրերի ամփոփագրերը՝
            մեկական օր։ `period_days`-ի վրա բաժանելը թույլ է տալիս համեմատել դրանք։
            """,
            ru="""
            ## Будни и выходные

            Сводка понедельника охватывает дни с пятницы по воскресенье, сводки со вторника по пятницу — по одному дню.
            Деление на `period_days` позволяет их сравнить.
            """,
        ),
        code('''
            q("""
                SELECT CASE WHEN period_days = 3 THEN '⟦Friday–Sunday (Monday summaries)¦ուրբաթ–կիրակի (երկուշաբթի օրվա ամփոփագրեր)¦пятница–воскресенье (сводки понедельника)⟧'
                            ELSE '⟦Monday–Thursday (summaries of Tuesday–Friday)¦երկուշաբթի–հինգշաբթի (երեքշաբթի–ուրբաթ օրերի ամփոփագրեր)¦понедельник–четверг (сводки вторника–пятницы)⟧' END AS days,
                       count(*) AS summaries, sum(period_days)::INTEGER AS days_covered,
                       round(sum(total_solved) / sum(period_days), 1) AS solved_per_day
                FROM v_daily_summary
                WHERE total_solved IS NOT NULL AND year(period_end) >= 2019
                  AND ((isodow(period_end) = 1 AND period_days = 3) OR (isodow(period_end) BETWEEN 2 AND 5 AND period_days = 1))
                GROUP BY ALL ORDER BY solved_per_day
            """)
        '''),
    ),
)
