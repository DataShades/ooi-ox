#!/usr/bin/env python3
"""Tests for the Being Channel engine (daemon/channel.py) — capacity C = signal - noise.

Pin: C(r) is a BAND (zero at indifference and foam, peaked between); the peak is at the reliable edge
(~0.25 at the 2^10 baseline), with the quarters ordered 0.25 >= 0.5 >= 0.75 (one peak, not a triplet); and
the optimum rate halves as the budget doubles (peak_rate * budget ~ 2^8 -- the observation-window relativity).

NOTE: the first sweep builds + caches the being grid (~60s); the suite runs slow once, then fast.
Run from the project root:  python ooi_network/tests/test_channel.py
"""

import importlib.util
import math
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import channel as CH  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-channel" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_channel_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.BeingChannelExperiment()


def test_capacity_is_a_band():
    """C = 0 at indifference (slow, unsettled) and at foam (fast, being floors to 1); finite and peaked between."""
    s = CH.sweep(1024)
    assert s["points"][0]["C"] == 0.0, s["points"][0]          # slow end: indifference
    assert s["points"][-1]["C"] == 0.0, s["points"][-1]        # fast end: foam
    assert s["peak_C"] > 0, s["peak_C"]
    assert s["indifference_edge"] is not None and s["foam_edge"] is not None, s
    assert s["indifference_edge"] < s["peak_rate"] < s["foam_edge"], s


def test_peak_at_reliable_edge_and_quarter_order():
    """At the 2^10 baseline the peak is ~0.25 (the reliable edge ~274/budget); the dyadic quarters are ordered
    0.25 >= 0.5 >= 0.75 (a single peak, not three)."""
    s = CH.sweep(1024)
    assert 0.2 < s["peak_rate"] < 0.32, s["peak_rate"]         # ~0.25
    q = s["quarters"]
    assert q["0.25"]["pct_of_peak"] >= q["0.5"]["pct_of_peak"] >= q["0.75"]["pct_of_peak"], q
    assert q["0.25"]["pct_of_peak"] >= 99.0, q["0.25"]          # 0.25 is (at) the peak


def test_budget_relativity():
    """The optimum rate halves as the budget doubles: peak_rate * budget ~ 2^8 (the window relativity)."""
    bs = CH.budget_sweep([256, 512, 1024, 2048])
    pts = {p["budget"]: p["peak_rate"] for p in bs["points"]}
    # each doubling of budget ~halves the optimum
    assert pts[512] < pts[256] and pts[1024] < pts[512] and pts[2048] < pts[1024], pts
    for bud, pr in pts.items():
        assert abs(pr * bud - 256) < 40, (bud, pr, pr * bud)    # peak_rate * budget ~ 2^8 = 256


def test_signal_noise_decomposition():
    """C = settled * (fold/FOLD_MAX) * log2(being) — spot-check a settled mid-band point."""
    s = CH.sweep(1024)
    p = next(x for x in s["points"] if x["C"] > 0 and x["settled"])
    expect = math.log2(p["being"]) * (p["fold"] / CH.FOLD_MAX)
    assert abs(p["C"] - expect) < 0.01, (p, expect)


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-channel schema."""
    e = _plugin()
    rec = CH.record_for(3, CH.sweep(1024))
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 3


# ---- phase 2: the co-constructive channel (orthogonality → capacity) ----

def test_co_construct_orthogonal_vs_redundant():
    """Three decorrelated instruments → effective channels near 3 (orthogonal); a congruent trio → near 1
    (redundant). Orthogonality is achievable and it multiplies the joint capacity."""
    ortho = CH.co_construct([1.1e-7, 0.5, 0.9])
    assert ortho["effective_channels"] > 2.5, ortho          # nearly 3 independent
    assert ortho["orthogonality"] > 0.7, ortho
    redun = CH.co_construct([1.1e-7, 2.2e-7, 3.3e-7])
    assert redun["effective_channels"] < 1.3, redun          # congruent → ~1 (redundant)


def test_mirror_is_redundant():
    """A 180° mirror pair (detune, −detune) is anti-correlated (corr −1) → 1 effective channel (co-occupy)."""
    m = CH.co_construct([1.1e-7, -1.1e-7])
    assert m["corr_matrix"][0][1] < -0.9, m
    assert m["effective_channels"] < 1.2, m


def test_orthogonality_attractor():
    """The attractor: as the 2nd instrument's detune grows (the time-rate), correlation → 0 and the effective
    channels → 2. Placement-free — the decorrelation is dynamic."""
    s = CH.orthogonality_sweep(n=12)
    lo = s["points"][0]                                        # tiny detune → correlated
    hi = s["points"][-1]                                       # large detune → orthogonal
    assert abs(lo["corr"]) > 0.8 and lo["effective_channels"] < 1.3, lo
    assert abs(hi["corr"]) < 0.2 and hi["effective_channels"] > 1.8, hi


# ---- phase 2b: the epistemic grid (windowed lattice; time × orthogonality) ----

_ORTHO = [1.1e-7, 0.5, 0.9]


def _autocorr(sig, lag):
    m = sum(sig) / len(sig)
    dev = [v - m for v in sig]
    num = sum(dev[t] * dev[t + lag] for t in range(len(dev) - lag))
    den = sum(v * v for v in dev)
    return (num / den) if den else 0.0


def test_instrument_is_a_clock():
    """The premise: a single instrument stream is a CLOCK (periodic), not free memory — so grid capacity
    must live in the orthogonal RELATIONSHIPS between clocks, not in one clock's alternation."""
    sig = CH._instrument_signal(1.1e-7, laps=CH.GRID_LAPS)
    lag1 = abs(_autocorr(sig, 1))
    peak = max(_autocorr(sig, L) for L in range(2, 9))         # strong periodicity at some short lag
    assert peak > 0.7, peak                                    # a clock (measured: period-4, r≈0.92)
    assert lag1 < 0.4, lag1                                    # not a lag-1 process (period > 1)


