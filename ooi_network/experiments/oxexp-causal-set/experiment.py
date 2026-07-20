"""
oxexp-causal-set — Causal ALU (Experiment 04, Alpha 9)
======================================================
A progressive Arithmetic Logic Unit whose results are **resolved by the network's
[ENDO] topology**, not computed by CPU logic.  Each operation drives a
DM-tunnel-style triad into one of four physical regimes (unit / dyadic / triadic /
quadratic); the result is read out from *which regime occurred* (the Two-Layer Rule).

This module is the stdlib-only **plugin contract** — schema, settings, cycle, hooks.
The crypto-bound resolver that runs the physics lives in `daemon/causal_alu.py`
(imported by the runtime/SoA, never here), and the physics itself is the
`causal_set` engine (Z=500) in `engines.py` + `crypto_core.calculate_causal_set_drag`.

Stages 1-3 implemented: logic (AND/OR/NOT/XOR), arithmetic (ADD/MUL), and
differential (SUB/DIV) — see `daemon/causal_alu.py`.  Stages 4-5 (minimised- →
maximum-surprise) remain the roadmap in `docs/oxexp-causal-set-design.md`.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class CausalSetExperiment(ExperimentBase):
    slug = "causal_set"
    title = "Causal ALU"
    description = "Logic/arithmetic resolved through the network's [ENDO] topology, not CPU logic."
    version = "0.1"
    physics_engine = "causal_set"     # the Z=500 engine; resolved by daemon/causal_alu
    total_slots = None                # open-ended; a cycle closes on cycle_size ops or a rupture

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        # One accepted record = one resolved operation (a measurement).
        return (
            FieldSpec("seq", "int", required=True,
                      description="monotone operation index (the measurement's slot)"),
            FieldSpec("operator", "str", required=True,
                      description="AND | OR | NOT | XOR (Stage 1)"),
            FieldSpec("operands", "str", required=True,
                      description="the [EXO] input bits, hashed + injected — never evaluated"),
            FieldSpec("result", "int", required=True,
                      description="resolved from the topological regime, not arithmetic"),
            FieldSpec("regime", "str", required=False,
                      description="unit | dyadic | triadic | quadratic"),
            FieldSpec("sheared_membrane_hash", "str", required=False,
                      description="8×8 membrane hash at rupture — the CKAN proof witness"),
        )

    def record_key(self, record: dict) -> Any:
        # Each operation is its own measurement; key on the monotone seq so identical
        # operations (same operator + operands) remain distinct rows.
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        # Second consumer of the Alpha 9 settings/grants capability.
        return (
            SettingSpec(
                "stage", "enum", default="logic",
                bounds={"choices": ["logic", "arithmetic", "differential",
                                    "indifferential", "max_surprise"]},
                description="which ALU stage is unlocked (server-owner gated)",
                ontological_impact="stages must be unlocked in order; Stage 1 = logic",
                participant_visible=True),
            SettingSpec(
                "max_operand", "int", default=1, bounds={"min": 0, "max": 64},
                description="ceiling on an operand's magnitude: 1 for binary logic "
                            "(Stage 1), higher for quantitative mass (Stage 2+)",
                participant_visible=True),
            SettingSpec(
                "cycle_size", "int", default=64, bounds={"min": 1, "max": 4096},
                description="operations before the cycle closes and the CKAN proof set "
                            "is published"),
        )

    def is_cycle_complete(self, accepted_count: int) -> bool:
        # A cycle closes after `cycle_size` operations — an Alpha 9 setting resolved
        # onto the plugin instance at genesis.  Open-ended until settings exist.
        size = getattr(self, "settings", {}).get("cycle_size")
        return size is not None and accepted_count >= int(size)

    def on_cycle_complete(self, instance) -> None:
        # Package the [EXO] inputs paired with each operation's sheared_membrane_hash
        # and publish to CKAN for offline cryptographic proof (design §7).  The live
        # ckan_publish call is wired in the runtime layer (the reconstructed_time
        # pattern), kept out of this stdlib-only plugin.
        pass

    def capture_route(self, experiment_id: str) -> str:
        # Route a scanned QR / Observatory launch to the participant compute UI.
        return f"/alu?experiment_id={experiment_id}"
