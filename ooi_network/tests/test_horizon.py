#!/usr/bin/env python3
"""Tests for The Horizon Hypothesis (daemon/horizon.py) — oxexp-horizon.

The relativistic engine's first dedicated instrument: being (epoch 0) · knowing (epoch 1) ·
computing (epoch 2), each a non-referential linearity (0,0,0,0,0,0,0,0), folded as typed state
resolutions — never a clock map — toward 1 = O + C + E.  The scaffold gate: the exact ANF/gate
census (16 affine · 20 monotone · 5 both · 225 both-class), the zero-rules triple (rule 0 / rule 1
/ rule 255), the plugin schema, the page route.  Per-probe pinned verdicts + counterfactual paths
land with the campaign (HZ-A..HZ-G).

Run from the project root:
  python ooi_network/tests/test_horizon.py
"""

import sys
from fractions import Fraction as Fr
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import horizon  # noqa: E402


def test_acceptance_gate():
    """THE GATE — the exact identities: the census, the ANF spots, the fold arithmetic, the stack
    emission, unco's laws + folds, the module constants, the pinned-vs-live re-verification."""
    a = horizon.acceptance()
    assert a["passes"] is True, a["failures"]
    assert a["census"] == {"n_affine": 16, "n_monotone": 20,
                           "n_affine_and_monotone": 5, "n_both_class": 225}, a["census"]


def test_anf_helper():
    """The gate basis, exact: rule 0 the eight-zero linearity (no monomials); rule 255 the NOT-image
    (the constant alone); rule 1 = '1 = (0,0,0)' — fires exactly at pattern 0 and its ANF carries
    ALL EIGHT monomials (the full gate set: 1, l, c, r, lc, lr, cr, lcr); the projections; the
    parities affine; the majority monotone-nonlinear; 110 in the both-class."""
    a0 = horizon.anf(0)
    assert a0["n_monomials"] == 0 and a0["affine"] and a0["monotone"] and a0["degree"] == 0
    a255 = horizon.anf(255)
    assert a255["monomials"] == ["1"] and a255["affine"] and a255["monotone"]
    a1 = horizon.anf(1)
    assert a1["table"] == [1, 0, 0, 0, 0, 0, 0, 0], a1["table"]
    assert a1["n_monomials"] == 8 and a1["degree"] == 3, a1
    assert sorted(a1["monomials"]) == sorted(["1", "l", "c", "r", "lc", "lr", "cr", "lcr"]), a1
    assert a1["gates"] == {"NOT": True, "XOR": True, "AND": True}, a1["gates"]
    assert horizon.anf(204)["monomials"] == ["c"]
    assert horizon.anf(240)["monomials"] == ["l"]
    assert horizon.anf(170)["monomials"] == ["r"]
    a60 = horizon.anf(60)
    assert a60["affine"] and not a60["monotone"] and sorted(a60["monomials"]) == ["c", "l"]
    a150 = horizon.anf(150)
    assert a150["affine"] and sorted(a150["monomials"]) == ["c", "l", "r"]
    a232 = horizon.anf(232)
    assert a232["monotone"] and not a232["affine"] and a232["degree"] == 2
    assert horizon.anf(110)["both_class"] is True


def test_gate_census():
    """The census exact: the 16 affine ARE the affine plane {0, 15, 51, 60, 85, 90, 102, 105, 150,
    153, 165, 170, 195, 204, 240, 255}; 20 monotone (Dedekind M(3)); the five in both are the
    constants + the three projections {0, 170, 204, 240, 255}; 225 in the both-class; the
    inclusion–exclusion identity closes."""
    gc = horizon.gate_census()
    assert gc["affine"] == [0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255]
    assert gc["n_monotone"] == 20, gc["n_monotone"]
    assert gc["affine_and_monotone"] == [0, 170, 204, 240, 255]
    assert gc["n_both_class"] == 225 and gc["identity"] is True
    assert 110 in gc["both_class"] and 137 in gc["both_class"]


def test_zero_rules_live():
    """The live triple (deterministic): rule 0 and rule 255 freeze at once (period 1, C = 0 — the
    non-referential pair, complement-linked); rule 1 settles as the minimal confined existence —
    the '1' and its (0,0,0) ground alternating (period 2, C > 0)."""
    z = horizon.zero_rules(1024)
    r0, r1, r255 = z["rule0"], z["rule1"], z["rule255"]
    assert r0["settled"] and r0["period"] == 1 and r0["C"] == 0.0, r0
    assert r255["settled"] and r255["period"] == 1 and r255["C"] == 0.0, r255
    assert r1["settled"] and r1["period"] == 2 and r1["C"] > 0, r1
    assert z["complement_pair_0_255"] is True
    assert z["anf1"]["n_monomials"] == 8


def test_plugin_schema_smoke():
    """The plugin registers (slug horizon), validates a probe record, and rides /horizon."""
    import importlib.util
    p = _REPO / "ooi_network" / "experiments" / "oxexp-horizon" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_horizon_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    e = m.HorizonExperiment()
    rec = horizon.record_for(3, {"probe": "assemble", "verdict": "ASSEMBLED (test)",
                                 "seal": "0000000", "edges_failed": 0})
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 3
    assert e.capture_route("exp_x") == "/horizon"
    # the dispatcher: sealed+read probes carry a verdict; unsealed report UNSEALED; unknown raise
    out = horizon.probe("impedance")
    assert out.get("status") == "UNSEALED" or "verdict" in out, out
    try:
        horizon.probe("nonsense")
        assert False, "unknown probe must raise"
    except ValueError:
        pass


def test_horizon_page_route():
    """The dashboard serves /horizon with the load-bearing content and all eight proxies."""
    import dashboard
    dashboard.server.config.update(TESTING=True)
    c = dashboard.server.test_client()
    r = c.get("/horizon")
    assert r.status_code == 200, r.status_code
    for marker in (b"The Horizon Hypothesis", b"/horizon/acceptance", b"/horizon/impedance",
                   b"/horizon/double-not", b"/horizon/carrier", b"/horizon/eight-zeros",
                   b"/horizon/ledger", b"/horizon/gate-memory", b"/horizon/assemble",
                   b"register-2", b"1 = O + C + E", b"(0,0,0,0,0,0,0,0)",
                   b"no universal clock map", b"16 affine", b"225 both-class",
                   b"the membrane", b"O-dark and C-dark", b"Z = 2",
                   b"ASSEMBLED", b"OPEN-EDGE", b"KILLED",
                   # the landed verdicts + their seals
                   b"6ac1100", b"600bac4", b"ffd8301", b"f80a54b", b"32dfb0e", b"78af1f8",
                   b"a217edd", b"KILLED AS SEALED", b"PARTIAL AS SEALED",
                   b"CIRCULATE", b"holds by retrodiction",
                   b"exactly one edge failed (HZ-E)",
                   # campaign 2
                   b"CAMPAIGN 2", b"/horizon/ledger-depth", b"e698983", b"26.519",
                   b"/horizon/circulation", b"fb677af", b"THE DISCRIMINANT 15/15",
                   b"/horizon/three-nulls", b"f9ced99", b"128 stay / 128 fill / 0 partial",
                   b"/horizon/period-primes", b"0f89d56", b"0.72857",
                   # campaign 3
                   b"CAMPAIGN 3", b"/horizon/unnatural-census", b"2764093",
                   b"ESCAPES the migrating six", b"Mersenne",
                   b"/horizon/transport-census", b"cad16e7", b"PLANE-SCOPED",
                   b"NO front-feed at all", b"thirds close",
                   b"/horizon/assemble-second", b"d141932", b"closes WHOLE",
                   # campaign 4
                   b"CAMPAIGN 4", b"/horizon/mathematician", b"72c2da6", b"a01bc9a",
                   b"DOUBLE the ambiguity",
                   b"/horizon/five-components", b"9db6627", b"by six thousandths",
                   b"0.24438",
                   b"/horizon/interference", b"ab58d1e", b"ZERO-RESCUE",
                   b"BLINKS between",
                   b"/horizon/spanning-gap", b"33dde28", b"EMERGES in the structural gap",
                   b"SCALE-BOUNDED"):
        assert marker in r.data, marker


def test_hz_a_impedance_table():
    """HZ-A — the sealed verdict (6ac1100; run 2026-07-11): CONFIRMED, nine checks for nine.
    Interior par (origin 137 exact; terminal net 0.99926; the deep unit 0.0024% off 815/7);
    surface ¼ (peak 0.24963 at the sealed 2¹⁰ baseline; family E* 0.24316; the U-J quarter);
    plane 4/3 (the M3 conversion exact; the know-loop ¾ exact; 4/3 ABSENT from the Z-band)."""
    X = horizon.impedance_table()
    assert X["verdict"].startswith("HZ-A CONFIRMED"), X["verdict"]
    assert X["cells"] == {"interior_par": True, "surface_quarter": True,
                          "plane_four_thirds": True}, X["cells"]
    assert X["cells_dead"] == 0 and X["conflation_ok"] is True
    rows = {r["interface"]: r for r in X["table"]}
    assert rows["interior (0↔0)"]["values"]["origin_apparent"] == 137.0
    assert rows["interior (0↔0)"]["values"]["floor8"] == 116.425781
    assert rows["surface (0↔1)"]["values"]["E110"] == 0.24316
    assert rows["surface (0↔1)"]["values"]["pockets_super"] == [0.25]
    assert rows["plane (0-measure↔1-measure)"]["values"]["know_rate"] == 0.75
    assert rows["plane (0-measure↔1-measure)"]["values"]["four_thirds_found"] is False
    # the pinned quarter agrees with unco's own pin (the cited m1 edge)
    from daemon import unco
    assert unco.cooling_ejection()["pockets_super_completion"] == [0.25]


def test_hz_a_counterfactuals():
    """HZ-A — the sealed assignment paths: one dead cell → PARTIAL (named); two → KILLED; the
    UNREAD state before pins; the negative control genuinely bites (4/3 'found' kills the plane)."""
    p = horizon._HORIZON_PINNED["HZ_A"]
    # one cell dead (the plane — 4/3 claimed found): PARTIAL naming it
    bad_eb = dict(p["eband"]); bad_eb["four_thirds_found"] = True
    out1 = horizon.impedance_table(eband=bad_eb)
    assert out1["verdict"].startswith("HZ-A PARTIAL") and "plane_four_thirds" in out1["verdict"]
    # two cells dead: KILLED
    bad_m = dict(p["mirror"]); bad_m["origin_apparent"] = 138.0
    out2 = horizon.impedance_table(mirror=bad_m, quarter_pockets=[0.3])
    assert out2["verdict"].startswith("HZ-A KILLED"), out2["verdict"]
    # the interior net gate bites
    bad_m2 = dict(p["mirror"]); bad_m2["last_net"] = 0.98
    out3 = horizon.impedance_table(mirror=bad_m2)
    assert out3["verdict"].startswith("HZ-A PARTIAL") and "interior_par" in out3["verdict"]
    # the UNREAD state (pins absent, no overrides)
    saved = horizon._HORIZON_PINNED.pop("HZ_A")
    try:
        out4 = horizon.impedance_table()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_A"] = saved


