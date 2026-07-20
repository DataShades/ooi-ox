"""
LDD Cryptographic Core
=======================
Extracted and adapted from the OOI experiment series.

════════════════════════════════════════════════════════════════════════════
 TWO CRYPTOGRAPHIC PLANES  —  read this before changing anything in this file
════════════════════════════════════════════════════════════════════════════
This codebase deliberately runs two cryptographies side by side.  They have
different threat models and must never be conflated:

  [EXO]  GOD-LEVEL EXTERNAL CONFINEMENT
         Protects the whole experiment FROM an entity outside the network.
         Standard, audited, computational-hardness crypto (AEAD / HKDF / TLS).
         In this file: `ChannelConfinement` (authenticated channel content).
         Boundary auth + TLS live in `exo_boundary.py`.
         → It is correct to harden these with the best primitives available.

  [ENDO] WITHIN-NETWORK CAUSAL INTERIOR  (onto-epistemic physics)
         Protects causal truth BETWEEN nodes already inside the network.
         Its unforgeability is EMERGENT and CAUSAL: a node cannot present edge
         state it did not earn by actually traversing the topological friction
         (the matrix-sync check `derive_target()` is the gate, not a MAC).
         In this file: `DomainWall`, `NodeMatrix`, `HolographicEnvelope`,
         `EdgeCrypto`, the VDF/physics engines, and `xor_cipher` (used here as
         a causal *commitment*, not as content confidentiality).
         → Do NOT "fix" these with standard crypto.  The XOR/DH framing is the
           physics under study, not an oversight.  Content confidentiality is
           owned by the [EXO] AEAD layer; this plane owns causal authenticity.

Rule of thumb: if it keeps an OUTSIDER out, it is [EXO] and should be as hard
as cryptography allows.  If it proves WHERE A NODE HAS BEEN in the causal
graph, it is [ENDO] and stays pure.

Rosetta Stone mapping:
  DomainWall               → [ENDO] Shared DH modulus (P) and base (G), per edge
  NodeMatrix (4x21)        → [ENDO] Cryptographic sponge / causal state ratchet
  calculate_pi_hex_digit   → [ENDO] VDF (Verifiable Delay Function) via BBP spigot
  calculate_drag_coefficient → [ENDO] Physics Engine factory — dispatches to the
                               selected engine and returns a 0–F drag_coefficient
  GroupCrypto              → [ENDO] v2 legacy per-group session (retained for reference)
  EdgeCrypto               → [ENDO] directed bilateral transport edge (one writer, one reader)
  ChannelConfinement       → [EXO]  god-level AEAD confinement of channel content
                               (was `ChannelCrypto`; XOR → ChaCha20-Poly1305)

CR LDD-Alpha3-004 — Chronovertical Phase-Lock & 6×6 Sub-Spacetime Confinement:
  NodeMatrix.ratchet() now executes in three explicit physical phases:
    A) Volatile 6×6 sub-spacetime buffer instantiated from the full 32-byte
       harmonic key and the drag_coefficient output (36 bytes total).
    B) Zero Five Pivot — the drag_coefficient is cast as Topological Drag,
       rotating the extraction angle into the 6×6 buffer.  The stride-5 coprime
       mapping exploits Euler's 36-officers impossibility: the 6×6 structure is
       deliberately unresolvable into an orthogonal Latin square, making it a
       source of irreducible entropy.
    C) Chronovertical Tick — each 4×21 cell is updated via the intersection
       of its orthogonal row and column vectors in the 6×6 buffer (transposed
       cross-read).  The buffer is then permanently discarded.  The 288 bits it
       contained cannot be reconstructed from the resulting 84-cell firmware
       state — Perfect Forward Secrecy is now guaranteed by mathematical
       data destruction, not by obfuscation.

CR LDD-Alpha3-006 — Selectable Onto-Epistemic Physics Engines:
  The network's Topological Drag is no longer tied exclusively to the BBP
  Pi Spigot.  When a channel is created, the creator selects a Physics Engine
  that governs how drag_coefficient is derived for every ratchet step on
  that channel.  The chosen engine is cryptographically bound to the channel
  domain via the seed derivation, so two channels with the same name but
  different engines are entirely isolated from one another.

  Supported engines:
    "pi_spigot"    — default; BBP Pi Spigot VDF (target_index → hex digit of π)
    "game_of_life" — Conway's Game of Life: 8×8 toroidal grid seeded from
                     matrix_hash, 50 generations, center 4 cells → 4-bit
                     drag_coefficient
    "chaos_map"    — Logistic Map x_{n+1} = 3.99·x_n·(1−x_n), 10 000
                     iterations, 4 LSBs of 16-bit fixed-point fractional
                     representation → drag_coefficient
    "prime_sieve"  — 100th prime strictly after matrix_hash, modulo 16
                     → drag_coefficient

Ordering guarantee (important):
  The DH shared secret is derived from the current matrix hash, which means
  all nodes must have identical matrix state when processing each packet.
  This is enforced by the SoA relay assigning monotonic sequence numbers —
  every node processes packets in the same order, keeping matrices in sync.

  Consequence: a node must not send a new packet until it has received and
  processed the SoA echo of its previous one (the send_lock in daemon.py
  enforces this per group).
"""

import ast
import asyncio
import base64
import concurrent.futures
import hashlib
import json
import os
from typing import Optional

# [EXO] AEAD + KDF for god-level external confinement (ChannelConfinement only).
# The [ENDO] causal interior below never imports these — it stays pure physics.
from cryptography.hazmat.primitives import hashes as _crypto_hashes
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

# [ENDO] Physics-engine metadata registry — single source of truth for engine
# names, Z-strata, colours, labels, temperature pools and the escalation ladder.
from . import engines


# ---------------------------------------------------------------------------
# Miller-Rabin primality test (deterministic for all n < 3.3 × 10²⁴)
# ---------------------------------------------------------------------------

_MR_WITNESSES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def _miller_rabin(n: int) -> bool:
    if n < 2:
        return False
    if n in _MR_WITNESSES:
        return True
    if n % 2 == 0:
        return False
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2
    for a in _MR_WITNESSES:
        if a >= n:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


try:
    import gmpy2
    _is_prime = lambda n: bool(gmpy2.is_prime(gmpy2.mpz(n)))
except ImportError:
    _is_prime = _miller_rabin


# ---------------------------------------------------------------------------
# BBP Pi-spigot (VDF) — "Pi Spigot" physics engine
# ---------------------------------------------------------------------------

