"""
Causal Ledger — CR LDD-Alpha3-009
===================================
Append-only, asynchronous JSON Lines logger for the OOI network.
Produces a session-stamped .jsonl file that a separate Dashboard client can
tail live without adding memory overhead or blocking the VDF heartbeat.

[EXO] Tamper-evident Fossil Record
----------------------------------
The ledger is the witnessed history of the digital physics, so it is guarded
at the god-level external boundary: every line carries `exo_seq`, `exo_prev`
(the previous line's hash) and `exo_hash = SHA256(prev :: canonical(event))`,
forming a hash chain.  An entity outside the network cannot alter, reorder, or
excise a past event without breaking the chain — `verify_chain(path)` (also
`python -m daemon.causal_ledger verify <file>`) detects it.  This is [EXO]
integrity, not [ENDO] physics: it protects the *record* from outside tampering
and says nothing about the causal truth between nodes, which the edge ratchet
already guarantees.  The chain resets per session file (each boot / epoch
rotation starts a fresh genesis link).

Architecture
------------
  emit()          — O(1) hot path: serialises to JSON and enqueues a string
                    via put_nowait().  Never touches the filesystem.

  _writer_loop()  — single asyncio task that drains the queue one line at a
                    time.  Each write is offloaded to a ThreadPoolExecutor so
                    the event loop yields immediately and the Pi-Spigot/physics
                    engines are never stalled.

  _flush_line()   — the synchronous write executed inside the thread.  Opens
                    and closes the file on every call so each line is
                    immediately visible to `tail -f`.

  stop_writer()   — drains any queued events synchronously before the writer
                    task is cancelled, preventing data loss on clean shutdown.

File layout
-----------
  logs/soa_causal_ledger_YYYYMMDD_HHMMSS.jsonl   (new file per daemon boot)

Usage
-----
  # In SoA startup (mock_server.py lifespan):
  path = ledger.init_ledger()       # creates logs/ dir + session file
  await ledger.start_writer()       # launches writer task inside event loop

  # From anywhere (gateway.py, mock_server.py endpoints …):
  ledger.node_graft(...)
  ledger.chronovertical_tick(...)
  ledger.phase_lock_established(...)
  ledger.node_prune(...)
"""

import asyncio
import hashlib
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple

log = logging.getLogger("ledger")

# Resolve the logs/ directory relative to this module's package root
# daemon/causal_ledger.py  →  ooi_network/logs/
LOGS_DIR: Path = Path(__file__).parent.parent / "logs"

# Module-level singletons — safe because run_all.py uses a single process
_queue: asyncio.Queue = asyncio.Queue()          # unbounded; put_nowait never raises
_log_path: Optional[Path] = None
_writer_task: Optional[asyncio.Task] = None

# [EXO] tamper-evident hash-chain state.  Mutated only in emit(), which runs on
# the single asyncio event-loop thread, so no lock is needed (the disk write in
# the executor thread never touches these).  Reset per session file.
_EXO_GENESIS_PREV: str = "0" * 64
_exo_seq: int = 0
_exo_prev: str = _EXO_GENESIS_PREV
# Single I/O thread keeps file writes sequential; no locking needed on the file
_executor: ThreadPoolExecutor = ThreadPoolExecutor(
    max_workers=1, thread_name_prefix="ledger-io"
)


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------

def init_ledger() -> Path:
    """Create logs/ directory and open a session-stamped .jsonl file.

    Synchronous and fast — only creates a directory and touches an empty file.
    Safe to call before the asyncio event loop starts.  Idempotent on the
    directory; each call produces a new uniquely-stamped file.
    """
    global _log_path, _exo_seq, _exo_prev
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    path = LOGS_DIR / f"soa_causal_ledger_{stamp}.jsonl"
    path.touch()        # creates an empty file — confirms write permission
    _log_path = path
    # [EXO] start a fresh hash chain for this session file.
    _exo_seq = 0
    _exo_prev = _EXO_GENESIS_PREV
    return path


async def start_writer() -> None:
    """Launch the background writer task.

    Must be called from inside a running asyncio event loop (e.g. from a
    FastAPI lifespan handler or a Gateway startup coroutine).
    """
    global _writer_task
    _writer_task = asyncio.create_task(_writer_loop(), name="ledger-writer")
    log.info("Causal ledger writer active → %s", _log_path)


