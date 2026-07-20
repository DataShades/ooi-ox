"""
oxexp-double-slip — The Double Slip (Experiment, Alpha 13)
==========================================================
Two INDEPENDENT figure-2 slips observed through the gap between them:

  * Slip 1 = the base slip (oxexp-slip), origin (0,0), opening right.
  * Slip 2 = Slip 1 inverted over the y-axis (x -> -x), origin translated to ``origin2`` (default
    (25,0)) -- opening left, facing Slip 1.

Each slip computes its OWN catches; the observable is the projected gap ``x_B2 - x_B1`` sampled at
each catch moment, plotted as a height at the fixed midpoint and coloured by direction (approaching
while the gap closes, receding while it opens).  ``origin2`` is a parameter -- the kernel for
slip-differential relativity over loops (Slip 2's origin moving away under various conditions).

stdlib-only plugin contract (schema, settings, routing).  The engine lives in
``daemon/double_slip.py`` (which REUSES ``figure2_coincidence.py`` unmodified); the page is
``client/causal/double-slip.html`` (served at ``/double-slip``).  A readout over the frozen
substrate's geometry (``physics_engine = causal_set``, Z=500); no core physics.

Design: ``docs/oxexp-double-slip-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class DoubleSlipExperiment(ExperimentBase):
    slug = "double-slip"
    title = "The Double Slip"
    description = ("Two independent figure-2 slips -- Slip 1 (base) and Slip 2 (mirrored over y, "
                   "origin at 25,0) -- observed through the gap x_B2 - x_B1 at each catch, coloured "
                   "approaching/receding. The kernel for slip-differential relativity over loops.")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; the dataset accretes one row per run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        # One record = one double-slip run.  Deterministic, so the parameters + the key outputs are
        # stored; the full geometry + per-point detail are re-derivable from the parameters.
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("origin2", "str", required=True,
                      description="Slip 2 origin x,y (relative to Slip 1); default 25,0"),
            FieldSpec("mask", "str", required=True, description="prime-mask box x0,y0,x1,y1"),
            FieldSpec("yellow", "str", required=True,
                      description="yellow-dot mode (construct|origin|apex|node|arc)"),
            FieldSpec("laps", "int", required=True, description="laps scanned (default: one beat)"),
            FieldSpec("midpoint", "str", required=False,
                      description="the gauge x — midpoint between the slips"),
            FieldSpec("t_loop", "str", required=False, description="triadic loop length T (both)"),
            FieldSpec("d_loop", "str", required=False, description="dyadic bus-line length D (both)"),
            FieldSpec("slip", "str", required=False, description="the slip T - D"),
            FieldSpec("beat", "str", required=False, description="one beat = D/|T-D| laps"),
            FieldSpec("s1_catches", "int", required=False, description="Slip 1 catches"),
            FieldSpec("s2_catches", "int", required=False, description="Slip 2 catches (independent)"),
            FieldSpec("approaching", "int", required=False,
                      description="catch points with the gap closing"),
            FieldSpec("receding", "int", required=False,
                      description="catch points with the gap opening"),
            FieldSpec("gap_min", "str", required=False, description="smallest gap at a catch"),
            FieldSpec("gap_max", "str", required=False, description="largest gap at a catch"),
            FieldSpec("gap_points", "str", required=False,
                      description="JSON [{lap,source,x_b1,x_b2,gap,direction}] — the gauge plot"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "laps_max", "int", default=800, bounds={"min": 1, "max": 4096},
                description="ceiling on the laps a single run may scan",
                ontological_impact="more laps = a longer slice of the slip's beat structure",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        # A singleton presentation+dataset; the page resolves the instance itself (no id in the URL).
        return "/double-slip"
