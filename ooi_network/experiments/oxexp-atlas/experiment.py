"""
oxexp-atlas — The OOI Atlas (Experiment, Alpha 13)
==================================================
The three-layer self-presenting visualization (design: docs/ooi-atlas-design.md): the **Idea Model**
encapsulating the **CX / OX / SX** logical models, built upon the LDD **Complex Theory** (grounded on the
live `/onto` charts).  A *singleton*, like `oxexp-cx` — it does not collect records; it is a live,
Observatory-visible **map of the system** that reads the live registries (experiments + federation + code)
and presents the codebase's own README / reference / planning files as content.

This module is the stdlib-only plugin **declaration**; the page is `client/atlas/atlas.html` (the dashboard
serves `/atlas` + the whitelisted `/atlas/doc` content route). The SoA genesis-es it once on boot
(`_ensure_singleton("atlas")`), so it appears on the Observatory.  `capture_route` → `/atlas`.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec


class AtlasExperiment(ExperimentBase):
    slug = "atlas"
    title = "The OOI Atlas"
    description = ("A three-layer self-presenting map of the OOI — the Idea Model over the CX/OX/SX logical "
                   "models over the LDD Complex Theory; grounded on the live registries + the /onto charts.")
    version = "alpha-13.0"
    physics_engine = "causal_set"     # rides the resolved-time family — no new engine (freeze)
    total_slots = None                # a presentation singleton, not a record collector

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        # The Atlas presents; it does not collect. One nominal field documents the layer/view shape.
        return (FieldSpec("view", "str", required=True,
                          description="the layer/view presented (idea | cx | ox | sx | theory)"),)

    def record_key(self, record: dict) -> Any:
        return record.get("view")

    def capture_route(self, experiment_id: str) -> str:
        return "/atlas"
