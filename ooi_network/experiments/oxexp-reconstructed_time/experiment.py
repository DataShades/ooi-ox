"""
Reconstructed Time — "Experiment 01" (CR LDD-Alpha7-001, schema skeleton)
=========================================================================
The first First-Follower experiment.  Participants collectively reconstruct a
single day by claiming one of the **1440 minutes** (00:00–23:59) and binding an
image to it.  A minute is a slot; each slot can be filled exactly once; the cycle
completes when all 1440 minutes are claimed.

Scope in this CR (platform build)
---------------------------------
This module ships the *rules* that the platform needs to host the experiment:
  * the record schema (`minute_index`, `image_hash`),
  * validation (minute in 0–1439, unique, image hash present),
  * cycle semantics (`total_slots = 1440`, completion detection),
  * the cycle-completion lifecycle hook.

Deferred to Phase 3 (see the CR roadmap) and marked `# Phase 3` below:
  * the mobile web camera capture API that produces `image_hash`,
  * the automated CKAN dataset publishing pipeline fired on cycle completion.
These are intentionally inert stubs so the platform can be verified now and the
real I/O can be dropped in without touching the platform.
"""

import logging
from typing import Any, Optional, Tuple

from daemon.experiment_base import (
    ExperimentBase, ExperimentInstance, FieldSpec,
)

log = logging.getLogger("experiments.reconstructed_time")

MINUTES_PER_DAY = 1440   # 24 h × 60 min — the fixed slot count for one cycle


class ReconstructedTimeExperiment(ExperimentBase):
    slug = "reconstructed_time"
    title = "Reconstructed Time"
    description = "Collectively reconstruct one day — 1440 minutes, one image each."
    version = "0.1-skeleton"
    physics_engine = "pi_spigot"
    total_slots = MINUTES_PER_DAY

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        return (
            FieldSpec("minute_index", "int", required=True,
                      description="claimed minute of the day, 0–1439"),
            FieldSpec("image_hash", "str", required=True,
                      description="SHA-256 of the captured image bound to the slot"),
        )

    def record_key(self, record: dict) -> Any:
        # Coerce to int so slot identity, dedup, and next_free_key all agree
        # regardless of whether minute_index arrived as an int or a JSON string.
        try:
            return int(record.get("minute_index"))
        except (TypeError, ValueError):
            return record.get("minute_index")

    def validate(self, record: dict,
                 existing_keys) -> Tuple[bool, Optional[str]]:
        # Base rules: required fields present, int parses, slot not already taken.
        ok, err = super().validate(record, existing_keys)
        if not ok:
            return ok, err
        # Domain rule: the minute must be a real minute of the day.
        minute = int(record["minute_index"])
        if not (0 <= minute < MINUTES_PER_DAY):
            return False, f"minute_index {minute} out of range (0–{MINUTES_PER_DAY - 1})"
        return True, None

    # ── Lifecycle ─────────────────────────────────────────────────────────────
    def on_cycle_complete(self, instance: ExperimentInstance) -> None:
        """All 1440 minutes are filled — the day is reconstructed."""
        log.info("[reconstructed_time] cycle complete for %s — 1440/1440 slots filled",
                 instance.experiment_id)
        self._publish_to_ckan(instance)   # Phase 3 stub

    # ── Phase 3 stubs (deferred — see module docstring) ──────────────────────
    def capture_image(self, *args, **kwargs):
        """# Phase 3: mobile web camera capture → returns an image_hash.

        Deferred to Phase 3.  The platform routes a scanned QR to
        `/capture?experiment_id=...`; that web flow will call into here to
        capture, hash, and submit the image bound to a minute slot.
        """
        raise NotImplementedError(
            "Reconstructed Time camera capture is a Phase 3 deliverable; "
            "the platform exposes the capture route but not the camera flow yet."
        )

    def _publish_to_ckan(self, instance: ExperimentInstance) -> None:
        """# Phase 3: automated CKAN dataset publishing on cycle completion.

        Deferred to Phase 3.  When the day is fully reconstructed this will
        assemble the 1440 image records into an open dataset and publish it via
        the CKAN action API.  For now it is a no-op so cycle completion is safe.
        """
        log.info("[reconstructed_time] CKAN publish is a Phase 3 stub — skipping for %s",
                 instance.experiment_id)
