"""Copy of the posters in Armenian, Russian and English.

The sentences quote figures (116 crimes a day, a 2.4-fold rise, 31 %, ...): ``verify`` checks them against the data,
so a rebuilt database with other figures stops the build instead of printing a poster that contradicts its charts.
"""

from __future__ import annotations

from .figures import Figures

MONTHS = {
    'ru': ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь'],
    'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
    'hy': ['հունվար', 'փետրվար', 'մարտ', 'ապրիլ', 'մայիս', 'հունիս', 'հուլիս', 'օգոստոս', 'սեպտեմբեր', 'հոկտեմբեր', 'նոյեմբեր', 'դեկտեմբեր'],
}

NAMES = {
    'total': dict(ru='Все раскрытые преступления', en='All crimes solved', hy='Բոլոր բացահայտված հանցագործությունները'),
    'theft': dict(ru='Кража', en='Theft', hy='Գողություն'),
    'bodily_injury': dict(ru='Телесные повреждения', en='Bodily injury', hy='Մարմնական վնասվածք'),
    'fraud': dict(ru='Мошенничество', en='Fraud', hy='Խարդախություն'),
    'hooliganism': dict(ru='Хулиганство', en='Hooliganism', hy='Խուլիգանություն'),
    'drug_detection': dict(ru='Обнаружение наркотиков', en='Drugs detected', hy='Թմրամիջոցի հայտնաբերում'),
    'driving_without_license': dict(ru='Вождение без прав', en='Unlicensed driving', hy='Վարում առանց իրավունքի'),
    'violence': dict(ru='Физическое и домашнее насилие', en='Physical and domestic violence', hy='Ֆիզիկական և ընտանեկան բռնություն'),
    'weapons_seizure': dict(ru='Изъятие оружия', en='Weapons seized', hy='Զենք-զինամթերքի առգրավում'),
    'document_forgery': dict(ru='Подделка документов', en='Forgery of documents', hy='Փաստաթղթերի կեղծում'),
}

T = {}

T['ru'] = dict(
    html_lang='ru',
    kicker='Армения · ежедневные сводки полиции',
    period='2013–2026',
    title='Преступность в Армении',
    foot1='Что это за цифры: оперативные данные ежедневных пресс-сводок — преступления, раскрытые (выявленные) полицией. '
          'Это показатель работы полиции, а не официальная статистика преступности. Значения — в среднем на день, покрытый сводками. '
          'Общий итог публикуется с марта 2018 года, с 2019-го включает ранее совершённые преступления. 2013 год — с июня, 2026-й — по 20 июля.',
    foot2='Источник: сводки Полиции Республики Армения — old.police.am, police.mia.gov.am. Данные и код: github.com/opendataam/arm-police-reports',
    made='Создано в Open Data Armenia',
    tg='Телеграм-канал',
    s1='ежедневные сводки полиции за 13 лет',
    s2='раскрытых преступлений с марта 2018 года',
    s3='раскрытого в 2026 году — вождение без прав (в сводках с февраля 2024 года)',
    # A
    a_hero='преступлений в день раскрывала полиция Армении в январе — июле 2026 года',
    a_cmp='В 2019 году — 50. Рост в 2,4 раза за семь лет.',
    c1_title='Раскрыто преступлений в день',
    c1_sub='По месяцам, март 2018 — июль 2026. Белая линия и числа внизу — среднее за год.',
    min='минимум', max='максимум',
    c2_title='Три ряда за все 13 лет',
    c2_sub='Раскрыто в день, по годам, 2013–2026',
    c3_title='Что выросло, что снизилось',
    c3_sub='Раскрыто в день: 2019 и 2026 годы',
    # B
    b_h1='Кражи — вниз, наркотики и вождение без прав — вверх',
    b_deck='Как изменилась преступность в Армении за 13 лет — по 3 164 ежедневным сводкам полиции. С пика 2021 года раскрытых краж '
           'стало почти втрое меньше, а выявленных наркотиков и водителей без прав — кратно больше.',
    b_tot_title='Всего раскрыто преступлений в день',
    b_tot_note='2018 год — с марта, 2026-й — по 20 июля',
    b_x='рост с 2019 по 2026 год: с 50 до 116 раскрытых преступлений в день',
    b_types_title='По видам: раскрыто в день, 2013–2026',
    b_types_note='Шкала у каждого графика своя. Штриховка — годы, когда вид в сводках отдельно не выделялся.',
    b_perday='в день в 2026 году',
    b_vs='к 2019',
    b_since='в сводках с 2024 года',
    b_peak='пик',
    # C
    c_title=['ПРЕСТУПНОСТЬ', 'В АРМЕНИИ'],
    c_title_size=152,
    c_lead='158 месяцев в полосках',
    c_sub='Каждая полоска — один месяц с июня 2013 по июль 2026 года. Чем темнее полоска, тем больше преступлений этого вида полиция раскрывала в день.',
    c_upto='до {v} в день',
    c_leg0='0', c_leg1='максимум в строке',
    c_nodata='нет данных: сводок нет или вид отдельно не выделялся',
)

