#!/usr/bin/env python3
"""
Tests for Experiment 02 — Ephemeral Encrypted Chat (CR LDD-Alpha7-003).

The chat transport is the existing [ENDO] gateway mesh; this CR only registers it
as an experiment *type*. These tests cover that registration surface (pure /
offline — no gateway, no WebSocket, no Dash):

  * plugin discovery (encrypted_chat in the registry),
  * its routing override (capture_route → /chat?experiment_id=…),
  * open-ended cycle semantics (no fixed slots),
  * genesis yields the dedicated EXP::encrypted_chat::… channel + manifest, and
    two chats are isolated (distinct channels).

Run from the project root:
    python ooi_network/tests/test_encrypted_chat.py
Exit code 0 = all pass, 1 = failure.
"""

import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

import experiments                                      # noqa: E402
from daemon import experiment_registry as registry      # noqa: E402
from daemon.experiment_base import ExperimentBase       # noqa: E402

_SEED = "TEST_GENESIS_SEED"


def test_discovery():
    assert "encrypted_chat" in experiments.slugs()
    cls = experiments.get("encrypted_chat")
    assert cls is not None and issubclass(cls, ExperimentBase)


def test_routes_to_chat_client():
    plugin = experiments.get("encrypted_chat")()
    route = plugin.capture_route("exp_abcd1234")
    assert route == "/chat?experiment_id=exp_abcd1234", route
    # Distinct from the capture experiments (which route to /capture).
    assert "/capture" not in route


def test_open_ended_no_cycle():
    plugin = experiments.get("encrypted_chat")()
    assert plugin.total_slots is None
    assert plugin.is_cycle_complete(10_000) is False, "a chat never auto-completes a cycle"


def test_genesis_channel_and_manifest():
    registry.reset()
    exp = registry.genesis("encrypted_chat", _SEED)
    assert exp.channel == f"EXP::encrypted_chat::{exp.experiment_id}"
    m = exp.manifest()
    assert m["slug"] == "encrypted_chat"
    assert m["capture_route"] == f"/chat?experiment_id={exp.experiment_id}"
    assert m["physics_engine"] in (
        "pi_spigot", "game_of_life", "chaos_map", "prime_sieve")
    assert m["total_slots"] is None


def test_two_chats_are_isolated():
    registry.reset()
    a = registry.genesis("encrypted_chat", _SEED)
    b = registry.genesis("encrypted_chat", _SEED)
    assert a.channel != b.channel, "each chat genesis gets its own channel"
    assert a.group_crypto.domain.P != b.group_crypto.domain.P


def _main() -> int:
    tests = [
        test_discovery,
        test_routes_to_chat_client,
        test_open_ended_no_cycle,
        test_genesis_channel_and_manifest,
        test_two_chats_are_isolated,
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
