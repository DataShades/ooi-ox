#!/usr/bin/env python3
"""Tests for the Wall Ladder engine (daemon/walls.py) — oxexp-walls W-A (T1 · T2 · T5).

Pin: the ideal ladder's relaxation map (H1 — the drivers are exactly the boot's beat pair {0, 2}: the
zero wall's (0,0,-1) backward release and the second wall's (0,0,+1) leak; every other wall is a clean
State-0 return); the cascade identities as exact integer theorems (T2 — the closed form, |E_n| = J_n,
'2 locks 1' at every rung, the Koch-equilibrium orbit); and the sixth-wall edge event (H2/T5 — under
the W-A placement rule the quantum lands only on beat-commensurate spans; the interfered edge
(11, 11, -22) is a FALSE VACUUM and relaxation blocks; off-beat walls 3..5 relax clean).

Pure arithmetic — no substrate access; fast.  Run from the project root:
  python ooi_network/tests/test_walls.py
"""

import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import walls  # noqa: E402


def test_atom_primitive():
    """The 2x2 atom — C E / R O: the account and its three faces; the layout, the flags, the render;
    the second wall's edge is the un-locked conservation device (sums 2)."""
    a = walls.Atom(1, 11, 11, -21)
    assert a.grid() == ((11, -21), (1, 11)), a.grid()
    assert str(a) == "1 = 11 11 -21", str(a)
    assert a.locked and a.balanced and not a.is_false_vacuum, a
    edge2 = walls.wall(2).edge                                    # the local-indifference edge
    assert edge2.faces == (1, 0, 1) and not edge2.locked, edge2
    assert edge2.faces_sum == 2 and not edge2.balanced, edge2     # sums 2 — the conservation device


def test_cascade_identities():
    """T2 — the identities, exact in integers: E = (0, 1, -1, 3, -5, 11, -21, 43, -85, 171, -341, 683);
    the closed form; |E_n| = J_n; '2 locks 1' (1 = 2*E_{n-1} + E_n) at every post-origin rung; the
    Koch-equilibrium orbit |3*E_n - 1| = 2^n."""
    ident = walls.identities(11)
    assert ident["E"] == [0, 1, -1, 3, -5, 11, -21, 43, -85, 171, -341, 683], ident["E"]
    assert ident["all_exact"], ident["checks"]
    assert [walls.jacobsthal(n) for n in range(12)] == [0, 1, 1, 3, 5, 11, 21, 43, 85, 171, 341, 683]
    assert walls.E_closed(11) == 683


def test_relaxation_map():
    """T1 — cut-and-relax all twelve walls: residuals {0: -1, 2: +1, else 0}; the drivers are the
    boot's beat pair; the beat-commensurate set is exactly {0, 2, 6}; the row sums (the containment
    0; the wall-2 edge 2; every other confined row 1 and locked); relaxed rows sum in {-1, 0, +1}."""
    lad = walls.ladder(11)
    assert lad["residual_map"] == {n: (-1 if n == 0 else (1 if n == 2 else 0)) for n in range(12)}, \
        lad["residual_map"]
    assert lad["drivers"] == [0, 2], lad["drivers"]
    assert lad["beat_commensurate"] == [0, 2, 6], lad["beat_commensurate"]
    for x in lad["walls"]:
        n = x["n"]
        assert x["span"] == n + 2, x
        assert x["relaxation"]["status"] == "relaxed", x
        assert x["relaxation"]["residual"]["e"] in (-1, 0, 1), x
        rows = walls.wall(n).rows
        for i, row in enumerate(rows):
            if i == 0:
                assert row.is_containment and row.faces_sum == 0, (n, i, str(row))   # the containment
            elif n == 2 and i == 2:
                assert row.faces_sum == 2 and not row.locked, (n, i, str(row))       # the leaky edge
            else:
                assert row.faces_sum == 1 and row.locked, (n, i, str(row))           # '2 locks 1'


def test_drivers_derived():
    """The drivers are DERIVED from relaxation, not declared: the gravity quantum = the zero wall's
    own product (0,0,-1) — O-dark and C-dark (pure effect; only its signatures land, H5); the surplus
    = the second wall's (0,0,+1)."""
    q = walls.zero_wall_quantum()
    assert (q.r, q.faces) == (0, (0, 0, -1)), q
    assert q.o == 0 and q.c == 0, q                               # O-dark, C-dark
    s = walls.second_wall_surplus()
    assert (s.r, s.faces) == (0, (0, 0, 1)), s


