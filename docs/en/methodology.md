# How the figures are extracted

[English](../en/methodology.md) · [Հայերեն](../hy/methodology.md) · [Русский](../ru/methodology.md)

The summaries are free text written by press officers, not tables. Their wording changed several times between 2013
and 2026. The extractor (`src/police_reports/extract.py`) turns every number of a statistical sentence into an
*observation*: report × indicator × value, and keeps every number it could not interpret in `stg_unparsed`.

## Text templates

Three templates are recognised (`report.template`):

**t2013** (June 2013 – June 2018). Registered and solved cases by crime type:

> Ըստ ոստիկանության օպերատիվ հաղորդագրությունների ամփոփագրերի՝ մայիսի 18-ից 19-ը հանրապետությունում արձանագրված
> ավազակային հարձակման 1 և մարմնական վնասվածք հասցնելու 5 դեպքերը բացահայտվել են։ Բացահայտվել է գողության՝ 8,
> խարդախության՝ 10, հարկերից խուսափելու՝ 4, համակարգչային հանցագործության և կաշառակերության 1-ական դեպք։
>
> *According to the operational reports, from 18 to 19 May the registered 1 case of armed robbery and 5 cases of
> bodily injury in the republic were solved. Solved were 8 cases of theft, 10 of fraud, 4 of tax evasion, 1 case each
> of computer crime and bribery.*

Forms: "registered N cases of X, of which M solved" (`registered` = N, `solved` = M); "the registered N cases of X
were solved" (`registered` = `solved` = N); "solved: X N" (`solved`); "registered: X N" (`registered`).

**t2018** (2018 – April 2025; isolated earlier cases). A total and a breakdown:

> … ստորաբաժանումները բացահայտել են հանցագործության 161 դեպք, որից 12-ը՝ նախկինում կատարված։ Մասնավորապես՝
> անձնական ունեցվածքի գողության՝ 63, թմրամիջոցի հայտնաբերման՝ 15, մարմնական վնասվածք պատճառելու և ընտանեկան
> բռնության՝ 13-ական, …
>
> *… units solved 161 crimes, of which 12 committed earlier. In particular: theft of personal property 63, detection
> of drugs 15, bodily injury and domestic violence 13 each, …*

The total gives `total.all.solved` and `total.all.solved_prev`; the breakdown gives `solved` by type; the sentence
"Of crimes committed earlier, solved were …" gives `solved_prev` by type.

**t2025** (April 2025 – April 2026). Bullet lines with the number first, and lists without numbers:

> Բացահայտվել է 135 հանցագործություն, որոնցից 9-ը՝ նախկինում կատարված։ Մասնավորապես՝
> ☑️43 դեպք՝ տրանսպորտային միջոց վարելու իրավունքից զրկված … անձի կողմից տրանսպորտային միջոց վարելու
> ☑️6-ական դեպք՝ մարմնական վնասվածք պատճառելու, անձնական ունեցվածքի գողության
> Բացահայտվել է ավազակության, բնակարանային գողության, շորթման, … և այլ դեպքեր։
>
> *Solved were 135 crimes, of which 9 committed earlier. In particular: 43 cases of driving by a person deprived of the
> right to drive; 6 cases each of bodily injury and theft of personal property. Also solved were cases of armed
> robbery, burglary, extortion, … and others.*

A type listed without a number has at least one case: it is stored with `value = 1` and `is_implicit = TRUE` (a lower
bound).

Sentences outside the crime part are read in every template: wanted persons found and those who surrendered
voluntarily, missing persons found, voluntary surrender of weapons, and road traffic accidents with persons killed and
injured ("in the past N days, M accidents were registered; K persons died, L were injured").

## Steps

1. **Text.** The report page is reduced to plain text (Unicode NFC, block elements as line breaks).
2. **Period.** The reporting period is read from the title, else from the first sentence: "&lt;month&gt; D1-ից
   (&lt;month&gt;) D2-ը" = from D1 to D2. The year is the year of publication (December–January periods are
   handled). A report covers the days after `period_start` up to and including `period_end`: 1 day on ordinary days,
   3 days on Mondays, longer around holidays. Two summaries without dates get a period inferred from the publication
   date (`period_source = 'inferred'`).
