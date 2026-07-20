#!/usr/bin/env python3
"""
Physics conformance harness (review §2 — Digital Physics).

Turns the [ENDO] physics claims the README asserts into checkable invariants, so
that as the engine is evolved, a regression in the causal model fails loudly.
Nothing here changes behaviour — it pins the behaviour that already exists:

  * Bilateral ratchet symmetry — the core causal-locality guarantee: the two
    copies of a directed edge stay in lockstep across many packets, for every
    engine.  (If this breaks, nodes silently stop being able to read each other.)
  * Genesis Holographic Density ≈ 0.25 and well below the rupture threshold.
  * H_D_SATURATION = 1.5, and it is actually reachable under sustained blueshift
    (the Event Horizon Rupture is not a dead feature).
  * Blueshift (Δ<0) raises the density accumulator; redshift (Δ>0) dissipates it;
    neutral (Δ=0) leaves it untouched.
  * Stride-5 / stride-7 coprime address maps cover every buffer row/column with
    no dead zones (the irreducible-entropy claim).
  * The ratchet is deterministic and always advances the cage state.

Run from the project root:
    python ooi_network/tests/test_physics_conformance.py
Exit code 0 = all pass, 1 = failure.
"""

import asyncio
import hashlib
import os
import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import engines                              # noqa: E402
from daemon import causal_alu                           # noqa: E402  (the ALU readout, over the substrate)
from daemon.crypto_core import (                        # noqa: E402
    EdgeCrypto, NodeMatrix, HolographicEnvelope, H_D_SATURATION,
)

_HEX = "0123456789ABCDEF"


def _fixed_exhaust(seed: str) -> list[list[int]]:
    """A deterministic 6×6 buffer of byte values (stand-in for ratchet exhaust)."""
    raw = hashlib.sha256(seed.encode()).digest()        # 32 bytes
    raw = (raw * 2)[:36]                                 # pad to 36
    return [[raw[r * 6 + c] for c in range(6)] for r in range(6)]


# ── Core causal invariant: bilateral ratchet symmetry ────────────────────────

def test_bilateral_ratchet_symmetry_all_engines():
    """Both copies of a directed edge ratchet in lockstep for every engine."""
    async def run_engine(engine: str, packets: int = 8):
        # Same directed edge A→B, same seed → identical genesis + Domain Wall.
        send = EdgeCrypto("A", "B", "G", "root_seed", engine)
        recv = EdgeCrypto("A", "B", "G", "root_seed", engine)
        prev_hash = None
        for i in range(packets):
            assert send.matrix.get_hash() == recv.matrix.get_hash(), \
                f"{engine}: edges desynced before packet {i}"
            ct = f"channel-ciphertext-{i}"
            packet = await send.create_packet(ct, f"msg{i}")
            ok, out = await recv.process_packet(packet)
            assert ok, f"{engine}: receiver rejected packet {i}"
            assert out == ct, f"{engine}: channel ciphertext did not round-trip at {i}"
            assert send.matrix.get_hash() == recv.matrix.get_hash(), \
                f"{engine}: edges desynced after packet {i}"
            # The ratchet must actually advance (no fixed point).
            h = send.matrix.get_hash()
            assert h != prev_hash, f"{engine}: matrix did not advance at packet {i}"
            prev_hash = h

    async def run_all():
        for engine in engines.ENGINE_NAMES:
            await run_engine(engine)

    # Compute drag inline: deterministic, fast, and no worker pool spawned.  Set
    # locally with restore so this stays isolated when pytest runs it alongside
    # test_vdf_offload (which asserts thread vs inline behaviour).
    _saved = os.environ.get("OOI_VDF_MODE")
    os.environ["OOI_VDF_MODE"] = "inline"
    try:
        asyncio.run(run_all())
    finally:
        if _saved is None:
            os.environ.pop("OOI_VDF_MODE", None)
        else:
            os.environ["OOI_VDF_MODE"] = _saved


# ── Holographic density invariants ───────────────────────────────────────────

