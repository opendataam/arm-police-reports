"""Armenian text helpers: sentences, sections, reporting period.

The daily summary is a short fixed-structure text. Sentences are split on the Armenian
full stop (``։``) and on the ASCII colon used in its place (not between digits, e.g.
``11:30``), and on line breaks. Each sentence is assigned a *section* by keywords.
"""

from __future__ import annotations

import datetime as dt
import re

MONTHS_GEN = {
    "հունվարի": 1, "փետրվարի": 2, "մարտի": 3, "ապրիլի": 4, "մայիսի": 5, "հունիսի": 6,
    "հուլիսի": 7, "օգոստոսի": 8, "սեպտեմբերի": 9, "հոկտեմբերի": 10, "նոյեմբերի": 11, "դեկտեմբերի": 12,
}
_MONTH_RE = "|".join(MONTHS_GEN)

SENT_SPLIT = re.compile(r"(?<!\d)[։:](?!\d)|\n")

# "հունիսի 3-ից 4-ը", "սեպտեմբերի 19-ից 22-ն", "հունվարի 31-ից փետրվարի 3-ը", "մարտի 12-ից 13", "հուլիսի 1-ից-2-ը"
# "2016 թ. դեկտեմբերի 31-ից 2017 թ. հունվարի 5-ը" (explicit years are ignored: the year is derived)
_YEAR = r"(?:\d{4}\s*թ\.?\s*)?"
PERIOD_RE = re.compile(
    rf"(?P<m1>{_MONTH_RE})\s*(?P<d1>\d{{1,2}})\s*-?\s*(?:ի\s*)?ից\s*-?\s*{_YEAR}(?:(?P<m2>{_MONTH_RE})\s*)?(?P<d2>\d{{1,2}})(?!\d)"
)
DAYS_RE = re.compile(r"[Աա]նցած\s+(\d+|մեկ)\s+օր")

SECTION_RULES: list[tuple[str, re.Pattern]] = [
    ("notice", re.compile(r"^(Ծանուցում|`+$|\*+$)")),
    ("crime_prev", re.compile(r"[Նն]ախկին(?:ու|ո)մ\s+կատարված\s+հանցագործ\w*?ից")),
    ("rta", re.compile(r"ճանապարհատրանսպորտային|ճանապարհա-տրանսպորտային|ՃՏՊ|ճանապարհային\s+պատահար|ավտովթար")),
    ("persons", re.compile(r"հետախուզվող|անհետ\s+կորած|[Կկ]ամավոր\s+ներկայացել")),
    ("weapons_detail", re.compile(r"^(Ընդհանուր|Ընհանուր)\s+առմամբ|հանձնվել\s+է\s+\d|միավոր\s+զենք")),
    ("crime", re.compile(r"[Բբ]ացահայտ|[Աա]րձանագր|[Գգ]րանց|[Մմ]ասնավորապես")),
]


def split_sentences(text: str) -> list[str]:
    out = []
    for part in SENT_SPLIT.split(text):
        s = part.strip(" \t,;")
        if s:
            out.append(s)
    return out


def classify(sentence: str) -> str:
    for name, rx in SECTION_RULES:
        if rx.search(sentence):
            return name
    return "narrative"


def parse_period(text: str, published: dt.date) -> tuple[dt.date, dt.date] | None:
    """Reporting period from a title or a text; the year comes from the publication date
    (a period that would end after publication belongs to the previous year)."""
    m = PERIOD_RE.search(text)
    if not m:
        return None
    m1 = MONTHS_GEN[m["m1"]]
    m2 = MONTHS_GEN[m["m2"]] if m["m2"] else m1
    d1, d2 = int(m["d1"]), int(m["d2"])
    year = published.year
    try:
        end = dt.date(year, m2, d2)
        if end > published + dt.timedelta(days=7):
            end = dt.date(year - 1, m2, d2)
        start = dt.date(end.year if m1 <= m2 else end.year - 1, m1, d1)
    except ValueError:
        return None
    if not (0 < (end - start).days <= 10):
        return None
    return start, end


def parse_days(text: str) -> int | None:
    m = DAYS_RE.search(text)
    if not m:
        return None
    return 1 if m.group(1) == "մեկ" else int(m.group(1))
