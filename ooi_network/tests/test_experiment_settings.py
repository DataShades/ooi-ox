#!/usr/bin/env python3
"""
Tests for the Experiment Access & Settings capability — Alpha 9, Phases A + B.

Spec: docs/experiment-settings-and-grants-design.md.
  * Phase A — the settings primitive: SettingSpec + settings_schema()/
    validate_settings() on the contract, and the genesis carries -> stores ->
    ledgers settings path (every knob open, ceiling-only).
  * Phase B — the server-owner envelope: enablement (deny-by-default) + per-knob
    GrantBound (open/bounded/locked/denied), grant-vs-ceiling validation, the
    envelope-gated genesis path, and the enable/disable/grant_set ledger events.

Covers (Phase A):
  * encrypted_chat declares the six settings (decomposed to scalars), advertised
    in manifest() with bounds + participant_visible flags,
  * validate_settings: defaults, in-bounds acceptance, out-of-bounds + unknown-key
    rejection (D7 fail-closed), None = unset,
  * genesis stores resolved settings on the instance; public vs full manifest (D5),
  * invalid settings raise ValueError (the SoA maps to 400),
  * experiments with no settings_schema are unaffected (back-compat),
  * the EXPERIMENT_GENESIS ledger event carries settings.

All pure / offline. Run from the project root:
    python ooi_network/tests/test_experiment_settings.py
Exit code 0 = all pass, 1 = failure.
"""

import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

import experiments                                          # noqa: E402
from daemon import causal_ledger as cl                      # noqa: E402
from daemon import experiment_registry as registry          # noqa: E402
from daemon import grants                                    # noqa: E402
from daemon.experiment_base import Envelope, GrantBound      # noqa: E402

_SEED = "TEST_GENESIS_SEED"

_CHAT_SETTINGS = ("history_depth", "causal_windows", "decay_coefficient",
                  "echo_enabled", "echo_max", "echo_max_temp",
                  "require_vdf", "require_passport", "identity_shaping")


# ── The settings primitive (declaration + manifest) ──────────────────────────

def test_encrypted_chat_declares_settings():
    plugin = experiments.get("encrypted_chat")()
    names = {s.name for s in plugin.settings_schema()}
    for n in _CHAT_SETTINGS:
        assert n in names, f"{n} missing from {names}"
    m = plugin.manifest()
    assert "settings" in m and len(m["settings"]) == len(_CHAT_SETTINGS)
    by = {s["name"]: s for s in m["settings"]}
    assert by["history_depth"]["bounds"] == {"min": 0, "max": 500}
    assert by["identity_shaping"]["participant_visible"] is True
    assert by["history_depth"]["participant_visible"] is False


def test_defaults_when_nothing_provided():
    plugin = experiments.get("encrypted_chat")()
    ok, err, resolved = plugin.validate_settings({})
    assert ok, err
    assert resolved == plugin.default_settings()
    assert resolved["history_depth"] == 500
    assert resolved["identity_shaping"] == "off"
    assert resolved["echo_enabled"] is True


def test_in_bounds_values_accepted():
    plugin = experiments.get("encrypted_chat")()
    ok, err, resolved = plugin.validate_settings(
        {"history_depth": 5, "echo_enabled": False, "identity_shaping": "geometric"})
    assert ok, err
    assert resolved["history_depth"] == 5
    assert resolved["echo_enabled"] is False
    assert resolved["identity_shaping"] == "geometric"
    assert resolved["echo_max"] == 8          # untouched knob keeps its default


def test_out_of_bounds_rejected():
    plugin = experiments.get("encrypted_chat")()
    for bad in ({"history_depth": 999},
                {"history_depth": -1},
                {"echo_max": 99},
                {"decay_coefficient": 2.0},
                {"identity_shaping": "rainbow"},
                {"history_depth": "lots"}):
        ok, err, _ = plugin.validate_settings(bad)
        assert not ok, f"{bad} should have been rejected"
        assert err


def test_unknown_setting_rejected():
    plugin = experiments.get("encrypted_chat")()
    ok, err, _ = plugin.validate_settings({"not_a_setting": 1})
    assert not ok and "unknown setting" in err


