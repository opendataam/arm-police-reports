"""Step 2: download every report page listed in data/catalog/reports.json.

Pages are stored gzipped in data/raw/reports/<lang>/<slug>.html.gz; the download log
(status, size, sha256, time) is data/catalog/fetched.json. Repeated runs download only
what is missing (``force`` re-downloads everything).
"""

from __future__ import annotations

import logging
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from . import config
from .catalog import CATALOG_FILE
from .http import Client, NotFound
from .utils import read_json, sha256_bytes, utc_now, write_gz, write_json

log = logging.getLogger(__name__)

FETCH_LOG = config.CATALOG_DIR / "fetched.json"


def raw_path(lang: str, slug: str):
    return config.REPORTS_DIR / lang / f"{slug.replace('/', '_')}.html.gz"


def download(force: bool = False, langs: tuple[str, ...] | None = None, client: Client | None = None, workers: int = 1) -> None:
    """Download missing report pages; ``workers`` > 1 uses that many parallel sessions."""
    reports = read_json(CATALOG_FILE, [])
    done = read_json(FETCH_LOG, {})
    todo = [
        r for r in reports
        if (langs is None or r["lang"] in langs)
        and (force or not raw_path(r["lang"], r["slug"]).exists() or done.get(f"{r['lang']}/{r['slug']}", {}).get("status") != "ok")
    ]
    log.info("reports to download: %d of %d (workers: %d)", len(todo), len(reports), workers)
    verify = client.verify if client else None
    local = threading.local()
    lock = threading.Lock()

    def one(r: dict) -> tuple[str, dict]:
        if workers == 1 and client is not None:
            cl = client
        else:
            cl = getattr(local, "client", None)
            if cl is None:
                cl = local.client = Client(verify=verify)
        key = f"{r['lang']}/{r['slug']}"
        try:
            resp = cl.get(r["url"])
        except NotFound:
            log.warning("404 %s", r["url"])
            return key, {"status": "not_found", "fetched_at": utc_now()}
        except (requests.RequestException, RuntimeError) as exc:  # keep going; retried on the next run
            log.error("failed %s: %s", r["url"], exc)
            return key, {"status": "error", "error": str(exc)[:200], "fetched_at": utc_now()}
        write_gz(raw_path(r["lang"], r["slug"]), resp.content)
        return key, {"status": "ok", "bytes": len(resp.content), "sha256": sha256_bytes(resp.content), "fetched_at": utc_now()}

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        futures = [ex.submit(one, r) for r in todo]
        for n, fut in enumerate(as_completed(futures), 1):
            key, rec = fut.result()
            with lock:
                done[key] = rec
                if n % 200 == 0:
                    write_json(FETCH_LOG, dict(sorted(done.items())))
                    log.info("downloaded %d / %d", n, len(todo))
    write_json(FETCH_LOG, dict(sorted(done.items())))
    bad = sum(1 for k, v in done.items() if v.get("status") != "ok")
    log.info("done: %d ok, %d not ok", len(done) - bad, bad)
