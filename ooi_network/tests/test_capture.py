#!/usr/bin/env python3
"""
Tests for the Reconstructed Time capture plane — CR LDD-Alpha7-002 (Phase 3).

Covers the participant capture flow's pure/offline pieces:
  * server-assigned minute allocation (`next_free_minute`) + the atomic minute
    lock (duplicate slot → the 409 source),
  * the grid feed (`minutes_view`) and `[EXO]` moderation (`remove`),
  * the filesystem image store (`capture_store`: hashing, save path, url, remove),
  * the CKAN export stub (`ckan_publish`: writes dataset.json, no network),
  * the `EXPERIMENT_RECORD` ledger emitter shape.

No network, no Dash, no Postgres, no real camera. Uses a temp OOI_CAPTURE_DIR so
nothing is written into the repo.

Run from the project root:
    python ooi_network/tests/test_capture.py
Exit code 0 = all pass, 1 = failure.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import capture_store                       # noqa: E402
from daemon import causal_ledger as cl                 # noqa: E402
from daemon import ckan_publish                        # noqa: E402
from daemon import experiment_registry as registry     # noqa: E402

_SEED = "TEST_GENESIS_SEED"


# ── Minute allocation + atomic lock ──────────────────────────────────────────

def test_next_free_minute_advances_and_skips_filled():
    registry.reset()
    exp = registry.genesis("reconstructed_time", _SEED)
    assert exp.next_free_minute() == 0, "first free slot is minute 0"

    ok, err = exp.submit({"minute_index": 0, "image_hash": "h0", "image_url": "/c/0"})
    assert ok, err
    assert exp.next_free_minute() == 1, "after filling 0, next free is 1"

    # Fill a later slot; the allocator returns the LOWEST free minute, not max+1.
    ok, _ = exp.submit({"minute_index": 5, "image_hash": "h5", "image_url": "/c/5"})
    assert ok
    assert exp.next_free_minute() == 1, "lowest free slot, skipping filled ones"


def test_duplicate_minute_is_the_409_source():
    registry.reset()
    exp = registry.genesis("reconstructed_time", _SEED)
    ok, _ = exp.submit({"minute_index": 7, "image_hash": "h", "image_url": "/c/7"})
    assert ok
    ok, err = exp.submit({"minute_index": 7, "image_hash": "h2", "image_url": "/c/7b"})
    assert not ok, "a filled minute must be rejected"
    # The SoA maps this exact message to HTTP 409 (the 'already observed' screen).
    assert "already filled" in (err or ""), f"409 path must say 'already filled': {err!r}"


def test_minutes_view_and_remove():
    registry.reset()
    exp = registry.genesis("reconstructed_time", _SEED)
    exp.submit({"minute_index": 3, "image_hash": "h3",
                "image_url": "/captures/x/0003.jpg", "timestamp": "t"})
    view = exp.minutes_view()
    assert len(view) == 1
    row = view[0]
    assert row["minute_index"] == 3 and row["state"] == "filled"
    assert row["image_url"] == "/captures/x/0003.jpg"

    assert exp.remove(3) is True, "remove must free a filled slot"
    assert exp.remove(3) is False, "removing an empty slot returns False"
    assert exp.next_free_minute() == 0, "removed slot is free again"


# ── Filesystem image store ───────────────────────────────────────────────────

def test_capture_store_hash_save_url_remove():
    saved = os.environ.get("OOI_CAPTURE_DIR")
    tmp = tempfile.mkdtemp(prefix="ooi_captures_")
    os.environ["OOI_CAPTURE_DIR"] = tmp
    try:
        blob = b"\xff\xd8\xff fake-jpeg-bytes"
        h1 = capture_store.hash_bytes(blob)
        h2 = capture_store.hash_bytes(blob)
        assert h1 == h2 and len(h1) == 64, "hash is deterministic SHA-256 hex"

        assert capture_store.url("exp_x", 7) == "/captures/exp_x/0007.jpg"

        returned = capture_store.save("exp_x", 7, blob)
        assert returned == h1, "save returns the image hash"
        assert capture_store.abspath("exp_x", 7).read_bytes() == blob
        assert capture_store.exists("exp_x", 7) is True

        assert capture_store.remove("exp_x", 7) is True
        assert capture_store.exists("exp_x", 7) is False
        assert capture_store.remove("exp_x", 7) is False
    finally:
        if saved is None:
            os.environ.pop("OOI_CAPTURE_DIR", None)
        else:
            os.environ["OOI_CAPTURE_DIR"] = saved


# ── CKAN export stub ─────────────────────────────────────────────────────────

def test_ckan_publish_writes_manifest_and_stubs_without_creds():
    saved_dir = os.environ.get("OOI_CAPTURE_DIR")
    saved_url = os.environ.pop("OOI_CKAN_URL", None)
    saved_key = os.environ.pop("OOI_CKAN_API_KEY", None)
    tmp = tempfile.mkdtemp(prefix="ooi_captures_")
    os.environ["OOI_CAPTURE_DIR"] = tmp
    try:
        assert ckan_publish.is_configured() is False
        records = [
            {"minute_index": 1, "image_hash": "a", "image_url": "/c/1", "timestamp": "t1"},
            {"minute_index": 0, "image_hash": "b", "image_url": "/c/0", "timestamp": "t0"},
        ]
        summary = ckan_publish.publish("exp_x", "reconstructed_time", records, title="RT")
        assert summary["ckan"] == "stub", "no creds ⇒ stub (no network)"
        assert summary["count"] == 2

        manifest = json.loads(capture_store.manifest_path("exp_x").read_text(encoding="utf-8"))
        assert manifest["experiment_id"] == "exp_x" and manifest["count"] == 2
        # Records are sorted by minute_index in the manifest.
        assert [r["minute_index"] for r in manifest["records"]] == [0, 1]
    finally:
        if saved_dir is None:
            os.environ.pop("OOI_CAPTURE_DIR", None)
        else:
            os.environ["OOI_CAPTURE_DIR"] = saved_dir
        if saved_url is not None:
            os.environ["OOI_CKAN_URL"] = saved_url
        if saved_key is not None:
            os.environ["OOI_CKAN_API_KEY"] = saved_key


# ── Ledger emitter shape ─────────────────────────────────────────────────────

def test_experiment_record_ledger_event_shape():
    captured = []
    orig = cl.emit
    cl.emit = lambda ev: captured.append(ev)
    try:
        cl.experiment_record(
            experiment_id="exp_x", slug="reconstructed_time",
            minute_index=0, image_hash="abc", image_url="/captures/exp_x/0000.jpg",
        )
        cl.experiment_record_removed(
            experiment_id="exp_x", slug="reconstructed_time", minute_index=0,
        )
    finally:
        cl.emit = orig
    assert captured[0]["event_type"] == "EXPERIMENT_RECORD"
    for key in ("experiment_id", "slug", "minute_index", "image_hash", "image_url"):
        assert key in captured[0], f"EXPERIMENT_RECORD missing '{key}'"
    assert captured[1]["event_type"] == "EXPERIMENT_RECORD_REMOVED"


def _main() -> int:
    tests = [
        test_next_free_minute_advances_and_skips_filled,
        test_duplicate_minute_is_the_409_source,
        test_minutes_view_and_remove,
        test_capture_store_hash_save_url_remove,
        test_ckan_publish_writes_manifest_and_stubs_without_creds,
        test_experiment_record_ledger_event_shape,
    ]
    failures = 0
    for t in tests:
        try:
            t()
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {t.__name__}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"ERROR {t.__name__}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS  {t.__name__}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_main())
