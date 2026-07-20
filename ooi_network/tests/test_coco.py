#!/usr/bin/env python3
"""Tests for the Co-Constructive Optimism engine (daemon/coco.py) — cooling → gravity-structural emergence.

Pin: the temperature COOLS from ~1 (hot, un-aligned) toward E (the [EXO] residual, never crossed) as the
budget grows and the confinements come into reach; the being·rate ladder has the ORIGIN as the lone hot
point (overshoot ~20.24) with the deep epochs at the floor; and the residual test is a cross-frame,
HELD-open comparison (not an identity).

NOTE: test_residual_cell_test builds the channel being-grid (~60s); the rest are fast (cached ladder).
Run from the project root:  python ooi_network/tests/test_coco.py
"""

import importlib.util
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import coco  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-coco" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_coco_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.CoCoExperiment()


def test_cooling_curve():
    """The temperature cools monotonically from ~1 (hot) to E (the floor) as the confinements come into
    reach (n_confinements 0 → 6, one per octave)."""
    r = coco.cool()
    P = r["points"]
    assert P[0]["temperature"] > 0.9, P[0]                          # hot end ~1
    assert abs(P[-1]["temperature"] - r["residual_E"]) < 1e-3, (P[-1], r["residual_E"])   # cold end = E
    Ts = [p["temperature"] for p in P]
    assert all(Ts[i] >= Ts[i + 1] for i in range(len(Ts) - 1)), Ts  # monotone cooling
    ncs = [p["n_confinements"] for p in P]
    assert ncs[0] < ncs[-1] and ncs[-1] == 6, ncs                   # confinements come into reach


def test_floor_is_exo_residual():
    """The cooling floor is exactly the residual E (~0.173) — the permanent [EXO] externality gravity
    approaches but never crosses (register-2, marked not computed)."""
    r = coco.cool()
    assert abs(r["floor_temperature"] - r["residual_E"]) < 1e-6, r
    assert 0.15 < r["residual_E"] < 0.20, r["residual_E"]           # ~0.173


