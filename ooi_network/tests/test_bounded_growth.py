#!/usr/bin/env python3
"""
Tests for the bounded gateway collections (review §6 — reliability).

The long-running gateway previously grew two collections without limit:
  * seen_msg_ids — per group + per DM gossip de-dup sets
  * GroupBus.history — the late-joiner catch-up log
Both are now capped, so a never-restarted process can't leak memory under
sustained traffic.  These tests pin the cap behaviour and that de-dup still works.

Run from the project root:
    python ooi_network/tests/test_bounded_growth.py
Exit code 0 = all pass, 1 = failure.
"""

import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon.gateway import (   # noqa: E402
    SeenCache, GroupBus, SEEN_CACHE_MAXLEN, HISTORY_MAXLEN,
)


def test_seen_cache_bounds_and_evicts_oldest():
    c = SeenCache(maxlen=5)
    for i in range(20):
        c.add(f"id{i}")
    assert len(c) == 5, f"cache should cap at 5, got {len(c)}"
    # Most-recent ids retained, oldest evicted (FIFO).
    assert "id19" in c and "id15" in c, "recent ids must be retained"
    assert "id0" not in c and "id14" not in c, "oldest ids must be evicted"


def test_seen_cache_dedup_is_idempotent():
    c = SeenCache(maxlen=10)
    c.add("dup")
    c.add("dup")
    c.add("dup")
    assert len(c) == 1, "re-adding the same id must not grow the cache"
    assert "dup" in c
    # membership of an unseen id is False
    assert "never" not in c


def test_seen_cache_default_maxlen():
    assert SeenCache()._maxlen == SEEN_CACHE_MAXLEN


def test_group_history_is_bounded():
    bus = GroupBus("G", "pi_spigot")
    n = HISTORY_MAXLEN + 25
    for i in range(n):
        bus.record({"seq": i, "text": f"m{i}"})
    assert len(bus.history) == HISTORY_MAXLEN, \
        f"history should cap at {HISTORY_MAXLEN}, got {len(bus.history)}"
    seqs = [e["seq"] for e in bus.history]
    assert seqs[-1] == n - 1, "newest message must be retained"
    assert seqs[0] == n - HISTORY_MAXLEN, "history must hold the most-recent window"
    assert 0 not in seqs, "the very first message must have been evicted"


def test_group_history_iterates_in_order_for_catchup():
    # Late-joiner catch-up iterates history in arrival order — deque preserves it.
    bus = GroupBus("G", "pi_spigot")
    for i in range(5):
        bus.record({"seq": i})
    assert [e["seq"] for e in bus.history] == [0, 1, 2, 3, 4]
    assert bool(bus.history) is True   # truthiness used by the catch-up guard


def test_group_history_depth_caps_catchup():
    # Alpha 9: an experiment's history_depth overrides the default catch-up cap.
    bus = GroupBus("G", "pi_spigot", history_depth=3)
    for i in range(5):
        bus.record({"seq": i})
    assert [e["seq"] for e in bus.history] == [2, 3, 4], "only the last 3 retained"
    # 0 = True Present: a late joiner observes no prior messages.
    silent = GroupBus("G0", "pi_spigot", history_depth=0)
    for i in range(5):
        silent.record({"seq": i})
    assert len(silent.history) == 0 and not silent.history, "history_depth 0 = no catch-up"
    # None = the platform default (unchanged).
    assert GroupBus("GD", "pi_spigot").history.maxlen == HISTORY_MAXLEN


def _main() -> int:
    tests = [
        test_seen_cache_bounds_and_evicts_oldest,
        test_seen_cache_dedup_is_idempotent,
        test_seen_cache_default_maxlen,
        test_group_history_is_bounded,
        test_group_history_iterates_in_order_for_catchup,
        test_group_history_depth_caps_catchup,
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
