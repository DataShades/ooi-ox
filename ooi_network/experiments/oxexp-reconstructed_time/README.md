# oxexp-reconstructed_time — Reconstructed Time

**Status: Alpha (Experiment 01)** · the first First-Follower experiment.

## What it is

Participants collectively reconstruct a single **day** by claiming one of the
**1440 minutes** (00:00–23:59) and binding a captured photo to it. A minute is a
slot; each slot fills exactly once (atomic minute lock); the cycle completes when
all 1440 minutes are claimed, which assembles + (optionally) publishes an open
dataset to CKAN.

## Flow

Scan QR → `/capture?experiment_id=…` → the server hands out the next free minute →
the phone camera captures a square JPEG → it's stored (`OOI_CAPTURE_DIR`) and the
record (`minute_index`, `image_hash`) is bound to the slot → on the 1440th the
cycle completes and `daemon/ckan_publish.py` exports `dataset.json` (live CKAN push
only when `OOI_CKAN_URL`+`OOI_CKAN_API_KEY` are set). The read-only Observatory
grid (`/grid?experiment_id=…`) shows the day filling in.

## Rules (`experiment.py`)

- `total_slots = 1440`; `record_key` = `minute_index` (coerced to int).
- `validate()` enforces `0 ≤ minute_index < 1440` + uniqueness + `image_hash`.
- `next_free_key()` (default) hands out the lowest unfilled minute.
- `on_cycle_complete()` triggers the dataset export.

Images live on the filesystem, never in the physics-only Postgres anchor.