def test_grid_capacity_band():
    """Grid capacity is a BAND in the resolution K: it rises to an INTERIOR peak K* (the optimal grid
    resolution — the window relativity of the lattice) then decays as over-resolution turns orthogonality
    into noise. The peak is neither the coarsest nor the finest K."""
    s = CH.grid_resolution_sweep(_ORTHO)
    pts, peak = s["points"], s["peak"]
    assert peak["ticks"] != pts[0]["ticks"] and peak["ticks"] != pts[-1]["ticks"], peak
    assert peak["capacity_bits"] > pts[0]["capacity_bits"], (peak, pts[0])
    assert peak["capacity_bits"] > pts[-1]["capacity_bits"], (peak, pts[-1])


def test_grid_closes_vs_redundant():
    """At the optimal resolution the orthogonal lattice CLOSES (nearly every moment addressable, PR ≈ N,
    few blind moments); a congruent (redundant) trio is ALL blind → capacity 0. The grid needs orthogonal
    clocks, exactly like the co-construction."""
    g = CH.grid(_ORTHO, ticks=8)
    assert g["mean_PR"] > 2.5 and g["n_blind"] <= 2, g          # closes (measured: 1/8 blind, PR ~2.9)
    assert g["capacity_bits"] > 10, g
    gc = CH.grid([1.1e-7, 2.2e-7, 3.3e-7], ticks=8)             # congruent → redundant clocks
    assert gc["capacity_bits"] == 0.0, gc                       # no reliable, unlocked moment carries info
    assert gc["mean_PR"] < 1.3, gc


def test_grid_foam_past_peak():
    """Over-resolving (windows too short to settle a relationship) manufactures BLIND moments — the grid's
    foam. Blind moments rise and capacity falls when K is pushed past the peak."""
    g8 = CH.grid(_ORTHO, ticks=8)
    g16 = CH.grid(_ORTHO, ticks=16)
    assert g16["n_blind"] > g8["n_blind"], (g8["n_blind"], g16["n_blind"])
    assert g16["capacity_bits"] < g8["capacity_bits"], (g8["capacity_bits"], g16["capacity_bits"])


def test_slot_scaling_is_extensive():
    """A's finding: the grid does NOT lock to a fixed slot count — the open slots scale ~linearly with the
    run length (an extensive register, slope ≈ 1), while the MOMENT WIDTH (coherence length) stays intensive
    (~5 clock-beats). Refutes the intensive-epoch-lock; the invariant is the moment width."""
    r = CH.slot_scaling([512, 1024, 2048])
    assert r["slope"] is not None and r["slope"] > 0.7, r["slope"]        # extensive (slope ~1), not flat (~0)
    slots = [p["open_slots"] for p in r["points"]]
    assert slots[-1] > slots[0], slots                                    # more run → more slots (monotone)
    assert r["mean_moment_width"] is not None and 12 <= r["mean_moment_width"] <= 30, r["mean_moment_width"]


def test_confinement_uncertainty():
    """Space × time is confined: resolving more channels (space) demands a bigger coherence window, so the
    moments (time) shrink — window × K ≈ L (conserved, an uncertainty relation). The achieved channels track
    N (the substrate supports the space)."""
    r = CH.confinement([2, 4, 8])
    pts = {p["N"]: p for p in r["points"]}
    assert pts[8]["window"] > pts[2]["window"], (pts[2]["window"], pts[8]["window"])           # space costs window
    assert pts[8]["peak_ticks"] < pts[2]["peak_ticks"], (pts[2]["peak_ticks"], pts[8]["peak_ticks"])  # time shrinks
    assert pts[8]["achieved_channels"] > pts[2]["achieved_channels"] > 1.5, pts                # space realised, ↑
    L = r["signal_len"]
    for p in r["points"]:                                                                       # window × K ≈ L
        assert abs(p["window_x_ticks"] - L) <= 0.2 * L, (p["N"], p["window_x_ticks"], L)


def _main() -> int:
    tests = [test_capacity_is_a_band, test_peak_at_reliable_edge_and_quarter_order, test_budget_relativity,
             test_signal_noise_decomposition, test_record_matches_plugin_schema,
             test_co_construct_orthogonal_vs_redundant, test_mirror_is_redundant, test_orthogonality_attractor,
             test_instrument_is_a_clock, test_grid_capacity_band, test_grid_closes_vs_redundant,
             test_grid_foam_past_peak, test_slot_scaling_is_extensive, test_confinement_uncertainty]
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
