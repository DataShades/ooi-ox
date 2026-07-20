#!/usr/bin/env python3
"""
OOI Network — Synthetic Swarm Simulator
CR LDD-Alpha5-002: Thermodynamic Agency Test Suite
CR LDD-Alpha5-003: Indifference Drive Algorithm
CR LDD-Alpha5-004: Stochastic Evolution Chamber & Automated Epoch Supervisor

Connects headless synthetic agents to the OOI Gateway. Each agent is governed
by a Decision Temperature T ∈ [0,1] that determines its thermodynamic profile.

  Static profiles (CR LDD-Alpha5-002 / 003):
    Cold  (T=0)  — join established channels, stable pacing, pursue DM tunnels
    Warm  (T=1)  — spawn new channels, rapid bursts, high volatility
    COLD_ESCALATION / COLD_SHUFFLE — cold pacing + Indifference Drive

  Dynamic profiles (CR LDD-Alpha5-004):
    T ∈ (0,1) — all behavioural parameters linearly interpolated between the
    cold and warm extremes; T drifts by ±Gauss(0, 0.04) each burst cycle,
    forcing fluid transitions between exploitative and exploratory behaviour.

  Stochastic Evolution Chamber (CR LDD-Alpha5-004):
    An infinite, unattended epoch loop driven by random GRAFT / PRUNE / CHANNEL
    mutations.  Each epoch has a randomised lifespan (3 min – 2 hours) and
    terminates on timeout or detected thermodynamic deadlock:
      ABSOLUTE_ZERO  — population stable, avg drag → 0 (Still Life)
      HEAT_DEATH     — population → 0, drag saturated at 0xF (Algorithmic Exhaust)
    On each epoch boundary an atomic state purge is executed:
      Session Termination → Bilateral State Purge → Ledger Rotation →
      Genesis Re-Initialisation.

Usage:
    python swarm_simulator.py                              # Cooling Universe
    python swarm_simulator.py --playbook indifference_test
    python swarm_simulator.py --playbook crystallization
    python swarm_simulator.py --evolve                     # infinite chamber
    python swarm_simulator.py --evolve --min-epoch 300 --max-epoch 1800
    python swarm_simulator.py --warm 5 --cold 10 --strategy CLOCK_ESCALATION
    python swarm_simulator.py --config my_playbook.json

Requires: python ooi_network/run_all.py must already be running.
"""

import argparse
import asyncio
import collections
import glob
import json
import logging
import os
import random
import string
import textwrap
import time
from dataclasses import dataclass
from typing import Optional

import httpx
import websockets
from websockets.exceptions import ConnectionClosed, WebSocketException

# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("swarm")

# ── Network defaults ───────────────────────────────────────────────────────────
DEFAULT_GATEWAY = "ws://localhost:8765"
DEFAULT_SOA     = "http://localhost:8000"

# ── Logs directory for LedgerMonitor ──────────────────────────────────────────
DEFAULT_LOGS_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "ooi_network", "logs",
)

# [EXO] Make the shared boundary helper importable so the swarm presents the
# bearer credential across the god-level boundary when it is armed.  The swarm
# is a network client, but it still crosses the [EXO] membrane to reach the SoA.
import sys
_OOI_NETWORK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ooi_network")
if _OOI_NETWORK_DIR not in sys.path:
    sys.path.insert(0, _OOI_NETWORK_DIR)
from daemon import exo_boundary   # noqa: E402
from daemon import engines        # noqa: E402  — physics-engine registry (single source)

# ── VDF engine pools — sourced from the shared registry (daemon/engines.py) ──
COLD_ENGINES = engines.COLD_ENGINES
WARM_ENGINES = engines.WARM_ENGINES
ALL_ENGINES  = list(engines.ENGINE_NAMES)

# ── Engine escalation ladder (CLOCK_ESCALATION strategy) — from the registry ─
ENGINE_ESCALATION: dict[str, str] = engines.ESCALATION

# ── Synthetic message corpora ──────────────────────────────────────────────────
_COLD_MSGS = [
    "SYNC CHECK — stability confirmed at N={n} E={e}",
    "RATCHET NOMINAL — edge state consistent",
    "CAUSAL BEACON — bilateral drag holding low",
    "MATRIX DIGEST VERIFIED — no topological drift",
    "PHASE MAINTENANCE CYCLE — systemic entropy floor",
    "CRYSTALLISATION PULSE — lock convergence N={n}",
    "COLD CARRIER — epoch stable, drag floor confirmed",
    "TRIADIC INTEGRITY CHECK — all edges nominal",
]
_WARM_MSGS = [
    "ENTROPY SPIKE [{rnd}] — IGNITION SEQUENCE",
    "TOPOLOGICAL STORM [{rnd}] — MAX FRICTION",
    "BIFURCATION COLLAPSE [{rnd}] — DRAG 0xF",
    "CHAOS BURST [{rnd}] — STRATA BLEED EVENT",
    "PRIME CASCADE [{rnd}] — THERMAL RUNAWAY",
    "VOLATILE STATE [{rnd}] — PRUNE IMMINENT",
    "VORTEX [{rnd}] — NODE DISSOLVING",
    "DRAG OVERLOAD [{rnd}] — RATCHET SATURATED",
]
_MIGRATE_MSGS = [
    "INDIFFERENCE DRIVE — HIGH HEAT THRESHOLD BREACHED — MIGRATING",
    "FRICTION CEILING HIT — STRATUM FLIGHT INITIATED",
    "DRAG UNSUSTAINABLE — TOPOLOGICAL RE-GRAFT IN PROGRESS",
    "CLOCK SPEED ESCALATION — ASCENDING Z-AXIS",
    "SPATIAL SHUFFLE — DROPPING HIGH-FRICTION BONDS",
]


def _cold_msg(n: int = 0, e: int = 0) -> str:
    return random.choice(_COLD_MSGS).format(n=n, e=e)


def _warm_msg() -> str:
    rnd = "".join(random.choices(string.hexdigits.upper(), k=6))
    return random.choice(_WARM_MSGS).format(rnd=rnd)


def _migrate_msg() -> str:
    return random.choice(_MIGRATE_MSGS)


# ── Indifference Drive ─────────────────────────────────────────────────────────

@dataclass
class IndifferenceDrive:
    """
    Autonomous friction-minimisation strategy.

    CLOCK_ESCALATION — disconnect (NODE_PRUNE) then re-graft on the next
                       higher-Z VDF engine stratum to escape local friction.
    SPATIAL_SHUFFLE  — disconnect (NODE_PRUNE) then re-graft onto alternative
                       channels within the same stratum, blacklisting the
                       previous high-drag connections.
    """
    strategy:       str
    threshold:      int   = 8
    sustained_secs: float = 5.0


# ── Causal Ledger Monitor ─────────────────────────────────────────────────────

