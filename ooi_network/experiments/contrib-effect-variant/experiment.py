"""
contrib-effect-variant — the first CONTRIBUTED experiment (starl3n).
====================================================================
The Effect Variant / the Fourth-Wall Test: the (0,1,1)-initiated variant of the conjecture, read as
an experiment. NOT part of OOI canon — the contributor (the starl3n persona) is accountable (RACI A)
for the content; design + hypotheses: docs/starl3n-effect-variant-design.md (the W-series).

This folder is SELF-CONTAINED per the contrib contract (docs/contrib-experiments-design.md): the
engine lives beside this file (path-loaded below, because contrib folders are hyphen-named and
path-loaded themselves); core daemons are not imported at all here — the contribution's constants
are its own. The platform discovers this folder via the `contrib-` prefix and registers it
FAIL-CLOSED (it must subclass ContribExperimentBase and name its contributor).
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any, Tuple

from daemon.contrib_base import ContribExperimentBase
from daemon.experiment_base import FieldSpec

# ── the folder's own engine (path-loaded: contrib folders are hyphen-named) ───────────────────────
_HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("contrib_effect_variant_engine",
                                               _HERE / "engine.py")
engine = importlib.util.module_from_spec(_spec)
sys.modules["contrib_effect_variant_engine"] = engine
_spec.loader.exec_module(engine)


class EffectVariantExperiment(ContribExperimentBase):
    # ── standard metadata ─────────────────────────────────────────────────────
    slug = "effect-variant"
    title = "The Effect Variant — the Fourth-Wall Test"
    description = ("The (0,1,1)-initiated variant of the conjecture: the effect primitive (W0) + "
                   "the walled cascades (W1 — the 4th wall AND the 3rd wall of the thick present). "
                   "Contributed by starl3n — not part of OOI canon.")
    version = "0.2"
    physics_engine = "causal_set"
    total_slots = None

    # ── contrib provenance (the visible register) ─────────────────────────────
    contributor = "starl3n"
    provenance = ("docs/starl3n-effect-variant-design.md — the W-series plan (hypotheses stated "
                  "before measurement); NON-CANON: the physical readings are the contributor's "
                  "held conjectures")

    # the folder's engine, exposed for the SoA endpoints (self-containment: the platform reaches
    # the engine THROUGH the plugin, never via daemon/)
    ENGINE = engine

    # ── record schema: one recorded W1 cascade run ────────────────────────────
    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run sequence number"),
            FieldSpec("config", "str", required=True,
                      description="cascade configuration (effect = the 4th wall; compact = the 3rd)"),
            FieldSpec("settle_state", "int", required=True,
                      description="first state from which the row sums hold at 1 (0 = exact throughout)"),
            FieldSpec("net_e_deviation", "int", required=True,
                      description="net E-conservation deviation across the boot ledger"),
            FieldSpec("lag_from_state", "int", required=True,
                      description="state from which given(k) = free(k-1) exactly (-1 = n/a)"),
            FieldSpec("denied_next", "str", required=True,
                      description="the state the wall withholds (O,C,E)"),
            FieldSpec("denied_is_origin_05", "str", required=True,
                      description="'true' when the denied state is the origin's 05 row"),
            FieldSpec("denied_origin_row", "int", required=True,
                      description="which origin row the wall withholds (5 = the 4th wall, 3 = the 3rd; -1 = none)"),
        )

    def record_key(self, record: dict) -> Any:
        return int(record["seq"])

    # The console's "open" link and the QR flow use this route. The DEFAULT routes to the
    # slot-capture flow (/capture), which is wrong for a headless research experiment — an
    # open-ended plugin has no next free slot, so the capture client fails with "the day is
    # complete". Every research experiment points this at its own page; so do we.
    def capture_route(self, experiment_id: str) -> str:
        return f"/contrib/effect-variant?experiment_id={experiment_id}"
