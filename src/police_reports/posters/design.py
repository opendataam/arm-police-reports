"""The three designs of the posters: standalone HTML pages with inline SVG charts.

Every poster is one fixed frame of 1123 x 1587 px (A3 at 96 dpi) laid out with flexbox; the charts are drawn here as
SVG, the copy comes from ``texts``. Designs: ``rise`` (dark; the total of solved crimes per day by month),
``types`` (light; small multiples by type of crime, 2013-2026) and ``stripes`` (one stripe per month, 2013-2026).
The fonts (Noto Sans / Noto Serif with their Armenian companions) are loaded from Google Fonts.
"""

from __future__ import annotations

import html

from .figures import Figures
from .texts import MONTHS, NAMES, T

W, H, PAD = 1123, 1587, 64
PX_PER_MM = 96 / 25.4               # CSS pixels in a millimetre: the frame is 297.1 x 419.9 mm, A3
CW = W - 2 * PAD
YEARS = list(range(2013, 2027))     # the summaries run from June 2013 to July 2026
LANGS = ('hy', 'ru', 'en')
DESIGNS = ('rise', 'types', 'stripes')
TELEGRAM = 'https://t.me/opendataam'
LOGO = {'white': '../assets/oda_logo_white.png', 'dark': '../assets/oda_logo_dark.png'}   # relative to posters/html/
SANS = "'Noto Sans', 'Noto Sans Armenian', system-ui, sans-serif"
SERIF = "'Noto Serif', 'Noto Serif Armenian', Georgia, serif"
_AXES = ':wdth,wght@62.5..100,100..900'
FONTS_SANS = (f'https://fonts.googleapis.com/css2?family=Noto+Sans{_AXES}&amp;family=Noto+Sans+Armenian{_AXES}'
              '&amp;display=swap')
FONTS_BOTH = (f'https://fonts.googleapis.com/css2?family=Noto+Sans{_AXES}&amp;family=Noto+Sans+Armenian{_AXES}'
              f'&amp;family=Noto+Serif{_AXES}&amp;family=Noto+Serif+Armenian{_AXES}&amp;display=swap')
WHITE, NBSP = '#FFFFFF', '\u00a0'


# ---------------------------------------------------------------------------------------------- helpers
def esc(s) -> str:
    return html.escape(str(s), quote=True)


def fmt(v: float, lang: str, d: int = 0) -> str:
    """Number with the separators of the language: 3,164.5 in English, 3 164,5 in Armenian and Russian."""
    s = f'{v:,.{d}f}'
    return s if lang == 'en' else s.replace(',', NBSP).replace('.', ',')


def percent(v: int, lang: str) -> str:
    return f'{v}%' if lang == 'en' else f'{v}{NBSP}%'


def month_label(ym: str, lang: str) -> str:
    y, m = ym.split('-')
    name = MONTHS[lang][int(m) - 1]
    return f'{y}{NBSP}թ. {name}' if lang == 'hy' else f'{name} {y}'


def rect(x, y, w, h, fill, extra='') -> str:
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}"{extra}></rect>'


def line(x1, y1, x2, y2, stroke, sw=1.0) -> str:
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="{sw}"></line>'


def text(x, y, s, size=12, fill='#000', anchor='start', weight=400, extra='') -> str:
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{extra}>{esc(s)}</text>')


def circle(x, y, r, fill, stroke='none', sw=0.0) -> str:
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"></circle>'


def polyline(pts, stroke, sw) -> str:
    points = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return (f'<polyline points="{points}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" '
            'stroke-linecap="round"></polyline>')


def svg(w, h, label, body) -> str:
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" '
            f'style="display: block; flex-shrink: 0">{"".join(body)}</svg>')


TELEGRAM_ICON = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display: block; flex-shrink: 0">'
                 '<path d="M22 2 11 13"></path><path d="M22 2 15 22 11 13 2 9 22 2z"></path></svg>')


