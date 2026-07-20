#!/usr/bin/env python3
"""Tests for Holographic Relativity III — the Rule Space engine (daemon/rule_space.py, Phase A).

Pins (all MEASURED before pinning): the mirror group (110's family {110, 124, 137, 193} — complement(110)
= 137); the calibration ladder (204 identity · 51 blinker · 184 one-revolution · 90 = 3 revolutions ·
30 foam); rule 110 at 2^12 (τ 498, period 630, C 9.2943, s̄ = 3/7); H7 (110 foam at 2^10, the band peak
at ≥ 2^11); the family tops the 4096 spectrum; the record schema.

Run from the project root:  python ooi_network/tests/test_rule_space.py
"""

import importlib.util
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

from daemon import rule_space as RS  # noqa: E402


def _plugin():
    p = _REPO / "ooi_network" / "experiments" / "oxexp-rule-space" / "experiment.py"
    spec = importlib.util.spec_from_file_location("oxexp_rule_space_test", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.RuleSpaceExperiment()


def test_mirror_group():
    """The mirror/complement involutions and Rule 110's documented family: complement(110) = 137 (the
    fundamental through the 0,1 diode), mirror(110) = 124, mirror∘complement = 193."""
    f = RS.rule_family(110)
    assert f["family"] == [110, 124, 137, 193], f
    assert f["complement"] == 137 and f["mirror"] == 124 and f["mirror_complement"] == 193, f
    for r in (0, 30, 90, 110, 184, 255):                        # the involutions really are involutions
        assert RS.mirror_rule(RS.mirror_rule(r)) == r
        assert RS.complement_rule(RS.complement_rule(r)) == r


def test_rule_90_is_xor():
    """Rule 90 = left XOR right: from the single '1' the first ticks are the Sierpinski parity pattern."""
    r0 = RS.seed_row("single")
    r1 = RS.step(r0, 90)
    r2 = RS.step(r1, 90)
    assert r1 == (1 << 41) | (1 << 43), bin(r1)                 # tick 1: cells 41, 43
    assert r2 == (1 << 40) | (1 << 44), bin(r2)                 # tick 2: cells 40, 44 (the interior cancels)


def test_calibration_ladder():
    """The named rules behave: 204 identity (period 1, C 0); 51 the blinker (period 2, s̄ 1); 184 one ring
    revolution (period 84); 90 three revolutions (period 252); 0/255 frozen; 30 foam at 2^10."""
    o204 = RS.run_rule(204, 1024)
    assert o204["settled"] and o204["period"] == 1 and o204["s_bar"] == 0.0 and o204["C"] == 0.0, o204
    o51 = RS.run_rule(51, 1024)
    assert o51["settled"] and o51["period"] == 2 and o51["s_bar"] == 1.0, o51
    o184 = RS.run_rule(184, 1024)
    assert o184["settled"] and o184["period"] == 84, o184       # the traffic particle circulates the ring
    o90 = RS.run_rule(90, 1024)
    assert o90["settled"] and o90["period"] == 252, o90         # 3 × 84
    assert RS.run_rule(0, 1024)["period"] == 1 and RS.run_rule(255, 1024)["period"] == 1
    o30 = RS.run_rule(30, 1024)
    assert not o30["settled"] and o30["C"] == 0.0, o30          # foam within 2^10


def test_rule_110_at_2pow12():
    """The flagship, measured: at 2^12 rule 110 settles with τ = 498, period = 630, C = 9.2943 — and its
    surprise rate is EXACTLY 3/7 (the sevenths, flagged in the design)."""
    o = RS.run_rule(110, 4096)
    assert o["settled"] and o["transient"] == 498 and o["period"] == 630, o
    assert abs(o["C"] - 9.2943) < 0.01, o["C"]
    assert abs(o["s_bar"] - 3.0 / 7.0) < 1e-4, o["s_bar"]


def test_h7_window_relativity():
    """H7: the classification is window-relative — rule 110 reads as foam at ≤ 2^10 and as the band peak
    at ≥ 2^11 (its ring horizon = 498 + 630 = 1128)."""
    h = RS.h7_probe(110, budgets=[1024, 2048])
    p1, p2 = h["points"]
    assert not p1["settled"] and p1["C"] == 0.0, p1
    assert p2["settled"] and p2["C"] > 9.0, p2


def test_family_tops_the_band():
    """The 4096 spectrum: the top four of the band are exactly the 110 mirror family {110, 124, 137, 193}
    (all at C = 9.2943, period 630) — the Turing-complete class IS the band peak; H1 verdicts hold."""
    s = RS.sweep(4096)
    top4 = sorted(x["rule"] for x in s["top"][:4])
    assert top4 == [110, 124, 137, 193], top4
    assert all(x["period"] == 630 for x in s["top"][:4]), s["top"][:4]
    v = s["verdict_h1"]
    assert v["band_beats_frozen"] and v["band_beats_foam"], v


def test_88_true_units():
    """Phase B: the 256 rules fall into exactly 88 equivalence classes under the mirror group (the
    documented count). Coherence census at 2^12 from the single seed: 71/88 coherent — figure/ground
    exchange splits 17 classes; the 110 family stays coherent at the top of the band."""
    c = RS.classes(4096)
    assert c["n_classes"] == 88, c["n_classes"]
    assert c["n_coherent"] == 71, c["n_coherent"]
    top = c["classes"][0]
    assert top["class_id"] == 110 and top["coherent"] and abs(top["C_max"] - 9.2943) < 0.01, top


def test_diode_conjugacy_and_sevenths():
    """Phase B, the diode 110⊗137: the conjugacy run(c(R), ~s) = ~run(R, s) holds BIT-EXACTLY; the
    differential settles at the same horizon (τ 498, p 630); and the gap mean is 4/7 — the complement of
    s̄ = 3/7: figure and ground partition the sevenths (3/7 + 4/7 = 1)."""
    d = RS.diode(110, "complement", 4096)
    assert d["conjugacy_exact"] is True, d["conjugacy_exact"]
    df = d["differential"]
    assert df["settled"] and df["transient"] == 498 and df["period"] == 630, df
    assert abs(df["gap_mean"] - 4.0 / 7.0) < 0.001, df["gap_mean"]
    assert abs(d["a"]["C"] - 9.2943) < 0.01 and abs(d["b"]["C"] - 9.2943) < 0.01, (d["a"], d["b"])


def test_h8_directionality():
    """Phase B, H8 measured: the mirror pair is SYMMETRIC (|asym| < 0.05 — the co-operable partner); the
    mirror-complement is STRONGLY ONE-WAY (asym < −0.3 — the one-way operable dynamic); foam (30) and
    frozen (204) carry (almost) no channel either way."""
    dm = RS.diode(110, "mirror", 4096)
    assert abs(dm["h8"]["asym"]) < 0.05, dm["h8"]
    dmc = RS.diode(110, "mc", 4096)
    assert dmc["h8"]["asym"] < -0.3, dmc["h8"]
    d30 = RS.diode(110, 30, 4096)
    assert d30["h8"]["mi_ab"] < 0.4 and d30["h8"]["mi_ba"] < 0.4, d30["h8"]
    d204 = RS.diode(110, 204, 4096)
    assert d204["h8"]["mi_ab"] == 0.0 and d204["h8"]["mi_ba"] == 0.0, d204["h8"]


def test_ether_layered_decomposition():
    """Phase C, the ether clock: the settled orbit's EXACT layered symmetry. Rule 110:
    row(t+90) = rot(row(t), 60) exactly — the ring closure 84/gcd(60,84) = 7 gives 630 = 90 × 7 (the
    sevenths enter through the rotation geometry); capacity splits cell 6.49 + closure 2.81 bits.
    Rule 90: 252 = 126 × 2. Rule 184: 84 = 1 × 84 — pure ring closure (the traffic particle)."""
    e = RS.ether(110, 4096)
    assert e["settled"] and e["decomposition_exact"], e
    assert e["quasi_period"] == 90 and e["rot_total"] == 60, e
    assert e["ring_closure"] == 7 and e["ring_closure_geometric"] == 7, e
    assert abs(e["cell_bits"] - 6.4919) < 0.001 and abs(e["closure_bits"] - 2.8074) < 0.001, e
    e90 = RS.ether(90, 4096)
    assert e90["quasi_period"] == 126 and e90["ring_closure"] == 2 and e90["decomposition_exact"], e90
    e184 = RS.ether(184, 4096)
    assert e184["quasi_period"] == 1 and e184["ring_closure"] == 84 and e184["decomposition_exact"], e184


def test_drift_alphabet_thirds():
    """Phase C: rule 110's glider drift alphabet measures in THIRDS — the top velocity peaks are
    {+1/3, 0, −2/3} (relative speeds include exactly 1). The raw slip-triple form is not what appears;
    the thirds are the triadic division of the unit velocity (flagged in the design)."""
    e = RS.ether(110, 4096)
    vels = sorted(d["velocity"] for d in e["drift_alphabet"])
    assert vels == [-0.6667, 0.0, 0.3333], vels


def test_perimeter_wall_and_foam_gate():
    """Phase C, H5: the space-elongated shapes hit the WALL (6×4, 8×3, 8×2 blind — the directional
    confinement reproduced; 2×12 carries the max); the linear perimeter correlation is partial
    (r = 0.559 — reported, below the channel's 0.82); FOAM IS GATED: rule 30 (unsettled) admits no
    shape — decorrelation is not verified structure."""
    p = RS.perimeter_law(110, 4096)
    assert p["n_admissible"] == 5, p["n_admissible"]
    blind = {(s["N"], s["K"]) for s in p["shapes"] if not s["admissible"]}
    assert blind == {(6, 4), (8, 3), (8, 2)}, blind
    top = max(p["shapes"], key=lambda s: s["capacity_bits"])
    assert (top["N"], top["K"]) == (2, 12), top
    assert abs(p["perimeter_capacity_r"] - 0.559) < 0.01, p["perimeter_capacity_r"]
    p30 = RS.perimeter_law(30, 4096)
    assert p30["n_admissible"] == 0, p30["n_admissible"]


def test_migration_class_iv_signature():
    """Phase C, H7 over all 256: EXACTLY SIX rules migrate across 2^8..2^13 — the 110 family
    {110, 124, 137, 193} plus {109, 182}: window-relativity is a Class-IV signature. Rule 110 reads
    foam, foam, foam, band, band, band."""
    m = RS.migration()
    assert m["n_migrating"] == 6, m["n_migrating"]
    assert m["migrators"] == [109, 110, 124, 137, 182, 193], m["migrators"]
    assert m["r110_readings"] == ["foam", "foam", "foam", "band", "band", "band"], m["r110_readings"]


def test_e_band_h6():
    """Phase D, H6 measured: the E-band [0.17, 0.25] census contains EXACTLY six rules — the 110 family
    {110, 124, 137, 193} at E* = 0.2432 ≈ ¼ (the surprise quantum — the cost of existence) plus the
    {163, 177} pair; the settled median residual is ~0.004 (~60× lower); the census counts hold."""
    e = RS.e_band()
    assert e["e_band_rules"] == [110, 124, 137, 163, 177, 193], e["e_band_rules"]
    v = e["verdict_h6"]
    assert v["family_in_band"] is True, v
    assert abs(v["E110"] - 0.24316) < 1e-4, v["E110"]
    assert v["vs_quarter_pct"] < 3.0, v["vs_quarter_pct"]
    assert e["band_E_median"] < 0.01, e["band_E_median"]
    assert e["counts"] == {"band": 169, "frozen": 76, "foam": 11}, e["counts"]


def test_impedance_spectrum():
    """Phase D, the GROW/OPERATE impedance Z = horizon/capacity: the 110 family pays ≈ 121 ticks per
    verified bit (~9× the band median ≈ 13); the cheapest agreement is rule 1 at Z = 2; the 4/3 plane
    ratio does not appear (reported, held)."""
    e = RS.e_band()
    im = e["impedance"]
    assert abs(im["Z110"] - 121.36) < 0.1, im["Z110"]
    assert im["min"]["rule"] == 1 and abs(im["min"]["Z"] - 2.0) < 0.01, im["min"]
    assert 10 <= im["band_median_Z"] <= 20, im["band_median_Z"]
    assert im["four_thirds_found"] is False, im


def test_artifact_manifest_and_publish():
    """Phase D, the reproducible artifact: 256 compact rows; the manifest kind is rule_space_dataset;
    the publish path never raises (the dummy-node simulated push locally)."""
    from daemon import ckan_publish
    e = RS.e_band()
    rows = RS.artifact_rows(e)
    assert len(rows) == 256 and rows[110]["E_star"] == e["verdict_h6"]["E110"], rows[110]
    m = ckan_publish.build_rule_space_manifest("test-exp", "rule-space", rows)
    assert m["kind"] == "rule_space_dataset" and m["count"] == 256, (m["kind"], m["count"])
    res = ckan_publish.publish_rule_space("test-exp", "rule-space", rows)
    assert isinstance(res, dict) and res, res


def test_trust_ladder():
    """Phase E, the ensemble battery (H9–H12), all measured. H12: blind aggregate 2.25 · verify 1.5 (v=1)
    / 1.125 (v=2 — the collapse toward ≤1) · believe ≈ 2.23 (~99% of blind). H11: the write-back IS
    knowledge — know converges (~0.043) while perceive never does (~0.645); delegating A to the defector
    fragments the account (0.99 vs A-local 0.023). H10: blind faith learns the consistent lie FLUENTLY
    (false-knowledge ~0.97, never caught) — total exposure with an unconfirmed source inside the
    perimeter. H9: BELIEVING is the Pareto policy — catches the defector (E-marked, false-knowledge 0)
    at near-blind throughput."""
    t = RS.trust_ladder(1024)
    h12 = t["verdict_h12"]
    assert abs(h12["blind_aggregate"] - 2.25) < 1e-6, h12
    assert abs(h12["verify_aggregate"] - 1.5) < 1e-6, h12
    assert abs(h12["verify_v2_aggregate"] - 1.125) < 1e-6, h12
    assert h12["believe_aggregate"] > 2.2, h12
    h11 = t["verdict_h11"]
    assert h11["know_error"] < 0.05 and h11["perceive_error"] > 0.6, h11
    assert h11["know_converges"] is True, h11
    assert h11["A_local_honest_error"] < 0.05 and h11["A_delegated_honest_error"] > 0.9, h11
    h9 = t["verdict_h9_h10"]
    assert h9["blind_false_knowledge"] > 0.9 and h9["blind_caught"] is False, h9
    assert h9["believe_false_knowledge"] == 0.0 and h9["believe_caught"] is True, h9
    assert h9["believe_aggregate_under_defection"] > 2.2, h9
    assert h9["verify_caught"] is True, h9


def test_record_matches_plugin_schema():
    """record_for(sweep) validates against the oxexp-rule-space schema."""
    e = _plugin()
    s = RS.sweep(1024, rules=list(RS.CALIBRATION))
    rec = RS.record_for(5, s)
    ok, err = e.validate(rec, [])
    assert ok, err
    assert e.record_key(rec) == 5


def test_narrative_gallery():
    """The gallery figures exist (valid PNGs at the pinned dimensions) and the page leads with them:
    the story card, the three /atlas/asset embeds, and the verify anchors onto the instrument cards.
    Dimensions pin the renderer's geometry (the disc 1400², the triptych 1242×552, the atlas 1508²)."""
    import struct
    figdir = _REPO / "ooi_network" / "client" / "causal" / "figures"
    expected = {"rule-space-seven-arms.png": (1400, 1400),
                "rule-space-diode.png": (1242, 552),
                "rule-space-atlas-256.png": (1508, 1508)}
    for name, (w, h) in expected.items():
        data = (figdir / name).read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n", name
        gw, gh = struct.unpack(">II", data[16:24])
        assert (gw, gh) == (w, h), (name, gw, gh)
    page = (_REPO / "ooi_network" / "client" / "causal" / "rule-space.html").read_text(encoding="utf-8")
    for name in expected:
        assert ("/atlas/asset?path=ooi_network/client/causal/figures/" + name) in page, name
    assert 'class="card story"' in page
    for anchor in ('id="card-spec"', 'id="card-dio"', 'id="card-deep"', 'id="card-eband"',
                   'href="#card-deep"', 'href="#card-dio"', 'href="#card-spec"', 'href="#card-eband"'):
        assert anchor in page, anchor


def _main() -> int:
    tests = [test_mirror_group, test_rule_90_is_xor, test_calibration_ladder, test_rule_110_at_2pow12,
             test_h7_window_relativity, test_family_tops_the_band, test_88_true_units,
             test_diode_conjugacy_and_sevenths, test_h8_directionality, test_ether_layered_decomposition,
             test_drift_alphabet_thirds, test_perimeter_wall_and_foam_gate,
             test_migration_class_iv_signature, test_e_band_h6, test_impedance_spectrum,
             test_artifact_manifest_and_publish, test_trust_ladder, test_record_matches_plugin_schema,
             test_narrative_gallery]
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
