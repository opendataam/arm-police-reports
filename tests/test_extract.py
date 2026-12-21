"""Extraction on real sentences of every template."""

from pathlib import Path

from police_reports.extract import extract, segment_types
from police_reports.parsers.report import parse_report_page
from police_reports.utils import read_gz_text

FIX = Path(__file__).parent / "fixtures"


def obs(text):
    """{indicator_code: summed value} of a text."""
    out = {}
    for o in extract(text).observations:
        out[o.indicator_code] = out.get(o.indicator_code, 0) + o.value
    return out


def test_t2013_registered_solved_and_lists():
    text = read_gz_text(FIX / "report_hy_2016-05-19.html.gz")
    ex = extract(parse_report_page(text).text)
    assert ex.template == "t2013"
    v = {}
    for o in ex.observations:
        v[o.indicator_code] = v.get(o.indicator_code, 0) + o.value
    assert v["crime.armed_robbery.registered"] == 1 and v["crime.armed_robbery.solved"] == 1
    assert v["crime.bodily_injury.registered"] == 5 and v["crime.bodily_injury.solved"] == 5
    assert v["crime.theft.solved"] == 8
    assert v["crime.fraud.solved"] == 10
    assert v["crime.tax_evasion.solved"] == 4
    assert v["crime.computer_crime.solved"] == 1 and v["crime.bribery.solved"] == 1
    # crimes committed earlier
    assert v["crime.murder_attempt.solved_prev"] == 1 and v["crime.robbery.solved_prev"] == 1
    assert v["crime.bodily_injury.solved_prev"] == 2 and v["crime.theft.solved_prev"] == 3
    # road traffic
    assert v["rta.accidents.count"] == 13 and v["rta.killed.count"] == 2 and v["rta.injured.count"] == 22
    assert ex.days_stated == 1
    assert not ex.unparsed


def test_t2013_registered_of_which_solved():
    v = obs("Ըստ ոստիկանության օպերատիվ հաղորդագրությունների ամփոփագրերի՝ մարտի 19-ից 20-ը հանրապետությունում "
            "արձանագրված մարմնական վնասվածք հասցնելու 7 դեպքից բացահայտվել է 6-ը։")
    assert v == {"crime.bodily_injury.registered": 7, "crime.bodily_injury.solved": 6}


def test_t2018_total_breakdown_prev_persons_rta():
    text = (
        "Ըստ ոստիկանության օպերատիվ հաղորդագրությունների ամփոփագրերի` հունվարի 7-ից 10-ը Հայաստանի Հանրապետության "
        "ոստիկանության ստորաբաժանումները բացահայտել են հանցագործության 161 դեպք, որից 12-ը՝ նախկինում կատարված։\n"
        "Մասնավորապես՝ անձնական ունեցվածքի գողության՝ 63, թմրամիջոցի հայտնաբերման՝ 15, մարմնական վնասվածք պատճառելու և "
        "ընտանեկան բռնության՝ 13-ական, խարդախության՝ 11, բնակարանային գողության ու ծեծի՝ 4-ական, յուրացնելու կամ "
        "վատնելու, խուլիգանության և ահաբեկչության մասին սուտ հաղորդում տալու՝ 2-ական դեպք։\n"
        "Հայտնաբերվել է 1 անհետ կորած, 13 հետախուզվող։\nԿամավոր ներկայացել է 12 հետախուզվող։\n"
        "Գրանցվել է զենք-զինամթերքի կամավոր հանձնման 9 դեպք։\n"
        "Նախկինում կատարված հանցագործություններից բացահայտվել է անձնական ունեցվածքի գողության՝ 8, ավտոմեքենա "
        "փախցնելու՝ 2, բնակարանային գողության և կողոպուտի 1-ական դեպք։\n"
        "Անցած 3 օրվա ընթացքում հանրապետությունում արձանագրվել է ճանապարհատրանսպորտային 27 պատահար. 5 մարդ զոհվել է, "
        "46-ը՝ ստացել տարբեր աստիճանի մարմնական վնասվածքներ։"
    )
    ex = extract(text)
    assert ex.template == "t2018"
    v = obs(text)
    assert v["total.all.solved"] == 161 and v["total.all.solved_prev"] == 12
    assert v["crime.theft_personal.solved"] == 63
    assert v["crime.bodily_injury.solved"] == 13 and v["crime.domestic_violence.solved"] == 13
    assert v["crime.beating.solved"] == 4 and v["crime.theft_residential.solved"] == 4
    assert v["crime.embezzlement.solved"] == 2 and v["crime.false_terror_report.solved"] == 2
    assert v["persons.missing_found.count"] == 1 and v["persons.wanted_found.count"] == 13
    assert v["persons.wanted_surrendered.count"] == 12
    assert v["crime.weapons_voluntary_surrender.registered"] == 9
    assert v["crime.theft_personal.solved_prev"] == 8 and v["crime.car_hijacking.solved_prev"] == 2
    assert v["crime.robbery.solved_prev"] == 1
    assert v["rta.accidents.count"] == 27 and v["rta.killed.count"] == 5 and v["rta.injured.count"] == 46
    assert ex.days_stated == 3
    assert not ex.unparsed