def footer(t: dict, c: dict, logo: str) -> str:
    """Made at Open Data Armenia: the logo, the statement and the link to the Telegram channel."""
    return f'''<div style="display: flex; align-items: center; justify-content: space-between; gap: 32px; border-top: {c['rule_w']}px solid {c['rule']}; padding-top: 18px">
<img src="{LOGO[logo]}" alt="Open Data Armenia" style="width: 285px; height: 38px; display: block">
<div style="display: flex; flex-direction: column; align-items: flex-end; gap: 3px">
<div style="font-size: 16px; line-height: 1.25; font-weight: 600">{esc(t['made'])}</div>
<div style="display: flex; align-items: center; gap: 8px; font-size: 16px; line-height: 1.25">
<div style="color: {c['mut']}">{esc(t['tg'])}</div>
<a href="{TELEGRAM}" style="display: flex; align-items: center; gap: 6px; font-weight: 800; text-decoration: none">{TELEGRAM_ICON}t.me/opendataam</a>
</div>
</div>
</div>'''


def footnote(t: dict, c: dict) -> str:
    return f'''<div style="display: flex; flex-direction: column; gap: 4px; font-size: 12.5px; line-height: 1.42; color: {c['mut']}">
<div style="text-wrap: pretty">{esc(t['foot1'])}</div>
<div style="text-wrap: pretty">{esc(t['foot2'])}</div>
</div>'''


def stats(f: Figures, lang: str, c: dict, number_style: str, top: str) -> str:
    t = T[lang]
    share = round(100 * f.ser_y['driving_without_license'][2026] / f.tot_y[2026])
    items = [(fmt(f.n_summaries, lang), t['s1']), (fmt(f.total_solved, lang), t['s2']), (percent(share, lang), t['s3'])]
    cells = ''.join(f'''<div style="border-top: {top}; padding-top: 10px; display: flex; flex-direction: column; gap: 5px">
<div style="{number_style}">{n}</div>
<div style="font-size: 15px; line-height: 1.3; color: {c['mut']}; text-wrap: pretty">{esc(label)}</div>
</div>''' for n, label in items)
    return f'<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px">{cells}</div>'


def top_line(t: dict, style: str) -> str:
    return f'''<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 24px; font-size: 13px; line-height: 1.3; letter-spacing: 0.14em; text-transform: uppercase; {style}">
<div>{esc(t['kicker'])}</div>
<div>{esc(t['period'])}</div>
</div>'''


def frame(c: dict, padding: str, body: str) -> str:
    return (f'<div style="width: {W}px; height: {H}px; box-sizing: border-box; padding: {padding}; background: {c["bg"]}; '
            f'color: {c["fg"]}; font-family: {SANS}; display: flex; flex-direction: column; justify-content: space-between; '
            f'overflow: hidden">\n{body}\n</div>')


# ---------------------------------------------------------------------------------------------- rise (dark)
CA = dict(bg='#0C1524', fg='#EEF1F6', mut='#A9B4C6', acc='#FFA24A', blue='#6DB6FF', light='#F2F4F8', ring='#D7DDE8',
          grid='rgba(255,255,255,0.14)', rule='rgba(255,255,255,0.26)', rule_w=1)


