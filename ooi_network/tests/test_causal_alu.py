#!/usr/bin/env python3
"""
Tests for oxexp-causal-set — Causal ALU, Stage 1 (Alpha 9).

Spec: docs/oxexp-causal-set-design.md.  Stage 1 proves the network resolves the
four logic operations geometrically — the result emerges from which physical
REGIME the operation triad settles into (unit/dyadic/triadic/quadratic), read via a
fixed (operator, regime) lookup — never from a boolean/arithmetic of the operands.

Covers:
  * the causal_set engine: registered (Z=500), drag deterministic + 0–F,
  * the four truth tables resolved through regimes,
  * AND(1,1) → Triadic Closure (no rupture); XOR(1,1) → Quadratic saturation →
    bounded rupture → 0 with a sheared_membrane_hash (the CKAN proof witness),
  * the plugin: discovery, physics_engine, settings schema.

All pure / offline (constructs the crypto primitives in-process). Run from root:
    python ooi_network/tests/test_causal_alu.py
Exit code 0 = all pass, 1 = failure.
"""

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

import experiments                                          # noqa: E402
from daemon import causal_alu                               # noqa: E402
from daemon import causal_ledger as cl                      # noqa: E402
from daemon import ckan_publish                             # noqa: E402
from daemon import engines                                  # noqa: E402
from daemon import experiment_registry as registry          # noqa: E402
from daemon.crypto_core import (                            # noqa: E402
    calculate_causal_set_drag, calculate_drag_coefficient, _DRAG_FUNCS,
)

_HEX = set("0123456789ABCDEF")
_SEED = "TEST_GENESIS_SEED"


def _r(op, *bits) -> int:
    return causal_alu.resolve(op, list(bits))["result"]


# ── The causal_set engine ────────────────────────────────────────────────────

def test_causal_set_engine_registered():
    assert engines.is_valid("causal_set")
    assert engines.z_of("causal_set") == 500
    assert "causal_set" in _DRAG_FUNCS
    # _DRAG_FUNCS keys must stay in lockstep with the engine registry.
    assert set(_DRAG_FUNCS) == set(engines.ENGINE_NAMES)


def test_causal_set_drag_deterministic_and_hex():
    h = 0x0123456789ABCDEF
    d = calculate_causal_set_drag(h)
    assert d == calculate_causal_set_drag(h), "drag must be deterministic"
    assert d in _HEX
    # the dispatch path returns the same engine's digit
    assert calculate_drag_coefficient(1234, h, "causal_set") in _HEX


# ── Stage 1 truth tables (resolved through regimes) ──────────────────────────

def test_and_truth_table():
    assert _r("AND", 0, 0) == 0
    assert _r("AND", 1, 0) == 0
    assert _r("AND", 0, 1) == 0
    assert _r("AND", 1, 1) == 1


def test_or_truth_table():
    assert _r("OR", 0, 0) == 0
    assert _r("OR", 1, 0) == 1
    assert _r("OR", 0, 1) == 1
    assert _r("OR", 1, 1) == 1


def test_xor_truth_table():
    assert _r("XOR", 0, 0) == 0
    assert _r("XOR", 1, 0) == 1
    assert _r("XOR", 0, 1) == 1
    assert _r("XOR", 1, 1) == 0


def test_not_truth_table():
    assert _r("NOT", 0) == 1
    assert _r("NOT", 1) == 0


# ── Regime mechanics (the geometric resolution) ──────────────────────────────

def test_and_one_one_closes_triad_without_rupture():
    out = causal_alu.resolve("AND", [1, 1])
    assert out["regime"] == "triadic", out
    assert out["result"] == 1
    assert out["sheared_membrane_hash"] is None


def test_xor_one_one_saturates_and_ruptures_to_zero():
    out = causal_alu.resolve("XOR", [1, 1])
    assert out["regime"] == "quadratic", out          # the exhaust valve fired
    assert out["result"] == 0
    assert out["sheared_membrane_hash"] and len(out["sheared_membrane_hash"]) >= 16


