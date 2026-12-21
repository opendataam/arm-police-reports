"""Small polite HTTP client with retries and rate limiting."""

from __future__ import annotations

import logging
import time

import requests

from . import config

log = logging.getLogger(__name__)


class NotFound(Exception):
    """The server answered 404."""


class Client:
    """Wrapper around ``requests.Session`` with retries, pauses and TLS settings."""

    def __init__(self, delay: float = config.HTTP_DELAY, verify: bool | None = None) -> None:
        self.session = requests.Session()
        self.session.headers["User-Agent"] = config.USER_AGENT
        self.delay = delay
        self.verify = config.TLS_VERIFY if verify is None else verify
        if not self.verify:
            import urllib3

            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            log.warning("TLS certificate verification is OFF for %s (see docs/en/sources.md)", config.BASE_URL)
        self._last = 0.0

    def get(self, url: str, params: dict | None = None) -> requests.Response:
        """GET with retries on network errors and 5xx; raises ``NotFound`` on 404."""
        return self._request("GET", url, params=params)

    def post_json(self, url: str, body: dict, params: dict | None = None) -> requests.Response:
        """POST of a JSON body, with the same retries (the JSON API of police.mia.gov.am)."""
        return self._request("POST", url, params=params, json=body)

    def _request(self, method: str, url: str, **kwargs) -> requests.Response:
        last_exc: Exception | None = None
        for attempt in range(1, config.HTTP_RETRIES + 1):
            wait = self.delay - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            try:
                r = self.session.request(method, url, timeout=config.HTTP_TIMEOUT, verify=self.verify, **kwargs)
                self._last = time.monotonic()
                if r.status_code == 404:
                    raise NotFound(url)
                if r.status_code >= 500:
                    raise requests.HTTPError(f"HTTP {r.status_code}", response=r)
                r.raise_for_status()
                return r
            except requests.exceptions.SSLError:
                raise  # retrying does not help; see config.TLS_VERIFY
            except requests.RequestException as exc:  # network error or 5xx
                code = exc.response.status_code if isinstance(exc, requests.HTTPError) and exc.response is not None else 0
                if 400 <= code < 500 and code not in (408, 429):
                    raise  # a refused request does not get better with retries
                last_exc = exc
                self._last = time.monotonic()
                backoff = 5 * attempt
                log.warning("%s %s failed (%s), retry %d in %ds", method, url, exc, attempt, backoff)
                time.sleep(backoff)
        raise RuntimeError(f"{method} {url} failed after {config.HTTP_RETRIES} attempts") from last_exc