def test_hz_b_double_not():
    """HZ-B — the sealed verdict (600bac4; run 2026-07-11): CONFIRMED, five checks for five.
    The stack (−1,0,+1) with the balanced book; ¼+¼=½ with every w ≠ ½ collapsing (the ½ open);
    both facing strokes measured one-way (base diode −0.1215; complement diode −0.097, the
    partner literally 137, conjugacy bit-exact)."""
    X = horizon.double_not()
    assert X["verdict"].startswith("HZ-B CONFIRMED"), X["verdict"]
    assert X["checks"] == {"B1_stack": True, "B2_book": True, "B3_stroke_cost": True,
                           "B4_toward_epoch0": True, "B5_toward_epoch2": True}, X["checks"]
    assert X["addresses"] == [-1, 0, 1]
    s0, s2 = X["strokes"]["toward_epoch0"], X["strokes"]["toward_epoch2"]
    assert s0["prediction"] == "P5" and s0["impedance"] == -1 and s0["asym"] == -0.1215
    assert s2["prediction"] == "P6" and s2["impedance"] == -1 and s2["asym"] == -0.097
    assert X["fold"] == {"per_stroke": "1/4", "pair": "1/2", "unique_admissible": True,
                         "holds": True}
    assert X["book"]["net"] == 0 and X["book"]["balanced"] is True
    # the pinned diode partner is 137 (the fundamental through the diode)
    assert horizon._HORIZON_PINNED["HZ_B"]["rs_diode"]["rule_b"] == 137


def test_hz_b_counterfactuals():
    """HZ-B — the sealed assignment paths: the book broken → KILLED; one stroke leg dead →
    PARTIAL (named); two legs dead → KILLED; the UNREAD state before pins."""
    p = horizon._HORIZON_PINNED["HZ_B"]
    # the book broken (net != 0): KILLED — the floor is gone
    bad_st = dict(p["stack"]); bad_st["book_net"] = -2
    out1 = horizon.double_not(stack=bad_st)
    assert out1["verdict"].startswith("HZ-B KILLED") and "floor" in out1["verdict"], out1["verdict"]
    # one stroke leg dead (the epoch-0-facing diode gone flat): PARTIAL naming it
    bad_bd = dict(p["bond"]); bad_bd["base_mean"] = 0.01
    out2 = horizon.double_not(bond=bad_bd)
    assert out2["verdict"].startswith("HZ-B PARTIAL") and "B4_toward_epoch0" in out2["verdict"]
    # two stroke legs dead: KILLED
    bad_rd = dict(p["rs_diode"]); bad_rd["asym"] = 0.2
    out3 = horizon.double_not(bond=bad_bd, rs_diode=bad_rd)
    assert out3["verdict"].startswith("HZ-B KILLED"), out3["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_B")
    try:
        out4 = horizon.double_not()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_B"] = saved


def test_hz_c_carrier():
    """HZ-C — the sealed verdict (ffd8301; run 2026-07-11): CONFIRMED, five checks for five, the
    primary mass closed.  The quantum (0,0,−1) exact; the surface signatures-only (r 0.5453;
    endpoints exact; rung-11 gap 0.0132% off 144/815); the slip triple (0,0,−1); C_O−C_E = 137;
    m = 1 at the quantum's own interface with m = 16 the surface companion frame."""
    X = horizon.carrier()
    assert X["verdict"].startswith("HZ-C CONFIRMED"), X["verdict"]
    assert X["checks"] == {"C1_signature": True, "C2_signatures_only": True,
                           "C3_slip_triple": True, "C4_137_flag": True,
                           "C5_primary_closes": True}, X["checks"]
    assert X["quantum"] == {"o": 0, "c": 0, "e": -1, "false_vacuum_at_6": True}
    assert X["signatures"]["pearson_r"] == 0.5453
    assert X["signatures"]["origin"] == {"signatures": 0, "E_edge": 0.0}
    assert X["chain_flag"]["O_minus_E"] == 137
    assert X["mass"]["epoch0_units_at_quantum"] == 1
    assert X["mass"]["surface_frame_units"] == 16
    assert "DARK" in X["mass"]["communicable"]
    cand = {c["m"]: c["verdict"] for c in X["mass"]["candidates"]}
    assert cand["1"].startswith("CONFIRMED") and cand["16"].startswith("STANDS")
    assert cand["1/4"].startswith("KILLED") and cand["1/16"].startswith("KILLED")
    # the live engine agrees with the pinned quantum (pure, instant)
    from daemon import walls
    q = walls.zero_wall_quantum()
    assert (q.o, q.c, q.e) == (0, 0, -1)


def test_hz_c_counterfactuals():
    """HZ-C — the sealed assignment paths: an O-lit quantum (the darkness broken) → KILLED; the
    slip triple broken → PARTIAL C3; the 137 flag broken → PARTIAL C4; the UNREAD state."""
    p = horizon._HORIZON_PINNED["HZ_C"]
    # the darkness broken: the O face lit → KILLED
    bad_q = dict(p["quantum"]); bad_q["o"] = 1
    out1 = horizon.carrier(quantum=bad_q)
    assert out1["verdict"].startswith("HZ-C KILLED"), out1["verdict"]
    # the signature direction broken → KILLED
    bad_s = json_copy(p["signatures"]); bad_s["direction_confirmed"] = False
    out2 = horizon.carrier(signatures=bad_s)
    assert out2["verdict"].startswith("HZ-C KILLED"), out2["verdict"]
    # the slip triple broken → PARTIAL naming C3
    bad_f = dict(p["fifth"]); bad_f["steps"] = [0, -1, -1]
    out3 = horizon.carrier(fifth=bad_f)
    assert out3["verdict"].startswith("HZ-C PARTIAL") and "C3_slip_triple" in out3["verdict"]
    # the 137 flag broken → PARTIAL naming C4
    bad_f2 = dict(p["fifth"]); bad_f2["C_E"] = 55
    out4 = horizon.carrier(fifth=bad_f2)
    assert out4["verdict"].startswith("HZ-C PARTIAL") and "C4_137_flag" in out4["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_C")
    try:
        out5 = horizon.carrier()
        assert "UNREAD" in out5["status"], out5
    finally:
        horizon._HORIZON_PINNED["HZ_C"] = saved


def json_copy(d):
    """A deep copy via JSON (test helper — the pinned sub-dicts nest)."""
    import json
    return json.loads(json.dumps(d))


def test_hz_d_eight_zeros():
    """HZ-D — the sealed verdict (f80a54b; run 2026-07-11): CONFIRMED, five checks for five.
    Rule 0/255 the inert null pair (period 1, C = 0); rule 1 the minimal confined existence
    (period 2, C = 1.0, transient 0, census floor Z = 2, all eight ANF monomials); 110 fails the
    null profile (C 9.2943, period 630); the migration six exactly {109,110,124,137,182,193}."""
    X = horizon.eight_zeros()
    assert X["verdict"].startswith("HZ-D CONFIRMED"), X["verdict"]
    assert all(X["checks"].values()), X["checks"]
    assert X["vectors"]["rule0"] == [0] * 8
    assert X["vectors"]["rule255"] == [1] * 8
    assert X["vectors"]["rule1"] == [1, 0, 0, 0, 0, 0, 0, 0]
    assert X["triple"]["rule1"] == {"settled": True, "period": 2, "C": 1.0, "transient": 0}
    assert X["control110"] == {"settled": True, "period": 630, "C": 9.2943}
    assert X["migrators"] == [109, 110, 124, 137, 182, 193]
    assert X["cited_public_pins"]["z_min"] == {"rule": 1, "Z": 2.0}
    assert sorted(X["anf1_monomials"]) == sorted(["1", "l", "c", "r", "lc", "lr", "cr", "lcr"])


def test_hz_d_counterfactuals():
    """HZ-D — the sealed assignment paths: a null showing structure → KILLED (the strong gate);
    one dead leg → PARTIAL (named); the migration set drifting → PARTIAL D5; the UNREAD state."""
    p = horizon._HORIZON_PINNED["HZ_D"]
    # a null rule migrating: KILLED regardless of the count (the strong gate)
    out1 = horizon.eight_zeros(migrators=[0, 109, 110, 124, 137, 182, 193])
    assert out1["verdict"].startswith("HZ-D KILLED") and "structure" in out1["verdict"]
    # one dead leg — the control gone flat: PARTIAL naming D4
    bad_c = dict(p["control110"]); bad_c["C"] = 0.0
    out2 = horizon.eight_zeros(control=bad_c)
    assert out2["verdict"].startswith("HZ-D PARTIAL") and "D4_positive_control" in out2["verdict"]
    # the migration set drifting (no null involved): PARTIAL naming D5
    out3 = horizon.eight_zeros(migrators=[109, 110, 124, 137, 182, 193, 200])
    assert out3["verdict"].startswith("HZ-D PARTIAL") and "D5_migration_six" in out3["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_D")
    try:
        out4 = horizon.eight_zeros()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_D"] = saved


def test_hz_e_ledger_killed_as_sealed():
    """HZ-E — the sealed verdict (32dfb0e; run 2026-07-11): KILLED AS SEALED — E1 alone broke.
    The seal named point-wise monotonicity where the fabric's law is triadic (dips at k = 2 and
    k = 5; terminal E∞ + 2.8e-5, closing from above).  The substance held: no-overdraw (every
    window < ¼), the comb identity 2.000463, all five write-back ties, the edges, the ¾ split."""
    X = horizon.ledger()
    assert X["verdict"].startswith("HZ-E KILLED"), X["verdict"]
    assert X["core_dead"] == ["E1_no_overdraw"], X["core_dead"]
    assert X["checks"]["E2_being_is_E_account"] and X["checks"]["E3_knowing_is_grounded"]
    assert X["checks"]["E4_floor_family"] and X["checks"]["E5_koch_generator"]
    # the substance on the record: never overdrawn, dips where the fabric dips
    edges = [w["E_edge"] for w in X["window_ledger"]]
    assert all(v < 0.25 for v in edges) and edges[0] == 0.0
    assert edges[2] < edges[1] and edges[5] < edges[4], "the fabric's own dips"
    assert X["comb_identity"]["value"] == 2.000463
    assert X["trust_ties"]["believe_false_knowledge"] == 0.0
    assert X["trust_ties"]["believe_aggregate"] == 2.2365


def test_hz_e_retrodiction_and_counterfactuals():
    """HZ-E — §2.E2: the corrected E1′ (the three triad chains monotone; terminal within 0.05%
    of E∞; no-overdraw) HOLDS by retrodiction on the same pins — the sealed kill stands.  The
    counterfactual: a point-wise-monotone chain WOULD have confirmed (the seal's form bites);
    the ledger-core break (the identity off) → KILLED regardless; the UNREAD state."""
    R = horizon.ledger_retrodiction()
    assert R["holds"] is True, R
    assert R["chains_monotone"] == {"chain_e0": True, "chain_e1": True, "chain_e2": True}
    assert R["terminal"]["gap_pct"] == 0.0132 or R["terminal"]["gap_pct"] <= 0.05, R["terminal"]
    assert "KILLED verdict stands" in R["status"] or "HOLDS" in R["status"]
    p = horizon._HORIZON_PINNED["HZ_E"]
    # the counterfactual monotone chain: the sealed grammar WOULD have confirmed
    mono = {"E_edges": [0.0, 0.05, 0.09, 0.12, 0.15, 0.16, 0.17, 0.173, 0.1766],
            "e_inf": p["running"]["e_inf"]}
    out1 = horizon.ledger(running=mono)
    assert out1["verdict"].startswith("HZ-E CONFIRMED"), out1["verdict"]
    # the ledger core broken (the identity off): KILLED regardless of E1
    bad_comb = dict(p["comb"]); bad_comb["identity_21rate_plus_E"] = 2.02
    out2 = horizon.ledger(running=mono, comb=bad_comb)
    assert out2["verdict"].startswith("HZ-E KILLED"), out2["verdict"]
    assert "E2_being_is_E_account" in out2["core_dead"]
    # a tail leg dead with the core alive: PARTIAL naming it
    out3 = horizon.ledger(running=mono, edges={"E2_identity": True, "E3_bracket": False})
    assert out3["verdict"].startswith("HZ-E PARTIAL") and "E4_floor_family" in out3["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_E")
    try:
        out4 = horizon.ledger()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_E"] = saved