def test_single_claim_is_dyadic():
    for op in ("OR", "XOR"):
        out = causal_alu.resolve(op, [1, 0])
        assert out["regime"] == "dyadic", (op, out)
        assert out["result"] == 1


def test_no_claim_is_unit():
    out = causal_alu.resolve("AND", [0, 0])
    assert out["regime"] == "unit"
    assert out["result"] == 0


def test_unknown_operator_raises():
    raised = False
    try:
        causal_alu.resolve("NAND", [1, 1])
    except ValueError:
        raised = True
    assert raised


# ── The plugin ───────────────────────────────────────────────────────────────

def test_plugin_discovery_and_settings():
    cls = experiments.get("causal_set")
    assert cls is not None, "oxexp-causal-set must be discovered"
    p = cls()
    assert p.physics_engine == "causal_set"
    names = {s.name for s in p.settings_schema()}
    assert {"stage", "max_operand", "cycle_size"} <= names
    # the schema is advertised in the manifest (drives the experimenter console)
    assert any(s["name"] == "stage" for s in p.manifest()["settings"])


# ── Stage 2 — arithmetic (endothermic scaling) ───────────────────────────────

def test_ops_for_stage_gating():
    assert causal_alu.ops_for_stage("logic") == {"AND", "OR", "NOT", "XOR"}
    arith = causal_alu.ops_for_stage("arithmetic")
    assert {"ADD", "MUL"} <= arith and {"AND", "XOR"} <= arith
    # an unknown stage falls back to logic-only — arithmetic does not leak in
    assert "ADD" not in causal_alu.ops_for_stage("bogus")


def test_addition_accumulates_unit_mass():
    assert causal_alu.resolve("ADD", [2, 1])["result"] == 3
    assert causal_alu.resolve("ADD", [0, 0])["result"] == 0
    out = causal_alu.resolve("ADD", [5, 4])
    assert out["result"] == 9 and out["regime"] == "unit"
    assert out["sheared_membrane_hash"] is None


def test_multiplication_compounds_unit_mass():
    assert causal_alu.resolve("MUL", [3, 4])["result"] == 12
    assert causal_alu.resolve("MUL", [2, 3])["result"] == 6
    assert causal_alu.resolve("MUL", [7, 1])["result"] == 7
    # a zero operand annihilates the product (emergent — no operand multiply)
    assert causal_alu.resolve("MUL", [0, 5])["result"] == 0


# ── Stage 3 — differential (excision: subtraction & division) ────────────────

def test_differential_stage_gating():
    diff = causal_alu.ops_for_stage("differential")
    assert {"SUB", "DIV"} <= diff                  # the new differential ops
    assert {"ADD", "MUL"} <= diff and {"AND", "XOR"} <= diff   # cumulative (design §9)
    # differential ops do not leak into the earlier stages
    assert "SUB" not in causal_alu.ops_for_stage("arithmetic")
    assert "DIV" not in causal_alu.ops_for_stage("logic")


def test_subtraction_excises_mass():
    out = causal_alu.resolve("SUB", [5, 3])
    assert out["result"] == 2 and out["regime"] == "triadic"   # 5 − 3, mass ejected
    assert out["sheared_membrane_hash"] is None
    assert causal_alu.resolve("SUB", [3, 3])["result"] == 0     # exact excision → baseline
    assert causal_alu.resolve("SUB", [3, 3])["regime"] == "unit"
    assert causal_alu.resolve("SUB", [2, 0])["result"] == 2     # nothing excised


def test_subtraction_over_excision_ruptures_to_zero():
    # excising more mass than exists tears past genesis → bounded rupture → 0
    out = causal_alu.resolve("SUB", [3, 5])
    assert out["result"] == 0 and out["regime"] == "quadratic"
    assert out["sheared_membrane_hash"] and len(out["sheared_membrane_hash"]) >= 16


