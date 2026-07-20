#!/usr/bin/env python3
"""
Tests for durable control-plane persistence — Alpha 9 (daemon/state_store.py).

The SoA's in-memory control plane — server-owner **enablement + grant envelopes**
and the live **experiment registry** — is snapshotted to a filesystem JSON file on
every mutation and restored on boot, so a restart no longer wipes it.

Covers, all in-process (no live server, no SoA):
  * the JSON store: atomic save -> load round-trip + clear,
  * grants.snapshot()/restore(): enablement + per-knob grants survive,
  * registry.snapshot()/restore(): config + records + cycle flag survive, crypto is
    re-derived (channel identity preserved), unknown/uninstalled slugs are skipped,
  * a full "restart" simulation: save the live state, drop both registries, reload
    from disk, and assert enablement + grants + the experiment (with its records) all
    come back.

Run from the project root:
    python ooi_network/tests/test_state_store.py
Exit code 0 = all pass, 1 = failure.
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

import experiments                                          # noqa: E402
from daemon import experiment_registry as registry          # noqa: E402
from daemon import grants                                   # noqa: E402
from daemon import state_store                              # noqa: E402

_SEED = "LAGRANGE_EARTH_MOON_1786_01_13_0039"     # matches the SoA GENESIS seed
_SLUG = "causal_set"                              # second settings/grants consumer


def _clean() -> None:
    """Reset the shared module singletons between tests."""
    grants.reset()
    registry.reset()


def _genesis_alu(cycle_size: int = 4):
    """Genesis a Causal ALU in-process (envelope=None => open, the Phase-A path)."""
    return registry.genesis(
        _SLUG, _SEED, settings={"stage": "logic", "max_operand": 1,
                                "cycle_size": cycle_size}, envelope=None)


def _alu_record(seq: int) -> dict:
    return {"seq": seq, "operator": "AND", "operands": "[1, 1]", "result": 1,
            "regime": "triadic", "sheared_membrane_hash": ""}


# ── 1. The JSON store ────────────────────────────────────────────────────────
def test_store_roundtrip_and_clear():
    tmp = tempfile.mkdtemp(prefix="ooi_state_")
    prev = os.environ.get(state_store.ENV_STATE_DIR)
    os.environ[state_store.ENV_STATE_DIR] = tmp
    try:
        # absent store loads empty
        assert state_store.load() == ({}, [])
        g = {"causal_set": {"slug": "causal_set", "enabled": True, "grants": {}}}
        e = [{"experiment_id": "exp_abcd1234", "slug": "causal_set",
              "physics_engine": "causal_set", "settings": {"cycle_size": 4},
              "records": [], "cycle_complete": False}]
        state_store.save(g, e)
        lg, le = state_store.load()
        assert lg == g, lg
        assert le == e, le
        state_store.clear()
        assert state_store.load() == ({}, [])
    finally:
        if prev is None:
            os.environ.pop(state_store.ENV_STATE_DIR, None)
        else:
            os.environ[state_store.ENV_STATE_DIR] = prev
        shutil.rmtree(tmp, ignore_errors=True)


def test_load_tolerates_corruption():
    """A truncated/garbage file must not crash boot — load returns empty."""
    tmp = tempfile.mkdtemp(prefix="ooi_state_")
    prev = os.environ.get(state_store.ENV_STATE_DIR)
    os.environ[state_store.ENV_STATE_DIR] = tmp
    try:
        (Path(tmp) / "control.json").write_text("{ this is not json", encoding="utf-8")
        assert state_store.load() == ({}, [])
    finally:
        if prev is None:
            os.environ.pop(state_store.ENV_STATE_DIR, None)
        else:
            os.environ[state_store.ENV_STATE_DIR] = prev
        shutil.rmtree(tmp, ignore_errors=True)


# ── 2. Grants snapshot/restore ───────────────────────────────────────────────
def test_grants_snapshot_restore():
    _clean()
    grants.set_enabled(_SLUG, True)
    ok, err, _ = grants.set_grants(_SLUG, {
        "max_operand": {"mode": "bounded", "bounds": {"min": 0, "max": 8}},
        "stage": {"mode": "locked", "value": "logic"},
    })
    assert ok, err
    snap = grants.snapshot()

    grants.reset()
    assert not grants.is_enabled(_SLUG)            # gone after reset

    grants.restore(snap)
    assert grants.is_enabled(_SLUG)                # enablement restored
    env = grants.envelope_for(_SLUG)
    assert env.grants["max_operand"].mode == "bounded"
    assert env.grants["max_operand"].bounds == {"min": 0, "max": 8}
    assert env.grants["stage"].mode == "locked"
    assert env.grants["stage"].value == "logic"


# ── 3. Registry snapshot/restore ─────────────────────────────────────────────
def test_registry_snapshot_restore_preserves_records_and_channel():
    _clean()
    exp = _genesis_alu(cycle_size=4)
    eid, channel = exp.experiment_id, exp.channel
    assert exp.submit(_alu_record(0))[0]
    assert exp.submit(_alu_record(1))[0]
    assert exp.filled == 2 and not exp.cycle_complete

    snap = registry.snapshot()
    registry.reset()
    assert registry.get(eid) is None               # dropped

    restored = registry.restore(snap, _SEED)
    assert len(restored) == 1
    back = registry.get(eid)
    assert back is not None
    # config + records + cycle flag survive
    assert back.settings["cycle_size"] == 4
    assert back.settings["max_operand"] == 1
    assert back.filled == 2
    assert set(back.records.keys()) == {0, 1}
    assert not back.cycle_complete
    # crypto re-derived deterministically — same channel identity, primitives present
    assert back.channel == channel
    assert back.confinement is not None and back.group_crypto is not None


def test_registry_restore_preserves_completed_cycle():
    _clean()
    exp = _genesis_alu(cycle_size=2)
    exp.submit(_alu_record(0))
    exp.submit(_alu_record(1))                      # closes the cycle (size 2)
    assert exp.cycle_complete
    snap = registry.snapshot()
    registry.reset()
    back = registry.restore(snap, _SEED)[0]
    assert back.cycle_complete                      # completion flag persisted


def test_registry_restore_skips_unknown_slug():
    _clean()
    restored = registry.restore(
        [{"experiment_id": "exp_dead", "slug": "no_such_plugin",
          "physics_engine": "pi_spigot", "settings": {}, "records": [],
          "cycle_complete": False}], _SEED)
    assert restored == []
    assert registry.get("exp_dead") is None


# ── 4. Full "restart" simulation through the on-disk store ───────────────────
def test_full_restart_simulation():
    tmp = tempfile.mkdtemp(prefix="ooi_state_")
    prev = os.environ.get(state_store.ENV_STATE_DIR)
    os.environ[state_store.ENV_STATE_DIR] = tmp
    try:
        _clean()
        grants.set_enabled(_SLUG, True)
        grants.set_grants(_SLUG, {"cycle_size": {"mode": "open"}})
        exp = _genesis_alu(cycle_size=3)
        eid = exp.experiment_id
        exp.submit(_alu_record(0))
        # persist exactly as the SoA does after a mutation
        state_store.save(grants.snapshot(), registry.snapshot())

        # —— simulate a process restart: drop everything, reload from disk ——
        _clean()
        assert not grants.is_enabled(_SLUG) and registry.get(eid) is None
        g_snap, e_snap = state_store.load()
        grants.restore(g_snap)
        restored = registry.restore(e_snap, _SEED)

        assert grants.is_enabled(_SLUG)             # server-owner policy survived
        assert len(restored) == 1
        back = registry.get(eid)
        assert back is not None and back.filled == 1
        assert back.settings["cycle_size"] == 3
    finally:
        if prev is None:
            os.environ.pop(state_store.ENV_STATE_DIR, None)
        else:
            os.environ[state_store.ENV_STATE_DIR] = prev
        shutil.rmtree(tmp, ignore_errors=True)
        _clean()


def _main() -> int:
    tests = [
        test_store_roundtrip_and_clear,
        test_load_tolerates_corruption,
        test_grants_snapshot_restore,
        test_registry_snapshot_restore_preserves_records_and_channel,
        test_registry_restore_preserves_completed_cycle,
        test_registry_restore_skips_unknown_slug,
        test_full_restart_simulation,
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