class LedgerMonitor:
    """
    Shared asyncio background task that tails the causal ledger JSONL.

    Tracks per-node topological_drag (for Indifference Drive, CR-003) and
    network-wide population + average drag (for Epoch Supervisor deadlock
    detection, CR-004).
    """

    SAMPLE_INTERVAL = 2.0
    MAX_SAMPLES     = 50

    def __init__(self, logs_dir: str = DEFAULT_LOGS_DIR):
        self._logs_dir  = logs_dir
        self._file: Optional[str] = None
        self._pos:  int           = 0
        # CR-003: per-uid drag samples
        self._drag: dict[str, collections.deque] = {}
        # CR-004: network-wide population tracking
        self._active_uids: set[str]        = set()
        self._pop_history: collections.deque = collections.deque(maxlen=500)
        self._running = False
        self._task: Optional[asyncio.Task] = None

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def start(self) -> None:
        if not os.path.isdir(self._logs_dir):
            log.warning("LedgerMonitor: logs dir missing: %s", self._logs_dir)
        self._running = True
        self._task    = asyncio.create_task(self._run(), name="ledger_monitor")

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    def reset(self) -> None:
        """
        Clear all tracked node/drag state after a ledger rotation.
        pop_history is intentionally retained to record the epoch boundary.
        """
        self._file = None
        self._pos  = 0
        self._drag.clear()
        self._active_uids.clear()

    # ── Internal ──────────────────────────────────────────────────────────────

    def _find_latest(self) -> Optional[str]:
        if not os.path.isdir(self._logs_dir):
            return None
        files = glob.glob(os.path.join(self._logs_dir, "soa_causal_ledger_*"))
        return max(files, key=os.path.getmtime) if files else None

    @staticmethod
    def _drag_int(s) -> int:
        try:
            return int(str(s), 16)
        except (TypeError, ValueError):
            return 0

    def _poll(self) -> None:
        latest = self._find_latest()
        if not latest:
            return
        if latest != self._file:
            self._file = latest
            self._pos  = 0
        try:
            with open(self._file, "r", encoding="utf-8") as f:
                f.seek(self._pos)
                for line in f:
                    s = line.strip()
                    if not s:
                        continue
                    try:
                        ev = json.loads(s)
                    except json.JSONDecodeError:
                        continue
                    etype = ev.get("event_type")
                    g     = ev.get("group", "")
                    sig   = ev.get("node_signature", "")
                    uid   = f"{g}:{sig}"
                    if etype == "CHRONOVERTICAL_TICK":
                        drag = self._drag_int(ev.get("topological_drag", "0"))
                        if uid not in self._drag:
                            self._drag[uid] = collections.deque(
                                maxlen=self.MAX_SAMPLES
                            )
                        self._drag[uid].append((time.monotonic(), drag))
                    elif etype == "NODE_GRAFT":
                        self._active_uids.add(uid)
                    elif etype == "NODE_PRUNE":
                        self._active_uids.discard(uid)
                self._pos = f.tell()
        except OSError:
            return

        # Network-wide population snapshot (taken once per poll cycle)
        pop        = len(self._active_uids)
        live_drags = [self._drag[u][-1][1]
                      for u in self._active_uids
                      if u in self._drag and self._drag[u]]
        avg_drag   = sum(live_drags) / len(live_drags) if live_drags else 0.0
        self._pop_history.append((time.monotonic(), pop, avg_drag))

    async def _run(self) -> None:
        while self._running:
            self._poll()
            await asyncio.sleep(self.SAMPLE_INTERVAL)

    # ── CR-003 query API ──────────────────────────────────────────────────────

    def is_high_heat(
        self, uid: str, threshold: int = 8, sustained: float = 5.0
    ) -> bool:
        samples = self._drag.get(uid)
        if not samples:
            return False
        cutoff = time.monotonic() - sustained
        recent = [(ts, d) for ts, d in samples if ts >= cutoff]
        return bool(recent) and all(d > threshold for _, d in recent)

    def latest_drag(self, uid: str) -> int:
        samples = self._drag.get(uid)
        return samples[-1][1] if samples else 0

    # ── CR-004 query API ──────────────────────────────────────────────────────

    def population_history(
        self, window_secs: float = 60.0
    ) -> list[tuple[float, int, float]]:
        """Return (timestamp, population, avg_drag) tuples within window."""
        cutoff = time.monotonic() - window_secs
        return [(ts, pop, drag) for ts, pop, drag in self._pop_history
                if ts >= cutoff]


# ── Agent behavioral profile ───────────────────────────────────────────────────

@dataclass
class AgentProfile:
    temperature:        float
    name_prefix:        str
    engines:            list
    join_existing:      bool
    create_groups:      bool
    groups_to_join:     int
    burst_count:        int
    burst_interval:     tuple
    msg_interval:       tuple
    disconnect_chance:  float
    attempt_dm:         bool
    dm_check_every:     int
    indifference_drive: Optional[IndifferenceDrive] = None


COLD = AgentProfile(
    temperature=0.0, name_prefix="cold",
    engines=COLD_ENGINES, join_existing=True, create_groups=False,
    groups_to_join=2, burst_count=1, burst_interval=(5.0, 10.0),
    msg_interval=(0.4, 0.8), disconnect_chance=0.002,
    attempt_dm=True, dm_check_every=4,
)
WARM = AgentProfile(
    temperature=1.0, name_prefix="warm",
    engines=WARM_ENGINES, join_existing=False, create_groups=True,
    groups_to_join=2, burst_count=8, burst_interval=(0.4, 1.5),
    msg_interval=(0.05, 0.15), disconnect_chance=0.12,
    attempt_dm=False, dm_check_every=999,
)
COLD_ESCALATION = AgentProfile(
    temperature=0.0, name_prefix="esc",
    engines=COLD_ENGINES, join_existing=True, create_groups=False,
    groups_to_join=2, burst_count=1, burst_interval=(5.0, 10.0),
    msg_interval=(0.4, 0.8), disconnect_chance=0.001,
    attempt_dm=True, dm_check_every=4,
    indifference_drive=IndifferenceDrive(strategy="CLOCK_ESCALATION"),
)
COLD_SHUFFLE = AgentProfile(
    temperature=0.0, name_prefix="shuf",
    engines=COLD_ENGINES, join_existing=True, create_groups=False,
    groups_to_join=2, burst_count=1, burst_interval=(5.0, 10.0),
    msg_interval=(0.4, 0.8), disconnect_chance=0.001,
    attempt_dm=False, dm_check_every=999,
    indifference_drive=IndifferenceDrive(strategy="SPATIAL_SHUFFLE"),
)


# ── Dynamic profile factory (CR LDD-Alpha5-004) ───────────────────────────────