def test_sixth_wall_false_vacuum():
    """T5/H2 — the edge event on the sixth wall (span 8, the only interior beat-commensurate wall):
    the quantum lands, the edge becomes (11, 11, -22) — the account at 0 with structure /= 0 — and
    relaxation BLOCKS: the first unabsorbed decoherence."""
    ev = walls.edge_event(6)
    assert ev["landed"] is True and ev["span"] == 8, ev
    assert ev["interfered"] == {"r": 1, "o": 11, "c": 11, "e": -22}, ev["interfered"]
    assert ev["false_vacuum"] is True, ev
    assert ev["relaxation"]["status"] == "blocked", ev["relaxation"]
    assert ev["relaxation"]["structure"] == {"r": 1, "o": 11, "c": 11, "e": -22}, ev["relaxation"]


def test_off_beat_walls_clean():
    """T5 — walls 3..5 are off-beat (spans 5..7): the quantum never lands under the placement rule;
    the relaxation is the clean State-0 return."""
    for n in (3, 4, 5):
        ev = walls.edge_event(n)
        assert ev["landed"] is False and ev["interfered"] is None, ev
        assert ev["false_vacuum"] is False, ev
        assert ev["relaxation"]["status"] == "relaxed", ev
        assert ev["relaxation"]["residual"]["e"] == 0, ev


def test_differential_meets_leak():
    """The engine arithmetic of the thesis line 'the second wall provides the differential': when the
    -1 does meet the second wall's edge (both drivers are beat-commensurate but OFF-PHASE — periods 2
    vs 4; whether they meet is W-B's schedule), the leak heals exactly: (1, 0, 1) + (0, 0, -1) =
    (1, 0, 0) — balanced — and the wall relaxes to the clean State-0 return."""
    ev = walls.edge_event(2)
    assert ev["landed"] is True, ev
    assert ev["interfered"] == {"r": 1, "o": 1, "c": 0, "e": 0}, ev["interfered"]
    assert ev["false_vacuum"] is False, ev
    assert ev["relaxation"]["status"] == "relaxed" and ev["relaxation"]["residual"]["e"] == 0, ev


def test_record_extraction():
    """T3/H3 — the extraction from the FROZEN substrate: the multiplier walk fits being = 1 + m·P + o
    twelve for twelve (|residual| < 0.5 lap; m = the §8.5 walk; the boot alignment m0 = 3 = |E3|);
    ι = (0,0,0,−2,+2,−2,0,−1,+2,−2,+1); δ ends at 195 with δ(k+1) = 2δ(k) − ι(k) exact.
    NOTE: computes the deep rungs 9..11 at laps 2^18..2^20 on first call (then cached)."""
    r = walls.record()
    assert [x["m"] for x in r["rungs"]] == [3, 5, 11, 21, 41, 83, 165, 329, 658, 1317, 2633, 5266], \
        [x["m"] for x in r["rungs"]]
    assert r["max_abs_residual"] < 0.5, r["max_abs_residual"]
    assert r["matches_m_doc"] and r["matches_iota_doc"], (r["s"], r["iota"])
    assert tuple(r["iota"]) == (0, 0, 0, -2, 2, -2, 0, -1, 2, -2, 1), r["iota"]
    assert r["delta"] == [0, 0, 0, 0, 2, 2, 6, 12, 25, 48, 98, 195], r["delta"]
    assert r["delta_recurrence_exact"], r["delta"]
    assert r["boot_alignment"]["m0"] == 3 == r["boot_alignment"]["abs_E3"], r["boot_alignment"]
    assert abs(r["P"] - 45.2791) < 1e-3, r["P"]


