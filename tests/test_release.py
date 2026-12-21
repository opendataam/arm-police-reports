"""Packing of the raw data for a data release."""

import tarfile

from police_reports import config, release


def test_raw_archive_follows_links_and_stores_no_owner(tmp_path, monkeypatch):
    elsewhere = tmp_path / "other-checkout" / "reports" / "hy"
    elsewhere.mkdir(parents=True)
    (elsewhere / "a.html.gz").write_bytes(b"page")
    raw, catalog = tmp_path / "data" / "raw", tmp_path / "data" / "catalog"
    (raw / "mia").mkdir(parents=True)
    (raw / "mia" / "b.json.gz").write_bytes(b"article")
    (raw / "reports").symlink_to(tmp_path / "other-checkout" / "reports", target_is_directory=True)
    catalog.mkdir()
    (catalog / "reports.json").write_text("[]", encoding="utf-8")
    monkeypatch.setattr(config, "RAW_DIR", raw)
    monkeypatch.setattr(config, "CATALOG_DIR", catalog)

    dst = tmp_path / "raw.tar.xz"
    release.pack_raw(dst)
    with tarfile.open(dst, "r:xz") as t:
        members = t.getmembers()
        assert all(m.isfile() or m.isdir() for m in members)                   # no links: `download` would skip them
        assert {m.uname for m in members} == {""} and {m.gname for m in members} == {""}
        assert {m.uid for m in members} == {0} and {m.gid for m in members} == {0}
        assert str(tmp_path) not in "".join(m.name + m.linkname for m in members)
        files = {m.name for m in release.safe_members(t, "raw") + release.safe_members(t, "catalog") if m.isfile()}
        assert files == {"raw/reports/hy/a.html.gz", "raw/mia/b.json.gz", "catalog/reports.json"}
        assert t.extractfile("raw/reports/hy/a.html.gz").read() == b"page"