3. **Sentences and sections.** The text is split into sentences (at `։`/`:` and line breaks, not inside numbers) and
   each sentence gets a section: `crime`, `crime_prev` (crimes committed earlier), `persons`, `rta`, `weapons_detail`
   (lists of surrendered weapons, not used), `notice` (presumption of innocence) or `narrative`. Bullet lines take
   the section of the header above them; a line with the persons killed or injured that directly follows the road
   traffic sentence belongs to `rta`.
4. **Masking.** Dates of the period and ages ("16 տարին չլրացած", "under 16") are removed before numbers are read.
5. **Numbers.** In a crime sentence, in this order: totals (`… N դեպք, որից M-ը՝ նախկինում կատարված`); pairs
   "registered N, solved M"; number-first bullet lines; then every remaining number with the phrase before it (back
   to the previous number). The measure is decided by the words around the number (`բացահայտվել է` solved,
   `արձանագրվել/գրանցվել է` registered, the section `crime_prev` → `solved_prev`).
6. **Distribution.** A number with the suffix *-ական* ("each") applies to every type of its phrase ("X, Y and Z, 1
   each" → three observations with `distributive = TRUE`). A number without it that follows several types is
   ambiguous (one count for the group or one for each type?): nothing is recorded and the case is kept in
   `stg_unparsed` with the reason `ambiguous`.
7. **Crime types.** The phrase is cleaned (lower case, punctuation and service words removed) and split into atoms at
   commas and conjunctions (`և`, `ու`, `ինչպես նաև`). The longest run of atoms that matches a pattern of the dictionary
   (`src/police_reports/reference.py`) becomes one type: many Criminal Code article names contain commas and "and"
   themselves, e.g. *փաստաթղթեր, դրոշմներ, կնիքներ, ձևաթղթեր կեղծելու* (forgery of documents, stamps, seals, forms).
   Atoms consisting of verbs only ("…, իրացնելու կամ օգտագործելու", "…, selling or using") continue the previous
   type. A run that matches no pattern is classified by keywords into a broad type such as `drug_other` or
   `property_other` (`match_kind = 'keyword'`); a run without keywords goes to `stg_unparsed`.

## The dictionary of crime types

`reference.py` defines 19 groups and 160 types with names in Armenian, English and Russian. Each type has regular
expressions for its Armenian wordings (genitive case, as in the texts); the first matching type wins, so specific
types come before general ones. Types have a `parent_code` where the reports changed the level of detail over time:
until 2017 "theft" (*գողություն*), later "theft of personal property", "residential theft", "theft of state
property", "car theft". `v_crime_series` sums a type with its children, so long series can be built for the parent.

Every wording found in the reports is listed in `dim_crime_alias` with the type it was mapped to, the pattern and the
number of uses — the place to check a mapping.

English and Russian names follow the official translations of the summaries (e.g. *բնակարանային գողություն* —
"residential theft / burglary", «квартирная кража»; *ավազակային հարձակում* — "armed robbery", «разбой»;
*կողոպուտ* — "robbery", «грабёж»; *ծեծ* — "battery (beating)", «побои»).

## Indicators

An indicator is `<group>.<item>.<measure>`:

| group | items | measures |
|---|---|---|
| `crime` | a crime type (`crime.fraud.solved`) | `registered`, `solved`, `solved_prev` |
| `total` | `all` | `solved`, `solved_prev` |
| `persons` | `wanted_found`, `wanted_surrendered`, `missing_found` | `count` |
| `rta` | `accidents`, `killed`, `injured` | `count` |

The list with names and coverage: [indicators](indicators.md).

## What is not extracted

* Narrative press releases in the section (`report_type = 'other'`) and the detailed lists of surrendered weapons.
* Russian and English texts (stored, not parsed).
* Video-only summaries of 2017–2018 (no text on the page).
