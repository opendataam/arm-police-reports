"""Notebook 04: the texts in three languages, coverage of the calendar and data quality checks."""

from .cells import Notebook, code, md

NOTEBOOK = Notebook(
    name="04_texts_quality",
    title={
        "en": "Texts, languages, coverage and data quality",
        "hy": "Տեքստեր, լեզուներ, ընդգրկում և տվյալների որակ",
        "ru": "Тексты, языки, охват и качество данных",
    },
    intro=md(
        en="""
        The database keeps the full text of every summary in Armenian and, where they exist, the Russian and English
        translations, together with the sentences the figures were read from. This notebook reads the texts, searches
        them, and then looks at what a careful user should check first: which days are covered, how complete the
        extraction is and where the source contradicts itself.
        """,
        hy="""
        Բազայում պահվում է յուրաքանչյուր ամփոփագրի ամբողջական հայերեն տեքստը, իսկ առկայության դեպքում՝ նաև ռուսերեն
        և անգլերեն թարգմանությունները, ինչպես նաև այն նախադասությունները, որոնցից կարդացվել են թվերը։ Այս տետրը
        կարդում է տեքստերը, որոնում դրանցում, ապա դիտարկում այն, ինչ ուշադիր օգտագործողը պետք է ստուգի առաջին
        հերթին՝ որ օրերն են ընդգրկված, որքանով է լրիվ դուրսբերումը և որտեղ է աղբյուրն ինքն իրեն հակասում։
        """,
        ru="""
        В базе хранится полный текст каждой сводки на армянском и, где они есть, русский и английский переводы, а также
        предложения, из которых прочитаны числа. Эта тетрадка читает тексты, ищет по ним, а затем смотрит на то, что
        внимательному пользователю стоит проверить в первую очередь: какие дни покрыты, насколько полно извлечение и
        где источник противоречит сам себе.
        """,
    ),
    cells=(
        md(
            en="""
            ## A summary in three languages

            `report_page` has one row per report and language. The figures are extracted from the Armenian text only;
            the translations are stored for reading.
            """,
            hy="""
            ## Ամփոփագիրը երեք լեզվով

            `report_page` աղյուսակում յուրաքանչյուր ամփոփագրի և լեզվի համար կա մեկ տող։ Թվերը դուրս են բերվում միայն
            հայերեն տեքստից, իսկ թարգմանությունները պահվում են ընթերցման համար։
            """,
            ru="""
            ## Сводка на трёх языках

            В `report_page` — одна строка на сводку и язык. Числа извлекаются только из армянского текста; переводы
            хранятся для чтения.
            """,
        ),
        code('''
            report_id = int(q("SELECT max(report_id) AS id FROM report WHERE has_ru AND has_en")["id"][0])
            pages = q("SELECT lang, title, url, text FROM report_page WHERE report_id = $id ORDER BY lang", id=report_id)

            for page in pages.itertuples():
                print(f"[{page.lang}] {page.title}\\n{page.url}\\n\\n{page.text[:600]}…\\n")
        '''),
        md(
            en="`v_report_languages` puts the titles and links of the three versions in one row:",
            hy="`v_report_languages` դիտումը երեք տարբերակների վերնագրերն ու հղումները դնում է մեկ տողում.",
            ru="`v_report_languages` собирает заголовки и ссылки трёх версий в одну строку:",
        ),
        code('''
            q("""
                SELECT published_at, title_hy, title_ru, title_en, url_@LANG@ AS url
                FROM v_report_languages WHERE title_ru IS NOT NULL AND title_en IS NOT NULL
                ORDER BY published_at DESC LIMIT 5
            """)
        '''),
        md(
            en="""
            ## From the text to the figures

            The Armenian text is split into sentences (`report_sentence`); each sentence gets a section, and the numbers
            of the statistical sections become observations. `n_numbers` and `n_parsed` show how many numbers a sentence
            has and how many were used.
            """,
            hy="""
            ## Տեքստից դեպի թվեր

            Հայերեն տեքստը բաժանվում է նախադասությունների (`report_sentence`). յուրաքանչյուր նախադասություն ստանում է
            բաժին, իսկ վիճակագրական բաժինների թվերը դառնում են դիտարկումներ։ `n_numbers` և `n_parsed` սյունակները
            ցույց են տալիս, թե քանի թիվ կա նախադասության մեջ և քանիսն են օգտագործվել։
            """,
            ru="""
            ## От текста к числам

            Армянский текст делится на предложения (`report_sentence`); каждое предложение получает раздел, а числа
            статистических разделов становятся наблюдениями. `n_numbers` и `n_parsed` показывают, сколько чисел в
            предложении и сколько из них использовано.
            """,
        ),
        code('''
            q("""
                SELECT sentence_no, section, n_numbers, n_parsed, text
                FROM report_sentence WHERE report_id = $id ORDER BY sentence_no
            """, id=report_id)
        '''),
        code('''
            q("""
                SELECT sentence_no, indicator_code, indicator_@LANG@ AS indicator, value, distributive, is_implicit, phrase_hy
                FROM v_observation WHERE report_id = $id ORDER BY sentence_no, item_no
            """, id=report_id)
        '''),
        md(
            en="Sentences and numbers by section over all summaries:",
            hy="Նախադասությունները և թվերն ըստ բաժինների՝ բոլոր ամփոփագրերում.",
            ru="Предложения и числа по разделам во всех сводках:",
        ),
        code('''
            q("""
                SELECT section, count(*) AS sentences, sum(n_numbers)::INTEGER AS numbers, sum(n_parsed)::INTEGER AS parsed
                FROM report_sentence GROUP BY ALL ORDER BY sentences DESC
            """)
        '''),
        md(
            en="""
            ## Searching the texts

            The texts are ordinary columns, so `ILIKE` and regular expressions work on them. The first query counts
            the summaries per year that use each of two Armenian words for drugs; the second finds a word in the texts
            of this notebook's language and returns the sentence around it.
            """,
            hy="""
            ## Որոնում տեքստերում

            Տեքստերը սովորական սյունակներ են, ուստի դրանց վրա աշխատում են `ILIKE`-ը և կանոնավոր արտահայտությունները։
            Առաջին հարցումը հաշվում է ըստ տարիների այն ամփոփագրերը, որոնցում օգտագործվում է թմրանյութ նշանակող երկու
            հայերեն բառերից յուրաքանչյուրը, երկրորդը գտնում է բառը տետրի լեզվով տեքստերում և վերադարձնում այն
            պարունակող նախադասությունը։
            """,
            ru="""
            ## Поиск по текстам

            Тексты — обычные столбцы, поэтому по ним работают `ILIKE` и регулярные выражения. Первый запрос считает по
            годам сводки, в которых встречается каждое из двух армянских слов, обозначающих наркотики; второй находит
            слово в текстах на языке тетрадки и возвращает предложение с ним.
            """,
        ),
        code('''
            q("""
                SELECT year(published_at) AS year, count(*) AS reports,
                       count(*) FILTER (WHERE text ILIKE '%թմրանյութ%') AS "թմրանյութ",
                       count(*) FILTER (WHERE text ILIKE '%թմրամիջոց%') AS "թմրամիջոց"
                FROM report_page WHERE lang = 'hy'
                GROUP BY ALL ORDER BY year
            """)
        '''),
        code('''
            q("""
                SELECT published_at::DATE AS published, left(trim(regexp_extract(text, '[^.։\\n]*' || $word || '[^.։\\n]*')), 220) AS sentence
                FROM report_page WHERE lang = $lang AND text ILIKE '%' || $word || '%'
                ORDER BY published_at DESC LIMIT 5
            """, lang="@LANG@", word="⟦smuggling¦մաքսանենգ¦контрабанд⟧")
        '''),
        md(
            en="""
            ## Translations

            Russian and English versions exist for 2013–2021, for June–November 2025 and, on the new site, for July 2026.
            """,
            hy="""
            ## Թարգմանություններ

            Ռուսերեն և անգլերեն տարբերակներ կան 2013–2021 թթ., 2025 թ. հունիս–նոյեմբեր ամիսների և, նոր կայքում, 2026 թ.
            հուլիսի համար։
            """,
            ru="""
            ## Переводы

            Русские и английские версии есть за 2013–2021 годы, за июнь–ноябрь 2025 года и, на новом сайте, за июль 2026
            года.
            """,
        ),
        code('''
            languages = q("SELECT year, n_reports, with_ru, with_en, round(100.0 * with_ru / n_reports, 1) AS with_ru_pct FROM qc_languages ORDER BY year")

            fig, ax = plt.subplots()
            ax.bar(languages["year"], languages["with_ru_pct"], width=0.45)
            ax.set_ylim(0, 100)
            ax.set_xticks(languages["year"])
            ax.set_title("⟦Reports with a Russian translation, %¦Ռուսերեն թարգմանություն ունեցող ամփոփագրերը, %¦Сводки с русским переводом, %⟧")
            plt.show()

            languages
        '''),
        code('''
            q("""
                SELECT lang, count(*) AS pages, round(avg(n_chars))::INTEGER AS avg_chars, sum(n_chars)::INTEGER AS total_chars,
                       min(published_at)::DATE AS first_published, max(published_at)::DATE AS last_published
                FROM report_page GROUP BY ALL ORDER BY pages DESC
            """)
        '''),
        md(
            en="""
            ## Two sites

            Until April 2026 the summaries were published in a section of old.police.am; from February to July 2026
            they were news items of police.mia.gov.am. `report.source` names the site a summary was taken from: the old
            site wherever it has the summary, the new one for the rest.
            """,
            hy="""
            ## Երկու կայք

            Մինչև 2026 թ. ապրիլը ամփոփագրերը հրապարակվում էին old.police.am կայքի բաժնում, իսկ 2026 թ. փետրվարից
            հուլիս՝ որպես police.mia.gov.am կայքի նորություններ։ `report.source` սյունակը ցույց է տալիս կայքը,
            որտեղից վերցվել է ամփոփագիրը՝ հին կայքը, եթե ամփոփագիրն այնտեղ կա, և նորը՝ մնացածի համար։
            """,
            ru="""
            ## Два сайта

            До апреля 2026 года сводки публиковались в разделе old.police.am, а с февраля по июль 2026 года — как
            новости police.mia.gov.am. `report.source` называет сайт, с которого взята сводка: старый сайт, если сводка
            на нём есть, и новый — для остальных.
            """,
        ),
        code('''
            sites = q("""
                SELECT date_trunc('month', period_end)::DATE AS month, source, count(*) AS summaries
                FROM report WHERE report_type = 'daily_summary' AND period_end >= DATE '2025-10-01'
                GROUP BY ALL ORDER BY month, source
            """).pivot(index="month", columns="source", values="summaries").fillna(0).astype(int)

            fig, ax = plt.subplots()
            x, base = list(range(len(sites))), 0
            for site in sites.columns:
                ax.bar(x, sites[site], bottom=base, width=0.5, label=site, edgecolor="white", linewidth=1.5)
                base = base + sites[site]
            ax.set_xticks(x, [f"{MONTHS[month.month - 1]}\\n{month.year}" if i == 0 or month.month == 1 else MONTHS[month.month - 1] for i, month in enumerate(sites.index)])
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2, ncols=2)
            ax.set_title("⟦Daily summaries by month and site¦Օրական ամփոփագրերն ըստ ամիսների և կայքերի¦Ежедневные сводки по месяцам и сайтам⟧", pad=30)
            plt.show()

            sites
        '''),
        md(
            en="""
            A summary published on both sites, or twice on the new one, is loaded once. The other publication is kept
            in `report_copy` with its full text, and `same_values` tells whether it gives the same figures as the
            report.
            """,
            hy="""
            Երկու կայքում կամ նոր կայքում երկու անգամ հրապարակված ամփոփագիրը բեռնվում է մեկ անգամ։ Մյուս
            հրապարակումը պահվում է `report_copy` աղյուսակում՝ ամբողջական տեքստով, իսկ `same_values` սյունակը ցույց է
            տալիս, թե արդյոք այն տալիս է նույն թվերը, ինչ ամփոփագիրը։
            """,
            ru="""
            Сводка, опубликованная на обоих сайтах или дважды на новом, загружается один раз. Другая публикация
            хранится в `report_copy` с полным текстом, а `same_values` показывает, даёт ли она те же числа, что и
            сводка.
            """,
        ),
        code('''
            q("""
                SELECT r.source AS report_site, c.content_type, c.same_values, count(*) AS second_publications,
                       min(c.published_at)::DATE AS first_published, max(c.published_at)::DATE AS last_published
                FROM report_copy c JOIN report r USING (report_id)
                GROUP BY ALL ORDER BY report_site, c.content_type, c.same_values
            """)
        '''),
        md(
            en="""
            Where the figures differ, compare the two texts word by word. `difflib` from the standard library returns
            the fragments that are not the same: a truncated word, a notice missing at the end, or a type that only one
            of the texts names.
            """,
            hy="""
            Որտեղ թվերը տարբերվում են, համեմատեք երկու տեքստերը բառ առ բառ։ Ստանդարտ գրադարանի `difflib`-ը
            վերադարձնում է չհամընկնող հատվածները՝ կիսատ բառ, վերջում բացակայող ծանուցում կամ տեսակ, որը նշված է
            միայն տեքստերից մեկում։
            """,
            ru="""
            Там, где числа расходятся, сравните два текста по словам. `difflib` из стандартной библиотеки возвращает
            несовпадающие фрагменты: оборванное слово, отсутствующее в конце уведомление или вид, названный только в
            одном из текстов.
            """,
        ),
        code('''
            import difflib
            import re

            pairs = q("""
                SELECT r.period_end, p.text AS report_text, c.text AS copy_text
                FROM report_copy c JOIN report r USING (report_id)
                JOIN report_page p ON p.report_id = c.report_id AND p.lang = 'hy'
                WHERE NOT c.same_values ORDER BY r.period_end, c.url
            """)
            rows = []
            for pair in pairs.itertuples():
                a, b = (re.findall(r"[\\w-]+", text) for text in (pair.report_text, pair.copy_text))
                for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
                    if tag != "equal":
                        rows.append({"period_end": pair.period_end.date(), "in_report": " ".join(a[i1:i2])[:100], "in_copy": " ".join(b[j1:j2])[:100]})
            pd.DataFrame(rows)
        '''),
        md(
            en="""
            ## Templates, periods and publication time

            The text template decides which measures a summary can give (`t2013`: registered and solved by type;
            `t2018`: a total and a breakdown; `t2025`: bullet lists and types without numbers).
            """,
            hy="""
            ## Կաղապարներ, ժամանակահատվածներ և հրապարակման ժամ

            Տեքստի կաղապարից է կախված, թե ինչ չափումներ կարող է տալ ամփոփագիրը (`t2013`՝ արձանագրված և բացահայտված
            ըստ տեսակների, `t2018`՝ ընդհանուր թիվ և մանրամասնում, `t2025`՝ կետերով ցանկեր և առանց թվի տեսակներ)։
            """,
            ru="""
            ## Шаблоны, периоды и время публикации

            От шаблона текста зависит, какие меры может дать сводка (`t2013`: зарегистрировано и раскрыто по видам;
            `t2018`: итог и разбивка; `t2025`: маркированные списки и виды без чисел).
            """,
        ),
        code('''
            templates = q("""
                PIVOT (SELECT year(published_at) AS year, template FROM report WHERE report_type = 'daily_summary')
                ON template IN ('t2013', 't2018', 't2025') USING count(*) GROUP BY year ORDER BY year
            """).set_index("year")

            fig, ax = plt.subplots()
            base = pd.Series(0, index=templates.index)
            for template in templates.columns:
                ax.bar(templates.index, templates[template], bottom=base, width=0.45, label=template, edgecolor="white", linewidth=1.5)
                base = base + templates[template]
            ax.set_xticks(templates.index)
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2, ncols=3)
            ax.set_title("⟦Daily summaries per year by text template¦Օրական ամփոփագրերն ըստ տարիների և տեքստի կաղապարների¦Ежедневные сводки по годам и шаблонам текста⟧", pad=30)
            plt.show()
        '''),
        code('''
            q("""
                SELECT period_days, period_source, count(*) AS summaries, min(period_end) AS earliest, max(period_end) AS latest
                FROM report WHERE report_type = 'daily_summary'
                GROUP BY ALL ORDER BY period_days, period_source
            """)
        '''),
        code('''
            hours = q("SELECT hour(published_at) AS hour, count(*) AS reports FROM report GROUP BY ALL ORDER BY hour")

            fig, ax = plt.subplots()
            ax.bar(hours["hour"], hours["reports"], width=0.45)
            ax.set_xticks(hours["hour"])
            ax.set_xlabel("⟦hour of publication, Yerevan time¦հրապարակման ժամը, Երևանի ժամանակով¦час публикации, время Еревана⟧")
            ax.set_title("⟦Reports by hour of publication¦Ամփոփագրերն ըստ հրապարակման ժամի¦Сводки по часу публикации⟧")
            plt.show()
        '''),
        md(
            en="""
            ## Coverage of the calendar

            `v_coverage_month` gives the days covered by the summaries of a month. The grid shows the share of each
            month that is covered: light cells are months with missing summaries (January 2020 has none), and the
            series starts in June 2013 and ends in July 2026.
            """,
            hy="""
            ## Օրացույցի ընդգրկում

            `v_coverage_month` դիտումը տալիս է ամսվա ամփոփագրերով ընդգրկված օրերի թիվը։ Ցանցը ցույց է տալիս
            յուրաքանչյուր ամսվա ընդգրկված մասը. բաց գույնի վանդակները բացակայող ամփոփագրերով ամիսներն են (2020 թ.
            հունվարին ոչ մի ամփոփագիր չկա), իսկ շարքը սկսվում է 2013 թ. հունիսին և ավարտվում 2026 թ. հուլիսին։
            """,
            ru="""
            ## Охват календаря

            `v_coverage_month` даёт число дней, покрытых сводками месяца. Сетка показывает покрытую долю каждого
            месяца: светлые клетки — месяцы с пропущенными сводками (за январь 2020 года нет ни одной), а ряд
            начинается в июне 2013 и заканчивается в июле 2026 года.
            """,
        ),
        code('''
            coverage = q("""
                WITH months AS (
                    SELECT unnest(generate_series(min(month), max(month), INTERVAL 1 MONTH))::DATE AS month
                    FROM v_coverage_month
                )
                SELECT year(m.month) AS year, month(m.month) AS month_no, coalesce(c.days_covered, 0) AS days_covered,
                       least(100.0 * coalesce(c.days_covered, 0) / day(last_day(m.month)), 100) AS covered_pct
                FROM months m LEFT JOIN v_coverage_month c USING (month)
            """)
            grid = coverage.pivot(index="year", columns="month_no", values="covered_pct").reindex(columns=range(1, 13))

            fig, ax = plt.subplots(figsize=(9, 4.6))
            mesh = ax.pcolormesh(grid.to_numpy(), cmap=SEQUENTIAL, vmin=0, vmax=100, edgecolors="white", linewidth=2)
            ax.set_xticks([i + 0.5 for i in range(12)], MONTHS)
            ax.set_yticks([i + 0.5 for i in range(len(grid))], grid.index)
            ax.invert_yaxis()
            ax.grid(False)
            ax.tick_params(length=0)
            for side in ("left", "bottom"):
                ax.spines[side].set_visible(False)
            fig.colorbar(mesh, ax=ax, pad=0.02).outline.set_visible(False)
            ax.set_title("⟦Days covered by the summaries, % of the month¦Ամփոփագրերով ընդգրկված օրերը, ամսվա %¦Дни, покрытые сводками, % месяца⟧")
            plt.show()
        '''),
        md(
            en="""
            `v_coverage_calendar` has one row per calendar day with the summaries that cover it. Consecutive days without
            a summary are grouped into gaps with the "gaps and islands" technique.
            """,
            hy="""
            `v_coverage_calendar` դիտումում յուրաքանչյուր օրացուցային օրվա համար կա մեկ տող՝ այն ընդգրկող
            ամփոփագրերով։ Առանց ամփոփագրի հաջորդական օրերը խմբավորվում են բացթողումների՝ «gaps and islands» հնարքով։
            """,
            ru="""
            В `v_coverage_calendar` — одна строка на календарный день со сводками, которые его покрывают. Идущие подряд
            дни без сводки объединяются в пропуски приёмом «gaps and islands».
            """,
        ),
        code('''
            q("""
                WITH missing AS (
                    SELECT day, day - (row_number() OVER (ORDER BY day))::INTEGER AS island
                    FROM v_coverage_calendar WHERE n_reports = 0
                )
                SELECT min(day) AS first_day, max(day) AS last_day, count(*) AS days
                FROM missing GROUP BY island ORDER BY days DESC, first_day LIMIT 10
            """)
        '''),
        md(
            en="""
            ## Quality checks

            The build runs the checks of `sql/qc.sql`. `qc_summary` lists them; the `qc_*` tables hold the details.
            """,
            hy="""
            ## Որակի ստուգումներ

            Կառուցման ժամանակ կատարվում են `sql/qc.sql`-ի ստուգումները։ `qc_summary` աղյուսակում դրանց ցանկն է,
            իսկ `qc_*` աղյուսակներում՝ մանրամասները։
            """,
            ru="""
            ## Проверки качества

            При сборке выполняются проверки из `sql/qc.sql`. В `qc_summary` — их список, в таблицах `qc_*` —
            подробности.
            """,
        ),
        code('''
            q("SELECT check_name, status, n_issues, details FROM qc_summary")
        '''),
        md(
            en="""
            Numbers of the statistical sentences that were not turned into observations are kept in `stg_unparsed`.
            Their share by year:
            """,
            hy="""
            Վիճակագրական նախադասությունների այն թվերը, որոնք չեն վերածվել դիտարկումների, պահվում են `stg_unparsed`
            աղյուսակում։ Դրանց մասնաբաժինն ըստ տարիների.
            """,
            ru="""
            Числа статистических предложений, не превращённые в наблюдения, сохранены в `stg_unparsed`. Их доля по
            годам:
            """,
        ),
        code('''
            extraction = q("""
                SELECT year, n_reports, n_observations, n_keyword_matches, n_unparsed,
                       round(100.0 * n_unparsed / (n_observations + n_unparsed), 2) AS unparsed_pct
                FROM qc_extraction_by_year ORDER BY year
            """)

            fig, ax = plt.subplots()
            ax.bar(extraction["year"], extraction["unparsed_pct"], width=0.45)
            ax.set_xticks(extraction["year"])
            ax.set_title("⟦Numbers not turned into observations, % of all numbers¦Դիտարկումների չվերածված թվերը, բոլոր թվերի %¦Числа, не превращённые в наблюдения, % всех чисел⟧")
            plt.show()

            extraction
        '''),
        code('''
            q("SELECT reason, fragment, n, first_seen, last_seen FROM qc_unparsed_top ORDER BY n DESC, fragment LIMIT 10")
        '''),
        md(
            en="""
            Wordings that are not in the dictionary and were classified by a keyword into a broad type are the first
            candidates for review:
            """,
            hy="""
            Այն ձևակերպումները, որոնք բառարանում չկան և բանալի բառով դասակարգվել են լայն տեսակի մեջ, վերանայման
            առաջին թեկնածուներն են.
            """,
            ru="""
            Формулировки, которых нет в словаре и которые отнесены к широкому виду по ключевому слову, — первые
            кандидаты на пересмотр:
            """,
        ),
        code('''
            q("""
                SELECT a.alias_hy, a.crime_code, t.name_@LANG@ AS name, a.n_used, a.first_date, a.last_date
                FROM dim_crime_alias a JOIN dim_crime_type t USING (crime_code)
                WHERE a.match_kind = 'keyword' ORDER BY a.n_used DESC, a.alias_hy LIMIT 10
            """)
        '''),
        md(
            en="""
            ## Where the source contradicts itself

            In some summaries the numbered breakdown is larger than the stated total of solved crimes
            (`qc_total_vs_breakdown`). Treat the total and the breakdown as separate series.
            """,
            hy="""
            ## Որտեղ է աղբյուրն ինքն իրեն հակասում

            Որոշ ամփոփագրերում թվերով մանրամասնման գումարը գերազանցում է բացահայտված հանցագործությունների նշված
            ընդհանուր թիվը (`qc_total_vs_breakdown`)։ Ընդհանուր թիվը և մանրամասնումը դիտարկեք որպես առանձին շարքեր։
            """,
            ru="""
            ## Где источник противоречит сам себе

            В части сводок сумма разбивки с числами больше названного общего числа раскрытых преступлений
            (`qc_total_vs_breakdown`). Рассматривайте итог и разбивку как отдельные ряды.
            """,
        ),
        code('''
            q("""
                SELECT published_at::DATE AS published, template, total_solved, crimes_solved_listed,
                       crimes_solved_listed - total_solved AS excess
                FROM qc_total_vs_breakdown
                WHERE crimes_solved_listed > total_solved AND total_solved > 10
                ORDER BY excess DESC, published_at LIMIT 10
            """)
        '''),
        md(
            en="The period stated in the title against the “in the past N days” of the traffic sentence (`qc_period_days`):",
            hy="Վերնագրում նշված ժամանակահատվածը՝ ՃՏՊ-ների նախադասության «անցած N օրվա ընթացքում» արտահայտության համեմատ (`qc_period_days`).",
            ru="Период из заголовка против «за прошедшие N дней» в предложении о ДТП (`qc_period_days`):",
        ),
        code('''
            q("""
                SELECT published_at::DATE AS published, period_start, period_end, period_days, period_source, days_stated
                FROM qc_period_days ORDER BY published_at DESC LIMIT 10
            """)
        '''),
    ),
)
