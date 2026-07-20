"""
Durable control-plane state — Alpha 9
=====================================
Persists the SoA's in-memory control plane — the server-owner **enablement + grant
envelopes** and the live **experiment registry** (config + accepted records + cycle
state) — to a filesystem JSON snapshot, so a restart no longer wipes them. Restored
on SoA boot.

Why the filesystem (not Postgres): the Postgres ontological anchor is **physics-only**
by design (never users/sessions/identities/app data); app state already lives on disk
(captures, datasets, the CKAN dummy node). This follows that convention.

A single **atomic** JSON file under `OOI_STATE_DIR` (default `ooi_network/state/`,
gitignored). For a real deployment set `OOI_STATE_DIR` to a persistent path (e.g.
`/var/lib/ooi-ox/state`).

Separation of concerns: `grants` / `experiment_registry` expose `snapshot()` +
`restore()`; this module only does file I/O; the SoA orchestrates (save after a
mutation, restore on boot).  Stdlib-only; never raises (a persistence hiccup must
not break the SoA).
"""

import json
import logging
import os
from pathlib import Path
from typing import List, Optional, Tuple

log = logging.getLogger("state_store")

ENV_STATE_DIR = "OOI_STATE_DIR"
_DEFAULT_DIR = Path(__file__).resolve().parent.parent / "state"
_FILE = "control.json"
_SCHEMA = 1


def _path() -> Path:
    # `or` so an empty-string env var falls back to the default.
    return Path(os.environ.get(ENV_STATE_DIR) or str(_DEFAULT_DIR)) / _FILE


def save(grants_snapshot: dict, experiments_snapshot: List[dict],
         federation_snapshot: Optional[List[dict]] = None,
         code_anchor_snapshot: Optional[List[dict]] = None,
         cx_snapshot: Optional[dict] = None) -> None:
    """Atomically persist the control-plane snapshot.  Never raises.  `federation_snapshot` (Phase 0.5
    root attestations), `code_anchor_snapshot` (the CX code-causal-history lineage), and `cx_snapshot`
    (the CX phase-lock registry + ratchet, Alpha 13) are optional + default empty, so older callers are
    unaffected."""
    p = _path()
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_text(json.dumps({"schema": _SCHEMA, "grants": grants_snapshot,
                                   "experiments": experiments_snapshot,
                                   "federation": federation_snapshot or [],
                                   "code_anchor": code_anchor_snapshot or [],
                                   "cx": cx_snapshot or {}}, indent=2),
                       encoding="utf-8")
        os.replace(tmp, p)   # atomic rename (POSIX + Windows) — no torn reads
    except OSError as exc:  # noqa: BLE001
        log.error("[state] save failed (%s): %s", p, exc)


def load() -> Tuple[dict, List[dict]]:
    """Return (grants_snapshot, experiments_snapshot); ({}, []) when absent/corrupt."""
    p = _path()
    if not p.exists():
        return {}, []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data.get("grants") or {}, data.get("experiments") or []
    except (OSError, ValueError) as exc:  # noqa: BLE001
        log.error("[state] load failed (%s): %s — starting from a clean slate", p, exc)
        return {}, []


def load_federation() -> List[dict]:
    """Return the persisted federation attestations (Phase 0.5); `[]` when absent/corrupt.  Kept
    separate from `load()` so its `(grants, experiments)` contract is unchanged."""
    p = _path()
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("federation") or []
    except (OSError, ValueError) as exc:  # noqa: BLE001
        log.error("[state] federation load failed (%s): %s", p, exc)
        return []


def load_code_anchor() -> List[dict]:
    """Return the persisted CX code-causal-history lineage (Alpha 13); `[]` when absent/corrupt.  Kept
    separate from `load()` so its `(grants, experiments)` contract is unchanged.  This is the SoA's
    working mirror; the durable record is on mldata (the externality) and the lineage can be rebuilt
    from it."""
    p = _path()
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("code_anchor") or []
    except (OSError, ValueError) as exc:  # noqa: BLE001
        log.error("[state] code_anchor load failed (%s): %s", p, exc)
        return []


def load_cx() -> dict:
    """Return the persisted CX phase-lock state (Alpha 13): `{"registry": {persona: [acts]}, "ratchet": N}`;
    `{}` when absent/corrupt.  The SoA's durable working mirror; mldata is the source-of-truth record."""
    p = _path()
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("cx") or {}
    except (OSError, ValueError) as exc:  # noqa: BLE001
        log.error("[state] cx load failed (%s): %s", p, exc)
        return {}


def clear() -> None:
    """Delete the persisted snapshot — used by the SoA epoch reset (`/admin/reset`)."""
    try:
        _path().unlink(missing_ok=True)
    except OSError as exc:  # noqa: BLE001
        log.error("[state] clear failed: %s", exc)