def _build_dynamic_profile(T: float) -> AgentProfile:
    """
    Construct an AgentProfile by linearly interpolating all behavioural
    parameters between the cold (T=0) and warm (T=1) extremes.

    T quartile → Indifference Drive assignment:
      T < 0.30  → CLOCK_ESCALATION  (very cold: flee friction by climbing strata)
      0.30–0.49 → SPATIAL_SHUFFLE   (temperate: shuffle within-plane)
      T ≥ 0.50  → None              (warm agents embrace friction)
    """
    T = max(0.0, min(1.0, T))

    def lerp(a: float, b: float, t: float) -> float:
        return a + (b - a) * t

    if T < 0.25:
        prefix, drive = "cold", IndifferenceDrive(strategy="CLOCK_ESCALATION")
    elif T < 0.50:
        prefix, drive = "temp", IndifferenceDrive(strategy="SPATIAL_SHUFFLE")
    elif T < 0.75:
        prefix, drive = "warm", None
    else:
        prefix, drive = "hot",  None

    return AgentProfile(
        temperature       = T,
        name_prefix       = prefix,
        engines           = WARM_ENGINES if T >= 0.5 else COLD_ENGINES,
        join_existing     = T < 0.5,
        create_groups     = T >= 0.5,
        groups_to_join    = 2,
        burst_count       = max(1, round(lerp(1,    8,    T))),
        burst_interval    = (lerp(5.0, 0.4,  T), lerp(10.0, 1.5,  T)),
        msg_interval      = (lerp(0.4, 0.05, T), lerp(0.80, 0.15, T)),
        disconnect_chance = lerp(0.002, 0.12, T),
        attempt_dm        = T < 0.5,
        dm_check_every    = max(2, round(lerp(4, 20, T))),
        indifference_drive = drive,
    )


# ── Shared simulation state ────────────────────────────────────────────────────

class SimState:
    """Stats, shared flags, and the LedgerMonitor used by all agent coroutines."""

    def __init__(self, soa_url: str, logs_dir: str = DEFAULT_LOGS_DIR):
        self.soa_url  = soa_url
        self.shutdown = False
        self._ledger  = LedgerMonitor(logs_dir)
        self._stats: dict = {
            "connected":             0,
            "disconnected":          0,
            "msgs_sent":             0,
            "dms_attempted":         0,
            "dms_established":       0,
            "errors":                0,
            "escalations":           0,
            "shuffles":              0,
            "epochs_completed":      0,
            "mutations_total":       0,
            "deadlock_absolute_zero": 0,
            "deadlock_heat_death":   0,
        }

    @property
    def ledger(self) -> LedgerMonitor:
        return self._ledger

    async def start_ledger(self) -> None:
        await self._ledger.start()
        log.info("LedgerMonitor started  dir=%s", self._ledger._logs_dir)

    async def stop_ledger(self) -> None:
        await self._ledger.stop()

    def bump(self, key: str, n: int = 1) -> None:
        self._stats[key] = self._stats.get(key, 0) + n

    def report(self) -> str:
        s = self._stats
        return (
            f"alive={s['connected'] - s['disconnected']}  "
            f"connected={s['connected']}  gone={s['disconnected']}  "
            f"msgs={s['msgs_sent']}  dm_ok={s['dms_established']}  "
            f"esc={s['escalations']}  shuf={s['shuffles']}  "
            f"epochs={s['epochs_completed']}  mut={s['mutations_total']}  "
            f"dl(AZ={s['deadlock_absolute_zero']} "
            f"HD={s['deadlock_heat_death']})  err={s['errors']}"
        )

    async def fetch_groups(self) -> list[dict]:
        async with httpx.AsyncClient(timeout=5.0, headers=exo_boundary.auth_headers()) as c:
            try:
                r = await c.get(f"{self.soa_url}/groups")
                return r.json() if r.status_code == 200 else []
            except Exception:
                return []

    async def preflight(self) -> bool:
        async with httpx.AsyncClient(timeout=3.0, headers=exo_boundary.auth_headers()) as c:
            try:
                r = await c.get(f"{self.soa_url}/genesis")
                if r.status_code == 200:
                    log.info("SoA reachable — seed: %s",
                             r.json().get("seed", "?")[:30])
                    return True
            except Exception:
                pass
        log.error("SoA at %s is not responding. "
                  "Please run 'python ooi_network/run_all.py' first.", self.soa_url)
        return False


# ── Agent session ──────────────────────────────────────────────────────────────

