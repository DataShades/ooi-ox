#!/usr/bin/env python3
"""
Tests for the [EXO] Holographic Ingress Surface (QR diode).

Covers the state engine (resolution ladder, domain column, metabolic lifecycle),
the QR rendering, and the graceful no-op of the Postgres anchor when no DB is
configured.  All pure / offline — no network, no Dash, no Postgres required.

Run from the project root:
    python ooi_network/tests/test_ingress.py
Exit code 0 = all pass, 1 = failure.
"""

import base64
import io
import os
import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from PIL import Image                          # noqa: E402
from daemon import engines, ingress, ingress_store   # noqa: E402


def _state(synced: int, *, drag_synced=0, drag_unsynced=10,
           events=100, ruptures=None, file="soa_causal_ledger_X.jsonl") -> dict:
    """Build a dashboard-style state with exactly `synced` converged strata
    (all four strata present; the first `synced` resolved to ≈0 drag)."""
    nodes = {}
    for i, e in enumerate(engines.ENGINE_NAMES):
        d = drag_synced if i < synced else drag_unsynced
        nodes[f"G:{e}:N{i}"] = {"active": True, "physics": e, "drag": d}
    return {"nodes": nodes, "events_total": events, "file": file,
            "ruptures": ruptures or []}


# ── Resolution ladder ────────────────────────────────────────────────────────

def test_resolution_ladder():
    for k, expected in [(0, "inert"), (1, "inert"), (2, "dyadic"),
                        (3, "triadic"), (4, "quadratic")]:
        ingress.reset()
        r = ingress.compute(_state(k), now=1000.0)
        assert r["resolution_space"] == expected, f"{k} synced → {r['resolution_space']} (want {expected})"
        assert r["lifecycle"] == ("inert" if k <= 1 else "live"), f"{k}: {r['lifecycle']}"


def test_quintic_requires_sustained_quadratic():
    ingress.reset()
    r1 = ingress.compute(_state(4, events=100), now=1000.0)
    assert r1["resolution_space"] == "quadratic", "fresh 4-strata = quadratic, not yet quintic"
    # Quadratic held past the window, with substrate still ticking → quintic, live.
    r2 = ingress.compute(_state(4, events=101), now=1000.0 + ingress.QUINTIC_WINDOW + 1)
    assert r2["resolution_space"] == "quintic"
    assert r2["lifecycle"] == "live"
    # The 6th-Wall projection shows in the payload + caption.
    assert "PROJECTED (1)" in r2["caption"]


# ── Domain column ────────────────────────────────────────────────────────────

def test_domain_column_stable_then_changes():
    ingress.reset()
    a = ingress.compute(_state(2, events=100), now=1000.0)
    b = ingress.compute(_state(2, events=100), now=1001.0)          # identical substrate
    assert a["domain_column"] == b["domain_column"], "stable state ⇒ stable domain column"
    c = ingress.compute(_state(2, events=101, drag_unsynced=20), now=1002.0)  # state shifted
    assert c["domain_column"] != a["domain_column"], "state shift ⇒ new domain column"
    assert a["domain_column"].startswith("0x") and len(a["domain_column"]) == 14


# ── Metabolic lifecycle ──────────────────────────────────────────────────────

def test_lifecycle_pruned_on_drag_surge():
    ingress.reset()
    r = ingress.compute(_state(0, drag_synced=15, drag_unsynced=15), now=1000.0)
    assert r["lifecycle"] == "pruned", "systemic drag ≥ PRUNE_DRAG must cull the surface"


def test_lifecycle_pruned_on_recent_rupture():
    ingress.reset()
    r = ingress.compute(_state(2, ruptures=[{"ts": 1000.0, "hd": 1.6}]), now=1005.0)
    assert r["lifecycle"] == "pruned", "a recent HORIZON_RUPTURE must cull the surface"


def test_lifecycle_expires_when_ticks_stop():
    ingress.reset()
    live = ingress.compute(_state(2, events=100), now=1000.0)
    assert live["lifecycle"] == "live"
    stale = ingress.compute(_state(2, events=100), now=1000.0 + ingress.TTL + 1)  # no new activity
    assert stale["lifecycle"] == "expired", "a concluded tick sequence must go stale"


# ── Payload + QR rendering ───────────────────────────────────────────────────

def test_payload_schema():
    ingress.reset()
    r = ingress.compute(_state(4, events=200), now=1718000000.0)
    p = r["payload"]
    assert set(p) == {"epoch_timestamp", "domain_column", "resolution_space", "vdf_vector"}
    assert p["vdf_vector"] == [100, 200, 300, 400]
    assert p["resolution_space"] == "quadratic"
    assert isinstance(p["epoch_timestamp"], int)


def test_render_live_is_scannable_png_and_nonlive_is_placeholder():
    ingress.reset()
    r = ingress.compute(_state(4, events=300), now=1000.0)
    uri = ingress.render(r)
    assert uri.startswith("data:image/png;base64,")
    img = Image.open(io.BytesIO(base64.b64decode(uri.split(",", 1)[1])))
    assert img.format == "PNG" and img.size[0] >= 100, "live QR must be a real PNG"

    r["lifecycle"] = "pruned"        # force a non-live state
    uri2 = ingress.render(r)
    img2 = Image.open(io.BytesIO(base64.b64decode(uri2.split(",", 1)[1])))
    assert img2.format == "PNG", "non-live state still renders a (shrouded) placeholder PNG"


# ── Postgres anchor — graceful when no DB ────────────────────────────────────

def test_anchor_is_noop_without_database_url():
    saved = os.environ.pop("DATABASE_URL", None)
    ingress_store._initialised = False
    ingress_store._enabled = False
    try:
        assert ingress_store.init() is False, "no DATABASE_URL ⇒ persistence disabled"
        # persist must not raise when disabled.
        ingress_store.persist(
            {"domain_column": "0xDEAD", "resolution_space": "dyadic",
             "payload": {"vdf_vector": [100, 200, 300, 400], "domain_column": "0xDEAD"},
             "vdf_drag": {}, "systemic_drag": 0.0},
            {"file": ""}, [],
        )
        assert ingress_store.is_enabled() is False
    finally:
        if saved is not None:
            os.environ["DATABASE_URL"] = saved


def _main() -> int:
    tests = [
        test_resolution_ladder,
        test_quintic_requires_sustained_quadratic,
        test_domain_column_stable_then_changes,
        test_lifecycle_pruned_on_drag_surge,
        test_lifecycle_pruned_on_recent_rupture,
        test_lifecycle_expires_when_ticks_stop,
        test_payload_schema,
        test_render_live_is_scannable_png_and_nonlive_is_placeholder,
        test_anchor_is_noop_without_database_url,
    ]
    failures = 0
    for t in tests:
        try:
            t()
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {t.__name__}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"ERROR {t.__name__}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS  {t.__name__}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_main())
