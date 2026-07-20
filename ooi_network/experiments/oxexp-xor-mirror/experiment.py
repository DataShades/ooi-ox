"""
oxexp-xor-mirror — The XOR Mirror (Experiment — the origin '1' resolved by back-propagating confinements)
=========================================================================================================
The XOR gate read as a MIRROR: the origin '1' at epoch 0 is confined — and thereby *measured* — by the
tiers above it (the triad-of-triads 0,1,2 | 3,4,5 | 6,7,8), each reflecting a **'2 forward, 1 back'** step
(forward = the dyadic being-ratio → 2; back = the horizon-lock = 1.0; NET → 1, the unit) back onto the origin.

  origin        apparent being*rate = 137, but the dyadic floor (the fully-confined unit) is ~116.7 — the
                un-confined origin overshoots ~17.3%.
  6 confinements  the exterior epochs 3..8 (net → 1) confirm the TRUE UNIT; register-1 resolves the STRUCTURE.
  residual E    the ~17.3% overshoot the confinements leave — the **[EXO] / epistemic externality** boundary
                (the 6th-wall act that resolves the frozen 4x21 NodeMatrix and publishes the true '1').
                Register (2): will, not computation — MARKED here, never computed/faked.

stdlib-only plugin contract. Engine: ``daemon/xor_mirror.py`` (reuses ``double_hinge.fold_of``); page:
``client/causal/xor-mirror.html`` at ``/xor-mirror``. A readout over the frozen substrate
(``physics_engine = causal_set``) — MODEL-INTERNAL, no physics claimed.

Design: ``docs/oxexp-xor-mirror-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class XorMirrorExperiment(ExperimentBase):
    slug = "xor-mirror"
    title = "The XOR Mirror"
    description = ("The XOR gate read as a mirror: the origin '1' (epoch 0) resolved by the "
                   "back-propagating confinements of the triad-of-triads above it, each a '2 forward, 1 back' "
                   "step (net → 1, the unit). Register-1 resolves the confinement structure (the true unit is "
                   "the dyadic floor); the ~17.3% residual overshoot is the [EXO]/epistemic externality "
                   "boundary — the 6th-wall act that publishes the true '1', marked (register-2), not computed.")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; the dataset accretes one row per run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("laps", "int", required=True, description="the resolution budget (epochs reached = horizon ≤ laps)"),
            FieldSpec("n_epochs_reached", "int", required=False, description="epochs whose confinement closes within the budget"),
            FieldSpec("n_confinements", "int", required=False, description="back-propagating confinements reached (6 = the full triad-of-triads)"),
            FieldSpec("mean_confinement_net", "str", required=False, description="mean '2 forward − 1 back' net of the confinements (→ 1, the unit)"),
            FieldSpec("floor", "str", required=False, description="the dyadic floor — being×rate asymptote, the true confined unit"),
            FieldSpec("origin_apparent", "str", required=False, description="the un-confined origin being×rate (137)"),
            FieldSpec("origin_ratio", "str", required=False, description="origin ÷ floor — the apparent overshoot (~1.173)"),
            FieldSpec("residual_E", "str", required=False, description="the un-confined remainder (~0.173) — the [EXO]/epistemic (register-2) boundary"),
            FieldSpec("resolved_register1", "str", required=False, description="all 6 confinements reached (register-1 structure complete)?"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "laps_max", "int", default=262144, bounds={"min": 1024, "max": 1048576},
                description="ceiling on the resolution budget (laps); the full triad-of-triads is reached at 2^16",
                ontological_impact="more laps reaches the outer tiers (more back-propagating confinements resolve the origin)",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/xor-mirror"