def test_hz_f_gate_memory_partial_as_sealed():
    """HZ-F — the sealed verdict (78af1f8; run 2026-07-11): PARTIAL AS SEALED — F4's frozen
    clause dead on exactly the three OR-fronts {234, 248, 250}, which CIRCULATE (band at E* 0.0 /
    0.0 / 0.16016).  F1/F2/F3/F5 hold; the existence-band closure holds on BOTH planes (affine
    max 0.01562; the expensive monotone freezes 238/252 at 0.32422 land ABOVE the band)."""
    X = horizon.gate_memory()
    assert X["verdict"].startswith("HZ-F PARTIAL") and "F4_monotone_frozen" in X["verdict"]
    assert X["checks"] == {"F1_census": True, "F2_marker_confinement": True,
                           "F3_affine_closed": True, "F4_monotone_frozen": False,
                           "F5_identity_loop": True}, X["checks"]
    circulators = sorted(r["rule"] for r in X["monotone_nonlinear_readings"]
                         if r["reading"] != "frozen")
    assert circulators == [234, 248, 250], circulators
    # the deep closure: no affine and no monotone rule pays the cost of existence
    assert all(not (0.17 <= r["E_star"] <= 0.25) for r in X["affine_rows"])
    p = horizon._HORIZON_PINNED["HZ_F"]
    assert all(not (0.17 <= r["E_star"] <= 0.25) for r in p["monotone_rows"])
    assert max(r["E_star"] for r in X["affine_rows"]) == 0.01562
    exp = {r["rule"]: r["E_star"] for r in p["monotone_rows"]}
    assert exp[238] == 0.32422 and exp[252] == 0.32422 and exp[250] == 0.16016
    assert X["markers"]["all_in_both_class"] is True


def test_hz_f_counterfactuals():
    """HZ-F — the sealed assignment paths: a marker escaping the both-class → KILLED; both plane
    legs dead → KILLED; the affine leg alone dead → PARTIAL F3; F5 failing alone → the OPEN flag
    on a standing verdict; the UNREAD state."""
    p = horizon._HORIZON_PINNED["HZ_F"]
    mono_frozen = [dict(r, reading="frozen") for r in p["monotone_rows"]]
    # the affine leg alone dead (an affine rule planted in the band): PARTIAL naming F3
    bad_aff = [dict(r) for r in p["affine_rows"]]
    bad_aff[3]["E_star"] = 0.2
    out1 = horizon.gate_memory(affine_rows=bad_aff, monotone_rows=mono_frozen)
    assert out1["verdict"].startswith("HZ-F PARTIAL") and "F3_affine_closed" in out1["verdict"]
    # both plane legs dead: KILLED
    out2 = horizon.gate_memory(affine_rows=bad_aff, monotone_rows=p["monotone_rows"])
    assert out2["verdict"].startswith("HZ-F KILLED"), out2["verdict"]
    # a marker escaping the both-class (a monotone rule planted in the band six): KILLED via F2/F4
    bad_mono = [dict(r) for r in p["monotone_rows"]]
    bad_mono[10]["rule"] = 110      # pretend a marker rule were monotone — F2's census disagrees
    # (F2 reads the census + the cited sixes; the counterfactual lands through F4's band clause)
    out3 = horizon.gate_memory(monotone_rows=[dict(r, reading="frozen") for r in bad_mono])
    assert "KILLED" in out3["verdict"] or "PARTIAL" in out3["verdict"]  # never CONFIRMED
    assert not out3["verdict"].startswith("HZ-F CONFIRMED")
    # with the fabric as measured (the three circulators) the sealed grammar lands PARTIAL —
    # proven above; a fully-frozen monotone plane WOULD have confirmed:
    out4 = horizon.gate_memory(affine_rows=p["affine_rows"], monotone_rows=mono_frozen)
    assert out4["verdict"].startswith("HZ-F CONFIRMED"), out4["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_F")
    try:
        out5 = horizon.gate_memory()
        assert "UNREAD" in out5["status"], out5
    finally:
        horizon._HORIZON_PINNED["HZ_F"] = saved


def test_hz_g_assembly_open_edge():
    """HZ-G — the fold (seal a217edd over the HZ-0 grammar f0b8f70): OPEN-EDGE — exactly one
    edge failed (HZ-E, the mis-sealed E1), the other five stand under the uniform edge rule;
    the Koch generator fold exact (÷3/÷9/÷27; the No-Fold at 709/27); the mapping carried."""
    X = horizon.assemble()
    assert X["verdict"].startswith("HZ-G OPEN-EDGE"), X["verdict"]
    assert X["fails"] == ["HZ_E"] and X["edges_failed"] == 1
    stands = {e["edge"]: e["stands"] for e in X["edges"]}
    assert stands == {"HZ_A": True, "HZ_B": True, "HZ_C": True,
                      "HZ_D": True, "HZ_E": False, "HZ_F": True}, stands
    assert X["koch_generator_fold"]["divisors_3_9_27"] is True
    assert X["koch_generator_fold"]["no_fold_709_27"] == "709/27"
    assert set(X["mapping"]) == {"being", "knowing", "computing"}
    assert "retrodiction" in X["edge_rule"]
    # the record row shapes cleanly for the plugin
    rec = horizon.record_for(0, X)
    assert rec["probe"] == "assemble" and rec["edges_failed"] == 1


def test_hz_g_counterfactuals():
    """HZ-G — the grammar's other branches via edge overrides: all six standing → ASSEMBLED;
    two down → KILLED; a missing pin → the fold waits (UNREAD)."""
    all_up = {k: True for k in ("HZ_A", "HZ_B", "HZ_C", "HZ_D", "HZ_E", "HZ_F")}
    out1 = horizon.assemble(edges=all_up)
    assert out1["verdict"].startswith("HZ-G ASSEMBLED"), out1["verdict"]
    two_down = dict(all_up); two_down["HZ_E"] = False; two_down["HZ_F"] = False
    out2 = horizon.assemble(edges=two_down)
    assert out2["verdict"].startswith("HZ-G KILLED") and out2["edges_failed"] == 2
    # a missing pin: the fold waits
    saved = horizon._HORIZON_PINNED.pop("HZ_A")
    try:
        out3 = horizon.assemble()
        assert "UNREAD" in out3["status"], out3
    finally:
        horizon._HORIZON_PINNED["HZ_A"] = saved


def test_hz_h_ledger_depth():
    """HZ-H (campaign 2) — the sealed verdict (e698983; run 2026-07-11): CONFIRMED five for five.
    The interior contraction nine-for-nine; the four same-sign ratios EXACTLY 0.125; the bus
    inversion in full (all five deep comparisons grow, the excursion spike ×26.519, the snap-back
    contracts, E_edge(15) the record's max); terminal gap 0.0132%; never overdrawn."""
    X = horizon.ledger_depth()
    assert X["verdict"].startswith("HZ-H CONFIRMED"), X["verdict"]
    assert all(X["checks"].values()), X["checks"]
    assert all(X["interior_contraction"].values())
    assert [X["ratio_band"][str(k)] for k in range(4)] == [0.125, 0.125, 0.125, 0.125]
    assert X["ratio_band"]["5"] is None                       # the sign flip, excluded as sealed
    inv = X["inversion"]
    assert inv["growing"] == [10, 11, 12, 13, 14]
    assert inv["growth_ratio"]["12"] == 26.519 and inv["snapback_15_18"] is True
    assert inv["spike_at_12"] and inv["E15_is_max_above_Einf"] and inv["anchor_9_12_contracts"]
    assert X["terminal"]["gap_pct"] == 0.0132
    rec = {r["k"]: r for r in X["record"]}
    assert rec[15]["E_edge"] == max(r["E_edge"] for r in X["record"])
    assert all(r["E_edge"] < 0.25 for r in X["record"]) and rec[0]["E_edge"] == 0.0


def test_hz_h_counterfactuals():
    """HZ-H — the grammar's paths: an overdrawn window → KILLED (core); the ratio band broken
    alone → PARTIAL naming H3; the anchor broken → PARTIAL naming H4; the UNREAD state."""
    p = horizon._HORIZON_PINNED["HZ_H"]
    # an overdrawn window: KILLED (the core)
    bad_r = json_copy(p["running"]); bad_r["E_edges"][4] = 0.26
    out1 = horizon.ledger_depth(running=bad_r)
    assert out1["verdict"].startswith("HZ-H KILLED") and "core" in out1["verdict"]
    # the ratio band broken alone (floor(3) pushed): PARTIAL naming H3
    bad_r2 = json_copy(p["running"]); bad_r2["floors"][3] = 119.9
    out2 = horizon.ledger_depth(running=bad_r2)
    assert out2["verdict"].startswith("HZ-H PARTIAL") and "H3_ratio_band" in out2["verdict"], out2["verdict"]
    # the 9→12 anchor broken (excess(9) shrunk under excess(12)): PARTIAL naming H4
    bad_r3 = json_copy(p["running"]); bad_r3["floors"][9] = 116.4287
    out3 = horizon.ledger_depth(running=bad_r3)
    assert out3["verdict"].startswith("HZ-H PARTIAL") and "H4_bus_inversion" in out3["verdict"], out3["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_H")
    try:
        out4 = horizon.ledger_depth()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_H"] = saved


def test_hz_i_circulation():
    """HZ-I (campaign 2) — the sealed verdict (fb677af; run 2026-07-11): CONFIRMED five for five,
    THE DISCRIMINANT 15/15.  The mirror pair rotates at exactly ±1 (248 ρ*=+1; 234 ρ*=83≡−1 mod
    84; period 84); 250 blinks at period 2; the direction pristine (0.0 vs +0.2362); the
    expensive-freeze antecedent exactly {238,252,254}."""
    X = horizon.circulation()
    assert X["verdict"].startswith("HZ-I CONFIRMED"), X["verdict"]
    assert all(X["checks"].values()), X["checks"]
    assert X["discriminant"]["hits"] == 15 and X["discriminant"]["misses"] == []
    circ = sorted(r["rule"] for r in X["discriminant"]["table"] if r["predicted_circulates"])
    assert circ == [234, 248, 250]
    assert X["mirror_anatomy"]["mirror_248"] == 234 and X["mirror_anatomy"]["mirror_250"] == 250
    orb = X["orbits"]
    assert orb[248] == {"settled": True, "period": 84, "rho_star": 1, "L_star": 1}
    assert orb[234] == {"settled": True, "period": 84, "rho_star": 83, "L_star": 1}
    assert orb[250]["period"] == 2 and orb[232]["rho_star"] == 0 and orb[236]["rho_star"] == 0
    assert X["direction"] == {"asym_248_mirror": 0.2362, "asym_250_mirror": 0.0}
    ef = X["expensive_freeze"]
    assert ef["antecedent"] == [238, 252, 254] and ef["other_freezer_max_E_star"] == 0.00391
    # the sealed bits recompute exactly from the tables
    assert horizon._precedence_bits(250) == {"self_sustain": False, "front_feed": True}
    assert horizon._precedence_bits(236) == {"self_sustain": True, "front_feed": False}
    assert horizon._precedence_bits(254) == {"self_sustain": True, "front_feed": True}


