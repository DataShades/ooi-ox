#!/usr/bin/env python3
"""Tests for the Hinge engine (daemon/hinge.py) and the oxexp-hinge record shape.

Two actors on the shared baseline 'is', a relational time-rate difference; the effectual horizon
(residual <= one Pi-quantum). These pin the null case (identical actors effectual forever) and the
two scaling laws (horizon ~ 1/difference and ~ 10x per +1 dp of Pi), plus the record/schema match.

Run from the project root:  python ooi_network/tests/test_hinge.py
"""

import importlib.util
import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import hinge as H  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-hinge" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_hinge_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.HingeExperiment()


def test_identical_actors_effectual_forever():
    """rate_eps = 0 → the two actors share the same 'is' → effectual at every catch, residual 0, no
    horizon (a pure offset is absorbed; the address is frame-independent)."""
    r = H.run(rate_eps=0.0, laps=4096)
    assert r["effectual_horizon"] is None, r["effectual_horizon"]
    assert r["n_effectual"] == r["n_catches"] and r["effectual_frac"] == 1.0, r
    assert r["residual_max"] == 0.0, r["residual_max"]


def test_effectual_horizon_scales_with_difference():
    """The effectual horizon shrinks ~1/rate_eps: doubling the relational difference ~halves it."""
    h1 = H.run(rate_eps=0.1, laps=8192)["effectual_horizon"]
    h2 = H.run(rate_eps=0.2, laps=8192)["effectual_horizon"]
    assert h1 and h2 and h2 < h1, (h1, h2)
    assert 1.6 < (h1 / h2) < 2.5, (h1, h2)           # ~2x


def test_effectual_horizon_scales_with_pi():
    """Finer Pi (a smaller quantum) shrinks the horizon ~10x per +1 dp."""
    h4 = H.run(rate_eps=0.1, readout_dp=4, laps=8192)["effectual_horizon"]
    h5 = H.run(rate_eps=0.1, readout_dp=5, laps=8192)["effectual_horizon"]
    assert h4 and h5 and h5 < h4, (h4, h5)
    assert 6 < (h4 / h5) < 14, (h4, h5)              # ~10x


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-hinge schema; points is valid JSON."""
    e = _plugin()
    rec = H.record_for(3, H.run(rate_eps=0.1, laps=4096))
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 3
    json.loads(rec["points"])


def test_space_offset_absorbed():
    """Phase B — a SPACE difference (space_offset) is a pure constant the known transform absorbs: the
    effectual residual and the horizon are INDEPENDENT of space_offset (only raw_residual carries it).
    Space alone (rate_eps 0) is effectual forever."""
    base = H.run(rate_eps=0.1, space_offset=0.0, laps=4096)
    off = H.run(rate_eps=0.1, space_offset=0.5, laps=4096)
    assert off["effectual_horizon"] == base["effectual_horizon"], (off, base)   # horizon space-independent
    assert off["residual_max"] == base["residual_max"]                          # effectual residual unchanged
    assert off["raw_residual_max"] > base["raw_residual_max"]                    # raw carries the constant
    s = H.run(rate_eps=0.0, space_offset=0.5, laps=4096)                         # space alone
    assert s["effectual_horizon"] is None and s["effectual_frac"] == 1.0, s      # effectual forever
    assert abs(s["raw_residual_max"] - 0.5) < 1e-6, s["raw_residual_max"]


def test_laps_sweep_octave_staircase():
    """The laps octave sweep: at rate_eps 1.0 / Pi 1 the residual first resolves (0.0001) at 2^8 and
    crosses the Pi-quantum (the effectual horizon) at 2^18; it ~doubles each octave (residual ∝ laps)."""
    s = H.laps_sweep(rate_eps=1.0, readout_dp=1, n_min=1, n_max=19)
    assert s["emergence_octave"] == 8, s["emergence_octave"]
    assert s["horizon_octave"] == 18, s["horizon_octave"]
    by_n = {p["n"]: p for p in s["points"]}
    assert by_n[7]["residual_max"] == 0.0 and by_n[8]["residual_max"] == 0.0001, (by_n[7], by_n[8])
    assert abs(by_n[12]["residual_max"] / by_n[11]["residual_max"] - 2.0) < 0.15, (by_n[11], by_n[12])


def _main() -> int:
    tests = [test_identical_actors_effectual_forever, test_effectual_horizon_scales_with_difference,
             test_effectual_horizon_scales_with_pi, test_space_offset_absorbed,
             test_laps_sweep_octave_staircase, test_record_matches_plugin_schema]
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