def rise_months(f: Figures, lang: str) -> str:
    """Solved crimes per day by month since March 2018, with the yearly averages as a line and as numbers."""
    t, c = T[lang], CA
    months = [m for m in f.months if f.tot_m[m] is not None or m >= min(f.tot_m_days)]
    top, ph, x0 = 20, 252, 38
    step = (CW - x0) / len(months)
    bw = step * 0.74
    sy = ph / 140
    base = top + ph

    def x_of(i: int) -> float:
        return x0 + i * step

    o = []
    for g in (50, 100):
        y = base - g * sy
        o.append(line(x0, y, CW, y, c['grid']))
        o.append(text(x0 - 8, y + 4.5, g, 13, c['mut'], 'end'))
    o.append(text(x0 - 8, base + 4.5, 0, 13, c['mut'], 'end'))
    for i, m in enumerate(months):
        v = f.tot_m[m]
        if v is not None:
            o.append(rect(x_of(i) + (step - bw) / 2, base - v * sy, bw, v * sy, c['acc']))
    o.append(line(x0, base, CW, base, c['rule']))
    for year in sorted(f.tot_y):
        idx = [i for i, m in enumerate(months) if m.startswith(str(year))]
        xa, xb = x_of(idx[0]), x_of(idx[-1] + 1)
        y = base - f.tot_y[year] * sy
        o.append(line(xa + 0.5, y, xb - 0.5, y, c['bg'], 5))
        o.append(line(xa + 0.5, y, xb - 0.5, y, WHITE, 2.5))
        if idx[0] > 0:
            o.append(line(xa, base, xa, base + 12, c['rule']))
        o.append(text((xa + xb) / 2, base + 24, year, 14, c['mut'], 'middle'))
        o.append(text((xa + xb) / 2, base + 54, fmt(f.tot_y[year], lang), 28, WHITE, 'middle', 800, ' font-stretch="80%"'))
    vmax, mmax = f.peak_month('total')
    vmin, mmin = f.low_month('total')
    x, y = x_of(months.index(mmax)) + step / 2, base - vmax * sy
    o.append(text(x - 10, y + 5, f'{t["max"]}: {fmt(vmax, lang)} · {month_label(mmax, lang)}', 13.5, c['fg'], 'end', 600))
    x, y, y_label = x_of(months.index(mmin)) + step / 2, base - vmin * sy, base - 80 * sy
    o.append(line(x, y_label + 6, x, y - 3, c['mut']))
    o.append(text(x - 4, y_label, f'{t["min"]}: {fmt(vmin, lang)} · {month_label(mmin, lang)}', 13.5, c['fg'], 'start', 600))
    return svg(CW, base + 64, t['c1_title'], o)


def rise_lines(f: Figures, lang: str, w: int = 430, h: int = 236) -> str:
    """The three types listed over all years, per day by year."""
    t, c = T[lang], CA
    series = [('bodily_injury', c['blue']), ('theft', c['acc']), ('fraud', c['light'])]
    x0, x1, top, base = 26, w - 42, 12, h - 26
    sx = (x1 - x0) / (len(YEARS) - 1)
    sy = (base - top) / 16
    o = []
    for g in (0, 5, 10, 15):
        y = base - g * sy
        o.append(line(x0, y, x1, y, c['rule'] if g == 0 else c['grid']))
        o.append(text(x0 - 7, y + 4.5, g, 13, c['mut'], 'end'))
    for year in (2013, 2016, 2019, 2022, 2026):
        o.append(text(x0 + (year - 2013) * sx, base + 20, year, 13, c['mut'], 'middle'))
    ends = []
    for s, col in series:
        pts = [(x0 + (year - 2013) * sx, base - f.ser_y[s][year] * sy) for year in YEARS]
        o.append(polyline(pts, col, 2.6))
        o.append(circle(pts[-1][0], pts[-1][1], 4, col))
        ends.append([pts[-1][1], f.ser_y[s][YEARS[-1]], col])
    ends.sort()
    for i in range(1, len(ends)):       # keep the labels of the last values apart
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 16)
    for y, v, col in ends:
        o.append(text(x1 + 9, y + 5, fmt(v, lang, 1), 14, col, 'start', 700))
    legend = ''.join(f'''<div style="display: flex; align-items: center; gap: 7px">
<div style="width: 18px; height: 3px; background: {col}"></div><div>{esc(NAMES[s][lang])}</div></div>''' for s, col in series)
    return (f'<div style="display: flex; flex-wrap: wrap; column-gap: 16px; row-gap: 4px; font-size: 13.5px; line-height: 1.3">'
            f'{legend}</div>' + svg(w, h, t['c2_title'], o))