def test_laws_and_ledger():
    """The zero-parameter sign laws (measured, no fit) + T6/H4 — the ledger: counter-phase holds at
    every firing rung (the interference never reinforces); the quantum sign reads off the quad
    pair-offset (o=0 → +1, o=10 → −1); the register is forced and the LOCK CATCHES EVERY TIME;
    the net of the landed arrivals = +1 = the measured closure being(11) − 8·being(8)."""
    lw = walls.laws()
    assert lw["counter_phase"]["holds"] and lw["counter_phase"]["events"] == 7, lw["counter_phase"]
    assert lw["pair_offset_sign"]["holds"], lw["pair_offset_sign"]
    assert lw["register_forced"]["holds"], lw["register_forced"]
    assert lw["lock_catches"]["all"] and lw["lock_catches"]["pair_rungs"] == [3, 4, 5, 8, 9], lw["lock_catches"]
    assert lw["open_register"]["landed"] == [7, 10], lw["open_register"]
    assert lw["ledger"]["net"] == 1 and lw["ledger"]["closure"] == 1 and lw["ledger"]["identity"], lw["ledger"]
    assert lw["ledger"]["being11"] == 8 * lw["ledger"]["being8"] + 1, lw["ledger"]


def test_schedule_verdicts():
    """T4/H3 — the falsification core, verdicts as-is: the literal rung-clock two-stream beat is
    KILLED by exhaustion (0/8 configurations); the composed candidate schedule (zero numeric
    parameters) reproduces ι 11/11 with its C-position firing component FLAGGED single-selection."""
    sc = walls.schedule()
    assert sc["naive_rung_beat"]["killed"] is True, sc["naive_rung_beat"]
    assert len(sc["naive_rung_beat"]["configs"]) == 8, sc["naive_rung_beat"]
    assert sc["composed"]["reproduced"] is True, (sc["composed"]["predicted"], walls.record()["iota"])
    assert sc["composed"]["predicted"] == list(walls.record()["iota"])
    assert "KILLED" in sc["verdicts"]["H3_naive_rung_beat"], sc["verdicts"]
    assert "FLAGGED" in sc["verdicts"]["H3_composed_schedule"], sc["verdicts"]
    assert "CONFIRMED" in sc["verdicts"]["H4_ledger"], sc["verdicts"]
    assert "HELD" in sc["verdicts"]["open_remainder"], sc["verdicts"]


def test_signature_account():
    """T7/H5 — the signature account: direction POSITIVE as stated in advance (E climbs as the
    signatures accumulate — a DIRECTION claim, not proportionality); the endpoints anchor (0
    signatures / E_edge 0 at the 2^8 origin window; all 7 landed by rung 11 with E_edge within 0.1%
    of E∞ = 144/815); the closure identity rides along. Register-2 (photon) HELD."""
    sa = walls.signature_account()
    assert sa["direction_confirmed"] is True, sa["pearson_r"]
    assert sa["pearson_r"] > 0.3, sa["pearson_r"]
    ep = sa["endpoints"]
    assert ep["origin"]["signatures"] == 0 and ep["origin"]["E_edge"] == 0, ep
    assert ep["rung11"]["signatures"] == 7, ep
    assert ep["rung11"]["E_inf_gap_pct"] < 0.1, ep
    assert sa["closure"]["identity"] is True, sa["closure"]


def _plugin():
    import importlib.util
    p = _REPO / "ooi_network" / "experiments" / "oxexp-walls" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_walls_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.WallsExperiment()


def test_record_matches_plugin_schema():
    """record_for(...) validates against the oxexp-walls plugin schema (the platform contract)."""
    e = _plugin()
    rec = walls.record_for(2, walls.ladder())
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 2
    assert e.capture_route("exp_x") == "/walls"


def test_walls_page_route():
    """The dashboard serves /walls (the five panels wired to the five proxies)."""
    import dashboard
    dashboard.server.config.update(TESTING=True)
    c = dashboard.server.test_client()
    r = c.get("/walls")
    assert r.status_code == 200, r.status_code
    for marker in (b"The Wall Ladder", b"/walls/ladder", b"/walls/record", b"/walls/schedule",
                   b"/walls/signature-account", b"/walls/fifth-triad", b"/walls/sixth-triad",
                   b"/walls/account-stack", b"/walls/officers", b"/walls/control", b"/walls/publish",
                   b"/walls/comb-seats", b"false vacuum", b"Beyond the bus", b"The account stack",
                   b"The officers", b"The control", b"The seats"):
        assert marker in r.data, marker


