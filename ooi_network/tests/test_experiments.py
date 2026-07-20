#!/usr/bin/env python3
"""
Tests for the Modular Experimental Platform — CR LDD-Alpha7-001.

Covers the platform refactor (Phase 1) and the inverted/experiment-aware ingress
diode (Phase 2):

  * plugin discovery (drop-in experiments/ registry),
  * Reconstructed Time schema + validation (1440 unique minute slots) + cycle hook,
  * concurrent experiment isolation (CR §2.3): two genesis'd instances get
    distinct channels and Domain Walls; a token minted in one cannot be read in
    another (extends test_exo_boundary's channel-binding property),
  * the EXPERIMENT_GENESIS ledger emitter shape,
  * the Exo-Dynamic Inversion ingress surface: Intake Gateway when dormant,
    context-aware routing QR when an experiment is active.

All pure / offline — no network, no Dash, no Postgres required.

Run from the project root:
    python ooi_network/tests/test_experiments.py
Exit code 0 = all pass, 1 = failure.
"""

import base64
import io
import os
import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from PIL import Image                                       # noqa: E402

import experiments                                          # noqa: E402
from daemon import causal_ledger as cl                      # noqa: E402
from daemon import experiment_registry as registry          # noqa: E402
from daemon import ingress                                  # noqa: E402
from daemon.experiment_base import ExperimentBase           # noqa: E402

_SEED = "TEST_GENESIS_SEED"


# ── Plugin discovery ─────────────────────────────────────────────────────────

def test_plugin_discovery():
    # All four ship as oxexp-<slug>/ folders — finding them proves the hyphen-safe
    # path-based folder discovery works (CR LDD-Alpha8-005).
    s = experiments.slugs()
    for slug in ("stub", "reconstructed_time", "encrypted_chat", "ontological_echoes"):
        assert slug in s, f"{slug} missing from {s}"
    cls = experiments.get("reconstructed_time")
    assert cls is not None and issubclass(cls, ExperimentBase)
    assert experiments.get("does_not_exist") is None


def test_manifest_all_is_dependency_light():
    manifests = experiments.manifest_all()
    by_slug = {m["slug"]: m for m in manifests}
    rt = by_slug["reconstructed_time"]
    assert rt["total_slots"] == 1440
    assert {f["name"] for f in rt["schema"]} == {"minute_index", "image_hash"}


# ── Reconstructed Time — schema, validation, cycle ───────────────────────────

def test_reconstructed_time_validation():
    plugin = experiments.get("reconstructed_time")()
    # Valid record into an empty slot set.
    ok, err = plugin.validate({"minute_index": 42, "image_hash": "abc"}, set())
    assert ok, f"valid record rejected: {err}"
    # Missing required field.
    ok, _ = plugin.validate({"minute_index": 42}, set())
    assert not ok, "missing image_hash must fail"
    # Out-of-range minute.
    ok, _ = plugin.validate({"minute_index": 1440, "image_hash": "x"}, set())
    assert not ok, "minute_index 1440 is out of the 0–1439 range"
    ok, _ = plugin.validate({"minute_index": -1, "image_hash": "x"}, set())
    assert not ok, "negative minute_index must fail"
    # Duplicate slot.
    ok, _ = plugin.validate({"minute_index": 42, "image_hash": "y"}, {42})
    assert not ok, "a filled slot must reject a duplicate"


def test_reconstructed_time_cycle_completes_at_1440():
    plugin = experiments.get("reconstructed_time")()
    assert plugin.is_cycle_complete(1439) is False
    assert plugin.is_cycle_complete(1440) is True

    # Drive a live instance to completion and confirm the hook fires exactly once.
    registry.reset()
    exp = registry.genesis("reconstructed_time", _SEED)
    assert exp.cycle_complete is False
    for m in range(1440):
        ok, err = exp.submit({"minute_index": m, "image_hash": f"h{m}"})
        assert ok, f"slot {m} rejected: {err}"
    assert exp.filled == 1440
    assert exp.cycle_complete is True, "all 1440 slots filled must complete the cycle"
    # A duplicate after completion is still rejected (no double-fill).
    ok, _ = exp.submit({"minute_index": 0, "image_hash": "dup"})
    assert not ok


def test_phase3_capture_is_stubbed():
    plugin = experiments.get("reconstructed_time")()
    raised = False
    try:
        plugin.capture_image()
    except NotImplementedError:
        raised = True
    assert raised, "camera capture must remain a Phase-3 NotImplementedError stub"


# ── Concurrent isolation (CR §2.3) ───────────────────────────────────────────

def test_concurrent_experiments_are_isolated():
    registry.reset()
    a = registry.genesis("stub", _SEED)
    b = registry.genesis("stub", _SEED)   # same type, same engine, same seed

    assert a.experiment_id != b.experiment_id
    assert a.channel != b.channel, "each experiment must get its own channel"

    # Distinct Domain Walls — the dedicated GroupCrypto channels are mathematically
    # incompatible (different modulus P) despite identical slug/engine/seed.
    assert a.group_crypto.domain.P != b.group_crypto.domain.P

    # A [EXO] ChannelConfinement token minted in A cannot be read in B.
    token = a.confinement.encrypt({"slot": "s1", "token": "secret-in-A"})
    assert a.confinement.decrypt(token) == {"slot": "s1", "token": "secret-in-A"}
    assert b.confinement.decrypt(token) is None, "cross-experiment replay must fail closed"