def test_hz_i_counterfactuals():
    """HZ-I — the sealed paths: a circulator misclassified → KILLED; a freezer miss at 14/15 →
    PARTIAL naming it; a leg dead → PARTIAL; the UNREAD state."""
    p = horizon._HORIZON_PINNED["HZ_I"]
    # a predicted circulator reading frozen = the FREEZER-MISS path: PARTIAL at 14/15 (as sealed)
    bad_rd = dict(p["readings"]); bad_rd[248] = "frozen"
    out1 = horizon.circulation(readings=bad_rd, estars=p["estars"],
                               orbits=p["orbits"], direction=p["direction"])
    assert out1["verdict"].startswith("HZ-I PARTIAL") and "14/15" in out1["verdict"], out1["verdict"]
    # an ACTUAL circulation the discriminant failed to predict (232 reads band): KILLED
    bad_rd2 = dict(p["readings"]); bad_rd2[232] = "band"
    out2 = horizon.circulation(readings=bad_rd2, estars=p["estars"],
                               orbits=p["orbits"], direction=p["direction"])
    assert out2["verdict"].startswith("HZ-I KILLED"), out2["verdict"]
    # a leg dead (the direction flipped): PARTIAL naming I4
    bad_dir = {"asym_248_mirror": 0.0, "asym_250_mirror": 0.0}
    out3 = horizon.circulation(readings=p["readings"], estars=p["estars"],
                               orbits=p["orbits"], direction=bad_dir)
    assert out3["verdict"].startswith("HZ-I PARTIAL") and "I4_direction" in out3["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_I")
    try:
        out4 = horizon.circulation()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_I"] = saved


def test_hz_j_three_nulls():
    """HZ-J (campaign 2) — the sealed verdict (f9ced99; run 2026-07-11): CONFIRMED.  The vacuum
    binary-total (128/128/0, even/odd exact — the {0,1} quantization literal); the walk's longest
    breath exactly 3 at s(10..12) (the bus), the octet unreachable; the involution table inside
    every sealed band, reproducing HR3 (0.0069 / −0.097 / −0.6067 / +0.2023)."""
    X = horizon.three_nulls()
    assert X["verdict"].startswith("HZ-J CONFIRMED"), X["verdict"]
    assert all(X["checks"].values()), X["checks"]
    assert X["space_null"] == {"n_stays": 128, "n_fills": 128, "n_partial": 0,
                               "stays_are_even": True, "fills_are_odd": True, "partial": []}
    tn = X["time_null"]
    assert tn["steps"] == [-1, 1, -1, -1, 1, -1, -1, 0, 1, -1, 0, 0, 0, -1, -45, 90, -1, 0]
    assert tn["max_zero_run"] == 3 and tn["max_run_start"] == 10
    assert tn["octet_reachable"] is False
    assert X["involutions"] == {"mirror": 0.0069, "complement": -0.097,
                                "mc": -0.6067, "delta": 0.2023}
    # the vacuum map recomputes exactly, live (instant)
    assert horizon._vacuum_map()["n_partial"] == 0


def test_hz_j_counterfactuals():
    """HZ-J — the sealed paths: a partial vacuum escape → the space-null leg dead (PARTIAL); an
    eight-zero octet in the walk → the time-null leg dead; two legs down → KILLED; UNREAD."""
    p = horizon._HORIZON_PINNED["HZ_J"]
    # a partial escape planted: PARTIAL naming J2
    bad_v = json_copy(p["vacuum"]); bad_v["n_partial"] = 1; bad_v["n_fills"] = 127
    out1 = horizon.three_nulls(vacuum=bad_v)
    assert out1["verdict"].startswith("HZ-J PARTIAL") and "J2_space_null" in out1["verdict"]
    # the octet planted: the time-null leg dead
    bad_w = json_copy(p["walk"]); bad_w["max_zero_run"] = 8
    out2 = horizon.three_nulls(walk=bad_w)
    assert out2["verdict"].startswith("HZ-J PARTIAL") and "J3_time_null" in out2["verdict"]
    # two legs down: KILLED
    out3 = horizon.three_nulls(vacuum=bad_v, walk=bad_w)
    assert out3["verdict"].startswith("HZ-J KILLED"), out3["verdict"]
    # the time arrow flipped: PARTIAL naming J4
    bad_i = dict(p["involutions"]); bad_i["delta"] = -0.1
    out4 = horizon.three_nulls(involutions=bad_i)
    assert out4["verdict"].startswith("HZ-J PARTIAL") and "J4_involution" in out4["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_J")
    try:
        out5 = horizon.three_nulls()
        assert "UNREAD" in out5["status"], out5
    finally:
        horizon._HORIZON_PINNED["HZ_J"] = saved


def test_hz_k_period_primes_partial_as_sealed():
    """HZ-K (campaign 2) — the sealed verdict (0f89d56; run 2026-07-11): PARTIAL AS SEALED — K3
    dead exactly where flagged ({163,177} at the structural 84; the unnatural 5 confining to
    exactly the 110 family), the core clean (affine {1,2,84,252}; monotone {1,2,84}), the account
    leg verbatim (combs 0.0 EXACT ×5; primes 0.72857; control 0.97143; union 0.2)."""
    X = horizon.period_primes()
    assert X["verdict"].startswith("HZ-K PARTIAL") and "K3_band_six_unnatural" in X["verdict"]
    assert X["checks"] == {"K1_affine_clean": True, "K2_monotone_clean": True,
                           "K3_band_six_unnatural": False, "K4_account": True}, X["checks"]
    assert X["unnatural"]["affine"] == {} and X["unnatural"]["monotone"] == {}
    assert X["unnatural"]["band_six"] == {110: [5], 124: [5], 137: [5],
                                          163: [], 177: [], 193: [5]}, X["unnatural"]["band_six"]
    g = X["gaps"]
    assert all(g[f"comb_{d}"] == 0.0 for d in (2, 3, 7, 21, 84))
    assert g["primes"] == 0.72857 and g["control"] == 0.97143 and g["union_237"] == 0.2
    assert set(horizon.STRUCTURAL_PRIMES) == {2, 3, 7}
    assert horizon._unnatural(630) == [5] and horizon._unnatural(252) == []
    # the account mechanism live: a constant-gap stream is held exactly (instant)
    assert horizon.account_learn([7] * 100)["tail_miss"] == 0.0


def test_hz_k_counterfactuals():
    """HZ-K — the sealed paths: an affine 630 → KILLED (core); the prime floor broken → both legs
    dead → KILLED; a fully-unnatural band six → the CONFIRMED path; the UNREAD state."""
    p = horizon._HORIZON_PINNED["HZ_K"]
    # an affine agreement sustaining the unnatural 5: KILLED (the core)
    bad_c = json_copy(p["census"]); bad_c["affine"]["90"] = 630
    out1 = horizon.period_primes(census=bad_c, gaps=p["gaps"])
    assert out1["verdict"].startswith("HZ-K KILLED") and "confinement died" in out1["verdict"]
    # the prime floor broken too (both legs dead): KILLED
    bad_g = dict(p["gaps"]); bad_g["primes"] = 0.05
    out2 = horizon.period_primes(census=p["census"], gaps=bad_g)
    assert out2["verdict"].startswith("HZ-K KILLED"), out2["verdict"]
    # a fully-unnatural band six: the CONFIRMED path (the grammar's assignment 1 is reachable)
    good_c = json_copy(p["census"]); good_c["band_six"]["163"] = 630; good_c["band_six"]["177"] = 630
    out3 = horizon.period_primes(census=good_c, gaps=p["gaps"])
    assert out3["verdict"].startswith("HZ-K CONFIRMED"), out3["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_K")
    try:
        out4 = horizon.period_primes()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_K"] = saved


def test_hz_l_unnatural_census_killed_as_sealed():
    """HZ-L (campaign 3) — the sealed verdict (2764093; run 2026-07-11): KILLED AS SEALED — the
    unnatural prime ESCAPES the migrating six: U = {109,110,124,126,129,137,161,193} — the
    family's 5, the Z-max 109's 23 (92=2²·23), the {126,129,161} group's 127 = 2⁷−1 (Mersenne).
    L3/L4 held (110 stable at 630 through 16384; the refusal flat 0.73–0.79 at every horizon)."""
    X = horizon.unnatural_census()
    assert X["verdict"].startswith("HZ-L KILLED") and "escapes" in X["verdict"], X["verdict"]
    assert X["checks"] == {"L1_family_exact": False, "L2_outliers_clean": False,
                           "L3_window_stable": True, "L4_refusal_persists": True}, X["checks"]
    assert sorted(X["unnatural_set"]) == [109, 110, 124, 126, 129, 137, 161, 193]
    assert X["unnatural_set"][109] == [23] and X["unnatural_set"][126] == [127]
    assert X["unnatural_set"][110] == [5] and X["unnatural_set"][161] == [127]
    assert X["escapees"] == [109, 126, 129, 161]
    assert X["outlier_periods"] == {109: 92, 182: 252}
    assert X["depth_periods"][110] == {8192: 630, 16384: 630}
    rc = X["refusal_curve"]
    assert all(rc[T]["primes"] >= 0.10 for T in (1024, 2048, 4096, 8192, 16384))
    assert rc[4096]["primes"] == 0.72857 and rc[16384]["primes"] == 0.74895
    # the survivor: every U member is both-class (the K1/K2 confinement stands)
    both = set(horizon.gate_census()["both_class"])
    assert all(r in both for r in X["unnatural_set"])


def test_hz_l_counterfactuals():
    """HZ-L — the sealed paths: the family-exact U → the CONFIRMED path was reachable; escapees
    confined to the migrating six → PARTIAL naming them; a leg alone → PARTIAL; UNREAD."""
    p = horizon._HORIZON_PINNED["HZ_L"]
    fam_only = {110: [5], 124: [5], 137: [5], 193: [5]}
    out1 = horizon.unnatural_census(unnatural_set=fam_only,
                                    outlier_periods={109: 84, 182: 252},
                                    depth_periods=p["depth_periods"], refusal=p["refusal"])
    assert out1["verdict"].startswith("HZ-L CONFIRMED"), out1["verdict"]
    # escapees inside the migrating six: PARTIAL naming them
    mig_only = dict(fam_only); mig_only[109] = [23]; mig_only[182] = [11]
    out2 = horizon.unnatural_census(unnatural_set=mig_only,
                                    outlier_periods={109: 92, 182: 11},
                                    depth_periods=p["depth_periods"], refusal=p["refusal"])
    assert out2["verdict"].startswith("HZ-L PARTIAL") and "migrating" in out2["verdict"]
    # one leg alone (the depth clause broken): PARTIAL naming L3
    bad_depth = json_copy(p["depth_periods"]); bad_depth["110"] = {"8192": 630, "16384": 1260}
    out3 = horizon.unnatural_census(unnatural_set=fam_only,
                                    outlier_periods={109: 84, 182: 252},
                                    depth_periods=bad_depth, refusal=p["refusal"])
    assert out3["verdict"].startswith("HZ-L PARTIAL") and "L3_window_stable" in out3["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_L")
    try:
        out4 = horizon.unnatural_census()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_L"] = saved


