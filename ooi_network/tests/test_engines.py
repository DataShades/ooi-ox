#!/usr/bin/env python3
"""
Tests for the physics-engine registry (review §5 — extensibility).

daemon/engines.py is now the single source of truth for engine metadata. These
tests:
  1. Pin the registry to the exact values that were previously hand-duplicated
     across crypto_core / dashboard / swarm, so the refactor changed nothing.
  2. Prove crypto_core dispatches through the registry for every engine and
     falls back to the default for unknown names.
  3. Fail closed if the registry (engines.py) and the drag-function map
     (crypto_core._DRAG_FUNCS) ever drift apart — the one invariant that keeps
     "add an engine in two places" honest.

Run from the project root:
    python ooi_network/tests/test_engines.py
Exit code 0 = all pass, 1 = failure.
"""

import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import crypto_core as cc   # noqa: E402
from daemon import engines             # noqa: E402

# The values that used to be hardcoded in six places — the registry must match.
# All-engine views include the causal_set experiment engine (Z=500); the
# substrate-only views (COLD/WARM/ESCALATION) below stay the core 4 — that split
# is the invariant that keeps an experiment engine out of the swarm ecosystem.
_EXPECTED_Z = {"pi_spigot": 100, "game_of_life": 200, "chaos_map": 300,
               "prime_sieve": 400, "causal_set": 500}
_EXPECTED_COLORS = {
    "pi_spigot": "#00d4ff", "game_of_life": "#22c55e",
    "chaos_map": "#ff6b35", "prime_sieve": "#a855f7", "causal_set": "#e11d48",
}
_EXPECTED_LABELS_BY_Z = {
    100: "Z=100  ·  pi_spigot  (BBP VDF)",
    200: "Z=200  ·  game_of_life  (Conway CA)",
    300: "Z=300  ·  chaos_map  (Logistic Map)",
    400: "Z=400  ·  prime_sieve  (100th Prime)",
    500: "Z=500  ·  causal_set  (Causal ALU)",
}
_EXPECTED_COLD = ["pi_spigot", "game_of_life"]
_EXPECTED_WARM = ["chaos_map", "prime_sieve"]
_EXPECTED_ESCALATION = {
    "pi_spigot": "game_of_life", "game_of_life": "chaos_map",
    "chaos_map": "prime_sieve", "prime_sieve": "pi_spigot",
}


def test_registry_matches_legacy_values():
    assert engines.Z_STRATUM == _EXPECTED_Z
    assert engines.COLORS == _EXPECTED_COLORS
    assert engines.LABELS_BY_Z == _EXPECTED_LABELS_BY_Z
    assert engines.COLD_ENGINES == _EXPECTED_COLD
    assert engines.WARM_ENGINES == _EXPECTED_WARM
    assert engines.ESCALATION == _EXPECTED_ESCALATION
    assert engines.DEFAULT_ENGINE == "pi_spigot"


def test_crypto_core_reexports_registry():
    # The gateway imports Z_STRATUM / _VALID_ENGINES from crypto_core — they must
    # now come straight from the registry.
    assert cc.Z_STRATUM == engines.Z_STRATUM
    assert set(cc._VALID_ENGINES) == set(engines.ENGINE_NAMES)


def test_dispatch_all_engines_returns_hex_digit():
    for name in engines.ENGINE_NAMES:
        drag = cc.calculate_drag_coefficient(5000, 0x0123456789ABCDEF, name)
        assert len(drag) == 1 and drag in "0123456789ABCDEF", \
            f"{name}: drag {drag!r} is not a single hex digit"


def test_unknown_engine_falls_back_to_default():
    args = (5000, 0x0123456789ABCDEF)
    bogus = cc.calculate_drag_coefficient(*args, "no_such_engine")
    default = cc.calculate_drag_coefficient(*args, engines.DEFAULT_ENGINE)
    assert bogus == default, "unknown engine must fall back to the default engine"


def test_registry_and_dragfuncs_stay_in_sync():
    """The invariant that keeps adding an engine to exactly two files honest."""
    assert set(cc._DRAG_FUNCS) == set(engines.ENGINE_NAMES), (
        "crypto_core._DRAG_FUNCS and engines.ENGINE_NAMES disagree — a new engine "
        "was added to one but not the other"
    )


def test_escalation_is_a_single_cycle():
    """The CLOCK_ESCALATION ladder is a single cycle over the SUBSTRATE engines and
    wraps home.  Experiment engines (non-substrate, e.g. causal_set) are excluded —
    a hot node escalates within the core strata only."""
    ladder = engines.SUBSTRATE_ENGINES
    start = ladder[0]
    seen = [start]
    cur = start
    for _ in range(len(ladder) - 1):
        cur = engines.ESCALATION[cur]
        seen.append(cur)
    assert set(seen) == set(ladder), "escalation must visit every substrate engine"
    assert engines.ESCALATION[seen[-1]] == start, "escalation must wrap to the start"
    # The experiment engine is a valid dispatch target + dashboard stratum, but is
    # NOT a swarm escalation target.
    assert set(engines.ESCALATION) == set(ladder)
    assert "causal_set" not in engines.ESCALATION and "causal_set" in engines.ENGINE_NAMES


def _main() -> int:
    tests = [
        test_registry_matches_legacy_values,
        test_crypto_core_reexports_registry,
        test_dispatch_all_engines_returns_hex_digit,
        test_unknown_engine_falls_back_to_default,
        test_registry_and_dragfuncs_stay_in_sync,
        test_escalation_is_a_single_cycle,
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
