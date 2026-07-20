#!/usr/bin/env python3
"""
Tests for oxexp-holographic-relativity Phase B — the substrate lens (Alpha 10).

Design: docs/oxexp-holographic-relativity-design.md.  The lens drives the SAME readout as
Phase A (serialise / stride-5 cage / anvil — `holographic_ca`) from **real `crypto_core`
NodeMatrix frames** evolved for different ratchet-tick counts (delta = the Clock-Delta).

Covers: determinism + shape; the readout reuse; ticks_b floor; distinct observers;
per-channel (per-instance) distinctness; the sweep matches the per-delta path; the `mode`
setting.  Real ratchets (the causal_set drag is a cheap hash read) so this is fast.

Run from the project root:
    python ooi_network/tests/test_holographic_substrate.py
"""

import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

import experiments                                          # noqa: E402
from daemon import holographic_substrate as hsub            # noqa: E402

_CH = "EXP::holographic_relativity::test01"


def test_substrate_deterministic_and_shaped():
    a = hsub.evaluate_substrate(_CH, 20, -5)
    b = hsub.evaluate_substrate(_CH, 20, -5)
    assert a == b, "substrate evaluation must be deterministic (re-derives from the seed)"
    assert len(a["frame_a"]) == 6 and len(a["frame_a"][0]) == 6
    assert len(a["microstate"]) == 4 and len(a["microstate"][0]) == 21


def test_substrate_reuses_phase_a_readout():
    o = hsub.evaluate_substrate(_CH, 10, -2)
    cage_ones = sum(map(sum, o["microstate"])) + sum(map(sum, o["exhaust"]))
    assert o["entropy"] == cage_ones - sum(map(sum, o["microstate"]))   # same anvil readout


def test_substrate_ticks_b_floors_at_zero():
    o = hsub.evaluate_substrate(_CH, 20, -50)
    assert o["ticks_b"] == 0 and o["ticks_a"] == 20


def test_substrate_observers_distinct():
    o = hsub.evaluate_substrate(_CH, 20, 0)
    assert o["frame_a"] != o["frame_b"]              # seeded ::A vs ::B → different real states


def test_substrate_is_per_instance():
    a = hsub.evaluate_substrate("EXP::x::1", 20, -3)["frame_a"]
    b = hsub.evaluate_substrate("EXP::x::2", 20, -3)["frame_a"]
    assert a != b                                     # channel-seeded → distinct per experiment


def test_sweep_substrate_matches_per_delta():
    rows = hsub.sweep_substrate(_CH, 20, -5, 0)
    assert [r["delta_vdf"] for r in rows] == list(range(-5, 1))
    for r in rows:                                    # incremental B-cache is faithful
        assert r["entropy"] == hsub.evaluate_substrate(_CH, 20, r["delta_vdf"])["entropy"]


def test_plugin_has_mode_setting():
    p = experiments.get("holographic_relativity")()
    m = next((s for s in p.settings_schema() if s.name == "mode"), None)
    assert m is not None and m.default == "toy"
    assert set(m.bounds["choices"]) == {"toy", "substrate"}


def _main() -> int:
    tests = [
        test_substrate_deterministic_and_shaped,
        test_substrate_reuses_phase_a_readout,
        test_substrate_ticks_b_floors_at_zero,
        test_substrate_observers_distinct,
        test_substrate_is_per_instance,
        test_sweep_substrate_matches_per_delta,
        test_plugin_has_mode_setting,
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