def test_fifth_triad_extraction():
    """T8 — beyond the bus, pinned: the screens EXACT at rungs 12..14 (fourteen for fourteen with
    the pro-causal span); the seats (m, o) = (10532, 0), (21064, 0), (42127, 0); the steps = the
    slip triple (0, 0, -1); the chains (C_O, C_C, C_E) = (191, 8, 54); the seat at the bus stands
    at tolerance (+0.517 — over the 0.5-lap criterion, as pre-registered from the horizon read)
    then returns under it."""
    ft = walls.fifth_triad()
    assert ft["screens_all_exact"] is True, ft["screens"]
    assert [(r["m"], r["o"]) for r in ft["rungs"]] == [(10532, 0), (21064, 0), (42127, 0)], ft["rungs"]
    assert ft["steps"] == [0, 0, -1], ft["steps"]
    ch = ft["chains"]
    assert (ch["O_9_to_12"], ch["C_10_to_13"], ch["E_11_to_14"]) == (191, 8, 54), ch
    res = [r["residual_laps"] for r in ft["rungs"]]
    assert res[0] > 0.5 and abs(res[1]) < 0.5 and abs(res[2]) < 0.5, res
    assert [r["seat_within_half_lap"] for r in ft["rungs"]] == [False, True, True], ft["rungs"]


def test_fifth_triad_verdict():
    """T9 — the sealed verdict (doc §4.2, commit b9bef92), reported as-is: Frame L KILLED at the
    first letter (10532 ≠ 10531); Frame F's first letter CONFIRMED and its settlement FAILED
    (C_E = +54 ∉ {0, ±1}); overall = the diode's own signature, HELD; the 137 echo carried FLAGGED."""
    ft = walls.fifth_triad()
    assert "KILLED" in ft["frame_L"]["verdict"], ft["frame_L"]
    assert ft["frame_L"]["measured"] == 10532 and ft["frame_L"]["sealed_first_letter"] == 10531
    assert "CONFIRMED" in ft["frame_F"]["first_letter"], ft["frame_F"]
    assert ft["frame_F"]["settlement"]["C_E"] == 54
    assert "FAILED" in ft["frame_F"]["settlement"]["verdict"], ft["frame_F"]["settlement"]
    assert "HELD" in ft["overall"] and "diode" in ft["overall"], ft["overall"]
    assert "FLAGGED" in ft["flagged_echo"]["status"], ft["flagged_echo"]


def test_sixth_triad_extraction():
    """T10 — the sixth triad + 1/3 (states 18..21), pinned: the FIRST projection break at rung 15
    (being 3,812,919 vs the pre-registered 3,814,946 — dip 2,027 laps; the o = 10 seat, the first
    since rung 8), the snap-back at 16-18 (screens EXACT at 17-18; every rung ON the sealed Track C
    lattice; being(16) = 2·horizon(14) exactly); steps (−45, +90, −1, 0) — the alphabet's first
    excursion beyond {−1, 0, +1}."""
    st = walls.sixth_triad()
    assert st["screens_exact"] == [False, False, True, True], st["screens"]
    assert [(r["m"], r["o"]) for r in st["rungs"]] == \
        [(84209, 10), (168508, 0), (337015, 0), (674030, 0)], st["rungs"]
    assert [r["on_sealed_lattice"] for r in st["rungs"]] == [False, True, True, True], st["rungs"]
    assert st["steps"] == [-45, 90, -1, 0], st["steps"]
    assert st["excursion"]["dip_laps"] == 2027, st["excursion"]
    assert st["excursion"]["being16_equals_2x_horizon14"] is True, st["excursion"]
    assert st["rungs"][3]["state"] == 21 and st["rungs"][3]["delta"] == 25021, st["rungs"][3]


