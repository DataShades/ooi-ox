#!/usr/bin/env python3
"""Tests for the XOR Gate engine (daemon/xor.py) — the v2 sponge witness.

The XOR from the a-priori: an open/closed gate + the sponge that absorbs by RE-GROUNDING on the prior. These
pin: closed = identity; a grounded difference absorbs at ANY size (no tolerance); a bare claim leaves a
residual E; an under-observed claim grounds (absorbs) once its window exceeds its witness horizon.

Run from the project root:  python ooi_network/tests/test_xor.py
"""

import importlib.util
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import xor as X  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-xor" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_xor_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.XorGateExperiment()


def test_closed_is_identity():
    """claim_rate 0 → the claim IS the prior → gate CLOSED (a-priori identity), sealed, nothing to absorb."""
    r = X.run(claim_rate=0.0, witness_rate=1.0)
    assert r["gate_open"] is False and r["state"] == "closed-identity", r
    assert r["residual_E"] == 0, r


def test_grounded_absorbs_at_any_difference():
    """A GROUNDED (folded) claim is absorbed — re-grounded on the prior — at ANY difference size (no tolerance):
    rate 1.0 and rate 8.0 both absorb, residual E 0."""
    for rate in (1.0, 8.0):
        r = X.run(claim_rate=rate, witness_rate=1.0)
        assert r["gate_open"] and r["absorbed"] and r["state"] == "closed-absorbed", (rate, r)
        assert r["residual_E"] == 0, (rate, r)


def test_bare_leaves_residual_E():
    """A structurally un-groundable (bare) claim cannot be re-grounded → a residual E; the gate stays open."""
    r = X.run(claim_rate=1.0, witness_rate=1.0, claim_bare=True)
    assert r["gate_open"] and not r["absorbed"], r
    assert r["residual_E"] == 1 and r["state"] == "open-residual", r


def test_under_observed_grounds_with_laps():
    """An under-observed claim (window < its witness horizon ≈ 2·being) leaves a residual E now, then grounds
    (absorbs) once the window exceeds it — grounding, NOT a difference tolerance."""
    short = X.run(claim_rate=0.2333016, witness_rate=1.0, claim_laps=1000)   # being 500, horizon ~1000
    assert not short["absorbed"] and short["residual_E"] == 1, short
    s = X.grounding_sweep(claim_rate=0.2333016, witness_rate=1.0, n_min=8, n_max=12)
    assert s["ground_octave"] == 10, s["ground_octave"]                      # grounds at 2^10 = 1024 laps
    by_n = {p["n"]: p for p in s["points"]}
    assert by_n[9]["residual_E"] == 1 and by_n[10]["residual_E"] == 0, (by_n[9], by_n[10])


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-xor schema."""
    e = _plugin()
    rec = X.record_for(4, X.run(claim_rate=1.0, witness_rate=3.0))
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 4


def _main() -> int:
    tests = [test_closed_is_identity, test_grounded_absorbs_at_any_difference, test_bare_leaves_residual_E,
             test_under_observed_grounds_with_laps, test_record_matches_plugin_schema]
    fails = 0
    for t in tests:
        try:
            t()
            print("PASS ", t.__name__)
        except AssertionError as exc:
            fails += 1
            print("FAIL ", t.__name__, "—", exc)
        except Exception as exc:  # noqa: BLE001
            fails += 1
            print("ERROR", t.__name__, "—", type(exc).__name__, exc)
    print(f"\n{len(tests) - fails}/{len(tests)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(_main())