def test_division_is_repeated_excision():
    assert causal_alu.resolve("DIV", [6, 2])["result"] == 3
    assert causal_alu.resolve("DIV", [7, 2])["result"] == 3     # remainder discarded
    assert causal_alu.resolve("DIV", [5, 1])["result"] == 5
    out = causal_alu.resolve("DIV", [2, 3])                     # cannot excise one group
    assert out["result"] == 0 and out["regime"] == "unit"
    assert out["sheared_membrane_hash"] is None


def test_division_by_zero_ruptures():
    out = causal_alu.resolve("DIV", [6, 0])
    assert out["result"] == 0 and out["regime"] == "quadratic"  # div-by-zero → instant rupture
    assert out["sheared_membrane_hash"] and len(out["sheared_membrane_hash"]) >= 16


def test_differential_is_deterministic():
    # same operands → identical regime/result/witness (reproducible CKAN proof)
    a = causal_alu.resolve("SUB", [3, 5])
    b = causal_alu.resolve("SUB", [3, 5])
    assert a["result"] == b["result"] and a["regime"] == b["regime"]
    assert a["sheared_membrane_hash"] == b["sheared_membrane_hash"]


def test_differential_emits_remainder():
    # Alpha 10: the residue is surfaced (additive field) for oxexp-causal-history —
    # a mod b for DIV, the over-excision deficit for SUB, 0 otherwise.
    assert causal_alu.resolve("DIV", [7, 2])["remainder"] == 1
    assert causal_alu.resolve("DIV", [6, 2])["remainder"] == 0
    assert causal_alu.resolve("DIV", [2, 3])["remainder"] == 2      # 2 mod 3
    assert causal_alu.resolve("DIV", [6, 0])["remainder"] == 0      # div-by-zero
    assert causal_alu.resolve("SUB", [5, 3])["remainder"] == 0
    assert causal_alu.resolve("SUB", [3, 5])["remainder"] == 2      # over-excision deficit
    assert causal_alu.resolve("ADD", [2, 1])["remainder"] == 0      # no residue for arithmetic
    assert causal_alu.resolve("AND", [1, 1])["remainder"] == 0      # nor logic


# ── Ring 0 — the FDV agreement-witness (the XOR minimum) ─────────────────────

def test_xor_agreement_and_collision_both_carry_fdv_witness():
    """Before Ring 0 only a RUPTURE carried a witness; a coherent AGREEMENT (a Shared
    Hub) had witness=None, so its causal-history address bound an empty witness and was
    forgeable. Now every regime that traversed work emits a settle witness, so the
    agreement is honestly FDV-verifiable — not just the shear."""
    from daemon import causal_history as ch

    agree = causal_alu.resolve("XOR", [1, 0])      # dyadic agreement → 1 (a Shared Hub)
    collide = causal_alu.resolve("XOR", [1, 1])     # quadratic collision → 0 (sheared)
    assert agree["regime"] == "dyadic" and agree["result"] == 1
    assert collide["regime"] == "quadratic" and collide["result"] == 0

    # (a) BOTH the agreement and the shear carry a non-empty, distinct witness.
    assert agree["witness"], "the dyadic AGREEMENT must carry a settle witness"
    assert collide["witness"], "the quadratic collision must carry a witness"
    assert agree["witness"] != collide["witness"]
    assert collide["witness"] == collide["sheared_membrane_hash"]   # shear = the sheared coord
    assert agree["sheared_membrane_hash"] is None                   # clean agreement: no shear
    # the unit regime did no traversal → witness-light (not a knowledge node)
    assert causal_alu.resolve("XOR", [0, 0])["witness"] is None

    # (b) deterministic re-arrival — re-resolving yields the identical witness.
    assert causal_alu.resolve("XOR", [1, 0])["witness"] == agree["witness"]
    assert causal_alu.resolve("XOR", [1, 1])["witness"] == collide["witness"]

    # (c) FDV: each addressed node re-arrives ("2 locks 1"), INCLUDING the agreement.
    for out in (agree, collide):
        node = ch.addressed_node([], {**out, "seq": 0}, "exp_x")
        assert node["witness"], "the agreement node binds a real witness, not ''"
        assert ch.verify_delta([], node)["verified"], out["regime"]

    # (d) tampering breaks re-arrival — the agreement is now honest, not assumed.
    node = ch.addressed_node([], {**agree, "seq": 0}, "exp_x")
    assert not ch.verify_delta([], {**node, "result": node["result"] + 1})["verified"]
    assert not ch.verify_delta([], {**node, "witness": "deadbeefdeadbeef"})["verified"]