def test_genesis_holographic_density_is_safe():
    hd = HolographicEnvelope().compute_hd()
    assert 0.2 <= hd <= 0.3, f"genesis H_d should be ≈0.25, got {hd:.4f}"
    assert hd < H_D_SATURATION, "genesis H_d must be well below the rupture threshold"


def test_saturation_threshold_constant():
    assert H_D_SATURATION == 1.5


def test_blueshift_raises_redshift_dissipates_neutral_steady():
    buf = _fixed_exhaust("accumulator")
    # Negative Δ (blueshift) accumulates pressure.
    blue = HolographicEnvelope()
    blue.absorb_exhaust(buf, drag=5, delta=-10.0)
    assert blue._hd_accumulator > 0.0, "negative Δ must raise the accumulator"
    raised = blue._hd_accumulator
    # Positive Δ (redshift) dissipates it.
    blue.absorb_exhaust(buf, drag=5, delta=+10.0)
    assert blue._hd_accumulator < raised, "positive Δ must dissipate the accumulator"
    # Neutral Δ leaves it untouched.
    neutral = HolographicEnvelope()
    neutral.absorb_exhaust(buf, drag=5, delta=0.0)
    assert neutral._hd_accumulator == 0.0, "Δ=0 must not move the accumulator"


def test_event_horizon_rupture_is_reachable():
    """Under sustained blueshift, H_d crosses the saturation threshold."""
    nm  = NodeMatrix()
    env = HolographicEnvelope()
    assert env.compute_hd() < H_D_SATURATION, "must start safe"
    crossed_at = None
    for i in range(300):
        harmonic = hashlib.sha256(f"pkt{i}".encode()).digest()
        drag_hex = _HEX[i % 16]
        exhaust, drag_int = nm.ratchet(harmonic, drag_hex)
        env.absorb_exhaust(exhaust, drag_int, delta=-5.0)   # adjacent-strata DM Δ
        if env.compute_hd() >= H_D_SATURATION:
            crossed_at = i + 1
            break
    print(f"      (H_d reached saturation after {crossed_at} blueshift packets)")
    assert crossed_at is not None, \
        "H_d never reached saturation under sustained blueshift — rupture unreachable"


# ── Address-map coverage (no dead zones) ─────────────────────────────────────

def test_stride5_covers_every_buffer_column():
    """Phase-C stride-5 map visits all 6 buffer indices across the 4×21 scan."""
    for drag in range(16):
        cols_21 = {(c * 5 + drag) % 6 for c in range(21)}   # NodeMatrix 21 columns
        cols_6  = {(c * 5 + drag) % 6 for c in range(6)}     # 6×6 present tier
        assert cols_21 == set(range(6)), f"drag={drag}: 4×21 scan left a dead column"
        assert cols_6 == set(range(6)),  f"drag={drag}: 6×6 update left a dead column"


def test_stride7_covers_every_membrane_row():
    """Phase-D stride-7 map visits all 6 buffer indices across the 8×8 membrane."""
    for drag in range(16):
        idx = {(r * 7 + drag) % 6 for r in range(8)}
        assert idx == set(range(6)), f"drag={drag}: 8×8 projection left a dead index"


# ── Ratchet determinism + advance ────────────────────────────────────────────

def test_ratchet_is_deterministic_and_advances():
    harmonic = hashlib.sha256(b"same-harmonic").digest()
    a, b = NodeMatrix(), NodeMatrix()
    genesis_hash = a.get_hash()
    buf_a, drag_a = a.ratchet(harmonic, "C")
    buf_b, drag_b = b.ratchet(harmonic, "C")
    assert a.get_hash() == b.get_hash(), "same inputs must yield identical state"
    assert buf_a == buf_b and drag_a == drag_b, "exhaust must be deterministic"
    assert a.get_hash() != genesis_hash, "ratchet must advance the cage state"
    # exhaust is a 6×6 of byte values
    assert len(buf_a) == 6 and all(len(row) == 6 for row in buf_a)
    assert all(0 <= v <= 255 for row in buf_a for v in row)