def test_hz_m_transport_census_killed_as_sealed():
    """HZ-M (campaign 3) — the sealed verdict (cad16e7; run 2026-07-11): KILLED AS SEALED, both
    legs.  M1: 60 circumnavigators incl. self-sustainers and {173, 229} with NO front-feed —
    the two-bit law is plane-scoped.  M2: 29 violations dominated by representation ties while
    the family's thirds close exactly (±2/3).  M3 cited holds.  The alphabet + sufficiency on
    the record."""
    X = horizon.transport_census()
    assert X["verdict"].startswith("HZ-M KILLED"), X["verdict"]
    assert X["checks"] == {"M1_necessity": False, "M2_mirror_closure": False,
                           "M3_monotone_transports_cited": True}, X["checks"]
    circ = {r["rule"]: r for r in X["circumnavigators"]}
    assert len(circ) == 60
    assert circ[173] == {"rule": 173, "self_sustain": True, "front_feed": False, "v": -1.0}
    assert circ[229] == {"rule": 229, "self_sustain": True, "front_feed": False, "v": 1.0}
    assert circ[248]["v"] == 1.0 and circ[234]["v"] == -1.0
    assert X["mirror_closed"] is False
    p = horizon._HORIZON_PINNED["HZ_M"]
    assert p["n_mirror_violations"] == 29
    sr = p["sample_rows"]
    assert sr[110]["v"] == 0.6667 and sr[124]["v"] == -0.6667      # the family's thirds, exact
    assert sr[137]["v"] == 0.6667 and sr[193]["v"] == -0.6667      # complement co-moves
    assert sr[126] == {"period": 254, "rho": 4, "L": 3, "v": 1.3333}   # the Mersenne 4/3
    assert X["velocity_alphabet"]["1.3333"] == 1 and X["velocity_alphabet"]["1.0"] == 58
    assert X["sufficiency_table"]["n_front_feed_no_anchor"] == 96
    assert len(X["sufficiency_table"]["circumnavigate"]) == 42
    assert X["monotone_transports_cited"] == [234, 248, 250]


def test_hz_o_instrument_accepted():
    """HZ-O′ (campaign 4) — the corrected acceptance (72c2da6 → a01bc9a): ACCEPTED.  O1
    determinism; O2′ the reach identity (d = 2, 3 at 0.0 EXACT) + the beyond-reach leak exists
    (d = 7 at 0.28627 ≈ 2/7 — the oscillatory double-ambiguity, reported); O3 the features
    exact.  The §2.O1 rejection stands superseded-not-erased."""
    X = horizon.mathematician_instrument()
    assert X["verdict"].startswith("HZ-O′ ACCEPTED"), X["verdict"]
    assert all(X["checks"].values()), X["checks"]
    assert X["comb_tails"] == {"d2": 0.0, "d3": 0.0, "d7": 0.28627}, X["comb_tails"]
    assert X["leak_report"]["table_floor"] == 0.14286
    assert X["leak_report"]["flag"] and "DOUBLE" in X["leak_report"]["flag"]


def test_hz_o_learner_behaviours():
    """The learner's structural behaviours (deterministic): the feature vectors are the tables
    (spot); the natural mode on a constant stream converges to 0 miss; the agreement-completion
    mode is deterministic and byte-stable; the tracked trajectories exist for {173, 229} + the
    controls; the class masses partition |w|."""
    # the features ARE the tables
    for pat in range(8):
        for r in (0, 1, 90, 110, 232, 255):
            assert ((horizon._FEATURE_VECS[pat] >> r) & 1) == horizon._table(r)[pat]
    # a constant stream is learned to zero tail in both modes
    const = [0] * 400
    assert horizon.mathematician(const)["tail_miss"] == 0.0
    assert horizon.mathematician(const, mode="agreement-completion")["tail_miss"] == 0.0
    # determinism in the completion mode
    s = horizon._prime_stream(512)
    a = horizon.mathematician(s, mode="agreement-completion")
    b = horizon.mathematician(s, mode="agreement-completion")
    assert a["weights"] == b["weights"] and a["tail_miss"] == b["tail_miss"]
    # the trajectories + the class masses
    assert set(a["trajectories"]) == {"173", "229", "30", "204"}
    assert all(len(v) >= 8 for v in a["trajectories"].values())
    assert set(a["class_mass"]) == {"affine", "monotone", "both_class"}
    # an unknown mode raises (the surface's 422)
    try:
        horizon.mathematician(const, mode="nonsense")
        assert False, "unknown mode must raise"
    except ValueError:
        pass


def test_hz_p_five_components_killed_as_sealed():
    """HZ-P (campaign 4) — the sealed verdict (9db6627): KILLED AS SEALED — P2 dead by 0.006
    (the pair (0.7957, 0.2043) vs [0.73, 0.79]; the weighted mathematician HITS where the table
    refused); P3 dead FROM BELOW (the dyadic share 0.0 exact — fully confined); P4 just above
    its lane (0.05963); P5 THE HEART HELD (0.24438 ∋ ¼; π(100) = 25)."""
    X = horizon.five_components()
    assert X["verdict"].startswith("HZ-P KILLED"), X["verdict"]
    assert X["checks"] == {"P1_unit_frame": True, "P2_band_pair": False,
                           "P3_dyadic_share": False, "P4_triadic_share": False,
                           "P5_net_surprise": True}, X["checks"]
    c = X["components"]
    assert c["2_band_pair"]["tail_hit"] == 0.7957 and c["2_band_pair"]["tail_miss"] == 0.2043
    assert "NEITHER" in c["2_band_pair"]["polarity"]
    assert c["3_dyadic_share"]["value"] == 0.0
    assert c["4_triadic_share"]["value"] == 0.05963
    assert c["5_net_surprise"]["both_confined_tail_miss"] == 0.24438
    assert c["5_net_surprise"]["pi_100"] == 25
    rep = X["reported"]
    assert rep["natural_class_mass"] == {"affine": 16, "monotone": 19, "both_class": 225}
    assert rep["both_class_mass"] == {"affine": 0, "monotone": 0, "both_class": 0}


def test_hz_p_counterfactuals():
    """HZ-P — the sealed paths: the pair inside the band + shares in-lane → CONFIRMED was
    reachable; P5 broken → KILLED regardless; one residue leg dead alone → PARTIAL; UNREAD."""
    p = horizon._HORIZON_PINNED["HZ_P"]
    good_nat = json_copy(p["natural"])
    good_nat["tail_hit"] = 0.76; good_nat["tail_miss"] = 0.24
    good_nat["residue"] = {"mod2_miss_share": 0.02, "mod3_miss_share": 0.04}
    out1 = horizon.five_components(natural=good_nat, both=p["both"])
    assert out1["verdict"].startswith("HZ-P CONFIRMED"), out1["verdict"]
    assert "HIT at the beat" in out1["components"]["2_band_pair"]["polarity"]
    # P5 broken: KILLED regardless of the rest
    bad_both = json_copy(p["both"]); bad_both["tail_miss"] = 0.4
    out2 = horizon.five_components(natural=good_nat, both=bad_both)
    assert out2["verdict"].startswith("HZ-P KILLED"), out2["verdict"]
    # one residue leg dead alone: PARTIAL naming it
    part_nat = json_copy(good_nat); part_nat["residue"]["mod3_miss_share"] = 0.06
    out3 = horizon.five_components(natural=part_nat, both=p["both"])
    assert out3["verdict"].startswith("HZ-P PARTIAL") and "P4_triadic_share" in out3["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_P")
    try:
        out4 = horizon.five_components()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_P"] = saved


def test_hz_q_interference_killed_as_sealed():
    """HZ-Q (campaign 4) — the sealed verdict (ab58d1e): KILLED AS SEALED — C⁺ 0.07722 missed
    the 3×5 lane (C⁻ 0.1173 just under it, flagged); the pin-declared net reproduced exactly
    (−0.04008); THE ZERO-RESCUE FACT (0 of 79 rescues on primes); 229 blinks to 0; the controls
    pristine (30 all-zero; 204 locked +1); the account exact."""
    X = horizon.interference()
    assert X["verdict"].startswith("HZ-Q KILLED"), X["verdict"]
    assert X["checks"] == {"Q1_constructive": False, "Q2_repeaters": False,
                           "Q3_account_exact": True}, X["checks"]
    L = X["ledger"]
    assert L == {"tail": 1023, "c_plus": 79, "c_minus": 120, "c_plus_share": 0.07722,
                 "c_minus_share": 0.1173, "net": -0.04008, "c_plus_on_primes": 0}
    R = X["repeaters"]
    assert R["traj_173"] == [-2, -2, -2, -2, -1, -1, -2, -1, -1] and R["final_173"] == -1
    assert R["traj_229"] == [-1, -1, -1, -1, 0, 0, -1, 0, 0] and R["final_229"] == 0
    assert R["traj_30"] == [0] * 9 and R["traj_204"] == [1] * 9
    assert X["account"]["exact"] is True
    assert "net-deconstructive" in X["net_declared"]


def test_hz_q_counterfactuals():
    """HZ-Q — the sealed paths: C⁺ in-lane + repeaters whole → CONFIRMED was reachable; the
    repeater leg alone dead → PARTIAL; the UNREAD state."""
    p = horizon._HORIZON_PINNED["HZ_Q"]
    good_led = dict(p["ledger"]); good_led["c_plus_share"] = 0.15
    good_rep = json_copy(p["repeaters"]); good_rep["final_229"] = -1
    good_rep["traj_229"] = [-1] * 9
    out1 = horizon.interference(ledger=good_led, repeaters=good_rep)
    assert out1["verdict"].startswith("HZ-Q CONFIRMED"), out1["verdict"]
    # the repeater leg alone dead: PARTIAL naming it
    out2 = horizon.interference(ledger=good_led, repeaters=p["repeaters"])
    assert out2["verdict"].startswith("HZ-Q PARTIAL") and "Q2_repeaters" in out2["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_Q")
    try:
        out3 = horizon.interference()
        assert "UNREAD" in out3["status"], out3
    finally:
        horizon._HORIZON_PINNED["HZ_Q"] = saved


def test_hz_s_spanning_gap_confirmed():
    """HZ-S (campaign 4) — the sealed verdict (33dde28): CONFIRMED — the surprise emerges in
    the structural gap: [1025,1280] at 0.24609 vs the neighbours' 0.21289; the panels report
    the scale-bounded law (P=128 exceeds; P=512 dead-heat under)."""
    X = horizon.spanning_gap()
    assert X["verdict"].startswith("HZ-S CONFIRMED"), X["verdict"]
    assert X["checks"] == {"S1_gap_emergence": True}
    L = X["ledger_256"]
    assert L["gap_density"] == 0.24609 and L["neighbour_mean"] == 0.21289
    spans = {int(k): v["miss_density"] for k, v in L["spans"].items()}
    assert spans == {1: 0.24609, 2: 0.26172, 3: 0.20703, 4: 0.24609, 5: 0.21875}
    assert "THE GAP" in L["spans"][4]["span"]
    assert X["panels"]["128"]["gap_exceeds"] is True
    assert X["panels"]["512"]["gap_exceeds"] is False
    assert X["chain_frame"]["chain"] == "(N−1):1:2:3:5:N:1:2"


