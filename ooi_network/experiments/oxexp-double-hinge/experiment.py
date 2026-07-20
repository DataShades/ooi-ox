"""
oxexp-double-hinge — The Double Hinge (Experiment)
==================================================
Crosses the two ends of the hinge staircase as ORTHOGONAL axes meeting at the fold (0.5, 0.5):

  X — ONTOLOGICAL (being):   the 'is' becomes resolvable — the EMERGENCE (the inter-actor residual
      first resolves at the ground scale).  Driven by the relational difference ``rate_eps``.
  Y — ONTO-EPISTEMIC (knowing):  an observer at precision ``Pi`` first REGISTERS the difference — the
      HORIZON.  Driven by ``Pi``.

Knowing tracks being when the observer's precision matches the ground (coherent Pi ≈ 4 = the baseline's
own readout_dp); coarser Pi → knowing LAGS, finer Pi → knowing LEADS (over-precision — the Pi=5 regime).
The slip is measured in HALF-LIVES (octaves) from the fold.  The witness is the experimenter (the third
of Pi=3's two-actors-plus-one).

stdlib-only plugin contract.  Engine: ``daemon/double_hinge.py`` (reuses ``figure2_coincidence`` + the
pinned ``quad_slip.BASELINE``); page: ``client/causal/double-hinge.html`` at ``/double-hinge``.  A readout
over the frozen substrate (``physics_engine = causal_set``, Z=500).

Design: ``docs/oxexp-double-hinge-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class DoubleHingeExperiment(ExperimentBase):
    slug = "double-hinge"
    title = "The Double Hinge"
    description = ("The ontological emergence of the shared 'is' (being — driven by the relational "
                   "difference) crossed orthogonally with its onto-epistemic reading (knowing — driven by "
                   "observer precision Pi), meeting at the fold (0.5, 0.5). Knowing tracks being when Pi "
                   "matches the ground; the slip off the fold is measured in half-lives. The witness is "
                   "the experimenter.")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; the dataset accretes one row per run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("rate_eps", "str", required=True,
                      description="the relational difference driving BEING (the ontological onset)"),
            FieldSpec("laps", "int", required=True, description="laps scanned"),
            FieldSpec("dp_ont", "int", required=False,
                      description="the ground reference precision (unit difference emerges at the baseline bit-onset)"),
            FieldSpec("being_lap", "str", required=False,
                      description="the ontological onset — the lap the 'is' becomes resolvable (137 at unit difference)"),
            FieldSpec("ground_halfbit", "str", required=False, description="the ground resolvability threshold"),
            FieldSpec("coherent_pi", "str", required=False,
                      description="the observer precision where knowing meets being (≈ the baseline's own readout_dp)"),
            FieldSpec("coherent_slip", "str", required=False,
                      description="the slip at the coherent Pi (half-lives from the fold)"),
            FieldSpec("n_coherent", "int", required=False,
                      description="Pi values within half a half-life of the fold"),
            FieldSpec("settled", "str", required=False,
                      description="true iff the fold is bracketed (a lagging AND a leading Pi observed) — the "
                                  "coherent Pi is trustworthy; false = under-observed (raise laps)"),
            FieldSpec("witness_horizon", "str", required=False,
                      description="laps needed to LOCATE the fold (the coherent Pi's own knowing); "
                                  "'none' when under-observed"),
            FieldSpec("points", "str", required=False,
                      description="JSON [{pi,quantum,knowing_lap,slip_octaves,regime}] — the precision sweep"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "laps_max", "int", default=262144, bounds={"min": 1, "max": 1048576},
                description="ceiling on the laps a single run may scan (coarse Pi needs deep horizons)",
                ontological_impact="more laps lets coarse-Pi knowing be read (the far-lagging horizons)",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/double-hinge"
