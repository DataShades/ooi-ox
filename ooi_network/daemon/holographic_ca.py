"""
Holographic Relativistic CA engine — oxexp-holographic-relativity, Phase A (Alpha 10)
=====================================================================================
A faithful port of Steven's LDD Holographic Relativistic CA Engine (the Mathematica
reference).  Design: docs/oxexp-holographic-relativity-design.md.

Deterministic pipeline (a caused evaluation; no internal state, no free-run):

  two 6x6 binary frames  --(additive mod-2 Moore CA on a torus)-->  evolved frames
    Observer A for `local_vdf` ticks;  Observer B for max(0, local_vdf + delta) ticks
  serialise each frame -> 42 bits (36 grid + 6 bits of `ticks mod 64`); concat -> 84-bit
  phase space  --(stride-5 permutation (i*5) mod 84)-->  4x21 "cage"  --(anvil isolation
  filter: a 1 with no Moore neighbour -> 0)-->  Microstate (survivors) + Exhaust (removed)
  + Entropy (count removed).

Stdlib-only (a 6x6 grid is trivial — no numpy).  Observation/[EXO] plane only; this is a
Z=500 experiment layer that never touches crypto_core, the engines, or the walls (the
freeze invariant).  Phase B will swap the toy CA frames for real crypto_core frames while
reusing the serialise/cage/anvil readout below unchanged.
"""

import hashlib
from typing import Dict, List

GRID = 6                 # the 6x6 observer frames
CAGE_ROWS, CAGE_COLS = 4, 21
PHASE_BITS = 84          # 2 x (36 grid + 6 tick) = the two-node temporal volume
SEED_CHOICES = ("checkerboard", "stripes", "vacuum")

Grid = List[List[int]]