def calculate_pi_hex_digit(n: int) -> str:
    """
    Returns the n-th hexadecimal digit of Pi (0-indexed) using the
    Bailey–Borwein–Plouffe formula.  Used as the Verifiable Delay Function:
    the result is deterministic and cheap to verify but CPU-bound to compute.
    """
    def _S(j, n):
        s = 0.0
        k = 0
        while k <= n:
            s = (s + pow(16, n - k, 8 * k + j) / (8 * k + j)) % 1.0
            k += 1
        t = 0.0
        k = n + 1
        while True:
            newt = t + pow(16, n - k) / (8 * k + j)
            if t == newt:
                break
            t = newt
            k += 1
        return (s + t) % 1.0

    val = (4 * _S(1, n) - 2 * _S(4, n) - _S(5, n) - _S(6, n)) % 1.0
    return hex(int(val * 16))[2:].upper()


# ---------------------------------------------------------------------------
# "Game of Life" physics engine — Cellular Automata
# ---------------------------------------------------------------------------

def calculate_game_of_life_drag(matrix_hash: int) -> str:
    """
    Seeds an 8×8 Conway's Game of Life grid from the 64 bits of matrix_hash
    (bit i → cell [i//8][i%8], toroidal boundary), runs exactly 50 generations,
    then extracts the binary state of the four central cells (3,3)/(3,4)/(4,3)/
    (4,4) as a 4-bit value → single 0–F hex digit.
    """
    grid = [[(matrix_hash >> (r * 8 + c)) & 1 for c in range(8)] for r in range(8)]
    for _ in range(50):
        new_grid = [[0] * 8 for _ in range(8)]
        for r in range(8):
            for c in range(8):
                live = sum(
                    grid[(r + dr) % 8][(c + dc) % 8]
                    for dr in (-1, 0, 1)
                    for dc in (-1, 0, 1)
                    if (dr, dc) != (0, 0)
                )
                if grid[r][c]:
                    new_grid[r][c] = 1 if live in (2, 3) else 0
                else:
                    new_grid[r][c] = 1 if live == 3 else 0
        grid = new_grid
    # Center 4 cells → 4-bit drag_coefficient
    bits = (grid[3][3] << 3) | (grid[3][4] << 2) | (grid[4][3] << 1) | grid[4][4]
    return hex(bits)[2:].upper()


# ---------------------------------------------------------------------------
# "Chaos Map" physics engine — Fluid Dynamics (Logistic Map)
# ---------------------------------------------------------------------------

def calculate_chaos_map_drag(matrix_hash: int) -> str:
    """
    Derives x₀ ∈ (0,1) from matrix_hash, iterates the logistic map
    x_{n+1} = 3.99 × x_n × (1 − x_n) exactly 10 000 times, then
    extracts the 4 LSBs of the 16-bit fixed-point fractional representation
    as a single 0–F hex digit.
    """
    # 2^53 − 1 is the maximum exact integer in IEEE-754 double precision.
    # Normalising against it gives x ∈ (0, 1) with no risk of 0.0 or 1.0.
    _NORM = (1 << 53) - 1
    x = ((matrix_hash % (_NORM - 1)) + 1) / _NORM
    for _ in range(10_000):
        x = 3.99 * x * (1.0 - x)
    bits = int(x * 65536) & 0xF   # 4 LSBs of 16-bit fixed-point fractional part
    return hex(bits)[2:].upper()


# ---------------------------------------------------------------------------
# "Prime Sieve" physics engine — Number Theory
# ---------------------------------------------------------------------------

def calculate_prime_sieve_drag(matrix_hash: int) -> str:
    """
    Uses matrix_hash as starting integer k, finds the 100th prime occurring
    strictly after k, then returns (prime mod 16) as the 0–F hex digit.
    Uses gmpy2 if available, otherwise falls back to deterministic Miller-Rabin.
    """
    n = matrix_hash + 1
    count = 0
    while True:
        if _is_prime(n):
            count += 1
            if count == 100:
                return hex(n % 16)[2:].upper()
        n += 1


# ---------------------------------------------------------------------------
# "Causal Set" physics engine — Causal ALU (oxexp-causal-set, Alpha 9)
# ---------------------------------------------------------------------------

def calculate_causal_set_drag(matrix_hash: int) -> str:
    """Depth of causal ordering in the current state → a single 0–F hex digit.

    The 64-bit matrix_hash is read as 16 nibble-elements; the drag is the length
    of the longest strictly-increasing run — a maximal causal chain in the induced
    partial order — mod 16.  Deterministic and cheap: the engine's 'drag' measures
    how deep a causal chain the substrate currently carries.

    (This is SUBSTRATE arithmetic — the Two-Layer Rule permits it.  The ALU
    *readout* layer that must stay operator-free lives in daemon/causal_alu.py.)
    """
    longest = 0
    run = 0
    prev = -1
    for i in range(16):
        v = (matrix_hash >> (4 * i)) & 0xF
        run = run + 1 if v > prev else 1
        longest = run if run > longest else longest
        prev = v
    return hex(longest % 16)[2:].upper()


# ---------------------------------------------------------------------------
# Physics Engine factory
# ---------------------------------------------------------------------------

_VALID_ENGINES = frozenset(engines.ENGINE_NAMES)

# Maps engine name → drag function.  This is the ONE place a new engine's
# function is wired in; its metadata (Z-stratum, colour, label, temperature,
# escalation) lives in engines.py.  pi_spigot consumes target_index (the BBP
# index); the others consume matrix_hash.  Keep the keys in lockstep with
# engines.ENGINE_NAMES — tests/test_engines.py fails closed if they diverge.
_DRAG_FUNCS = {
    "pi_spigot":    lambda target_index, matrix_hash: calculate_pi_hex_digit(target_index),
    "game_of_life": lambda target_index, matrix_hash: calculate_game_of_life_drag(matrix_hash),
    "chaos_map":    lambda target_index, matrix_hash: calculate_chaos_map_drag(matrix_hash),
    "prime_sieve":  lambda target_index, matrix_hash: calculate_prime_sieve_drag(matrix_hash),
    "causal_set":   lambda target_index, matrix_hash: calculate_causal_set_drag(matrix_hash),
}


def calculate_drag_coefficient(target_index: int, matrix_hash: int,
                                physics_engine: str) -> str:
    """
    Dispatch to the selected physics engine and return a single 0–F hex
    character (the drag_coefficient) for the current ratchet step.

    The pi_spigot engine uses target_index (the BBP index derived from the
    matrix hash).  All other engines use matrix_hash directly.
    Unknown engine strings fall back to the default engine (pi_spigot).
    """
    fn = _DRAG_FUNCS.get(physics_engine) or _DRAG_FUNCS[engines.DEFAULT_ENGINE]
    return fn(target_index, matrix_hash)