def test_arithmetic_and_differential_agreements_carry_fdv_witness():
    """Ring 1 — extend the settle witness to ADD/MUL/SUB/DIV: a coherent arithmetic or
    differential AGREEMENT now carries a witness (FDV-verifiable), not only a rupture."""
    from daemon import causal_history as ch

    for op, operands, expect in [("ADD", [2, 1], 3), ("MUL", [2, 3], 6),
                                 ("SUB", [5, 3], 2), ("DIV", [6, 2], 3)]:
        out = causal_alu.resolve(op, operands)
        assert out["result"] == expect, (op, operands, out)
        assert out["witness"], f"{op}{operands} agreement must carry a settle witness"
        assert out["sheared_membrane_hash"] is None                 # a clean agreement: no shear
        assert causal_alu.resolve(op, operands)["witness"] == out["witness"]   # deterministic
        node = ch.addressed_node([], {**out, "seq": 0}, "exp_x")
        assert node["witness"] and ch.verify_delta([], node)["verified"], (op, operands)
        # tampering the result must break re-arrival
        assert not ch.verify_delta([], {**node, "result": node["result"] + 1})["verified"]

    # a no-traversal settle stays witness-light (ADD of nothing → not a knowledge node)
    assert causal_alu.resolve("ADD", [0, 0])["witness"] is None
    # a rupture's witness is the sheared membrane (over-excision)
    over = causal_alu.resolve("SUB", [3, 5])
    assert over["regime"] == "quadratic" and over["witness"] == over["sheared_membrane_hash"]


def test_claim_layer_is_path_dependent_by_lineage():
    """Ring 2 — operands are Claims; the result-claim is CONFINED by their lineage (path-
    dependent), while the truth tables (resolve) stay invariant ('a primitive confined by
    claims, squeezed if false')."""
    Claim = causal_alu.Claim

    # the physical primitive is UNCHANGED — claim() values match the truth tables.
    assert causal_alu.claim("XOR", [1, 1]).value == 0
    assert causal_alu.claim("AND", [1, 1]).value == 1
    assert causal_alu.claim("MUL", [6, 4]).value == 24

    # two different '6' claims (different lineage) → distinct result claims, SAME value.
    six_a = Claim(6, "aaaaaaaaaaaa", "triadic", "wit_a", "state")
    six_b = Claim(6, "bbbbbbbbbbbb", "triadic", "wit_b", "state")
    ra = causal_alu.claim("MUL", [six_a, 4])
    rb = causal_alu.claim("MUL", [six_b, 4])
    assert ra.value == rb.value == 24              # same primitive result
    assert ra.address != rb.address                # different lineage → different claim
    assert ra.witness != rb.witness                # the witness is confined by lineage
    assert causal_alu.claim("MUL", [six_a, 4]).address == ra.address   # deterministic

    # state inheritance: all-state → state; any hypothetical (a bare literal) → hypothetical.
    four_state = Claim(4, "cccccccccccc", "unit", "w4", "state")
    assert causal_alu.claim("MUL", [six_a, four_state]).state == "state"
    assert causal_alu.claim("MUL", [six_a, 4]).state == "hypothetical"      # bare 4
    assert causal_alu.claim("AND", [1, 1]).state == "hypothetical"          # bare literals

    # squeeze-if-false: a false-lineage operand yields a NON-matching result claim.
    forged_six = Claim(6, "ffffffffffff", "triadic", "wit_a", "state")
    assert causal_alu.claim("MUL", [forged_six, 4]).address != ra.address


