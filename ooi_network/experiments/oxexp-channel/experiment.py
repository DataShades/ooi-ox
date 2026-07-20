"""
oxexp-channel — The Being Channel (Experiment — channel capacity C = signal − noise)
====================================================================================
The being read as an information CHANNEL: input = the rate (sets the being = the signal); the confinement
resolves it toward the '1'; output is read within an observation budget (laps). Capacity is signal minus
noise, every term MEASURED:

  signal        log2(being)          — bits of being-resolution
  reliability   fold / 4.23          — coherence fraction (the FOAM term: fold decay → reliability → 0)
  settled gate  horizon ≤ budget     — the INDIFFERENCE term (unresolved within the window → capacity 0)
  C(r) = settled · (fold/4.23) · log2(being)

Measured result: C(r) is a BAND — zero at indifference (too slow) and foam (too fast), finite between; the
peak sits at the reliable-band edge `≈ 274/budget`, so the optimum rate is BUDGET-DEPENDENT (a relativity of
the observation window). At the pinned `2^10` baseline the peak ≈ 0.24 (Steven's 0.25 band, 99% of peak);
0.5/0.75 sit inside the band (88%/83%) — one peak, not a triplet.

stdlib-only plugin contract. Engine: ``daemon/channel.py`` (reuses ``double_hinge.fold_of``); page:
``client/causal/channel.html`` at ``/channel``. A readout over the frozen substrate
(``physics_engine = causal_set``) — MODEL-INTERNAL, no physics claimed.

Design: ``docs/oxexp-channel-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class BeingChannelExperiment(ExperimentBase):
    slug = "channel"
    title = "The Being Channel"
    description = ("The being read as an information channel: capacity C = signal (log2 being) minus noise "
                   "(indifference, when the horizon exceeds the observation budget; and foam, the measured fold "
                   "decay). C(r) is a band — zero at indifference and foam, peaked at the reliable edge ~274/budget "
                   "— so the optimum rate is budget-dependent (a relativity of the observation window); at the 2^10 "
                   "baseline the peak is ~0.24 (the 0.25 band).")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; the dataset accretes one row per recorded sweep

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("budget", "int", required=True, description="the observation budget (laps) the channel is read within"),
            FieldSpec("peak_rate", "str", required=False, description="the rate of maximum capacity (measured, not assumed)"),
            FieldSpec("peak_C", "str", required=False, description="the peak capacity (bits)"),
            FieldSpec("peak_being", "int", required=False, description="the being at the peak (largest reliably-resolved)"),
            FieldSpec("band_lo", "str", required=False, description="lower edge of the ≥90%-of-peak band"),
            FieldSpec("band_hi", "str", required=False, description="upper edge of the ≥90%-of-peak band"),
            FieldSpec("indifference_edge", "str", required=False, description="the slow edge (horizon > budget → unsettled)"),
            FieldSpec("foam_edge", "str", required=False, description="the fast edge (being floors to 1 → no signal)"),
            FieldSpec("predicted_edge", "str", required=False, description="274/budget — the observation-window law for the peak"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "budget_max", "int", default=262144, bounds={"min": 256, "max": 1048576},
                description="ceiling on the observation budget (laps); the peak (optimum rate) slides as ~274/budget",
                ontological_impact="a larger observation window moves the capacity optimum to a slower rate",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/channel"
