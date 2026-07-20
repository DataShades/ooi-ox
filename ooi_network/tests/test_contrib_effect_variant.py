#!/usr/bin/env python3
"""Tests for the first CONTRIB experiment — contrib-effect-variant (starl3n; W0 + W1).

Pins (per the contributor's design doc, hypotheses stated before measurement): the discovery +
provenance block; W0's exact geometry (both configurations invert the regime: P = −6.543181 and
√5 − √10 = −0.926195; the crossings; the x = 5/3 landing; the 99/100 ray intersection; the
weight-2 necklace; the (1/3)(3/4) = 1/4 identity); W1's exact cascade ledger (O/C propagation;
devs +1,+1,−2,0,0 net ZERO; settle at 03; the one-state lag; the denied 05 = the origin's own
row); the record schema; the contrib publish manifest.

Run from the project root:  python ooi_network/tests/test_contrib_effect_variant.py
"""

import math
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

import experiments                                    # noqa: E402


def _plugin():
    cls = experiments.get("effect-variant")
    assert cls is not None, "contrib-effect-variant not discovered"
    return cls


def test_discovery_and_provenance():
    """The contrib folder is discovered, fail-closed rules passed, and the manifest carries the
    provenance block (contributor starl3n; the canon statement)."""
    cls = _plugin()
    assert cls.contrib is True and cls.contributor == "starl3n", cls
    m = cls().manifest()
    c = m["contrib"]
    assert c["contributor"] == "starl3n", c
    assert "starl3n-effect-variant-design.md" in c["provenance"], c
    assert "not part of OOI canon" in c["canon_statement"], c


def test_w0_effect_configuration():
    """The effect figure: legs² 10/20/26 (the first = the |E| sum 10 vs the origin's 21);
    T 12.733433 > D 11.045361 → P = −6.543181 (inverted); the orthogonal crossing
    (3.12418, 0.284016); the 2/3 ray meets it at exactly (2.97, 1.98) = t 99/100."""
    e = _plugin().ENGINE.primitive()["effect"]
    assert e["legs_squared"] == [10.0, 20.0, 26.0], e["legs_squared"]
    assert e["abs_E_sum"] == 10 and e["abs_E_sum_origin"] == 21, e
    assert abs(e["T"] - 12.733433) < 1e-5 and abs(e["D"] - 11.045361) < 1e-5, e
    assert e["regime_inverted"] is True and abs(e["P"] - (-6.543181)) < 1e-5, e
    o = e["orthogonal"]
    assert abs(o["crossing"][0] - 3.12418) < 1e-5 and abs(o["crossing"][1] - 0.284016) < 1e-5, o
    assert o["crossing_exact"] == ["7623/2440", "693/2440"], o
    r = e["ray"]
    assert r["intersection_exact"] == ["297/100", "99/50"] and r["t_exact"] == "99/100", r
    assert abs(r["overshoot"] - math.sqrt(13) / 100) < 1e-5, r    # stored 6-dp rounded


def test_w0_compact_configuration():
    """The compact figure: legs √10 · 2 · √2; D = 2√2.5 = √10 = the first leg (exact);
    P = √5 − √10 = −0.926195; the perpendicular from (1,2) (the vertical-leg midpoint) crosses
    the dyadic ON its endpoint and lands at exactly x = 5/3; the ⊥ segment = the dyadic length."""
    c = _plugin().ENGINE.primitive()["compact"]
    assert c["legs_squared"] == [10.0, 4.0, 2.0], c["legs_squared"]
    assert c["abs_E_sum"] == 3 and c["walled_at"] == 3 and c["axis_row"] == 4, c
    assert c["regime_inverted"] is True, c
    assert abs(c["P_closed_value"] - (math.sqrt(5) - math.sqrt(10))) < 1e-6, c
    assert c["D_equals_first_leg"] is True, c
    o = c["orthogonal"]
    assert o["crossing_is_endpoint"] is True and o["crossing"] == [1.5, 0.5], o
    assert o["from_is_vertical_leg_midpoint"] is True, o
    assert o["landing_exact"] == "5/3", o
    assert o["perp_equals_dyadic_length"] is True, o
    assert abs(o["tail_length"] - math.sqrt(10) / 6) < 1e-5, o    # stored 6-dp rounded


def test_w0_necklace_and_identity():
    """The weight-2 necklace (011 → 110 → 101, constant weight 2) and the conversion identity
    (1/3)·(3/4) = 1/4 — exact."""
    p = _plugin().ENGINE.primitive()
    n = p["necklace"]
    assert n["rotations"] == [[0, 1, 1], [1, 1, 0], [1, 0, 1]], n
    assert n["weights"] == [2, 2, 2], n
    ci = p["conversion_identity"]
    assert ci["exact"] == "1/4" and ci["equals_quarter"] is True, ci