def test_potentiation_and_admission_grow_then_verify():
    """Ring 3 — a hypothetical is GROWN into a statement of state by REAL computation (VDF /
    the active substrate B), and FDV (the stationary readout A) admits only grown states.
    'Grow then verify' — built from first COMPUTATIONS, not first principles."""
    pot, adm = causal_alu.potentiate, causal_alu.admit

    # a bare literal is a hypothetical — REFUSED by FDV until grown.
    six_h = causal_alu.literal_claim(6)
    assert six_h.state == "hypothetical" and six_h.witness is None
    assert adm(six_h) is False, "a hypothetical must not be FDV-admitted"

    # potentiate GROWS it — real computation settles a witnessed state coordinate (the PoW).
    six_s = pot(six_h)
    assert six_s.state == "state", "potentiation yields a statement of state"
    assert six_s.witness is not None, "the grown state carries a proof-of-computation witness"
    assert six_s.value == 6 and six_s.address == six_h.address, "value + identity preserved"
    assert adm(six_s) is True, "a grown state IS FDV-admissible"

    # NOT stubbed: the witness depends on what was computed (6 grows differently from 7).
    assert pot(causal_alu.literal_claim(7)).witness != six_s.witness
    # deterministic + idempotent.
    assert pot(causal_alu.literal_claim(6)).witness == six_s.witness
    assert pot(six_s) == six_s, "potentiation is idempotent on a state"

    # 0 is the non-existence baseline — grown by the empty computation (witness-light).
    zero_s = pot(causal_alu.literal_claim(0))
    assert zero_s.state == "state" and zero_s.witness is None

    # the admission, operationally: resolve_admitted ROUTES hypotheticals to VDF first, so the
    # result is an admissible state — where bare claim() over literals is a hypothetical.
    bare = causal_alu.claim("MUL", [6, 4])
    admitted = causal_alu.resolve_admitted("MUL", [6, 4])
    assert bare.value == admitted.value == 24
    assert adm(bare) is False, "MUL over bare hypotheticals is not admissible"
    assert adm(admitted) is True, "MUL over grown operands IS admissible (grow then verify)"


def test_knowledge_typing_against_the_horizon():
    """Ring 4 — a claim types as hypothesis (un-grown), knowledge (a grown state within the 110
    determinism horizon = a verified Shared Hub), or conjecture (a grown state beyond it = the
    free / bifurcation zone)."""
    Claim = causal_alu.Claim
    kt = causal_alu.knowledge_type

    # un-grown -> hypothesis (a bare compute, or a bare literal)
    assert kt(causal_alu.literal_claim(24)) == "hypothesis"
    assert kt(causal_alu.claim("MUL", [6, 4])) == "hypothesis"

    # grown within the horizon -> knowledge
    assert kt(causal_alu.resolve_admitted("MUL", [6, 4])) == "knowledge"     # 24 <= 110
    assert kt(Claim(110, "abc", "unit", "w", "state")) == "knowledge"        # the horizon itself

    # grown but beyond the horizon -> conjecture (free, not determined)
    assert kt(Claim(111, "abc", "unit", "w", "state")) == "conjecture"       # 111 > 110
    assert kt(causal_alu.resolve_admitted("MUL", [12, 12])) == "conjecture"  # 144 > 110


# ── Integration layer — cycle completion + simulated CKAN proof + ledger ─────

def test_genesis_sets_plugin_settings_and_cycle_completes():
    registry.reset()
    exp = registry.genesis("causal_set", _SEED, settings={"cycle_size": 2})
    assert exp.plugin.settings.get("cycle_size") == 2     # settings reach the plugin
    assert exp.cycle_complete is False
    ok, _ = exp.submit({"seq": 0, "operator": "AND", "operands": "[1, 1]",
                        "result": 1, "regime": "triadic"})
    assert ok and exp.cycle_complete is False
    ok, _ = exp.submit({"seq": 1, "operator": "OR", "operands": "[1, 0]",
                        "result": 1, "regime": "dyadic"})
    assert ok and exp.cycle_complete is True, "cycle closes at cycle_size operations"


