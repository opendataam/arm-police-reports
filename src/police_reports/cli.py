"""Command line interface: ``python -m police_reports <command>``."""

from __future__ import annotations

import argparse
import logging
import sys


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="police-reports", description=__doc__)
    p.add_argument("-v", "--verbose", action="store_true")
    p.add_argument("--insecure", action="store_true",
                   help="do not verify the TLS certificate of old.police.am (expired since 2026-08-17)")
    p.add_argument("--source", choices=("all", "old", "mia"), default="all",
                   help="site to collect from: old (old.police.am, 2013 - April 2026), mia (police.mia.gov.am, "
                        "February 2026 -) or all (default); applies to catalog, fetch and all")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("catalog", help="find the reports (all languages) -> data/catalog/reports.json, mia_reports.json")
    c.add_argument("--lang", action="append", help="hy, ru, en (default: all)")
    c.add_argument("--max-pages", type=int, help="read only the first N list pages and merge (update mode)")

    f = sub.add_parser("fetch", help="download the reports listed in the catalogs")
    f.add_argument("--lang", action="append")
    f.add_argument("--force", action="store_true", help="re-download existing pages")
    f.add_argument("--workers", type=int, default=1, help="parallel downloads (default 1)")

    b = sub.add_parser("build", help="parse raw pages and (re)build the DuckDB database")
    b.add_argument("--db", help="output path (default data/police_reports.duckdb)")

    sub.add_parser("docs", help="regenerate docs/data_dictionary.md and docs/<lang>/{indicators,coverage}.md")

    n = sub.add_parser("notebooks", help="regenerate notebooks/<lang>/*.ipynb and run them (needs the database)")
    n.add_argument("--no-execute", action="store_true", help="write the notebooks without running them (no outputs)")
    n.add_argument("--lang", action="append", help="en, hy, ru (default: all)")

    o = sub.add_parser("posters", help="regenerate posters/html/*.html and posters/*.png from posters/data.json")
    o.add_argument("--from-db", action="store_true", help="read the figures from the database into posters/data.json first")
    o.add_argument("--db", help="database for --from-db (default data/police_reports.duckdb)")
    o.add_argument("--no-render", action="store_true", help="write the pages without the PNG files (no Chrome needed)")
    o.add_argument("--print", dest="print_files", action="store_true",
                   help="also write posters/print/: PDF of A3 (vector), PDF with a 3 mm bleed, PNG at 300 dpi")
    o.add_argument("--lang", action="append", help="hy, ru, en (default: all)")

    a = sub.add_parser("all", help="catalog + fetch + build + docs")
    a.add_argument("--max-pages", type=int)

    k = sub.add_parser("pack", help="pack the release assets into data/release/ (no upload)")
    k.add_argument("--tag", help="release tag (default data-<date of the last download>)")
    r = sub.add_parser("release", help="pack and publish the assets as a GitHub release (needs gh, publishes!)")
    r.add_argument("--tag")
    d = sub.add_parser("download", help="download a published data release into data/")
    d.add_argument("--tag", default="latest")
    d.add_argument("--parts", default="db", help="comma-separated: db, parquet, raw (default db)")

    args = p.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )

    old_site, new_site = args.source in ("all", "old"), args.source in ("all", "mia")
    langs = tuple(args.lang) if getattr(args, "lang", None) else None
    client = mia_client = None
    if args.cmd in ("catalog", "fetch", "all"):
        if old_site:
            from .http import Client

            client = Client(verify=False if args.insecure else None)
        if new_site:
            from . import mia

            mia_client = mia.client()   # --insecure never applies to the new site

    if args.cmd in ("catalog", "all"):
        kw = {"max_pages": args.max_pages}
        if langs:
            kw["langs"] = langs
        if old_site:
            from . import catalog

            catalog.crawl(client=client, **kw)
        if new_site:
            mia.crawl(cl=mia_client, **kw)
    if args.cmd in ("fetch", "all"):
        force = getattr(args, "force", False)
        if old_site:
            from . import fetch

            fetch.download(force=force, langs=langs, client=client, workers=getattr(args, "workers", 1))
        if new_site:
            mia.download(force=force, langs=langs, cl=mia_client)
    if args.cmd in ("build", "all"):
        from . import build

        build.build(getattr(args, "db", None))
    if args.cmd in ("docs", "all"):
        from . import docs

        docs.write_all()
    if args.cmd == "notebooks":
        from . import notebooks

        notebooks.write_all(run=not args.no_execute, langs=tuple(args.lang) if args.lang else notebooks.LANGS)
    if args.cmd == "posters":
        from . import posters

        posters.write_all(from_db=args.from_db or bool(args.db), db_path=args.db, run=not args.no_render,
                          langs=tuple(args.lang) if args.lang else posters.LANGS, print_files=args.print_files)
    if args.cmd in ("pack", "release", "download"):
        from . import release

        if args.cmd == "pack":
            release.pack(args.tag)
        elif args.cmd == "release":
            release.publish(args.tag)
        else:
            release.download(args.tag, tuple(x.strip() for x in args.parts.split(",") if x.strip()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
