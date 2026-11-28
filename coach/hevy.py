"""Minimal client for the Hevy public API (https://api.hevyapp.com/docs/).

The API key is read from the HEVY_API_KEY environment variable or a local `.env` file
(git-ignored). It is never printed or written anywhere else.
"""
from __future__ import annotations

import json
import os
import pathlib
import ssl
import urllib.error
import urllib.request

BASE = "https://api.hevyapp.com"
ROOT = pathlib.Path(__file__).resolve().parent.parent
LB_PER_KG = 2.20462262


def _ssl_context() -> ssl.SSLContext:
    # python.org macOS builds ship without root certs; fall back to the system bundle.
    system_bundle = pathlib.Path("/etc/ssl/cert.pem")
    return ssl.create_default_context(cafile=str(system_bundle)) if system_bundle.exists() else ssl.create_default_context()


def api_key() -> str:
    key = os.environ.get("HEVY_API_KEY", "").strip()
    env = ROOT / ".env"
    if not key and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("HEVY_API_KEY="):
                key = line.split("=", 1)[1].strip()
    if not key:
        raise SystemExit("Set HEVY_API_KEY (environment variable or .env). Hevy Pro: Settings → Developer.")
    return key


def request(method: str, path: str, body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        BASE + path,
        data=data,
        method=method,
        headers={"api-key": api_key(), "accept": "application/json", "content-type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, context=_ssl_context()) as r:
            raw = r.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path} -> {e.code}: {e.read().decode()[:300]}")


def paged(path: str, key: str, page_size: int = 10):
    """Yield items from a paged Hevy endpoint, newest first."""
    page = 1
    while True:
        sep = "&" if "?" in path else "?"
        res = request("GET", f"{path}{sep}page={page}&pageSize={page_size}") or {}
        yield from res.get(key, [])
        if page >= res.get("page_count", 1):
            return
        page += 1


def latest_sets(routine_ids: set[str]) -> dict[str, tuple[str, list[tuple[float, int]]]]:
    """template_id -> (date, [(load_lb, reps), ...]) from the newest logged workout that
    contains the exercise. Only workouts started from the given routines count, so one-off
    sessions (travel, deloads) don't move the program."""
    found: dict[str, tuple[str, list[tuple[float, int]]]] = {}
    for w in paged("/v1/workouts", "workouts"):
        if w.get("routine_id") not in routine_ids:
            continue
        for ex in w["exercises"]:
            tid = ex["exercise_template_id"]
            if tid in found:
                continue
            sets = [((s.get("weight_kg") or 0) * LB_PER_KG, s.get("reps") or 0) for s in ex["sets"] if s["type"] == "normal"]
            if sets:
                found[tid] = (w["start_time"][:10], sets)
    return found