def test_t2025_bullets_and_implicit_lists():
    text = read_gz_text(FIX / "report_hy_2026-03-10.html.gz")
    ex = extract(parse_report_page(text).text)
    assert ex.template == "t2025"
    v, implicit = {}, set()
    for o in ex.observations:
        v[o.indicator_code] = v.get(o.indicator_code, 0) + o.value
        if o.implicit:
            implicit.add(o.indicator_code)
    assert v["total.all.solved"] == 135 and v["total.all.solved_prev"] == 9
    assert v["crime.driving_without_license.solved"] == 43
    assert v["crime.fraud.solved"] == 12
    assert v["crime.bodily_injury.solved"] == 6 and v["crime.theft_personal.solved"] == 6
    assert v["crime.armed_robbery.solved"] == 1 and "crime.armed_robbery.solved" in implicit
    assert v["crime.theft_personal.solved_prev"] == 6
    # a bullet line without the apostrophe after "դեպք"
    assert v["crime.extortion.solved_prev"] == 1 and v["crime.murder.solved_prev"] == 1
    assert v["persons.wanted_found.count"] == 11 and v["persons.missing_found.count"] == 2
    assert v["rta.accidents.count"] == 14 and v["rta.killed.count"] == 1 and v["rta.injured.count"] == 24


def test_ambiguous_number_is_not_recorded():
    ex = extract("Մասնավորապես՝ խարդախության՝ 5, անձնական ունեցվածքի գողության և խարդախության՝ 2 դեպք")
    assert [o.indicator_code for o in ex.observations] == ["crime.fraud.solved"]
    assert [u.reason for u in ex.unparsed] == ["ambiguous"]


def test_ages_and_dates_are_not_counts():
    v = obs("Մասնավորապես՝ տասնվեց տարին չլրացած անձի հետ սեռական հարաբերություն ունենալու՝ 2, "
            "16 տարին չլրացած անձի նկատմամբ անառակաբարո գործողություններ կատարելու 1 դեպք")
    assert v == {"crime.sex_with_minor.solved": 2, "crime.debauchery.solved": 1}


def test_names_with_commas_and_verb_continuations():
    found, unknown = segment_types("փաստաթղթեր, դրոշմներ, կնիքներ, ձևաթղթեր կեղծելու, իրացնելու կամ օգտագործելու, խարդախության")
    assert [f[0] for f in found] == ["document_forgery", "fraud"] and not unknown
    found, _ = segment_types("թմրամիջոցների, հոգեմետ նյութերի և դրանց պրեկուրսորների մաքսանենգության")
    assert [f[0] for f in found] == ["drug_smuggling"]


def test_keyword_fallback_is_marked():
    found, unknown = segment_types("ինչ որ թմրանյութային անհայտ արարքի")
    assert found and found[0][0] == "drug_other" and found[0][2] == "keyword"
    found, unknown = segment_types("բոլորովին անհայտ բանի")
    assert not found and unknown