class AgentSession:
    """
    One headless synthetic node on the OOI network.

    CR LDD-Alpha5-003 extension: IndifferenceDrive checks drag every burst
    cycle via the LedgerMonitor and triggers strata migration on High Heat.

    CR LDD-Alpha5-004 extension: Dynamic T drift.  For agents with
    0.0 < T < 1.0 (spawned by _build_dynamic_profile), the effective
    Decision Temperature drifts ±Gauss(0, 0.04) each burst cycle.  All
    behavioural parameters (burst count, intervals, disconnect chance, DM
    behaviour) are re-derived from the current T on every cycle, making the
    agent's behaviour fluid rather than fixed.
    """

    MAX_MIGRATIONS = 6

    def __init__(
        self,
        profile:     AgentProfile,
        state:       SimState,
        gateway_url: str,
        ledger:      Optional[LedgerMonitor] = None,
    ):
        self.profile  = profile
        self.state    = state
        self.gw_url   = gateway_url
        self.ledger   = ledger
        uid           = "".join(random.choices(
            string.ascii_lowercase + string.digits, k=6
        ))
        self.name     = f"{profile.name_prefix}_{uid}"
        self.node_id: Optional[str] = None

        # Per-connection state (reset each migration)
        self._ws      = None
        self._alive   = True
        self._inbox:  asyncio.Queue            = asyncio.Queue()
        self._groups: dict[str, dict]          = {}
        self._uid_set: set[str]                = set()
        self._pending_migration: Optional[list[str]] = None

        # Persistent across migrations
        self._blacklisted_groups: set[str] = set()

        # CR-004: dynamic T state
        self._current_T:  float = profile.temperature
        self._is_dynamic: bool  = 0.0 < profile.temperature < 1.0

    # ── Send / receive ────────────────────────────────────────────────────────

    async def _send(self, msg: dict) -> None:
        if self._ws and self._alive:
            try:
                await self._ws.send(json.dumps(msg))
            except Exception as exc:
                log.debug("[%s] send error: %s", self.name, exc)
                self._alive = False

    async def _recv_loop(self) -> None:
        try:
            async for raw in self._ws:
                try:
                    await self._inbox.put(json.loads(raw))
                except json.JSONDecodeError:
                    pass
        except (ConnectionClosed, WebSocketException):
            pass
        finally:
            self._alive = False
            await self._inbox.put(None)

    async def _recv(self, timeout: float = 5.0) -> Optional[dict]:
        try:
            return await asyncio.wait_for(self._inbox.get(), timeout=timeout)
        except asyncio.TimeoutError:
            return None

    async def _wait_for(self, msg_type: str, timeout: float = 8.0) -> Optional[dict]:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and self._alive:
            msg = await self._recv(min(deadline - time.monotonic(), 1.0))
            if msg is None:
                if not self._alive:
                    return None
                continue
            if msg.get("type") == msg_type:
                return msg
        return None

    def _drain_inbox(self) -> None:
        while not self._inbox.empty():
            try:
                self._inbox.get_nowait()
            except asyncio.QueueEmpty:
                break

    # ── Group helpers ──────────────────────────────────────────────────────────

    async def _create_group(self, name: str, engine: str) -> bool:
        await self._send({
            "type": "create_group", "group": name,
            "description": f"Swarm channel — {self.name} ({engine})",
            "physics_engine": engine,
        })
        msg = await self._wait_for("group_created", timeout=6.0)
        if msg:
            log.debug("[%s] created group '%s' engine=%s", self.name, name, engine)
            return True
        return False

    async def _join_group(self, name: str) -> bool:
        await self._send({"type": "join_group", "group": name})
        msg = await self._wait_for("group_joined", timeout=10.0)
        if msg and msg.get("group") == name:
            n_val = msg.get("n", 0)
            self._groups[name] = {
                "n": n_val, "e": msg.get("e_value", 0),
                "peers": list(msg.get("peers", [])),
                "engine": msg.get("physics_engine", ""),
            }
            self._uid_set.add(f"{name}:N:{n_val}")
            gs = self._groups[name]
            log.info("[%s] joined '%-14s'  N=%d  E=%+d  engine=%-14s  peers=%d",
                     self.name, name, gs["n"], gs["e"], gs["engine"],
                     len(gs["peers"]))
            return True
        log.warning("[%s] join_group '%s' failed", self.name, name)
        return False

    async def _send_message(self, group: str, text: str) -> None:
        await self._send({"type": "send_message", "group": group, "text": text})
        self.state.bump("msgs_sent")

    # ── DM phase-lock ──────────────────────────────────────────────────────────

    async def _attempt_dm(self) -> None:
        await self._send({"type": "get_dm_peers"})
        self.state.bump("dms_attempted")
        msg = await self._wait_for("dm_peers", timeout=4.0)
        if not msg:
            return
        eligible = msg.get("peers", [])
        if not eligible:
            return
        target  = random.choice(eligible)
        peer_id = target["peer_id"]
        anchors = target.get("anchored_in", [])
        log.info("[%s] DM attempt → %s  anchors=%s", self.name, peer_id, anchors)
        await self._send({"type": "init_dm", "target_node_id": peer_id})
        if await self._wait_for("dm_ready", timeout=6.0):
            log.info("[%s] PHASE-LOCK → %s", self.name, peer_id)
            self.state.bump("dms_established")

    # ── Indifference Drive helpers ─────────────────────────────────────────────

    def _compute_next_engines(self, triggered_uid: str) -> list[str]:
        drive = self.profile.indifference_drive
        if drive is None:
            return list(self.profile.engines)
        current_engine = self.profile.engines[0]
        for g, gdata in self._groups.items():
            if f"{g}:N:{gdata['n']}" == triggered_uid:
                current_engine = gdata["engine"]
                break
        if drive.strategy == "CLOCK_ESCALATION":
            nxt = ENGINE_ESCALATION.get(current_engine, "game_of_life")
            log.info("[%s] CLOCK_ESCALATION  %s → %s", self.name, current_engine, nxt)
            return [nxt]
        elif drive.strategy == "SPATIAL_SHUFFLE":
            for g in self._groups:
                self._blacklisted_groups.add(g)
            log.info("[%s] SPATIAL_SHUFFLE  blacklisted=%d  engine=%s",
                     self.name, len(self._blacklisted_groups), current_engine)
            return [current_engine]
        return list(self.profile.engines)

    # ── Main agent coroutine ──────────────────────────────────────────────────

    async def run(self) -> None:
        """
        Outer migration loop wraps the connect/bootstrap/behaviour block.
        On Indifference Drive fire: WS closes (NODE_PRUNE), outer loop
        reconnects on the target stratum (NODE_GRAFT).
        Dynamic T drift executes at the end of each burst cycle.
        """
        migration_count   = 0
        engines_override: Optional[list[str]] = None

        while migration_count <= self.MAX_MIGRATIONS and not self.state.shutdown:

            # Reset per-connection state
            self._alive             = True
            self._ws                = None
            self._groups            = {}
            self._uid_set           = set()
            self._pending_migration = None
            self._inbox             = asyncio.Queue()

            effective_engines = engines_override or list(self.profile.engines)
            engines_override  = None

            if migration_count > 0:
                drive = self.profile.indifference_drive
                strat = drive.strategy if drive else "?"
                await asyncio.sleep(random.uniform(0.5, 2.0))
                log.info("[%s] migration #%d  %s  engines=%s",
                         self.name, migration_count, strat, effective_engines)

            try:
                async with websockets.connect(
                    self.gw_url, open_timeout=10,
                    ping_interval=20, ping_timeout=10,
                ) as ws:
                    self._ws = ws
                    if migration_count == 0:
                        self.state.bump("connected")
                        log.info("[%s] connected  T=%.2f", self.name,
                                 self.profile.temperature)

                    recv_task = asyncio.create_task(
                        self._recv_loop(), name=f"{self.name}::recv"
                    )

                    # Gateway handshake
                    init_msg = await self._wait_for("init", timeout=10.0)
                    if not init_msg:
                        log.warning("[%s] no init — aborting", self.name)
                        recv_task.cancel()
                        break
                    self.node_id = init_msg.get("node_id")
                    await self._send({"type": "set_display_name", "name": self.name})
                    await asyncio.sleep(random.uniform(0.1, 0.4))

                    # Group selection
                    p = self.profile
                    groups_to_join: list[str] = []

                    if p.create_groups:
                        for _ in range(p.groups_to_join):
                            suffix = "".join(random.choices(
                                string.ascii_uppercase, k=3
                            ))
                            name   = f"WARM_{suffix}_{self.name[-4:].upper()}"
                            engine = random.choice(effective_engines)
                            if await self._create_group(name, engine):
                                groups_to_join.append(name)
                            await asyncio.sleep(random.uniform(0.2, 0.5))

                    if p.join_existing:
                        all_groups = await self.state.fetch_groups()
                        preferred  = [
                            g for g in all_groups
                            if g.get("physics_engine", "") in effective_engines
                            and g["name"] not in self._blacklisted_groups
                        ]
                        pool = preferred or [
                            g for g in all_groups
                            if g["name"] not in self._blacklisted_groups
                        ] or all_groups
                        random.shuffle(pool)
                        groups_to_join = [g["name"] for g in pool[:p.groups_to_join]]

                    if not groups_to_join:
                        suffix = "".join(random.choices(
                            string.ascii_uppercase, k=4
                        ))
                        name   = f"DEFAULT_{suffix}"
                        engine = effective_engines[0] if effective_engines else p.engines[0]
                        await self._create_group(name, engine)
                        groups_to_join.append(name)

                    for gname in groups_to_join:
                        if not self._alive:
                            break
                        await self._join_group(gname)
                        await asyncio.sleep(random.uniform(0.3, 0.8))

                    if not self._groups:
                        log.warning("[%s] joined no groups — exiting", self.name)
                        recv_task.cancel()
                        break

                    # ── Behaviour loop ─────────────────────────────────────
                    active_groups = list(self._groups.keys())
                    first_gs      = list(self._groups.values())[0]
                    n_val         = first_gs["n"]
                    e_val         = first_gs["e"]
                    burst_num     = 0
                    drive         = p.indifference_drive

                    while self._alive and not self.state.shutdown:

                        # ── CR-004: Derive effective params from current T ──
                        T_eff = self._current_T
                        if self._is_dynamic:
                            eff_burst  = max(1, round(1 + T_eff * 7))
                            eff_bi     = (5.0 - T_eff * 4.6, 10.0 - T_eff * 8.5)
                            eff_mi     = (0.40 - T_eff * 0.35, 0.80 - T_eff * 0.65)
                            eff_disc   = 0.002 + T_eff * 0.118
                            eff_dm     = T_eff < 0.5
                        else:
                            eff_burst  = p.burst_count
                            eff_bi     = p.burst_interval
                            eff_mi     = p.msg_interval
                            eff_disc   = p.disconnect_chance
                            eff_dm     = p.attempt_dm

                        # Voluntary prune
                        if random.random() < eff_disc:
                            log.info("[%s] voluntary prune (T=%.2f)", self.name, T_eff)
                            break

                        group = random.choice(active_groups)

                        for _ in range(eff_burst):
                            if not self._alive or self.state.shutdown:
                                break
                            if self._pending_migration:
                                await self._send_message(group, _migrate_msg())
                                break
                            text = (_warm_msg() if T_eff >= 0.5
                                    else _cold_msg(n_val, e_val))
                            await self._send_message(group, text)
                            await asyncio.sleep(random.uniform(*eff_mi))

                        burst_num += 1

                        if eff_dm and (burst_num % p.dm_check_every == 0):
                            await self._attempt_dm()

                        self._drain_inbox()

                        # ── CR-003: Indifference Drive check ───────────────
                        if drive and self.ledger:
                            for uid in self._uid_set:
                                if self.ledger.is_high_heat(
                                    uid, drive.threshold, drive.sustained_secs
                                ):
                                    drag_now = self.ledger.latest_drag(uid)
                                    log.info(
                                        "[%s] HIGH HEAT  uid=%s  drag=0x%X  %s",
                                        self.name, uid, drag_now, drive.strategy,
                                    )
                                    self._pending_migration = (
                                        self._compute_next_engines(uid)
                                    )
                                    if drive.strategy == "CLOCK_ESCALATION":
                                        self.state.bump("escalations")
                                    else:
                                        self.state.bump("shuffles")
                                    break

                        if self._pending_migration:
                            break

                        # ── CR-004: T drift (dynamic agents only) ──────────
                        if self._is_dynamic:
                            self._current_T = max(0.0, min(1.0,
                                self._current_T + random.gauss(0.0, 0.04)
                            ))
                            log.debug("[%s] T drift %.3f", self.name, self._current_T)

                        await asyncio.sleep(random.uniform(*eff_bi))

                    recv_task.cancel()
                    try:
                        await recv_task
                    except asyncio.CancelledError:
                        pass

            except (ConnectionClosed, WebSocketException, OSError) as exc:
                log.warning("[%s] connection lost: %s", self.name, type(exc).__name__)
                self.state.bump("errors")
                self._pending_migration = None
            except asyncio.CancelledError:
                self._pending_migration = None
                break
            except Exception as exc:
                log.error("[%s] unexpected error: %s", self.name, exc, exc_info=True)
                self.state.bump("errors")
                self._pending_migration = None
            finally:
                self._alive = False

            if self._pending_migration is None or self.state.shutdown:
                break
            engines_override = self._pending_migration
            migration_count += 1

        self.state.bump("disconnected")
        log.info("[%s] disconnected  migrations=%d", self.name, migration_count)