async def stop_writer() -> None:
    """Graceful shutdown: drain remaining queue entries then cancel the task.

    Called from the SoA lifespan shutdown hook so no events are lost when the
    daemon exits cleanly (e.g. Ctrl-C).
    """
    if _writer_task is None or _writer_task.done():
        return
    _writer_task.cancel()
    try:
        await _writer_task
    except asyncio.CancelledError:
        pass


# ---------------------------------------------------------------------------
# Core emit path — must never block
# ---------------------------------------------------------------------------

def emit(event: dict) -> None:
    """Enqueue one event for non-blocking async write.

    put_nowait() is O(1) and never touches disk.  Safe to call from any
    coroutine or sync callback; will not stall the VDF physics engines even
    under maximum gossip traffic.

    If the ledger was never initialised (e.g. running run_gateway.py without
    the SoA), calls are silently dropped.
    """
    global _exo_seq, _exo_prev
    if _log_path is None:
        return
    if "timestamp" not in event:
        event = {"timestamp": time.time(), **event}
    # [EXO] tamper-evident chaining — link this event to the previous one.
    chained = _chained_event(event, _exo_seq, _exo_prev)
    _exo_prev = chained["exo_hash"]
    _exo_seq += 1
    # put_nowait on an unbounded Queue never raises QueueFull
    _queue.put_nowait(json.dumps(chained, separators=(",", ":")))


# ---------------------------------------------------------------------------
# [EXO] Hash-chain helpers — tamper-evidence for the Fossil Record
# ---------------------------------------------------------------------------

def _chain_body(event: dict) -> str:
    """Canonical serialisation hashed by the chain (excludes `exo_hash`).

    sort_keys makes the encoding independent of dict insertion order, so the
    writer and `verify_chain` always agree regardless of how the line was
    constructed or re-parsed.
    """
    return json.dumps(event, sort_keys=True, separators=(",", ":"))


def _chained_event(event: dict, seq: int, prev: str) -> dict:
    """Return a copy of `event` augmented with exo_seq / exo_prev / exo_hash."""
    e = dict(event)
    e["exo_seq"] = seq
    e["exo_prev"] = prev
    e["exo_hash"] = hashlib.sha256((prev + _chain_body(e)).encode()).hexdigest()
    return e


def verify_chain(path) -> Tuple[bool, int, Optional[str]]:
    """Re-walk a ledger file and verify its [EXO] hash chain.

    Returns (ok, n_events_verified, error).  `error` is None on success or a
    human-readable description of the first broken/altered/reordered line.
    A line with no `exo_hash` is treated as unchained (older format) and fails
    closed so callers can distinguish "verified intact" from "cannot attest".
    """
    prev = _EXO_GENESIS_PREV
    n = 0
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for i, line in enumerate(fh):
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                got = obj.pop("exo_hash", None)
                if got is None:
                    return False, n, f"line {i}: missing exo_hash (unchained)"
                if obj.get("exo_prev") != prev:
                    return False, n, f"line {i}: exo_prev mismatch (reordered or spliced)"
                calc = hashlib.sha256((prev + _chain_body(obj)).encode()).hexdigest()
                if calc != got:
                    return False, n, f"line {i}: exo_hash mismatch (event altered)"
                prev = got
                n += 1
    except FileNotFoundError:
        return False, 0, f"file not found: {path}"
    return True, n, None


# ---------------------------------------------------------------------------
# Internal writer — runs as a daemon asyncio task
# ---------------------------------------------------------------------------

async def _writer_loop() -> None:
    """Drain the event queue and write each line to disk via the executor.

    Blocking disk I/O is offloaded with run_in_executor so this coroutine
    yields back to the event loop during every write.  The 1-second timeout
    on queue.get() keeps the task responsive to cancellation.
    """
    loop = asyncio.get_running_loop()

    while True:
        try:
            line: str = await asyncio.wait_for(_queue.get(), timeout=1.0)
        except asyncio.TimeoutError:
            continue
        except asyncio.CancelledError:
            # Drain remaining events synchronously before exiting
            _drain_sync()
            break

        await loop.run_in_executor(_executor, _flush_line, line)
        _queue.task_done()


def _drain_sync() -> None:
    """Flush any queued lines synchronously during shutdown."""
    while not _queue.empty():
        try:
            line = _queue.get_nowait()
            _flush_line(line)
            _queue.task_done()
        except asyncio.QueueEmpty:
            break


