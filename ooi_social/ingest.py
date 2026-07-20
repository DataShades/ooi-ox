"""
ooi_social/ingest.py — the SX ingest worker (LM-2 BUILD 1).
====================================================================================================
Reads the SAME published-CSV endpoints the recognized PHP site reads (the sheet remains the
operator's editing surface in v0 — recognition over replacement, §3.1), with the PHP's cache
semantics preserved: a file cache with a default 60-minute window and a STALE FALLBACK when
the remote fetch fails.  Offline-first: with no network and no cache, the vendored GENESIS
snapshot (ooi_social/genesis/*.csv — the three tabs as fetched 2026-07-12) serves.

[EXO] / stdlib only (urllib); no crypto_core.
"""

from __future__ import annotations

import hashlib
import os
import time
import urllib.request
from typing import Dict, Optional, Tuple

from ooi_social.registry import Registry

_BASE = os.path.dirname(os.path.abspath(__file__))
GENESIS_DIR = os.path.join(_BASE, "genesis")
STATE_PATH = os.path.join(_BASE, "state", "registry.json")
CACHE_DIR = os.path.join(_BASE, "state", "_cache")

_PUB = ("https://docs.google.com/spreadsheets/d/e/2PACX-1vS8YRskTTYLQHuvLiwszeFyyFeF9WEUfKk5"
        "mBx208AX2pr0-Q-KYOD4gc4CutlfF563e7mmVYMd-wt-/pub?gid={gid}&single=true&output=csv")
PERSONAS_CSV_URL = _PUB.format(gid=0)
SOIS_CSV_URL = _PUB.format(gid=482048668)
CONSTRUCTS_CSV_URL = _PUB.format(gid=1987862599)


def _genesis_text(name: str) -> str:
    with open(os.path.join(GENESIS_DIR, name), encoding="utf-8") as fh:
        return fh.read()


def genesis_registry() -> Registry:
    """The vendored genesis snapshot (2 personas · 7 SoIs · 36 constructs) — no network;
    every record marked ``recognized`` per the honesty rule."""
    return Registry.from_csv_texts(
        _genesis_text("personas.csv"), _genesis_text("sois.csv"),
        _genesis_text("constructs.csv"), genesis=True, source="genesis")


def fetch_csv(url: str, cache_minutes: int = 60,
              cache_dir: str = CACHE_DIR) -> Tuple[Optional[str], str]:
    """The PHP cache semantics: fresh cache → cached; else fetch → cache; fetch failure →
    STALE cache if present.  Returns (text | None, provenance)."""
    os.makedirs(cache_dir, exist_ok=True)
    cache_file = os.path.join(cache_dir, hashlib.md5(url.encode()).hexdigest() + ".csv")

    if cache_minutes > 0 and os.path.exists(cache_file):
        age_min = (time.time() - os.path.getmtime(cache_file)) / 60.0
        if age_min <= cache_minutes:
            with open(cache_file, encoding="utf-8") as fh:
                return fh.read(), "cache"

    try:
        with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310 (fixed https URL)
            text = resp.read().decode("utf-8")
        with open(cache_file, "w", encoding="utf-8") as fh:
            fh.write(text)
        return text, "remote"
    except Exception:  # noqa: BLE001 — the stale fallback is the design (the PHP kept it)
        if os.path.exists(cache_file):
            with open(cache_file, encoding="utf-8") as fh:
                return fh.read(), "stale-cache"
        return None, "unavailable"


def ingest(cache_minutes: int = 60, state_path: str = STATE_PATH) -> Dict[str, object]:
    """Refresh the registry from the sheet's published CSVs; persist the JSON state.  On any
    missing tab the genesis snapshot serves and the provenance says so (graceful — never
    raises for a fetch failure)."""
    texts, provenance = {}, {}
    for name, url in (("personas", PERSONAS_CSV_URL), ("sois", SOIS_CSV_URL),
                      ("constructs", CONSTRUCTS_CSV_URL)):
        text, prov = fetch_csv(url, cache_minutes)
        texts[name], provenance[name] = text, prov

    if any(t is None for t in texts.values()):
        reg = genesis_registry()
        provenance["fallback"] = "genesis"
    else:
        reg = Registry.from_csv_texts(texts["personas"], texts["sois"], texts["constructs"],
                                      genesis=True, source="sheet",
                                      ingested_at=time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                                time.gmtime()))
    reg.save(state_path)
    return {"summary": reg.summary(), "provenance": provenance}


def current_registry(state_path: str = STATE_PATH) -> Registry:
    """The registry as last ingested, else the genesis snapshot."""
    if os.path.exists(state_path):
        try:
            return Registry.load(state_path)
        except Exception:  # noqa: BLE001 — a corrupt state never downs the surface
            pass
    return genesis_registry()