def test_rta_casualties_on_their_own_lines():
    # t2025: the sentence about the casualties stands on a separate line after the number of accidents
    assert obs("ՃՏՊ վիճակագրություն\nԱնցած 1 օրում գրանցվել է 17 ավտովթար․\n"
               "19 մարդ ստացել է տարբեր աստիճանի մարմնական վնասվածքներ\n`") == {
        "rta.accidents.count": 17, "rta.injured.count": 19}
    assert obs("ՃՏՊ վիճակագրություն՝\nԱնցած մեկ օրում գրանցված 17 ավտովթարի հետևանքով․\n"
               "1 քաղաքացի զոհվել է\n19-ը՝ ստացել տարբեր աստիճանի մարմնական վնասվածքներ") == {
        "rta.accidents.count": 17, "rta.killed.count": 1, "rta.injured.count": 19}
    assert obs("Անցած 1 օրում գրանցված 31 ավտովթարի հետևանքով\n"
               "2 մարդ մահացել է, 41 մարդ ստացել է տարբեր աստիճանի մարմնական վնասվածքներ") == {
        "rta.accidents.count": 31, "rta.killed.count": 2, "rta.injured.count": 41}
    # the number of killed is in the first sentence, the injured follow
    assert obs("Անցած 3 օրում գրանցվել է 42 ավտովթար, 3 մարդ մահացել է\n"
               "65-ը ստացել է տարբեր աստիճանի մարմնական վնասվածքներ") == {
        "rta.accidents.count": 42, "rta.killed.count": 3, "rta.injured.count": 65}
    ex = extract("Անցած 1 օրում գրանցվել է 17 ավտովթար․\n19 մարդ ստացել է տարբեր աստիճանի մարմնական վնասվածքներ")
    assert [(s.section, s.n_numbers, s.n_parsed) for s in ex.sentences] == [("rta", 2, 1), ("rta", 1, 1)]
    assert ex.days_stated == 1


def test_rta_casualties_only_right_after_the_accidents():
    # a sentence with a number and "received" elsewhere in the text is not a casualty figure
    text = ("Անցած 1 օրում գրանցվել է 17 ավտովթար։ Հայտնաբերվել է 2 հետախուզվող։ "
            "3 մարդ ստացել է տարբեր աստիճանի մարմնական վնասվածքներ։")
    assert obs(text) == {"rta.accidents.count": 17, "persons.wanted_found.count": 2}
    assert obs("Քննության ընթացքում 3 մարդ ստացել է ծանուցում։") == {}


def test_rta_injured_after_a_pause_mark_or_a_dash():
    assert obs("Անցած 1 օրվա ընթացքում հանրապետությունում արձանագրվել է ճանապարհատրանսպորտային 9 պատահար. "
               "15 մարդ՝ ստացել տարբեր աստիճանի մարմնական վնասվածքներ։") == {
        "rta.accidents.count": 9, "rta.injured.count": 15}
    assert obs("Անցած 1 օրում գրանցվել է 23 ավտովթար․ 29 մարդ` ստացել տարբեր աստիճանի մարմնական վնասվածքներ") == {
        "rta.accidents.count": 23, "rta.injured.count": 29}
    assert obs("Անցած 1 օրվա ընթացքում հանրապետությունում արձանագրվել է ճանապարհատրանսպորտային 13 պատահար. "
               "1 մարդ զոհվել է, 13–ը՝ ստացել տարբեր աստիճանի մարմնական վնասվածքներ։") == {
        "rta.accidents.count": 13, "rta.killed.count": 1, "rta.injured.count": 13}


def test_article_names_with_commas_and_conjunctions_2025():
    """Lists without numbers of 2025-2026: one article name can span several comma or "և" separated parts."""
    found, unknown = segment_types(
        "ապօրինի կերպով հրազեն պատրաստելու, դրանք ձևափոխելու կամ նորոգելու, ուրիշի գույքն ապօրինաբար օգտագործելու, "
        "իրացման նպատակով կեղծ ալկոհոլային խմիչքների և այլ արտադրանքի շրջանառության, կաշառք տալու, ստանալու, միջնորդության, "
        "փաստաթղթեր, դրոշմներ կնիքներ հափշտակելու, շորթելու, հավաք անցկացնելուն նպաստելու, հավաք անցկացնելուն կամ դրան մասնակցելուն խոչընդոտելու, "
        "անվտանգության պահանջներին չհամապատասխանող հումքերի և ապրանքների շրջանառության")
    assert [f[0] for f in found] == ["illegal_arms", "unlawful_use_of_property", "unsafe_goods", "bribe_giving", "bribe_mediation",
                                     "document_theft", "assembly_obstruction", "unsafe_goods"]
    assert {f[2] for f in found} == {"pattern"} and not unknown


def test_registered_without_the_auxiliary_verb():
    # "Գրանցվել [է] ...": the dropped auxiliary verb changes neither the type nor the measure
    for text in ("Գրանցվել է զենք-զինամթերք կամավոր հանձնելու 2 դեպք", "Գրանցվել զենք-զինամթերք կամավոր հանձնելու 2 դեպք"):
        ex = extract("Բացահայտվել է 10 հանցագործություն։\n" + text)
        o = [o for o in ex.observations if o.crime_code == "weapons_voluntary_surrender"]
        assert [(x.measure, x.value, x.match_kind) for x in o] == [("registered", 2, "pattern")], text