# ── Playbook definitions ───────────────────────────────────────────────────────

@dataclass
class Phase:
    name:       str
    profile:    Optional[AgentProfile]
    count:      int
    spawn_rate: float
    duration:   float


BUILTIN_PLAYBOOKS: dict[str, list[Phase]] = {
    "cooling_universe": [
        Phase("Big Bang",            WARM,  20, 0.0,   60.0),
        Phase("Mass Introduction",   COLD,  40, 1.0,  300.0),
        Phase("Metabolic Digestion", None,   0, 0.0,  300.0),
    ],
    "big_bang": [
        Phase("Entropy Flood", WARM, 30, 2.0, 120.0),
        Phase("Decay Hold",    None,  0, 0.0,  60.0),
    ],
    "cold_front": [
        Phase("Cold Invasion",   COLD, 20, 1.0, 180.0),
        Phase("Crystallisation", None,  0, 0.0, 120.0),
    ],
    "pulse": [
        Phase("Warm Pulse 1",    WARM, 10, 0.0,  30.0),
        Phase("Cold Response 1", COLD, 10, 0.0,  60.0),
        Phase("Warm Pulse 2",    WARM, 10, 0.0,  30.0),
        Phase("Cold Resolution", COLD, 10, 0.0, 120.0),
        Phase("Final Hold",      None,  0, 0.0,  60.0),
    ],
    "indifference_test": [
        Phase("Thermal Injection", WARM,            15, 2.0,  30.0),
        Phase("Escalation Wave",   COLD_ESCALATION, 20, 1.0, 180.0),
        Phase("Observation Hold",  None,             0, 0.0, 120.0),
    ],
    "crystallization": [
        Phase("Entropy Flood",   WARM,         20, 2.0,  45.0),
        Phase("Shuffle Cascade", COLD_SHUFFLE, 25, 1.0, 240.0),
        Phase("Crystal Hold",    None,          0, 0.0, 120.0),
    ],
}


# ── Playbook runner ────────────────────────────────────────────────────────────

async def _run_phase(
    phase: Phase, sim: SimState, gateway_url: str, running: list
) -> None:
    if phase.profile and phase.count > 0:
        drive = phase.profile.indifference_drive
        if drive:
            temp_label = f"T=0.0  IndifferenceDrive({drive.strategy})"
        else:
            temp_label = ("WARM T=1.0" if phase.profile.temperature >= 0.8
                          else "COLD T=0.0")
        rate_label = (f"{phase.spawn_rate:.1f}/s" if phase.spawn_rate > 0
                      else "burst")
        log.info("╔══════════════════════════════════════════════════════╗")
        log.info("║  Phase  : %-42s║", phase.name)
        log.info("║  Profile: %-42s║", temp_label)
        log.info("║  Agents : %-4d  Rate: %-36s║", phase.count, rate_label)
        log.info("║  Hold   : %-42s║", f"{phase.duration:.0f}s after last spawn")
        log.info("╚══════════════════════════════════════════════════════╝")
        for _ in range(phase.count):
            if sim.shutdown:
                break
            agent = AgentSession(phase.profile, sim, gateway_url, ledger=sim.ledger)
            running.append(asyncio.create_task(agent.run(), name=agent.name))
            if phase.spawn_rate > 0:
                await asyncio.sleep(1.0 / phase.spawn_rate)
            else:
                await asyncio.sleep(0.05)
    else:
        log.info("── Hold: %s (%.0fs) ──", phase.name, phase.duration)

    if phase.duration <= 0:
        return
    hold_end     = time.monotonic() + phase.duration
    next_report  = time.monotonic() + 10.0
    while time.monotonic() < hold_end and not sim.shutdown:
        await asyncio.sleep(1.0)
        if time.monotonic() >= next_report:
            elapsed = phase.duration - (hold_end - time.monotonic())
            alive   = sum(1 for t in running if not t.done())
            log.info("  ┊ [%+5.0fs / %.0fs]  alive=%d  %s",
                     elapsed, phase.duration, alive, sim.report())
            next_report = time.monotonic() + 10.0