# ---------------------------------------------------------------------------
# [ENDO-perf] VDF off-loop offload — keep the asyncio event loop responsive
# ---------------------------------------------------------------------------
# The drag engines above are deliberately CPU-bound (costly signalling is the
# whole point).  Running them inline on the gateway's single asyncio event loop
# means one node computing a prime_sieve / chaos_map / BBP digit stalls EVERY
# other session and the entire gossip mesh.  We therefore await the computation
# on a worker pool so the event loop stays free to service other coroutines.
#
# This relocates WHERE the physics runs; the result is byte-identical, so the
# [ENDO] causal ratchet is completely unchanged — this is scheduling, not crypto.
#
# Backend is selectable.  Default is a THREAD pool: zero spawn cost, frees the
# event loop, and the gmpy2 prime path runs truly in parallel (GIL released in
# C).  Pure-Python engines stay GIL-bound for raw throughput, but the loop
# regains control each interpreter switch interval instead of freezing for the
# whole VDF batch.  For genuine multi-core VDF throughput under heavy swarms,
# OOI_VDF_MODE=process uses a PROCESS pool (separate GILs) — at the cost of
# per-call pickling and, on Windows spawn, re-importing the parent module in
# each worker.  On any process-pool failure we degrade to inline automatically.
#   OOI_VDF_MODE    = thread | process | inline   (default: thread)
#   OOI_VDF_WORKERS = N   → worker count (default: thread min(8,cpu*2), proc min(4,cpu))
#   OOI_VDF_WORKERS = 0   → force inline (debug / single node)

_vdf_pool: Optional[concurrent.futures.Executor] = None
_vdf_pool_mode: Optional[str] = None


def _vdf_mode() -> str:
    return (os.environ.get("OOI_VDF_MODE") or "thread").strip().lower()


def _vdf_worker_count(mode: str) -> int:
    raw = os.environ.get("OOI_VDF_WORKERS")
    cpu = os.cpu_count() or 2
    default = min(4, cpu) if mode == "process" else min(8, cpu * 2)
    if raw is None:
        return default
    try:
        return max(0, int(raw))
    except ValueError:
        return default


def _get_vdf_pool() -> Optional[concurrent.futures.Executor]:
    """Lazily create the shared VDF worker pool, or None when offload is off.

    Rebuilds the pool if OOI_VDF_MODE changed since it was created (so a test or
    an operator can switch backends without a stale executor lingering).
    """
    global _vdf_pool, _vdf_pool_mode
    mode = _vdf_mode()
    if mode in ("inline", "off") or _vdf_worker_count(mode) <= 0:
        return None
    if _vdf_pool is not None and _vdf_pool_mode != mode:
        _vdf_pool.shutdown(wait=False)
        _vdf_pool = None
    if _vdf_pool is None:
        workers = _vdf_worker_count(mode)
        if mode == "process":
            _vdf_pool = concurrent.futures.ProcessPoolExecutor(max_workers=workers)
        else:   # "thread" (default / unknown)
            _vdf_pool = concurrent.futures.ThreadPoolExecutor(
                max_workers=workers, thread_name_prefix="vdf"
            )
        _vdf_pool_mode = mode
    return _vdf_pool


async def compute_drag_coefficient_async(target_index: int, matrix_hash: int,
                                         physics_engine: str) -> str:
    """[ENDO] drag, computed off the event loop.

    Byte-identical to calculate_drag_coefficient(); only the execution location
    differs, so the causal ratchet is unaffected.  Falls back to inline
    computation when offload is disabled (OOI_VDF_MODE=inline / OOI_VDF_WORKERS=0)
    or if the worker pool has broken, so the mesh never stops on a pool failure.
    """
    pool = _get_vdf_pool()
    if pool is None:
        return calculate_drag_coefficient(target_index, matrix_hash, physics_engine)
    loop = asyncio.get_running_loop()
    try:
        return await loop.run_in_executor(
            pool, calculate_drag_coefficient, target_index, matrix_hash, physics_engine
        )
    except concurrent.futures.BrokenExecutor:
        # Pool died (e.g. a crashed worker) — degrade gracefully to inline.
        return calculate_drag_coefficient(target_index, matrix_hash, physics_engine)


def shutdown_vdf_pool() -> None:
    """Tear down the VDF worker pool (call on clean gateway shutdown)."""
    global _vdf_pool, _vdf_pool_mode
    if _vdf_pool is not None:
        _vdf_pool.shutdown(wait=False)
        _vdf_pool = None
        _vdf_pool_mode = None


# ---------------------------------------------------------------------------
# [ENDO] XOR causal commitment (NOT confidentiality)
# ---------------------------------------------------------------------------
# Within-network primitive.  On the [ENDO] edge layer this binds a packet to
# the ratcheted harmonic key of a specific directed edge — a commitment that
# the sender held the correct causal state — NOT a content lock against
# outsiders.  Content confidentiality against external entities is owned by the
# [EXO] ChannelConfinement AEAD layer.  Intentionally a simple, transparent
# operation: the physics, not a hardened cipher.

def xor_cipher(data: bytes, key: bytes) -> bytes:
    return bytes([b ^ key[i % len(key)] for i, b in enumerate(data)])


# ---------------------------------------------------------------------------
# [ENDO] Domain Wall — shared DH parameters for a directed edge
# ---------------------------------------------------------------------------

class DomainWall:
    """
    Derives P (modulus) and G (base) from a seed string.
    All nodes in a group share the same seed → same P and G → same DH maths.

    Group seed convention: f"{root_seed}::{group_name}::{physics_engine}"
    This means each named channel/subnet has cryptographically isolated comms,
    and channels with the same name but different physics engines are fully
    isolated — their Domain Walls are mathematically incompatible.
    """

    def __init__(self, seed: str):
        self.seed = seed
        self.P = int(hashlib.sha512(seed.encode()).hexdigest(), 16) | 1
        self.G = int(hashlib.sha256(str(self.P).encode()).hexdigest(), 16) % self.P


# ---------------------------------------------------------------------------
# [ENDO] Node Matrix — the 4x21 TPU firmware / causal cryptographic sponge
# ---------------------------------------------------------------------------

_GENESIS_FIRMWARE = [
    [ 1, 41, 42, 13, 56, 23, 73,  9, 50, 48, 80, 16, 88, 72, 42,  9, 69, 80, 78, 56, 96],
    [11, 41, 59, 26, 53, 58, 97, 93, 23, 84, 62, 64, 33, 83, 27, 95,  2, 88, 41, 97, 16],
    [99, 13, 76, 63, 60, 51, 28, 84, 54, 65, 11, 52, 89, 44, 51, 36, 97, 71, 72, 96, 86],
    [69, 65, 87,  8, 96, 90, 24, 27, 88, 61,  8, 84,  5, 90, 37, 32, 65, 31, 24, 14, 10],
]


