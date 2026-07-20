#!/usr/bin/env python3
"""Tests for The Difference 1 Makes (daemon/unco.py) — oxexp-unco U-A: the engine + the acceptance.

Pin: H1 — the fabric reproduces the GIVEN table (Steven's `difference of 1.csv`) cell for cell;
the boot literal (the +1 arriving on unchanged faces); the Koch folds ÷3/÷9/÷27 with the No-Fold
handover (E = 1 − O − C exact in the folded register) and the even fold's halvings; the expansion's
counters (onto/beat/axes at harmonic periods 2/3/4 eighths, terminating (25, 21, 19) at 16|17);
coherence at every odd eighth; the drain tail with the ±5/6 handoff; the spring's constants.

Pure arithmetic — exact Fractions; fast.  Run from the project root:
  python ooi_network/tests/test_unco.py
"""

import sys
from fractions import Fraction as Fr
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import unco  # noqa: E402


def test_acceptance_gate():
    """H1 — the fabric reproduces the GIVEN cell for cell (the CSV's own precision)."""
    a = unco.acceptance()
    assert a["passes"] is True, a["failures"]
    assert a["cells_checked"] == 15 * 3 + 3 + 24 * 4 + 1, a["cells_checked"]
    assert a["max_abs_error"] < 5e-9, a["max_abs_error"]


def test_boot_and_cascade():
    """The difference 1 makes, literally: Pre-Big-Bang 0 = (1,1,1) — the FULL zero — and the Big
    Bang 1 = (1,1,1): the faces unchanged, the account's +1 arriving.  The boot literal (GIVEN),
    the rule rows exact to 683, the relaxation at 13."""
    c = unco.cascade()
    assert (c[0]["account"], c[0]["o"], c[0]["c"], c[0]["e"]) == (0, 1, 1, 1), c[0]
    assert (c[1]["account"], c[1]["o"], c[1]["c"], c[1]["e"]) == (1, 1, 1, 1), c[1]
    assert (c[2]["o"], c[2]["c"], c[2]["e"]) == (1, 1, 0), c[2]
    assert (c[3]["o"], c[3]["c"], c[3]["e"]) == (1, 0, 1), c[3]        # local indifference
    assert [r["e"] for r in c[4:13]] == [-1, 3, -5, 11, -21, 43, -85, 171, -341], c[4:13]
    assert c[13]["e"] == 683 and (c[14]["account"], c[14]["e"]) == (0, 0), (c[13], c[14])


def test_folding_and_no_fold():
    """The Koch folds: ÷3 at rows 3/6/9 (÷3, ÷9, ÷27); the NO-FOLD handover — the folded register
    re-balances E = 1 − O − C EXACTLY (709/27) and stays account-1 after the raw register relaxed;
    the even fold ÷6 with the halvings E13 → E13/2 → E13/4."""
    f = unco.folding()
    assert f[4]["divisor"] == 3 and f[4]["mark"] == "Koch Fold 1", f[4]
    assert f[7]["divisor"] == 9 and f[10]["divisor"] == 27, (f[7], f[10])
    nf = f[13]
    assert nf["mark"].startswith("No Fold"), nf
    assert nf["e"] == 1 - nf["o"] - nf["c"] == Fr(709, 27), nf         # the live re-balance, exact
    r13 = f[14]
    assert r13["account"] == 1, r13                                     # the folding stays confined
    assert (r13["o"], r13["e"]) == (Fr(-341, 162), Fr(709, 162)), r13
    assert r13["halvings"] == [Fr(709, 162), Fr(709, 324), Fr(709, 648)], r13["halvings"]


def test_expansion_counters_and_terminal():
    """The clocks: onto every 8 eighths (13→16), the beat every 6 (the ¾ — 13→17), the axes at
    harmonic periods 2/3/4 terminating (25, 21, 19); the terminal row = onto 16 AND beat 17
    (the 16|17 coincidence); coherence at every odd eighth (all four registers exactly equal)."""
    ex = unco.expansion()
    assert len(ex) == 25, len(ex)
    assert [r["onto"] for r in ex if r["onto"]] == [13, 14, 15, 16], "onto"
    assert [r["beat"] for r in ex if r["beat"]] == [13, 14, 15, 16, 17], "beat"
    assert max(r["axis1"] for r in ex if r["axis1"]) == 25
    assert max(r["axis2"] for r in ex if r["axis2"]) == 21
    assert max(r["axis3"] for r in ex if r["axis3"]) == 19
    term = ex[24]
    assert term["terminal"] and term["onto"] == 16 and term["beat"] == 17, term
    assert term["div6"] == Fr(19, 6), term["div6"]
    last_coh = ex[23]
    assert last_coh["coherent"] and last_coh["div6"] == Fr(-13, 54), last_coh   # the orange row
    for r in ex[:24]:
        if r["coherent"]:
            assert r["div6"] == r["x1"] == r["x2"] == r["x3"], r        # full coherence
    # the onto-split: even vs 1·6 at unit rows grows 0, ¼, ½ (onto 13/14/15)
    units = [r for r in ex if r["phase_eighths"] == 0 and not r["terminal"]]
    assert [u["div6"] - u["x1"] for u in units] == [0, Fr(1, 4), Fr(1, 2)], "the onto split"