def test_sixth_triad_verdict():
    """T11 — the sealed verdict (doc §4.4, commit a60187f), as-is: assignment 4 fired (the outer
    outcome — the projection break); Track Z KILLED (no register in {0, ±1} — the 21 is NOT the
    close; the +54 drifts to +55); Track C SPLIT (lattice letters killed, the tail and the register
    numerics exact); the '1 back, 2 forward' echo carried FLAGGED; overall HELD."""
    st = walls.sixth_triad()
    assert st["assignment_fired"] == 4, st["assignment_fired"]
    rg = st["track_Z"]["registers"]
    assert (rg["C_C_13_to_16"], rg["C_E_14_to_17"]) == (188, 55), rg
    assert rg["C_O_15_to_18_via_track"] == 95 and rg["C_O_15_to_18_measured"] == -16121, rg
    assert rg["C_12_to_15"] == 2129, rg                       # the pre-registered +102 + the dip 2,027
    assert "KILLED" in st["track_Z"]["verdict"] and "NOT the close" in st["track_Z"]["verdict"]
    assert "SPLIT" in st["track_C"]["verdict"], st["track_C"]
    assert "FLAGGED" in st["excursion"]["flagged_echo"]["status"], st["excursion"]
    assert "HELD" in st["overall"], st["overall"]


def test_account_stack_construct():
    """T12 — the account stack (the detune completed): the detuned cascade is the EXACT mirror
    (E → −E, rows balance to −1); the MEMBRANE degeneracy lemma ((0,0,0) a fixed point at account 0
    — the zero epoch relays, never bifurcates); the retrodicted anchor — the boot walls emit the
    stack ((−1, 0, +1) = the three epochs' accounts); the book balances (−1 + the closure's +1 = 0);
    the detuned wall mechanics mirror (the sixth wall's false vacuum; the zero wall emitting +1)."""
    st = walls.account_stack()
    assert st["mirror_exact"] is True, st
    assert st["membrane_degenerate"] is True, st
    assert st["boot_emits_stack"] is True and st["boot_residuals"] == [-1, 0, 1], st["boot_residuals"]
    assert st["book"]["net"] == 0, st["book"]
    # the detuned engine mechanics, mirror-exact
    detE = [a.e for a in walls.cascade(11, account=-1)]
    assert detE == [0, -1, 1, -3, 5, -11, 21, -43, 85, -171, 341, -683], detE
    w6 = walls.wall(6, account=-1)
    assert w6.edge.faces == (-11, -11, 21) and w6.edge.faces_sum == -1, w6.edge
    hit = w6.edge.interfered(walls.Atom(0, 0, 0, 1))          # the detuned (positive) gravity quantum
    assert hit.faces_sum == 0 and hit.is_false_vacuum, hit    # the mirrored false vacuum
    assert walls.relax(walls.wall(0, account=-1))["residual"]["e"] == 1   # the detuned zero wall emits +1
    assert walls.relax(walls.wall(2, account=-1))["residual"]["e"] == -1  # the detuned second wall leaks -1


def test_account_stack_consistency():
    """T13 — the three sign ties, verdicts as-is: the origin one step back (B4's diode — the origin
    FOLLOWS); the confinements repay toward the origin (the xor-mirror net, positive); the origin's
    quanta ride the origin's own pair (o(0) = 0 + the W-B pair-offset law). All three CONSISTENT
    under the stack orientation; the flags carried; the nomenclature note present."""
    st = walls.account_stack()
    assert all(t["consistent"] for t in st["ties"]), st["ties"]
    assert st["all_consistent"] is True, st["ties"]
    assert st["ties"][1]["value"] > 0.9, st["ties"][1]        # the mirror net → +1 (measured ~0.977)
    assert "FLAGGED" in st["flags"]["fold_half"]["status"], st["flags"]
    assert "FLAGGED" in st["flags"]["alphabet_addresses"]["status"], st["flags"]
    assert "epoch" in st["nomenclature_note"], st["nomenclature_note"]
    assert "HELD" in st["law"], st["law"]                     # the open instrument-level tie stays held


def test_officers_exact_tiers():
    """T14 — the officers, the exact tiers: the impossibility set {2, 6} (N(2) = 1 — no orthogonal
    pair; N(3) = 2 — the pair verified; the dyadic-cyclic transversal counts 0 / 3 / 0 with order 6
    exhausted over 720); the membrane lift (the full MOLS(9) family 8/8; MOLS(4) 3/3; the order-36
    product pair constructed + verified)."""
    c = walls.officers_classical()
    assert c["N2"]["orthogonal_pair_exists"] is False and c["N2"]["both_latin"] is True, c["N2"]
    assert c["N3"]["mols_pair_verified"] is True, c["N3"]
    t = c["transversals_cyclic"]
    assert (t["order2"], t["order3"], t["order6"]) == (0, 3, 0), t
    assert c["impossibility_set"]["orders"] == [2, 6], c["impossibility_set"]
    L = walls.officers_lift()
    assert L["mols9_full_family_verified"] is True and L["mols9_count"] == 8, L
    assert L["mols4_full_family_verified"] is True and L["mols4_count"] == 3, L
    assert L["product36_pair_verified"] is True, L