class NodeMatrix:
    """
    The 4×21 TPU firmware array — the bilateral cryptographic transport core.

    Every time a packet is processed (sent or received), the matrix is
    permanently mutated via ratchet(), providing Perfect Forward Secrecy:
    past sessions cannot be reconstructed from the current state.

    CR LDD-Alpha3-004: ratchet() now compresses a volatile 6×6 sub-spacetime
    buffer into the 4×21 cage via an orthogonal Chronovertical Tick rather
    than a flat sequential scan.  See ratchet() docstring for full detail.

    CR LDD-Alpha6-001 — 8:5:8 Structural Partition:
      Left Sponge    (cols  0–7,  4 rows = 32 cells) — absorbs topological drag
      Protected Core (cols  8–12, 4 rows = 20 cells) — phase-locked identity matrix
      Right Sponge   (cols 13–20, 4 rows = 32 cells) — secondary absorption buffer

    The Protected Core is force-aligned toward the peer's cryptographic address
    at DM phase-lock via orient_toward(); sponges absorb the rotational friction.
    ratchet() returns (exhaust_buf, drag_int) for the HolographicEnvelope to absorb.
    """

    def __init__(self):
        self.firmware = [row[:] for row in _GENESIS_FIRMWARE]

    def get_hash(self) -> int:
        return int(
            hashlib.sha256(
                "".join(str(c) for row in self.firmware for c in row).encode()
            ).hexdigest()[:16],
            16,
        )

    def derive_target(self) -> int:
        """Maps current matrix state to a VDF index.

        For the pi_spigot engine this is the BBP formula index.
        For all engines it also serves as the matrix-sync identity token
        included in every packet so peers can confirm state alignment.
        """
        return (self.get_hash() % 8999) + 1000

    def ratchet(self, harmonic_bytes: bytes, drag_coefficient: str):
        """
        Chronovertical Phase-Lock ratchet (LDD-Alpha3-004).

        Permanently mutates the 4×21 confinement cage by compressing a
        volatile 6×6 sub-spacetime buffer.  Three physical phases:

        ── Phase A: Volatile 6×6 Sub-Spacetime Instantiation ──────────────
        The 32-byte harmonic key and drag_coefficient are expanded into a
        36-byte seed via two domain-separated SHA-256 passes (the second is
        prefixed with 0x01 to ensure independence).  The seed is reshaped
        into a 6×6 integer matrix — the "unoptimized sub-spacetime buffer".

        Its 6×6 geometry is deliberate: Euler's 36-officers theorem proves no
        6×6 orthogonal Latin square exists, meaning this buffer can never be
        "resolved" into a perfectly ordered structure.  Its entropy is
        mathematically irreducible.

        ── Phase B: Causal Tension Threshold (Zero Five Pivot) ─────────────
        The drag_coefficient hex character is cast to an integer `drag` (0–15).
        This is the Topological Drag: the exact angle at which the 6×6 buffer
        is projected onto the 4×21 cage.  A stride-5 coprime mapping
        (`r * 5 + drag`) mod 6 and (`c * 5 + drag`) mod 6 is used because 5
        is coprime to 6 — it visits all six positions before repeating,
        ensuring full buffer coverage across both the 4-row and 21-column
        extents of the firmware.

        ── Phase C: Chronovertical Tick (Phase-Lock Extraction) ────────────
        For each cell (r, c) in the 4×21 cage, two samples are drawn from the
        6×6 buffer at the drag-rotated intersection coordinates:

          row_addr = (r * 5 + drag) % 6          ← rotated row address
          col_addr = (c * 5 + drag) % 6          ← rotated column address

          v_h = buf[row_addr][col_addr]           ← horizontal vector sample
          v_v = buf[col_addr][row_addr]           ← vertical vector sample
                                                     (transposed — orthogonal)

        The cell is updated as:
          firmware[r][c] = (firmware[r][c] * (v_h | 1) + v_v) % 100

        `v_h | 1` forces an odd multiplier, guaranteeing it is never zero and
        never erases the cell.  Every cell receives a unique (v_h, v_v) pair
        derived from distinct buffer coordinates — unlike the previous single
        (warp, shift) pair applied uniformly across all 84 cells.

        CR LDD-Alpha6-001: the 6×6 buffer is returned as algorithmic exhaust
        for the HolographicEnvelope to absorb.  The firmware's Perfect Forward
        Secrecy is unaffected — the 36-byte buffer cannot reconstruct any prior
        4×21 cage state (irreversibly many-to-one mapping).

        Returns (exhaust_buf, drag_int) for downstream envelope processing.
        """

        # ------------------------------------------------------------------
        # Phase A — Volatile 6×6 Sub-Spacetime Instantiation
        # Two domain-separated SHA-256 passes yield exactly 36 bytes.
        # ------------------------------------------------------------------
        h1 = hashlib.sha256(harmonic_bytes + drag_coefficient.encode()).digest()              # 32 bytes
        h2 = hashlib.sha256(b"\x01" + harmonic_bytes + drag_coefficient.encode()).digest()[:4]  # 4 bytes
        raw36: bytes = h1 + h2

        # 6×6 buffer: values in [0, 255]
        buf = [[raw36[r * 6 + c] for c in range(6)] for r in range(6)]

        # ------------------------------------------------------------------
        # Phase B — Causal Tension Threshold (Zero Five Pivot)
        # drag_coefficient is a single hex character 0x0–0xF → drag in [0, 15].
        # ------------------------------------------------------------------
        drag: int = int(drag_coefficient, 16)

        # ------------------------------------------------------------------
        # Phase C — Chronovertical Tick (Phase-Lock Extraction)
        # Each firmware cell reads two orthogonal vectors from the 6×6 buffer
        # at its drag-rotated intersection coordinates.
        # Stride 5 is coprime to 6: covers all buffer rows/columns across the
        # full 4×21 scan with no dead zones.
        # ------------------------------------------------------------------
        for r in range(4):
            for c in range(21):
                row_addr: int = (r * 5 + drag) % 6   # rotated row address in buffer
                col_addr: int = (c * 5 + drag) % 6   # rotated column address in buffer

                v_h: int = buf[row_addr][col_addr]    # horizontal vector sample
                v_v: int = buf[col_addr][row_addr]    # vertical vector sample (transposed)

                # Phase-lock: multiply by horizontal sample (odd → never zero),
                # shift by vertical sample.
                self.firmware[r][c] = (
                    self.firmware[r][c] * (v_h | 1) + v_v
                ) % 100

        # CR LDD-Alpha6-001: exhaust returned for HolographicEnvelope absorption.
        # Firmware PFS preserved — the 36-byte buffer cannot reconstruct cage state.
        return buf, drag

    def orient_toward(self, peer_hash: int) -> None:
        """
        Spanning-tree directional polarization of the 5×4 Protected Core.

        Called once at DM phase-lock establishment.  Applies a deterministic
        orientation derived from peer_hash and current firmware state to the
        Protected Core columns (8–12).  The outer 8×4 Left Sponge (cols 0–7)
        and Right Sponge (cols 13–20) absorb the rotational friction.
        """
        orient_bytes = hashlib.sha256(
            f"polar::{peer_hash}::{self.get_hash()}".encode()
        ).digest()   # 32 bytes: 20 for Protected Core, 12 for sponge absorption

        # Directional orientation applied to Protected Core (columns 8–12)
        for r in range(4):
            for i, c in enumerate(range(8, 13)):
                byte_val = orient_bytes[r * 5 + i]
                pivot    = (byte_val & 0xF) | 1     # 4 LSBs, always odd
                self.firmware[r][c] = (self.firmware[r][c] * pivot + byte_val) % 100

        # Rotational friction absorbed into sponges (remaining 12 orientation bytes)
        sponge_bytes = orient_bytes[20:]
        for r in range(4):
            for c in range(8):                           # Left Sponge (cols 0–7)
                self.firmware[r][c] = (
                    self.firmware[r][c] + sponge_bytes[(r * 8 + c) % 12]
                ) % 100
            for idx, c in enumerate(range(13, 21)):      # Right Sponge (cols 13–20)
                self.firmware[r][c] = (
                    self.firmware[r][c] + sponge_bytes[(r * 8 + idx) % 12]
                ) % 100

    def state_hex(self) -> str:
        return hex(self.get_hash())


