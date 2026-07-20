#!/usr/bin/env python3
"""Tests for the Quad Slip engine (daemon/quad_slip.py) and the oxexp-quad-slip record shape.

Four independent figure-2 slips in 3D — the double-slip x-pair (Slip 1/2) plus a z-pair (Slip 3/4 =
Slip 1/2 rotated 90° about the y-axis).  These pin the 3D placements, the congruence of the two gaps
(x-gap == z-gap → the y-differential is 0), and the record/schema match.

Run from the project root:  python ooi_network/tests/test_quad_slip.py
"""

import importlib.util
import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import quad_slip as Q  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-quad-slip" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_quad_slip_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.QuadSlipExperiment()


def test_3d_placements():
    """The four origins + bus-ends match the (x,y,z) coordinates Steven gave."""
    r = Q.run()
    s = r["slips"]
    assert r["centre"] == [12.5, 0.0, 0.0], r["centre"]
    assert s["slip1"]["dyadic_abs"] == [[0.0, 0.0, 0.0], [11.5, 0.5, 0.0]], s["slip1"]["dyadic_abs"]
    assert s["slip2"]["dyadic_abs"] == [[25.0, 0.0, 0.0], [13.5, 0.5, 0.0]], s["slip2"]["dyadic_abs"]
    assert s["slip3"]["dyadic_abs"] == [[12.5, 0.0, 12.5], [12.5, 0.5, 1.0]], s["slip3"]["dyadic_abs"]
    assert s["slip4"]["dyadic_abs"] == [[12.5, 0.0, -12.5], [12.5, 0.5, -1.0]], s["slip4"]["dyadic_abs"]


def test_four_congruent_pairs():
    """All four slips catch the same; the x-gap and z-gap are congruent → the y-differential is 0."""
    r = Q.run(mask=(2, 0, 3, 1), laps=21)
    ce = r["catches_each"]
    assert ce["slip1"] == ce["slip2"] == ce["slip3"] == ce["slip4"] == 4, ce
    for p in r["gap_points"]:
        assert abs(p["x_gap"] - p["z_gap"]) < 1e-9, p          # the y-projection of differentiality = 0
    assert r["x_gap_min"] == r["z_gap_min"] and r["x_gap_max"] == r["z_gap_max"], r


def test_x_gap_reproduces_double_slip():
    """Slip 1/2 are the double-slip pair: the x-gap lands in the (2,0,3,1) band 19.35–20.49."""
    r = Q.run(mask=(2, 0, 3, 1), laps=21)
    assert 19.0 < float(r["x_gap_min"]) < 20.0, r["x_gap_min"]
    assert 20.0 < float(r["x_gap_max"]) < 21.0, r["x_gap_max"]


def test_x_sep_placement_diff():
    """x_sep sets the Slip 1<->Slip 2 distance: the cross re-centres at x_sep/2, Slip 2 sits at x_sep,
    the z-pair re-centres at x_sep/2, and the y-projection becomes the CONSTANT placement offset
    x_sep − 25 at every catch — while the z-gap is left untouched (the x-pair moved, not the z-pair)."""
    base = Q.run(mask=(2, 0, 3, 1), laps=21)
    r = Q.run(mask=(2, 0, 3, 1), laps=21, x_sep=30)
    assert r["x_sep"] == 30.0 and r["centre"] == [15.0, 0.0, 0.0], r["centre"]
    s = r["slips"]
    assert s["slip2"]["dyadic_abs"][0] == [30.0, 0.0, 0.0], s["slip2"]["dyadic_abs"]    # Slip 2 origin at x_sep
    assert s["slip3"]["dyadic_abs"][0] == [15.0, 0.0, 12.5], s["slip3"]["dyadic_abs"]   # z-pair re-centred at x_sep/2
    assert s["slip4"]["dyadic_abs"][0] == [15.0, 0.0, -12.5], s["slip4"]["dyadic_abs"]
    for p, b in zip(r["gap_points"], base["gap_points"]):
        assert abs(p["diff"] - 5.0) < 1e-9, p                  # constant y-projection offset = x_sep − 25
        assert abs(p["z_gap"] - b["z_gap"]) < 1e-9, (p, b)     # the z-gap is untouched (only the x-pair moved)
    assert r["diff_abs_max"] == 5.0, r["diff_abs_max"]


def test_z_sep_placement_diff():
    """z_sep sets the Slip 3<->Slip 4 separation (origins at ±z_sep/2, centre unmoved — z is symmetric).
    With x_sep at the baseline 25, z_sep=30 makes the y-projection the constant offset x_sep − z_sep = −5;
    the x-gap is left untouched (only the z-pair moved)."""
    base = Q.run(mask=(2, 0, 3, 1), laps=21)
    r = Q.run(mask=(2, 0, 3, 1), laps=21, z_sep=30)
    assert r["z_sep"] == 30.0 and r["centre"] == [12.5, 0.0, 0.0], r["centre"]   # centre unmoved
    s = r["slips"]
    assert s["slip3"]["dyadic_abs"][0] == [12.5, 0.0, 15.0], s["slip3"]["dyadic_abs"]    # +z_sep/2
    assert s["slip4"]["dyadic_abs"][0] == [12.5, 0.0, -15.0], s["slip4"]["dyadic_abs"]   # -z_sep/2
    for p, b in zip(r["gap_points"], base["gap_points"]):
        assert abs(p["diff"] - (-5.0)) < 1e-9, p               # constant offset x_sep − z_sep = 25 − 30
        assert abs(p["x_gap"] - b["x_gap"]) < 1e-9, (p, b)     # the x-gap is untouched (only the z-pair moved)
    assert r["diff_abs_max"] == 5.0, r["diff_abs_max"]


