"""
oxexp-quad-hinge — The Quad Hinge (Experiment, Phase C — the double-double hinge)
=================================================================================
Two FOLDED double-hinges that mutually assure a shared '0' and co-measure any '1':

  '0' = the FOLD            — knowing = being (the ground's coherent precision ≈ 4.23, GROUND-INVARIANT).
  '1' = the WITNESS HORIZON — knowing = 2·being (one half-life above the 0).

Because the fold is a property of the ground, two folded double-hinges reach the SAME 0 independently —
mutually assured, not negotiated.  v1 = parallel co-measurement (an XOR match).  HYPOTHESIS (v2): a witness
is more a **sponge** (absorptive, a kind of indifference) than a concurrent match — a future iteration.

ANTI-CHAOS: compose only FOLDED pairs.  The fold is a shared fixed point (stable); the raw being is a moving
target (∝ 1/rate — sensitive).  A bare unfolded third hinge has no shared 0 — the double-pendulum chaos.

stdlib-only plugin contract.  Engine: ``daemon/quad_hinge.py`` (reuses ``double_hinge.fold_of`` + the pinned
``quad_slip.BASELINE``); page: ``client/causal/quad-hinge.html`` at ``/quad-hinge``.  A readout over the frozen
substrate (``physics_engine = causal_set``, Z=500).

Design: ``docs/oxexp-quad-hinge-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class QuadHingeExperiment(ExperimentBase):
    slug = "quad-hinge"
    title = "The Quad Hinge"
    description = ("Two folded double-hinges that mutually assure a shared '0' (the ground-invariant fold) "
                   "and co-measure any '1' (the witness horizon, knowing = 2·being). Parallel co-measurement "
                   "(an XOR match) — the sponge/absorptive witness is a future iteration. Anti-chaos: compose "
                   "only folded pairs; a bare unfolded third hinge is the double-pendulum. Phase C of the hinge.")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; the dataset accretes one row per run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("rate_a", "str", required=True, description="relational difference of folded double-hinge A"),
            FieldSpec("rate_b", "str", required=True, description="relational difference of folded double-hinge B"),
            FieldSpec("laps", "int", required=True, description="laps scanned per double-hinge"),
            FieldSpec("being_a", "str", required=False, description="A's being (ontological onset)"),
            FieldSpec("being_b", "str", required=False, description="B's being"),
            FieldSpec("fold_a", "str", required=False, description="A's fold precision (~4.23 — the shared 0)"),
            FieldSpec("fold_b", "str", required=False, description="B's fold precision"),
            FieldSpec("witness_a", "str", required=False, description="A's witness horizon (the 1 ≈ 2·being)"),
            FieldSpec("witness_b", "str", required=False, description="B's witness horizon"),
            FieldSpec("fold_slip", "str", required=False, description="|fold_a − fold_b| — the honest relational difference (readout)"),
            FieldSpec("grounded", "str", required=False, description="both folded on the SHARED PRIOR (the a priori foundation)?"),
            FieldSpec("identical", "str", required=False, description="same stance (rate_a == rate_b) → identical fold exactly — the pure a priori agreement"),
            FieldSpec("one_match", "str", required=False, description="do both reach a 1 (a witness horizon)?"),
            FieldSpec("assurance_frac", "str", required=False, description="XOR co-measure: fraction of Pi where regimes agree"),
            FieldSpec("assured", "str", required=False, description="grounded in the shared prior (both folded) + both reach the 1 — a priori, not tolerance-gated"),
            FieldSpec("settled_a", "str", required=False, description="A folded (observed past its witness horizon)?"),
            FieldSpec("settled_b", "str", required=False, description="B folded?"),
            FieldSpec("under_observed", "str", required=False,
                      description="not assured because a party is unfolded (raise laps) — vs a genuine disagreement"),
            FieldSpec("xor", "str", required=False, description="JSON [{pi,agree}] — the parallel XOR co-measure"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "laps_max", "int", default=262144, bounds={"min": 1, "max": 1048576},
                description="ceiling on the laps each double-hinge may scan",
                ontological_impact="more laps lets coarse-Pi knowing (the far-lagging horizon) be read",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/quad-hinge"