# ---------------------------------------------------------------------------
# CR LDD-Alpha6-001 — Z-Stratum clock speeds and Holographic Density constant
# ---------------------------------------------------------------------------

# Z-stratum mapping is owned by the engine registry (engines.py); re-exported
# here so the gateway and other crypto_core importers keep their existing import.
Z_STRATUM: dict[str, int] = engines.Z_STRATUM

H_D_SATURATION: float = 1.5   # H_d ≥ this → Event Horizon Rupture

# CR LDD-Alpha6-001 — Holographic Density model parameters.  These were magic
# numbers scattered through HolographicEnvelope; collected here so the H_d
# dynamics are reproducible and tunable in one place.  They are the dials of the
# [ENDO] holographic model (the physics under study) — not cryptographic knobs.
_HD_PRESENT_CELLS: int           = 36     # 6×6 Present Resolved Reality tier
_HD_MEMBRANE_CELLS: int          = 64     # 8×8 Future Horizon tier
_HD_BLUESHIFT_DELTA_SCALE: float = 15.0   # Δ → blueshift_factor sensitivity
_HD_BLUESHIFT_MIN: float         = 0.5    # blueshift_factor floor (max redshift damping)
_HD_BLUESHIFT_MAX: float         = 2.5    # blueshift_factor ceiling (max blueshift gain)
_HD_ACCUM_GAIN_DIVISOR: float    = 75.0   # negative-Δ → accumulator rise rate
_HD_ACCUM_DECAY_DIVISOR: float   = 300.0  # positive-Δ → accumulator decay rate
_HD_AMPLIFIER_GAIN: float        = 2.0    # accumulator → amplifier (1.0 → 3.0× at acc=1.0)

# ---------------------------------------------------------------------------
# CR LDD-Alpha6-001 — Genesis constants for the HolographicEnvelope
#
#  _GENESIS_ANCHOR   (5×5, 25 cells) — Invariant Anchor; synced to Protected Core at phase-lock
#  _GENESIS_PRESENT  (6×6, 36 cells) — Present Resolved Reality; fed by NodeMatrix ratchet exhaust
#  _GENESIS_MEMBRANE (8×8, 64 cells) — Future Horizon; blueshift-projected from 6×6
#
#  Initial H_d = (membrane_sum × 36) / (present_sum × 64) × blueshift(1.0)
#              ≈ (18 avg × 64 × 36) / (72 avg × 36 × 64)  ≈ 0.25
#              — well below H_D_SATURATION = 1.5
# ---------------------------------------------------------------------------

_GENESIS_ANCHOR: list[list[int]] = [
    [91, 87, 79, 83, 97],
    [61, 73, 89, 67, 71],
    [53, 59, 47, 43, 37],
    [11, 13, 17, 19, 23],
    [83, 79, 61, 67, 89],
]

_GENESIS_PRESENT: list[list[int]] = [
    [82, 74, 65, 71, 78, 69],
    [55, 48, 73, 66, 52, 81],
    [44, 67, 59, 88, 43, 76],
    [91, 62, 85, 57, 93, 49],
    [38, 74, 61, 77, 84, 56],
    [71, 83, 47, 92, 63, 88],
]

_GENESIS_MEMBRANE: list[list[int]] = [
    [12,  7, 22,  3, 18, 31,  9, 14],
    [ 5, 28, 11, 19,  8, 25, 16,  4],
    [33,  2, 17, 27,  6, 13, 21, 37],
    [ 8, 15, 29,  4, 35, 10, 26, 11],
    [19,  9, 24, 14,  7, 32, 18,  3],
    [23, 36,  6, 20, 12, 27,  5, 16],
    [41,  8, 15, 30,  9, 22, 13, 28],
    [ 6, 11, 31, 18, 24,  4, 39, 10],
]


