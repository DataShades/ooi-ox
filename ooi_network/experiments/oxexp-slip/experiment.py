"""
oxexp-slip — The Slip (Experiment, Alpha 13)
============================================
The figure-2 dynamical reading of THE SLIP as a first-class OOI experiment: it RUNS the slip geometry
(A's triadic loop vs B's (11.5, 0.5) dyadic bus line; the prime mask; the constructed yellow dot) and
emits the dataset it generates -- one record per run.

This module is the stdlib-only **plugin contract** -- schema, settings, routing.  The engine lives in
`daemon/slip.py` (which REUSES the authoritative `figure2_coincidence.py`, never modifying it); the page
is `client/causal/slip.html` (served at `/slip`).  A readout over the frozen substrate's geometry
(`physics_engine = causal_set`, Z=500); no core physics.

Design: `docs/oxexp-slip-design.md` and `docs/onto-epistemic-number.md` §5-6 (the slip -> linearity).
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class SlipExperiment(ExperimentBase):
    slug = "slip"
    title = "The Slip"
    description = ("The figure-2 dynamical reading of the slip — A's triadic loop vs B's (11.5, 0.5) "
                   "dyadic bus line through the prime mask; each run is a dataset row.")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; the dataset accretes one row per run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        # One record = one run of the figure-2 reading.  Deterministic, so the parameters + the key
        # outputs are stored; the full windows/loops are re-derivable from them via daemon/slip.
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("mask", "str", required=True,
                      description="prime-mask box x0,y0,x1,y1"),
            FieldSpec("yellow", "str", required=True,
                      description="yellow-dot mode (construct|origin|apex|node|arc)"),
            FieldSpec("laps", "int", required=True,
                      description="laps scanned (default: one beat)"),
            FieldSpec("t_triadic", "str", required=False, description="A's triadic loop length T"),
            FieldSpec("d_dyadic", "str", required=False, description="B's dyadic bus-line length D"),
            FieldSpec("slip", "str", required=False, description="the slip T - D"),
            FieldSpec("beat_laps", "str", required=False, description="one beat = D/|T-D| laps"),
            FieldSpec("windows", "str", required=False, description="B's mask windows (arc intervals)"),
            FieldSpec("coincidences", "int", required=False,
                      description="catches at A's yellow-dot arrival"),
            FieldSpec("catch_laps", "str", required=False,
                      description="the laps B was caught (JSON list) — for the 4×21 NodeMatrix grid"),
            FieldSpec("first_catch_lap", "int", required=False,
                      description="lap of the first catch (omitted if none)"),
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
        return "/slip"