async def run_simulation(
    phases: list[Phase], gateway_url: str, soa_url: str
) -> None:
    sim   = SimState(soa_url)
    tasks: list[asyncio.Task] = []
    if not await sim.preflight():
        return
    try:
        async with websockets.connect(gateway_url, open_timeout=5):
            log.info("Gateway reachable at %s", gateway_url)
    except Exception as exc:
        log.error("Gateway not reachable: %s", exc)
        return
    log.info("=" * 58)
    log.info("  OOI Swarm Simulator — CR LDD-Alpha5-002/003")
    log.info("  Gateway: %s  SoA: %s", gateway_url, soa_url)
    log.info("  Playbook: %d phase(s)", len(phases))
    log.info("=" * 58)
    await sim.start_ledger()
    try:
        for phase in phases:
            if sim.shutdown:
                break
            await _run_phase(phase, sim, gateway_url, tasks)
        residual = [t for t in tasks if not t.done()]
        if residual:
            log.info("Phases complete — waiting up to 30s for %d agent(s)…",
                     len(residual))
            _, pending = await asyncio.wait(residual, timeout=30.0)
            for t in pending:
                t.cancel()
            if pending:
                await asyncio.gather(*pending, return_exceptions=True)
    except asyncio.CancelledError:
        sim.shutdown = True
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
    finally:
        await sim.stop_ledger()
    log.info("=" * 58)
    log.info("  Simulation complete.  %s", sim.report())
    log.info("=" * 58)


# ═══════════════════════════════════════════════════════════════════════════════
# CR LDD-Alpha5-004 — Stochastic Evolution Chamber
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class EpochConfig:
    """
    Epoch lifecycle parameters for the Automated Epoch Supervisor.

    min_duration / max_duration — random lifespan bounds (seconds).
    deadlock_window — rolling history window for deadlock detection.
    zero_drag_threshold — avg drag ≤ this → candidate for Absolute Zero.
    full_drag_threshold — avg drag ≥ this → candidate for Heat Death.
    min_pop_for_abs_zero — population floor; below this Absolute Zero is not
                           declared (small transient populations are normal).
    min_samples — minimum population-history samples before any deadlock fires.
    min_epoch_secs — grace period; deadlock cannot be declared this early.
    """
    min_duration:        float = 180.0    # 3 minutes
    max_duration:        float = 7200.0   # 2 hours
    deadlock_window:     float = 60.0
    zero_drag_threshold: float = 1.0
    full_drag_threshold: float = 14.5
    min_pop_for_abs_zero: int  = 2
    min_samples:         int   = 10
    min_epoch_secs:      float = 120.0    # 2-minute grace period


class EpochSupervisor:
    """
    Monitors a running epoch and declares termination when either the
    stochastic lifespan expires or a thermodynamic deadlock is detected.

    Absolute Zero Crystallization — population plateau + avg drag ≤ threshold:
      the network has locked into a "Still Life" with zero computational
      friction.  Verified by requiring pop_variance ≤ 1 and mean_drag ≤ 1.0
      sustained for `deadlock_window` seconds.

    Systemic Heat Death — population → 0 + avg drag ≥ threshold:
      the universe has collapsed into un-metabolised Algorithmic Exhaust with
      no surviving nodes.  Verified by mean_pop ≤ 0.5 and mean_drag ≥ 14.5.
    """

    def __init__(self, config: EpochConfig, sim: SimState):
        self.config    = config
        self.sim       = sim
        self.epoch_num = 0
        self._start    = 0.0
        self._duration = 0.0

    def begin(self) -> None:
        self.epoch_num += 1
        self._start    = time.monotonic()
        self._duration = random.uniform(
            self.config.min_duration, self.config.max_duration
        )
        eta = time.strftime("%H:%M:%S",
                            time.localtime(time.time() + self._duration))
        log.info(
            "Epoch %d  lifespan=%.0fs (%.1f min)  terminates ~%s",
            self.epoch_num, self._duration, self._duration / 60, eta,
        )

    @property
    def elapsed(self) -> float:
        return time.monotonic() - self._start

    @property
    def remaining(self) -> float:
        return max(0.0, self._duration - self.elapsed)

    def is_expired(self) -> bool:
        return self.elapsed >= self._duration

    def check_deadlock(self) -> Optional[str]:
        """
        Return "ABSOLUTE_ZERO", "HEAT_DEATH", or None.
        Grace period of min_epoch_secs is enforced before any declaration.
        """
        if self.elapsed < self.config.min_epoch_secs:
            return None

        history = self.sim.ledger.population_history(self.config.deadlock_window)
        if len(history) < self.config.min_samples:
            return None

        pops  = [h[1] for h in history]
        drags = [h[2] for h in history]

        mean_pop  = sum(pops)  / len(pops)
        mean_drag = sum(drags) / len(drags)
        pop_range = max(pops) - min(pops)

        # Absolute Zero: population stable and non-trivial, drag near floor
        if (pop_range <= 1
                and mean_pop >= self.config.min_pop_for_abs_zero
                and mean_drag <= self.config.zero_drag_threshold):
            return "ABSOLUTE_ZERO"

        # Heat Death: population collapsed, drag was saturated
        if (mean_pop <= 0.5
                and mean_drag >= self.config.full_drag_threshold):
            return "HEAT_DEATH"

        return None


class StochasticMutationEngine:
    """
    Non-deterministic environmental mutation dispatcher (CR LDD-Alpha5-004).

    Each tick() selects uniformly from three primitive actions:
      GRAFT   — Spawn one agent with a randomly sampled T ∈ [0.05, 0.95].
                Suppressed when live agent count ≥ max_live_agents.
      PRUNE   — Force-cancel a randomly chosen live agent task, emitting a
                synthetic NODE_PRUNE immediately.
      CHANNEL — Register a new channel on a randomly selected VDF engine
                stratum via the SoA HTTP API.
    """

    def __init__(
        self,
        sim:            SimState,
        gateway_url:    str,
        max_live_agents: int = 50,
    ):
        self.sim         = sim
        self.gateway_url = gateway_url
        self.max_live    = max_live_agents
        self._tasks: list[asyncio.Task] = []
        self._mutations  = 0

    def _gc_tasks(self) -> None:
        self._tasks = [t for t in self._tasks if not t.done()]

    def live_count(self) -> int:
        self._gc_tasks()
        return len(self._tasks)

    async def tick(self) -> str:
        self._gc_tasks()
        self._mutations += 1

        # Suppress GRAFT when saturated; weight uniformly otherwise
        if len(self._tasks) >= self.max_live:
            action = random.choice(["PRUNE", "CHANNEL"])
        else:
            action = random.choice(["GRAFT", "PRUNE", "CHANNEL"])

        if   action == "GRAFT":   await self._graft()
        elif action == "PRUNE":   self._prune()
        elif action == "CHANNEL": await self._create_channel()

        self.sim.bump("mutations_total")
        return action

    async def _graft(self) -> None:
        T       = random.uniform(0.05, 0.95)
        profile = _build_dynamic_profile(T)
        agent   = AgentSession(profile, self.sim, self.gateway_url,
                               ledger=self.sim.ledger)
        task    = asyncio.create_task(agent.run(), name=agent.name)
        self._tasks.append(task)
        log.info("STOCH GRAFT   T=%.2f  agent=%-18s  live=%d",
                 T, agent.name, len(self._tasks))

    def _prune(self) -> None:
        if not self._tasks:
            log.debug("STOCH PRUNE   no live agents")
            return
        victim = random.choice(self._tasks)
        victim.cancel()
        log.info("STOCH PRUNE   %s cancelled", victim.get_name())

    async def _create_channel(self) -> None:
        engine = random.choice(ALL_ENGINES)
        suffix = "".join(random.choices(string.ascii_uppercase, k=4))
        name   = f"STOCH_{suffix}"
        try:
            async with httpx.AsyncClient(timeout=5.0, headers=exo_boundary.auth_headers()) as c:
                r = await c.post(
                    f"{self.sim.soa_url}/groups",
                    json={"name": name, "physics_engine": engine,
                          "description": "Stochastic evolution channel"},
                )
                if r.status_code == 200:
                    log.info("STOCH CHANNEL  %-16s  engine=%s", name, engine)
        except Exception as exc:
            log.debug("STOCH CHANNEL failed: %s", exc)

    def cancel_all(self) -> None:
        for t in self._tasks:
            if not t.done():
                t.cancel()

    async def await_all_done(self, timeout: float = 5.0) -> None:
        if self._tasks:
            await asyncio.wait(self._tasks, timeout=timeout)
            await asyncio.gather(*self._tasks, return_exceptions=True)
        self._tasks.clear()