def test_officers_theorem_and_verdict():
    """T15 — the collapse theorem + the sealed ½-search verdict: every checked w ≠ ½ collapses to
    Tarry (the membrane factor); the sealed search re-runs live (deterministic, instant) and matches
    the pin: FOUND at 36 nodes, independently verified; the solution's block structure = the two
    orthogonal MOLS(3) on the 3×3 block grid × the dyadic par/cross fold per 2×2 block."""
    th = walls.officers_collapse_theorem()
    assert all(x["collapses_to_tarry"] for x in th["checks"]), th["checks"]
    assert "UNIQUE" in th["theorem"].upper(), th["theorem"]
    live = walls.officers_half_search()
    assert live["outcome"] == "FOUND" and live["independently_verified"] is True, live
    assert live["nodes"] == 36, live["nodes"]
    O = walls.officers()
    pin = O["half_search"]
    assert pin["outcome"] == "FOUND" and pin["square"] == live["square"], "pin/live mismatch"
    sq = pin["square"]
    # the block structure: each 2x2 block one (a,b) type with {p,x} both twice; the 9 block types distinct
    types = set()
    for bi in range(3):
        for bj in range(3):
            cells = [sq[2 * bi + di][2 * bj + dj] for di in range(2) for dj in range(2)]
            ab = {c[:2] for c in cells}
            assert len(ab) == 1, (bi, bj, cells)                 # one (a,b) type per block
            assert sorted(c[2] for c in cells) == ["p", "p", "x", "x"], cells
            types.add(cells[0][:2])
    assert len(types) == 9, types                                # the two MOLS(3) on the block grid
    assert "FLAGGED" in O["flags"]["event_series"]["status"], O["flags"]


def test_conjecture_control():
    """T16 — the sealed specificity control (§4.9, seal 11b68e4), verdict as measured: the schema
    validated against the frozen generator; the baseline at 0.0007%; the detuned twin EXACTLY
    degenerate (the W-G parity self-check); five of eight perturbations BREAK outright (no loop or
    no beat); the survivors miss by ≥ 32%: SPECIFICITY CONFIRMED (assignment 1)."""
    c = walls.conjecture_control()
    assert c["schema_validated_against_frozen_generator"] is True, c
    assert c["baseline_gap_pct"] == 0.0007, c["baseline_gap_pct"]
    assert c["twin_exactly_degenerate"] is True, c
    assert c["broken_count"] == 5, c["broken_count"]
    assert c["nearest_perturbation_gap_pct"] > 32.0, c["nearest_perturbation_gap_pct"]
    assert "SPECIFICITY CONFIRMED" in c["verdict"], c["verdict"]
    by_rule = {r["rule"]: r for r in c["rows"]}
    assert by_rule["conjecture"]["P"] == by_rule["detuned_twin"]["P"] == 45.2791, by_rule
    for rule in ("presentism_broken", "memory_from_C", "no_presentism", "anti_presentism",
                 "no_balance"):
        assert by_rule[rule]["breaks"] is True, rule
    for rule in ("account_2", "account_3", "mirror_memory"):
        assert by_rule[rule]["gap_pct"] > 30.0, (rule, by_rule[rule])