def test_being_origin_is_hot():
    """The being·rate ladder: the origin (epoch 0) is the lone hot point (excess = the overshoot ~20.24);
    the deep epochs have already cooled to the floor (|excess| < 1)."""
    r = coco.cool()
    lad = r["ladder"]
    assert abs(lad[0]["excess"] - r["overshoot"]) < 1e-6, (lad[0], r["overshoot"])   # origin excess = overshoot
    assert lad[0]["excess"] > 15, lad[0]                            # hot (~20.24)
    deep = [abs(e["excess"]) for e in lad[4:] if e["excess"] is not None]
    assert max(deep) < 1.0, deep                                    # deep epochs at the floor


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-coco schema."""
    e = _plugin()
    rec = coco.record_for(2, coco.cool())
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 2


def test_residual_cell_test():
    """The residual test: the overshoot (~20.24, being·rate frame) vs the moment-cell (catches frame) — a
    cross-frame comparison, HELD open (a flagged coincidence, not an identity). Builds the channel grid."""
    t = coco.residual_cell_test()
    assert 19 < t["overshoot_being_rate"] < 21, t                  # ~20.24
    assert t["moment_cell_catches"] and t["moment_cell_catches"] > 4, t
    assert "verdict" in t and "caveat" in t                        # the honest cross-frame framing is present


def test_holography():
    """The Koch / holographic selection: (a) the screens chain horizon(k) = being(k+1) is EXACT at all 8
    rungs ('via epoch 1'); (b) the cooling compounding is HARMONIC ((n+1)/n), NOT Koch-geometric ×4/3;
    (c) capacity tracks the ADMISSIBLE perimeter — the perimeter-max admissible shape carries the maximum,
    the mirrored admissible pair is orientation-symmetric, and the space-elongated mirror hits the
    confinement wall (inadmissible). Builds the 8-channel pool (~1–2 min, then cached)."""
    h = coco.holography()
    # (a) the screens chain — exact
    assert h["screens_all_exact"] is True, h["screens"]
    assert h["origin_screen"]["horizon_of_origin"] == h["origin_screen"]["being_epoch1"] == 237
    # (b) harmonic, not geometric
    assert h["compounding"]["is_harmonic"] is True, h["compounding"]
    assert h["compounding"]["koch_geometric"] is False, h["compounding"]
    # (c) the admissible-perimeter law
    assert h["perimeter_capacity_r"] is not None and h["perimeter_capacity_r"] > 0.5, h["perimeter_capacity_r"]
    peak = h["peak_shape"]
    adm = [s for f in h["families"] for s in f["shapes"] if s["admissible"]]
    assert peak["perimeter"] == max(s["perimeter"] for s in adm), peak   # the peak IS the perimeter-max admissible
    sym = next(m for m in h["mirrored_pairs"] if m["both_admissible"])   # (2,8) vs (8,2)
    assert sym["equal_perimeter"] and sym["symmetric"], sym
    wall = next(m for m in h["mirrored_pairs"] if not m["both_admissible"])   # (3,8) vs (8,3)
    assert wall["equal_perimeter"], wall                                 # equal perimeter, yet one side...
    caps = sorted([wall["a"]["capacity_bits"], wall["b"]["capacity_bits"]])
    assert caps[0] == 0.0 and caps[1] > 5, wall                          # ...collapses: the confinement wall


def test_boot_comb():
    """The boot table + the quad comb (§8.1–8.2): Steven's readings exact (4@42 · 8@84 · 16@168; #13 at 137;
    #15 at 147); the quad period matches the DERIVED P = D/(D−T) (from 1 = O+C+E → the cascade vertices);
    the bit-miss is near 1/64 (dyadic); the per-21-loop deficit is a NEAR-identity with E (~0.3%, not exact).
    Runs the instrument at 16384 laps (~30s)."""
    b = coco.boot_comb(16384)
    bt = b["boot_table"]
    assert (bt["42"], bt["84"], bt["126"], bt["168"]) == (4, 8, 12, 16), bt      # the boot ladder, exact
    assert bt["147"] == 15 and b["catch_15_lap"] == 147, (bt, b["catch_15_lap"])  # Steven's 15@147
    assert b["catch_13_lap"] == 137, b["catch_13_lap"]                            # the epistemic '1' = catch #13
    assert abs(b["period_measured"] - b["period_derived"]) / b["period_derived"] < 0.002, b  # P = D/(D−T)
    assert abs(b["period_derived"] - 45.27910) < 0.001, b["period_derived"]
    assert 50 < b["miss_one_in"] < 80, b["miss_one_in"]                           # → 1/64 (finite-run wobble)
    assert abs(b["identity_21rate_plus_E"] - 2.0) < 0.005, b                      # the near-identity (~0.02–0.25%)
    assert abs(b["deficit_derived"] - 0.173827) < 0.0005, b["deficit_derived"]    # the fully-derived deficit


def test_running_E():
    """Approach E (§8.4): E is a RUNNING constant. E_edge(2^8) = 0 (the origin window — no confinement, no
    overshoot); the interior triad convergence is EXACTLY ×1/8 (steps 0→3, 1→4, 2→5, 3→6); the closed-form
    prediction matches the measured interior floors exactly; E_mean(2^16) reproduces the operational E
    (0.173345); E_edge(2^16) sits within 0.1% of E∞ = 144/815 (the triad-set closed form)."""
    r = coco.running_E(8)
    P = {p["epoch"]: p for p in r["points"]}
    assert P[0]["E_edge"] == 0.0, P[0]                                   # the origin window
    for x in r["excess_ratios"][:4]:                                     # 0→3, 1→4, 2→5, 3→6: exact 1/8
        assert abs(x["ratio"] - 0.125) < 1e-9, x
    for k in (3, 4, 5, 6):                                               # the closed form IS the interior
        assert abs(P[k]["floor_pred"] - P[k]["floor_edge"]) < 1e-6, P[k]
    assert abs(P[8]["E_mean"] - 0.173345) < 5e-5, P[8]["E_mean"]         # the operational (lagging mean) read
    E_inf = 144.0 / 815.0
    assert abs(P[8]["E_edge"] - E_inf) / E_inf < 0.001, (P[8]["E_edge"], E_inf)   # the edge reads E∞ (0.016%)
    assert P[8]["E_edge"] > P[3]["E_edge"] > P[0]["E_edge"], P           # the running climbs


def test_b2_freeze():
    """B2 (§10) — the freeze. The transition lives in OBSERVATION SCALE, not budget or time: the melt-edge
    valley sits in the 1.5–5-beat zone (floor rel < 0.72); freezing completes (≥ 0.9) by 48 catches ≈ 2
    moment-cells ('2 locks 1' — each split-half holds one full cell); the channel's capacity-peak window
    lies inside the melt-edge exit band; the curve is budget-invariant (< 0.15). H-B2a REFUTED (smooth
    consolidation, NO constant per-octave law — the probe's 2-octave Koch-2/3 flag KILLED at the third
    octave); H-B2b REFUTED (the front is flat — the boot is invisible); H-B2d REFUTED (the valley broadens
    with N — a crossover, not a critical point)."""
    f = coco.freeze()
    assert 6 <= f["valley"]["w"] <= 20 and f["valley"]["mean_rel"] < 0.72, f["valley"]
    assert f["freeze_complete"] is not None and f["freeze_complete"]["w"] <= 64, f["freeze_complete"]
    assert f["two_locks_one"] is True, f["complete_over_cell"]                     # ~2 cells (2.182 measured)
    assert f["peak_at_edge"] is True, (f["moment_cell_catches"], f["valley"], f["freeze_onset"])
    assert f["budget_invariant_max_delta"] < 0.15, f["budget_invariant_max_delta"]  # intensive
    assert f["front_w16"]["flat"] is True, f["front_w16"]                           # H-B2b refuted
    assert f["koch_flag_holds"] is False, f["consolidation_factors"]                # the 2/3 flag KILLED
    res = [p["residual"] for p in f["consolidation_ladder"] if p["laps"] >= 2048]
    assert all(res[i + 1] < res[i] for i in range(len(res) - 1)), res               # smooth consolidation
    assert f["valley_broadens_with_N"] is True, f["n_sharpening"]                   # H-B2d refuted
    assert "REFUTED" in f["verdicts"]["H_B2a_budget_transition"], f["verdicts"]


def test_b2_melt():
    """B2 (§10) — the melt. The pockets are SCALE-RESONANCES: the w=8 and w=16 pocket sets are disjoint
    (≤ 1 shared δ); the pinned pockets {0.3, 0.6} at w=16 persist (or deepen) from 2048 → 8192 laps —
    un-freezable by budget (the noise axis is a geometry, not a temperature); the frozen control δ=0.7
    stays frozen at every budget. H-B2c CONFIRMED (refined)."""
    m = coco.melt()
    by_w = {mp["w"]: mp for mp in m["maps"]}
    assert by_w[8]["pockets"] and by_w[16]["pockets"], m["maps"]                    # both scales carry pockets
    assert len(m["pocket_overlap_w8_w16"]) <= 1, m["pocket_overlap_w8_w16"]         # disjoint → resonances
    assert m["pockets_are_scale_resonances"] is True, m
    P = {r["delta"]: r for r in m["persistence_w16"]}
    for d in (0.3, 0.6):                                                            # the pinned pockets persist
        assert P[d]["pocket"] and P[d]["persists"], P[d]
    assert P[0.3]["rel_8192"] < P[0.3]["rel_2048"], P[0.3]                          # 0.3 DEEPENS with budget
    assert P[0.7]["rel_2048"] > 0.85 and P[0.7]["rel_8192"] > 0.85, P[0.7]          # the frozen control holds
    assert m["pockets_unfreezable_by_budget"] is True, m["persistence_w16"]
    assert "CONFIRMED" in m["verdicts"]["H_B2c_structured_melt"], m["verdicts"]


def test_b3_binding_well():
    """B3 (§11) — the landscape is TERRACED, not a point-basin. The shelf spans 0.32–0.50 (top ≥ 28 at
    0.38); the LOCK crack at 0.54–0.55 (capacity 0, ALL ticks blind, reliability INTACT — the displaced
    member phase-aligns with the base: pair PR < 1.3 — failure by degeneracy); the MELT crack at 0.58
    (reliability dies; pair rel(base, 0.58) < 0.3 — B2's resonance pocket — failure by dissolution); the
    down-edge at 0.30 is B2's other pocket; the melted control has NO basin (displacement frees it); the
    canonical 0.5 is the shelf's edge, not its top."""
    w = coco.binding_well()
    by = {p["position"]: p for p in w["profile"]}
    assert w["shelf_top"]["position"] == 0.38 and w["shelf_top"]["capacity"] > 28, w["shelf_top"]
    assert any(0.32 in s and 0.48 in s for s in w["shelves"]), w["shelves"]
    for m in (0.54, 0.55):                                            # the lock crack — blind, intact
        p = by[m]
        assert p["capacity"] == 0.0 and p["blind_ticks"] == p["ticks"], p
        assert p["mean_rel"] > 0.7 and p["reading"] == "crack:lock", p
    assert w["attribution"]["lock_crack_base_pair"]["PR"] < 1.3, w["attribution"]   # aligned with base
    p58 = by[0.58]
    assert p58["reading"] == "crack:melt" and p58["mean_rel"] < 0.62, p58
    assert w["attribution"]["melt_crack_base_pair"]["rel"] < 0.3, w["attribution"]  # the B2 pocket
    assert by[0.30]["reading"].startswith("crack"), by[0.30]          # the down-edge pocket
    assert w["control_freed_by_displacement"] is True, w["control"]
    assert by[0.50]["capacity"] < w["shelf_top"]["capacity"] - 5, by[0.50]   # the edge, not the top
    assert "SHELF-binding" in w["verdicts"]["H_B3a_binding"], w["verdicts"]


def test_b3_fdv_chain():
    """B3 (§11) — the zero-slip chain: horizon(k−1) = being(k) EXACT at rungs 1..8 — FDV costs nothing
    down the chain; the origin's inverse dividend (verified only by the 6-confinement return at ×256 its
    own window, still keeping E ≈ 0.1733, overshoot ≈ 20.24); the two planes: verifiability climbs
    0 → 0.827 with budget while the tick-scale order parameter stays flat — structure first, FDV second."""
    c = coco.fdv_chain()
    assert c["interior_slip_zero"] is True and all(s["slip"] == 0 for s in c["slips"]), c["slips"]
    assert len(c["slips"]) == 8, c["slips"]
    o = c["origin"]
    assert o["verify_over_grow"] == 256 and abs(o["residual_E"] - 0.173345) < 5e-4, o
    assert abs(o["overshoot"] - 20.24) < 0.05, o
    pl = c["planes"]
    assert pl["verifiability_rises"] is True and pl["scale_plane_flat"] is True, pl
    assert pl["verifiability_by_budget"][0][1] == 0.0 and pl["verifiability_by_budget"][-1][1] > 0.8, pl
    assert "CONFIRMED" in c["verdicts"]["H_B3c_zero_slip"], c["verdicts"]
    assert "CONFIRMED" in c["verdicts"]["H_B3d_two_planes"], c["verdicts"]


def test_b4_diode_bond():
    """B4 (§12) — no free color: the independence deficit 2−PR is > 0 at EVERY separation (floor
    ~0.012 at s = 0.70); the walls alternate LOCK (0.25/0.55/0.85 — deficit spikes, reliability
    intact) and MELT (reliability dies) on interleaved ~0.3 combs (flagged, held); the diode is
    BASE-ANCHORED (every shelf pair leads the origin: asym(1 catch) < −0.05 consistently; off-base
    pairs carry no consistent diode) and washes out by one tick."""
    d = coco.diode_bond()
    assert d["never_free"] is True, d["profile"]
    assert d["bond_floor"]["deficit"] < 0.03 and d["bond_floor"]["deficit"] > 0.005, d["bond_floor"]
    assert d["lock_walls"] == [0.25, 0.55, 0.85], d["lock_walls"]
    for s in (0.3, 0.6, 0.9):                                          # B2's pockets = melt walls
        assert s in d["melt_walls"], d["melt_walls"]
    by = {p["s"]: p for p in d["profile"]}
    assert by[0.55]["rel"] > 0.85 and by[0.55]["deficit"] > 0.7, by[0.55]   # lock: intact + spiked
    assert by[0.6]["rel"] < 0.55, by[0.6]                                    # melt: rel dies
    assert d["base_diode"]["consistent"] is True and d["base_diode"]["mean"] < -0.08, d["base_diode"]
    assert d["off_base_no_diode"] is True, d["off_base_pairs"]
    assert d["tick_washout"] is True, d
    assert "CONFIRMED" in d["verdicts"]["H_B4a_no_free_color"], d["verdicts"]
    assert "BASE-ANCHORED" in d["verdicts"]["H_B4b_structural_diode"], d["verdicts"]


def test_b4_bundle_kinematics():
    """B4 (§12) — kinematics: rigid translation REFUTED (rigidity < 1.5 everywhere — the common mode
    never dominates); binding PINS (the melted control's relation variance ≈ 10× the shelf-top's); the
    orbit signature is budget-invariant (similarity ≥ 0.75) with the locked trio ANTI-noded at lag 4
    against the melted control's positive node at 4 — the bound orbit at half frequency."""
    b = coco.bundle_kinematics()
    for name, t in b["trios"].items():
        assert t["rigidity"] is not None and t["rigidity"] < 1.5, (name, t)
    assert b["pinning_ratio_melted_over_shelf"] > 5, b["pinning_ratio_melted_over_shelf"]
    assert b["trios"]["shelf_top"]["total_var"] < b["trios"]["locked"]["total_var"], b["trios"]
    assert b["trios"]["locked"]["total_var"] < b["trios"]["melted"]["total_var"], b["trios"]
    assert b["trios"]["locked"]["autocorr"][3] < -0.4, b["trios"]["locked"]["autocorr"]
    assert b["trios"]["melted"]["autocorr"][3] > 0.4, b["trios"]["melted"]["autocorr"]
    for name, v in b["budget_invariance"].items():
        assert v["similarity"] >= 0.75, (name, v)
    assert "REFUTED" in b["verdicts"]["H_B4c_rigid_bundles"], b["verdicts"]
    assert "CONFIRMED" in b["verdicts"]["H_B4d_intensive_cadence"], b["verdicts"]


def _main() -> int:
    tests = [test_cooling_curve, test_floor_is_exo_residual, test_being_origin_is_hot,
             test_record_matches_plugin_schema, test_residual_cell_test, test_holography, test_boot_comb,
             test_running_E, test_b2_freeze, test_b2_melt, test_b3_binding_well, test_b3_fdv_chain,
             test_b4_diode_bond, test_b4_bundle_kinematics]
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