def rise_change(f: Figures, lang: str) -> str:
    """2019 against 2026 by type: one row per type with both values on a common scale."""
    c = CA
    order = ['driving_without_license', 'drug_detection', 'violence', 'document_forgery', 'hooliganism', 'fraud',
             'bodily_injury', 'theft']
    tw, vmax = 212, 37.0
    out = []
    for s in order:
        a, b = f.ser_y[s][2019], f.ser_y[s][2026]
        col = c['acc'] if b > a * 1.1 else (c['blue'] if b < a * 0.9 else c['light'])
        xa, xb = 7 + a / vmax * (tw - 14), 7 + b / vmax * (tw - 14)
        o = [line(4, 13, tw - 4, 13, c['grid'])]
        if abs(xb - xa) > 1:
            o.append(line(xa, 13, xb, 13, col, 3))
        o.append(circle(xa, 13, 4.5, c['bg'], c['ring'], 1.8))
        o.append(circle(xb, 13, 5.5, col))
        track = svg(tw, 26, NAMES[s][lang], o)
        out.append(f'''<div style="display: flex; align-items: center; gap: 12px; min-height: 27px">
<div style="width: 188px; font-size: 13.5px; line-height: 1.12; text-align: right">{esc(NAMES[s][lang])}</div>
{track}
<div style="display: flex; gap: 6px; font-size: 14px; font-weight: 700; white-space: nowrap; font-variant-numeric: tabular-nums">
<div style="color: {c['mut']}; width: 30px; text-align: right">{fmt(a, lang, 1)}</div><div style="color: {c['mut']}">→</div><div style="color: {col}">{fmt(b, lang, 1)}</div>
</div>
</div>''')
    dot_2019 = svg(12, 12, '2019', [circle(6, 6, 4.2, c['bg'], c['ring'], 1.8)])
    dot_2026 = svg(12, 12, '2026', [circle(6, 6, 5.5, c['acc'])])
    legend = f'''<div style="display: flex; align-items: center; gap: 16px; font-size: 13.5px; line-height: 1.3">
<div style="display: flex; align-items: center; gap: 6px">{dot_2019}<div>2019</div></div>
<div style="display: flex; align-items: center; gap: 6px">{dot_2026}<div>2026</div></div>
</div>'''
    return legend + f'<div style="display: flex; flex-direction: column; gap: 1px">{"".join(out)}</div>'


def rise(f: Figures, lang: str) -> str:
    t, c = T[lang], CA

    def head(title: str, sub: str) -> str:
        return f'''<div style="display: flex; flex-direction: column; gap: 2px">
<h2 style="margin: 0; font-size: 22px; line-height: 1.2; font-weight: 800; font-stretch: 88%">{esc(title)}</h2>
<div style="font-size: 14px; line-height: 1.35; color: {c['mut']}">{esc(sub)}</div>
</div>'''

    number_style = f'font-size: 42px; line-height: 1; font-weight: 800; font-stretch: 78%; color: {c["fg"]}'
    kicker = top_line(t, f'border-bottom: 1px solid {c["rule"]}; padding-bottom: 12px; font-weight: 600; color: {c["mut"]}')
    return frame(c, f'50px {PAD}px 42px', f'''{kicker}
<div style="display: flex; flex-direction: column; gap: 14px">
<h1 style="margin: 0; font-size: 46px; line-height: 1.08; font-weight: 800; font-stretch: 82%">{esc(t['title'])}</h1>
<div style="display: flex; align-items: flex-end; gap: 34px">
<div style="font-size: 292px; line-height: 0.76; font-weight: 900; font-stretch: 68%; letter-spacing: -0.02em; color: {c['acc']}">{round(f.tot_y[2026])}</div>
<div style="display: flex; flex-direction: column; gap: 12px; padding-bottom: 2px">
<div style="font-size: 33px; line-height: 1.14; font-weight: 700; font-stretch: 86%; text-wrap: balance">{esc(t['a_hero'])}</div>
<div style="font-size: 19px; line-height: 1.35; color: {c['mut']}">{esc(t['a_cmp'])}</div>
</div>
</div>
</div>
{stats(f, lang, c, number_style, '2px solid ' + c['acc'])}
<div style="display: flex; flex-direction: column; gap: 10px">
{head(t['c1_title'], t['c1_sub'])}
{rise_months(f, lang)}
</div>
<div style="display: flex; gap: 34px; align-items: flex-start">
<div style="width: 430px; flex-shrink: 0; display: flex; flex-direction: column; gap: 9px">
{head(t['c2_title'], t['c2_sub'])}
{rise_lines(f, lang)}
</div>
<div style="flex-grow: 1; display: flex; flex-direction: column; gap: 9px">
{head(t['c3_title'], t['c3_sub'])}
{rise_change(f, lang)}
</div>
</div>
{footnote(t, c)}
{footer(t, c, 'white')}''')


