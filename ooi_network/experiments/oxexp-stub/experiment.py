"""
Stub Experiment — the copy-me template for experiment builders
==============================================================
This is the smallest valid OOI experiment, and the reference every new experiment
is cloned from. It is a real, genesis-able experiment (slug "stub") — stand it up
to see the platform host an experiment end to end — but its main job is to *teach*
the contract. Read the comments top to bottom; see README.md for the prose guide.

How an experiment is discovered
-------------------------------
Drop a folder named `oxexp-<your-slug>/` into `ooi_network/experiments/` containing
an `experiment.py` (this file) with one `ExperimentBase` subclass that sets a
`slug`. The platform path-loads it automatically — no central registration, no
edit to any core file. (Folders are path-loaded, so the `oxexp-` hyphen is fine and
you can keep your experiment in its own external git repo.)

Dependency discipline
---------------------
An experiment defines *rules*, not transport. Import only the standard library +
`daemon.experiment_base`. The platform owns the channel, crypto, ledger, and UI;
your plugin stays pure and dependency-light so it can't destabilise the core.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec


class StubExperiment(ExperimentBase):
    # ── Metadata (required: slug; the rest are shown in the Observatory/API) ──
    slug = "stub"                       # canonical id used in URLs, the ledger, seeds
    title = "Stub Experiment"           # human-friendly name
    description = "Copy-me template: one free-text token per unique slot."
    version = "1.0"
    physics_engine = "game_of_life"     # default [ENDO] engine for the channel
    total_slots = None                  # None = open-ended (no automatic cycle)

    # ── Cross-experiment reference (optional) ──
    # kind = "standalone"  (default) — genesis'd into its own channel.
    # kind = "augmentation" + augments = ("<host-slug>",) — a capability that acts
    #   INSIDE another experiment's channel (see oxexp-ontological_echoes for an
    #   example); never genesis'd standalone.

    # ── Schema: the fields one submitted record carries (kind ∈ "int" | "str") ──
    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("slot", "str", required=True,
                      description="unique slot identity for this record"),
            FieldSpec("token", "str", required=True,
                      description="free-text payload stored in the slot"),
        )

    # ── Slot identity: two records with the same key occupy the same slot ──
    def record_key(self, record: dict) -> Any:
        return record.get("slot")

    # Optional overrides you may implement (defaults live in ExperimentBase):
    #   validate(record, existing_keys) -> (ok, error)    # add domain rules
    #   is_cycle_complete(count) -> bool                  # fixed-size cycles
    #   next_free_key(existing_keys)                       # server-assigned slots
    #   on_genesis / on_record / on_cycle_complete         # lifecycle hooks
    #   capture_route(experiment_id) -> str                # where the QR routes
