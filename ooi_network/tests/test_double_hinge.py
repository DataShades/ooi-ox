#!/usr/bin/env python3
"""Tests for the Double Hinge engine (daemon/double_hinge.py) and the oxexp-double-hinge record shape.

Being (the ontological emergence, driven by the difference) crossed with knowing (the horizon, driven by
the observer precision Pi). These pin: being = the ground bit-onset (137) at the unit difference; the
coherent precision = the baseline's own readout_dp (~Pi 4); Pi >= 5 = over-precision (knowing leads); coarse
Pi = knowing lags; the coherent Pi is ~invariant to the difference; and the record/schema match.

Run from the project root:  python ooi_network/tests/test_double_hinge.py
"""

import importlib.util
import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import double_hinge as D  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-double-hinge" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_double_hinge_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.DoubleHingeExperiment()


def test_being_is_the_ground_bit_onset():
    """At the unit difference (rate_eps 1.0), being (the ontological onset) = lap 137 — the baseline's own
    intrinsic bit-onset — because the inter-actor difference then equals the ground's own detune."""
    r = D.run(rate_eps=1.0)
    assert r["being_lap"] == 137, r["being_lap"]


def test_coherent_precision_is_the_ground():
    """The coherent precision (where knowing meets being) is ~Pi 4 — exactly the baseline's own readout_dp.
    The ground reads itself coherently."""
    r = D.run(rate_eps=1.0)
    assert r["coherent_pi"] == 4, (r["coherent_pi"], r["coherent_slip"])


def test_coarse_lags_fine_leads():
    """Coarse Pi (1-3) → knowing LAGS being (positive slip); over-fine Pi (5-7) → knowing LEADS (negative
    slip — over-precision, resolving below the 'is' floor: the Pi=5 knife-edge regime)."""
    by_pi = {p["pi"]: p for p in D.run(rate_eps=1.0)["points"]}
    for pi in (1, 2, 3):
        assert by_pi[pi]["slip_octaves"] > 0 and by_pi[pi]["regime"] == "lags", by_pi[pi]
    for pi in (5, 6, 7):
        assert by_pi[pi]["slip_octaves"] < 0 and by_pi[pi]["regime"] == "leads", by_pi[pi]


def test_coherent_pi_invariant_to_difference():
    """Being and knowing both scale ~1/rate_eps, so the coherent Pi is ~invariant to the difference — the
    mode across a 64x sweep is the ground precision (4)."""
    c = D.cross(rate_min=0.25, rate_max=16.0, n=9)
    assert c["coherent_pi_mode"] == 4, [p["coherent_pi"] for p in c["points"]]


def test_witness_horizon_brackets_the_fold():
    """The coherent Pi is only trustworthy once the fold is BRACKETED (a lagging + a leading Pi observed).
    Below the witness horizon (laps 237 = the Pi=4 horizon) only the leading side is visible → under-observed,
    the reading mislocates into over-precision (Pi 5). At/above it → settled, coherent Pi 4, witness_horizon 237."""
    under = D.run(rate_eps=1.0, laps=236)
    assert under["settled"] is False and under["witness_horizon"] is None, under
    assert under["coherent_pi"] == 5, under["coherent_pi"]        # mislocated into over-precision
    ok = D.run(rate_eps=1.0, laps=237)
    assert ok["settled"] is True and ok["coherent_pi"] == 4, ok
    assert ok["witness_horizon"] == 237, ok["witness_horizon"]


def test_witness_horizon_is_double_being():
    """The catch-step conjecture is refuted; the real law is a RATIO — witness_horizon ≈ 2 × being (the Pi-4
    quantum 1e-4 vs the ground half-bit 5e-5, a 2:1 threshold ratio on one residual ramp). Catch-quantised,
    so the ratio jitters around 2; coherent_pi is 4 at these rates (the mode — it wobbles to 5 at some rates via
    catch-quantisation)."""
    for re in (0.5, 1.0, 2.0):
        r = D.run(rate_eps=re)
        assert r["settled"] and r["coherent_pi"] == 4, r
        ratio = r["witness_horizon"] / r["being_lap"]
        assert 1.4 < ratio < 2.3, (re, r["being_lap"], r["witness_horizon"], ratio)


def test_pi_sweep_pins_the_fold():
    """The fractional-Pi sweep pins the fold (slip = 0, knowing = being) at Pi ≈ 4.23 = -log10(residual at
    being's lap) — a well-resolved crossing, unlike the Pi=5 knife-edge. The slip descends through zero."""
    s = D.pi_sweep(rate_eps=1.0, pi_min=3.0, pi_max=6.0, n=31)
    assert s["being_lap"] == 137, s["being_lap"]
    assert abs(s["fold_pi_analytic"] - 4.23) < 0.05, s["fold_pi_analytic"]
    lo = [p for p in s["points"] if p["pi"] <= 4.1 and p["slip_octaves"] is not None]
    hi = [p for p in s["points"] if p["pi"] >= 4.5 and p["slip_octaves"] is not None]
    assert lo and lo[-1]["slip_octaves"] > 0, lo[-1] if lo else None      # lags below the fold
    assert hi and hi[0]["slip_octaves"] < 0, hi[0] if hi else None        # leads above the fold
    assert any(p["slip_octaves"] == 0.0 for p in s["points"]), "no exact fold (slip 0) point in the grid"


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-double-hinge schema; points is valid JSON."""
    e = _plugin()
    rec = D.record_for(5, D.run(rate_eps=1.0))
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 5
    json.loads(rec["points"])


def _main() -> int:
    tests = [test_being_is_the_ground_bit_onset, test_coherent_precision_is_the_ground,
             test_coarse_lags_fine_leads, test_coherent_pi_invariant_to_difference,
             test_witness_horizon_brackets_the_fold, test_witness_horizon_is_double_being,
             test_pi_sweep_pins_the_fold, test_record_matches_plugin_schema]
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