# ── Epoch reset ────────────────────────────────────────────────────────────────

async def reset_epoch(
    sim:     SimState,
    engine:  StochasticMutationEngine,
    soa_url: str,
    reason:  str = "TIMEOUT",
) -> None:
    """
    Atomic four-step state purge between epochs:

    [1/4] Session Termination   — cancel all agent tasks; wait for WS closes
    [2/4] Bilateral State Purge — confirmed via graceful WS disconnects above
    [3/4] Ledger Rotation       — POST /admin/reset on SoA; clears in-process
                                  node/group registries and rotates JSONL file
    [4/4] Genesis Re-Init       — reset LedgerMonitor, restart background poller
    """
    log.info("╔══════════════════════════════════════════════════════╗")
    log.info("║  EPOCH RESET   reason: %-33s║", reason)
    log.info("╚══════════════════════════════════════════════════════╝")

    alive = engine.live_count()
    log.info("  [1/4] Terminating %d active agent sessions…", alive)
    engine.cancel_all()
    await engine.await_all_done(timeout=5.0)

    log.info("  [2/4] Bilateral state purge complete (WS disconnects propagated)")

    log.info("  [3/4] Rotating ledger via SoA /admin/reset…")
    try:
        async with httpx.AsyncClient(timeout=8.0, headers=exo_boundary.auth_headers()) as c:
            r    = await c.post(f"{soa_url}/admin/reset")
            data = r.json()
            log.info("  Ledger rotated → %s", data.get("ledger_file", "?"))
    except Exception as exc:
        log.warning("  /admin/reset failed: %s (state purge may be partial)", exc)

    log.info("  [4/4] Resetting LedgerMonitor for new epoch…")
    await sim.stop_ledger()
    sim.ledger.reset()
    await asyncio.sleep(0.5)
    await sim.start_ledger()

    log.info("  Epoch reset complete — beginning next evolution cycle.")


# ── Stochastic Evolution Chamber ───────────────────────────────────────────────

async def run_evolution_chamber(
    gateway_url:       str,
    soa_url:           str,
    epoch_config:      EpochConfig,
    mutation_interval: float = 5.0,
    max_live_agents:   int   = 50,
) -> None:
    """
    The Stochastic Evolution Chamber (CR LDD-Alpha5-004).

    Runs an infinite sequence of epochs.  Each epoch:
      1. Begins with a random lifespan drawn from [min_duration, max_duration].
      2. The StochasticMutationEngine dispatches GRAFT/PRUNE/CHANNEL ticks
         every `mutation_interval` seconds.
      3. EpochSupervisor monitors for lifespan expiry and deadlock conditions.
      4. On termination, reset_epoch() atomically purges all state and the
         next epoch begins immediately.

    Runs forever until interrupted (Ctrl-C).
    """
    sim = SimState(soa_url)
    if not await sim.preflight():
        return

    try:
        async with websockets.connect(gateway_url, open_timeout=5):
            log.info("Gateway reachable at %s", gateway_url)
    except Exception as exc:
        log.error("Gateway not reachable: %s", exc)
        return

    supervisor = EpochSupervisor(epoch_config, sim)
    engine     = StochasticMutationEngine(sim, gateway_url, max_live_agents)

    log.info("=" * 58)
    log.info("  OOI Stochastic Evolution Chamber — CR LDD-Alpha5-004")
    log.info("  Gateway: %s  SoA: %s", gateway_url, soa_url)
    log.info("  Epoch: %.0f – %.0fs  |  Mutation interval: %.1fs",
             epoch_config.min_duration, epoch_config.max_duration,
             mutation_interval)
    log.info("  Max live agents: %d  |  Press Ctrl-C to halt.", max_live_agents)
    log.info("=" * 58)

    await sim.start_ledger()

    try:
        while not sim.shutdown:
            supervisor.begin()
            termination_reason = "TIMEOUT"

            # Epoch mutation loop
            while not sim.shutdown and not supervisor.is_expired():
                action = await engine.tick()
                log.debug(
                    "tick #%-5d  action=%-7s  live=%-3d  remaining=%.0fs",
                    engine._mutations, action, engine.live_count(),
                    supervisor.remaining,
                )

                deadlock = supervisor.check_deadlock()
                if deadlock:
                    log.info("DEADLOCK %s  after %.0fs  epoch=%d",
                             deadlock, supervisor.elapsed, supervisor.epoch_num)
                    sim.bump(f"deadlock_{deadlock.lower()}")
                    termination_reason = deadlock
                    break

                await asyncio.sleep(mutation_interval)

            if sim.shutdown:
                break

            log.info(
                "Epoch %d ended  reason=%-14s  elapsed=%.0fs  live=%d",
                supervisor.epoch_num, termination_reason,
                supervisor.elapsed, engine.live_count(),
            )
            log.info("  Stats: %s", sim.report())
            sim.bump("epochs_completed")

            await reset_epoch(sim, engine, soa_url, reason=termination_reason)

    except asyncio.CancelledError:
        log.info("Evolution Chamber interrupted — cleaning up…")
        sim.shutdown = True

    finally:
        engine.cancel_all()
        await engine.await_all_done(timeout=10.0)
        await sim.stop_ledger()

    log.info("=" * 58)
    log.info("  Evolution Chamber terminated.")
    log.info("  Epochs:     %d", sim._stats.get("epochs_completed", 0))
    log.info("  Mutations:  %d", sim._stats.get("mutations_total", 0))
    log.info("  DL Abs0:    %d", sim._stats.get("deadlock_absolute_zero", 0))
    log.info("  DL HeatD:   %d", sim._stats.get("deadlock_heat_death", 0))
    log.info("=" * 58)


# ── CLI helpers ────────────────────────────────────────────────────────────────

