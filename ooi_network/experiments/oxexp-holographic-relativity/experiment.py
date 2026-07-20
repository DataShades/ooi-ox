"""
oxexp-holographic-relativity — Holographic Relativity I & II (Experiment 06, Alpha 10)
=======================================================================================
A port of the LDD Holographic Relativistic CA Engine onto the OOI substrate as a
**Z=500 experiment layer** — the first two experiments of the Holographic Relativity
series under one plugin: **I — the faithful port** (mode: toy) and **II — the substrate
lens** (mode: substrate).  Design: docs/oxexp-holographic-relativity-design.md; the series
continues as **III — the Rule Space** (docs/oxexp-holographic-relativity-3-design.md).

Two observer frames are evolved for different proper times (Observer A for `local_vdf`
ticks, Observer B for `local_vdf + delta`), serialised into an 84-bit phase space,
stride-5'd into the 4x21 cage (the NodeMatrix, 8:5:8), and isolation-filtered (the anvil
= "2 locks 1") — the survivors are the Phase-Locked Microstate, the sheared bits are the
Algorithmic Exhaust, their count is the Entropy.

This module is the stdlib-only **plugin contract** — schema, settings, hooks.  The engine
lives in `daemon/holographic_ca.py`; the SoA wires the caused `/tick`.  **Causally gated:**
the physics only advances when an `[EXO]` cause (UI input / script / ratchet) issues a
tick — there is no free-running loop.  It rides Z=500 and changes no core physics.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class HolographicRelativityExperiment(ExperimentBase):
    slug = "holographic_relativity"
    title = "Holographic Relativity"
    description = ("Holographic Relativity I & II: two relativistic VDF observer-frames confined "
                   "into a 4x21 cage; the algorithmic exhaust is the shear (ported LDD Holographic "
                   "CA Engine). I = the faithful port (mode toy); II = the substrate lens (mode "
                   "substrate).")
    version = "0.1"
    physics_engine = "causal_set"     # rides the Z=500 stratum — no new substrate engine
    total_slots = None                # caused ticks; open-ended (a cadence run is a delta sweep)

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        # One record = one caused tick.  The frames/microstate/exhaust are re-derivable
        # from (seeds, local_vdf, delta_vdf) — deterministic — so only the parameters +
        # the entropy are stored; the tick response carries the full grids for the UI.
        return (
            FieldSpec("seq", "int", required=True,
                      description="caused-tick index (the cadence position)"),
            FieldSpec("local_vdf", "int", required=True,
                      description="Observer A baseline ticks"),
            FieldSpec("delta_vdf", "int", required=True,
                      description="informational relativity (delta) — Observer B offset"),
            FieldSpec("entropy", "int", required=False,
                      description="algorithmic exhaust — count of bits sheared by the anvil"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        # 4th consumer of the Alpha 9 settings/grants capability.
        return (
            SettingSpec(
                "mode", "enum", default="toy",
                bounds={"choices": ["toy", "substrate"]},
                description="toy = the mod-2 CA engine (Phase A); substrate = the lens over "
                            "real crypto_core NodeMatrix frames (Phase B)",
                ontological_impact="substrate evolves real ratchet frames; delta = the real "
                                    "cross-stratum Clock-Delta",
                participant_visible=True),
            SettingSpec(
                "seed_a", "enum", default="checkerboard",
                bounds={"choices": ["checkerboard", "stripes", "vacuum"]},
                description="Observer A seed frame (checkerboard = dyadic still-life)",
                participant_visible=True),
            SettingSpec(
                "seed_b", "enum", default="stripes",
                bounds={"choices": ["checkerboard", "stripes", "vacuum"]},
                description="Observer B seed frame (stripes = ordered lattice)",
                participant_visible=True),
            SettingSpec(
                "local_vdf_max", "int", default=512, bounds={"min": 1, "max": 4096},
                description="ceiling on the Observer A baseline (local_vdf) a tick may request",
                participant_visible=True),
            SettingSpec(
                "delta_range", "int", default=512, bounds={"min": 1, "max": 4096},
                description="ceiling on |delta_vdf| a tick may request",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        # The three-panel relativistic dashboard (caused ticks; no free-run).
        return f"/relativity?experiment_id={experiment_id}"
