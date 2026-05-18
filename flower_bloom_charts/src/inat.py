"""iNaturalist API client with on-disk caching, rate limiting, and retry."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

import requests

BASE_URL = "https://api.inaturalist.org/v1"
USER_AGENT = "flower-bloom-charts/0.1 (https://github.com/john-telfeyan/misc)"
CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "cache"
MIN_INTERVAL_S = 1.1

_last_call_t = 0.0


def _throttle() -> None:
    global _last_call_t
    elapsed = time.monotonic() - _last_call_t
    if elapsed < MIN_INTERVAL_S:
        time.sleep(MIN_INTERVAL_S - elapsed)
    _last_call_t = time.monotonic()


def _cache_path(endpoint: str, params: dict[str, Any]) -> Path:
    key = endpoint + "?" + "&".join(f"{k}={v}" for k, v in sorted(params.items()))
    h = hashlib.sha1(key.encode()).hexdigest()[:16]
    return CACHE_DIR / endpoint.replace("/", "_") / f"{h}.json"


def get(endpoint: str, params: dict[str, Any] | None = None, use_cache: bool = True) -> dict[str, Any]:
    params = params or {}
    cache = _cache_path(endpoint, params)
    if use_cache and cache.exists():
        return json.loads(cache.read_text())

    last_err: Exception | None = None
    for attempt in range(5):
        _throttle()
        try:
            r = requests.get(
                f"{BASE_URL}/{endpoint}",
                params=params,
                headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
                timeout=30,
            )
            if r.status_code == 429:
                wait = 10 * (2 ** attempt)
                time.sleep(wait)
                continue
            r.raise_for_status()
            data = r.json()
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(data))
            return data
        except requests.RequestException as e:
            last_err = e
            time.sleep(2 ** attempt)

    raise RuntimeError(f"iNaturalist request failed after retries: {endpoint} {params}") from last_err
