#!/usr/bin/env python3
"""Tests for the Slip engine (daemon/slip.py) and the oxexp-slip record shape.

The engine reuses figure2_coincidence.py (its own test pins the generator); these pin the engine
wrapper on the corrected geometry (B = the (11.5, 0.5) bus line) and the record/schema match.

Run from the project root:  python ooi_network/tests/test_slip.py
"""

import importlib.util
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import slip  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-slip" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_slip_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.SlipExperiment()


def test_run_default_geometry():
    """The default run reproduces the corrected figure-2 facts (B = the (11.5, 0.5) bus line)."""
    r = slip.run()
    assert round(r["t_triadic"], 2) == 22.51, r["t_triadic"]
    assert round(r["d_dyadic"], 2) == 23.02, r["d_dyadic"]
    assert r["coincidences"] == 12 and r["first_catch_lap"] == 1, r
    assert len(r["windows"]) == 2 and (r["windows"][0][1] - r["windows"][0][0]) > 2.5, r["windows"]


def test_wider_mask_catches_more():
    """A wider mask catches B's pass-through more often."""
    assert slip.run(mask=(2, 0, 8, 1))["coincidences"] > slip.run(mask=(2, 0, 5, 1))["coincidences"]


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-slip schema; a None first-catch is omitted."""
    e = _plugin()
    rec = slip.record_for(7, slip.run())
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 7


def _main() -> int:
    tests = [test_run_default_geometry, test_wider_mask_catches_more, test_record_matches_plugin_schema]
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
