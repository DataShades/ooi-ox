#!/usr/bin/env python3
"""Tests for the XOR Mirror engine (daemon/xor_mirror.py) — the origin '1' resolved by confinements.

Pin: the origin overshoots the dyadic floor by ~17.3% (the residual E); each epoch's '1 back' (horizon-lock)
is exactly 1.0; the confinements' '2 forward − 1 back' net → 1 (the unit); the reach grows with the laps
budget (interior at 2^10, the full triad-of-triads at 2^16); the residual is MARKED, not resolved (register-2).

Run from the project root:  python ooi_network/tests/test_xor_mirror.py
"""

import importlib.util
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import xor_mirror as XM  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-xor-mirror" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_xor_mirror_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.XorMirrorExperiment()


def test_origin_overshoots_the_floor():
    """The un-confined origin (being×rate 137) overshoots the dyadic floor (~116.7) by ~17.3% — the residual E
    that register-1 does not resolve."""
    o = XM.run(laps=65536)
    assert o["origin_apparent"] == 137.0, o["origin_apparent"]
    assert 116.0 < o["floor"] < 117.5, o["floor"]
    assert abs(o["origin_ratio"] - 1.1733) < 0.005, o["origin_ratio"]
    assert abs(o["residual_E"] - 0.1733) < 0.005, o["residual_E"]


def test_back_lock_is_unity():
    """The '1 back' of every epoch is the horizon-lock — horizon(N-1) == being(N) — so back == 1.0 exactly."""
    o = XM.run(laps=65536)
    for r in o["ladder"]:
        if r["back"] is not None:
            assert r["back"] == 1.0, (r["epoch"], r["back"])


def test_confinement_net_to_unit():
    """The '2 forward − 1 back' net of the back-propagating confinements → 1 (the unit step)."""
    o = XM.run(laps=65536)
    assert o["n_confinements"] == 6, o["n_confinements"]
    assert o["mean_confinement_net"] is not None and abs(o["mean_confinement_net"] - 1.0) < 0.05, o["mean_confinement_net"]


def test_reach_grows_with_laps():
    """At 2^10 only the interior (0,1,2) is reached (0 confinements, register-1 partial); at 2^16 the full
    triad-of-triads is reached (6 confinements, register-1 resolved)."""
    interior = XM.run(laps=1024)
    assert interior["n_epochs_reached"] == 3 and interior["n_confinements"] == 0, interior
    assert interior["resolved_register1"] is False, interior
    full = XM.run(laps=65536)
    assert full["n_epochs_reached"] == 9 and full["n_confinements"] == 6, full
    assert full["resolved_register1"] is True, full


def test_register2_boundary_marked_not_resolved():
    """The residual E is MARKED as the [EXO]/epistemic (register-2) boundary — never driven to 0 by the
    register-1 computation (the origin overshoot persists regardless of the laps budget)."""
    for laps in (1024, 8192, 65536, 262144):
        o = XM.run(laps=laps)
        assert o["residual_E"] > 0.1, (laps, o["residual_E"])       # never resolved by register-1
        assert "register" in o["register2_boundary"].lower(), o["register2_boundary"]
        assert o["true_unit"] == 1.0, o["true_unit"]


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-xor-mirror schema."""
    e = _plugin()
    rec = XM.record_for(4, XM.run(laps=65536))
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 4


def _main() -> int:
    tests = [test_origin_overshoots_the_floor, test_back_lock_is_unity, test_confinement_net_to_unit,
             test_reach_grows_with_laps, test_register2_boundary_marked_not_resolved,
             test_record_matches_plugin_schema]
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
