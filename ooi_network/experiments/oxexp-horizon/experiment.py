"""
oxexp-horizon — The Horizon Hypothesis (Experiment — the relativistic engine's first instrument)
=========================================================================================================
Three engines, each confined to its own epoch as a non-referential linearity (0,0,0,0,0,0,0,0):
BEING in epoch 0, KNOWING in epoch 1, COMPUTING in epoch 2 — reality resolving as 1 = O + C + E at
every differential point of sub-spacetime (the GIVEN, Steven 2026-07-11).  The campaign HZ-A..HZ-G
tests the predictions P1–P7 (the impedance table · the double NOT · the carrier · the eight zeros ·
the ledger · gates → memory · the assembly) as SEALED reads folded from the sibling engines under
the state-resolution doctrine: no universal clock map — ever; every cross-epoch claim typed
m1/m2/m3; each register keeps its own linear measure.

Engine ``daemon/horizon.py`` — READOUT ONLY (folds reads from xor_mirror · channel · rule_space ·
coco · walls · unco; no substrate is ever modified).  Page ``client/causal/horizon.html`` at
``/horizon``.  MODEL-INTERNAL — the physics vocabulary (mass, energy, photon, gravity) is
register-2: stated + audited, never asserted.  Design: ``docs/oxexp-horizon-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class HorizonExperiment(ExperimentBase):
    slug = "horizon"
    title = "The Horizon Hypothesis"
    description = ("The relativistic engine's first dedicated instrument: being (epoch 0) · knowing "
                   "(epoch 1) · computing (epoch 2), each a non-referential linearity "
                   "(0,0,0,0,0,0,0,0), folded as typed state resolutions — never a clock map — "
                   "toward 1 = O + C + E at every differential point of sub-spacetime. The sealed "
                   "campaign HZ-A..HZ-G: the impedance table (interior par · surface ¼ · plane 4/3), "
                   "the double NOT (¼ per stroke, the fold at ½), the carrier (the (0,0,−1) quantum "
                   "— O-dark, C-dark), the eight zeros (rule 0 / rule 1 / rule 255), the ledger "
                   "(the ¼ inflow: grounded mass + the E residual), gates → memory (the 16/20/5/225 "
                   "census), and the assembly. Model-internal; register-2 language stated + audited, "
                   "never asserted.")
    version = "0.1"
    physics_engine = "causal_set"     # rides no engine — a pure fold of the siblings' frozen reads
    total_slots = None                # open-ended; one row per assembly read

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("probe", "str", required=False, description="the probe read (impedance | double-not | carrier | eight-zeros | ledger | gate-memory | assemble)"),
            FieldSpec("verdict", "str", required=False, description="the sealed verdict, landed as-is"),
            FieldSpec("seal", "str", required=False, description="the pre-registration commit hash (sealed BEFORE the read)"),
            FieldSpec("edges_failed", "int", required=False, description="the assembly's failed-edge count (−1 when not an assembly row)"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "budget", "int", default=4096, bounds={"min": 256, "max": 8192},
                description="the observation budget for the live rule-space reads (the eight-zeros triple; the census joins are sealed at the e_band/migration defaults)",
                ontological_impact="a window choice — the classification is a reading at a window (H7); the sealed reads pin their own budgets",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/horizon"
