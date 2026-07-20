#!/usr/bin/env python3
"""Tests for the Double Slip engine (daemon/double_slip.py) and the oxexp-double-slip record shape.

Slip 2 = Slip 1 inverted over y (x -> -x), origin translated to origin2 (default (25,0)); each slip
computes its OWN catches (reusing figure2_coincidence.py); the observable is the gap x_B2 - x_B1 at
each catch.  These pin the mirror geometry, the gap relation, the congruence, and the origin2
parameterisation (the slip-differential-relativity hook).

Run from the project root:  python ooi_network/tests/test_double_slip.py
"""

import importlib.util
import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import double_slip as D  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-double-slip" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_double_slip_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.DoubleSlipExperiment()


def test_mirror_geometry():
    """Slip 2 is the y-mirror of Slip 1 translated to (25,0): opens left, midpoint at 12.5."""
    r = D.run()
    assert r["midpoint"] == 12.5, r["midpoint"]
    assert r["slip2"]["dyadic_abs"] == [[25.0, 0.0], [13.5, 0.5]], r["slip2"]["dyadic_abs"]
    assert r["slip2"]["triadic_abs"] == [[25.0, 0.0], [20.0, 2.0], [14.0, 1.0]], r["slip2"]["triadic_abs"]
    assert r["slip1"]["dyadic_abs"] == [[0.0, 0.0], [11.5, 0.5]], r["slip1"]["dyadic_abs"]   # base unchanged


def test_independent_but_congruent_catches():
    """Each slip computes its own catches; mirror congruence makes the counts equal."""
    r = D.run()
    assert r["s1_catches"] == r["s2_catches"] == 12, r
    assert r["n_points"] == r["s1_catches"] + r["s2_catches"], r


def test_gap_is_the_mirror_relation():
    """gap = x_B2 - x_B1 = 25 - 2*x_B1; every point is approaching/receding; balanced under congruence."""
    r = D.run()
    for p in r["gap_points"]:
        assert abs(p["x_b2"] - (25.0 - p["x_b1"])) < 1e-3, p          # B2 = 25 - x_B1
        assert abs(p["gap"] - (25.0 - 2 * p["x_b1"])) < 1e-3, p       # the gap relation
        assert p["direction"] in ("approaching", "receding"), p
    assert r["approaching"] + r["receding"] == r["n_points"], r
    assert r["approaching"] == r["receding"], r                      # mirror -> balanced


def test_origin2_shifts_the_gap():
    """origin2 is a parameter: moving it away shifts the midpoint and the gap (the relativity hook)."""
    r = D.run(origin2=(40, 0))
    assert r["midpoint"] == 20.0, r["midpoint"]
    for p in r["gap_points"]:
        assert abs(p["gap"] - (40.0 - 2 * p["x_b1"])) < 1e-3, p
    assert r["gap_min"] > D.run()["gap_max"], (r["gap_min"],)        # the origin has receded


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-double-slip schema; gap_points is valid JSON."""
    e = _plugin()
    rec = D.record_for(3, D.run())
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 3
    json.loads(rec["gap_points"])


def _main() -> int:
    tests = [test_mirror_geometry, test_independent_but_congruent_catches, test_gap_is_the_mirror_relation,
             test_origin2_shifts_the_gap, test_record_matches_plugin_schema]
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