def test_artifact_and_publish():
    """T17 — the external anchor (W-D): the dataset assembles with every kind present and the
    expected populations (12 walls · 19 rungs · 36 officer cells · 10 control rows · the laws,
    verdicts, stack and constants); the manifest builds; publish never raises (the dummy-node
    fallback when CKAN is unconfigured)."""
    rows = walls.artifact_rows()
    kinds: dict = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    assert kinds["wall"] == 12, kinds
    assert kinds["rung"] == 19, kinds                        # 0..11 pro-causal + 12..18 beyond the bus
    assert kinds["officer_cell"] == 36, kinds
    assert kinds["control"] == 10, kinds
    assert kinds["step"] == 11 and kinds["law"] == 4, kinds
    assert kinds["seat"] == 12 and kinds["crossing"] == 11, kinds   # the comb-seat campaign (W-J/W-K)
    assert kinds["verdict"] == 6 and kinds["stack_epoch"] == 3 and kinds["constant"] == 1, kinds
    assert kinds["memory"] == 4, kinds                              # the four memory layers (the coda)
    from daemon import ckan_publish
    man = ckan_publish.build_walls_manifest("exp_test", "walls", rows, title="t", meta={"m": 1})
    assert man["kind"] == "walls_dataset" and man["count"] == len(rows), man["count"]
    out = ckan_publish.publish_walls("exp_test", "walls", rows, title="t")
    assert isinstance(out, dict), out                        # never raises; dummy fallback locally


def test_comb_seats_anatomy():
    """T18 — W-J against the sealed §4.11, LIVE-verified: the 2^18 instrument reproduces the pins
    (22,795 catches, 5,790 quads; every being an exact catch at its pinned catch index); the gates
    EXACT (J0: the beings ARE catches; J1: o = the intra-quad pair; the quad index IS the
    multiplier m, twelve for twelve); J2 MEMBER-BLIND (sealed assignment 3 — every being on its
    pair's LEADING tick; the account stack's decider stays OPEN)."""
    cs = walls.comb_seats(live=True)
    assert cs["verified_live"] is True, cs["pinned"]
    assert cs["J0_beings_are_catches"] is True and cs["J1_o_is_the_intra_quad_pair"] is True, cs
    assert cs["quad_index_is_m"] is True, [s["quad"] for s in cs["seats"]]
    assert cs["J2_members"] == ["lead"], cs["J2_members"]
    assert "MEMBER-BLIND" in cs["J2_verdict"] and "OPEN" in cs["J2_verdict"], cs["J2_verdict"]
    assert all(s["pos"] in (1, 3) for s in cs["seats"]), cs["seats"]


def test_comb_phases_firing_law():
    """T19 — W-K against the sealed §4.11: the miss window reproduces ([0.3468, 0.5349], 365 miss
    quads — gate K0 valid); K1 KILLED (sealed assignment 2): the landings' phases (0.6479, 0.7415)
    lie OUTSIDE the window and the k = 0 silent (0.3955) lies inside — landing ⇔ window FAILS;
    the miss-cycle route to the firing law is dead; the C-position flag stands in-sample only."""
    cs = walls.comb_seats()
    assert cs["miss_window"] == [0.3468, 0.5349], cs["miss_window"]
    assert cs["K0_window_reproduced"] is True, cs
    assert cs["K1_landing_iff_window"] is False, cs["crossings"]
    by_k = {c["k"]: c for c in cs["crossings"]}
    assert by_k[7]["in_window"] is False and by_k[10]["in_window"] is False, (by_k[7], by_k[10])
    assert by_k[0]["in_window"] is True, by_k[0]
    assert "KILLED" in cs["K1_verdict"], cs["K1_verdict"]
    pair_phases = [c["phase"] for c in cs["crossings"] if c["register"] == "pair"]
    assert min(pair_phases) < 0.1 and max(pair_phases) > 0.8, pair_phases   # the lock catches at every phase


def _main() -> int:
    tests = [test_atom_primitive, test_cascade_identities, test_relaxation_map, test_drivers_derived,
             test_sixth_wall_false_vacuum, test_off_beat_walls_clean, test_differential_meets_leak,
             test_record_extraction, test_laws_and_ledger, test_schedule_verdicts,
             test_signature_account, test_record_matches_plugin_schema, test_walls_page_route,
             test_fifth_triad_extraction, test_fifth_triad_verdict,
             test_sixth_triad_extraction, test_sixth_triad_verdict,
             test_account_stack_construct, test_account_stack_consistency,
             test_officers_exact_tiers, test_officers_theorem_and_verdict,
             test_conjecture_control, test_artifact_and_publish,
             test_comb_seats_anatomy, test_comb_phases_firing_law]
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
