"""
oxexp-rule-space — Holographic Relativity III: the Rule Space (Experiment — Phase A)
=========================================================================================================
The 256 elementary CA rules as the complete space of SYNTHETIC AGREEMENTS (a neighborhood (l,c,r) = the
triadic read; a rule = the agreed effect; 2^8 = the epoch-0 window), run on the 84-cycle cage of
Holographic Relativity I/II and read through the documented battery: capacity C = settled·rel·log2(period)
(the channel form — 0 at frozen, 0 at foam, finite between), the surprise rate (the beat axis), the mirror
group (Rule 110's family {110, 124, 137, 193} — complement(110) = 137, the fundamental through the diode).

MEASURED AT FIRST LIGHT (Phase A): the top of the band IS the 110 family (all four at C = 9.2943, period
630); H1 confirmed at 2^12; H7 (window relativity) sharp — rule 110 is foam at ≤2^10 and the band peak at
≥2^11 (its horizon on the ring = 1128); s̄(110) = 3/7 exactly (the sevenths).

stdlib-only plugin contract. Engine: ``daemon/rule_space.py``; page ``client/causal/rule-space.html`` at
``/rule-space``. Causally gated (pure caused evaluations; no free-running loop); a readout on the Z=500
stratum (``physics_engine = causal_set``) — MODEL-INTERNAL, no physics claimed.
Design: ``docs/oxexp-holographic-relativity-3-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class RuleSpaceExperiment(ExperimentBase):
    slug = "rule-space"
    title = "Holographic Relativity III — the Rule Space"
    description = ("The 256 elementary rules as the complete space of synthetic agreements (the epoch-0 "
                   "window 2^8), run on the 84-cycle cage and read through the capacity battery: "
                   "C = settled·rel·log2(period). Wolfram's classes as the capacity band (H1); the "
                   "classification window-relative (H7); Rule 110's mirror family {110,124,137,193} — "
                   "complement(110) = 137 — measured as the top of the band. Causally gated; model-internal.")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; one record per sweep

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="sweep index (the row's slot)"),
            FieldSpec("budget", "int", required=True, description="the observation budget (ticks)"),
            FieldSpec("seed", "str", required=True, description="the seed (single = the bifurcation '1'; vacuum)"),
            FieldSpec("n_rules", "int", required=False, description="rules swept"),
            FieldSpec("n_settled", "int", required=False, description="rules that settled within the budget"),
            FieldSpec("top_rule", "int", required=False, description="the band peak rule"),
            FieldSpec("top_C", "str", required=False, description="the band peak capacity (bits)"),
            FieldSpec("r110_C", "str", required=False, description="rule 110's capacity at this window"),
            FieldSpec("r30_C", "str", required=False, description="rule 30's capacity (the foam reference)"),
            FieldSpec("r110_s_bar", "str", required=False, description="rule 110's surprise rate (3/7 measured)"),
            FieldSpec("top_json", "str", required=False, description="the top-10 of the band (JSON)"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "budget_max", "int", default=16384, bounds={"min": 1024, "max": 131072},
                description="ceiling on the observation budget (ticks); rule 110 resolves at ≥ 2048 (its ring horizon is 1128)",
                ontological_impact="a wider window migrates rules across classes (H7 — the classification is window-relative)",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/rule-space"