def _flush_line(line: str) -> None:
    """Synchronous file append — always executed inside the thread executor.

    Opens and closes the file on each call so that every line is immediately
    visible to external processes running `tail -f`.
    """
    if _log_path is None:
        return
    try:
        with open(_log_path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError as exc:
        log.error("Ledger write failed: %s", exc)


# ---------------------------------------------------------------------------
# Typed event helpers — Directive C schema compliance
# ---------------------------------------------------------------------------

def node_graft(
    *,
    group: str,
    physics_engine: str,
    n: int,
    e: int,
    slot: str,
    parent_n: Optional[int],
    matrix_hash: str,
) -> None:
    """NODE_GRAFT — a node successfully joins the bifurcation topology.

    Emitted after the Ontological Arrival Index (N) and Effectual Address (E)
    have been assigned and all bilateral edges to the parent have been wired.
    """
    emit({
        "timestamp": time.time(),
        "event_type": "NODE_GRAFT",
        "group": group,
        "physics_engine": physics_engine,
        "node_signature": f"N:{n}",
        "coordinates": {"N": n, "E": e, "Slot": slot},
        "parent_N": parent_n,
        "matrix_hash": matrix_hash,
    })


def chronovertical_tick(
    *,
    group: str,
    n: int,
    drag: str,
    prev_hash: str,
    new_hash: str,
    hd_coefficient: float = 0.0,
    clock_delta: float = 0.0,
) -> None:
    """CHRONOVERTICAL_TICK — the nested 5×5→6×6→8×8 matrix has ratcheted.

    Emitted once per edge packet (both send and receive sides), proving the
    irreversible passage of causal time on this directed edge.
    prev_hash is captured before process_packet()/create_packet() executes;
    new_hash is read after, proving the state mutation occurred.

    CR LDD-Alpha6-001 additions:
      hd_coefficient — current Holographic Density H_d on this edge after ratchet.
      clock_delta    — Δ applied to the ratchet (Z-strata spread of anchor groups).
    """
    emit({
        "timestamp": time.time(),
        "event_type": "CHRONOVERTICAL_TICK",
        "group": group,
        "node_signature": f"N:{n}",
        "topological_drag": (drag or "?").upper(),
        "previous_matrix": prev_hash,
        "new_matrix": new_hash,
        "hd_coefficient": round(hd_coefficient, 4),
        "clock_delta": round(clock_delta, 4),
    })


def phase_lock_established(
    *,
    n_self: int,
    n_peer: int,
    shared_groups: List[str],
) -> None:
    """PHASE_LOCK_ESTABLISHED — a triangulated DM tunnel has been opened.

    Emitted when two nodes derive a shared bilateral DM seed from the
    intersection of their synchronised matrix states across ≥2 shared groups,
    proving joint topological history without a central key server.
    """
    emit({
        "timestamp": time.time(),
        "event_type": "PHASE_LOCK_ESTABLISHED",
        "intersecting_nodes": [f"N:{n_self}", f"N:{n_peer}"],
        "shared_groups": list(shared_groups),
    })


def node_prune(*, group: str, n: int) -> None:
    """NODE_PRUNE — a node has disconnected or gracefully left a group.

    Emitted for every group the departing node was a member of, signalling
    dead branches on the bifurcation tree for each channel independently.
    """
    emit({
        "timestamp": time.time(),
        "event_type": "NODE_PRUNE",
        "group": group,
        "node_signature": f"N:{n}",
    })


def horizon_rupture(
    *,
    group: str,
    n: int,
    peer_n: int,
    hd_coefficient: float,
    sheared_membrane_hash: str,
) -> None:
    """HORIZON_RUPTURE — holographic density limit exceeded; DM channel terminated.

    CR LDD-Alpha6-001: Emitted when H_d ≥ H_D_SATURATION on a directed DM edge.
    The phase-lock breaks, the tunnel terminates, and the unresolved membrane
    state is sheared off as algorithmic exhaust — irreversible causal information
    that cannot be reconstructed by either endpoint.

    sheared_membrane_hash is the SHA-256 of the 8×8 Harmonic Membrane tier
    at the moment of rupture, providing a cryptographic witness of the exhaust.
    """
    emit({
        "timestamp": time.time(),
        "event_type": "HORIZON_RUPTURE",
        "group": group,
        "node_signature": f"N:{n}",
        "peer_signature": f"N:{peer_n}",
        "hd_coefficient": round(hd_coefficient, 4),
        "sheared_membrane_hash": sheared_membrane_hash,
        "cause": "ALGORITHMIC_EXHAUST",
    })


# ---------------------------------------------------------------------------
# Experimental platform events — CR LDD-Alpha7-001
# ---------------------------------------------------------------------------

def experiment_genesis(
    *,
    experiment_id: str,
    slug: str,
    title: str,
    channel: str,
    physics_engine: str,
    capture_route: str,
    total_slots: Optional[int] = None,
    settings: Optional[dict] = None,
) -> None:
    """EXPERIMENT_GENESIS — an Experimenter instantiated a new experiment.

    CR LDD-Alpha7-001: emitted when `POST /admin/experiment/genesis` allocates a
    new experimental state-space on its own isolated channel.  The dashboard
    tails this event to surface the experiment in the Observatory Index and to
    drive the context-aware QR diode — keeping the dashboard a pure ledger
    reader (no registry / crypto import).
    """
    emit({
        "timestamp": time.time(),
        "event_type": "EXPERIMENT_GENESIS",
        "experiment_id": experiment_id,
        "slug": slug,
        "title": title,
        "channel": channel,
        "physics_engine": physics_engine,
        "capture_route": capture_route,
        "total_slots": total_slots,
        "settings": settings or {},
    })


def experiment_cycle_complete(
    *,
    experiment_id: str,
    slug: str,
    filled: int,
    total_slots: Optional[int],
) -> None:
    """EXPERIMENT_CYCLE_COMPLETE — an experiment filled all of its slots.

    CR LDD-Alpha7-001: for fixed-size experiments (e.g. Reconstructed Time's
    1440 minutes) this marks the moment the cycle closes and any completion hook
    (Phase 3: CKAN publish) fires.
    """
    emit({
        "timestamp": time.time(),
        "event_type": "EXPERIMENT_CYCLE_COMPLETE",
        "experiment_id": experiment_id,
        "slug": slug,
        "filled": filled,
        "total_slots": total_slots,
    })


def experiment_compute(*, experiment_id: str, slug: str, seq: int, operator: str,
                       operands, result: int, regime: str,
                       ruptured: bool = False, remainder: int = 0) -> None:
    """EXPERIMENT_COMPUTE — a Causal ALU operation resolved through the topology
    (Alpha 9, oxexp-causal-set).  The Observatory's real-time observation feed: the
    [EXO] inputs, the physical regime reached, and the resolved result.  The result
    came from the regime, never from arithmetic on the operands (the Two-Layer Rule).

    Alpha 10: `remainder` is the differential residue (a mod b for DIV; the
    over-excision deficit for SUB; 0 otherwise) — an *additive* field surfaced so
    oxexp-causal-history can accrete the prime/composite structure (no physics change)."""
    emit({
        "timestamp": time.time(),
        "event_type": "EXPERIMENT_COMPUTE",
        "experiment_id": experiment_id,
        "slug": slug,
        "seq": seq,
        "operator": operator,
        "operands": operands,
        "result": result,
        "regime": regime,
        "ruptured": ruptured,
        "remainder": remainder,
    })


def experiment_history_node(*, experiment_id: str, slug: str, seq: int, address: str,
                            impedance: float, prime: bool, regime: str = "") -> None:
    """EXPERIMENT_HISTORY_NODE — one addressed node accreted into a causal-history
    topology (Alpha 10, oxexp-causal-history).  The OPERATE-side observation feed:
    the ontological address, its cumulative drag (impedance = ontological distance
    from genesis), and whether it carries an irreducible residue (prime)."""
    emit({
        "timestamp": time.time(),
        "event_type": "EXPERIMENT_HISTORY_NODE",
        "experiment_id": experiment_id,
        "slug": slug,
        "seq": seq,
        "address": address,
        "impedance": impedance,
        "prime": prime,
        "regime": regime,
    })


def experiment_retired(*, experiment_id: str, slug: str) -> None:
    """EXPERIMENT_RETIRED — an experiment was torn down by the Experimenter.

    CR LDD-Alpha7-001: emitted by `POST /admin/experiment/{id}/retire`; the
    dashboard removes it from the Observatory and the diode reverts to the
    Intake Gateway when no experiments remain active.
    """
    emit({
        "timestamp": time.time(),
        "event_type": "EXPERIMENT_RETIRED",
        "experiment_id": experiment_id,
        "slug": slug,
    })


def experiment_enabled(*, slug: str) -> None:
    """EXPERIMENT_ENABLED — the server-owner made an experiment available for
    genesis (Alpha 9, Phase B).  The dashboard tails this to reflect the
    server-owner console state, staying a pure ledger reader."""
    emit({"timestamp": time.time(), "event_type": "EXPERIMENT_ENABLED", "slug": slug})


def experiment_disabled(*, slug: str) -> None:
    """EXPERIMENT_DISABLED — the server-owner withdrew an experiment (Alpha 9).
    D6: already-running instances continue; only new genesis is refused."""
    emit({"timestamp": time.time(), "event_type": "EXPERIMENT_DISABLED", "slug": slug})


def grant_set(*, slug: str, grants: dict) -> None:
    """GRANT_SET — the server-owner set the per-knob grant envelope for a slug
    (Alpha 9).  Recording it makes the bounds an experimenter was conditioned by
    tamper-evident, like every other causal act of authority."""
    emit({"timestamp": time.time(), "event_type": "GRANT_SET",
          "slug": slug, "grants": grants})


def experiment_record(
    *,
    experiment_id: str,
    slug: str,
    minute_index,
    image_hash: str,
    image_url: str,
) -> None:
    """EXPERIMENT_RECORD — a participant bound a capture to a slot.

    CR LDD-Alpha7-002: emitted when `POST /experiments/{id}/record` accepts a
    capture into its (unique) minute slot. The dashboard tails this to advance
    the Observatory progress and the grid; the [EXO] hash chain makes each
    accepted observation tamper-evident.
    """
    emit({
        "timestamp": time.time(),
        "event_type": "EXPERIMENT_RECORD",
        "experiment_id": experiment_id,
        "slug": slug,
        "minute_index": minute_index,
        "image_hash": image_hash,
        "image_url": image_url,
    })


def experiment_record_removed(*, experiment_id: str, slug: str, minute_index) -> None:
    """EXPERIMENT_RECORD_REMOVED — moderation cleared a filled slot.

    CR LDD-Alpha7-002: emitted by the `[EXO]` moderation endpoint
    `POST /admin/experiment/{id}/minute/{minute}/remove`.
    """
    emit({
        "timestamp": time.time(),
        "event_type": "EXPERIMENT_RECORD_REMOVED",
        "experiment_id": experiment_id,
        "slug": slug,
        "minute_index": minute_index,
    })


def experiment_echo(
    *,
    host_experiment_id: str,
    host_slug: str,
    author_n,
    emoji: str,
    echoes: int,
    voice: float,
) -> None:
    """EXPERIMENT_ECHO — a cross-experiment augmentation (Ontological Echoes).

    CR LDD-Alpha7-005: emitted when an author projects intent into a host
    channel via `POST /experiments/{host_id}/echo`.  Records the cross-reference
    (which augmentation acted on which host) and the metabolic amplification
    granted (`echoes`/`voice`) — the effectual voice the endo-dynamics conferred
    on the author's earned centrality.
    """
    emit({
        "timestamp": time.time(),
        "event_type": "EXPERIMENT_ECHO",
        "augmentation": "ontological_echoes",
        "host_experiment_id": host_experiment_id,
        "host_slug": host_slug,
        "author_signature": f"N:{author_n}" if author_n is not None else None,
        "emoji": emoji,
        "echoes": echoes,
        "voice": round(voice, 3),
    })


# ---------------------------------------------------------------------------
# [EXO] CLI:  python -m daemon.causal_ledger verify <ledger.jsonl>
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    if len(sys.argv) == 3 and sys.argv[1] == "verify":
        ok, count, err = verify_chain(sys.argv[2])
        if ok:
            print(f"[EXO] chain OK — {count} event(s) verified intact")
            sys.exit(0)
        print(f"[EXO] chain BROKEN after {count} event(s): {err}")
        sys.exit(1)
    print("usage: python -m daemon.causal_ledger verify <ledger.jsonl>")
    sys.exit(2)