# ── Pro-causal chirality = the equal-and-opposite ratchet, integrated ─────────
# The substrate ratchet is equal-and-opposite (every tick ejects the same volatile
# 6×6 it compressed; the membrane reaction accumulates ONLY on negative Δ — pinned
# by test_blueshift_raises_redshift_dissipates_neutral_steady) and IRREVERSIBLE (the
# cage mutates many-to-one).  The ALU's pro-causal chirality — NOT's 0→1 vs 1→0 — is
# that reaction INTEGRATED: 0→1 is a coherent agreement (the reaction dissipates),
# 1→0 a collision against an ACTIVE prior whose primed membrane ruptures.  These pin
# the resolution that the chirality is a functional fit to — and REQUIRES — the
# equal-and-opposite ratchet (the substrate "both active" edition), not the toy
# A-stationary frame.  The first synthetic agreement (existence ⊣ non-existence) and
# the first path dependency (the chirality of `it` from `bit`) are substrate facts.


def test_a_negation_ruptures_only_against_an_active_prior():
    """Existence (1) is negated only against an ACTIVE prior whose tick primed the
    membrane.  A lone claim with nothing primed cannot rupture — so the chirality is
    the SUBSTRATE ratchet (both active), not the toy A-stationary frame."""
    # The prior is ACTIVE, not inert: NOT(0) does real ratchet work (>=1 tick).
    not0 = causal_alu.resolve("NOT", [0])
    assert not0["ticks"] >= 1, "the implicit baseline-1 prior must actually ratchet (be active)"
    assert not0["regime"] == "dyadic" and not0["result"] == 1, "0->1: existence emerges (coherent)"

    # A negation collides against that active prior → rupture.
    not1 = causal_alu.resolve("NOT", [1])
    assert not1["regime"] == "quadratic" and not1["result"] == 0, "1->0: existence annihilates (rupture)"

    # The control: the SAME collision ruptures ONLY with an active prior.  XOR is
    # shared+destructive with no baseline, so XOR(0,1) is one lone claim (nothing
    # primed) and XOR(1,1) is a prior that primes + a second that collides.
    lone   = causal_alu.resolve("XOR", [0, 1])
    primed = causal_alu.resolve("XOR", [1, 1])
    assert lone["regime"] == "dyadic", "a collision with NO active prior must not rupture"
    assert primed["regime"] == "quadratic", "the same collision against an active prior MUST rupture"


def test_not_chirality_is_witnessed_distinctly():
    """The first path dependency — the chirality of `it` from `bit` — is physically
    distinguished: the two directions settle to DIFFERENT FDV witnesses (0->1 the
    coherent agreement coordinate; 1->0 the sheared membrane), so the direction is
    addressable, not a mere value flip.  Deterministic — a stable substrate fact."""
    not0 = causal_alu.resolve("NOT", [0])
    not1 = causal_alu.resolve("NOT", [1])
    assert not0["witness"] and not1["witness"], "both directions must carry a settle witness"
    assert not0["witness"] != not1["witness"], "the chirality must be witnessed distinctly"
    # 1->0 is the rupture (its witness IS the sheared membrane); 0->1 is coherent.
    assert not1["witness"] == not1["sheared_membrane_hash"], "1->0 witness = the shear"
    assert not0["sheared_membrane_hash"] is None, "0->1 is coherent (no shear)"
    assert causal_alu.resolve("NOT", [0])["witness"] == not0["witness"], "0->1 witness deterministic"
    assert causal_alu.resolve("NOT", [1])["witness"] == not1["witness"], "1->0 witness deterministic"


def _main() -> int:
    tests = [
        test_bilateral_ratchet_symmetry_all_engines,
        test_genesis_holographic_density_is_safe,
        test_saturation_threshold_constant,
        test_blueshift_raises_redshift_dissipates_neutral_steady,
        test_event_horizon_rupture_is_reachable,
        test_stride5_covers_every_buffer_column,
        test_stride7_covers_every_membrane_row,
        test_ratchet_is_deterministic_and_advances,
        # Pro-causal chirality = the equal-and-opposite ratchet, integrated
        test_a_negation_ruptures_only_against_an_active_prior,
        test_not_chirality_is_witnessed_distinctly,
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
