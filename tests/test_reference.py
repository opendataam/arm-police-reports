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


def test_wordings_of_the_2022_criminal_code():
    """Article names and their misspellings in the summaries of 2022-2026 (both sites)."""
    examples = {
        "հավաք անցկացնելուն կամ դրան մասնակցելուն խոչընդոտելու կամ հարկադրելու": "assembly_obstruction",
        "հավաք անցկացնելուն կամ դրան մասկանցելուն խոչընդոտելու կամ հարկադրելու": "assembly_obstruction",
        "հավաքին մասնակցելու համար նյութապես շահագրգռելու": "assembly_obstruction",
        "չարաշահումները հրապարակային սակարկություններ կամ գնումներ անցկացնելիս": "procurement_abuse",
        "բանկային գաղտնիքն ապօրինի հրապարակելու": "commercial_secret",
        "արգելանքի տակ գտնվող գույքի նկատմամբ ապօրինի արարք կատարելու": "seized_property_misconduct",
        "նոտարին սուտ տեղեկություն հայտնելու": "false_info_to_registry",
        "քկագ սուտ տեղեկություններ հաղորդելու": "false_info_to_registry",
        "ծառերը կամ թփերը անզգուշությամբ ոչնչացնելու": "negligent_forest_damage",
        "հուշարձաններ ոչնչացնելու": "monuments_damage",
        "հնագիտական օբյեկտներ ոչնչացնելու": "monuments_damage",
        "պատմության և մշակութային հուշարձանները ոչնչացնելու կամ վնասելու": "monuments_damage",
        "տրանսպորտային միջոցի կամ հրազենի նույնականացման տարրերը կեղծելու կամ ջնջելու": "plate_forgery",
        "ավտոմեքենայի նույնականացման տարրերը կեղծելու": "plate_forgery",
        "ձերբակալվածների կամ կալանավորվածների պահման վայրում կամ քրեակատարողական հիմնարկում կյանքի կամ առողջության համար վտանգ ներկայացնող"
        " առարկաներ պահելու": "prohibited_items_in_custody",
        "ֆիզիկական կամ հոգեկան տառապանք պատճառելու": "torture",
        "ֆիզիկական ուժեղ ցավ կամ հոգեկան ուժեղ տառապանք պատճառելու": "torture",
        "քրեական վարույթի տվյալները հրապարակելու": "justice_other",
        "լրագրողին խոչընդոտելու": "journalist_obstruction",
        "սնանկության ընթացքում անօրինական գործողություններ կատարելու": "bankruptcy_misconduct",
        "երեխային հակահասարակական գործողություններ կատարելուն ներգրավելու": "involving_minor",
        "փաստաթղթեր հափշտակելու": "document_theft",
        "կանխիկ դրամական միջոցների և կամ վճարային գործիքների մաքսանենգության": "cash_smuggling",
        "միջնորդության": "bribe_mediation",
        # misspellings of the source
        "խուլիգանութան": "hooliganism",
        "անառկաբարո արարք կատարելու": "debauchery",
        "բուժաշխատաողի կողմից մասնագիտական պարտականությունները չկատարելու": "medical_negligence",
        "հոգեական ներգործության": "psychological_violence",
        "մարմնական վնասվածք պաճառելու": "bodily_injury",
        "տրանասպորտային միջոցի նույնականցման տարրերը կեղծելու": "plate_forgery",
        "վստահված գույքի հափտակման": "embezzlement",
        "աշխատանքի պաշպանության կանոնները խախտելու": "labour_safety",
        "պաշտոնատար անձի ծառայողական գործունությանը միջամտելու": "interference_with_official",
    }
    for phrase, code in examples.items():
        assert ref.match_crime(phrase) == code, phrase
    # involving a child in prostitution or pornography is not "antisocial acts": it stays with the sexual crimes (keyword)
    assert ref.match_crime("երեխային պոռնկության հետ կապված գործողություններ կատարելուն ներգրավելու") is None