# ---------------------------------------------------------------------------------------------- types (light)
CB = dict(bg='#F4F4F1', fg='#15171B', mut='#5A606B', red='#C5281C', blue='#1D4F9C', grey='#5A606B', deck='#2B2F36',
          hatch='#A9ABA6', rule='#15171B', rule_w=2)
TYPES = ('theft', 'bodily_injury', 'fraud', 'driving_without_license', 'drug_detection', 'violence', 'hooliganism',
         'weapons_seizure', 'document_forgery')


def types_total(f: Figures, lang: str, w: int = 655, h: int = 206) -> str:
    """All solved crimes per day by year, 2018-2026."""
    t, c = T[lang], CB
    years = sorted(f.tot_y)
    top, base = 30, h - 26
    sy = (base - top) / 120
    step = w / len(years)
    bw = step * 0.66
    serif = f' font-family="{SERIF}"'
    o = [line(0, base, w, base, c['fg'], 1.5)]
    for i, year in enumerate(years):
        v = f.tot_y[year]
        x = i * step + (step - bw) / 2
        col = c['red'] if year >= 2024 else c['fg']
        o.append(rect(x, base - v * sy, bw, v * sy, col))
        o.append(text(x + bw / 2, base - v * sy - 8, fmt(v, lang), 21, col, 'middle', 700, serif))
        o.append(text(x + bw / 2, base + 19, year, 14, c['mut'], 'middle'))
    return svg(w, h, t['b_tot_title'], o)


