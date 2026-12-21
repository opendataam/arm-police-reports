"""The posters exist in the three designs and languages, match their source and carry the footer."""

import json
import re
import struct
import zlib
from pathlib import Path

import pytest

from police_reports import config, posters
from police_reports.posters import design, figures, texts

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
EVERY = [(name, lang) for name in posters.DESIGNS for lang in posters.LANGS]


@pytest.fixture(scope="module")
def f():
    assert posters.data_path().exists(), "posters/data.json is missing (run `make posters POSTER_FLAGS=--from-db`)"
    return posters.load()


def test_the_copy_matches_the_figures(f):
    texts.verify(f)


def test_the_pages_match_their_source(f):
    for name, lang in EVERY:
        path = posters.html_path(name, lang)
        assert path.exists(), f"{path.relative_to(ROOT)} is missing (run `make posters`)"
        assert path.read_text(encoding="utf-8") == posters.page(f, name, lang), \
            f"{path.relative_to(ROOT)} is out of date (run `make posters`)"
    assert (posters.POSTERS_DIR / "README.md").read_text(encoding="utf-8") == posters.index(f), "posters/README.md is out of date"


def test_every_poster_is_rendered():
    for name, lang in EVERY:
        path = posters.png_path(name, lang)
        assert path.exists(), f"{path.relative_to(ROOT)} is missing (run `make posters`)"
        head = path.read_bytes()[:24]
        assert head[:8] == b"\x89PNG\r\n\x1a\n"
        assert struct.unpack(">II", head[16:24]) == posters.PNG_SIZE, path.name


def test_the_footer_names_open_data_armenia(f):
    for name, lang in EVERY:
        page = posters.page(f, name, lang)
        assert 'alt="Open Data Armenia"' in page and f'href="{design.TELEGRAM}"' in page and "t.me/opendataam" in page
        assert "Open Data Armenia" in texts.T[lang]["made"] and design.esc(texts.T[lang]["made"]) in page
        logo, = re.findall(r'<img src="([^"]+)" alt="Open Data Armenia"', page)
        assert (posters.html_path(name, lang).parent / logo).resolve().exists(), logo


def test_every_language_has_the_same_copy():
    assert set(texts.T) == set(posters.LANGS)
    assert set(texts.T["en"]) == set(texts.T["hy"]) == set(texts.T["ru"])
    for names in (*texts.NAMES.values(), *texts.DESIGNS.values()):
        assert set(names) == set(posters.LANGS)
    assert all(len(texts.MONTHS[lang]) == 12 for lang in posters.LANGS)
    copy = {lang: " ".join(v for v in texts.T[lang].values() if isinstance(v, str)) for lang in posters.LANGS}
    assert len(re.findall("[ա-ֆ]", copy["hy"])) > 500
    assert len(re.findall("[а-я]", copy["ru"])) > 500


def test_the_pages_are_complete(f):
    for name, lang in EVERY:
        page = posters.page(f, name, lang)
        assert f'<html lang="{lang}">' in page
        assert ">None<" not in page and "NaN" not in page
        for tag in ("div", "svg", "h1", "h2", "a"):
            assert len(re.findall(rf"<{tag}[ >]", page)) == page.count(f"</{tag}>"), f"{name}-{lang}: <{tag}>"


def test_the_links_of_the_index_resolve(f):
    index = posters.POSTERS_DIR / "README.md"
    for target in LINK.findall(index.read_text(encoding="utf-8")):
        if re.match(r"^[a-z]+:", target):
            continue
        assert (index.parent / target.split("#")[0]).resolve().exists(), target


def test_the_figures_match_the_database(f):
    """When the database is the one the posters were built from, the stored figures are what it gives."""
    duckdb = pytest.importorskip("duckdb")
    if not config.DUCKDB_PATH.exists():
        pytest.skip("database not built")
    con = duckdb.connect(str(config.DUCKDB_PATH), read_only=True)
    try:
        last = con.execute("SELECT value FROM meta_build WHERE key = 'last_published'").fetchone()[0]
    finally:
        con.close()
    if last != f.raw["last_published"]:
        pytest.skip("the database has newer summaries than the posters")
    assert json.loads(posters.dump(figures.collect(config.DUCKDB_PATH))) == f.raw


def body_of(page):
    return page[page.index("<body>"):]


def test_the_pages_to_print(f):
    """A3 with and without the bleed: the sheet is the frame plus the bleed, filled with the ground of the poster."""
    assert design.sheet() == (design.W, design.H)
    width, height = design.sheet(posters.BLEED_MM)
    assert round((width - design.W) / design.PX_PER_MM, 1) == round((height - design.H) / design.PX_PER_MM, 1) == 2 * posters.BLEED_MM
    for name, lang in EVERY:
        ground = design.BODIES[name][4]
        plain, bleed = design.print_page(f, name, lang), design.print_page(f, name, lang, posters.BLEED_MM, "file:///posters/html/")
        assert f"@page{{size:{design.W}px {design.H}px;margin:0}}" in plain and "body{margin:0;padding:0.00px}" in plain
        assert f"@page{{size:{width:g}px {height:g}px;margin:0}}" in bleed and "body{margin:0;padding:11.34px}" in bleed
        assert '<base href="file:///posters/html/">' in bleed and "<base" not in plain
        for page in (plain, bleed):
            assert f"html{{background:{ground};" in page and f"background: {ground};" in page
            assert body_of(page) == body_of(posters.page(f, name, lang))


def test_the_resolution_is_recorded_in_a_png(tmp_path):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(b"\x00\x00")) + chunk(b"IEND", b""))
    path = tmp_path / "pixel.png"
    path.write_bytes(png)
    for dpi in (72, posters.PRINT_DPI):         # the second call replaces the value of the first
        posters.set_png_dpi(path, dpi)
    data = path.read_bytes()
    assert data[:33] == png[:33] and data[33 + 21:] == png[33:]
    assert data[33:41] == struct.pack(">I", 9) + b"pHYs"
    assert struct.unpack(">IIB", data[41:50]) == (11811, 11811, 1)       # 300 dpi in pixels per metre
    assert struct.unpack(">I", data[50:54])[0] == zlib.crc32(data[37:50])


def test_the_sheet_of_a_pdf(tmp_path):
    path = tmp_path / "poster.pdf"
    path.write_bytes(b"%PDF-1.4\n1 0 obj <</Type /Pages /Kids [2 0 R] /Count 1>> endobj\n"
                     b"2 0 obj <</Type /Page /Parent 1 0 R /MediaBox [0 0 841.91998 1189.91992]>> endobj\n")
    assert posters.pdf_sheet(path) == (1, (841.91998, 1189.91992))


def test_the_files_to_print():
    for name, lang in EVERY:
        for kind, bleed in (("pdf", 0), ("bleed", posters.BLEED_MM)):
            path = posters.print_path(name, lang, kind)
            assert path.exists(), f"{path.relative_to(ROOT)} is missing (run `make posters POSTER_FLAGS=--print`)"
            n_pages, sheet = posters.pdf_sheet(path)
            assert n_pages == 1, path.name
            assert all(0 <= side * 0.75 - got < 1 for side, got in zip(design.sheet(bleed), sheet)), (path.name, sheet)
        head = posters.print_path(name, lang, "png").read_bytes()[:24]
        size = struct.unpack(">II", head[16:24])
        assert all(abs(got - side * posters.PRINT_DPI / 96) <= 1 for got, side in zip(size, (design.W, design.H))), size
