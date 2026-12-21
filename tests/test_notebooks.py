"""The example notebooks exist in English, Armenian and Russian, match their source and run."""

import json
import re
from pathlib import Path

import pytest

from police_reports import config, notebooks
from police_reports.notebooks.cells import LANGS

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
EVERY = [(nb, lang) for nb in notebooks.NOTEBOOKS for lang in LANGS]


def load(nb, lang):
    path = notebooks.path_of(nb, lang)
    assert path.exists(), f"{path.relative_to(ROOT)} is missing (run `make notebooks`)"
    return json.loads(path.read_text(encoding="utf-8"))


def text(value):
    return value if isinstance(value, str) else "".join(value)


def test_the_files_match_their_source():
    for nb, lang in EVERY:
        cells = [(cell["cell_type"], text(cell["source"])) for cell in load(nb, lang)["cells"]]
        assert cells == notebooks.cells_of(nb, lang), f"notebooks/{lang}/{nb.name}.ipynb is out of date (run `make notebooks`)"


def test_the_files_carry_their_outputs():
    for nb, lang in EVERY:
        for cell in load(nb, lang)["cells"]:
            if cell["cell_type"] != "code":
                continue
            where = f"notebooks/{lang}/{nb.name}.ipynb, cell {cell['id']}"
            assert cell["execution_count"], f"{where} was not run (run `make notebooks`)"
            for output in cell["outputs"]:
                assert output["output_type"] != "error", where
                assert output.get("name") != "stderr", f"{where}: {text(output['text'])[:200]}"


def test_every_language_has_the_same_cells():
    for nb in notebooks.NOTEBOOKS:
        kinds = {lang: [kind for kind, _ in notebooks.cells_of(nb, lang)] for lang in LANGS}
        assert kinds["en"] == kinds["hy"] == kinds["ru"]
        for lang in LANGS:
            for _, source in notebooks.cells_of(nb, lang):
                assert not set("⟦⟧¦") & set(source) and "@LANG@" not in source, f"{nb.name} ({lang}): unresolved alternative"


def test_armenian_and_russian_notebooks_are_translated():
    for nb in notebooks.NOTEBOOKS:
        markdown = {lang: " ".join(source for kind, source in notebooks.cells_of(nb, lang) if kind == "markdown") for lang in LANGS}
        assert len(re.findall("[ա-ֆ]", markdown["hy"])) > 1000, nb.name
        assert len(re.findall("[а-я]", markdown["ru"])) > 1000, nb.name


def test_the_index_matches_its_source():
    index = notebooks.NOTEBOOKS_DIR / "README.md"
    assert index.exists() and index.read_text(encoding="utf-8") == notebooks.index(), "run `make notebooks`"


def test_relative_links_resolve():
    documents = [(notebooks.NOTEBOOKS_DIR / "README.md", notebooks.index())]
    for nb, lang in EVERY:
        path = notebooks.path_of(nb, lang)
        documents += [(path, source) for kind, source in notebooks.cells_of(nb, lang) if kind == "markdown"]
    broken = []
    for path, source in documents:
        for target in LINK.findall(source):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            if not (path.parent / target.split("#")[0]).resolve().exists():
                broken.append(f"{path.relative_to(ROOT)} -> {target}")
    assert not broken, broken


@pytest.mark.skipif(not config.DUCKDB_PATH.exists(), reason="database not built")
def test_the_notebooks_run(tmp_path, monkeypatch):
    pytest.importorskip("nbclient")
    pytest.importorskip("matplotlib")
    pytest.importorskip("pandas")
    monkeypatch.setenv("POLICE_REPORTS_DB", str(config.DUCKDB_PATH))
    written = notebooks.write_all(run=True, langs=("en",), root=tmp_path)  # a failing cell raises
    assert len(written) == len(notebooks.NOTEBOOKS)
