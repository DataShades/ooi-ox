"""
oxexp-quad-slip — The Quad Slip (Experiment, Alpha 13)
======================================================
Four INDEPENDENT figure-2 slips in 3D — two facing pairs sharing a centre and the vertical y-axis:

  * Slip 1 / 2 — face along X in the x-y plane (z=0): origins (0,0,0) and (25,0,0). The double-slip pair.
  * Slip 3 / 4 — Slip 1/2 rotated 90° about the y-axis to face along Z, in the y-z plane (x=12.5):
    origins (12.5,0,12.5) and (12.5,0,-12.5).

All four share the centre (12.5,0,0) and the vertical y-axis. The observable is the pair of gaps at
the centre — the x-gap (Slip 1/2) and the z-gap (Slip 3/4): the confinement now spans both axes, and
the hypothesis is that x and z confine y into a projected differential (to be SEEN in the data, not
asserted). Each slip is a full independent slip, so divergent placement separates the gaps.

stdlib-only plugin contract.  Engine: ``daemon/quad_slip.py`` (reuses ``figure2_coincidence``); page:
``client/causal/quad-slip.html`` (the drag-to-orbit isometric scene + the 2D gap gauge), at
``/quad-slip``.  A readout over the frozen geometry (``physics_engine = causal_set``, Z=500).

Design: ``docs/oxexp-quad-slip-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class QuadSlipExperiment(ExperimentBase):
    slug = "quad-slip"
    title = "The Quad Slip"
    description = ("Four independent figure-2 slips in 3D — the double-slip x-pair plus a z-pair "
                   "(Slip 1/2 rotated 90° about y) — observed through the x-gap and z-gap at the shared "
                   "centre. The 3D confinement; the kernel for the y-projection of differentiality.")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; the dataset accretes one row per run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("centre", "str", required=True, description="shared centre x,y,z (12.5,0,0)"),
            FieldSpec("mask", "str", required=True, description="prime-mask box x0,y0,x1,y1"),
            FieldSpec("yellow", "str", required=True, description="yellow-dot mode"),
            FieldSpec("laps", "int", required=True, description="laps scanned (default: one beat)"),
            FieldSpec("x_sep", "str", required=False,
                      description="Slip 1<->Slip 2 x-distance (25 = baseline; the x-pair separation, a placement diff)"),
            FieldSpec("z_sep", "str", required=False,
                      description="Slip 3<->Slip 4 z-separation (25 = baseline; the z-pair separation). The "
                                  "y-projection's constant offset is x_sep − z_sep (0 when equal)"),
            FieldSpec("z_detune", "str", required=False,
                      description="z-pair bus detune (0 = congruent; nonzero diverges the z-pair slip)"),
            FieldSpec("readout_dp", "int", required=False,
                      description="Pi := precision/time — readout decimal places at which the y-projection "
                                  "resolves to discrete; sets the pre-spacetime depth (4 = baseline: 6 nodes)"),
            FieldSpec("t_loop", "str", required=False, description="triadic loop length T (all)"),
            FieldSpec("d_loop", "str", required=False, description="dyadic bus-line length D (all)"),
            FieldSpec("slip", "str", required=False, description="the slip T - D"),
            FieldSpec("beat", "str", required=False, description="one beat = D/|T-D| laps"),
            FieldSpec("s1_catches", "int", required=False, description="Slip 1 catches"),
            FieldSpec("s2_catches", "int", required=False, description="Slip 2 catches"),
            FieldSpec("s3_catches", "int", required=False, description="Slip 3 catches"),
            FieldSpec("s4_catches", "int", required=False, description="Slip 4 catches"),
            FieldSpec("approaching", "int", required=False, description="catch points, gap closing"),
            FieldSpec("receding", "int", required=False, description="catch points, gap opening"),
            FieldSpec("x_gap_min", "str", required=False, description="smallest x-gap at a catch"),
            FieldSpec("x_gap_max", "str", required=False, description="largest x-gap at a catch"),
            FieldSpec("z_gap_min", "str", required=False, description="smallest z-gap at a catch"),
            FieldSpec("z_gap_max", "str", required=False, description="largest z-gap at a catch"),
            FieldSpec("diff_abs_max", "str", required=False,
                      description="max |x-gap − z-gap| — the y-projection (0 = congruent / locked)"),
            FieldSpec("gap_points", "str", required=False,
                      description="JSON [{lap,x_gap,z_gap,diff,direction}] — the gauge plot"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "laps_max", "int", default=4096, bounds={"min": 1, "max": 8192},
                description="ceiling on the laps a single run may scan",
                ontological_impact="more laps = a longer slice of the slip's beat structure (and a longer "
                                   "coherence horizon to probe under a tiny detune)",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/quad-slip"