class HolographicEnvelope:
    """
    [ENDO] CR LDD-Alpha6-001 — 5×5→6×6→8×8 holographic exhaust tracker.

    Wraps the 4×21 NodeMatrix, catching the volatile 6×6 sub-spacetime buffer
    (algorithmic exhaust) returned after each Chronovertical Tick and mapping
    it across three tiers to track holographic density and future-horizon
    compression pressure:

      5×5  Invariant Anchor          — orientation-fixed to the NodeMatrix
                                        5×4 Protected Core at phase-lock via
                                        anchor_to_core().  Not updated by ratchet.
      6×6  Present Resolved Reality  — absorbs the 6×6 ratchet exhaust via
                                        the same Phase-C stride-5 mapping as
                                        the NodeMatrix Chronovertical Tick.
      8×8  Future Horizon            — blueshift-modulated Phase-D projection
                                        from the 6×6 tier; carries the
                                        Holographic Density measurement.

    Holographic Density (H_d):
      H_d = (membrane_sum × 36) / (present_sum × 64) × blueshift_amplifier

    where blueshift_amplifier = 1.0 + 2.0 × _hd_accumulator.
    Negative Δ (peer VDF faster) pushes _hd_accumulator toward 1.0,
    amplifying H_d; positive Δ (redshift) dissipates it.
    H_d ≥ H_D_SATURATION triggers Event Horizon Rupture.
    """

    def __init__(self):
        self._anchor   : list[list[int]] = [row[:] for row in _GENESIS_ANCHOR]
        self._present  : list[list[int]] = [row[:] for row in _GENESIS_PRESENT]
        self._membrane : list[list[int]] = [row[:] for row in _GENESIS_MEMBRANE]
        self._hd_accumulator: float = 0.0   # rolling blueshift pressure ∈ [0, 1]

    def absorb_exhaust(self, exhaust: list[list[int]], drag: int,
                       delta: float = 0.0) -> None:
        """
        Process the volatile 6×6 exhaust buffer returned by NodeMatrix.ratchet().

        Phase C equivalent — stride-5 coprime update of the 6×6 Present Resolved
        Reality using the same orthogonal cross-read as the NodeMatrix tick.
        Phase D — blueshift-modulated stride-7 projection (coprime to 6, covers
        all 48 source-index combos) onto the 8×8 Future Horizon.
        H_d accumulator updated based on Δ sign and magnitude.
        """
        blueshift_factor = max(
            _HD_BLUESHIFT_MIN,
            min(_HD_BLUESHIFT_MAX, 1.0 - delta / _HD_BLUESHIFT_DELTA_SCALE),
        )

        # Phase C equivalent — update 6×6 Present Resolved Reality from exhaust
        for r in range(6):
            for c in range(6):
                row_addr = (r * 5 + drag) % 6
                col_addr = (c * 5 + drag) % 6
                v_h = exhaust[row_addr][col_addr]
                v_v = exhaust[col_addr][row_addr]
                self._present[r][c] = (self._present[r][c] * (v_h | 1) + v_v) % 100

        # Phase D — blueshift-modulated projection onto 8×8 Future Horizon
        for r in range(8):
            for c in range(8):
                row_addr = (r * 7 + drag) % 6
                col_addr = (c * 7 + drag) % 6
                v_h = exhaust[row_addr][col_addr]
                v_v = exhaust[col_addr][row_addr]
                scaled_v_v = int(v_v * blueshift_factor)
                self._membrane[r][c] = (
                    self._membrane[r][c] * (v_h | 1) + scaled_v_v
                ) % 100

        # H_d pressure: negative Δ accumulates blueshift; positive Δ dissipates.
        if delta < 0:
            self._hd_accumulator = min(
                1.0, self._hd_accumulator + abs(delta) / _HD_ACCUM_GAIN_DIVISOR)
        elif delta > 0:
            self._hd_accumulator = max(
                0.0, self._hd_accumulator - delta / _HD_ACCUM_DECAY_DIVISOR)

    def anchor_to_core(self, firmware: list[list[int]]) -> None:
        """
        Sync the 5×5 Invariant Anchor to the NodeMatrix 5×4 Protected Core.

        Called after NodeMatrix.orient_toward() so the envelope's orientation
        tier reflects the spanning-tree polarization of the firmware cage.
        Rows 0–3 are a direct copy of Protected Core (cols 8–12 of all 4 rows);
        row 4 is SHA-256 derived from the 20-cell core content.
        """
        for r in range(4):
            for i, c in enumerate(range(8, 13)):
                self._anchor[r][i] = firmware[r][c] % 100
        content = "".join(
            str(firmware[r][c]) for r in range(4) for c in range(8, 13)
        )
        derived = hashlib.sha256(content.encode()).digest()
        for c in range(5):
            self._anchor[4][c] = derived[c] % 100

    def compute_hd(self) -> float:
        """
        Holographic Density Coefficient H_d.

        H_d = (membrane_sum × 36) / (present_sum × 64) × blueshift_amplifier

        At genesis: H_d ≈ 0.25  (membrane sparse; present dense).  The amplifier
        reaches 3× at full accumulator, but the saturation *rate* is strongly
        Δ-dependent and faster than a slow build (measured —
        tests/test_physics_conformance.py): same-stratum DMs (Δ=0) plateau ≈1.0
        and never rupture; adjacent strata (Δ=-5) cross 1.5 in ~4 packets; far
        strata (Δ=-10) in ~2.  The 8×8 membrane mixes to near-uniform density
        within a few packets, so the build is fast.  Retune via the _HD_*
        constants above if a slower accumulation is desired.
        """
        present_sum  = max(1, sum(c for row in self._present  for c in row))
        membrane_sum =        sum(c for row in self._membrane for c in row)
        base_hd             = ((membrane_sum * _HD_PRESENT_CELLS)
                               / (present_sum * _HD_MEMBRANE_CELLS))
        blueshift_amplifier = 1.0 + _HD_AMPLIFIER_GAIN * self._hd_accumulator
        return base_hd * blueshift_amplifier

    def channel_hash(self) -> str:
        """SHA-256 of the 6×6 Present Resolved Reality tier (first 16 hex chars)."""
        content = "".join(str(c) for row in self._present for c in row)
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def membrane_hash(self) -> str:
        """SHA-256 of the 8×8 Future Horizon — used in HORIZON_RUPTURE events."""
        content = "".join(str(c) for row in self._membrane for c in row)
        return hashlib.sha256(content.encode()).hexdigest()[:16]


# ---------------------------------------------------------------------------
# [ENDO] Group Crypto — per-group session manager (v2 legacy, retained for ref)
# ---------------------------------------------------------------------------