T['en'] = dict(
    html_lang='en',
    kicker='Armenia · daily police summaries',
    period='2013–2026',
    title='Crime in Armenia',
    foot1='About the figures: operational data from daily press summaries — crimes solved (detected) by the police. '
          'They measure police activity and are not official crime statistics. Values are averages per day covered by the summaries. '
          'The overall total is published since March 2018 and from 2019 includes crimes committed earlier. 2013 starts in June, 2026 ends on 20 July.',
    foot2='Source: summaries of the Police of the Republic of Armenia — old.police.am, police.mia.gov.am. Data and code: github.com/opendataam/arm-police-reports',
    made='Made at Open Data Armenia',
    tg='Telegram channel',
    s1='daily police summaries over 13 years',
    s2='crimes solved since March 2018',
    s3='of crimes solved in 2026 are unlicensed driving (in the summaries since February 2024)',
    a_hero='crimes a day were solved by the police of Armenia in January–July 2026',
    a_cmp='In 2019 it was 50. A 2.4-fold rise in seven years.',
    c1_title='Crimes solved per day',
    c1_sub='By month, March 2018 – July 2026. The white line and the numbers below are yearly averages.',
    min='low', max='high',
    c2_title='Three series over all 13 years',
    c2_sub='Solved per day, by year, 2013–2026',
    c3_title='What rose and what fell',
    c3_sub='Solved per day: 2019 and 2026',
    b_h1='Thefts down, drugs and unlicensed driving up',
    b_deck='How crime in Armenia changed over 13 years, according to 3,164 daily police summaries. Since the 2021 peak, solved thefts '
           'have fallen almost threefold, while detected drugs and unlicensed drivers have multiplied.',
    b_tot_title='All crimes solved per day',
    b_tot_note='2018 from March, 2026 to 20 July',
    b_x='rise from 2019 to 2026: from 50 to 116 crimes solved a day',
    b_types_title='By type: solved per day, 2013–2026',
    b_types_note='Each chart has its own scale. Hatching: years when the type was not listed separately in the summaries.',
    b_perday='a day in 2026',
    b_vs='vs 2019',
    b_since='in the summaries since 2024',
    b_peak='peak',
    c_title=['CRIME', 'IN ARMENIA'],
    c_title_size=160,
    c_lead='158 months in stripes',
    c_sub='Each stripe is one month from June 2013 to July 2026. The darker the stripe, the more crimes of that type the police solved per day.',
    c_upto='up to {v} a day',
    c_leg0='0', c_leg1='row maximum',
    c_nodata='no data: no summaries, or the type was not listed separately',
)

