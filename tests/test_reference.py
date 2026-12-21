import re

from police_reports import reference as ref


def test_codes_unique_and_consistent():
    codes = [t["code"] for t in ref.CRIME_TYPES]
    assert len(codes) == len(set(codes))
    groups = {g[0] for g in ref.CRIME_GROUPS}
    for t in ref.CRIME_TYPES:
        assert t["group"] in groups, t["code"]
        assert t["parent"] is None or t["parent"] in codes, t["code"]
        assert t["parent"] != t["code"]
        if t["parent"]:
            assert ref.TYPE_BY_CODE[t["parent"]]["parent"] is None, "one level of parents"


def test_trilingual_names():
    for t in ref.CRIME_TYPES:
        assert t["hy"] and t["en"] and t["ru"], t["code"]
        assert re.search("[Ա-Ֆա-ֆ]", t["hy"]), t["code"]
        assert re.search("[А-Яа-яЁё]", t["ru"]), t["code"]
    for g in ref.CRIME_GROUPS:
        assert all(g[1:])
    for m in ref.MEASURES:
        assert len(m) == 7 and all(m)
    for item, row in ref.ITEMS.items():
        assert len(row) == 8 and all(row), item


def test_patterns_compile_and_match_examples():
    examples = {
        "խարդախության": "fraud",
        "անձնական ունեցվածքի գողության": "theft_personal",
        "գողության": "theft",
        "բնակարանային գողության": "theft_residential",
        "պետական հասարակական ունեցվածքի գողության": "theft_state",
        "մարմնական վնասվածք հասցնելու": "bodily_injury",
        "մահվան ելքով մարմնական վնասվածք հասցնելու": "bodily_injury_fatal",
        "սպանության փորձի": "murder_attempt",
        "սպանության": "murder",
        "ավազակային հարձակման": "armed_robbery",
        "կողոպուտի": "robbery",
        "ծեծի": "beating",
        "թմրամիջոցի հայտնաբերման": "drug_detection",
        "զենք զինամթերքի առգրավման": "weapons_seizure",
        "զենք զինամթերքի կամավոր հանձնման": "weapons_voluntary_surrender",
        "յուրացման կամ վատնման": "embezzlement",
        "պաշտոնեական լիազորությունների չարաշահման": "abuse_of_office",
        "կաշառակերության": "bribery",
        "ապօրինի ծառահատման": "illegal_logging",
        "վրաերթի": "hit_pedestrian",
    }
    for phrase, code in examples.items():
        assert ref.match_crime(phrase) == code, phrase


def test_w_does_not_cross_conjunctions():
    # two different types joined by "և" must not match as one
    assert ref.match_crime("խարդախության և գողության") is None
    assert ref.match_crime("ընտրական իրավունքի խախտման, խարդախության") is None


def test_keyword_fallback_word_boundaries():
    assert ref.match_fallback("հավաք անցկացնելուն կամ դրան մասնակցելուն խոչընդոտելու կամ հարկադրելու") != "tax_evasion"
    assert ref.match_fallback("հարկերը չվճարելու") == "tax_evasion"