def test_registry_lifecycle():
    registry.reset()
    assert registry.active() == []
    exp = registry.genesis("stub", _SEED)
    assert registry.get(exp.experiment_id) is exp
    assert len(registry.active()) == 1
    assert registry.retire(exp.experiment_id) is exp
    assert registry.get(exp.experiment_id) is None
    assert registry.active() == []
    assert registry.retire("exp_nope") is None


def test_unknown_slug_raises():
    raised = False
    try:
        registry.genesis("not_a_real_experiment", _SEED)
    except KeyError:
        raised = True
    assert raised, "genesis of an unknown slug must raise KeyError"


# ── Ledger emitter shape ─────────────────────────────────────────────────────

def test_experiment_genesis_ledger_event_shape():
    captured = []
    orig = cl.emit
    cl.emit = lambda ev: captured.append(ev)   # intercept without touching disk
    try:
        cl.experiment_genesis(
            experiment_id="exp_abcd1234", slug="reconstructed_time",
            title="Reconstructed Time", channel="EXP::reconstructed_time::exp_abcd1234",
            physics_engine="pi_spigot",
            capture_route="/capture?experiment_id=exp_abcd1234", total_slots=1440,
        )
    finally:
        cl.emit = orig
    assert len(captured) == 1
    ev = captured[0]
    assert ev["event_type"] == "EXPERIMENT_GENESIS"
    for key in ("experiment_id", "slug", "title", "channel",
                "physics_engine", "capture_route", "total_slots"):
        assert key in ev, f"EXPERIMENT_GENESIS missing '{key}'"
    assert ev["total_slots"] == 1440


# ── Exo-Dynamic Inversion — ingress surface ──────────────────────────────────

def _inert_state() -> dict:
    """A dormant substrate (no active nodes → inert / sub-dyadic)."""
    return {"nodes": {}, "events_total": 0,
            "file": "soa_causal_ledger_X.jsonl", "ruptures": []}


def test_ingress_intake_gateway_when_dormant_and_no_experiment():
    ingress.reset()
    r = ingress.compute(_inert_state(), experiments=None, now=1000.0)
    assert r["mode"] == "intake"
    assert r["intake_gateway"] is True
    assert r["lifecycle"] == "inert"          # back-compatible lifecycle value
    uri = ingress.render(r)
    img = Image.open(io.BytesIO(base64.b64decode(uri.split(",", 1)[1])))
    assert img.format == "PNG", "Intake Gateway must render a PNG tile"


def test_ingress_routes_to_capture_url_when_experiment_active():
    os.environ["OOI_PUBLIC_BASE_URL"] = "https://dev.opendata.ai"
    ingress.reset()
    exp_manifest = {
        "experiment_id": "exp_abcd1234",
        "slug": "reconstructed_time",
        "title": "Reconstructed Time",
        "capture_route": "/capture?experiment_id=exp_abcd1234",
        "physics_engine": "pi_spigot",
        "total_slots": 1440,
    }
    r = ingress.compute(_inert_state(), experiments=[exp_manifest], now=1000.0)
    assert r["mode"] == "experiment"
    assert r["lifecycle"] == "live", "an active experiment brings the surface back to life"
    assert r["experiment_count"] == 1
    assert r["route_url"] == "https://dev.opendata.ai/capture?experiment_id=exp_abcd1234"
    assert "scan to participate" in r["caption"]
    # The QR encodes the routing URL and is a scannable PNG.
    uri = ingress.render(r)
    img = Image.open(io.BytesIO(base64.b64decode(uri.split(",", 1)[1])))
    assert img.format == "PNG" and img.size[0] >= 100


def test_ingress_back_compat_without_experiments():
    """compute() with no experiments arg behaves exactly as Alpha v6."""
    ingress.reset()
    r = ingress.compute(_inert_state(), now=1000.0)
    assert r["lifecycle"] == "inert"
    assert r["mode"] == "intake"   # dormant surface still presents the gateway
    assert r["experiment_count"] == 0


def _main() -> int:
    tests = [
        test_plugin_discovery,
        test_manifest_all_is_dependency_light,
        test_reconstructed_time_validation,
        test_reconstructed_time_cycle_completes_at_1440,
        test_phase3_capture_is_stubbed,
        test_concurrent_experiments_are_isolated,
        test_registry_lifecycle,
        test_unknown_slug_raises,
        test_experiment_genesis_ledger_event_shape,
        test_ingress_intake_gateway_when_dormant_and_no_experiment,
        test_ingress_routes_to_capture_url_when_experiment_active,
        test_ingress_back_compat_without_experiments,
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