def types_cell(f: Figures, lang: str, s: str, w: int = 313) -> str:
    """One type: the value of 2026, the change since 2019 and the yearly line on the scale of the type."""
    t, c = T[lang], CB
    vals = f.ser_y[s]
    years = [y for y in YEARS if vals[y] is not None]
    a, b = vals[2019], vals[2026]
    if a < 0.05:
        col, chip = c['red'], t['b_since']
    else:
        r = b / a
        col = c['red'] if r > 1.1 else (c['blue'] if r < 0.9 else c['grey'])
        if r >= 2:
            delta = '×' + fmt(r, lang, 1)
        else:
            p = round((r - 1) * 100)
            delta = ('+' if p > 0 else '−') + percent(abs(p), lang)
        chip = f'{t["b_vs"]}՝ {delta}' if lang == 'hy' else f'{t["b_vs"]}: {delta}'
    h, top, base, x0, x1 = 122, 22, 98, 5, w - 8
    sy = (base - top) / max(vals[y] for y in years)
    sx = (x1 - x0) / (len(YEARS) - 1)

    def x_of(year: int) -> float:
        return x0 + (year - 2013) * sx

    o = []
    if years[0] > 2013:     # years in which the summaries did not list the type
        pid = f'hatch-{s}'
        o.append(f'<defs><pattern id="{pid}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                 f'<line x1="0" y1="0" x2="0" y2="6" stroke="{c["hatch"]}" stroke-width="1.4"></line></pattern></defs>')
        o.append(rect(x_of(2013), top, x_of(years[0]) - x_of(2013) - 4, base - top, f'url(#{pid})'))
    pts = [(x_of(y), base - vals[y] * sy) for y in years]
    area = f'{pts[0][0]:.1f},{base} ' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f' {pts[-1][0]:.1f},{base}'
    o.append(f'<polygon points="{area}" fill="{col}" fill-opacity="0.16"></polygon>')
    o.append(polyline(pts, col, 2.4))
    o.append(line(x0, base, x1, base, c['fg'], 1.2))
    o.append(circle(pts[-1][0], pts[-1][1], 4.2, col))
    peak = max(years, key=lambda y: vals[y])
    if peak != years[-1]:
        px, py = x_of(peak), base - vals[peak] * sy
        o.append(circle(px, py, 3.4, c['bg'], col, 2))
        anchor = 'start' if px < 70 else ('end' if px > w - 110 else 'middle')
        dx = {'start': -4, 'end': 4, 'middle': 0}[anchor]
        o.append(text(px + dx, py - 9, f'{t["b_peak"]}: {fmt(vals[peak], lang, 1)} · {peak}', 12.5, c['fg'], anchor, 600))
    for year in (2013, 2018, 2026):
        anchor = 'start' if year == 2013 else ('end' if year == 2026 else 'middle')
        o.append(line(x_of(year), base, x_of(year), base + 5, c['fg'], 1.2))
        o.append(text(x_of(year), base + 20, year, 12.5, c['mut'], anchor))
    chart = svg(w, h, NAMES[s][lang], o)
    return f'''<div style="border-top: 2px solid {c['fg']}; padding-top: 9px; display: flex; flex-direction: column; gap: 5px">
<div style="font-size: 16.5px; line-height: 1.2; font-weight: 700; font-stretch: 86%; white-space: nowrap">{esc(NAMES[s][lang])}</div>
<div style="display: flex; align-items: center; gap: 10px">
<div style="font-family: {SERIF}; font-size: 40px; line-height: 1; font-weight: 700; color: {col}">{fmt(b, lang, 1)}</div>
<div style="display: flex; flex-direction: column; gap: 1px; font-size: 13px; line-height: 1.25; white-space: nowrap">
<div style="color: {c['mut']}">{esc(t['b_perday'])}</div>
<div style="font-weight: 700; color: {col}">{esc(chip)}</div>
</div>
</div>
{chart}
</div>'''


def types(f: Figures, lang: str) -> str:
    t, c = T[lang], CB
    cells = ''.join(types_cell(f, lang, s) for s in TYPES)
    h1_size = {'ru': 58, 'en': 64, 'hy': 47}[lang]
    times = fmt(f.tot_y[2026] / f.tot_y[2019], lang, 1)
    kicker = top_line(t, f'border-top: 6px solid {c["fg"]}; border-bottom: 1px solid {c["fg"]}; padding: 10px 0 10px; font-weight: 700')

    def head(title: str, note: str) -> str:
        return f'''<div style="display: flex; flex-direction: column; gap: 3px">
<h2 style="margin: 0; font-size: 20px; line-height: 1.2; font-weight: 800">{esc(title)}</h2>
<div style="font-size: 13.5px; line-height: 1.35; color: {c['mut']}">{esc(note)}</div>
</div>'''

    return frame(c, f'46px {PAD}px 40px', f'''{kicker}
<div style="display: flex; flex-direction: column; gap: 14px">
<h1 style="margin: 0; font-family: {SERIF}; font-size: {h1_size}px; line-height: 1.06; font-weight: 800; font-stretch: 86%; letter-spacing: -0.01em; text-wrap: balance">{esc(t['b_h1'])}</h1>
<div style="font-size: 19px; line-height: 1.42; color: {c['deck']}; text-wrap: pretty">{esc(t['b_deck'])}</div>
</div>
<div style="display: flex; gap: 30px; align-items: flex-end; border-top: 2px solid {c['fg']}; padding-top: 12px">
<div style="width: 310px; flex-shrink: 0; display: flex; flex-direction: column; gap: 8px; align-self: stretch; justify-content: space-between">
{head(t['b_tot_title'], t['b_tot_note'])}
<div style="display: flex; flex-direction: column; gap: 6px">
<div style="font-family: {SERIF}; font-size: 92px; line-height: 0.9; font-weight: 800; color: {c['red']}">×{times}</div>
<div style="font-size: 16px; line-height: 1.32; text-wrap: pretty">{esc(t['b_x'])}</div>
</div>
</div>
{types_total(f, lang)}
</div>
<div style="display: flex; flex-direction: column; gap: 12px">
{head(t['b_types_title'], t['b_types_note'])}
<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); column-gap: 28px; row-gap: 16px">{cells}</div>
</div>
{footnote(t, c)}
{footer(t, c, 'dark')}''')


# ---------------------------------------------------------------------------------------------- stripes (apricot)
CC = dict(bg='#F4A53C', fg='#17110A', mut='#4A3306', rule='#17110A', rule_w=2)
STRIPES = ('total', 'theft', 'bodily_injury', 'fraud', 'violence', 'drug_detection', 'driving_without_license', 'hooliganism')
NO_DATA = ' fill-opacity="0.38"'


def shade(share: float) -> float:
    """Opacity of the ink for a share of the row maximum."""
    return min(1.0, share ** 0.85)


def stripes_row(f: Figures, lang: str, s: str, h: int = 50) -> str:
    """One stripe per month, the darker the higher; months without data are lighter than the ground."""
    t, c = T[lang], CC
    values = f.monthly(s)
    step = CW / len(f.months)
    vmax, _ = f.peak_month(s)
    o = []
    for i, m in enumerate(f.months):
        v = values[m]
        if v is None:
            o.append(rect(i * step, 0, step + 0.3, h, WHITE, NO_DATA))
        elif shade(min(v, vmax) / vmax) >= 0.03:
            o.append(rect(i * step, 0, step + 0.3, h, c['fg'], f' fill-opacity="{shade(min(v, vmax) / vmax):.3f}"'))
    for i, m in enumerate(f.months):
        if m.endswith('-01'):
            o.append(line(i * step, 0, i * step, h, c['bg'], 1.6))
    upto = t['c_upto'].format(v=fmt(vmax, lang, 0 if vmax >= 20 else 1))
    return f'''<div style="display: flex; flex-direction: column; gap: 4px">
<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 16px">
<div style="font-size: 18px; line-height: 1.2; font-weight: 800; font-stretch: 90%">{esc(NAMES[s][lang])}</div>
<div style="font-size: 14.5px; line-height: 1.2; font-weight: 600; color: {c['mut']}; white-space: nowrap">{esc(upto)}</div>
</div>
{svg(CW, h, NAMES[s][lang], o)}
</div>'''


def stripes_axis(f: Figures) -> str:
    c = CC
    step = CW / len(f.months)
    o = [text(0, 17, f.months[0][:4], 13.5, c['fg'], 'start', 700)]
    for i, m in enumerate(f.months):
        if m.endswith('-01'):
            o.append(line(i * step, 0, i * step, 5, c['fg'], 1.4))
            o.append(text(i * step + 3, 17, m[:4], 13.5, c['fg'], 'start', 700))
    return svg(CW, 22, f'{f.months[0][:4]}–{f.months[-1][:4]}', o)


def stripes(f: Figures, lang: str) -> str:
    t, c = T[lang], CC
    rows = ''.join(stripes_row(f, lang, s) for s in STRIPES)
    scale = svg(132, 16, t['c_leg1'], [rect(i * 22, 0, 22.3, 16, c['fg'], f' fill-opacity="{shade(i / 5):.3f}"') for i in range(6)])
    no_data = svg(34, 16, t['c_nodata'], [rect(0, 0, 34, 16, WHITE, NO_DATA)])
    title = ''.join(f'<div>{esc(x)}</div>' for x in t['c_title'])
    number_style = f'font-size: 46px; line-height: 1; font-weight: 900; font-stretch: 70%; color: {c["fg"]}'
    kicker = top_line(t, f'border-bottom: 2px solid {c["fg"]}; padding-bottom: 10px; font-weight: 800')
    return frame(c, f'46px {PAD}px 40px', f'''{kicker}
<div style="display: flex; flex-direction: column; gap: 14px">
<h1 style="margin: 0; font-size: {t['c_title_size']}px; line-height: 0.9; font-weight: 900; font-stretch: 62.5%; letter-spacing: -0.01em; display: flex; flex-direction: column">{title}</h1>
<div style="display: flex; gap: 28px; align-items: flex-start">
<div style="font-size: 30px; line-height: 1.1; font-weight: 900; font-stretch: 80%; width: 250px; flex-shrink: 0">{esc(t['c_lead'])}</div>
<div style="font-size: 18px; line-height: 1.38; text-wrap: pretty">{esc(t['c_sub'])}</div>
</div>
</div>
<div style="display: flex; flex-direction: column; gap: 11px">
{rows}
<div style="display: flex; flex-direction: column; gap: 8px">
{stripes_axis(f)}
<div style="display: flex; flex-wrap: wrap; align-items: center; column-gap: 22px; row-gap: 6px; font-size: 13.5px; line-height: 1.25; font-weight: 600">
<div style="display: flex; align-items: center; gap: 7px"><div>{esc(t['c_leg0'])}</div>{scale}<div>{esc(t['c_leg1'])}</div></div>
<div style="display: flex; align-items: center; gap: 7px">{no_data}<div>{esc(t['c_nodata'])}</div></div>
</div>
</div>
</div>
{stats(f, lang, c, number_style, '3px solid ' + c['fg'])}
{footnote(t, c)}
{footer(t, c, 'dark')}''')


# ---------------------------------------------------------------------------------------------- pages
# design -> (body, fonts, colour of links, colour of links under the pointer, ground)
BODIES = {
    'rise': (rise, FONTS_SANS, CA['acc'], '#FFC88F', CA['bg']),
    'types': (types, FONTS_BOTH, CB['fg'], CB['red'], CB['bg']),
    'stripes': (stripes, FONTS_SANS, CC['fg'], CC['mut'], CC['bg']),
}


def _document(f: Figures, design: str, lang: str, head: str, css: str) -> str:
    body, fonts, link, link_hover, _ = BODIES[design]
    t = T[lang]
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">{head}
<title>{esc(t['title'])} {esc(t['period'])}</title>
<link href="{fonts}" rel="stylesheet">
<style>
{css}
a{{color:{link}}}a:hover{{color:{link_hover}}}
</style>
</head>
<body>
{body(f, lang)}
</body>
</html>
'''


def page(f: Figures, design: str, lang: str) -> str:
    """One poster as a standalone HTML page."""
    return _document(f, design, lang, '', 'body{margin:0}')


def sheet(bleed: float = 0) -> tuple[float, float]:
    """Size in CSS pixels of the sheet to print: the frame plus ``bleed`` mm on every side."""
    return round(W + 2 * bleed * PX_PER_MM, 2), round(H + 2 * bleed * PX_PER_MM, 2)


def print_page(f: Figures, design: str, lang: str, bleed: float = 0, base: str = '') -> str:
    """The poster as a page to print: the frame (A3) plus ``bleed`` mm of the ground on every side.

    The sheet is sized in pixels of the frame, not in millimetres: Chrome rounds the sheet of the PDF, and a sheet
    declared as 297 x 420 mm comes out taller than the page it lays out, with a white line along the bottom edge. The
    ground of the poster fills the whole sheet. ``base`` is the address the page resolves its relative links against
    (the logo), for a page saved outside ``posters/html/``.
    """
    width, height = sheet(bleed)
    css = (f'@page{{size:{width:g}px {height:g}px;margin:0}}\n'
           f'html{{background:{BODIES[design][4]};-webkit-print-color-adjust:exact;print-color-adjust:exact}}\n'
           f'body{{margin:0;padding:{bleed * PX_PER_MM:.2f}px}}')
    return _document(f, design, lang, f'\n<base href="{esc(base)}">' if base else '', css)
