#!/usr/bin/env python3
"""
Tests for the [ENDO-perf] VDF off-loop offload (review §6 — reliability).

The drag engines are deliberately CPU-bound. Running them inline on the gateway's
asyncio event loop stalls the whole gossip mesh; offloading them to a worker pool
keeps the loop responsive. These tests assert two things:

  1. Correctness — the offloaded result is byte-identical to the inline result
     for every engine (offload changes *where* the physics runs, not the result,
     so the [ENDO] causal ratchet is untouched).
  2. Responsiveness — with offload on, a heartbeat coroutine keeps ticking while
     heavy drag computations run; with offload off (inline), the loop is starved.

Run from the project root:
    python ooi_network/tests/test_vdf_offload.py
Exit code 0 = all pass, 1 = failure.
"""

import asyncio
import os
import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import crypto_core as cc   # noqa: E402

_ENGINES = ["pi_spigot", "game_of_life", "chaos_map", "prime_sieve"]
_TARGET = 5000
_HASH = 0x0123456789ABCDEF


def test_offload_matches_inline():
    """Offloaded drag == inline drag for every engine (byte-identical physics)."""
    async def check():
        os.environ.pop("OOI_VDF_WORKERS", None)            # offload on (default)
        for eng in _ENGINES:
            offloaded = await cc.compute_drag_coefficient_async(_TARGET, _HASH, eng)
            inline = cc.calculate_drag_coefficient(_TARGET, _HASH, eng)
            assert offloaded == inline, f"{eng}: offloaded {offloaded!r} != inline {inline!r}"
            assert len(offloaded) == 1, f"{eng}: drag must be a single hex char"
    asyncio.run(check())


def test_inline_fallback_when_disabled():
    """OOI_VDF_WORKERS=0 disables the pool and computes inline (still correct)."""
    async def check():
        os.environ["OOI_VDF_WORKERS"] = "0"
        try:
            assert cc._get_vdf_pool() is None, "pool must be disabled at 0 workers"
            got = await cc.compute_drag_coefficient_async(_TARGET, _HASH, "chaos_map")
            assert got == cc.calculate_drag_coefficient(_TARGET, _HASH, "chaos_map")
        finally:
            os.environ.pop("OOI_VDF_WORKERS", None)
    asyncio.run(check())


async def _drive(engine: str, n_tasks: int) -> int:
    """Run n_tasks heavy drag computations while a heartbeat coroutine counts
    how many times it gets to run.  Returns the heartbeat tick count."""
    counter = [0]
    stop = asyncio.Event()

    async def heartbeat():
        while not stop.is_set():
            counter[0] += 1
            await asyncio.sleep(0)

    hb = asyncio.create_task(heartbeat())
    await asyncio.sleep(0)   # let the heartbeat start before the load
    await asyncio.gather(*[
        cc.compute_drag_coefficient_async(_TARGET, _HASH + i, engine)
        for i in range(n_tasks)
    ])
    stop.set()
    await hb
    return counter[0]


def test_event_loop_stays_responsive_under_offload():
    """The loop keeps regaining control during offloaded VDF; inline starves it.

    With a thread pool the GIL still serialises pure-Python engines, so the loop
    does not run *continuously* — but it regains control roughly once per
    interpreter switch interval instead of being frozen for the whole VDF batch.
    The robust, non-flaky signal is therefore: offload lets the loop tick
    strictly more than the inline path, where each computation blocks fully.
    """
    os.environ.pop("OOI_VDF_WORKERS", None)              # offload ON (thread pool)
    pool_ticks = asyncio.run(_drive("chaos_map", 32))

    os.environ["OOI_VDF_WORKERS"] = "0"                   # offload OFF (inline)
    try:
        inline_ticks = asyncio.run(_drive("chaos_map", 32))
    finally:
        os.environ.pop("OOI_VDF_WORKERS", None)

    print(f"      (loop ticks during 32 VDFs — offload={pool_ticks}, inline={inline_ticks})")
    assert pool_ticks > inline_ticks, (
        f"offload should keep the loop more responsive than inline "
        f"(offload={pool_ticks}, inline={inline_ticks})"
    )


def _main() -> int:
    tests = [
        test_offload_matches_inline,
        test_inline_fallback_when_disabled,
        test_event_loop_stays_responsive_under_offload,
    ]
    failures = 0
    try:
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
    finally:
        cc.shutdown_vdf_pool()
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_main())
