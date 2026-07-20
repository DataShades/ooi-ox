"""
oxexp-xor — The XOR Gate (Experiment — the v2 sponge witness)
=============================================================
The XOR read FROM THE A-PRIORI: an OPEN/CLOSED gate (the shared prior as reference input) + the SPONGE that
absorbs an open difference by RE-GROUNDING it on the prior.

  GATE  ``XOR(claim, prior)`` — CLOSED = identity with the prior (claim_rate 0); OPEN = a difference. (LDD O/C.)
  SPONGE  the folded witness absorbs an open claim iff the claim is GROUNDED on the shared prior (folded →
        re-expressible on the witness's fold — this is *attest*). Grounded → ABSORBED (re-closes, the
        difference metabolised). Un-groundable (bare / not-yet-folded) → a RESIDUAL E (the anti-causal bit;
        the trust-decay signal).

Absorption is RE-GROUNDING on the prior, NEVER a tolerance — a grounded difference of any size absorbs; an
ungrounded one leaves the residual E regardless of size.

stdlib-only plugin contract. Engine: ``daemon/xor.py`` (reuses ``double_hinge.fold_of``); page:
``client/causal/xor.html`` at ``/xor``. A readout over the frozen substrate (``physics_engine = causal_set``).

Design: ``docs/oxexp-xor-design.md``.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class XorGateExperiment(ExperimentBase):
    slug = "xor"
    title = "The XOR Gate"
    description = ("The XOR read from the a-priori: an open/closed gate (identity with the shared prior = "
                   "closed; a difference = open) plus the sponge that ABSORBS an open difference by "
                   "re-grounding the claim on the prior (grounded → absorbed / re-closed; un-groundable → a "
                   "residual E). The v2 sponge witness — absorption, not comparison; re-grounding, not a tolerance.")
    version = "0.1"
    physics_engine = "causal_set"     # rides Z=500 — a readout, no new substrate engine (freeze)
    total_slots = None                # open-ended; the dataset accretes one row per run

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("seq", "int", required=True, description="run index (the row's slot)"),
            FieldSpec("claim_rate", "str", required=True, description="the claim's relational stance (0 = the prior itself)"),
            FieldSpec("witness_rate", "str", required=True, description="the sponge (the folded witness)'s stance"),
            FieldSpec("claim_bare", "str", required=False, description="a structurally un-groundable claim (no fold)"),
            FieldSpec("claim_laps", "str", required=False, description="the claim's own observation window (grounding)"),
            FieldSpec("laps", "int", required=True, description="the sponge's observation window"),
            FieldSpec("claim_fold", "str", required=False, description="the claim's fold (~4.23 if grounded, else none)"),
            FieldSpec("witness_fold", "str", required=False, description="the sponge's fold (~4.23)"),
            FieldSpec("gate_open", "str", required=False, description="XOR(claim, prior): open (differs) or closed (identity)"),
            FieldSpec("absorbed", "str", required=False, description="the sponge re-grounded the claim on the prior?"),
            FieldSpec("residual_E", "int", required=False, description="the anti-causal E bit — un-groundable remainder (0/1)"),
            FieldSpec("re_closed", "str", required=False, description="gate re-closed (identity or absorbed)?"),
            FieldSpec("state", "str", required=False, description="closed-identity | closed-absorbed | open-residual"),
        )

    def record_key(self, record: dict) -> Any:
        return record.get("seq")

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        return (
            SettingSpec(
                "laps_max", "int", default=262144, bounds={"min": 1, "max": 1048576},
                description="ceiling on the laps the sponge / claim may scan (grounding needs laps > the witness horizon)",
                ontological_impact="more laps lets a not-yet-folded claim ground (fold) so the sponge can absorb it",
                participant_visible=True),
        )

    def capture_route(self, experiment_id: str) -> str:
        return "/xor"