class GroupCrypto:
    """
    Manages packet creation and processing for one group.

    Create flow (send path):
      1. create_packet() builds the encrypted packet using the CURRENT matrix
         state but does NOT ratchet yet.
      2. The packet is sent to the SoA relay.
      3. The SoA echoes it back with a sequence number.
      4. process_packet() is called for the echoed packet (same as any other
         incoming packet), which ratchets the matrix.

    This "ratchet-on-receive" design ensures all nodes (including the sender)
    advance their matrix in the exact same SoA-assigned sequence order.
    """

    def __init__(self, node_name: str, group_name: str, group_seed: str,
                 physics_engine: str = "pi_spigot"):
        self.node_name = node_name
        self.group_name = group_name
        self.physics_engine = physics_engine
        # physics_engine is folded into the DomainWall seed so two groups with
        # the same name but different engines derive incompatible P and G values.
        self.domain = DomainWall(f"{group_seed}::{physics_engine}")
        self.matrix = NodeMatrix()
        self.packets_processed = 0

    def create_packet(self, action: str, payload: dict) -> dict:
        """
        Build an encrypted, PoW-stamped packet.
        Does NOT mutate the matrix — ratchet happens in process_packet().
        """
        matrix_hash = self.matrix.get_hash()
        target_index = self.matrix.derive_target()
        drag_coefficient = calculate_drag_coefficient(
            target_index, matrix_hash, self.physics_engine
        )
        drag = int(drag_coefficient, 16) * 100

        pub_melody = pow(self.domain.G, drag, self.domain.P)
        harmonic_key = hashlib.sha256(
            str(
                pow(
                    pow(self.domain.G, matrix_hash, self.domain.P),
                    drag,
                    self.domain.P,
                )
            ).encode()
        ).digest()

        ciphertext = base64.b64encode(
            xor_cipher(str(payload).encode(), harmonic_key)
        ).decode()

        return {
            "group": self.group_name,
            "sender": self.node_name,
            "action": action,
            "pub_melody": pub_melody,
            "target_index": target_index,
            "drag_coefficient": drag_coefficient,
            "ciphertext": ciphertext,
        }

    def process_packet(self, packet: dict) -> tuple:
        """
        Process one sequenced packet.  Always ratchets the matrix.
        Returns (is_own: bool, payload: dict | None).

        Verification order:
          1. Matrix sync: target_index must match our current derive_target().
             Must be checked first — non-pi engines need the matrix hash to
             verify the drag_coefficient, and the hash is only meaningful when
             the matrices are confirmed to be in the same state.
          2. PoW: drag_coefficient must equal the engine output for the current
             matrix state.  For pi_spigot this is independent of matrix_hash;
             for other engines it is derived directly from it.
        """
        is_own = packet["sender"] == self.node_name

        # --- Matrix sync check (must precede PoW for non-pi engines) ---
        expected_target = self.matrix.derive_target()
        if expected_target != packet["target_index"]:
            return is_own, None

        # --- PoW verification ---
        matrix_hash = self.matrix.get_hash()
        if calculate_drag_coefficient(
            packet["target_index"], matrix_hash, self.physics_engine
        ) != packet["drag_coefficient"]:
            return is_own, None

        # --- Derive shared harmonic key via DH ---
        harmonic_key = hashlib.sha256(
            str(pow(packet["pub_melody"], matrix_hash, self.domain.P)).encode()
        ).digest()

        # --- Ratchet (mutates matrix permanently) ---
        self.matrix.ratchet(harmonic_key, packet["drag_coefficient"])
        self.packets_processed += 1

        if is_own:
            return True, None

        # --- Decrypt payload ---
        try:
            raw = xor_cipher(
                base64.b64decode(packet["ciphertext"]), harmonic_key
            ).decode()
            payload = ast.literal_eval(raw)
            return False, payload
        except Exception:
            return False, None


# ---------------------------------------------------------------------------
# [EXO] Channel Confinement — god-level AEAD content envelope
# ---------------------------------------------------------------------------

# Domain-separation salt for the [EXO] channel key derivation.  Fixed and
# public: the secret is the genesis seed (the IKM), not the salt.
_EXO_HKDF_SALT: bytes = b"OOI::exo::channel-confinement::v1"


class ChannelConfinement:
    """
    [EXO] God-level external confinement of channel CONTENT.

    This is the OUTER membrane for message payloads: it keeps an entity that is
    *outside the network* from reading or forging channel content, even if it
    can observe or inject traffic on the wire.  It is intentionally built from
    standard, audited primitives — the strongest available — because its job is
    to hold the boundary of the experiment, not to be part of the physics.

    Was `ChannelCrypto` (repeating-key XOR + ast.literal_eval).  Now:

      key   = HKDF-SHA256(ikm = root_seed,
                          salt = _EXO_HKDF_SALT,
                          info = "exo::channel::<group>::<engine>::v1")
      ct    = ChaCha20-Poly1305(key).encrypt(nonce, JSON(payload), aad = info)
      token = base64(nonce ‖ ct ‖ tag)

    Properties this gives the boundary:
      * Confidentiality + integrity (AEAD): external tampering is detected, not
        silently decrypted — replaces the malleable XOR and removes the
        `ast.literal_eval` parse of attacker-influenceable bytes.
      * Channel binding (AAD): a ciphertext minted for one (group, engine)
        cannot be replayed into another — the tag fails.
      * Per-message random nonce: the inner envelope is computed exactly once
        at the message source, so nonce uniqueness holds across the gossip
        fan-out (relays forward the same token; they never re-encrypt).

    Relationship to the [ENDO] plane: this layer owns CONTENT confidentiality
    against outsiders.  The [ENDO] EdgeCrypto ratchet still wraps this token
    per hop as a causal commitment — that plane owns CAUSAL AUTHENTICITY
    between nodes and stays pure.  The two are orthogonal by design.

    Interface is unchanged from ChannelCrypto: encrypt(dict) -> str,
    decrypt(str) -> dict | None.  Both endpoints derive the identical key from
    the shared seed, so no key exchange is needed (symmetric confinement key).
    """

    _NONCE_LEN = 12   # ChaCha20-Poly1305 standard nonce length

    def __init__(self, group_name: str, root_seed: str,
                 physics_engine: str = "pi_spigot"):
        self.group_name = group_name
        self.physics_engine = physics_engine
        # info binds the derived key (and the AEAD AAD) to this channel identity.
        info = f"exo::channel::{group_name}::{physics_engine}::v1".encode()
        self._aad = info
        key = HKDF(
            algorithm=_crypto_hashes.SHA256(),
            length=32,
            salt=_EXO_HKDF_SALT,
            info=info,
        ).derive(root_seed.encode())
        self._aead = ChaCha20Poly1305(key)

    def encrypt(self, payload: dict) -> str:
        """Authenticated-encrypt a payload dict → base64(nonce ‖ ct ‖ tag)."""
        nonce = os.urandom(self._NONCE_LEN)
        plaintext = json.dumps(payload, separators=(",", ":")).encode()
        ct = self._aead.encrypt(nonce, plaintext, self._aad)
        return base64.b64encode(nonce + ct).decode()

    def decrypt(self, token: str) -> Optional[dict]:
        """Verify + decrypt a token → payload dict, or None on any failure.

        Returns None on a forged/tampered tag, wrong channel (AAD mismatch),
        wrong key, truncated input, or non-JSON plaintext — the caller treats
        all of these identically (drop the message).
        """
        try:
            raw = base64.b64decode(token)
            nonce, ct = raw[:self._NONCE_LEN], raw[self._NONCE_LEN:]
            plaintext = self._aead.decrypt(nonce, ct, self._aad)
            return json.loads(plaintext.decode())
        except Exception:
            return None


# ---------------------------------------------------------------------------
# [ENDO] Edge Crypto — directed bilateral causal transport (outer per-hop layer)
# ---------------------------------------------------------------------------