def test_none_is_unset_for_optional():
    plugin = experiments.get("encrypted_chat")()
    ok, err, resolved = plugin.validate_settings(
        {"causal_windows": None, "require_passport": None})
    assert ok, err
    assert resolved["causal_windows"] is None
    assert resolved["require_passport"] is None


# ── Genesis carries -> stores -> ledgers ─────────────────────────────────────

def test_genesis_stores_resolved_settings():
    registry.reset()
    exp = registry.genesis("encrypted_chat", _SEED, settings={"history_depth": 5})
    assert exp.settings["history_depth"] == 5
    assert exp.settings["identity_shaping"] == "off"          # default filled in
    # full (admin) manifest shows everything; public manifest only participant-visible
    assert exp.manifest()["settings"]["history_depth"] == 5
    pub = exp.manifest(public=True)["settings"]
    assert set(pub) == {"causal_windows", "identity_shaping"}, pub
    assert "history_depth" not in pub


def test_genesis_rejects_invalid_settings():
    registry.reset()
    raised = False
    try:
        registry.genesis("encrypted_chat", _SEED, settings={"history_depth": 99999})
    except ValueError:
        raised = True
    assert raised, "out-of-ceiling settings must raise ValueError (-> 400 at the SoA)"


def test_no_schema_plugin_unaffected():
    registry.reset()
    for slug in ("stub", "reconstructed_time"):
        plugin = experiments.get(slug)()
        assert plugin.settings_schema() == ()
        assert plugin.default_settings() == {}
    exp = registry.genesis("stub", _SEED)                    # no settings kwarg
    assert exp.settings == {}
    assert exp.manifest()["settings"] == {}


def test_genesis_ledger_event_carries_settings():
    captured = []
    orig = cl.emit
    cl.emit = lambda ev: captured.append(ev)                 # intercept; no disk
    try:
        cl.experiment_genesis(
            experiment_id="exp_abcd1234", slug="encrypted_chat",
            title="Ephemeral Encrypted Chat",
            channel="EXP::encrypted_chat::exp_abcd1234",
            physics_engine="pi_spigot",
            capture_route="/chat?experiment_id=exp_abcd1234",
            total_slots=None, settings={"history_depth": 5},
        )
    finally:
        cl.emit = orig
    assert len(captured) == 1
    ev = captured[0]
    assert ev["event_type"] == "EXPERIMENT_GENESIS"
    assert ev["settings"] == {"history_depth": 5}


# ── Phase B — server-owner envelope (enablement + grants) ────────────────────

def test_enablement_deny_by_default():
    grants.reset()
    assert grants.is_enabled("encrypted_chat") is False        # D1
    grants.set_enabled("encrypted_chat", True)
    assert grants.is_enabled("encrypted_chat") is True
    grants.set_enabled("encrypted_chat", False)
    assert grants.is_enabled("encrypted_chat") is False


def test_envelope_denied_knob_not_settable():
    plugin = experiments.get("encrypted_chat")()
    env = Envelope(slug="encrypted_chat", enabled=True)        # no grants => all denied
    ok, err, _ = plugin.validate_settings({"history_depth": 5}, env)
    assert not ok and "not permitted" in err
    # nothing provided => denied knobs resolve to the plugin defaults
    ok, err, resolved = plugin.validate_settings({}, env)
    assert ok, err
    assert resolved["history_depth"] == 500


def test_envelope_open_grant_allows_full_ceiling():
    plugin = experiments.get("encrypted_chat")()
    env = Envelope(slug="encrypted_chat", enabled=True,
                   grants={"history_depth": GrantBound(mode="open")})
    ok, _, resolved = plugin.validate_settings({"history_depth": 500}, env)
    assert ok and resolved["history_depth"] == 500
    ok, _, _ = plugin.validate_settings({"history_depth": 501}, env)   # above ceiling
    assert not ok


def test_envelope_bounded_grant_narrows():
    plugin = experiments.get("encrypted_chat")()
    env = Envelope(slug="encrypted_chat", enabled=True,
                   grants={"history_depth": GrantBound(mode="bounded",
                                                       bounds={"min": 0, "max": 50})})
    ok, _, resolved = plugin.validate_settings({"history_depth": 5}, env)
    assert ok and resolved["history_depth"] == 5
    ok, _, _ = plugin.validate_settings({"history_depth": 100}, env)   # in ceiling, out of grant
    assert not ok


