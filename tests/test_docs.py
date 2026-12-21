"""The documentation exists in English, Armenian and Russian and its relative links resolve."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
LANGS = ("en", "hy", "ru")
HAND_WRITTEN = ("sources.md", "methodology.md", "database.md", "data_quality.md", "maintenance.md")
GENERATED = ("indicators.md", "coverage.md")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def all_docs():
    return [ROOT / "README.md", ROOT / "README.hy.md", ROOT / "README.ru.md", *sorted(DOCS.rglob("*.md"))]


def test_every_document_in_every_language():
    for name in HAND_WRITTEN:
        for lang in LANGS:
            assert (DOCS / lang / name).exists(), f"docs/{lang}/{name}"
    for r in ("README.md", "README.hy.md", "README.ru.md"):
        assert (ROOT / r).exists()


def test_generated_documents_present():
    assert (DOCS / "data_dictionary.md").exists()
    for name in GENERATED:
        for lang in LANGS:
            assert (DOCS / lang / name).exists(), f"docs/{lang}/{name} (run `make docs`)"


def test_relative_links_resolve():
    broken = []
    for doc in all_docs():
        for target in LINK.findall(doc.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            path = (doc.parent / target.split("#")[0]).resolve()
            if not path.exists():
                broken.append(f"{doc.relative_to(ROOT)} -> {target}")
    assert not broken, broken


def test_language_switchers():
    for name in HAND_WRITTEN:
        for lang in LANGS:
            text = (DOCS / lang / name).read_text(encoding="utf-8")
            for other in LANGS:
                assert f"../{other}/{name}" in text, f"docs/{lang}/{name} has no link to {other}"


def test_armenian_and_russian_docs_are_translated():
    for name in HAND_WRITTEN:
        hy = (DOCS / "hy" / name).read_text(encoding="utf-8")
        ru = (DOCS / "ru" / name).read_text(encoding="utf-8")
        assert len(re.findall("[ա-ֆ]", hy)) > 500, name
        assert len(re.findall("[а-я]", ru)) > 500, name