def test_tail_and_spring():
    """The drain (literal): 2⅙ → 1⅙ → 0 with the 5/6 bounce; the ±5/6 handoff to triade 2; the
    spring's constants exact (E13 = 709/162 and its halvings; the ⅙ drain quantum)."""
    t = unco.tail()
    assert [r["e"] for r in t] == [Fr(13, 6), Fr(7, 6), 0, Fr(5, 6), 0], t
    assert t[2]["t2"][2] == Fr(-5, 6) and t[3]["t2_account"] == Fr(5, 6), (t[2], t[3])
    s = unco.spring()
    assert s["no_fold_balance"]["identity"] is True, s
    assert (s["E13"], s["E13_half"], s["E13_quarter"]) == (Fr(709, 162), Fr(709, 324), Fr(709, 648))
    assert s["drain_quantum"] == Fr(1, 6) and s["handoff"] == Fr(5, 6), s


def test_triade2_local_law():
    """Triade 2 (literal, GIVEN law): local indifference — 1 = (1, 0, 1) because the effect is not
    communicable locally; the single (1,1,1) communication event at row 10."""
    t2 = unco.triade2()
    assert (t2[3]["o"], t2[3]["c"], t2[3]["e"]) == (1, 0, 1), t2[3]
    blips = [r["label"] for r in t2 if (r["o"], r["c"], r["e"]) == (1, 1, 1) and r["account"] == 1]
    assert blips == ["10. Confined"], blips
    holds = [r for r in t2[3:] if (r["o"], r["c"], r["e"]) == (1, 0, 1)]
    assert len(holds) == 11, len(holds)


def test_laws_exact():
    """U-B — the laws H2..H5 as exact Fraction identities: the harmonic axes (periods = divisor/6
    + 1; rates 6:4:3); the fuller coherence law (all four registers equal at EVERY odd eighth; one
    arithmetic progression, start −323/108, step +¼, twelve terms, ending −13/54); the onto-split
    ((u−1)/4 exactly, with triade 2's C-flips at the communication events); the drain law (the
    numerators ×6 = (13, 7, 0, 5, 0); nets −19/6 back to 0; the ±5/6 handoff)."""
    L = unco.laws()
    assert L["H2_harmonic"]["holds"] and L["H2_harmonic"]["counts"] == (12, 8, 6), L["H2_harmonic"]
    assert L["H3_coherence"]["holds"], L["H3_coherence"]
    assert L["H4_onto_split"]["holds"], L["H4_onto_split"]
    assert L["H5_drain"]["holds"] and L["H5_drain"]["numerators_x6"] == [13, 7, 0, 5, 0], L["H5_drain"]
    assert L["all_hold"] is True, L


def test_fabric_public_and_record():
    """The reuse surface: fabric_public() is JSON-safe (floats throughout); record_for validates
    against the oxexp-unco plugin schema."""
    import json
    pub = unco.fabric_public()
    json.dumps(pub)                                            # must not raise
    assert pub["expansion"][24]["div6"] == float(19) / 6, pub["expansion"][24]["div6"]
    import importlib.util
    p = _REPO / "ooi_network" / "experiments" / "oxexp-unco" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_unco_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    e = m.UncoExperiment()
    rec = unco.record_for(2, unco.fabric())
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 2
    assert e.capture_route("exp_x") == "/unco"