def test_w1_walled_cascade():
    """W1: the O/C propagation is exact at every state; the E-book devs are +1,+1,−2,0,0 (net
    ZERO — the boot borrows +2 and repays −2); the sums settle to 1 from state 03; from state 03
    the given cascade is the free recurrence delayed one state; the DENIED next state is
    (−5,−5,11) — the origin's own 05; the necklace walk realises 011 → 110 with 101 absent (the
    open W6 step). The compact cascade is HELD (O/C not given)."""
    eng = _plugin().ENGINE
    c = eng.cascade("effect")
    assert c["oc_propagation_exact"] is True, c
    assert c["e_deviations"] == [1, 1, -2, 0, 0] and c["net_e_deviation"] == 0, c
    assert c["row_sums"] == [2, 2, -1, 1, 1] and c["settle_state"] == 3, c
    assert c["lag_from_state"] == 3 and c["lag_holds"] is True, c
    assert c["denied_next"] == [-5, -5, 11] and c["denied_is_origin_05"] is True, c
    nw = c["necklace_walk"]
    assert nw["state_00_is_dark_011"] and nw["state_01_is_visible_110"], nw
    assert nw["third_rotation_101_present"] is False, nw
    assert c["denied_origin_row"] == 5, c
    try:
        eng.cascade("nonsense")
        assert False, "unknown config should raise"
    except ValueError:
        pass


def test_w1_third_wall_compact():
    """W1, the THIRD WALL (the thick present — GIVEN 2026-07-05; the cascade that renders the
    compact figure): conservation is EXACT at every state (sums 1,1,1,1 — no boot anomaly; every
    state at the conjecture's own weight 1); the O-propagation is exact; the single anomaly is C
    HELD at state 01 (the held bit moves with the wall: C at the 3rd, E at the 4th); the E-books
    are exact everywhere (devs all 0, net 0); the DENIED next is (−1,−1,3) — the ORIGIN'S 03 row;
    the E column IS the compact figure's registers; the initiation-weight ladder reads
    origin 0 / third 1 / fourth 2."""
    eng = _plugin().ENGINE
    c = eng.cascade("compact")
    assert c["held"] is False, c
    assert c["given"] == [[0, 0, 1], [1, 0, 0], [0, 0, 1], [1, 1, -1]], c["given"]
    assert c["row_sums"] == [1, 1, 1, 1] and c["conservation_exact_everywhere"] is True, c
    assert c["settle_state"] == 0, c
    assert c["o_propagation_exact"] is True and c["c_held_at_01"] is True, c
    assert c["e_deviations"] == [0, 0, 0, 0] and c["net_e_deviation"] == 0, c
    assert c["denied_next"] == [-1, -1, 3] and c["denied_origin_row"] == 3, c
    assert c["denied_is_origin_05"] is False, c
    assert c["renders_figure"] is True, c
    lad = c["initiation_weight_ladder"]
    assert (lad["origin"], lad["third_wall"], lad["fourth_wall"]) == (0, 1, 2), lad
    assert [0, 1] in c["origin_touch_points"] and [2, 2] in c["origin_touch_points"], c
    rec = eng.record_for(7, c)
    p = _plugin()()
    ok, err = p.validate(rec, [])
    assert ok, err
    assert rec["lag_from_state"] == -1 and rec["denied_origin_row"] == 3, rec


def test_record_schema_and_key():
    """record_for(cascade) validates against the plugin schema; the key is the seq."""
    cls = _plugin()
    p = cls()
    out = cls.ENGINE.cascade("effect")
    rec = cls.ENGINE.record_for(3, out)
    ok, err = p.validate(rec, [])
    assert ok, err
    assert p.record_key(rec) == 3
    assert rec["denied_next"] == "-5,-5,11" and rec["denied_is_origin_05"] == "true", rec


def test_capture_route_points_at_the_contrib_page():
    """The console's 'open' link must land on /contrib/effect-variant, NOT the slot-capture flow
    (an open-ended plugin has no next free slot — the default /capture route fails with 'the day
    is complete'; found on the first dev.opendata.ai deploy)."""
    p = _plugin()()
    route = p.capture_route("exp_test1234")
    assert route.startswith("/contrib/effect-variant"), route
    assert "exp_test1234" in route, route


def test_contrib_publish_manifest():
    """The contrib publish manifest carries kind=contrib_dataset + the contributor + the canon
    statement (dummy-node path — never raises)."""
    from daemon import ckan_publish
    m = ckan_publish.build_contrib_manifest("exp_test", "effect-variant",
                                            [{"seq": 0, "config": "effect"}], "starl3n",
                                            title="t")
    assert m["kind"] == "contrib_dataset" and m["contributor"] == "starl3n", m
    assert "not part of OOI canon" in m["canon_statement"], m
    out = ckan_publish.publish_contrib("exp_test", "effect-variant",
                                       [{"seq": 0, "config": "effect"}], "starl3n")
    assert isinstance(out, dict) and out, out


def _main() -> int:
    tests = [test_discovery_and_provenance, test_w0_effect_configuration,
             test_w0_compact_configuration, test_w0_necklace_and_identity,
             test_w1_walled_cascade, test_w1_third_wall_compact, test_record_schema_and_key,
             test_capture_route_points_at_the_contrib_page, test_contrib_publish_manifest]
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
