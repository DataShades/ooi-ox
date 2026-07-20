"""
Holographic Relativity — the substrate lens (oxexp-holographic-relativity, Phase B)
===================================================================================
Drives the SAME readout as Phase A — the 84-bit serialise, the stride-5 4×21 cage, and
the anvil isolation filter (`holographic_ca`) — but from **real `crypto_core` frames**
instead of the toy mod-2 CA.  This is the **Two-Layer Rule**: the real `NodeMatrix`
ratchet is the *dynamics*; the cage/anvil is the *lens*.

Each observer is a `NodeMatrix` (the real 4×21 transport core) seeded distinctly from the
experiment channel and advanced by real ratchet ticks: Observer A by `local_vdf`, Observer
B by `max(0, local_vdf + delta)` — so **delta is the genuine cross-stratum Clock-Delta**
(the difference in ratchet-tick counts).  A 36-bit frame is read from the matrix hash, then
serialised + caged + anvilled exactly as Phase A.

Reads `crypto_core` **read-only** (like `causal_alu`) — it never mutates the ratchet rule,
the engines, or the walls (the freeze invariant).  The `causal_set` drag is a cheap hash
read (not the VDF delay), so advancing a frame is fast + deterministic + reproducible.
"""

import hashlib
from typing import Dict, List

from . import holographic_ca as hca
from .crypto_core import NodeMatrix, calculate_drag_coefficient

ENGINE = "causal_set"                       # rides the Z=500 stratum, like the ALU
_UNIT = hashlib.sha256(b"holographic::unit-tick").digest()

Grid = List[List[int]]


def _seeded_matrix(channel: str, observer: str) -> NodeMatrix:
    """A genesis NodeMatrix given one distinct seeding ratchet per observer (so A and B
    start from different real states), derived deterministically from the channel."""
    m = NodeMatrix()
    h = hashlib.sha256(f"{channel}::{observer}".encode()).digest()
    m.ratchet(h, calculate_drag_coefficient(m.derive_target(), m.get_hash(), ENGINE))
    return m


def _advance(m: NodeMatrix, ticks: int) -> NodeMatrix:
    """Advance the matrix by `ticks` real ratchet steps (mutates in place)."""
    for _ in range(max(0, ticks)):
        m.ratchet(_UNIT, calculate_drag_coefficient(m.derive_target(), m.get_hash(), ENGINE))
    return m


def _frame36(m: NodeMatrix) -> Grid:
    """Read a 6×6 (36-bit) observer frame from the real matrix hash."""
    h = m.get_hash()
    bits = [(h >> k) & 1 for k in range(36)]
    return [bits[i * 6:(i + 1) * 6] for i in range(6)]


def evaluate_substrate(channel: str, local_vdf: int, delta: int) -> Dict:
    """One caused tick through the substrate lens — two real frames at a relative
    ratchet-tick offset, read through the Phase-A cage/anvil."""
    ta = max(0, local_vdf)
    tb = max(0, local_vdf + delta)
    frame_a = _frame36(_advance(_seeded_matrix(channel, "A"), ta))
    frame_b = _frame36(_advance(_seeded_matrix(channel, "B"), tb))
    cage = hca._cage(hca._serialise(frame_a, ta) + hca._serialise(frame_b, tb))
    micro = hca._anvil(cage)
    exhaust = [[cage[i][j] - micro[i][j] for j in range(hca.CAGE_COLS)]
               for i in range(hca.CAGE_ROWS)]
    return {
        "ticks_a": ta, "ticks_b": tb, "frame_a": frame_a, "frame_b": frame_b,
        "microstate": micro, "exhaust": exhaust,
        "entropy": sum(map(sum, cage)) - sum(map(sum, micro)),
    }


def sweep_substrate(channel: str, local_vdf: int,
                    delta_from: int, delta_to: int) -> List[Dict]:
    """The substrate-lens cadence run over a delta range — frame_a fixed, Observer B's
    real matrix advanced incrementally + cached (one B-evolution, not per-delta)."""
    lo, hi = (delta_from, delta_to) if delta_from <= delta_to else (delta_to, delta_from)
    ta = max(0, local_vdf)
    serial_a = hca._serialise(_frame36(_advance(_seeded_matrix(channel, "A"), ta)), ta)

    mb = _seeded_matrix(channel, "B")
    cache = {0: _frame36(mb)}
    for t in range(1, max(0, local_vdf + hi) + 1):
        _advance(mb, 1)
        cache[t] = _frame36(mb)

    rows = []
    for d in range(lo, hi + 1):
        tb = max(0, local_vdf + d)
        cage = hca._cage(serial_a + hca._serialise(cache[tb], tb))
        micro = hca._anvil(cage)
        rows.append({"delta_vdf": d, "ticks_a": ta, "ticks_b": tb,
                     "entropy": sum(map(sum, cage)) - sum(map(sum, micro))})
    return rows