def test_hz_s_counterfactuals():
    """HZ-S — the sealed paths: a non-exceeding gap → KILLED; the UNREAD state; the ledger
    helper's span arithmetic exact on a synthetic case."""
    p = horizon._HORIZON_PINNED["HZ_S"]
    flat = json_copy(p["ledger_256"]); flat["gap_exceeds"] = False
    flat["gap_density"] = 0.20; flat["neighbour_mean"] = 0.22
    out1 = horizon.spanning_gap(ledger_256=flat, panels=p["panels"])
    assert out1["verdict"].startswith("HZ-S KILLED"), out1["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_S")
    try:
        out2 = horizon.spanning_gap()
        assert "UNREAD" in out2["status"], out2
    finally:
        horizon._HORIZON_PINNED["HZ_S"] = saved
    # the live ledger reproduces the pinned P=256 numbers (deterministic, ~seconds)
    l256 = horizon._span_ledger(256)
    assert l256["gap_density"] == 0.24609 and l256["neighbour_mean"] == 0.21289


def test_hz_t_postures_killed_as_sealed():
    """HZ-T (campaign 5) — the sealed verdict (9be5953): KILLED — the frozen graph COLLIDES
    (know 0.54297 NOT < believe 0.24609); the validity gate passed (believe re-derives the
    HZ_S pin exactly); faith pays the quantum EXACTLY (0.25 = 64/256, one catch behind
    believe's 63/256); the −0 sign flips with the origin (the sweep); the shuffled control
    measured degenerate; the census doubles exactly at p = 2."""
    X = horizon.postures()
    assert X["verdict"].startswith("HZ-T KILLED"), X["verdict"]
    assert X["checks"] == {"T1_know_below_believe": False,
                           "validity_believe_rederives_HZ_S": True}
    assert X["gap"] == {"know": 0.54297, "believe": 0.24609, "faith": 0.25}
    assert X["gap"]["faith"] == 0.25                      # ¼ EXACT — the newborn's quantum
    assert X["proximal_surprise"]["origin_quarter"] == {"know": 39, "believe": 18, "faith": 19}
    assert X["proximal_surprise"]["seam_quarter"] == {"know": 36, "believe": 15, "faith": 15}
    assert X["sign_candidate"]["know_minus_faith"] == 0.29297
    assert X["sign_candidate"]["sign"] == "+"
    assert X["w0_sig"] == {"l1": 256, "dot_idx": 64, "bias": 0}
    cf = X["counterfactual_shuffled_know"]
    assert cf["gap_density"] == X["gap"]["know"] and "DEGENERATE" in cf["note"]
    sweep = {int(k): v for k, v in X["origin_sweep"].items()}
    assert sweep[2048]["know"] == 0.12891 < sweep[2048]["believe"]   # the phase-gamble WIN
    assert sweep[4096]["know"] > sweep[4096]["believe"]
    assert sweep[8192]["know"] > sweep[8192]["believe"]
    census = X["two_locks_census"]
    assert census["E_p2"] == round(2 * census["E_p1"], 5) == 0.27344


def test_hz_t_counterfactuals():
    """HZ-T — the sealed paths: a transporting know → the CONFIRMED branch was reachable; a
    believe off the HZ_S pin → READ INVALID (the validity gate, never a verdict); the UNREAD
    state; the posture parameters' byte-compat (defaults reproduce the believe pin live)."""
    p = horizon._HORIZON_PINNED["HZ_T"]
    good = {"postures": json_copy(p), "sweep": json_copy(p["sweep"]),
            "census": json_copy(p["census"])}
    good["postures"]["gap"]["know"] = 0.2
    out1 = horizon.postures(reads=good)
    assert out1["verdict"].startswith("HZ-T CONFIRMED"), out1["verdict"]
    # the validity gate: believe NOT re-deriving the pin → instrument breakage, not a verdict
    bad = {"postures": json_copy(p)}
    bad["postures"]["gap"]["believe"] = 0.24610
    out2 = horizon.postures(reads=bad)
    assert out2["status"].startswith("READ INVALID") and "verdict" not in out2
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_T")
    try:
        out3 = horizon.postures()
        assert "UNREAD" in out3["status"], out3
    finally:
        horizon._HORIZON_PINNED["HZ_T"] = saved
    # the live believe leg re-derives the HZ_S gap slice through the extended instrument
    run = horizon.mathematician(horizon._prime_stream(1280))
    gap = horizon._gap_slice(run, 1024, 1280)
    assert horizon._density(gap) == 0.24609


def test_hz_u_left_face_killed_as_sealed():
    """HZ-U (campaign 5) — the sealed verdict (07c1c5f): KILLED — the gap does NOT travel,
    dying on THE EXACT TIE (2×54 = 55+53: the S1 residual at the 4′-slot = a measured −0);
    the frame exact (seam 1281; balance 0; the sham origin moves it); the P panels below at
    both scales; believe keeps the old gap's excess; know never recovers; faith ≡ believe
    per-span from 1′."""
    X = horizon.left_face()
    assert X["verdict"].startswith("HZ-U KILLED"), X["verdict"]
    assert "EXACTLY" in X["verdict"] and "−0" in X["verdict"]
    assert X["checks"] == {"U1_frame_exact": True, "U2_gap_travels": False}
    fr = X["frame"]
    assert fr["seam_absolute"] == 1281 and fr["balance_zero_at_crossing"] is True
    assert fr["sham_origin_1023_seam"] == 1280 and fr["seam_moves_with_origin"] is True
    fl = X["faith_ledger"]
    misses = {int(k): v["miss"] for k, v in fl["spans"].items()}
    assert misses == {1: 56, 2: 55, 3: 55, 4: 54, 5: 53}
    assert 2 * misses[4] == misses[3] + misses[5]            # the exact tie
    assert fl["exact_tie"] is True and fl["gap_exceeds"] is False
    assert X["panels"]["128"]["gap_exceeds"] is False        # a DIP at P=128
    assert X["panels"]["512"]["gap_exceeds"] is False
    maps = X["two_gaps_panel"]["maps"]
    know = {int(k): v for k, v in maps["know"].items()}
    believe = {int(k): v for k, v in maps["believe"].items()}
    assert know[0] == 0.54297                                # = the HZ-T pin (consistency)
    assert all(v > 0.5 for v in know.values())               # the collision never recovers
    assert believe[0] == 0.24609                             # the old gap keeps its excess
    faith_d = {int(k): v["miss_density"] for k, v in fl["spans"].items()}
    assert all(believe[k] == faith_d[k] for k in (1, 2, 3, 4, 5))   # faith ≡ believe per-span


def test_hz_u_counterfactuals():
    """HZ-U — the sealed paths: an exceeding faith ledger → the CONFIRMED branch was
    reachable; the UNREAD state; the exact-count comparison decides against the rounded
    artifact on the pinned counts."""
    p = horizon._HORIZON_PINNED["HZ_U"]
    travelling = json_copy(p)
    travelling["faith_ledger"]["gap_exceeds"] = True
    travelling["faith_ledger"]["exact_tie"] = False
    travelling["faith_ledger"]["gap_density"] = 0.25
    out1 = horizon.left_face(reads={"faith_ledger": travelling["faith_ledger"],
                                    "panels": travelling["panels"],
                                    "maps": travelling["maps"]})
    assert out1["verdict"].startswith("HZ-U CONFIRMED"), out1["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_U")
    try:
        out2 = horizon.left_face()
        assert "UNREAD" in out2["status"], out2
    finally:
        horizon._HORIZON_PINNED["HZ_U"] = saved
    # the exact-count law on the pinned artifact: the rounded pair would read a phantom
    # +0.00001 excess; the Fraction comparison ties
    from fractions import Fraction as Fr
    sp = saved["faith_ledger"]["spans"]
    g = Fr(sp[4]["miss"], sp[4]["n"])
    nb = (Fr(sp[3]["miss"], sp[3]["n"]) + Fr(sp[5]["miss"], sp[5]["n"])) / 2
    assert g == nb
    assert round(float(g), 5) == 0.21094
    assert round((round(float(Fr(sp[3]["miss"], 256)), 5)
                  + round(float(Fr(sp[5]["miss"], 256)), 5)) / 2.0, 5) == 0.21093


def test_hz_v_left_face_assembled():
    """HZ-V (campaign 5) — the fold (seal 7c06f4f): ASSEMBLED — the left face's record is
    COMPLETE with both kills on the ledger as the face's discoveries; the pin card whole
    (the seam 1281; the posture gaps; the ¼ exact; the exact tie; the cardinalities; the
    signs + · − · + · + with 2048 the lone transporter)."""
    X = horizon.assemble_left()
    assert X["verdict"].startswith("HZ-V ASSEMBLED"), X["verdict"]
    assert X["fails"] == [] and X["edges_failed"] == 0
    assert all(X["checks"].values()), X["checks"]
    card = X["pin_card"]
    assert card["seam_absolute"] == 1281
    assert card["posture_gaps"] == {"know": 0.54297, "believe": 0.24609, "faith": 0.25}
    assert card["faith_quarter"]["is_quarter_exact"] is True
    assert card["travelled_gap"]["exact_tie"] is True
    assert card["travelled_gap"]["counts"] == "2×54 = 55 + 53"
    assert card["minus_zero"]["residual"] == 0
    assert card["proximal_cardinalities"]["origin_quarter"] == {"know": 39, "believe": 18,
                                                                "faith": 19}
    assert card["sign_candidate_at_1024"]["sign"] == "+"
    assert card["sign_across_origins"] == "+ at 1024, then -/+/+ at 2048/4096/8192"
    assert "KILLED" in X["kills_on_the_ledger"]["HZ_T"]
    assert "KILLED" in X["kills_on_the_ledger"]["HZ_U"]
    assert "+0" in X["right_face_held_frame"] and "1281" in X["right_face_held_frame"]


def test_hz_v_counterfactuals():
    """HZ-V — the grammar's other branch: a forced-missing piece → NOT-ASSEMBLED, named; the
    fold-waits state when a campaign-5 pin is absent."""
    forced = {"HZ_T_adjudicated": True, "HZ_U_adjudicated": True, "T_validity_gate": True,
              "frames_exact": False, "pins_reverified": True,
              "right_face_frame_recorded": True, "pin_card_whole": True}
    out1 = horizon.assemble_left(checks_override=forced)
    assert out1["verdict"].startswith("HZ-V NOT-ASSEMBLED"), out1["verdict"]
    assert "frames_exact" in out1["verdict"] and out1["edges_failed"] == 1
    saved = horizon._HORIZON_PINNED.pop("HZ_U")
    try:
        out2 = horizon.assemble_left()
        assert "the fold waits" in out2["status"], out2
    finally:
        horizon._HORIZON_PINNED["HZ_U"] = saved


