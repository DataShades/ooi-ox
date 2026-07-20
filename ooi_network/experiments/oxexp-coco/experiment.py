"""
oxexp-coco — Co-Constructive Optimism (Experiment — cooling → gravity-structural emergence)
=========================================================================================================
B1 — the COOLING CURVE.  Structural 'memory' is an attractor that reduces uncertainty (uncertainty,
unresolved, presents as NOISE over time); the space-time alignment of such memory to maximise channel
surprise is the mechanism of the "co-constructive optimism of quantum gravity".  And **cooling IS
gravity-structural emergence**: the origin being is "very fast delta" (hot, the raw VDF/GROW side); as the
resolution budget grows (cooling), the back-propagating confinements come into reach and the structure
ALIGNS — what it becomes is "fast-delta VERIFIABILITY" (the FDV/OPERATE side) = **gravity**.

  cooling curve   T = 1 − (confinements-reached/6)·(1 − E): the un-verified (un-cooled) fraction; cools
                  from 1 (hot) → E (the floor) as the budget grows.
  the floor E     ~0.173 — the residual overshoot the origin never sheds: the permanent **[EXO]/epistemic
                  externality** (register-2: will, not computation). Gravity APPROACHES it, never crosses.

Engine ``daemon/coco.py`` (reuses ``xor_mirror`` — the confinement ladder — and ``channel`` — the ~5-beat
moment-cell).  Page ``client/causal/coco.html`` at ``/coco``.  A readout over the frozen substrate
(``physics_engine = causal_set``) — MODEL-INTERNAL; the "quantum gravity" reading is the marked H3
conjecture, only ever supported by measurable proxies.  Design: ``docs/oxexp-coco-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class CoCoExperiment(ExperimentBase):
    slug = "coco"
    title = "Co-Constructive Optimism"
    description = ("Cooling as gravity-structural emergence: the origin being is 'very fast delta' (hot, the "
                   "raw GROW side); as the resolution budget grows (cooling), the back-propagating "
                   "confinements come into reach and the structure aligns into fast-delta VERIFIABILITY (the "
                   "FDV/OPERATE side) = gravity. The temperature cools from 1 toward E (~0.173), the permanent "
                   "[EXO]/epistemic residual gravity approaches but never crosses. Model-internal; the "
                   "'quantum gravity' reading is the marked (register-2) conjecture, not asserted.")
    version = "0.1"
    physics_engine = "causal_set"     # a readout over the frozen substrate — no new engine (freeze)
    total_slots = None                # open-ended; one row per cooling run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("budget_lo", "int", required=False, description="the hot end of the cooling sweep (laps budget)"),
            FieldSpec("budget_hi", "int", required=False, description="the cold end of the cooling sweep (laps budget)"),
            FieldSpec("temperature_hot", "str", required=False, description="temperature at the hot end (~1: un-aligned)"),
            FieldSpec("temperature_cold", "str", required=False, description="temperature at the cold end (→ E: the floor)"),
            FieldSpec("floor_temperature_E", "str", required=False, description="the permanent [EXO] residual E (~0.173) — never crossed"),
            FieldSpec("cooling_rate", "str", required=False, description="dT / d(log2 budget) — the 'fast delta' of the emergence"),
            FieldSpec("origin_apparent", "str", required=False, description="the un-cooled origin being×rate (137)"),
            FieldSpec("floor", "str", required=False, description="the dyadic floor (~116.76) — the true confined unit"),
            FieldSpec("overshoot", "str", required=False, description="origin − floor (~20.24) — the un-cooled 'fast delta'"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "budget_max", "int", default=65536, bounds={"min": 4096, "max": 1048576},
                description="ceiling on the cooling budget (laps); the full triad-of-triads (6 confinements) cools in at 2^16",
                ontological_impact="more budget cools deeper — more confinements come into reach, more structure is verified (gravity emerges)",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/coco"
