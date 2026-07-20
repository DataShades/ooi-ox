"""
oxexp-unco — The Difference 1 Makes (Experiment — Un-Constructive Optimism)
=========================================================================================================
The counterpart of oxexp-coco: the unit ARRIVING and deconstructing.  Pre-Big-Bang is the FULL zero
(0 = (1,1,1)); the Big Bang is the account's +1 landing on unchanged faces — the difference 1 makes.
The fabric: the Koch-folded cascade (÷3/÷9/÷27; the No-Fold handover, exact at 709/27; the even fold
with the dyadic halvings), the expansion of space and time in terms of the precision (time in
eighths; three harmonic axes at 6:4:3 terminating (25, 21, 19) at onto 16|17; the onto-communicable
1·6 register that triade 2 — beating at ontological time — receives), full coherence at every odd
eighth, and the drain (the ⅙ quantum; the ±5/6 handoff).

Engine ``daemon/unco.py`` — PURE ARITHMETIC (exact Fractions on 1/648ths; no substrate reads), built
as a reusable space-time fabric for other engines; the energy spring (``spring()``) awaits the held
cooling×expansion follow-on (the vortex regime).  Page ``client/causal/unco.html`` at ``/unco``.
MODEL-INTERNAL — the big-bang language is register-2; the GIVEN table is Steven's construction,
pinned as the acceptance data.  Design: ``docs/oxexp-unco-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class UncoExperiment(ExperimentBase):
    slug = "unco"
    title = "The Difference 1 Makes"
    description = ("Un-constructive optimism — the counterpart of coco: the account's +1 arriving on "
                   "unchanged faces (the big bang as the difference 1 makes) and the expansion its "
                   "bookkeeping forces: the Koch-folded cascade with the No-Fold handover, time in "
                   "eighths (the fold's 8-bit precision), three harmonic axes (6:4:3) terminating "
                   "(25, 21, 19) at onto 16|17, the onto-communicable register triade 2 receives, "
                   "full coherence at every odd eighth, and the drain with the 5/6 handoff. Pure "
                   "arithmetic, exact fractions; the GIVEN table reproduced cell for cell (H1). "
                   "Model-internal; register-2 language stated + audited, never asserted.")
    version = "0.1"
    physics_engine = "causal_set"     # rides no engine — pure arithmetic (the fabric is the supply)
    total_slots = None                # open-ended; one row per fabric run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("units", "int", required=False, description="the fabric's time units (3 — the GIVEN span)"),
            FieldSpec("precision", "int", required=False, description="eighths per unit (8 — the fold's 8-bit law)"),
            FieldSpec("acceptance_passes", "str", required=False, description="H1: the GIVEN reproduced cell for cell"),
            FieldSpec("cells_checked", "int", required=False, description="the acceptance gate's cell count"),
            FieldSpec("terminal_axes", "str", required=False, description="the harmonic axes' terminal (25, 21, 19)"),
            FieldSpec("terminal_counter", "str", required=False, description="the onto|beat coincidence at the terminal (16|17)"),
            FieldSpec("spring_E13", "str", required=False, description="the energy spring's stored value (709/162, exact)"),
            FieldSpec("handoff", "str", required=False, description="the drain's handoff to triade 2 (5/6)"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "units", "int", default=3, bounds={"min": 3, "max": 3},
                description="the fabric's span in time units (the GIVEN table spans exactly 3; extension is the held U-E tuning)",
                ontological_impact="the span is the GIVEN's — widening it is the time-tuning question, held",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/unco"
