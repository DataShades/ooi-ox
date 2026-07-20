#!/usr/bin/env python3
"""
Tests for Experiment 03 — Ontological Echoes (CR LDD-Alpha7-005).

Pure/offline coverage of the cross-experiment augmentation + the metabolic
"voice" pump (no gateway, no WebSocket — the live injection is verified by the
smoke run):
  * plugin discovery + the cross-reference primitive (kind/augments),
  * metabolic_voice gradient: effectual voice RISES with earned centrality
    (central/senior/multi-channel > peripheral; zero-standing ⇒ gated),
  * deterministic echo identity/content derivation.

Run from the project root:
    python ooi_network/tests/test_ontological_echoes.py
Exit code 0 = all pass, 1 = failure.
"""

import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

import experiments                                      # noqa: E402
from daemon import swarm_inject                         # noqa: E402
from daemon.experiment_base import ExperimentBase       # noqa: E402

HOST = "EXP::encrypted_chat::exp_abc123"


def _sig(n, depth, extra_groups=0):
    groups = {HOST: {"n": n, "e_value": 0, "depth": depth, "physics_engine": "pi_spigot"}}
    for i in range(extra_groups):
        groups[f"OTHER_{i}"] = {"n": 1, "e_value": 0, "depth": 0}
    return {"groups": groups, "node_id": "node_x"}


# ── Plugin + cross-reference primitive ───────────────────────────────────────

def test_discovery_and_augmentation_kind():
    assert "ontological_echoes" in experiments.slugs()
    cls = experiments.get("ontological_echoes")
    assert cls is not None and issubclass(cls, ExperimentBase)
    assert cls.kind == "augmentation"
    assert "encrypted_chat" in cls.augments
    # manifest surfaces the cross-reference fields
    m = cls().manifest()
    assert m["kind"] == "augmentation" and "encrypted_chat" in m["augments"]


def test_standalone_default_kind():
    # A normal experiment is standalone (back-compatible default).
    assert experiments.get("reconstructed_time").kind == "standalone"


# ── Metabolic voice pump ─────────────────────────────────────────────────────

def test_voice_rises_with_centrality():
    central    = swarm_inject.metabolic_voice(_sig(n=1, depth=0), HOST)
    mid        = swarm_inject.metabolic_voice(_sig(n=2, depth=1), HOST)
    peripheral = swarm_inject.metabolic_voice(_sig(n=8, depth=3), HOST)
    assert central["echoes"] > mid["echoes"] > peripheral["echoes"], \
        (central, mid, peripheral)
    assert central["granted"] is True
    assert peripheral["echoes"] == 0 and peripheral["granted"] is False  # the gate


def test_voice_zero_without_causal_presence():
    v = swarm_inject.metabolic_voice({"groups": {}}, HOST)
    assert v["granted"] is False and v["echoes"] == 0
    assert swarm_inject.metabolic_voice(None, HOST)["echoes"] == 0


def test_volume_increases_voice():
    one  = swarm_inject.metabolic_voice(_sig(n=2, depth=1, extra_groups=0), HOST)
    many = swarm_inject.metabolic_voice(_sig(n=2, depth=1, extra_groups=2), HOST)
    assert many["echoes"] >= one["echoes"]
    assert many["volume"] == 3 and one["volume"] == 1


def test_voice_is_clamped():
    v = swarm_inject.metabolic_voice(_sig(n=1, depth=0, extra_groups=5), HOST)
    assert v["echoes"] <= swarm_inject.ECHO_MAX


# ── Echo identity / content derivation ───────────────────────────────────────

def test_echo_identity_derives_from_author():
    assert swarm_inject.echo_display_name(5, 0) == "echo·N5·1"
    assert swarm_inject.echo_display_name(5, 2) == "echo·N5·3"


def test_echo_message_deterministic_and_in_theme():
    theme = experiments.get("ontological_echoes")().theme_for("smile")
    a = swarm_inject.echo_message(theme, "node_x", "smile", 0)
    b = swarm_inject.echo_message(theme, "node_x", "smile", 0)
    assert a == b and a in theme, "same author+emoji+index ⇒ same themed phrase"


# ── agentic_allowance clamp (Alpha 9, setting #4) ────────────────────────────

def test_apply_allowance_disabled_gates_echoes():
    voice = {"granted": True, "echoes": 5, "voice": 5.0, "depth": 0, "n": 1}
    out = swarm_inject.apply_allowance(voice, {"echo_enabled": False})
    assert out["granted"] is False and out["echoes"] == 0


def test_apply_allowance_caps_echo_max():
    voice = {"granted": True, "echoes": 5, "voice": 5.0, "depth": 0, "n": 1}
    out = swarm_inject.apply_allowance(voice, {"echo_max": 2})
    assert out["granted"] is True and out["echoes"] == 2
    out0 = swarm_inject.apply_allowance(voice, {"echo_max": 0})
    assert out0["granted"] is False and out0["echoes"] == 0


def test_apply_allowance_passthrough_without_settings():
    voice = {"granted": True, "echoes": 3, "voice": 3.0, "depth": 1, "n": 2}
    assert swarm_inject.apply_allowance(voice, None)["echoes"] == 3
    assert swarm_inject.apply_allowance(voice, {})["echoes"] == 3


def test_apply_allowance_preserves_ungranted_voice():
    voice = {"granted": False, "echoes": 0, "voice": 0.0, "reason": "x"}
    assert swarm_inject.apply_allowance(voice, {"echo_max": 5})["granted"] is False


def _main() -> int:
    tests = [
        test_discovery_and_augmentation_kind,
        test_standalone_default_kind,
        test_voice_rises_with_centrality,
        test_voice_zero_without_causal_presence,
        test_volume_increases_voice,
        test_voice_is_clamped,
        test_echo_identity_derives_from_author,
        test_echo_message_deterministic_and_in_theme,
        # Alpha 9 — agentic_allowance clamp
        test_apply_allowance_disabled_gates_echoes,
        test_apply_allowance_caps_echo_max,
        test_apply_allowance_passthrough_without_settings,
        test_apply_allowance_preserves_ungranted_voice,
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