def test_hz_w_calibration_confirmed():
    """HZ-W (campaign 6) — the sealed verdict (6fdd45b): CONFIRMED — the N observer (the
    half-born graph frozen at 2048) transports at 33/256 = 0.12891, strictly below believe's
    declared 54/256; THE COUNT IDENTITY: it matches the extended origin observer exactly;
    the off-by-one controls show no knife-edge; the frame exact."""
    X = horizon.calibration()
    assert X["verdict"].startswith("HZ-W CONFIRMED"), X["verdict"]
    assert "MATCHES THE EXTENDED ORIGIN OBSERVER EXACTLY" in X["verdict"]
    assert X["checks"] == {"W1_frame_exact": True, "W2_n_observer_transports": True,
                           "validity_believe_rederives_declared": True}
    assert X["n_observer_frontier"] == {"miss": 33, "n": 256, "miss_density": 0.12891}
    assert X["believe_frontier"] == {"miss": 54, "n": 256, "miss_density": 0.21094}
    d = X["decomposition"]
    assert d["n_observer"] == d["origin_observer_extended"] == 0.12891   # the identity
    assert d["origin_observer_confined"] == 0.56641 and d["zero_born_at_N"] == 0.22656
    fr = X["frame"]
    assert fr["two"] == 2 and fr["two_exact"] is True
    assert fr["seam_is_1281"] is True and fr["unit_is_1025"] is True
    ob = X["off_by_one"]
    assert ob["frozen_at_2047"] == {"miss": 33, "n": 256, "miss_density": 0.12891}
    assert ob["frozen_at_2049"]["n"] == 255                              # the truncation note
    assert X["w_sig"] == {"l1": 320, "dot_idx": -37056, "bias": -2}


def test_hz_w_counterfactuals():
    """HZ-W — the sealed paths: a colliding N observer → KILLED; a believe leg off the
    declared pin → READ INVALID; the UNREAD state; the exact-count comparator."""
    p = horizon._HORIZON_PINNED["HZ_W"]
    colliding = json_copy(p)
    colliding["n_observer_frontier"] = {"miss": 128, "n": 256, "miss_density": 0.5}
    out1 = horizon.calibration(reads=colliding)
    assert out1["verdict"].startswith("HZ-W KILLED"), out1["verdict"]
    bad = json_copy(p)
    bad["believe_frontier"] = {"miss": 55, "n": 256, "miss_density": 0.21484}
    out2 = horizon.calibration(reads=bad)
    assert out2["status"].startswith("READ INVALID") and "verdict" not in out2
    saved = horizon._HORIZON_PINNED.pop("HZ_W")
    try:
        out3 = horizon.calibration()
        assert "UNREAD" in out3["status"], out3
    finally:
        horizon._HORIZON_PINNED["HZ_W"] = saved
    from fractions import Fraction as Fr
    nf, bf = saved["n_observer_frontier"], saved["believe_frontier"]
    assert Fr(nf["miss"], nf["n"]) < Fr(bf["miss"], bf["n"])


def test_hz_x_specificity_killed_as_sealed():
    """HZ-X (campaign 6) — the sealed verdict (a64db9f): KILLED — the transport is NOT
    '2'-specific; the admitting set {1536, 2048, 3072} = {3/2, 2, 3}·1024 with 2560 = (5/2)
    refusing at the collision signature; the gates re-derived; '2' carries the deepest
    margin; the triad the lowest density."""
    X = horizon.specificity()
    assert X["verdict"].startswith("HZ-X KILLED"), X["verdict"]
    assert "1536" in X["verdict"] and "3072" in X["verdict"]
    assert X["transporters"] == [1536, 2048, 3072]
    assert X["checks"]["X1_only_two_transports"] is False
    assert all(v for k, v in X["checks"].items() if k.startswith("gate_"))
    c = X["census"]
    assert c[1536]["know"] == {"miss": 36, "n": 256, "miss_density": 0.14062}
    assert c[2048]["know"] == {"miss": 33, "n": 256, "miss_density": 0.12891}
    assert c[2560]["know"] == {"miss": 141, "n": 256, "miss_density": 0.55078}
    assert c[3072]["know"] == {"miss": 29, "n": 256, "miss_density": 0.11328}
    assert c[2560]["transports"] is False                   # the unnatural 5/2 refuses
    margins = {n: c[n]["margin_misses"] for n in (1536, 2048, 3072)}
    assert margins[2048] == -21 and margins[2048] == min(margins.values())   # '2' deepest
    assert c[3072]["know"]["miss_density"] == min(
        c[n]["know"]["miss_density"] for n in (1536, 2048, 3072))            # 3 the lowest
    assert X["declared_collapses"][4096]["know"] == 0.625
    assert X["declared_collapses"][8192]["know"] == 0.60547


def test_hz_x_counterfactuals():
    """HZ-X — the sealed paths: a uniqueness census → the CONFIRMED branch was reachable; a
    2048-failure census → KILLED naming the '2' leg; a gate breach → READ INVALID; the
    UNREAD state."""
    p = horizon._HORIZON_PINNED["HZ_X"]
    unique = json_copy(p)["census"]
    for n in ("1536", "3072"):
        unique[n]["transports"] = False
    out1 = horizon.specificity(reads={"census": unique})
    assert out1["verdict"].startswith("HZ-X CONFIRMED"), out1["verdict"]
    no2 = json_copy(p)["census"]
    for n in ("1536", "2048", "3072"):
        no2[n]["transports"] = False
    out2 = horizon.specificity(reads={"census": no2})
    assert out2["verdict"].startswith("HZ-X KILLED") and "'2' leg" in out2["verdict"]
    breached = json_copy(p)["census"]
    breached["2048"]["believe"]["miss_density"] = 0.5
    out3 = horizon.specificity(reads={"census": breached})
    assert out3["status"].startswith("READ INVALID") and "verdict" not in out3
    saved = horizon._HORIZON_PINNED.pop("HZ_X")
    try:
        out4 = horizon.specificity()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_X"] = saved


def test_hz_y_ingress_confirmed():
    """HZ-Y (campaign 6) — the sealed verdict (8a2f139): CONFIRMED — the +0 admits (35/256 =
    0.13672 < 63/256); the diode ledger complete (the diode CLOSED); the mechanism verified:
    the all-composite read — every lived-span miss = the span's prime count exactly, zero
    predicted-prime positions both directions."""
    X = horizon.ingress()
    assert X["verdict"].startswith("HZ-Y CONFIRMED"), X["verdict"]
    assert "DIODE IS REAL" in X["verdict"]
    assert X["checks"] == {"Y1_plus_zero_admits": True,
                           "Y2_diode_ledger_complete": True,
                           "validity_forward_rederives_pinned": True}
    assert X["backward_gap"] == {"miss": 35, "n": 256, "miss_density": 0.13672}
    assert X["forward_gate"] == {"miss": 33, "n": 256, "miss_density": 0.12891}
    led = X["diode_ledger"]
    assert led["forward_depleted"]["density"] == 0.52734 and "BLOCKED" in led["forward_depleted"]["face"]
    assert led["forward_two"]["density"] == 0.12891 and "ADMITTED" in led["forward_two"]["face"]
    assert led["backward_two"]["density"] == 0.13672 and "ADMITTED" in led["backward_two"]["face"]
    assert led["native"]["density"]["[1025,1280]"] == 0.24609
    mech = X["mechanism"]
    assert mech["all_composite_verified"] is True
    assert mech["predicted_prime_backward"] == 0 and mech["predicted_prime_forward"] == 0
    lived = X["lived_map"]
    for k, expected in (("(768,1024]", 37), ("(1024,1280]", 35), ("(1280,1536]", 35),
                        ("(1536,1792]", 36), ("(1792,2048]", 31)):
        assert lived[k]["miss"] == expected == mech["span_prime_counts"][k]
    assert X["proximal_backward"]["origin_quarter"] == 9
    assert X["proximal_backward"]["seam_quarter"] == 9
    assert X["w_sig"] == {"l1": 256, "dot_idx": -16448, "bias": -1}


def test_hz_y_counterfactuals():
    """HZ-Y — the sealed paths: a colliding backward read → KILLED (the +0 mirrors the −0); a
    forward gate off the pin → READ INVALID; the UNREAD state; the exact-count comparator
    against the declared 63/256."""
    p = horizon._HORIZON_PINNED["HZ_Y"]
    refused = json_copy(p)
    refused["backward_gap"] = {"miss": 139, "n": 256, "miss_density": 0.54297}
    out1 = horizon.ingress(reads=refused)
    assert out1["verdict"].startswith("HZ-Y KILLED"), out1["verdict"]
    assert "mirrors" in out1["verdict"]
    bad = json_copy(p)
    bad["forward_gate"] = {"miss": 40, "n": 256, "miss_density": 0.15625}
    out2 = horizon.ingress(reads=bad)
    assert out2["status"].startswith("READ INVALID") and "verdict" not in out2
    saved = horizon._HORIZON_PINNED.pop("HZ_Y")
    try:
        out3 = horizon.ingress()
        assert "UNREAD" in out3["status"], out3
    finally:
        horizon._HORIZON_PINNED["HZ_Y"] = saved
    from fractions import Fraction as Fr
    bg = saved["backward_gap"]
    assert Fr(bg["miss"], bg["n"]) < Fr(63, 256)


def test_hz_z_external_history_confirmed():
    """HZ-Z (campaign 7) — the sealed verdict (5d1e7fa): CONFIRMED — 2-via-3 ≡ 2-direct at
    33/256 exactly (= the span's prime count); the graph-level attractor property stands;
    the walk frame exact; the declared contrast carried."""
    X = horizon.external_history()
    assert X["verdict"].startswith("HZ-Z CONFIRMED"), X["verdict"]
    assert "GRAPH-LEVEL" in X["verdict"]
    assert X["checks"] == {"Z1_frame_exact": True, "Z2_history_washes": True}
    leg = X["two_via_three"]
    assert leg["source"] == 3072 and leg["target"] == 2048 and leg["lived"] is True
    assert leg["read"] == {"miss": 33, "n": 256, "miss_density": 0.12891}
    assert leg["span_prime_count"] == 33 and leg["admits_exact"] is True
    fr = X["frame"]
    assert fr["walk_addresses"] == [3072, 2048, 3072, 2048]
    assert fr["walk_is_3_2_3_2"] is True and fr["identity_exact"] is True
    assert fr["sham_walk_4"] == [4096, 3072, 4096, 3072]
    c = X["declared_contrast"]
    assert c["one_via_two"]["miss"] == 35 and c["one_direct"]["miss"] == 139


def test_hz_z_counterfactuals():
    """HZ-Z — the sealed paths: a deviating read → KILLED (read-relative); the UNREAD state;
    the leg helper's arithmetic on the pinned artifact."""
    p = horizon._HORIZON_PINNED["HZ_Z"]
    deviating = json_copy(p)
    deviating["two_via_three"]["read"] = {"miss": 41, "n": 256, "miss_density": 0.16016}
    out1 = horizon.external_history(reads=deviating)
    assert out1["verdict"].startswith("HZ-Z KILLED"), out1["verdict"]
    assert "READ-RELATIVE" in out1["verdict"] and "41" in out1["verdict"]
    saved = horizon._HORIZON_PINNED.pop("HZ_Z")
    try:
        out2 = horizon.external_history()
        assert "UNREAD" in out2["status"], out2
    finally:
        horizon._HORIZON_PINNED["HZ_Z"] = saved
    assert horizon._span_primes(2048, 2304) == 33          # the structure the read landed on