def test_publish_proof_simulated_to_dummy_node():
    tmp = tempfile.mkdtemp(prefix="ckan_dummy_")
    saved = {k: os.environ.pop(k, None)
             for k in ("OOI_CKAN_DUMMY_DIR", "OOI_CKAN_URL", "OOI_CKAN_API_KEY")}
    os.environ["OOI_CKAN_DUMMY_DIR"] = tmp          # unconfigured ⇒ simulated path
    try:
        recs = [
            {"seq": 0, "operator": "AND", "operands": "[1, 1]", "result": 1,
             "regime": "triadic", "sheared_membrane_hash": None},
            {"seq": 1, "operator": "XOR", "operands": "[1, 1]", "result": 0,
             "regime": "quadratic", "sheared_membrane_hash": "deadbeef" * 8},
        ]
        out = ckan_publish.publish_proof("exp_test01", "causal_set", recs, title="Causal ALU")
        assert out["ckan"] == "simulated", out
        assert out["count"] == 2
        pkg_path = Path(out["package_path"])
        assert pkg_path.exists(), "the dummy CKAN node must receive the package"
        payload = json.loads(pkg_path.read_text(encoding="utf-8"))
        assert payload["manifest"]["kind"] == "causal_alu_proof"
        assert len(payload["manifest"]["records"]) == 2
        # the rupture witness (sheared_membrane_hash) is preserved as the proof
        assert payload["manifest"]["records"][1]["sheared_membrane_hash"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        for k, v in saved.items():
            if v is not None:
                os.environ[k] = v
            else:
                os.environ.pop(k, None)


def test_experiment_compute_ledger_event_shape():
    captured = []
    orig = cl.emit
    cl.emit = lambda ev: captured.append(ev)
    try:
        cl.experiment_compute(experiment_id="exp_x", slug="causal_set", seq=0,
                              operator="XOR", operands=[1, 1], result=0,
                              regime="quadratic", ruptured=True)
    finally:
        cl.emit = orig
    assert len(captured) == 1
    ev = captured[0]
    assert ev["event_type"] == "EXPERIMENT_COMPUTE"
    assert ev["operator"] == "XOR" and ev["result"] == 0
    assert ev["regime"] == "quadratic" and ev["ruptured"] is True


def _main() -> int:
    tests = [
        test_causal_set_engine_registered,
        test_causal_set_drag_deterministic_and_hex,
        test_and_truth_table,
        test_or_truth_table,
        test_xor_truth_table,
        test_not_truth_table,
        test_and_one_one_closes_triad_without_rupture,
        test_xor_one_one_saturates_and_ruptures_to_zero,
        test_single_claim_is_dyadic,
        test_no_claim_is_unit,
        test_unknown_operator_raises,
        test_plugin_discovery_and_settings,
        # Stage 2 — arithmetic
        test_ops_for_stage_gating,
        test_addition_accumulates_unit_mass,
        test_multiplication_compounds_unit_mass,
        # Stage 3 — differential
        test_differential_stage_gating,
        test_subtraction_excises_mass,
        test_subtraction_over_excision_ruptures_to_zero,
        test_division_is_repeated_excision,
        test_division_by_zero_ruptures,
        test_differential_is_deterministic,
        test_differential_emits_remainder,
        # Ring 0 / 1 — FDV agreement-witness
        test_xor_agreement_and_collision_both_carry_fdv_witness,
        test_arithmetic_and_differential_agreements_carry_fdv_witness,
        # Ring 2 — the Claim (path-dependent by lineage)
        test_claim_layer_is_path_dependent_by_lineage,
        # Ring 3 — potentiation + the VDF-grounding admission (grow then verify)
        test_potentiation_and_admission_grow_then_verify,
        # Ring 4 — knowledge typing against the determinism horizon
        test_knowledge_typing_against_the_horizon,
        # integration layer
        test_genesis_sets_plugin_settings_and_cycle_completes,
        test_publish_proof_simulated_to_dummy_node,
        test_experiment_compute_ledger_event_shape,
    ]
    failures = 0
    for t in tests:
        try:
            t()
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {t.__name__}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"ERROR {t.__name__}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS  {t.__name__}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(_main())