def test_cross_engine_confirmed():
    """U-D — H6 read per the RULED form (seal 294e76a; run 2026-07-07): the typed state-resolution
    set against the frozen comb.  All four resolutions hold exactly (sealed assignment 1): R1
    catch #13 = 137 (m1); R2 the quad Δ (1, 9, 1) with #17 opening the next (m1); R3 zero catches
    in the silence, length exactly 34 (m2); R4 catch #17 = 182 (m1).  The meta-claim carried: no
    clock map anywhere.  Consistency: catch #23 = 237 = the pinned walls being-237 seat."""
    X = unco.cross_engine()
    for name in ("R1", "R2", "R3", "R4"):
        assert X[name]["holds"], (name, X[name])
    assert X["verdict"].startswith("H6 CONFIRMED"), X["verdict"]
    assert X["R2"]["deltas"] == [1, 9, 1], X["R2"]
    assert X["R3"]["catches_inside"] == [] and X["R3"]["silence_length"] == 34, X["R3"]
    assert X["R4"]["catch17"] == 182, X["R4"]
    assert X["consistency_walls_pin"] is True, X["catches_1_24"]
    assert "no metric" in X["meta_claim"].lower(), X["meta_claim"]
    # PURE + typed: a caller-supplied broken comb must fail structurally, not partially
    broken = list(unco._CROSS_PINNED["catches_1_24"])
    broken[12] = 136                                           # catch #13 off by one
    assert unco.cross_engine(broken)["verdict"].startswith("H6 FAILED")
    shifted = list(unco._CROSS_PINNED["catches_1_24"])
    shifted[16] = 183                                          # catch #17 misses the sealed lap
    assert unco.cross_engine(shifted)["verdict"].startswith("H6 PARTIAL")


def test_hold_family():
    """U-F — the hold family verified against the walls engine (the fossil-record identity):
    the E-identity twelve-for-twelve (label k = walls state k−1); the faces canonical from
    label 3 = state 2 onward; label 2 = wall 2's local-indifference edge VERBATIM; the residual
    profiles in both coordinates (walls drivers {0: −1, 2: +1}; the bang's boot packs {1: +1,
    2: +1} adjacent — the detune parity at the origin); every member ejects the zero-state."""
    from daemon import walls
    H = unco.holds()
    fam = H["family"]
    assert [f["held_for"] for f in fam] == list(range(1, 13))
    wc = walls.cascade(11)
    assert [f["edge_e"] for f in fam] == [a.e for a in wc], "the E-identity"
    for k in range(2, 12):                                    # label k+1 = state k, canonical
        f = fam[k]
        assert tuple(f["edge"]) == (wc[k].o, wc[k].c, wc[k].e), (f, wc[k])
    w2 = walls.wall(2).edge
    assert tuple(fam[1]["edge"]) == (w2.o, w2.c, w2.e) == (1, 0, 1), "the packed second driver"
    assert tuple(fam[0]["edge"]) == (1, 1, 0), "the GIVEN origin lock"
    wr = {n: walls.relax(walls.wall(n))["residual"]["e"] for n in range(12)}
    assert {n: v for n, v in wr.items() if v} == {0: -1, 2: 1} == H["residuals_walls_coords"]
    assert H["residuals_unco_labels"] == {1: 1, 2: 1}, H["residuals_unco_labels"]
    assert all(f["ejects_zero"] for f in fam) and H["ejected_zeros"] == 13
    assert H["top"]["edge_e"] == 683 == walls.wall(11).edge.e, "the bang holds the full ladder"


def test_release_ladder():
    """U-F — the release ladder: the descent 12→0 releases the signed-Jacobsthal alphabet
    BACKWARD (683 … −1, 1, 0), and THE HALVING LAW holds exactly on all eleven adjacent pairs
    (E_next_shed = (1 − E_prev_shed)/2 — the anti-causal '2 locks 1'; the fold's ½ as the
    back-propagation's contraction), with the forward law its exact inverse."""
    H = unco.holds()
    rel = [r["released_e"] for r in H["releases"]]
    assert rel == [683, -341, 171, -85, 43, -21, 11, -5, 3, -1, 1, 0], rel
    assert H["halving_law"]["holds"] is True and H["halving_law"]["pairs"] == 11
    for i in range(11):
        assert Fr(1 - rel[i], 2) == rel[i + 1], (rel[i], rel[i + 1])
    assert H["forward_law"]["holds"] is True


