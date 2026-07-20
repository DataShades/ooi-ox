#!/usr/bin/env python3
"""
Tests for the [EXO] god-level external confinement boundary.

Covers the three boundary surfaces hardened in this pass — all of which protect
the experiment FROM an entity outside the network, and none of which touch the
[ENDO] causal interior:

  * ChannelConfinement  — AEAD content envelope (ChaCha20-Poly1305 + HKDF):
                          round-trip, tamper detection, channel binding (AAD),
                          seed isolation.
  * exo_boundary        — bearer-token authority: disarmed/armed behaviour.
  * causal_ledger       — tamper-evident Fossil Record hash chain.

Run from the project root:
    python ooi_network/tests/test_exo_boundary.py
Exit code 0 = all pass, 1 = failure.
"""

import base64
import json
import os
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import causal_ledger as cl          # noqa: E402
from daemon import exo_boundary as exo           # noqa: E402
from daemon.crypto_core import ChannelConfinement  # noqa: E402


# ── [EXO] ChannelConfinement (AEAD) ──────────────────────────────────────────

def test_aead_round_trip():
    cc = ChannelConfinement("VANGUARD", "GENESIS_SEED", "pi_spigot")
    payload = {"msg_id": "abc123", "sender": "node_x", "text": "hello", "n": 3}
    token = cc.encrypt(payload)
    assert token != json.dumps(payload), "payload must not appear in plaintext"
    assert cc.decrypt(token) == payload, "AEAD round-trip must reproduce payload"


def test_aead_detects_tampering():
    cc = ChannelConfinement("VANGUARD", "GENESIS_SEED", "pi_spigot")
    token = cc.encrypt({"text": "integrity"})
    raw = bytearray(base64.b64decode(token))
    raw[-1] ^= 0x01                      # flip one bit of the tag/ciphertext
    forged = base64.b64encode(bytes(raw)).decode()
    assert cc.decrypt(forged) is None, "a tampered token must fail closed (None)"


def test_aead_channel_binding_via_aad():
    """A ciphertext minted for one (group, engine) must not decrypt elsewhere."""
    src = ChannelConfinement("VANGUARD", "GENESIS_SEED", "pi_spigot")
    token = src.encrypt({"text": "vanguard-only"})

    other_group  = ChannelConfinement("OMEGA",    "GENESIS_SEED", "pi_spigot")
    other_engine = ChannelConfinement("VANGUARD", "GENESIS_SEED", "chaos_map")
    assert other_group.decrypt(token)  is None, "cross-group replay must fail"
    assert other_engine.decrypt(token) is None, "cross-engine replay must fail"


def test_aead_seed_isolation():
    """Without the genesis seed, an outsider cannot read content."""
    insider  = ChannelConfinement("VANGUARD", "GENESIS_SEED", "pi_spigot")
    outsider = ChannelConfinement("VANGUARD", "WRONG_SEED",   "pi_spigot")
    token = insider.encrypt({"text": "confined"})
    assert outsider.decrypt(token) is None, "wrong-seed key must not decrypt"


# ── [EXO] boundary bearer token ──────────────────────────────────────────────

def test_boundary_token_disarmed_and_armed():
    saved = os.environ.pop(exo.ENV_TOKEN, None)
    try:
        # Disarmed (dev): everything is allowed, no header attached.
        assert exo.is_armed() is False
        assert exo.authorize(None) is True
        assert exo.auth_headers() == {}

        # Armed: bearer token enforced and attached.
        os.environ[exo.ENV_TOKEN] = "s3cret-token"
        assert exo.is_armed() is True
        assert exo.authorize("Bearer s3cret-token") is True
        assert exo.authorize("Bearer wrong")        is False
        assert exo.authorize("s3cret-token")        is False, "missing Bearer prefix"
        assert exo.authorize(None)                  is False
        assert exo.auth_headers() == {"Authorization": "Bearer s3cret-token"}
    finally:
        os.environ.pop(exo.ENV_TOKEN, None)
        if saved is not None:
            os.environ[exo.ENV_TOKEN] = saved


# ── [EXO] ledger hash chain ──────────────────────────────────────────────────

def _write_chain(path: str, events: list[dict]) -> None:
    prev = cl._EXO_GENESIS_PREV
    lines = []
    for i, ev in enumerate(events):
        chained = cl._chained_event({"timestamp": float(i), **ev}, i, prev)
        prev = chained["exo_hash"]
        lines.append(json.dumps(chained, separators=(",", ":")))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_ledger_chain_verifies_intact():
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    os.close(fd)
    try:
        _write_chain(path, [
            {"event_type": "NODE_GRAFT", "n": 1},
            {"event_type": "CHRONOVERTICAL_TICK", "n": 1, "drag": "A"},
            {"event_type": "NODE_PRUNE", "n": 1},
        ])
        ok, count, err = cl.verify_chain(path)
        assert ok and count == 3, f"intact chain should verify: {(ok, count, err)}"
    finally:
        os.remove(path)


def test_ledger_chain_detects_alteration():
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    os.close(fd)
    try:
        _write_chain(path, [
            {"event_type": "NODE_GRAFT", "n": 1},
            {"event_type": "CHRONOVERTICAL_TICK", "n": 1, "drag": "A"},
            {"event_type": "NODE_PRUNE", "n": 1},
        ])
        lines = Path(path).read_text(encoding="utf-8").splitlines()
        obj = json.loads(lines[1])
        obj["drag"] = "F"                       # tamper content, keep old exo_hash
        lines[1] = json.dumps(obj, separators=(",", ":"))
        Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")

        ok, _, err = cl.verify_chain(path)
        assert not ok, "altered event must break the chain"
        assert "mismatch" in (err or ""), f"expected a hash mismatch, got: {err}"
    finally:
        os.remove(path)


def test_ledger_chain_flags_unchained_line():
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    os.close(fd)
    try:
        Path(path).write_text(
            json.dumps({"event_type": "NODE_GRAFT", "n": 1}) + "\n",
            encoding="utf-8",
        )
        ok, _, err = cl.verify_chain(path)
        assert not ok and "exo_hash" in (err or ""), \
            "a line with no exo_hash must fail closed"
    finally:
        os.remove(path)


def _main() -> int:
    tests = [
        test_aead_round_trip,
        test_aead_detects_tampering,
        test_aead_channel_binding_via_aad,
        test_aead_seed_isolation,
        test_boundary_token_disarmed_and_armed,
        test_ledger_chain_verifies_intact,
        test_ledger_chain_detects_alteration,
        test_ledger_chain_flags_unchained_line,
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
