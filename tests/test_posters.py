"""The posters exist in the three designs and languages, match their source and carry the footer."""

import json
import re
import struct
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
