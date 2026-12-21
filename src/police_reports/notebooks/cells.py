"""Building blocks of the example notebooks: cells, localisation and the cells shared by every notebook.

A notebook is written once. Markdown cells carry their text in every language; code cells are the same in
every language except for the fragments marked ``⟦English¦Հայերեն¦Русский⟧`` (chart titles, comments,
search words) and ``@LANG@`` (the language code, e.g. ``name_@LANG@`` -> ``name_ru``).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from textwrap import dedent

LANGS = ("en", "hy", "ru")
LANG_NAMES = {"en": "English", "hy": "Հայերեն", "ru": "Русский"}

_ALTERNATIVES = re.compile(r"⟦([^⟦⟧¦]*)¦([^⟦⟧¦]*)¦([^⟦⟧¦]*)⟧")


def localise(source: str, lang: str) -> str:
    """Resolve the ``⟦en¦hy¦ru⟧`` alternatives and ``@LANG@`` of a code cell for one language."""
    index = LANGS.index(lang) + 1
    return _ALTERNATIVES.sub(lambda m: m.group(index), source).replace("@LANG@", lang)


@dataclass(frozen=True)
class Cell:
    kind: str                     # markdown | code
    text: dict[str, str]          # source per language

    def source(self, lang: str) -> str:
        return self.text[lang]


def md(en: str, hy: str, ru: str) -> Cell:
    """A markdown cell with its text in the three languages."""
    return Cell("markdown", {lang: dedent(text).strip().replace("@LANG@", lang) for lang, text in zip(LANGS, (en, hy, ru))})


def code(source: str) -> Cell:
    """A code cell; language-dependent fragments are written as ``⟦en¦hy¦ru⟧`` and ``@LANG@``."""
    source = dedent(source).strip()
    return Cell("code", {lang: localise(source, lang) for lang in LANGS})


@dataclass(frozen=True)
class Notebook:
    name: str                     # file name without .ipynb, the same in every language
    title: dict[str, str]
    intro: Cell                   # markdown under the title
    cells: tuple[Cell, ...]


SETUP_TEXT = md(
    en="""
    ## Connection

    This cell is the same in every notebook. It finds `data/police_reports.duckdb` (get it with `make download`
    or build it with `make all INSECURE=1`), opens it read-only and defines `q(sql)`, which runs a query and
    returns a pandas DataFrame. The last lines set the look of the charts.
    """,
    hy="""
    ## Միացում

    Այս բջիջը նույնն է բոլոր տետրերում։ Այն գտնում է `data/police_reports.duckdb` ֆայլը (ստացեք այն
    `make download` հրամանով կամ կառուցեք `make all INSECURE=1` հրամանով), բացում է միայն ընթերցման համար և
    սահմանում `q(sql)` ֆունկցիան, որը կատարում է հարցումը և վերադարձնում pandas DataFrame։ Վերջին տողերը
    սահմանում են գծապատկերների տեսքը։
    """,
    ru="""
    ## Подключение

    Эта ячейка одинакова во всех тетрадках. Она находит `data/police_reports.duckdb` (его можно получить командой
    `make download` или собрать командой `make all INSECURE=1`), открывает базу только для чтения и определяет
    функцию `q(sql)`, которая выполняет запрос и возвращает pandas DataFrame. Последние строки задают вид графиков.
    """,
)

SETUP_CODE = code('''
    import os
    from pathlib import Path

    import duckdb
    import matplotlib.pyplot as plt
    import pandas as pd
    from matplotlib.colors import LinearSegmentedColormap


    def find_db() -> Path:
        """⟦The path in POLICE_REPORTS_DB, else data/police_reports.duckdb in this folder or above it.¦POLICE_REPORTS_DB փոփոխականի ուղին, այլապես data/police_reports.duckdb՝ այս կամ վերադաս պանակում։¦Путь из POLICE_REPORTS_DB, иначе data/police_reports.duckdb в этой папке или выше.⟧"""
        if os.environ.get("POLICE_REPORTS_DB"):
            return Path(os.environ["POLICE_REPORTS_DB"])
        for folder in (Path.cwd(), *Path.cwd().parents):
            if (folder / "data" / "police_reports.duckdb").exists():
                return folder / "data" / "police_reports.duckdb"
        raise FileNotFoundError("⟦data/police_reports.duckdb not found: run `make download` or `make all INSECURE=1`¦data/police_reports.duckdb ֆայլը չի գտնվել. կատարեք `make download` կամ `make all INSECURE=1`¦data/police_reports.duckdb не найден: выполните `make download` или `make all INSECURE=1`⟧")


    con = duckdb.connect(str(find_db()), read_only=True)


    def q(sql: str, **params) -> pd.DataFrame:
        """⟦Run a query; named parameters are written as $name in the SQL.¦Կատարել հարցումը. անվանված պարամետրերը SQL-ում գրվում են $name ձևով։¦Выполнить запрос; именованные параметры пишутся в SQL как $name.⟧"""
        return con.execute(sql, params or None).df()


    pd.options.display.max_rows = 60
    pd.options.display.max_colwidth = 110
    pd.options.display.precision = 3

    COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
    BLUE, GRAY = COLORS[0], "#b4b4b4"
    SEQUENTIAL = LinearSegmentedColormap.from_list("blue", ["#eef5fe", "#b6d5f8", "#519ced", "#1b64be", "#0e3d7e"])
    MONTHS = "⟦Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec¦հնվ փտվ մրտ ապր մյս հնս հլս օգս սեպ հոկ նոյ դեկ¦янв фев мар апр май июн июл авг сен окт ноя дек⟧".split()
    plt.rcParams.update({
        "figure.figsize": (9, 3.6), "figure.dpi": 100, "font.size": 10,
        "axes.prop_cycle": plt.cycler(color=COLORS), "lines.linewidth": 1.6, "lines.solid_capstyle": "round",
        "axes.titlesize": 11, "axes.titlelocation": "left", "axes.titlepad": 10,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c2c2c2",
        "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True, "grid.color": "#e7e7e7",
        "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666",
        "legend.frameon": False, "date.converter": "concise",
    })
''')
