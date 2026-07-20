"""
oxexp-cx — CX: Code Experience (Experiment, Alpha 13)
=====================================================
The **19th-position confinement**: the active experiment on the SoA that admits and
confines *personas* (Starl3n @13, ...) and registers their **phase-locked, moment-keyed
code commitments** — the OOI-native re-base of the static code anchor onto verifiable
TIME.  A persona presents a PoW grounding; the experiment mints a MOMENT-KEY bound to the
ratchet moment ("2 locks 1"); the persona folds + seals a folder checksum locally and
registers it; the durable evidentiary record lands on mldata.

Two layers (see docs/cx-experiment-design.md):
  * the github key MOVES the bytes (the activity) — never touches the OOI;
  * the OOI seal IS the accountability (the moment-keyed checksum) — never touches github.

This module is the stdlib-only **plugin contract** — it declares the experiment so the
catalog (`GET /experiments/available`) and the Observatory surface it, and documents the
shape of one phase-locked act.  The phase-lock *flow* is the SoA's bespoke `/cx/*` endpoints
(`daemon/cx_phaselock.py` + the durable per-persona registry); like `oxexp-causal-history`,
the plugin declares the identity + rules while the engine logic lives in the daemon.  It
changes no core physics (the freeze invariant): the moment-key is folded at the resolver via
the federation seed-anchor pattern, never inside `crypto_core`.

Singleton: unlike a participant-genesis experiment, CX is ONE running confinement (the 19th
position).  The SoA genesis-es it once on boot (`_ensure_cx_singleton`) so it is live +
Observatory-visible; personas phase-lock against it.  `capture_route` → `/cx` (the read-only
registry view).
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec


class CXExperiment(ExperimentBase):
    slug = "cx"
    title = "CX — Code Experience"
    description = ("The 19th-position confinement: personas phase-lock and register verifiable, "
                   "moment-keyed code commitments (the evidentiary record → mldata).")
    version = "alpha-13.0"
    physics_engine = "causal_set"     # rides the resolved-time / federation family — no new engine (freeze)
    total_slots = None                # open-ended: personas + their acts are unbounded

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        # One accepted record = one phase-locked act.  The bespoke /cx/register flow records
        # these into the durable per-persona registry; this schema documents their shape.
        return (
            FieldSpec("persona", "str", required=True,
                      description="the persona id (cxp-...) that phase-locked"),
            FieldSpec("area", "str", required=True,
                      description="the signed folder / area label (e.g. ooi_network/deploy)"),
            FieldSpec("commitment", "str", required=True,
                      description="the folder's content commitment (the sealed tree digest)"),
            FieldSpec("checksum", "str", required=True,
                      description="the moment-keyed seal — reproduced by anyone at reveal"),
            FieldSpec("moment", "str", required=True,
                      description="the verifiable TIME — the ratchet moment the lock occurred at"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("moment")   # one act per ratchet moment (monotonic, unique)

    def capture_route(self, experiment_id: str) -> str:
        # The read-only CX registry view (personas + their phase-locked acts).
        return "/cx"
