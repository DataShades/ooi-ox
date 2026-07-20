#!/usr/bin/env python3
"""Tests for the Quad Hinge engine (daemon/quad_hinge.py) and the oxexp-quad-hinge record shape.

Two FOLDED double-hinges mutually assure a shared '0' (the ground-invariant fold) and co-measure any '1'
(the witness horizon). These pin: two pairs with DIFFERENT beings still share the fold (assured); the XOR
co-measure agrees; and the anti-chaos contrast (the fold is a fixed point, the raw being is a moving target).

Run from the project root:  python ooi_network/tests/test_quad_hinge.py
"""

import importlib.util
import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import quad_hinge as QH  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-quad-hinge" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_quad_hinge_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.QuadHingeExperiment()


def test_two_folded_pairs_are_assured():
    """Two folded double-hinges at different rates → both GROUNDED in the shared prior (both settled) + both
    reach the 1 → mutually assured (a priori, NOT slip-gated). Different stances → not identical."""
    r = QH.run(rate_a=1.0, rate_b=3.0)
    assert r["actor_a"]["settled"] and r["actor_b"]["settled"], r
    assert r["grounded"] and r["one_match"] and r["assured"], r      # grounded in the shared prior — no slip tolerance
    assert r["identical"] is False, r                                # different stances → not identical
    assert r["assurance_frac"] == 1.0, r["assurance_frac"]


def test_identity_is_exact_at_any_value():
    """A priori agreement = IDENTITY of stance on the shared prior → identical fold EXACTLY, at ANY value (the
    value 4.2299 / 4.2301 / 4.23 is irrelevant; the identity is everything). Not a proximity-to-4.23 tolerance."""
    for rate in (1.0004, 1.0007, 1.0008):
        r = QH.run(rate_a=rate, rate_b=rate)
        assert r["identical"] and r["assured"], (rate, r)
        assert r["fold_slip"] == 0.0, (rate, r["fold_slip"])
        assert r["actor_a"]["fold_pi"] == r["actor_b"]["fold_pi"], (rate, r)   # identical fold, exactly


def test_acceptance_is_not_a_capture_range():
    """Steven's correction: a posteriori 'capture range' cannot define a priori acceptance. A pair whose folds
    differ substantially (0.5 vs 8.0 → fold-slip ≫ any small tolerance) is STILL grounded in the shared prior →
    assured; the relational difference is MEASURED, not gated. (The old FOLD_TOL would have wrongly rejected it.)"""
    r = QH.run(rate_a=0.5, rate_b=8.0)
    assert r["grounded"] and r["assured"], r                         # grounded in the prior → a priori assured
    assert r["identical"] is False and r["fold_slip"] > QH.FOLD_TOL, r  # a large, honest relational difference


def test_chaos_fold_fixed_being_moving():
    """The anti-chaos contrast: across the well-resolved regime the fold is a FIXED POINT (tiny spread) while
    the raw being is a MOVING TARGET (wide spread) — being scatters many-fold more (why a bare hinge = chaos)."""
    c = QH.chaos(rate_min=0.7, rate_max=3.0, n=9)
    assert c["fold_is_fixed_point"] and c["being_is_moving_target"], c
    assert c["scatter_ratio"] is not None and c["scatter_ratio"] > 10, c["scatter_ratio"]


def test_under_observed_is_refused():
    """The pre-fold precondition, live (Steven's laps-1000 probe): at a short window a party can't settle
    (observed < its own witness horizon ≈ 2·being) → the quad REFUSES to assure (under_observed), rather than
    asserting a false agreement. Raising laps settles it."""
    short = QH.run(rate_a=0.2333016, rate_b=1.0, laps=1000)         # A's being 500 → horizon ~1000 = the ceiling
    assert not short["assured"] and short["under_observed"], short
    assert short["actor_a"]["settled"] is False, short["actor_a"]
    full = QH.run(rate_a=0.2333016, rate_b=1.0, laps=262144)        # enough laps → A settles
    assert full["actor_a"]["settled"] is True, full["actor_a"]


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-quad-hinge schema; xor is valid JSON."""
    e = _plugin()
    rec = QH.record_for(7, QH.run(rate_a=1.0, rate_b=3.0))
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 7
    json.loads(rec["xor"])


def _main() -> int:
    tests = [test_two_folded_pairs_are_assured, test_identity_is_exact_at_any_value,
             test_acceptance_is_not_a_capture_range, test_chaos_fold_fixed_being_moving,
             test_under_observed_is_refused, test_record_matches_plugin_schema]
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