def _phases_from_config(cfg: dict) -> list[Phase]:
    drive_map = {
        "CLOCK_ESCALATION": IndifferenceDrive(strategy="CLOCK_ESCALATION"),
        "SPATIAL_SHUFFLE" : IndifferenceDrive(strategy="SPATIAL_SHUFFLE"),
    }
    profile_map = {
        "warm":            WARM,
        "cold":            COLD,
        "cold_escalation": COLD_ESCALATION,
        "cold_shuffle":    COLD_SHUFFLE,
        "hold":            None,
    }
    out = []
    for raw in cfg.get("phases", []):
        ptype   = raw.get("type", "hold").lower()
        profile = profile_map.get(ptype)
        strat   = raw.get("strategy")
        if strat and profile is not None and profile.indifference_drive is None:
            from dataclasses import replace
            profile = replace(profile, indifference_drive=drive_map.get(strat))
        out.append(Phase(
            name       = raw.get("name", ptype),
            profile    = profile,
            count      = int(raw.get("count", 0)),
            spawn_rate = float(raw.get("rate", 0.0)),
            duration   = float(raw.get("duration", 60.0)),
        ))
    return out


def _quick_phases(args) -> list[Phase]:
    strat        = getattr(args, "strategy", None)
    cold_profile = COLD
    if strat == "CLOCK_ESCALATION":
        cold_profile = COLD_ESCALATION
    elif strat == "SPATIAL_SHUFFLE":
        cold_profile = COLD_SHUFFLE
    phases = []
    if args.warm:
        phases.append(Phase("Warm Injection", WARM,         args.warm, 1.0, 0.0))
    if args.cold:
        phases.append(Phase("Cold Injection", cold_profile, args.cold, 1.0, 0.0))
    phases.append(Phase("Hold", None, 0, 0.0, float(args.hold)))
    return phases


def build_cli() -> argparse.ArgumentParser:
    pb_names = ", ".join(BUILTIN_PLAYBOOKS)
    p = argparse.ArgumentParser(
        prog="swarm_simulator.py",
        description="OOI Synthetic Swarm Simulator — CR LDD-Alpha5-002/003/004",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(f"""
        Built-in playbooks  ({pb_names}):

          cooling_universe     Big Bang → Mass Introduction → Metabolic Digestion
          big_bang             30 warm @ 2/s, 60s decay hold
          cold_front           20 cold @ 1/s, 2 min crystallisation hold
          pulse                4x alternating warm/cold injection cycles
          indifference_test    CR-003: thermal flood + CLOCK_ESCALATION agents
          crystallization      CR-003: entropy flood + SPATIAL_SHUFFLE agents

        Stochastic Evolution Chamber  (--evolve):
          Infinite unattended epoch loop; each epoch is randomly terminated by
          either a stochastic lifespan timer or a deadlock detection:
            ABSOLUTE_ZERO — population stable, avg drag → 0  (Still Life)
            HEAT_DEATH    — population → 0, drag saturated at 0xF  (Exhaust)
          Between epochs an atomic state purge is executed.

        Indifference Drive  (--strategy for quick mode):
          --strategy CLOCK_ESCALATION  Cold agents migrate up Z-axis strata
          --strategy SPATIAL_SHUFFLE   Cold agents reshuffle same-stratum bonds

        Custom JSON config  (--config file.json):
          {{
            "phases": [
              {{"name":"Heat","type":"warm","count":10,"rate":2.0,"duration":60}},
              {{"name":"Esc","type":"cold","count":20,"rate":1.0,
                "duration":180,"strategy":"CLOCK_ESCALATION"}}
            ]
          }}

        Examples:
          python swarm_simulator.py
          python swarm_simulator.py --playbook indifference_test
          python swarm_simulator.py --evolve
          python swarm_simulator.py --evolve --min-epoch 300 --max-epoch 1800 --max-agents 30
          python swarm_simulator.py --warm 10 --cold 20 --strategy CLOCK_ESCALATION
          python swarm_simulator.py --config pb.json --gateway ws://10.0.0.5:8765
        """),
    )

    # Playbook / quick mode
    p.add_argument("--playbook", choices=list(BUILTIN_PLAYBOOKS),
                   default="cooling_universe", metavar="NAME",
                   help=f"Built-in playbook (default: cooling_universe). "
                        f"Choices: {pb_names}")
    p.add_argument("--warm",     type=int,   metavar="N",
                   help="Quick: spawn N warm agents, then hold")
    p.add_argument("--cold",     type=int,   metavar="N",
                   help="Quick: spawn N cold agents, then hold")
    p.add_argument("--hold",     type=float, default=120.0, metavar="SECS",
                   help="Hold duration for quick mode (default: 120)")
    p.add_argument("--strategy", choices=["CLOCK_ESCALATION", "SPATIAL_SHUFFLE"],
                   metavar="STRAT",
                   help="Attach Indifference Drive to cold agents in quick mode")

    # Evolution Chamber (CR-004)
    p.add_argument("--evolve", action="store_true",
                   help="Run the Stochastic Evolution Chamber (infinite epoch loop)")
    p.add_argument("--min-epoch", type=float, default=180.0, metavar="SECS",
                   help="Minimum epoch duration in seconds (default: 180)")
    p.add_argument("--max-epoch", type=float, default=7200.0, metavar="SECS",
                   help="Maximum epoch duration in seconds (default: 7200)")
    p.add_argument("--mutation-interval", type=float, default=5.0, metavar="SECS",
                   help="Seconds between stochastic mutation ticks (default: 5)")
    p.add_argument("--max-agents", type=int, default=50, metavar="N",
                   help="Maximum live agents in the evolution chamber (default: 50)")

    # Network
    p.add_argument("--gateway", default=DEFAULT_GATEWAY, metavar="URL",
                   help=f"Gateway WebSocket URL (default: {DEFAULT_GATEWAY})")
    p.add_argument("--soa",     default=DEFAULT_SOA,     metavar="URL",
                   help=f"SoA HTTP URL (default: {DEFAULT_SOA})")
    p.add_argument("--config",  metavar="FILE",
                   help="Load playbook phases from a JSON file")
    p.add_argument("--verbose", action="store_true",
                   help="Enable DEBUG-level logging")
    return p


def main() -> None:
    parser = build_cli()
    args   = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # CR-004: Evolution Chamber takes priority over all other modes
    if args.evolve:
        cfg = EpochConfig(
            min_duration=args.min_epoch,
            max_duration=args.max_epoch,
        )
        try:
            asyncio.run(run_evolution_chamber(
                args.gateway, args.soa, cfg,
                mutation_interval=args.mutation_interval,
                max_live_agents=args.max_agents,
            ))
        except KeyboardInterrupt:
            log.info("Interrupted by user.")
        return

    # Standard playbook / quick mode
    if args.config:
        with open(args.config, "r", encoding="utf-8") as f:
            cfg_json = json.load(f)
        phases = _phases_from_config(cfg_json)
        log.info("Loaded playbook from %s (%d phases)", args.config, len(phases))
    elif args.warm or args.cold:
        phases = _quick_phases(args)
    else:
        phases = BUILTIN_PLAYBOOKS[args.playbook]
        log.info("Using built-in playbook: %s", args.playbook)

    try:
        asyncio.run(run_simulation(phases, args.gateway, args.soa))
    except KeyboardInterrupt:
        log.info("Interrupted by user.")


if __name__ == "__main__":
    main()