def test_pro_causal_channels():
    """U-G — the pro-causal channels (consistency on pinned public data): the seat partition
    8 + 4; the driver residuals cross-checked against the walls engine's own relax products; the
    origin rides wall 0's channel; the wall-2 channel's deep firing = exactly the excursion
    (rung 15); the disruption candidates carried as register-2 remarks only."""
    from daemon import walls
    P = unco.pro_causal()
    W0, W2 = P["channels"]["wall_0"], P["channels"]["wall_2"]
    assert W0["seats"] == [0, 2, 3, 5, 6, 9, 10, 11] and W2["seats"] == [1, 4, 7, 8]
    assert P["consistent"] is True and all(P["checks"].values()), P["checks"]
    assert W2["deep_firing"] == [15], W2["deep_firing"]
    assert walls.zero_wall_quantum().e == W0["residual_e"] == -1
    assert walls.second_wall_surplus().e == W2["residual_e"] == 1
    # the pinned seat classes agree with the walls campaign pins (the live path's own data)
    assert unco._PRO_CAUSAL_PINNED["seat_o"] == {s["k"]: s["o"] for s in walls.comb_seats()["seats"]}
    deep = {r["k"]: r["o"] for r in walls.fifth_triad()["rungs"] + walls.sixth_triad()["rungs"]}
    assert unco._PRO_CAUSAL_PINNED["deep_o"] == deep, deep
    assert "register-2" in W0["candidate_seat"] and "register-2" in W2["candidate_seat"]
    # a broken partition must fail c1, not pass silently
    bad = dict(unco._PRO_CAUSAL_PINNED["seat_o"]); bad[0] = 10
    assert unco.pro_causal(bad)["checks"]["c4_origin_rides_wall0"] is False


def test_mirror_attribution():
    """U-H — the sealed verdict (b95dc8e): TYPES-(a) — the membrane relay grounds the regression.
    S1 the ladder identity exact (the mirror ladder IS the wall ladder, nine beings); S2 all six
    exterior horizon-locks integer-exact; S3 both interior locks hold (237 = 237, 499 = 499);
    the gates; the counterfactual paths (a broken interior lock → TYPES-(b); a broken exterior
    lock → KILLED); the live-path identity vs the walls record."""
    from daemon import walls
    X = unco.mirror_attribution()
    assert X["G0"] and X["S1_ladder_identity"] is True
    assert X["S2_all"] is True and all(X["S2_exterior_locks"].values())
    assert X["fwd_gate_exterior"] and X["net_gate_exterior"]
    assert X["S3_interior"] == {"being1_eq_horizon0": True, "being2_eq_horizon1": True}
    assert X["verdict"].startswith("TYPES-(a)"), X["verdict"]
    # the pinned walls beings agree with the walls record itself
    wb = [r.get("being") for r in walls.record()["rungs"]][:9]
    assert unco._MIRROR_PINNED["walls_beings"] == wb, wb
    # counterfactual (b): the membrane lock broken, the floor lock kept
    lad_b = [dict(r) for r in unco._MIRROR_PINNED["ladder"]]
    lad_b[1]["being"] = 238                                    # being(1) != horizon(0)
    out_b = unco.mirror_attribution(lad_b, [137, 238] + wb[2:])
    assert out_b["verdict"].startswith("TYPES-(b)"), out_b["verdict"]
    # counterfactual KILLED: an exterior lock inexact
    lad_k = [dict(r) for r in unco._MIRROR_PINNED["ladder"]]
    lad_k[5]["being"] = 3760
    assert unco.mirror_attribution(lad_k, wb[:5] + [3760] + wb[6:])["verdict"].startswith("KILLED")


def test_cooling_ejection():
    """U-J — the sealed verdict (010eae3): H-J PARTIAL — a leaky floor, recorded as-is.  J1 the
    terminal HOLDS (2.182 rounds to 2); J2 FAILS as sealed (the frozen floor admits exactly one
    challenge — δ = 0.25); J3 HOLDS (the drain's two exact zeros — composite-only); the quarter
    flag carried; the counterfactual paths (an empty super set → CONFIRMED; the terminal off-2
    too → KILLED)."""
    X = unco.cooling_ejection()
    assert X["G0"] is True
    assert X["J1_terminal_rounds_to_2"] is True and X["freeze"]["complete_over_cell"] == 2.182
    assert X["J2_floor_admits_no_challenge"] is False
    assert X["pockets_super_completion"] == [0.25] and X["pockets_melt_zone_w16"] == [0.3, 0.6]
    assert X["J3_zeros_composite_only"] is True and X["drain_zeros"] == 2
    assert X["verdict"].startswith("H-J PARTIAL") and "leaky floor" in X["verdict"], X["verdict"]
    assert X["flag"] and "QUARTER" in X["flag"], X["flag"]
    # the drain zeros pin agrees with the engine's own tail
    assert sum(1 for r in unco.tail() if r["e"] == 0) == 2
    # counterfactual CONFIRMED: the floor holds (empty super set)
    ok = unco.cooling_ejection(pockets_super=[])
    assert ok["verdict"].startswith("H-J CONFIRMED"), ok["verdict"]
    # counterfactual KILLED: the terminal off-2 as well
    fz = dict(unco._COOLING_PINNED["freeze"]); fz["complete_over_cell"] = 2.9
    assert unco.cooling_ejection(freeze=fz)["verdict"].startswith("H-J KILLED")