# ── Seeds (the entropic gradient) ─────────────────────────────────────────────
def seed_grid(name: str, salt: str = "") -> Grid:
    """A 6x6 seed frame.  `checkerboard` = a dyadic still-life; `stripes` = an ordered
    lattice; `vacuum` = a deterministic pseudo-random frame derived from `salt` (the
    experiment's unique seed) so a run stays reproducible — the OOI replacement for the
    Mathematica's true-random `InitializeFalseVacuum`."""
    if name == "stripes":
        return [[1 if i % 2 == 0 else 0 for _ in range(GRID)] for i in range(GRID)]
    if name == "vacuum":
        h = hashlib.sha256(("vacuum::" + salt).encode()).digest()
        bits = [(h[k // 8] >> (k % 8)) & 1 for k in range(GRID * GRID)]
        return [bits[i * GRID:(i + 1) * GRID] for i in range(GRID)]
    # default: checkerboard
    return [[1 if (i + j) % 2 == 0 else 0 for j in range(GRID)] for i in range(GRID)]


# ── The tick rule (VDFSubstateMix) ────────────────────────────────────────────
def _tick(grid: Grid) -> Grid:
    """One additive mod-2 Moore step on a torus: next = (self + Σ8 neighbours) mod 2."""
    n, m = len(grid), len(grid[0])
    out = [[0] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            s = 0
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if di or dj:
                        s += grid[(i + di) % n][(j + dj) % m]   # toroidal wrap
            out[i][j] = (grid[i][j] + s) % 2
    return out


def _evolve(grid: Grid, ticks: int) -> Grid:
    for _ in range(max(0, ticks)):
        grid = _tick(grid)
    return grid


# ── Serialise + stride-5 cage + anvil ─────────────────────────────────────────
def _serialise(grid: Grid, ticks: int) -> List[int]:
    """42 bits: the 36-bit flattened frame + 6 bits of (ticks mod 64), MSB-first."""
    flat = [c for row in grid for c in row]
    t = ticks % 64
    return flat + [(t >> b) & 1 for b in (5, 4, 3, 2, 1, 0)]


def _cage(phase: List[int]) -> Grid:
    """Stride-5 permutation `(i*5) mod 84` of the 84-bit phase space, reshaped to 4x21
    (a single 84-cycle interleaving Observer A's and B's bits)."""
    permuted = [phase[(5 * k) % PHASE_BITS] for k in range(1, PHASE_BITS + 1)]
    return [permuted[r * CAGE_COLS:(r + 1) * CAGE_COLS] for r in range(CAGE_ROWS)]


def _anvil(cage: Grid) -> Grid:
    """Isolation filter (zero-padded Moore, NOT toroidal): a 1 with at least one
    neighbouring 1 survives; an isolated 1 is sheared to 0.  ('2 locks 1'.)"""
    n, m = len(cage), len(cage[0])
    out = [[0] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            if cage[i][j] == 0:
                continue
            s = 0
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if (di or dj) and 0 <= i + di < n and 0 <= j + dj < m:
                        s += cage[i + di][j + dj]
            out[i][j] = cage[i][j] if s >= 1 else 0
    return out


def evaluate(seed_a: Grid, seed_b: Grid, local_vdf: int, delta_vdf: int) -> Dict:
    """One caused chronovertical tick — a pure, deterministic evaluation.

    Observer A evolves `local_vdf` ticks; Observer B evolves `max(0, local_vdf+delta)`
    (floored at 0 — B cannot precede its own genesis: the holographic boundary).  Returns
    the two frames, the 4x21 microstate + exhaust, and the entropy (bits sheared)."""
    ticks_a = max(0, local_vdf)
    ticks_b = max(0, local_vdf + delta_vdf)
    frame_a = _evolve([row[:] for row in seed_a], ticks_a)
    frame_b = _evolve([row[:] for row in seed_b], ticks_b)
    phase = _serialise(frame_a, ticks_a) + _serialise(frame_b, ticks_b)
    cage = _cage(phase)
    microstate = _anvil(cage)
    exhaust = [[cage[i][j] - microstate[i][j] for j in range(CAGE_COLS)]
               for i in range(CAGE_ROWS)]
    entropy = sum(map(sum, cage)) - sum(map(sum, microstate))
    return {
        "ticks_a": ticks_a, "ticks_b": ticks_b,
        "frame_a": frame_a, "frame_b": frame_b,
        "microstate": microstate, "exhaust": exhaust, "entropy": entropy,
    }


def sweep(seed_a: Grid, seed_b: Grid, local_vdf: int,
          delta_from: int, delta_to: int) -> List[Dict]:
    """Evaluate the entropy cadence across a delta range — the dataset/cadence run that
    the reference's 'Export Dataset' button performs.  Deterministic; frame_a is fixed
    (local_vdf is constant across the sweep) and frame_b is evolved **incrementally** and
    cached, so the whole sweep costs ~(local_vdf + max ticks_b) ticks, not the sum.
    Returns one row per delta: `{delta_vdf, ticks_a, ticks_b, entropy}` (frames + microstate
    re-derive from the seeds + (local_vdf, delta) — the dataset stays compact + reproducible)."""
    lo, hi = (delta_from, delta_to) if delta_from <= delta_to else (delta_to, delta_from)
    ticks_a = max(0, local_vdf)
    serial_a = _serialise(_evolve([r[:] for r in seed_a], ticks_a), ticks_a)

    cache = {0: [r[:] for r in seed_b]}          # ticks_b -> evolved Observer B frame
    fb = [r[:] for r in seed_b]
    for t in range(1, max(0, local_vdf + hi) + 1):
        fb = _tick(fb)
        cache[t] = [r[:] for r in fb]

    rows = []
    for d in range(lo, hi + 1):
        tb = max(0, local_vdf + d)
        cage = _cage(serial_a + _serialise(cache[tb], tb))
        micro = _anvil(cage)
        rows.append({"delta_vdf": d, "ticks_a": ticks_a, "ticks_b": tb,
                     "entropy": sum(map(sum, cage)) - sum(map(sum, micro))})
    return rows
