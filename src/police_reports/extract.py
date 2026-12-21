"""Extraction of indicator values from the Armenian text of a daily summary.

The texts follow a few templates (see docs/en/methodology.md):

* t2013 (2013-2017) — "registered X N cases, of which M solved", "X N and Y M cases were
  all solved", "solved: X N, Y M cases";
* t2018 (2018-2024) — "the police solved N crimes, of which M committed earlier.
  In particular: X N, Y and Z 2 cases each, ...";
* t2025 (2025-2026) — "N crimes solved, of which M earlier. In particular:
  ☑️N cases: X, Y, ...", "also solved: X, Y, ... cases" (no number: at least one each).

A statistical sentence is reduced to (count, phrase) items; phrases are matched to crime
types with the dictionary of ``reference.CRIME_TYPES`` (greedy longest match over the
atoms of the phrase split at commas and conjunctions, because the names of many
Criminal Code articles contain commas and "and" themselves).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .parsers.text import PERIOD_RE, classify, parse_days, split_sentences
from .reference import match_crime_pattern, match_fallback

# ---------------------------------------------------------------------------
# results
# ---------------------------------------------------------------------------


@dataclass
class Observation:
    sentence_no: int
    item_no: int
    indicator_group: str      # crime | total | persons | weapons | rta
    crime_code: str | None
    item: str | None          # for non-crime groups: accidents, killed, wanted_found, ...
    measure: str
    value: int
    distributive: bool = False
    implicit: bool = False
    phrase: str | None = None
    match_kind: str | None = None   # pattern | keyword (crime items only)
    pattern: str | None = None

    @property
    def indicator_code(self) -> str:
        return f"{self.indicator_group}.{self.crime_code or self.item}.{self.measure}"


@dataclass
class Unparsed:
    sentence_no: int
    section: str
    number: str | None
    fragment: str
    reason: str


@dataclass
class Sentence:
    sentence_no: int
    section: str
    text: str
    n_numbers: int = 0
    n_parsed: int = 0


@dataclass
class Extraction:
    sentences: list[Sentence] = field(default_factory=list)
    observations: list[Observation] = field(default_factory=list)
    unparsed: list[Unparsed] = field(default_factory=list)
    days_stated: int | None = None
    template: str | None = None


# ---------------------------------------------------------------------------
# patterns
# ---------------------------------------------------------------------------

# a count: "12", "12-ական", "12 -ական", "12-ը", "1դեպք"; not part of a decimal, a time or a year
NUM = r"(?<![\d.,])(\d{1,4})(?![\d]|[.,]\d)"
DISTR = r"\s*-?\s*ական"
APOS = r"[՝`'’]"  # Armenian "but" mark and lookalikes used as a pause before numbers

RE_NUM = re.compile(NUM + rf"(?P<distr>{DISTR})?(?:\s*-?\s*[ըն](?![ա-ֆ]))?")

# totals: "բացահայտել են հանցագործության 72 դեպք", "բացահայտվել է 160 հանցագործություն"
RE_TOTAL = re.compile(rf"(?:հանցագործության\s*{APOS}?\s*{NUM}\s*դեպք|{NUM}\s+հանցագործություն(?!ներից))")
# "այդ թվում՝ 7-ը նախկինում կատարված", "որից 1-ը՝ նախկինում կատարված", "որոնցից 4-ը՝ նախկինում"
RE_TOTAL_PREV = re.compile(rf"(?:այդ\s+թվում|որոնցից|որից)\s*{APOS}?\s*{NUM}\s*-?\s*[ըն]?\s*{APOS}?\s*նախկին(?:ու|ո)մ")

# registered N of which solved M: "X 39 դեպքից բացահայտվել է 32-ը", "X 18 դեպքից՝ 16-ը"
RE_PAIR = re.compile(
    rf"{NUM}\s*դեպք(?:եր)?ից\s*{APOS}?\s*(?:,\s*)?(?:բացահա(?:յ)?տվել(?:\s+(?:է|են))?\s*{APOS}?\s*)?{NUM}\s*-?\s*[ըն]?(?![ա-ֆ\d])"
)

# number-first items (t2025): "☑️13-ական դեպք՝ X, Y,", "7 դեպք՝ X"
RE_BULLET_NO_APOS = re.compile(r"^(\W{0,4}\d{1,4}\s*(?:-?\s*ական)?\s*դեպք)\s+(?=[ա-ֆ])")
RE_NUMFIRST = re.compile(rf"{NUM}(?P<distr>{DISTR})?\s*դեպք\s*{APOS}\s*")

# markers that decide the measure of the items around them
RE_SOLVED_BEFORE = re.compile(r"[Բբ]ացահայտ(?:վ)?ել\s+(?:է|են)|[Մմ]ասնավորապես")
# "Գրանցվել զենք-զինամթերք կամավոր հանձնելու 1 դեպք": the auxiliary verb is sometimes dropped
RE_REG_BEFORE = re.compile(r"[Աա]րձանագրվել\s+(?:է|են)|[Գգ]րանցվել(?:\s+(?:է|են))?(?![ա-ֆ])")
RE_ALL_SOLVED_AFTER = re.compile(r"դեպք(?:եր)?(?:[ըն])?\s+(?:էլ\s+)?բացահայտվել\s+են|դեպք(?:եր)?(?:[ըն])?\s+բացահայտվել\s+է")
RE_REGISTERED_ADJ = re.compile(r"[Աա]րձանագրված|[Գգ]րանցված")

# persons
RE_MISSING = re.compile(rf"{NUM}\s+անհետ\s+կորած")
RE_WANTED = re.compile(rf"{NUM}\s+հետախուզվող")
RE_SURRENDER = re.compile(rf"[Կկ]ամավոր\s+ներկայացել\s+(?:է|են)\s*{APOS}?\s*{NUM}")
RE_SURRENDER2 = re.compile(rf"{NUM}\s*-?\s*[ըն]?\s*{APOS}?\s*(?:հետախուզվող(?:ներ)?\s+)?(?:\S+\s+)?կամավոր\s+ներկայացել")

# road traffic accidents
RE_RTA_ACC = re.compile(rf"(?:ճանապարհատրանսպորտային|ճանապարհա-տրանսպորտային)\s*{NUM}\s*պատահար|{NUM}\s*(?:ավտովթար|ճանապարհատրանսպորտային\s+պատահար|ՃՏՊ)")
RE_RTA_KILLED = re.compile(rf"{NUM}\s*(?:մարդ|անձ|քաղաքացի)?\s*(?:զոհվել|մահացել)")
# "22 մարդ ստացել է", "13-ը՝ ստացել", "13–ը՝ ստացել", "15 մարդ՝ ստացել", "3-ն էլ վիրավորվել"
RE_RTA_INJURED = re.compile(
    rf"{NUM}\s*[-–—]?\s*[ըն]?\s*{APOS}?\s*(?:մարդ|անձ|քաղաքացի)?\s*{APOS}?\s*(?:էլ\s+)?(?:ստացել|վիրավորվել)"
)
RTA_ITEMS = ((RE_RTA_ACC, "accidents"), (RE_RTA_KILLED, "killed"), (RE_RTA_INJURED, "injured"))

# clutter removed from phrases before dictionary matching
CLUTTER = [
    r"[Մմ]ասնավորապես", r"[Բբ]ացահայտ(?:վ)?ել\s+(?:է|են)", r"[Աա]րձանագրվել\s+(?:է|են)", r"[Գգ]րանցվել(?:\s+(?:է|են))?(?![ա-ֆ])",
    r"[Աա]րձանագրված", r"[Գգ]րանցված", r"[Նն]ախկին(?:ու|ո)մ\s+կատարված\s+հանցագործ\w*?(?:\s+դեպքեր)?ից", r"^նաև\b",
    r"^(?:իսկ|և|ու)\s+", r"[Աա]րձանագրվել\s+են",
    r"դեպք(?:եր)?(?:[ըն])?(?:\s+էլ)?(?:\s+բացահայտվել\s+(?:է|են))?$", r"դեպք(?:եր)?ից$", r"^\s*(?:այլ|և\s+այլ)\s*$",
    r"[☑✅✔️•▪\-–—]+", r"^\d+\s*(?:-?\s*ական)?\s*$",
]
RE_CLUTTER = re.compile("|".join(f"(?:{c})" for c in CLUTTER))
RE_INTRO = re.compile(r"^.*(?:ամփոփագրերի|ժամանակահատվածում|հանրապետությունում|ստորաբաժանումների\s+կողմից|ստորաբաժանումները)\s*" + APOS + r"?")
RE_AGE = re.compile(r"(?<!\d)(\d{1,2})(\s*(?:-?\s*ամյա|տարին\s+չլրացած|տարեկան))")
AGE_WORDS = {"14": "տասնչորս", "16": "տասնվեց", "18": "տասնութ"}
RE_SEP = re.compile(r"\s*,\s*|\s+և\s+|\s+ու\s+|\s+ինչպես\s+նաև\s+|\s*;\s*")


def norm_phrase(s: str) -> str:
    s = re.sub(r"[՝`'’«»\"“”()\-–—]", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" ,.;:-–—")
    return s.lower()


def _atoms(text: str) -> list[tuple[int, int]]:
    """Spans of the atoms of ``text`` separated by commas / conjunctions."""
    spans, pos = [], 0
    for m in RE_SEP.finditer(text):
        if m.start() > pos:
            spans.append((pos, m.start()))
        pos = m.end()
    if pos < len(text):
        spans.append((pos, len(text)))
    return spans


def _clean(s: str) -> str:
    prev = None
    while prev != s:
        prev = s
        s = RE_CLUTTER.sub(" ", s)
        s = norm_phrase(s)
    s = re.sub(r"\s*,\s*", ", ", s)
    return re.sub(r"(?:,\s*)+", ", ", s).strip(" ,")


def segment_types(text: str) -> tuple[list[tuple[str, str, str, str | None]], list[str]]:
    """Split a phrase into crime types: greedy longest dictionary match over its atoms;
    runs of unmatched atoms are classified with the keyword fallback.

    Returns ([(crime_code, phrase, match_kind, pattern)], [unknown phrases])."""
    spans = _atoms(text)
    found: list[tuple[str, str, str, str | None]] = []
    unknown: list[str] = []
    run: list[str] = []

    def flush_run():
        """Unknown atoms: each atom with a keyword starts an item, atoms without one continue the
        previous item; neighbouring items of the same broad type are merged."""
        if not run:
            return
        chunks: list[list] = []  # [code | None, [atoms]]
        for atom in run:
            code = match_fallback(atom)
            if chunks and (code is None or code == chunks[-1][0] or chunks[-1][0] is None):
                chunks[-1][1].append(atom)
                chunks[-1][0] = chunks[-1][0] or code
            else:
                chunks.append([code, [atom]])
        for code, atoms in chunks:
            phrase = ", ".join(atoms)
            if code:
                found.append((code, phrase, "keyword", None))
            else:
                unknown.append(phrase)
        run.clear()

    i = 0
    while i < len(spans):
        hit = None
        for j in range(min(len(spans), i + 10), i, -1):
            phrase = _clean(text[spans[i][0]:spans[j - 1][1]])
            if not phrase or len(phrase) > 400:
                continue
            m = match_crime_pattern(phrase)
            if m:
                hit = (j, m[0], phrase, m[1])
                break
        if hit:
            flush_run()
            j, code, phrase, pattern = hit
            found.append((code, phrase, "pattern", pattern))
            i = j
        else:
            atom = _clean(text[spans[i][0]:spans[i][1]])
            if atom and RE_VERB_ONLY.fullmatch(atom) and found and not run:
                # "փաստաթղթեր կեղծելու, իրացնելու կամ օգտագործելու": verbs continue the previous type
                code, phrase, kind, pattern = found[-1]
                found[-1] = (code, f"{phrase}, {atom}", kind, pattern)
            elif atom and ((RE_VERB_ONLY.fullmatch(atom) and run) or not RE_FILLER.fullmatch(atom)):
                run.append(atom)
            i += 1
    flush_run()
    return found, unknown


_VERB = r"(?:(?:կամ|և|ու) )?\S+(?:լու|լուն)"
RE_VERB_ONLY = re.compile(rf"{_VERB}(?:,? {_VERB})*")
RE_FILLER = re.compile(r"(?:և|ու|իսկ|ինչպես|նաև|այլ|որից|որոնցից|այդ թվում|դեպք(?:եր)?|n|ը|ն|ա)")


# ---------------------------------------------------------------------------
# extraction
# ---------------------------------------------------------------------------


class _Ctx:
    def __init__(self, ex: Extraction, sno: int, section: str):
        self.ex, self.sno, self.section = ex, sno, section
        self.item = 0
        self.sentence = ex.sentences[-1]

    def add(self, group, crime_code, item, measure, value, distributive=False, implicit=False, phrase=None,
            match_kind=None, pattern=None):
        self.item += 1
        self.ex.observations.append(Observation(self.sno, self.item, group, crime_code, item, measure, int(value),
                                                distributive, implicit, phrase, match_kind, pattern))

    def miss(self, number, fragment, reason):
        self.ex.unparsed.append(Unparsed(self.sno, self.section, number, fragment.strip()[:300], reason))


def _mask(s: str, spans: list[tuple[int, int]]) -> str:
    chars = list(s)
    for a, b in spans:
        for k in range(a, b):
            chars[k] = " "
    return "".join(chars)


def _measure_at(s: str, pos: int, end: int, section: str) -> str:
    """Measure of an item at [pos, end) of the sentence."""
    if section == "crime_prev":
        return "solved_prev"
    after = RE_ALL_SOLVED_AFTER.search(s, end)
    before = [m for m in RE_SOLVED_BEFORE.finditer(s, 0, pos)] + [m for m in RE_REG_BEFORE.finditer(s, 0, pos)]
    last_before = max(before, key=lambda m: m.end()) if before else None
    # "X N ... cases were (all) solved": the registered cases are all solved
    if (after and not any(m.start() > end and m.start() < after.start() for m in RE_SOLVED_BEFORE.finditer(s))
            and (not last_before or RE_REGISTERED_ADJ.search(s, 0, pos) or last_before.re is RE_REG_BEFORE)):
        return "registered_solved"
    if last_before is None:
        return "registered_solved" if after else ("registered" if RE_REGISTERED_ADJ.search(s, 0, pos) else "solved")
    return "registered" if last_before.re is RE_REG_BEFORE else "solved"


def _emit_items(ctx: _Ctx, measure: str, value: int, distributive: bool, phrase_text: str, number: str) -> None:
    found, unknown = segment_types(phrase_text)
    if not found:
        ctx.miss(number, " | ".join(unknown) or phrase_text, "unknown_phrase" if unknown else "no_phrase")
        return
    if len(found) > 1 and not distributive:
        # several types for one number without "-ական" ("each"): the source is ambiguous
        # (a total for the group or a count for each type), so nothing is recorded
        ctx.miss(number, phrase_text, "ambiguous")
        return
    if unknown:
        ctx.miss(number, " | ".join(unknown), "unknown_phrase")
    measures = ["registered", "solved"] if measure == "registered_solved" else [measure]
    for code, phrase, kind, pattern in found:
        for m in measures:
            ctx.add("crime", code, None, m, value, distributive=distributive, phrase=phrase, match_kind=kind, pattern=pattern)
    ctx.sentence.n_parsed += 1


def _crime_sentence(ctx: _Ctx, s: str) -> None:
    s = RE_AGE.sub(lambda m: AGE_WORDS.get(m.group(1), "n") + m.group(2), s)  # "16 տարին չլրացած" is not a count
    masked: list[tuple[int, int]] = [m.span() for m in PERIOD_RE.finditer(s)]  # dates of the period are not counts
    s = _mask(s, masked)
    # totals
    if ctx.section != "crime_prev":
        for m in RE_TOTAL.finditer(s):
            pre = s[max(0, m.start() - 60):m.start()]
            if re.search(r"[Բբ]ացահայտ", pre + s[m.start():m.end()]) or re.search(r"[Բբ]ացահայտ", s[m.end():m.end() + 30]):
                ctx.add("total", None, "all", "solved", m.group(1) or m.group(2))
                ctx.sentence.n_parsed += 1
                masked.append(m.span())
        for m in RE_TOTAL_PREV.finditer(s):
            ctx.add("total", None, "all", "solved_prev", m.group(1))
            ctx.sentence.n_parsed += 1
            masked.append(m.span())
    # registered N of which solved M
    t = _mask(s, masked)
    last = 0
    for m in RE_PAIR.finditer(t):
        start = _phrase_start(t, m.start(), last)
        before = list(RE_NUM.finditer(t, start, m.start()))
        if before:  # "... 1 դեպքը բացահայտվել է, X 5 դեպքից 3-ը": the phrase starts after the last number
            start = before[-1].end()
        phrase = t[start:m.start()]
        found, unknown = segment_types(phrase)
        if found:
            code, ph, kind, pattern = found[-1]
            ctx.add("crime", code, None, "registered", m.group(1), phrase=ph, match_kind=kind, pattern=pattern)
            ctx.add("crime", code, None, "solved", m.group(2), phrase=ph, match_kind=kind, pattern=pattern)
            ctx.sentence.n_parsed += 2
            if len(found) > 1 or unknown:
                ctx.miss(m.group(1), phrase, "ambiguous")
        else:
            ctx.miss(m.group(1), " | ".join(unknown) or phrase, "unknown_phrase")
        masked.append((start, m.end()))
        last = m.end()
    t = _mask(s, masked)
    # number-first items (t2025)
    nf = list(RE_NUMFIRST.finditer(t))
    if nf:
        for k, m in enumerate(nf):
            stop = nf[k + 1].start() if k + 1 < len(nf) else len(t)
            measure = _measure_at(t, m.start(), m.end(), ctx.section)
            _emit_items(ctx, measure, int(m.group(1)), bool(m.group("distr")), t[m.end():stop], m.group(1))
        return
    # phrase-number items
    nums = [m for m in RE_NUM.finditer(t)]
    last = 0
    for m in nums:
        start = _phrase_start(t, m.start(), last)
        phrase = t[start:m.start()]
        measure = _measure_at(t, m.start(), m.end(), ctx.section)
        _emit_items(ctx, measure, int(m.group(1)), bool(m.group("distr")), phrase, m.group(1))
        last = m.end()
    # t2025: "Բացահայտվել է X, Y, ... դեպքեր" — types without counts (at least one each)
    if not nums and re.search(r"դեպքեր", t) and RE_SOLVED_BEFORE.search(t):
        body = RE_SOLVED_BEFORE.split(t, maxsplit=1)[-1]
        found, unknown = segment_types(body)
        measure = "solved_prev" if ctx.section == "crime_prev" else "solved"
        for code, ph, kind, pattern in found:
            ctx.add("crime", code, None, measure, 1, implicit=True, phrase=ph, match_kind=kind, pattern=pattern)
        if found:
            ctx.sentence.n_parsed += 1
        if unknown:
            ctx.miss(None, " | ".join(unknown), "unknown_phrase")


def _phrase_start(t: str, pos: int, last: int) -> int:
    """Start of the phrase that ends at ``pos``: after the previous number, intro or marker."""
    start = last
    seg = t[start:pos]
    m = RE_INTRO.match(seg)
    if m:
        start += m.end()
    return start


def _persons(ctx: _Ctx, s: str) -> None:
    hits = []
    for rx, item in ((RE_MISSING, "missing_found"), (RE_WANTED, "wanted_found")):
        for m in rx.finditer(s):
            if item == "wanted_found" and re.search(r"[Կկ]ամավոր\s+ներկայացել\s+(?:է|են)\s*" + APOS + r"?\s*$", s[:m.start()]):
                ctx.add("persons", None, "wanted_surrendered", "count", m.group(1))
            else:
                ctx.add("persons", None, item, "count", m.group(1))
            hits.append(m.span())
    for m in RE_SURRENDER.finditer(s):
        if not any(a <= m.start(1) < b for a, b in hits):
            ctx.add("persons", None, "wanted_surrendered", "count", m.group(1))
            hits.append(m.span(1))
    if not any(True for _ in RE_SURRENDER.finditer(s)):
        for m in RE_SURRENDER2.finditer(s):
            if not any(a <= m.start(1) < b for a, b in hits):
                ctx.add("persons", None, "wanted_surrendered", "count", m.group(1))
                hits.append(m.span(1))
    ctx.sentence.n_parsed += len(hits)


def _rta(ctx: _Ctx, s: str, found: set[str], casualties_only: bool = False) -> None:
    """Road traffic figures of one sentence. ``found`` collects the items of the current block
    (the sentence with the accidents and the lines that continue it); a continuation line adds
    only the casualties the block does not have yet."""
    for rx, item in RTA_ITEMS:
        if casualties_only and (item == "accidents" or item in found):
            continue
        m = rx.search(s)
        if m:
            ctx.add("rta", None, item, "count", m.group(1) or m.group(2))
            ctx.sentence.n_parsed += 1
            found.add(item)


def _continues_rta(s: str) -> bool:
    """A line right after the road traffic sentence that gives its casualties:
    "19 մարդ ստացել է տարբեր աստիճանի մարմնական վնասվածքներ", "1 քաղաքացի զոհվել է"."""
    return bool(RE_RTA_KILLED.search(s) or RE_RTA_INJURED.search(s))


def detect_template(text: str) -> str:
    if re.search(r"Բացահայտվել\s+է\s+\d+\s+հանցագործություն|☑", text):
        return "t2025"
    if re.search(r"հանցագործության\s*\d+\s*դեպք|[Մմ]ասնավորապես", text):
        return "t2018"
    return "t2013"


def extract(text: str) -> Extraction:
    ex = Extraction()
    ex.template = detect_template(text)
    carry = None  # section of the previous statistical header (for t2025 bullet lines)
    rta_found: set[str] | None = None  # road traffic items of the block that is open, None outside it
    for sno, s in enumerate(split_sentences(text), 1):
        s = RE_BULLET_NO_APOS.sub(r"\1՝ ", s)  # "1-ական դեպք խարդախության" -> "1-ական դեպք՝ խարդախության"
        section = classify(s)
        if section in ("narrative", "crime") and RE_NUMFIRST.match(re.sub(r"^[^\d]{0,4}", "", s)) and carry:
            section = carry
        # t2025 puts the casualties on their own lines after the number of accidents
        continuation = section == "narrative" and rta_found is not None and _continues_rta(s)
        if continuation:
            section = "rta"
        elif section != "rta":
            rta_found = None
        sent = Sentence(sno, section, s, n_numbers=len(RE_NUM.findall(s)) if section not in ("notice", "narrative") else 0)
        ex.sentences.append(sent)
        ctx = _Ctx(ex, sno, section)
        if section in ("crime", "crime_prev"):
            _crime_sentence(ctx, s)
            carry = section
        elif section == "persons":
            _persons(ctx, s)
            carry = None
        elif section == "rta":
            if rta_found is None:
                rta_found = set()
            _rta(ctx, s, rta_found, casualties_only=continuation)
            d = parse_days(s)
            if d:
                ex.days_stated = d
            carry = None
        elif section == "weapons_detail":
            sent.n_numbers = 0
    return ex