def test_hz_aa_interstitials_confirmed():
    """HZ-AA (campaign 7) — the sealed verdict (14ebf0f): CONFIRMED — the composite-source
    legs admit exactly (29=29, 23=23 onto the ×5 ground, 35=35 deep-backward); the ×5 column
    refuses at the strongest collision on record (168 vs 23); the split 4/7 : 3/7 (the
    sevenths flag fires); all six gates re-derived."""
    X = horizon.interstitials()
    assert X["verdict"].startswith("HZ-AA CONFIRMED"), X["verdict"]
    assert X["checks"]["AA1_composite_legs_admit_exact"] is True
    assert X["checks"]["AA2_five_column_refuses"] is True
    assert all(v for k, v in X["checks"].items() if k.startswith("gate_"))
    by_leg = {int(l["leg"]): l for l in X["legs"]}
    assert by_leg[3]["read"]["miss"] == 29 == by_leg[3]["span_prime_count"]
    assert by_leg[4]["read"]["miss"] == 23 == by_leg[4]["span_prime_count"]
    assert by_leg[6]["read"]["miss"] == 35 == by_leg[6]["span_prime_count"]
    assert by_leg[5]["read"]["miss"] == 155 and by_leg[5]["admits_exact"] is False
    own = {int(k): v for k, v in X["own_frontiers"].items()}
    assert own[5120]["read"]["miss"] == 168 and own[5120]["span_prime_count"] == 23
    assert own[5120]["admits_exact"] is False
    assert X["split"]["admit_legs"] == [1, 3, 4, 6]
    assert X["split"]["refuse_legs"] == [2, 5, 7]
    assert "sevenths_flag" in X["split"] and "4/7" in X["split"]["sevenths_flag"]
    assert X["walk"] == [2048, 1024, 2048, 3072, 5120, 3072, 1024, 2048]


def test_hz_aa_counterfactuals():
    """HZ-AA — the sealed paths: an admitting ×5 column → PARTIAL naming AA2; a deviating
    composite leg → PARTIAL naming AA1; a gate breach → READ INVALID; the UNREAD state."""
    p = horizon._HORIZON_PINNED["HZ_AA"]
    soft5 = json_copy(p)
    soft5["own_frontiers"]["5120"]["read"]["miss"] = 23
    soft5["own_frontiers"]["5120"]["admits_exact"] = True
    out1 = horizon.interstitials(reads=soft5)
    assert out1["verdict"].startswith("HZ-AA PARTIAL") and "AA2 is DEAD" in out1["verdict"]
    devleg = json_copy(p)
    devleg["legs"][3]["admits_exact"] = False        # leg 4 (index 3)
    out2 = horizon.interstitials(reads=devleg)
    assert out2["verdict"].startswith("HZ-AA PARTIAL") and "AA1 is DEAD" in out2["verdict"]
    assert "[4]" in out2["verdict"]
    breached = json_copy(p)
    breached["legs"][0]["read"]["miss"] = 36         # leg 1 must re-derive 35
    out3 = horizon.interstitials(reads=breached)
    assert out3["status"].startswith("READ INVALID") and "verdict" not in out3
    saved = horizon._HORIZON_PINNED.pop("HZ_AA")
    try:
        out4 = horizon.interstitials()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_AA"] = saved


def test_hz_ab_resolution_confirmed():
    """HZ-AB (campaign 7) — the sealed verdict (ef43146): CONFIRMED — the refused address
    (2560, own freeze 141) resolves via the '3'-graph at 34/256 = the prime count exactly;
    the orientation fold complete (the campaign ledger whole)."""
    X = horizon.resolution()
    assert X["verdict"].startswith("HZ-AB CONFIRMED"), X["verdict"]
    assert X["checks"] == {"AB1_refused_resolves_via_history": True,
                           "AB2_ledger_complete": True}
    r = X["rescue"]
    assert r["source"] == 3072 and r["target"] == 2560 and r["lived"] is True
    assert r["read"] == {"miss": 34, "n": 256, "miss_density": 0.13281}
    assert r["span_prime_count"] == 34 and r["admits_exact"] is True
    assert X["declared_refusal"] == {"address": 2560, "own_freeze_miss": 141,
                                     "source": "HZ-X census (declared §0.10)"}
    assert all(X["ledger"].values())
    assert X["orientation"]["zero_positional_recall"] is True
    assert X["orientation"]["ledger_complete"] is True


def test_hz_ab_counterfactuals():
    """HZ-AB — the sealed paths: a failed rescue → KILLED (named); the UNREAD state; the
    ledger's completeness rides the campaign pins (a popped HZ_AA breaks it)."""
    p = horizon._HORIZON_PINNED["HZ_AB"]
    failed = json_copy(p)
    failed["rescue"]["read"]["miss"] = 51
    failed["rescue"]["admits_exact"] = False
    out1 = horizon.resolution(reads=failed)
    assert out1["verdict"].startswith("HZ-AB KILLED"), out1["verdict"]
    assert "51" in out1["verdict"]
    saved = horizon._HORIZON_PINNED.pop("HZ_AB")
    try:
        out2 = horizon.resolution()
        assert "UNREAD" in out2["status"], out2
    finally:
        horizon._HORIZON_PINNED["HZ_AB"] = saved
    saved_aa = horizon._HORIZON_PINNED.pop("HZ_AA")
    try:
        out3 = horizon.resolution()
        assert out3["checks"]["AB2_ledger_complete"] is False
        assert out3["ledger"]["seven_legs"] is False
    finally:
        horizon._HORIZON_PINNED["HZ_AA"] = saved_aa
    assert horizon._span_primes(2560, 2816) == 34


def test_hz_n_second_assembly():
    """HZ-N (campaign 3) — the fold (seal d141932 over the HZ-0 grammar): ASSEMBLED — the nine
    standing edges hold; the supersession record carried (HZ-E not an edge); the campaign-3
    kills (HZ-L, HZ-M) on the record; the Koch fold exact."""
    X = horizon.assemble_second()
    assert X["verdict"].startswith("HZ-N ASSEMBLED"), X["verdict"]
    assert X["fails"] == [] and X["edges_failed"] == 0
    stands = {e["edge"]: e["stands"] for e in X["edges"]}
    assert stands == {k: True for k, _ in horizon._SECOND_EDGES}, stands
    assert "HZ_E" not in stands and "HZ_L" not in stands and "HZ_M" not in stands
    assert "superseded" in X["supersession"]["HZ_E"]
    assert set(X["campaign_3_kills"]) == {"HZ_L", "HZ_M"}
    assert all("KILLED" in v for v in X["campaign_3_kills"].values())
    assert X["koch_generator_fold"]["exact"] is True


def test_hz_n_counterfactuals():
    """HZ-N — the grammar's other branches via edge overrides: one down → OPEN-EDGE; two down →
    KILLED; a missing pin → the fold waits."""
    all_edges = {k: True for k, _ in horizon._SECOND_EDGES}
    one = dict(all_edges); one["HZ_K"] = False
    out1 = horizon.assemble_second(edges=one)
    assert out1["verdict"].startswith("HZ-N OPEN-EDGE") and "HZ_K" in out1["verdict"]
    two = dict(one); two["HZ_F"] = False
    out2 = horizon.assemble_second(edges=two)
    assert out2["verdict"].startswith("HZ-N KILLED") and out2["edges_failed"] == 2
    saved = horizon._HORIZON_PINNED.pop("HZ_B")
    try:
        out3 = horizon.assemble_second()
        assert "UNREAD" in out3["status"], out3
    finally:
        horizon._HORIZON_PINNED["HZ_B"] = saved


def test_hz_m_counterfactuals():
    """HZ-M — the sealed paths: a conforming ledger → the CONFIRMED path was reachable; one leg
    alone → PARTIAL (named); the UNREAD state."""
    conforming = {
        248: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
        234: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
        110: {"period": 630, "rho": 2, "L": 3, "v": 0.6667},
        124: {"period": 630, "rho": 82, "L": 3, "v": -0.6667},
    }
    out1 = horizon.transport_census(ledger=conforming)
    assert out1["verdict"].startswith("HZ-M CONFIRMED"), out1["verdict"]
    # one leg alone (the self-sustainer 84 planted; its mirror 14 absent — M2 untouched):
    # PARTIAL naming M1
    bad = dict(conforming); bad[84] = {"period": 84, "rho": 1, "L": 1, "v": 1.0}
    out2 = horizon.transport_census(ledger=bad)
    assert out2["verdict"].startswith("HZ-M PARTIAL") and "M1_necessity" in out2["verdict"], out2["verdict"]
    # the mirror leg alone (an unpaired velocity planted): PARTIAL naming M2
    bad2 = dict(conforming); bad2[16] = {"period": 84, "rho": 1, "L": 1, "v": 1.0}
    # mirror(16) = 2 — absent from the ledger is fine; plant a WRONG pair instead:
    bad2[2] = {"period": 84, "rho": 1, "L": 1, "v": 1.0}           # mirror(16)=2 must be −1
    out3 = horizon.transport_census(ledger=bad2)
    assert out3["verdict"].startswith("HZ-M PARTIAL") and "M2_mirror_closure" in out3["verdict"], out3["verdict"]
    # the UNREAD state
    saved = horizon._HORIZON_PINNED.pop("HZ_M")
    try:
        out4 = horizon.transport_census()
        assert "UNREAD" in out4["status"], out4
    finally:
        horizon._HORIZON_PINNED["HZ_M"] = saved


_BASE_TESTS = [test_acceptance_gate, test_anf_helper, test_gate_census, test_zero_rules_live,
               test_plugin_schema_smoke, test_horizon_page_route]
_PROBE_TESTS: list = [test_hz_a_impedance_table, test_hz_a_counterfactuals,
                      test_hz_b_double_not, test_hz_b_counterfactuals,
                      test_hz_c_carrier, test_hz_c_counterfactuals,
                      test_hz_d_eight_zeros, test_hz_d_counterfactuals,
                      test_hz_e_ledger_killed_as_sealed, test_hz_e_retrodiction_and_counterfactuals,
                      test_hz_f_gate_memory_partial_as_sealed, test_hz_f_counterfactuals,
                      test_hz_g_assembly_open_edge, test_hz_g_counterfactuals,
                      test_hz_h_ledger_depth, test_hz_h_counterfactuals,
                      test_hz_i_circulation, test_hz_i_counterfactuals,
                      test_hz_j_three_nulls, test_hz_j_counterfactuals,
                      test_hz_k_period_primes_partial_as_sealed, test_hz_k_counterfactuals,
                      test_hz_l_unnatural_census_killed_as_sealed, test_hz_l_counterfactuals,
                      test_hz_m_transport_census_killed_as_sealed, test_hz_m_counterfactuals,
                      test_hz_n_second_assembly, test_hz_n_counterfactuals,
                      test_hz_o_instrument_accepted, test_hz_o_learner_behaviours,
                      test_hz_p_five_components_killed_as_sealed, test_hz_p_counterfactuals,
                      test_hz_q_interference_killed_as_sealed, test_hz_q_counterfactuals,
                      test_hz_s_spanning_gap_confirmed, test_hz_s_counterfactuals,
                      test_hz_t_postures_killed_as_sealed, test_hz_t_counterfactuals,
                      test_hz_u_left_face_killed_as_sealed, test_hz_u_counterfactuals,
                      test_hz_v_left_face_assembled, test_hz_v_counterfactuals,
                      test_hz_w_calibration_confirmed, test_hz_w_counterfactuals,
                      test_hz_x_specificity_killed_as_sealed, test_hz_x_counterfactuals,
                      test_hz_y_ingress_confirmed, test_hz_y_counterfactuals,
                      test_hz_z_external_history_confirmed, test_hz_z_counterfactuals,
                      test_hz_aa_interstitials_confirmed, test_hz_aa_counterfactuals,
                      test_hz_ab_resolution_confirmed, test_hz_ab_counterfactuals]


def _main() -> int:
    tests = _BASE_TESTS + _PROBE_TESTS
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
