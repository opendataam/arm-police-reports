"""Notebook 03: road traffic accidents, casualties, wanted and missing persons."""

from .cells import Notebook, code, md

NOTEBOOK = Notebook(
    name="03_road_traffic",
    title={
        "en": "Road traffic accidents and persons found",
        "hy": "Ճանապարհատրանսպորտային պատահարներ և հայտնաբերված անձինք",
        "ru": "ДТП и розыск лиц",
    },
    intro=md(
        en="""
        Every daily summary ends with the road traffic accidents registered in the period and the persons killed and
        injured in them: the longest and most uniform series of the database (June 2013 – July 2026). Since 2018 the
        summaries also give the wanted persons found, those who surrendered voluntarily and the missing persons found.

        The examples use `v_daily_summary`, one row per summary. A summary covers `period_days` days, so sums are
        divided by the days covered before periods are compared.
        """,
        hy="""
        Յուրաքանչյուր օրական ամփոփագիր ավարտվում է ժամանակահատվածում արձանագրված ճանապարհատրանսպորտային
        պատահարներով (ՃՏՊ) և դրանցում զոհվածների ու վիրավորների թվով. սա բազայի ամենաերկար և ամենամիատեսակ շարքն է
        (2013 թ. հունիս – 2026 թ. հուլիս)։ 2018 թ.-ից ամփոփագրերում նշվում են նաև հայտնաբերված հետախուզվողները,
        կամավոր ներկայացածները և հայտնաբերված անհետ կորածները։

        Օրինակներում օգտագործվում է `v_daily_summary` դիտումը՝ մեկ տող յուրաքանչյուր ամփոփագրի համար։ Ամփոփագիրն
        ընդգրկում է `period_days` օր, ուստի ժամանակահատվածները համեմատելուց առաջ գումարները բաժանվում են ընդգրկված
        օրերի թվի վրա։
        """,
        ru="""
        Каждая ежедневная сводка заканчивается дорожно-транспортными происшествиями, зарегистрированными за период, и
        числом погибших и раненых в них: это самый длинный и однородный ряд базы (июнь 2013 – июль 2026). С 2018 года
        сводки сообщают также о найденных разыскиваемых, о явившихся добровольно и о найденных пропавших без вести.

        В примерах используется `v_daily_summary` — одна строка на сводку. Сводка охватывает `period_days` дней,
        поэтому перед сравнением периодов суммы делятся на число покрытых дней.
        """,
    ),
    cells=(
        md(
            en="""
            ## Annual figures

            2013 and 2026 are incomplete years and some days are missing in every year, so the table adds a value
            scaled to 365 days.
            """,
            hy="""
            ## Տարեկան թվեր

            2013 և 2026 թվականները լրիվ չեն, և յուրաքանչյուր տարում որոշ օրեր բացակայում են, ուստի աղյուսակում
            ավելացված է 365 օրվա հաշվով վերահաշվարկված արժեքը։
            """,
            ru="""
            ## Годовые числа

            2013 и 2026 годы неполные, и в каждом году часть дней пропущена, поэтому в таблицу добавлено значение в
            пересчёте на 365 дней.
            """,
        ),
        code('''
            rta = q("""
                SELECT year(period_end) AS year, count(*) AS summaries, sum(period_days)::INTEGER AS days_covered,
                       sum(rta_accidents)::INTEGER AS accidents, sum(rta_killed)::INTEGER AS killed,
                       sum(rta_injured)::INTEGER AS injured
                FROM v_daily_summary WHERE rta_accidents IS NOT NULL
                GROUP BY ALL ORDER BY year
            """)
            for item in ("accidents", "killed", "injured"):
                rta[f"{item}_per_365_days"] = (rta[item] / rta["days_covered"] * 365).round().astype(int)
            rta
        '''),
        code('''
            fig, axes = plt.subplots(1, 3, figsize=(9, 3), sharex=True)
            panels = (("accidents", "⟦Accidents¦Պատահարներ¦ДТП⟧"), ("killed", "⟦Killed¦Զոհվածներ¦Погибшие⟧"), ("injured", "⟦Injured¦Վիրավորներ¦Раненые⟧"))
            for ax, (item, title) in zip(axes, panels):
                ax.bar(rta["year"], rta[item] / rta["days_covered"], width=0.7)
                ax.set_xticks([2014, 2018, 2022, 2026])
                ax.set_title(title)
            fig.suptitle("⟦Road traffic accidents and casualties per covered day, by year¦ՃՏՊ-ները և տուժածները մեկ ընդգրկված օրվա հաշվով՝ ըստ տարիների¦ДТП и пострадавшие в расчёте на покрытый день, по годам⟧", x=0.01, ha="left", fontsize=11)
            fig.tight_layout()
            plt.show()
        '''),
        md(
            en="""
            ## The same part of every year

            The latest year is incomplete. To compare it with the others, take the same part of every year: the
            summaries from 1 January to the calendar day of the last summary. 2013 starts in June and is left out.
            """,
            hy="""
            ## Յուրաքանչյուր տարվա նույն հատվածը

            Վերջին տարին լրիվ չէ։ Այն մյուսների հետ համեմատելու համար վերցրեք յուրաքանչյուր տարվա նույն հատվածը՝
            հունվարի 1-ից մինչև վերջին ամփոփագրի օրացուցային օրն ընկած ամփոփագրերը։ 2013 թվականը սկսվում է հունիսից
            և դուրս է թողնված։
            """,
            ru="""
            ## Одна и та же часть каждого года

            Последний год неполный. Чтобы сравнить его с остальными, возьмите одну и ту же часть каждого года: сводки
            с 1 января до календарного дня последней сводки. 2013 год начинается в июне и не включён.
            """,
        ),
        code('''
            part = q("""
                WITH last AS (SELECT max(period_end) AS day FROM v_daily_summary)
                SELECT year(period_end) AS year, count(*) AS summaries, sum(period_days)::INTEGER AS days_covered,
                       round(sum(rta_accidents) / sum(period_days), 2) AS accidents_per_day,
                       round(sum(rta_killed) / sum(period_days), 2) AS killed_per_day,
                       round(sum(rta_injured) / sum(period_days), 2) AS injured_per_day,
                       any_value(day) AS last_day
                FROM v_daily_summary, last
                WHERE rta_accidents IS NOT NULL AND year(period_end) >= 2014
                  AND strftime(period_end, '%m-%d') <= strftime(day, '%m-%d')
                GROUP BY ALL ORDER BY year
            """)
            last_day = part.pop("last_day")[0]

            fig, ax = plt.subplots()
            colors = [BLUE if year == part["year"].max() else GRAY for year in part["year"]]
            bars = ax.bar(part["year"], part["accidents_per_day"], width=0.55, color=colors)
            ax.bar_label(bars, fmt="{:.1f}", padding=2, color="#666666")
            ax.set_xticks(part["year"])
            ax.yaxis.set_visible(False)
            ax.spines["left"].set_visible(False)
            ax.grid(False)
            ax.set_title(f"⟦Road traffic accidents per covered day, 1 {MONTHS[0]} – {last_day.day} {MONTHS[last_day.month - 1]} of every year¦ՃՏՊ-ները մեկ ընդգրկված օրվա հաշվով, յուրաքանչյուր տարվա 1 {MONTHS[0]} – {last_day.day} {MONTHS[last_day.month - 1]}¦ДТП в расчёте на покрытый день, 1 {MONTHS[0]} – {last_day.day} {MONTHS[last_day.month - 1]} каждого года⟧")
            plt.show()

            part
        '''),
        md(
            en="""
            ## Monthly series with a 12-month window

            `v_monthly_indicator` gives the monthly value and the days covered. A window function adds the rate over
            the last 12 months, which removes the season.
            """,
            hy="""
            ## Ամսական շարք՝ 12-ամսյա պատուհանով

            `v_monthly_indicator` դիտումը տալիս է ամսական արժեքը և ընդգրկված օրերի թիվը։ Պատուհանային ֆունկցիան
            ավելացնում է վերջին 12 ամիսների ցուցանիշը, ինչը վերացնում է սեզոնայնությունը։
            """,
            ru="""
            ## Месячный ряд с 12-месячным окном

            `v_monthly_indicator` даёт месячное значение и число покрытых дней. Оконная функция добавляет показатель за
            последние 12 месяцев, что убирает сезонность.
            """,
        ),
        code('''
            monthly = q("""
                SELECT month, value AS accidents, days_covered, value_per_day,
                       round(sum(value) OVER last_12 / sum(days_covered) OVER last_12, 2) AS per_day_12_months,
                       count(*) OVER last_12 AS months_in_window
                FROM v_monthly_indicator WHERE indicator_code = 'rta.accidents.count'
                WINDOW last_12 AS (ORDER BY month ROWS BETWEEN 11 PRECEDING AND CURRENT ROW)
                ORDER BY month
            """)
            full = monthly[monthly["months_in_window"] == 12]

            fig, ax = plt.subplots()
            ax.plot(monthly["month"], monthly["value_per_day"], color=GRAY, linewidth=1, label="⟦month¦ամիս¦месяц⟧")
            ax.plot(full["month"], full["per_day_12_months"], color=BLUE, label="⟦last 12 months¦վերջին 12 ամիսը¦последние 12 месяцев⟧")
            ax.set_ylim(0)
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2, ncols=2)
            ax.set_title("⟦Road traffic accidents per covered day¦ՃՏՊ-ները մեկ ընդգրկված օրվա հաշվով¦ДТП в расчёте на покрытый день⟧", pad=30)
            plt.show()

            monthly.tail()
        '''),
        md(
            en="""
            ## Seasons

            Rates by calendar month over the complete years 2014–2025.
            """,
            hy="""
            ## Սեզոններ

            Ցուցանիշներն ըստ օրացուցային ամիսների՝ 2014–2025 լրիվ տարիների համար։
            """,
            ru="""
            ## Сезоны

            Показатели по календарным месяцам за полные 2014–2025 годы.
            """,
        ),
        code('''
            season = q("""
                SELECT month(period_end) AS month_no, sum(period_days)::INTEGER AS days_covered,
                       round(sum(rta_accidents) / sum(period_days), 2) AS accidents_per_day,
                       round(sum(rta_killed) / sum(period_days), 3) AS killed_per_day,
                       round(sum(rta_injured) / sum(period_days), 2) AS injured_per_day
                FROM v_daily_summary
                WHERE rta_accidents IS NOT NULL AND year(period_end) BETWEEN 2014 AND 2025
                GROUP BY ALL ORDER BY month_no
            """)

            fig, axes = plt.subplots(1, 2, figsize=(9, 3))
            panels = (("accidents_per_day", "⟦Accidents per day¦Պատահարներ մեկ օրում¦ДТП в день⟧"), ("killed_per_day", "⟦Killed per day¦Զոհվածներ մեկ օրում¦Погибшие в день⟧"))
            for ax, (column, title) in zip(axes, panels):
                ax.bar(MONTHS, season[column], width=0.6)
                ax.tick_params(axis="x", labelsize=8)
                ax.set_title(title)
            fig.tight_layout()
            plt.show()

            season
        '''),
        md(
            en="""
            ## Days of the week

            A summary published from Tuesday to Friday covers the day before (from morning to morning); a Monday
            summary covers Friday, Saturday and Sunday together. Only summaries with these regular periods are used.
            """,
            hy="""
            ## Շաբաթվա օրեր

            Երեքշաբթիից ուրբաթ հրապարակված ամփոփագիրն ընդգրկում է նախորդ օրը (առավոտից առավոտ), իսկ երկուշաբթի օրվա
            ամփոփագիրը՝ ուրբաթ, շաբաթ և կիրակի օրերը միասին։ Օգտագործվում են միայն այս կանոնավոր ժամանակահատվածներով
            ամփոփագրերը։
            """,
            ru="""
            ## Дни недели

            Сводка, опубликованная со вторника по пятницу, охватывает предыдущий день (с утра до утра); сводка
            понедельника — пятницу, субботу и воскресенье вместе. Используются только сводки с такими регулярными
            периодами.
            """,
        ),
        code('''
            week = q("""
                SELECT isodow(period_end) AS report_weekday, count(*) AS summaries, sum(period_days)::INTEGER AS days_covered,
                       round(sum(rta_accidents) / sum(period_days), 2) AS accidents_per_day,
                       round(sum(rta_killed) / sum(period_days), 3) AS killed_per_day,
                       round(sum(rta_injured) / sum(period_days), 2) AS injured_per_day
                FROM v_daily_summary
                WHERE rta_accidents IS NOT NULL
                  AND ((isodow(period_end) = 1 AND period_days = 3) OR (isodow(period_end) BETWEEN 2 AND 5 AND period_days = 1))
                GROUP BY ALL
            """).set_index("report_weekday").loc[[2, 3, 4, 5, 1]]
            week.insert(0, "days", "⟦Mon Tue Wed Thu Fri–Sun¦երկ երք չրք հնգ ուրբ–կիր¦пн вт ср чт пт–вс⟧".split())

            fig, axes = plt.subplots(1, 2, figsize=(9, 3))
            panels = (("accidents_per_day", "⟦Accidents per day¦Պատահարներ մեկ օրում¦ДТП в день⟧"), ("killed_per_day", "⟦Killed per day¦Զոհվածներ մեկ օրում¦Погибшие в день⟧"))
            for ax, (column, title) in zip(axes, panels):
                bars = ax.bar(week["days"], week[column], width=0.28)
                ax.bar_label(bars, padding=3, color="#666666")
                ax.set_title(title)
            fig.tight_layout()
            plt.show()

            week
        '''),
        md(
            en="""
            ## Completeness of the casualty figures

            Before comparing years, count the summaries that give accidents but no figure for the injured. Where they
            are many, the sum of injured persons is too low. Such a summary usually names only the persons killed. Since
            2025 the casualties often stand on lines of their own after the number of accidents; they are read as
            part of the road traffic sentence.
            """,
            hy="""
            ## Տուժածների թվերի լրիվությունը

            Տարիները համեմատելուց առաջ հաշվեք այն ամփոփագրերը, որոնցում նշված են պատահարները, բայց վիրավորների թիվը
            չկա։ Որտեղ դրանք շատ են, վիրավորների գումարը թերագնահատված է։ Նման ամփոփագրում սովորաբար նշված են միայն
            զոհվածները։ 2025 թվականից տուժածների թվերը հաճախ առանձին տողերում են՝ պատահարների թվից հետո. դրանք
            կարդացվում են որպես ՃՏՊ-ների նախադասության մաս։
            """,
            ru="""
            ## Полнота чисел о пострадавших

            Прежде чем сравнивать годы, посчитайте сводки, в которых есть ДТП, но нет числа раненых. Там, где их много,
            сумма раненых занижена. Обычно в такой сводке названы только погибшие. С 2025 года числа пострадавших часто
            стоят на отдельных строках после числа ДТП; они читаются как часть предложения о ДТП.
            """,
        ),
        code('''
            q("""
                SELECT year(period_end) AS year, count(*) AS summaries_with_accidents,
                       count(*) FILTER (WHERE rta_injured IS NULL) AS without_injured,
                       round(100.0 * count(*) FILTER (WHERE rta_injured IS NULL) / count(*), 1) AS without_injured_pct
                FROM v_daily_summary WHERE rta_accidents IS NOT NULL
                GROUP BY ALL HAVING without_injured > 0 ORDER BY year
            """)
        '''),
        md(
            en="""
            ## Severity

            Persons killed and injured per 100 accidents. The injured are counted only in the summaries that give their
            number, so the summaries without it do not distort the ratio.
            """,
            hy="""
            ## Ծանրություն

            Զոհվածները և վիրավորները 100 պատահարի հաշվով։ Վիրավորները հաշվվում են միայն այն ամփոփագրերում, որտեղ
            նրանց թիվը նշված է, ուստի առանց այդ թվի ամփոփագրերը չեն աղավաղում հարաբերակցությունը։
            """,
            ru="""
            ## Тяжесть

            Погибшие и раненые на 100 ДТП. Раненые считаются только по сводкам, где их число названо, поэтому сводки
            без этого числа не искажают соотношение.
            """,
        ),
        code('''
            q("""
                SELECT year(period_end) AS year, sum(rta_accidents)::INTEGER AS accidents,
                       round(100.0 * sum(rta_killed) / sum(rta_accidents), 1) AS killed_per_100_accidents,
                       round(100.0 * sum(rta_injured) / sum(rta_accidents) FILTER (WHERE rta_injured IS NOT NULL), 1)
                           AS injured_per_100_accidents
                FROM v_daily_summary WHERE rta_accidents IS NOT NULL
                GROUP BY ALL ORDER BY year
            """)
        '''),
        md(
            en="""
            ## The heaviest periods

            `v_observation` returns the value together with the Armenian sentence it was read from.
            """,
            hy="""
            ## Ամենածանր ժամանակահատվածները

            `v_observation` դիտումը վերադարձնում է արժեքը հայերեն այն նախադասության հետ, որից այն կարդացվել է։
            """,
            ru="""
            ## Самые тяжёлые периоды

            `v_observation` возвращает значение вместе с армянским предложением, из которого оно прочитано.
            """,
        ),
        code('''
            q("""
                SELECT period_start, period_end, period_days, value AS killed, sentence_hy
                FROM v_observation WHERE indicator_code = 'rta.killed.count'
                ORDER BY value DESC, period_end, report_id LIMIT 10
            """)
        '''),
        md(
            en="""
            ## One day

            The distribution of accidents in the summaries that cover a single day, and the share of such days without
            deaths. A traffic sentence that names no deaths means zero killed (`rta_killed = 0`). The chart stops at 30:
            the maximum of the table, 73 accidents with 10 persons injured on 20 April 2022, is what the source text
            says and is most likely a typo. The source is kept as published.
            """,
            hy="""
            ## Մեկ օր

            Պատահարների բաշխումը մեկ օր ընդգրկող ամփոփագրերում և առանց զոհերի նման օրերի մասնաբաժինը։ ՃՏՊ-ների
            մասին նախադասությունը, որտեղ զոհվածներ չեն նշվում, նշանակում է զրո զոհված (`rta_killed = 0`)։
            Գծապատկերն ավարտվում է 30-ով. աղյուսակի առավելագույն արժեքը՝ 73 պատահար և 10 վիրավոր 2022 թ. ապրիլի
            20-ին, հենց այդպես է գրված աղբյուրի տեքստում և, ամենայն հավանականությամբ, վրիպակ է։ Աղբյուրը պահվում է
            այնպես, ինչպես հրապարակվել է։
            """,
            ru="""
            ## Один день

            Распределение числа ДТП в сводках, охватывающих один день, и доля таких дней без погибших. Предложение о
            ДТП, в котором погибшие не названы, означает ноль погибших (`rta_killed = 0`). График обрезан на 30:
            максимум в таблице, 73 ДТП и 10 раненых 20 апреля 2022 года, — так написано в тексте источника, и это,
            скорее всего, опечатка. Источник сохраняется как опубликован.
            """,
        ),
        code('''
            single = q("""
                SELECT period_end, rta_accidents::INTEGER AS accidents, rta_killed::INTEGER AS killed, rta_injured AS injured
                FROM v_daily_summary WHERE period_days = 1 AND rta_accidents IS NOT NULL
            """)
            counts = single["accidents"].value_counts().sort_index().loc[:30]

            fig, ax = plt.subplots()
            ax.bar(counts.index, counts.values, width=0.7)
            ax.set_xlabel("⟦accidents in one day¦պատահարներ մեկ օրում¦ДТП за один день⟧")
            ax.set_title("⟦Number of single-day summaries by the number of accidents¦Մեկօրյա ամփոփագրերի թիվն ըստ պատահարների թվի¦Число однодневных сводок по количеству ДТП⟧")
            plt.show()

            single[["accidents", "killed", "injured"]].describe().round(2)
        '''),
        code('''
            q("""
                SELECT year(period_end) AS year, count(*) AS single_day_summaries,
                       round(100.0 * count(*) FILTER (WHERE rta_killed = 0) / count(*), 1) AS without_deaths_pct,
                       max(rta_killed)::INTEGER AS max_killed
                FROM v_daily_summary WHERE period_days = 1 AND rta_accidents IS NOT NULL
                GROUP BY ALL ORDER BY year
            """)
        '''),
        md(
            en="""
            ## Spring 2020

            A state of emergency was declared in Armenia on 16 March 2020 because of COVID-19. The same months of the
            neighbouring years give the comparison.
            """,
            hy="""
            ## 2020 թ. գարուն

            2020 թ. մարտի 16-ին Հայաստանում COVID-19-ի պատճառով հայտարարվեց արտակարգ դրություն։ Համեմատության համար
            վերցված են հարևան տարիների նույն ամիսները։
            """,
            ru="""
            ## Весна 2020 года

            16 марта 2020 года в Армении из-за COVID-19 было объявлено чрезвычайное положение. Для сравнения взяты те
            же месяцы соседних лет.
            """,
        ),
        code('''
            spring = q("""
                SELECT year(period_end) AS year, month(period_end) AS month_no,
                       round(sum(rta_accidents) / sum(period_days), 2) AS accidents_per_day
                FROM v_daily_summary
                WHERE rta_accidents IS NOT NULL AND year(period_end) IN (2019, 2020, 2021)
                GROUP BY ALL
            """).pivot(index="month_no", columns="year", values="accidents_per_day")

            fig, ax = plt.subplots()
            for year in spring.columns:
                ax.plot(MONTHS, spring[year], marker="o", markersize=4, label=str(year))
            ax.set_ylim(0)
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2, ncols=3)
            ax.set_title("⟦Road traffic accidents per covered day, by month¦ՃՏՊ-ները մեկ ընդգրկված օրվա հաշվով՝ ըստ ամիսների¦ДТП в расчёте на покрытый день, по месяцам⟧", pad=30)
            plt.show()

            spring.T
        '''),
        md(
            en="""
            ## Wanted and missing persons

            Three indicators of the group `persons`, published regularly since the second half of 2018.
            """,
            hy="""
            ## Հետախուզվողներ և անհետ կորածներ

            `persons` խմբի երեք ցուցանիշ, որոնք կանոնավոր հրապարակվում են 2018 թ. երկրորդ կեսից։
            """,
            ru="""
            ## Разыскиваемые и пропавшие без вести

            Три показателя группы `persons`, которые регулярно публикуются со второй половины 2018 года.
            """,
        ),
        code('''
            persons = q("""
                SELECT year, indicator_code, name_@LANG@ AS name, value, days_covered, value_per_day
                FROM v_annual_indicator WHERE indicator_group = 'persons' AND year >= 2019
                ORDER BY year, indicator_code
            """)

            fig, ax = plt.subplots()
            for indicator_code in ("persons.wanted_found.count", "persons.wanted_surrendered.count", "persons.missing_found.count"):
                part = persons[persons["indicator_code"] == indicator_code]
                ax.plot(part["year"], part["value_per_day"], marker="o", markersize=4, label=part["name"].iloc[0])
            ax.set_ylim(0)
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2, ncols=3)
            ax.set_title("⟦Persons per covered day, by year¦Անձինք մեկ ընդգրկված օրվա հաշվով՝ ըստ տարիների¦Лица в расчёте на покрытый день, по годам⟧", pad=30)
            plt.show()

            persons.pivot(index="year", columns="indicator_code", values="value")
        '''),
        md(
            en="The sentences about persons in the latest summary (`report_sentence.section = 'persons'`):",
            hy="Անձանց մասին նախադասությունները վերջին ամփոփագրում (`report_sentence.section = 'persons'`).",
            ru="Предложения о лицах в последней сводке (`report_sentence.section = 'persons'`):",
        ),
        code('''
            q("""
                SELECT sentence_no, n_numbers, n_parsed, text FROM report_sentence
                WHERE report_id = (SELECT max(report_id) FROM report) AND section = 'persons' ORDER BY sentence_no
            """)
        '''),
    ),
)