def test_mask_record_precision():
    """The recorded mask is compact: integers drop the .0, decimals keep up to 4 dp (Steven's
    higher-precision request) — so a decimal mask isn't truncated in the dataset table."""
    assert Q.record_for(1, Q.run(laps=2, mask=(2, 0, 3, 1)))["mask"] == "2,0,3,1"
    assert Q.record_for(2, Q.run(laps=2, mask=(2.5111, 0, 3, 1)))["mask"] == "2.5111,0,3,1"


def test_sweep_winding_no_lock():
    """The z-detune sweep maps the winding ratio z/x. The pairs are INDEPENDENT (no coupling), so the
    ratio descends WITHOUT a wide mode-locked plateau: x-catches stay constant, z/x falls below 1, the
    ratio genuinely slides (many distinct values), and the widest equal-ratio plateau is a small
    fraction of the swept range — the null (no devil's staircase, no φ-privilege) result, in the data."""
    s = Q.sweep(detune_start=0.0, detune_end=1.2, steps=60, mask=(2, 0, 8, 1), laps=200)
    assert len(s["points"]) == 60
    assert len(set(p["x_catches"] for p in s["points"])) == 1            # x-pair undetuned → constant
    assert s["ratio_first"] == 1.0 and s["ratio_last"] < 1.0, (s["ratio_first"], s["ratio_last"])
    assert s["distinct_ratios"] >= 5, s["distinct_ratios"]               # the ratio slides, not locks
    span = s["detune_end"] - s["detune_start"]
    assert s["widest_rung"]["width"] < 0.30 * span, s["widest_rung"]     # no wide lock


def test_baseline_frame():
    """The instrument baseline (quad_slip.BASELINE) is the sub-spacetime calibration: its pre-spacetime
    frame is an a-priori origin + 5 pre-spacetime zeros (6 zero-nodes on y=0), then the onto-epistemic
    bit resolves with ~10 segments per epoch. The high-precision z_detune survives into the record."""
    B = Q.BASELINE
    r = Q.run(mask=B["mask"], yellow=B["yellow"], laps=1024,
              x_sep=B["x_sep"], z_sep=B["z_sep"], z_detune=B["z_detune"])
    f = r["frame"]
    assert f["a_priori_lap"] == 1, f
    assert f["zero_nodes"] == 6 and f["pre_spacetime_zeros"] == 5, f    # 1 a-priori + 5 pre-spacetime zeros
    assert f["segments_first_epoch"] == 10, f                          # ~10 segments / epoch (the bit)
    assert f["bit_onset_lap"] is not None and f["bit_onset_lap"] > 6, f
    assert r["z_detune"] == 1.1e-7, r["z_detune"]                      # detune precision preserved in output
    assert Q.record_for(1, r)["z_detune"] == "1.1e-07", Q.record_for(1, r)["z_detune"]   # and in the record


def test_pi_readout_dp():
    """Pi := readout_dp is the precision/time at which the y-projection resolves to discrete — it sets
    the pre-spacetime depth. dp=4 is the baseline (6 nodes); finer dp ingresses the bit sooner (fewer
    zero-nodes, earlier onset), coarser dp deepens the pre-spacetime. The record carries readout_dp."""
    B = Q.BASELINE
    def frame(dp):
        r = Q.run(mask=B["mask"], yellow=B["yellow"], laps=4096, x_sep=B["x_sep"], z_sep=B["z_sep"],
                  z_detune=B["z_detune"], readout_dp=dp)
        return r["frame"]["zero_nodes"], r["frame"]["bit_onset_lap"], r["readout_dp"]
    d3, d4, d5 = frame(3), frame(4), frame(5)
    assert d4[0] == 6, d4                               # dp=4 → the 6-node baseline ground
    assert d3[0] > d4[0] > d5[0], (d3, d4, d5)          # coarser deepens, finer collapses the pre-spacetime
    assert d3[1] > d4[1] > d5[1], (d3, d4, d5)          # finer dp → earlier bit onset
    assert d4[2] == 4, d4                               # readout_dp echoed in the output
    assert Q.record_for(1, Q.run(mask=B["mask"], laps=64, readout_dp=5))["readout_dp"] == 5


def test_baseline_pinned():
    """quad_slip.baseline() is the PINNED canonical reference — parameter-free, reproducible, at the
    pinned laps (1024), giving the 6-node ground. The same call always yields the identical row."""
    a, b = Q.baseline(), Q.baseline()
    assert a["laps"] == Q.BASELINE["laps"] == 1024, a["laps"]
    assert a["frame"]["zero_nodes"] == 6 and a["diff_abs_max"] == 0.0004, (a["frame"], a["diff_abs_max"])
    assert a["catches_each"] == b["catches_each"] and a["x_gap_min"] == b["x_gap_min"], "not reproducible"


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-quad-slip schema; gap_points is valid JSON."""
    e = _plugin()
    rec = Q.record_for(5, Q.run())
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 5
    json.loads(rec["gap_points"])


def _main() -> int:
    tests = [test_3d_placements, test_four_congruent_pairs, test_x_gap_reproduces_double_slip,
             test_x_sep_placement_diff, test_z_sep_placement_diff, test_mask_record_precision,
             test_sweep_winding_no_lock, test_baseline_frame, test_pi_readout_dp,
             test_baseline_pinned, test_record_matches_plugin_schema]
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