def test_triangulation():
    """U-K — the sealed capstone verdict (7c32d37): TRIANGULATED — every edge of the W·C·M·U
    graph carries a typed resolution.  E1 the floor residual 0.0024% ≤ 0.1%; E2 the operational
    identity (E_mean(2¹⁶) = the mirror residual — one read); E3 the comb deficit bracketed;
    E4–E6 cited edges standing; E7 the m3 lattice honestly OPEN (best fold 3.208% off — the
    numeric stretch is not free, inherited by U-E); the counterfactual paths."""
    X = unco.triangulate()
    assert X["E1_floor_m1"]["holds"] and X["E1_floor_m1"]["res_pct"] == 0.0024, X["E1_floor_m1"]
    assert X["E2_identity_m1"]["holds"], X["E2_identity_m1"]
    assert X["E3_bracket_m1"]["holds"], X["E3_bracket_m1"]
    assert X["E4_drain_silence_m2_cited"] and X["E5_terminal_m1_cited"] and X["E6_lock_chain_m1_cited"]
    assert X["verdict"].startswith("TRIANGULATED"), X["verdict"]
    e7 = X["E7_m3_exploratory"]
    assert e7["closed"] is False and "OPEN" in e7["status"]
    assert e7["best_folds"]["E13 = 709/162"]["res_pct"] == 3.208, e7["best_folds"]
    # the m3 lattice's best folds are genuinely the lattice minima (re-derived exactly)
    from fractions import Fraction as F
    e_inf = F(144, 815)
    for name, v in (("E13 = 709/162", F(709, 162)), ("1/6", F(1, 6)), ("5/6", F(5, 6))):
        best = min(abs(v * F(2) ** j * F(3) ** k - e_inf) / e_inf
                   for j in range(-6, 7) for k in range(-4, 5))
        assert abs(float(best) * 100 - e7["best_folds"][name]["res_pct"]) < 5e-3, name
        assert float(best) > 0.005, name                       # none reaches the 0.5% closure
    # counterfactual OPEN-EDGE: the floor pushed out of tolerance
    bad = unco.triangulate(floor8=116.3)
    assert bad["verdict"].startswith("OPEN-EDGE"), bad["verdict"]
    # counterfactual KILLED: two edges broken
    dead = unco.triangulate(floor8=116.3, comb_deficit=0.20)
    assert dead["verdict"].startswith("KILLED"), dead["verdict"]


def test_unco_page_route():
    """The dashboard serves /unco with the load-bearing content and all seven proxies."""
    import dashboard
    dashboard.server.config.update(TESTING=True)
    c = dashboard.server.test_client()
    r = c.get("/unco")
    assert r.status_code == 200, r.status_code
    for marker in (b"The Difference 1 Makes", b"/unco/fabric", b"/unco/laws", b"/unco/cross",
                   b"/unco/ejection", b"/unco/mirror", b"/unco/cooling", b"/unco/triangulate",
                   b"No-Fold", b"709/27", b"(25, 21, 19)", b"register-2", b"energy spring",
                   b"state-resolution", b"H6 CONFIRMED", b"the halving law",
                   b"anti-causal back-propagation", b"photon", b"electron", b"TYPES-(a)",
                   b"b95dc8e", b"H-J PARTIAL", b"010eae3", b"the quarter", b"TRIANGULATED",
                   b"7c32d37", b"144/815"):
        assert marker in r.data, marker


def _main() -> int:
    tests = [test_acceptance_gate, test_boot_and_cascade, test_folding_and_no_fold,
             test_expansion_counters_and_terminal, test_tail_and_spring, test_triade2_local_law,
             test_laws_exact, test_fabric_public_and_record, test_cross_engine_confirmed,
             test_hold_family, test_release_ladder, test_pro_causal_channels,
             test_mirror_attribution, test_cooling_ejection, test_triangulation,
             test_unco_page_route]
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
