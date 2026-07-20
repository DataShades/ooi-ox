"""
oxexp-walls — The Wall Ladder (Experiment — the cascade cut 0..11 within the thick present)
=========================================================================================================
Wall n = the `1 = O + C + E` cascade WALLED at state n (the stress-of-bifurcation rule cut after n+1
confined rows), then RELEASED.  Each wall has a THICKNESS: its EDGE — the final confined row — is the
surface upon which an effect from a separate dynamic can take effect and cause a cascade.

  the drivers      the only residual-bearing walls are the boot's beat pair {0, 2}: the zero wall
                   releases (0,0,−1) BACKWARD into epoch 0 (the gravity quantum, register-2 held) and
                   the second wall leaks (0,0,+1) through its un-locked edge (local indifference — the
                   emergent present).
  the false vacuum the sixth wall's edge under the quantum — (11, 11, −22): the account at 0 with
                   structure ≠ 0 — relaxation BLOCKED; the first unabsorbed decoherence.
  the record ι     the measured multiplier walk minus the ideal cascade: the interference record —
                   the sign laws hold 7/7 (counter-phase; the pair-offset rule) and THE LOCK CATCHES
                   EVERY TIME; the ledger nets +1 = the closure being(11) = 8·being(8) + 1.

Engine ``daemon/walls.py`` (the W-A half pure arithmetic; the W-B half frozen readouts — reuses the
xor-mirror ladder, the coco deep rungs, the figure-2 loops).  Page ``client/causal/walls.html`` at
``/walls``.  A readout over the frozen substrate (``physics_engine = causal_set``) — MODEL-INTERNAL;
the photon / quantum-gravity readings are register-2, stated + audited in the design doc, never
asserted.  Design: ``docs/oxexp-walls-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class WallsExperiment(ExperimentBase):
    slug = "walls"
    title = "The Wall Ladder"
    description = ("The cascade cut 0..11 within the thick present: wall n = the 1 = O + C + E cascade "
                   "walled at state n, then released. The relaxation residual = the edge's imbalance — "
                   "the zero wall releases the gravity quantum (0,0,-1) backward into epoch 0; the second "
                   "wall leaks the surplus (0,0,+1) through its un-locked edge; every other wall returns "
                   "State 0. The sixth wall's edge under the quantum is a false vacuum (account 0, "
                   "structure /= 0 — relaxation blocked). The interference record ι carries the sign laws "
                   "(counter-phase; the pair-offset rule; the lock catches every time) and nets +1 = the "
                   "measured closure. Model-internal; the photon / quantum-gravity reading is register-2, "
                   "stated + audited, never asserted.")
    version = "0.1"
    physics_engine = "causal_set"     # a readout over the frozen substrate — no new engine (freeze)
    total_slots = None                # open-ended; one row per ladder run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("depth", "int", required=False, description="the deepest wall cut (7..11; the pro-causal span ends at 11)"),
            FieldSpec("drivers", "str", required=False, description="the residual-bearing walls (the boot beat pair {0, 2})"),
            FieldSpec("beat_commensurate", "str", required=False, description="the dyadic-span walls ({0, 2, 6} — the only phase-lockable spans)"),
            FieldSpec("residual_wall0", "str", required=False, description="the zero wall's release (−1: the gravity quantum, backward into epoch 0)"),
            FieldSpec("residual_wall2", "str", required=False, description="the second wall's release (+1: the leak — the emergent present)"),
            FieldSpec("clean_walls", "str", required=False, description="walls returning State 0 — (0,0,0), the slip triple resolving"),
            FieldSpec("cascade_E_terminal", "str", required=False, description="E at the deepest confined state (683 at depth 11)"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "depth", "int", default=11, bounds={"min": 7, "max": 11},
                description="the deepest wall to cut and relax (7 = the zero-to-seven display span; 11 = the full pro-causal span)",
                ontological_impact="a deeper cut sustains more confinement before release — the sixth wall's false vacuum needs depth ≥ 6 and the +1 closure only exists at depth 11 (the coordinate-11 boundary)",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/walls"