def test_envelope_locked_grant_forces_value():
    plugin = experiments.get("encrypted_chat")()
    env = Envelope(slug="encrypted_chat", enabled=True,
                   grants={"echo_max_temp": GrantBound(mode="locked", value=0.5)})
    ok, _, resolved = plugin.validate_settings({}, env)
    assert ok and resolved["echo_max_temp"] == 0.5
    ok, err, _ = plugin.validate_settings({"echo_max_temp": 1.0}, env)   # override locked
    assert not ok and "locked" in err


def test_set_grants_rejects_bounds_exceeding_ceiling():
    grants.reset()
    ok, err, _ = grants.set_grants(
        "encrypted_chat",
        {"history_depth": {"mode": "bounded", "bounds": {"min": 0, "max": 999}}})
    assert not ok and "ceiling" in err


def test_set_grants_rejects_unknown_setting():
    grants.reset()
    ok, err, _ = grants.set_grants("encrypted_chat", {"nope": {"mode": "open"}})
    assert not ok and "unknown setting" in err


def test_set_grants_rejects_locked_value_out_of_ceiling():
    grants.reset()
    ok, err, _ = grants.set_grants(
        "encrypted_chat", {"echo_max": {"mode": "locked", "value": 99}})
    assert not ok


def test_set_grants_unknown_slug_raises_keyerror():
    grants.reset()
    raised = False
    try:
        grants.set_grants("no_such_slug", {})
    except KeyError:
        raised = True
    assert raised, "an unknown slug must raise KeyError (-> 404 at the SoA)"


def test_genesis_with_envelope_gates_settings():
    grants.reset()
    registry.reset()
    grants.set_grants(
        "encrypted_chat",
        {"history_depth": {"mode": "bounded", "bounds": {"min": 0, "max": 50}}})
    env = grants.envelope_for("encrypted_chat")
    exp = registry.genesis("encrypted_chat", _SEED,
                           settings={"history_depth": 5}, envelope=env)
    assert exp.settings["history_depth"] == 5
    raised = False
    try:
        registry.genesis("encrypted_chat", _SEED,
                         settings={"history_depth": 100}, envelope=env)
    except ValueError:
        raised = True
    assert raised, "a value outside the bounded grant must be rejected at genesis"


def test_grant_ledger_emitters():
    captured = []
    orig = cl.emit
    cl.emit = lambda ev: captured.append(ev)
    try:
        cl.experiment_enabled(slug="encrypted_chat")
        cl.experiment_disabled(slug="encrypted_chat")
        cl.grant_set(slug="encrypted_chat", grants={"history_depth": {"mode": "open"}})
    finally:
        cl.emit = orig
    assert [e["event_type"] for e in captured] == \
        ["EXPERIMENT_ENABLED", "EXPERIMENT_DISABLED", "GRANT_SET"]
    assert captured[2]["grants"] == {"history_depth": {"mode": "open"}}


def _main() -> int:
    tests = [
        # Phase A — the settings primitive
        test_encrypted_chat_declares_settings,
        test_defaults_when_nothing_provided,
        test_in_bounds_values_accepted,
        test_out_of_bounds_rejected,
        test_unknown_setting_rejected,
        test_none_is_unset_for_optional,
        test_genesis_stores_resolved_settings,
        test_genesis_rejects_invalid_settings,
        test_no_schema_plugin_unaffected,
        test_genesis_ledger_event_carries_settings,
        # Phase B — server-owner envelope
        test_enablement_deny_by_default,
        test_envelope_denied_knob_not_settable,
        test_envelope_open_grant_allows_full_ceiling,
        test_envelope_bounded_grant_narrows,
        test_envelope_locked_grant_forces_value,
        test_set_grants_rejects_bounds_exceeding_ceiling,
        test_set_grants_rejects_unknown_setting,
        test_set_grants_rejects_locked_value_out_of_ceiling,
        test_set_grants_unknown_slug_raises_keyerror,
        test_genesis_with_envelope_gates_settings,
        test_grant_ledger_emitters,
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
    sys.exit(_main())