class EdgeCrypto:
    """
    Cryptographic state for ONE directed edge between two nodes.

    Unlike GroupCrypto (which is shared across the whole group), each edge is
    strictly directional: only the designated sender ever creates packets on
    this edge; only the designated receiver ever processes them.

    Because only one party writes, there is no simultaneous-send conflict and
    no need for a global sequence counter.  Two reverse edges (A→B and B→A)
    are independent objects with different seeds.

    Both sides derive the SAME genesis matrix from the SAME directed seed:
      seed = f"{root_seed}::{group}::{physics_engine}::edge::{sender_id}→{receiver_id}"

    The physics_engine is bound into the seed so two edges for the same node
    pair on channels with the same name but different engines are fully
    cryptographically isolated — their Domain Walls are incompatible.

    The sender ratchets immediately on create_packet().
    The receiver ratchets on process_packet().
    Both stay in sync as long as packets arrive in send order (guaranteed by
    the in-process asyncio.Queue in the demo; QUIC streams in production).

    Triadic Closure note (LDD-Alpha3-003):
      Each directed edge is one arc in the bifurcation tree.  A fully-saturated
      node has exactly 3 edges (1 parent + 2 children), giving it 6 EdgeCrypto
      instances per group (3 outgoing + 3 incoming).  O(1) memory per node
      regardless of total network size.
    """

    def __init__(self, sender_id: str, receiver_id: str,
                 group_name: str, root_seed: str,
                 physics_engine: str = "pi_spigot"):
        # physics_engine is bound into the seed — A→B pi_spigot ≠ A→B game_of_life
        seed = (f"{root_seed}::{group_name}::{physics_engine}"
                f"::edge::{sender_id}→{receiver_id}")
        self.domain   = DomainWall(seed)
        self.matrix   = NodeMatrix()            # 4×21 bilateral transport core (8:5:8 partition)
        self.envelope = HolographicEnvelope()   # 5×5→6×6→8×8 holographic exhaust tracker
        self.sender_id = sender_id
        self.receiver_id = receiver_id
        self.physics_engine = physics_engine
        self.packets_sent = 0
        self.packets_received = 0
        # Last drag_coefficient produced by this edge — read by gateway for telemetry
        self.last_drag: Optional[str] = None
        # CR LDD-Alpha6-001: clock delta and holographic density updated each ratchet
        self.last_delta: float = 0.0
        self.holographic_density: float = 0.0

    def orient_toward(self, peer_hash: int) -> None:
        """
        Spanning-tree phase-lock polarization — called once at DM tunnel establishment.

        1. Applies directional orientation to the 5×4 Protected Core of the
           4×21 NodeMatrix firmware; rotational friction absorbed by the sponges.
        2. Syncs the HolographicEnvelope's 5×5 Invariant Anchor to the newly
           polarized Protected Core state.
        """
        self.matrix.orient_toward(peer_hash)
        self.envelope.anchor_to_core(self.matrix.firmware)

    async def create_packet(self, channel_ciphertext: str, msg_id: str,
                            delta: float = 0.0) -> dict:
        """
        Wraps an already-encrypted channel payload in a bilateral transport
        packet and immediately ratchets the sender's matrix.

        Async: the [ENDO] drag is computed off the event loop via
        compute_drag_coefficient_async() so a heavy VDF never stalls the mesh.
        Call from the sender side, with this edge's send-lock held — the lock
        spans the await, so the matrix cannot mutate underneath the ratchet.

        delta — CR LDD-Alpha6-001: clock-speed differential Δ between the two
                anchor groups of this edge's DM tunnel.  Pass 0.0 for regular
                channel messages (same engine on both ends → no blueshift).
        """
        matrix_hash = self.matrix.get_hash()
        target_index = self.matrix.derive_target()
        drag_coefficient = await compute_drag_coefficient_async(
            target_index, matrix_hash, self.physics_engine
        )
        drag = int(drag_coefficient, 16) * 100

        pub_melody = pow(self.domain.G, drag, self.domain.P)
        harmonic_key = hashlib.sha256(
            str(
                pow(
                    pow(self.domain.G, matrix_hash, self.domain.P),
                    drag,
                    self.domain.P,
                )
            ).encode()
        ).digest()

        # Encrypt the channel ciphertext with the bilateral harmonic key
        outer_ciphertext = base64.b64encode(
            xor_cipher(channel_ciphertext.encode(), harmonic_key)
        ).decode()

        # Sender ratchets immediately — only the sender writes this edge
        self.last_drag  = drag_coefficient
        self.last_delta = delta
        exhaust, drag_int = self.matrix.ratchet(harmonic_key, drag_coefficient)
        self.envelope.absorb_exhaust(exhaust, drag_int, delta)
        self.holographic_density = self.envelope.compute_hd()
        self.packets_sent += 1

        return {
            "sender": self.sender_id,
            "receiver": self.receiver_id,
            "msg_id": msg_id,
            "pub_melody": pub_melody,
            "target_index": target_index,
            "drag_coefficient": drag_coefficient,
            "ciphertext": outer_ciphertext,
        }

    async def process_packet(self, packet: dict, delta: float = 0.0) -> tuple:
        """
        Verifies and decrypts an incoming packet, then ratchets the receiver's
        matrix.  Returns (success: bool, channel_ciphertext: str | None).

        Async: the [ENDO] drag verification is computed off the event loop via
        compute_drag_coefficient_async().  Call from the receiver side only; the
        per-group / per-DM listener processes one packet at a time, so the recv
        matrix cannot mutate across the await.

        delta — CR LDD-Alpha6-001: clock-speed differential Δ (same value used
                by both sender and receiver for the same DM tunnel).
        """
        # --- Matrix sync check (must precede PoW for non-pi engines) ---
        if self.matrix.derive_target() != packet["target_index"]:
            return False, None

        # --- PoW verification (drag computed off the event loop) ---
        matrix_hash = self.matrix.get_hash()
        expected_drag = await compute_drag_coefficient_async(
            packet["target_index"], matrix_hash, self.physics_engine
        )
        if expected_drag != packet["drag_coefficient"]:
            return False, None

        harmonic_key = hashlib.sha256(
            str(pow(packet["pub_melody"], matrix_hash, self.domain.P)).encode()
        ).digest()

        self.last_drag  = packet["drag_coefficient"]
        self.last_delta = delta
        exhaust, drag_int = self.matrix.ratchet(harmonic_key, packet["drag_coefficient"])
        self.envelope.absorb_exhaust(exhaust, drag_int, delta)
        self.holographic_density = self.envelope.compute_hd()
        self.packets_received += 1

        try:
            channel_ciphertext = xor_cipher(
                base64.b64decode(packet["ciphertext"]), harmonic_key
            ).decode()
            return True, channel_ciphertext
        except Exception:
            return False, None

    def state_hex(self) -> str:
        return self.matrix.state_hex()
