import datetime as dt
from pathlib import Path

from police_reports.parsers.report import normalize, parse_report_page
from police_reports.parsers.text import classify, parse_days, parse_period, split_sentences
from police_reports.utils import read_gz_text

FIX = Path(__file__).parent / "fixtures"


def page(name):
    return parse_report_page(read_gz_text(FIX / name))


def test_report_page_hy():
    p = page("report_hy_2016-05-19.html.gz")
    assert p.title.startswith("Օպերատիվ իրավիճակը հանրապետությունում")
    assert p.published_at.startswith("2016-05-19")
    assert "ավազակային հարձակման 1 և մարմնական վնասվածք հասցնելու 5 դեպքերը բացահայտվել են" in p.text
    assert "Ծանուցում" in p.text


def test_report_page_en_translation():
    p = page("report_en_2016-05-19.html.gz")
    assert "Criminal situation" in p.title
    assert "10 cases of swindling" in p.text


def test_normalize():
    assert normalize("a\u00a0b  c\u200b\n\n d") == "a b c\nd"


def test_split_sentences_keeps_numbers():
    s = split_sentences("Բացահայտվել է 1:2 դեպք։ Հայտնաբերվել է 3 հետախուզվող\nԱնցած 1 օրում")
    assert s == ["Բացահայտվել է 1:2 դեպք", "Հայտնաբերվել է 3 հետախուզվող", "Անցած 1 օրում"]


def test_classify():
    assert classify("Նախկինում կատարված հանցագործություններից բացահայտվել է գողության 3 դեպք") == "crime_prev"
    assert classify("Անցած 1 օրում գրանցվել է 14 ավտովթար") == "rta"
    assert classify("Հայտնաբերվել է 11 հետախուզվող") == "persons"
    assert classify("Մասնավորապես՝ խարդախության՝ 11") == "crime"
    assert classify("Ծանուցում. Հանցագործության համար մեղադրվողը համարվում է անմեղ") == "notice"


def test_period_ordinary_and_monday():
    assert parse_period("Օպերատիվ իրավիճակը հանրապետությունում՝ մայիսի 18-ից 19-ը", dt.date(2016, 5, 19)) == (
        dt.date(2016, 5, 18), dt.date(2016, 5, 19))
    assert parse_period("հունվարի 7-ից 10-ը", dt.date(2022, 1, 10)) == (dt.date(2022, 1, 7), dt.date(2022, 1, 10))


def test_period_across_months_and_years():
    assert parse_period("նոյեմբերի 30-ից դեկտեմբերի 1-ը", dt.date(2017, 12, 1)) == (dt.date(2017, 11, 30), dt.date(2017, 12, 1))
    assert parse_period("դեկտեմբերի 29-ից հունվարի 2-ը", dt.date(2023, 1, 2)) == (dt.date(2022, 12, 29), dt.date(2023, 1, 2))


def test_period_rejects_nonsense():
    assert parse_period("Հունիսի 26-ին ոստիկանության ծառայողները", dt.date(2016, 6, 27)) is None


def test_days():
    assert parse_days("Անցած 3 օրվա ընթացքում հանրապետությունում արձանագրվել է") == 3
    assert parse_days("Անցած 1 օրում գրանցվել է 14 ավտովթար") == 1
