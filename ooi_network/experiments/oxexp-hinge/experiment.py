"""
oxexp-hinge — The Hinge (Experiment, Phase A: the time hinge)
=============================================================
Two causal ACTORS each instantiate the pinned quad-slip baseline (the shared 'is').  A relational
TIME-RATE difference (``rate_eps``) separates them.  Each reads an ADDRESS on the shared 'is' (the
y-projection at the catch, rounded to the readout precision Pi).  A claim is EFFECTUAL across the
actors iff their addresses agree to within one Pi-quantum; the un-agreed part is the slip.

With no difference the 'is' is identical → effectual forever (a pure time offset is absorbed; the
address is frame-independent).  With a difference, effectuality is bounded by the EFFECTUAL HORIZON
≈ quantum / (k·δ·rate_eps) — the cross-actor form of the coherence-horizon 1/difference law.

stdlib-only plugin contract.  Engine: ``daemon/hinge.py`` (reuses ``figure2_coincidence`` + the pinned
``quad_slip.BASELINE``); page: ``client/causal/hinge.html`` at ``/hinge``.  A readout over the frozen
substrate (``physics_engine = causal_set``, Z=500).

Design: ``docs/oxexp-hinge-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class HingeExperiment(ExperimentBase):
    slug = "hinge"
    title = "The Hinge"
    description = ("Two actors share the pinned baseline 'is'; a relational time-rate difference "
                   "separates them. A claim (an address on the shared 'is') stays effectual while the "
                   "actors agree to within one Pi-quantum — up to the effectual horizon. The residual "
                   "is the slip. Phase A of the hinge: epistemics effectual despite relational difference.")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; the dataset accretes one row per run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("rate_eps", "str", required=True,
                      description="relational time-rate difference between the actors (0 = identical 'is')"),
            FieldSpec("space_offset", "str", required=False,
                      description="relational SPACE difference (B's placement non-congruence); a constant the "
                                  "known transform absorbs — the effectual horizon is independent of it"),
            FieldSpec("readout_dp", "int", required=False,
                      description="Pi — the readout precision (one quantum = 10**-dp)"),
            FieldSpec("actor_a_detune", "str", required=False, description="actor A bus-detune (the reference 'is')"),
            FieldSpec("actor_b_detune", "str", required=False, description="actor B bus-detune (A × (1+rate_eps))"),
            FieldSpec("laps", "int", required=True, description="laps scanned"),
            FieldSpec("quantum", "str", required=False, description="the Pi-quantum (effectual tolerance)"),
            FieldSpec("effectual_horizon", "str", required=False,
                      description="first lap the residual exceeds one quantum ('none' = effectual throughout)"),
            FieldSpec("n_catches", "int", required=False, description="catches compared"),
            FieldSpec("n_effectual", "int", required=False, description="catches where the actors agree (≤ 1 quantum)"),
            FieldSpec("effectual_frac", "str", required=False, description="n_effectual / n_catches"),
            FieldSpec("residual_max", "str", required=False,
                      description="largest effectual residual (time-drift only; the slip)"),
            FieldSpec("raw_residual_max", "str", required=False,
                      description="largest raw residual (carries the absorbed constant space offset)"),
            FieldSpec("points", "str", required=False,
                      description="JSON [{lap,addr_a,addr_b,residual,raw_residual,effectual}] — the effectual trace"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "laps_max", "int", default=8192, bounds={"min": 1, "max": 16384},
                description="ceiling on the laps a single run may scan",
                ontological_impact="more laps = a longer reach toward (and past) the effectual horizon",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/hinge"