T['hy'] = dict(
    html_lang='hy',
    kicker='Հայաստան · ոստիկանության օրական ամփոփագրեր',
    period='2013–2026',
    title='Հանցավորությունը Հայաստանում',
    foot1='Թվերի մասին. մամուլի օրական ամփոփագրերի օպերատիվ տվյալներ են՝ ոստիկանության բացահայտած (հայտնաբերած) հանցագործությունները։ '
          'Դրանք ոստիկանության աշխատանքի ցուցանիշ են, ոչ թե հանցավորության պաշտոնական վիճակագրություն։ Արժեքները միջինն են ամփոփագրերով ընդգրկված մեկ օրվա հաշվով։ '
          'Ընդհանուր թիվը հրապարակվում է 2018 թ. մարտից, իսկ 2019 թ.-ից ներառում է նաև նախկինում կատարված հանցագործությունները։ 2013 թ.՝ հունիսից, 2026 թ.՝ մինչև հուլիսի 20-ը։',
    foot2='Աղբյուրը՝ ՀՀ ոստիկանության ամփոփագրեր. old.police.am, police.mia.gov.am։ Տվյալներ և կոդ՝ github.com/opendataam/arm-police-reports',
    made='Ստեղծվել է Open Data Armenia-ում',
    tg='Տելեգրամ ալիք',
    s1='ոստիկանության օրական ամփոփագիր 13 տարում',
    s2='բացահայտված հանցագործություն 2018 թ. մարտից',
    s3='2026 թ. բացահայտվածների մեջ՝ առանց իրավունքի վարելը (ամփոփագրերում՝ 2024 թ. փետրվարից)',
    a_hero='հանցագործություն է օրական բացահայտել ՀՀ ոստիկանությունը 2026 թ. հունվար–հուլիսին',
    a_cmp='2019 թվականին՝ 50։ Աճը՝ 2,4 անգամ յոթ տարում։',
    c1_title='Օրական բացահայտված հանցագործություններ',
    c1_sub='Ըստ ամիսների, 2018 թ. մարտ — 2026 թ. հուլիս։ Սպիտակ գիծը և ներքևի թվերը տարեկան միջինն են։',
    min='նվազագույնը', max='առավելագույնը',
    c2_title='Երեք շարք՝ բոլոր 13 տարիների համար',
    c2_sub='Օրական բացահայտված՝ ըստ տարիների, 2013–2026',
    c3_title='Ինչն է աճել, ինչը՝ նվազել',
    c3_sub='Օրական բացահայտված. 2019 և 2026 թվականներ',
    b_h1='Գողությունները նվազել են, թմրամիջոցներն ու առանց իրավունքի վարելը՝ աճել',
    b_deck='Ինչպես է փոխվել հանցավորությունը Հայաստանում 13 տարում՝ ըստ ոստիկանության 3 164 օրական ամփոփագրի։ 2021 թ. գագաթնակետից հետո '
           'բացահայտված գողությունները գրեթե եռակի պակասել են, իսկ թմրամիջոցների և առանց իրավունքի վարելու դեպքերը բազմապատիկ աճել են։',
    b_tot_title='Օրական բացահայտված հանցագործություններ',
    b_tot_note='2018 թ.՝ մարտից, 2026 թ.՝ մինչև հուլիսի 20-ը',
    b_x='աճ 2019–2026 թթ.՝ օրական 50‑ից մինչև 116 բացահայտված հանցագործություն',
    b_types_title='Ըստ տեսակների. օրական բացահայտված, 2013–2026',
    b_types_note='Յուրաքանչյուր գծապատկեր ունի իր սանդղակը։ Շտրիխը՝ տարիներ, երբ տեսակն ամփոփագրերում առանձին չի նշվել։',
    b_perday='օրական՝ 2026 թ.',
    b_vs='2019‑ի համեմատ',
    b_since='ամփոփագրերում՝ 2024 թ.‑ից',
    b_peak='առավ.',
    c_title=['ՀԱՆՑԱՎՈՐՈՒԹՅՈՒՆԸ', 'ՀԱՅԱՍՏԱՆՈՒՄ'],
    c_title_size=102,
    c_lead='158 ամիս՝ շերտերով',
    c_sub='Յուրաքանչյուր շերտը մեկ ամիս է՝ 2013 թ. հունիսից մինչև 2026 թ. հուլիսը։ Որքան մուգ է շերտը, այնքան շատ է ոստիկանությունն օրական բացահայտել այդ տեսակի հանցագործություն։',
    c_upto='մինչև օրական {v}',
    c_leg0='0', c_leg1='տողի առավելագույնը',
    c_nodata='տվյալ չկա. ամփոփագիր չկա կամ տեսակն առանձին չի նշվել',
)

# Names of the three designs, for the index of the posters
DESIGNS = {
    'rise': dict(hy='Աճը', ru='Рост', en='The rise'),
    'types': dict(hy='Ըստ տեսակների', ru='По видам', en='By type'),
    'stripes': dict(hy='Շերտեր', ru='Полосы', en='Stripes'),
}

# No line breaks inside numbers and before the Armenian abbreviation of "year"
for _lang in T:
    for _k, _v in T[_lang].items():
        if isinstance(_v, str):
            T[_lang][_k] = _v.replace('3 164', '3\u00a0164').replace(' թ.', '\u00a0թ.').replace(' թթ.', '\u00a0թթ.')


def verify(f: Figures) -> None:
    """Raise when a figure quoted in the copy no longer matches the data."""
    theft, driving = f.ser_y['theft'], f.ser_m['driving_without_license']
    checks = {
        '3 164 daily summaries': f.n_summaries == 3164,
        '158 months, June 2013 - July 2026': len(f.months) == 158 and (f.months[0], f.months[-1]) == ('2013-06', '2026-07'),
        'the total is published since March 2018': min(m for m, v in f.tot_m.items() if v is not None) == '2018-03',
        '116 crimes a day in 2026': round(f.tot_y[2026]) == 116,
        '50 crimes a day in 2019': round(f.tot_y[2019]) == 50,
        'a 2.4-fold rise from 2019 to 2026': round(f.tot_y[2026] / f.tot_y[2019], 1) == 2.4,
        '31 % of 2026 is unlicensed driving': round(100 * f.ser_y['driving_without_license'][2026] / f.tot_y[2026]) == 31,
        'unlicensed driving is in the summaries since February 2024': min(m for m, v in driving.items() if v and v >= 1) == '2024-02',
        'thefts almost threefold below the peak of 2021': max(theft, key=theft.get) == 2021 and 2.6 < theft[2021] / theft[2026] < 3,
    }
    wrong = [name for name, ok in checks.items() if not ok]
    if wrong:
        raise ValueError('the copy of the posters quotes figures that no longer match the data: ' + '; '.join(wrong)
                         + ' (update src/police_reports/posters/texts.py)')
