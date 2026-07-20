"""
oxexp-causal-history — Causal History (Experiment 05, Alpha 10)
===============================================================
The **OPERATE** half of the Honest Topology pairing (design:
docs/oxexp-causal-history-design.md).  Where `oxexp-causal-set` (the ALU) **GROWS**
the network by running arithmetic (PoW/VDF work), this experiment **OPERATES**: it
consumes the ALU's resolved-operation stream and accretes it into an **addressed,
drag-weighted causal poset** — the externalised VDF memory that Fast Delta
Verification (Phase 2) will verify against.

Causal-set theory sibling: `causal_set` produces the *events*; `causal_history` is
their order-theoretic *past* (the lineage under `N = (N−1) + 1`).

This module is the stdlib-only **plugin contract** — schema, settings, cycle, hooks.
The accretion/addressing logic lives in `daemon/causal_history.py`; the SoA feeds it
each resolved ALU op (the pairing).  It reads the ALU's *output* only — it changes no
core physics (the freeze invariant).

Phase 1 (this iteration): grow + address the poset, with the lead hypothesis that the
honest topology's capacity is the Bekenstein bound **S = A/4** (the 8×8 = 64 horizon
membrane confines at 64/4 = 16 addressable units).  Phase 2 = Fast Delta Verification.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class CausalHistoryExperiment(ExperimentBase):
    slug = "causal_history"
    title = "Causal History"
    description = ("Addressed, drag-weighted causal poset accreted from the Causal ALU's "
                   "work — the OPERATE half of the Honest Topology pairing.")
    version = "0.1"
    physics_engine = "causal_set"     # rides on the ALU's Z=500 stratum — no new engine (freeze)
    total_slots = None                # open-ended; a cycle closes at the `bound` capacity

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        # One accepted record = one addressed node in the causal history.  The
        # accretion (daemon/causal_history) fills the remaining keys (op_ref, result,
        # regime, remainder, prime, causal_parents, impedance, witness).
        return (
            FieldSpec("seq", "int", required=True,
                      description="monotone node index in the history lineage"),
            FieldSpec("address", "str", required=True,
                      description="ontological address — the causal lineage + the PoW witness"),
            FieldSpec("op_ref", "str", required=True,
                      description="the source ALU operation this node records (source#seq)"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        # 3rd consumer of the Alpha 9 settings/grants capability.
        return (
            SettingSpec(
                "source", "str", default="all",
                description="the causal_set experiment id this history pairs with "
                            "(or 'all' to accrete every Causal ALU)",
                ontological_impact="defines which GROW stream feeds this OPERATE topology",
                participant_visible=True),
            SettingSpec(
                "addressing", "enum", default="lineage",
                bounds={"choices": ["lineage", "ordinal"]},
                description="address derivation: 'lineage' (digest of parent + witness) "
                            "or 'ordinal' (bare seq); zeckendorf is a documented candidate",
                participant_visible=True),
            SettingSpec(
                "bound", "int", default=16, bounds={"min": 1, "max": 4096},
                description="confinement capacity — the addressable units before the cycle "
                            "closes. Lead hypothesis: Bekenstein S=A/4 = 64/4 = 16",
                ontological_impact="the 5th-Wall capacity bound under test (see README)",
                participant_visible=True),
            SettingSpec(
                "fdv", "bool", default=False,
                description="enable Fast Delta Verification (Phase 2 — relational re-arrival)"),
            SettingSpec(
                "decay_coefficient", "float", default=0.0, bounds={"min": 0.0, "max": 0.3},
                description="trust half-life (trust-decay-design.md): grants a three-strikes budget "
                            "over the difference-of-squares checkpoints (<=0.1 -> 1, <=0.2 -> 2, "
                            "else 3); an FDV lineage that crosses its budget expires -> re-potentiate",
                ontological_impact="the verifiable-trust window — FDV accepted without re-running the VDF",
                participant_visible=True),
        )

    def is_cycle_complete(self, accepted_count: int) -> bool:
        # The honest topology confines at `bound` addressable units (the 5th-Wall
        # capacity — the lead hypothesis S=A/4 → 16), then the cycle closes + publishes.
        bound = getattr(self, "settings", {}).get("bound")
        return bound is not None and accepted_count >= int(bound)

    def capture_route(self, experiment_id: str) -> str:
        # Route to the read-only honest-topology viewer (the OPERATE counterpart of /alu).
        return f"/history?experiment_id={experiment_id}"
