"""
OOI Gateway  —  Epic 1: Decentralised Mesh & Bilateral State
=============================================================
This module replaces the v2 hub-and-spoke relay model with a
bilateral-state mesh routed via an in-process GroupBus.

Key differences from v2
------------------------
v2: One GroupCrypto (global matrix) per group, shared by all members.
    All packets route through the SoA relay with a global sequence counter.
    Only one packet can be in flight per group at a time (global send-lock).

Epic 1:
  ChannelConfinement — [EXO] god-level AEAD confinement of channel content
                     (ChaCha20-Poly1305 + HKDF from the genesis seed).  Holds
                     an entity outside the network out; owns content secrecy.
  EdgeCrypto       — [ENDO] directed bilateral causal layer, one per peer pair
                     per direction.  Only the designated sender ever writes it;
                     unforgeable by causal history, owns causal authenticity.
  GroupBus         — in-process message router replacing the SoA relay.
                     In production this becomes direct WebSocket connections
                     between node processes.
  Gossip protocol  — each node forwards new channel messages to all its
                     peers except the one it received from, deduplicated by
                     msg_id.
  Triadic Closure   — MAX_PEERS_PER_GROUP = 3.  Each node maintains exactly 3
                     bilateral edges: one inbound from its parent, one outbound
                     to its O-child, one outbound to its C-child.  Enforced by
                     the GroupBus gate system, not by arbitrary length checks.

Dual-axis node identity (CR LDD-Alpha3-005)
-------------------------------------------
Every node carries two orthogonal addresses, confirmed by the Engineering
Response that resolved CR -005:

  N  (Ontological Arrival Index) — a monotonic integer assigned by the
     GroupBus at join time.  Encodes causal arrival order: N = (N-1) + 1.
     This is the temporal axis: *when* the node entered the network.
     The "+1" in the formula is the literal integer 1 in E = 1 − O − C,
     not a physical peer — the Epistemic Anchor is embedded in the
     cryptographic derivation, not in a separate edge.

  E  (Effectual Address) — calculated spatial coordinate: E = 1 − O − C,
     where O = C = parent.E.  Determines *where* the node sits in the
     bifurcation tree.  Governs physical edge formation.

The two axes are orthogonal: N tracks Time; E tracks Space.  The node_id
UUID is retained as the transport key (it seeds EdgeCrypto edge derivation)
and must not be replaced with N for structural routing.

Send-lock scope
---------------
In v2 the send-lock covered the whole group — only one node in the entire
channel could send at a time.  In Epic 1 each directed edge has its own
independent lock.  Alice can send to Bob on the A→B edge while Charlie
simultaneously sends to Alice on the C→A edge without any conflict.

Trailing Path Catch-Up
-----------------------
The GroupBus maintains a plaintext history of decrypted channel messages
(sender, display_name, text, timestamp).  When a late joiner connects, the
GroupBus delivers this history immediately before live traffic starts.
In production, the parent node serves history peer-to-peer over its own
WebSocket connection.

CR LDD-Alpha3-007 — Emergent Ontological Identity & Causal Telemetry
---------------------------------------------------------------------
  Telemetry         — live drag_coefficient, matrix hash, and N/E/Depth
                      coordinates are pushed to the UI after every packet.
  DM tunnels        — private bilateral channels derived from the intersection
                      of two nodes' synchronized edge matrices across ≥2 shared
                      groups.  Proof of joint topological history is required.
  Causal beacon     — nodes periodically push their ontological footprint
                      (engines, N/E coordinates, matrix digests) to the SoA.
"""

import asyncio
import collections
import hashlib
import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Set

import httpx
import websockets
from websockets.exceptions import ConnectionClosed

from .crypto_core import (
    ChannelConfinement, EdgeCrypto, HolographicEnvelope,
    H_D_SATURATION, Z_STRATUM,
)
from . import causal_ledger as ledger
from . import exo_boundary   # [EXO] god-level boundary: bearer auth + TLS context

log = logging.getLogger("gateway")

MAX_PEERS_PER_GROUP = 3   # Triadic Closure: parent + O-child + C-child

# Gateway WebSocket protocol version — bump on any breaking wire change.
# Sent in the `init` event so a client can detect incompatibility.  See PROTOCOL.md.
PROTOCOL_VERSION = 1

# Bounds on the gateway's long-lived collections so a never-restarted process
# cannot leak memory under sustained traffic (review §6 — reliability).
SEEN_CACHE_MAXLEN = 8192   # recent msg_ids retained per edge / DM for gossip dedup
HISTORY_MAXLEN    = 500    # recent channel messages kept for late-joiner catch-up


class SeenCache:
    """Bounded de-duplication cache for gossip msg_ids (FIFO eviction).

    Replaces an unbounded set: a gossip flood completes in O(log N) hops, so a
    msg_id only needs to be remembered briefly to suppress duplicates.  Retaining
    the most recent `maxlen` ids caps memory at O(maxlen) per edge while still
    deduping every realistic re-arrival.  Exposes the `in` / `.add()` / `len()`
    interface of the set it replaces, so call sites are unchanged.
    """

    __slots__ = ("_ids", "_maxlen")

    def __init__(self, maxlen: int = SEEN_CACHE_MAXLEN):
        self._ids: "collections.OrderedDict[str, None]" = collections.OrderedDict()
        self._maxlen = maxlen

    def __contains__(self, msg_id: str) -> bool:
        return msg_id in self._ids

    def add(self, msg_id: str) -> None:
        if msg_id in self._ids:
            return
        self._ids[msg_id] = None
        if len(self._ids) > self._maxlen:
            self._ids.popitem(last=False)   # evict the oldest id

    def __len__(self) -> int:
        return len(self._ids)


# ---------------------------------------------------------------------------
# GroupBus — in-process P2P message router
# ---------------------------------------------------------------------------

class GroupBus:
    """
    Routes bilateral packets between NodeSessions in the same group.
    Simulates direct node-to-node WebSocket connections.

    Each member gets an asyncio.Queue.  The sender calls send_to() with a
    receiver node_id; the receiver's listener task pulls from its queue.

    Also maintains a plaintext history list for late-joiner catch-up and an
    open-gate registry for Ontological Routing (LDD-Alpha3-003).  A "gate" is
    a node that still has room for an O-child or C-child.  New nodes claim the
    shallowest available gate (BFS order) and compute their Effectual Address
    as E = 1 − O − C, where O = C = parent.E.
    """

    def __init__(self, group_name: str, physics_engine: str = "pi_spigot",
                 history_depth: Optional[int] = None):
        self.group_name = group_name
        self.physics_engine = physics_engine
        self._queues: Dict[str, asyncio.Queue] = {}
        # Bounded ring of recent decrypted messages for late-joiner catch-up.
        # Alpha 9: an experiment's `history_depth` setting overrides the default
        # cap (0 = a "True Present" — no catch-up); None = the platform default.
        maxlen = HISTORY_MAXLEN if history_depth is None else max(0, int(history_depth))
        self.history: "collections.deque[dict]" = collections.deque(maxlen=maxlen)
        # Ontological routing: open gates — nodes still accepting children
        self._gates: Dict[str, dict] = {}  # node_id → gate record
        self._gate_seq: int = 0            # monotonic join counter (BFS tie-break)
        # Ontological Arrival Index — N = (N-1) + 1 causal timeline (CR LDD-Alpha3-005)
        self._node_counter: int = 0

    def join(self, node_id: str) -> asyncio.Queue:
        q = asyncio.Queue()
        self._queues[node_id] = q
        return q

    def leave(self, node_id: str):
        self._queues.pop(node_id, None)

    def peers(self, exclude: str = None) -> List[str]:
        return [nid for nid in self._queues if nid != exclude]

    async def send_to(self, receiver_id: str, message: dict):
        q = self._queues.get(receiver_id)
        if q:
            await q.put(message)

    def record(self, entry: dict):
        """Append a decrypted message to the history for late joiners."""
        self.history.append(entry)

    def assign_n(self) -> int:
        """Assign the next sequential Ontological Arrival Index (N) to a joining node.

        N = (N-1) + 1: each call increments the causal counter and returns the
        new value.  N=1 is the genesis atom of this group.  N encodes temporal
        arrival order (Time); the Effectual Address E encodes spatial position
        in the bifurcation tree (Space).  The two axes are orthogonal.
        """
        self._node_counter += 1
        return self._node_counter

    # ------------------------------------------------------------------
    # Ontological Routing — gate management
    # ------------------------------------------------------------------

    def register_gate(self, node_id: str, e_value: int, depth: int):
        """Advertise node_id as an open gate accepting O and C children."""
        self._gates[node_id] = {
            "e_value": e_value,
            "depth": depth,
            "seq": self._gate_seq,
            "o_taken": False,
            "c_taken": False,
        }
        self._gate_seq += 1

    def get_lowest_open_gate(self, exclude: str = None) -> Optional[tuple]:
        """Return (node_id, e_value, depth) for the shallowest available gate.

        Gates at the same depth are served FIFO (by registration order) to fill
        the tree breadth-first before growing deeper.
        """
        candidates = [
            (g["depth"], g["seq"], nid, g["e_value"])
            for nid, g in self._gates.items()
            if nid != exclude and (not g["o_taken"] or not g["c_taken"])
        ]
        if not candidates:
            return None
        candidates.sort()
        depth, _, node_id, e_value = candidates[0]
        return (node_id, e_value, depth)

    def claim_slot(self, parent_id: str) -> Optional[str]:
        """Atomically claim the next free slot (O before C) on parent_id.

        Returns the slot name ('O' or 'C'), or None if the gate is already
        full.  Removes the gate once both slots are taken (Triadic Closure).
        """
        gate = self._gates.get(parent_id)
        if not gate:
            return None
        if not gate["o_taken"]:
            gate["o_taken"] = True
            if gate["c_taken"]:
                del self._gates[parent_id]
            return "O"
        if not gate["c_taken"]:
            gate["c_taken"] = True
            del self._gates[parent_id]
            return "C"
        return None

    def release_gate(self, node_id: str):
        """Remove a node's gate entry when it leaves the group."""
        self._gates.pop(node_id, None)


# ---------------------------------------------------------------------------
# Per-group state held by each NodeSession
# ---------------------------------------------------------------------------

class GroupState:
    def __init__(self, group_name: str, channel_crypto: ChannelConfinement,
                 receive_queue: asyncio.Queue, physics_engine: str = "pi_spigot"):
        self.group_name = group_name
        self.channel_crypto = channel_crypto
        self.receive_queue = receive_queue
        self.physics_engine = physics_engine

        # Directed edge crypto per peer
        self.send_edges: Dict[str, EdgeCrypto] = {}    # peer_id → me→peer edge
        self.recv_edges: Dict[str, EdgeCrypto] = {}    # peer_id → peer→me edge
        self.send_locks: Dict[str, asyncio.Lock] = {}  # peer_id → lock on me→peer

        self.peers: Set[str] = set()
        self.seen_msg_ids = SeenCache()
        self.listener_task: Optional[asyncio.Task] = None

        # Ontological routing state (LDD-Alpha3-003 / -005)
        self.n: int = 0                # Ontological Arrival Index: N = (N-1) + 1  (Time)
        self.e_value: int = 0          # Effectual Address: E = 1 − O − C           (Space)
        self.depth: int = 0            # Distance from genesis in the bifurcation tree
        self.slot: str = "genesis"     # Which slot this node claimed: 'O', 'C', or 'genesis'
        self.parent_id: Optional[str] = None


# ---------------------------------------------------------------------------
# DM State — per-peer private tunnel (CR LDD-Alpha3-007)
# ---------------------------------------------------------------------------

class DMState:
    """
    Cryptographic state for one private bilateral DM tunnel.

    Unlike channel messages (which flow through the group gossip mesh),
    DM packets are routed directly to the target NodeSession's asyncio queue.
    The tunnel seed is derived from the canonical bilateral edge matrices of
    at least two shared groups, proving that both nodes have survived identical
    topological friction across those channels.

    The seed is symmetric: the lower-N node's send-edge matrix hash is always
    used as the canonical input, regardless of which node initiates the DM.
    """
    def __init__(self, peer_id: str, send_edge: EdgeCrypto,
                 recv_edge: EdgeCrypto, channel_crypto: ChannelConfinement,
                 clock_delta: float = 0.0):
        self.peer_id        = peer_id
        self.send_edge      = send_edge
        self.recv_edge      = recv_edge
        self.channel_crypto = channel_crypto
        self.send_lock      = asyncio.Lock()
        self.seen_msg_ids = SeenCache()
        # CR LDD-Alpha6-001: Z-strata spread of the two DM anchor groups.
        # Δ < 0 (lower-Z anchoring higher-Z) → blueshift → H_d rises.
        # Δ > 0 (higher-Z anchoring lower-Z) → redshift → H_d dissipates.
        self.clock_delta: float = clock_delta


# ---------------------------------------------------------------------------
# NodeSession — one per connected browser tab
# ---------------------------------------------------------------------------

class NodeSession:
    """
    Represents one node on the network, bound to one browser WebSocket.

    Each session maintains:
      - One ChannelConfinement per group (symmetric inner-layer key)
      - Two EdgeCrypto objects per peer per group (send + receive directions)
      - Exactly MAX_PEERS_PER_GROUP = 3 edges once fully saturated
      - One DMState per established DM peer (bilateral private tunnel)
    """

    def __init__(self, ws, soa_url: str, genesis: dict,
                 group_buses: Dict[str, GroupBus],
                 sessions: Dict[str, 'NodeSession']):
        self.ws = ws
        self.soa_url = soa_url.rstrip("/")
        self.genesis = genesis
        self._root_seed = genesis.get("seed", "")
        self._group_buses = group_buses
        self._sessions = sessions           # shared live registry: node_id → NodeSession
        self.node_id = f"node_{uuid.uuid4().hex[:6]}"
        self.display_name = self.node_id
        self._groups: Dict[str, GroupState] = {}
        # DM tunnel state
        self._dms: Dict[str, DMState] = {}           # peer_id → DMState
        self._dm_queue: asyncio.Queue = asyncio.Queue()
        self._dm_listener_task: Optional[asyncio.Task] = None
        self._packets_since_beacon: int = 0

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def run(self):
        self._sessions[self.node_id] = self
        self._dm_listener_task = asyncio.create_task(
            self._dm_listener(), name=f"{self.node_id}::dm"
        )
        try:
            await self._register()
            await self._send({"type": "init", "node_id": self.node_id,
                              "display_name": self.display_name, "groups": [],
                              "protocol_version": PROTOCOL_VERSION})
            async for raw in self.ws:
                try:
                    await self._handle_command(json.loads(raw))
                except Exception as e:
                    log.error("[%s] command error: %s", self.node_id, e)
        except ConnectionClosed:
            pass
        except Exception as e:
            log.error("[%s] session error: %s", self.node_id, e)
        finally:
            self._sessions.pop(self.node_id, None)
            await self._cleanup()

    async def _cleanup(self):
        if self._dm_listener_task:
            self._dm_listener_task.cancel()
        for gname in list(self._groups.keys()):
            await self._leave_group(gname)
        log.info("[%s] session ended", self.node_id)

    async def _register(self):
        async with httpx.AsyncClient(headers=exo_boundary.auth_headers()) as client:
            try:
                await client.post(f"{self.soa_url}/nodes/register", json={
                    "node_id": self.node_id,
                    "display_name": self.display_name,
                })
                log.info("[%s] registered", self.node_id)
            except Exception as e:
                log.warning("[%s] SoA registration failed: %s", self.node_id, e)

    # ------------------------------------------------------------------
    # Client command routing
    # ------------------------------------------------------------------

    async def _handle_command(self, cmd: dict):
        t = cmd.get("type")

        if t == "join_group":
            await self._join_group(cmd["group"])
        elif t == "leave_group":
            await self._leave_group(cmd.get("group", ""))
        elif t == "send_message":
            asyncio.create_task(self._send_channel_message(
                cmd["group"], cmd["text"]
            ))
        elif t == "get_groups":
            async with httpx.AsyncClient(headers=exo_boundary.auth_headers()) as c:
                try:
                    resp = await c.get(f"{self.soa_url}/groups")
                    groups = resp.json()
                except Exception:
                    groups = []
            await self._send({"type": "group_list", "groups": groups})
        elif t == "create_group":
            async with httpx.AsyncClient(headers=exo_boundary.auth_headers()) as c:
                try:
                    resp = await c.post(f"{self.soa_url}/groups", json={
                        "name": cmd["group"],
                        "description": cmd.get("description", ""),
                        "physics_engine": cmd.get("physics_engine", "pi_spigot"),
                    })
                    await self._send({"type": "group_created",
                                      "group": resp.json()})
                except Exception as e:
                    await self._send({"type": "error", "text": str(e)})
        elif t == "set_display_name":
            self.display_name = cmd["name"]
            await self._register()
            await self._send({"type": "display_name_set", "name": self.display_name})
        elif t == "get_matrix":
            state = self._groups.get(cmd.get("group", ""))
            if state:
                edges = {
                    f"{self.node_id}→{p}": state.send_edges[p].state_hex()
                    for p in state.send_edges
                }
                await self._send({"type": "matrix_state",
                                  "group": state.group_name,
                                  "edges": edges})
        elif t == "ping":
            await self._send({"type": "pong"})
        # ── DM commands (CR LDD-Alpha3-007) ──────────────────────────
        elif t == "init_dm":
            await self._init_dm(cmd["target_node_id"])
        elif t == "send_dm":
            asyncio.create_task(
                self._send_dm(cmd["target_node_id"], cmd["text"])
            )
        elif t == "get_dm_peers":
            await self._send_dm_peers()

    # ------------------------------------------------------------------
    # Group join / leave
    # ------------------------------------------------------------------

    async def _join_group(self, group_name: str):
        if group_name in self._groups:
            return

        # Ensure the GroupBus exists; fetch physics_engine from SoA on first join
        if group_name not in self._group_buses:
            physics_engine = "pi_spigot"
            history_depth = None
            async with httpx.AsyncClient(headers=exo_boundary.auth_headers()) as _c:
                try:
                    _r = await _c.get(f"{self.soa_url}/groups/{group_name}")
                    if _r.status_code == 200:
                        _g = _r.json()
                        physics_engine = _g.get("physics_engine", "pi_spigot")
                        history_depth = _g.get("history_depth")   # Alpha 9 — chat catch-up cap
                except Exception:
                    pass
            self._group_buses[group_name] = GroupBus(group_name, physics_engine, history_depth)
        bus = self._group_buses[group_name]

        channel_crypto = ChannelConfinement(group_name, self._root_seed, bus.physics_engine)
        receive_queue = bus.join(self.node_id)
        state = GroupState(group_name, channel_crypto, receive_queue, bus.physics_engine)
        self._groups[group_name] = state

        # Stamp this node with its Ontological Arrival Index (CR LDD-Alpha3-005).
        # N is assigned before gate-lookup so the causal counter always increments
        # in strict arrival order, regardless of which tree position N claims.
        # N tracks Time; E (derived below) tracks Space.  The two are orthogonal.
        state.n = bus.assign_n()

        # ------------------------------------------------------------------
        # Ontological Routing — Bifurcation Handshake (LDD-Alpha3-003)
        #
        # Ask the GroupBus for the lowest (shallowest) open gate.
        # If none exists this node is the genesis atom: E = 1.
        # Otherwise: O = C = parent.E, so E = 1 − parent.E − parent.E.
        # The gate is claimed atomically (no await between read and write),
        # so concurrent joins cannot double-claim the same slot.
        # ------------------------------------------------------------------
        gate = bus.get_lowest_open_gate(exclude=self.node_id)
        if gate is None:
            # First atom in this group — Zero One
            state.e_value = 1
            state.depth = 0
            state.slot = "genesis"
            state.parent_id = None
        else:
            parent_id, parent_e, parent_depth = gate
            slot = bus.claim_slot(parent_id)
            if slot is None:
                # Gate was just closed by a concurrent join; become a new genesis
                state.e_value = 1
                state.depth = 0
                state.slot = "genesis"
                state.parent_id = None
            else:
                # Graft onto the parent: internalise O = C = parent.E
                state.e_value = 1 - parent_e - parent_e   # E = 1 − O − C
                state.depth = parent_depth + 1
                state.slot = slot
                state.parent_id = parent_id

                # Wire bilateral edges to parent and register as peer
                self._wire_edge(state, parent_id)
                state.peers.add(parent_id)

                # Notify parent so it can wire its side and announce triadic closure
                await bus.send_to(parent_id, {
                    "type": "peer_joined",
                    "node_id": self.node_id,
                    "group": group_name,
                    "slot": slot,
                    "e_value": state.e_value,
                })

        # Advertise self as an open gate with two empty slots (O and C)
        bus.register_gate(self.node_id, state.e_value, state.depth)

        # NODE_GRAFT — N, E, slot, and bilateral edges are now fully established
        parent_n: int | None = None
        if state.parent_id:
            _parent_sess = self._sessions.get(state.parent_id)
            if _parent_sess:
                _parent_gs = _parent_sess._groups.get(group_name)
                if _parent_gs:
                    parent_n = _parent_gs.n
        ledger.node_graft(
            group=group_name,
            physics_engine=state.physics_engine,
            n=state.n,
            e=state.e_value,
            slot=state.slot,
            parent_n=parent_n,
            matrix_hash=self._edge_summary(state),
        )

        # Deliver history for catch-up
        if bus.history:
            await self._send({"type": "system", "group": group_name,
                               "text": f"Catching up — {len(bus.history)} past message(s)…"})
            for entry in bus.history:
                await self._send({**entry, "is_history": True})
            await self._send({"type": "system", "group": group_name,
                               "text": f"Caught up at epoch {len(bus.history)}."})

        # Start receive listener
        state.listener_task = asyncio.create_task(
            self._group_listener(group_name),
            name=f"{self.node_id}::{group_name}",
        )

        log.info("[%s] joined '%s' N=%d E=%d depth=%d slot=%s peers=%d",
                 self.node_id, group_name, state.n, state.e_value, state.depth,
                 state.slot, len(state.peers))

        await self._send({
            "type": "group_joined",
            "group": group_name,
            "peers": list(state.peers),
            "matrix": self._edge_summary(state),
            "n": state.n,
            "e_value": state.e_value,
            "depth": state.depth,
            "slot": state.slot,
            "physics_engine": state.physics_engine,
        })

        await self._send({
            "type": "telemetry_update",
            "group": group_name,
            "local_N_index": state.n,
            "local_E_address": state.e_value,
            "active_physics_engine": state.physics_engine,
            "current_matrix_hash": self._edge_summary(state),
            "last_topological_drag": None,
        })

        # Push causal footprint to SoA beacon (non-blocking)
        asyncio.create_task(self._push_causal_signature())

    async def _leave_group(self, group_name: str):
        state = self._groups.pop(group_name, None)
        if not state:
            return
        # NODE_PRUNE — emit before any further state is torn down
        if state.n:
            ledger.node_prune(group=group_name, n=state.n)
        bus = self._group_buses.get(group_name)
        if bus:
            bus.release_gate(self.node_id)   # Close this node's open gate
            bus.leave(self.node_id)
            for peer_id in state.peers:
                await bus.send_to(peer_id, {
                    "type": "peer_left",
                    "node_id": self.node_id,
                    "group": group_name,
                })
        if state.listener_task:
            state.listener_task.cancel()

    def _wire_edge(self, state: GroupState, peer_id: str):
        """Create send + receive EdgeCrypto for a new peer connection."""
        if peer_id not in state.send_edges:
            state.send_edges[peer_id] = EdgeCrypto(
                self.node_id, peer_id, state.group_name, self._root_seed,
                physics_engine=state.physics_engine,
            )
            state.recv_edges[peer_id] = EdgeCrypto(
                peer_id, self.node_id, state.group_name, self._root_seed,
                physics_engine=state.physics_engine,
            )
            state.send_locks[peer_id] = asyncio.Lock()

    # ------------------------------------------------------------------
    # Group receive listener
    # ------------------------------------------------------------------

    async def _group_listener(self, group_name: str):
        state = self._groups.get(group_name)
        if not state:
            return
        while group_name in self._groups:
            try:
                msg = await asyncio.wait_for(state.receive_queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue

            try:
                t = msg.get("type")

                if t == "peer_joined":
                    peer_id = msg["node_id"]
                    slot = msg.get("slot", "O")
                    child_e = msg.get("e_value", 0)
                    # Gate system guarantees at most two children; no length check needed.
                    if peer_id not in state.peers:
                        self._wire_edge(state, peer_id)
                        state.peers.add(peer_id)
                        await self._send({
                            "type": "system",
                            "group": group_name,
                            "text": (f"{peer_id} grafted via {slot}-pathway "
                                     f"(E={child_e})"),
                            "peers": list(state.peers),
                        })
                        await self._send({
                            "type": "telemetry_update",
                            "group": group_name,
                            "local_N_index": state.n,
                            "local_E_address": state.e_value,
                            "active_physics_engine": state.physics_engine,
                            "current_matrix_hash": self._edge_summary(state),
                            "last_topological_drag": None,
                        })

                elif t == "peer_left":
                    peer_id = msg["node_id"]
                    state.peers.discard(peer_id)
                    await self._send({"type": "system", "group": group_name,
                                      "text": f"{peer_id} left the channel",
                                      "peers": list(state.peers)})
                    await self._send({
                        "type": "telemetry_update",
                        "group": group_name,
                        "local_N_index": state.n,
                        "local_E_address": state.e_value,
                        "active_physics_engine": state.physics_engine,
                        "current_matrix_hash": self._edge_summary(state),
                        "last_topological_drag": None,
                    })

                elif t == "edge_packet":
                    await self._process_edge_packet(group_name, msg)

            except Exception as exc:
                log.error("[%s] group_listener error in '%s' (msg type=%s): %s",
                          self.node_id, group_name, msg.get("type"), exc)

    async def _process_edge_packet(self, group_name: str, msg: dict):
        state = self._groups.get(group_name)
        if not state:
            return

        sender_id = msg["from"]
        packet = msg["packet"]

        # Ensure we have edge crypto for this peer
        if sender_id not in state.recv_edges:
            self._wire_edge(state, sender_id)
            state.peers.add(sender_id)

        recv_edge = state.recv_edges[sender_id]
        # Capture pre-ratchet hash for the CHRONOVERTICAL_TICK ledger event
        _prev_matrix = recv_edge.state_hex()
        success, channel_ciphertext = await recv_edge.process_packet(packet)

        if not success:
            log.warning("[%s] edge packet from %s failed verification in '%s'",
                        self.node_id, sender_id, group_name)
            return

        # CHRONOVERTICAL_TICK — matrix has ratcheted; packet physics proved
        ledger.chronovertical_tick(
            group=group_name,
            n=state.n,
            drag=recv_edge.last_drag,
            prev_hash=_prev_matrix,
            new_hash=recv_edge.state_hex(),
            hd_coefficient=recv_edge.holographic_density,
            clock_delta=recv_edge.last_delta,
        )

        # Decrypt channel payload
        payload = state.channel_crypto.decrypt(channel_ciphertext)
        if payload is None:
            log.warning("[%s] channel decrypt failed for msg from %s",
                        self.node_id, sender_id)
            return

        msg_id = payload.get("msg_id", "")

        # Gossip deduplication
        if msg_id in state.seen_msg_ids:
            return
        state.seen_msg_ids.add(msg_id)

        # Telemetry tick first — primes the 400ms ratchet animation before message reveal
        await self._send({
            "type": "telemetry_tick",
            "group": group_name,
            "drag": recv_edge.last_drag,
            "matrix_hash": recv_edge.state_hex(),
            "engine": state.physics_engine,
            "direction": "recv",
            "peer": sender_id,
            "local_N_index": state.n,
            "local_E_address": state.e_value,
            "hd": round(recv_edge.holographic_density, 4),
            "delta": round(recv_edge.last_delta, 4),
        })

        # Deliver message to UI (frontend delays render by 400ms after telemetry_tick)
        await self._send({
            "type": "message",
            "group": group_name,
            "sender": payload.get("display_name", payload.get("sender")),
            "node_id": payload.get("sender"),
            "sender_n": payload.get("n", 0),
            "text": payload.get("text", ""),
            "timestamp": payload.get("timestamp"),
            "matrix": recv_edge.state_hex(),
        })

        # Gossip — forward to all other peers
        await self._gossip(group_name, channel_ciphertext, msg_id, exclude=sender_id)

    # ------------------------------------------------------------------
    # Send a channel message
    # ------------------------------------------------------------------

    async def _send_channel_message(self, group_name: str, text: str):
        state = self._groups.get(group_name)
        if not state:
            return

        msg_id = hashlib.sha256(
            f"{self.node_id}{datetime.now(timezone.utc).isoformat()}{text}".encode()
        ).hexdigest()[:16]

        if msg_id in state.seen_msg_ids:
            return
        state.seen_msg_ids.add(msg_id)

        payload = {
            "msg_id": msg_id,
            "sender": self.node_id,
            "display_name": self.display_name,
            "text": text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "n": state.n,   # Ontological Arrival Index — surfaced as sender signature
        }

        channel_ciphertext = state.channel_crypto.encrypt(payload)

        # Record to GroupBus history for late joiners
        bus = self._group_buses.get(group_name)
        if bus:
            bus.record({
                "type": "message",
                "group": group_name,
                "sender": self.display_name,
                "node_id": self.node_id,
                "text": text,
                "timestamp": payload["timestamp"],
                "matrix": "",
            })

        # Show in own UI immediately
        await self._send({
            "type": "message",
            "group": group_name,
            "sender": "You",
            "node_id": self.node_id,
            "sender_n": state.n,
            "text": text,
            "timestamp": payload["timestamp"],
            "matrix": self._edge_summary(state),
        })

        # Send to all peers via their directed edge
        await self._gossip(group_name, channel_ciphertext, msg_id, exclude=None)

    async def _gossip(self, group_name: str, channel_ciphertext: str,
                      msg_id: str, exclude: str | None):
        """Forward a channel ciphertext to all peers except the excluded one."""
        state = self._groups.get(group_name)
        bus = self._group_buses.get(group_name)
        if not state or not bus:
            return

        for peer_id in list(state.peers):
            if peer_id == exclude:
                continue
            await self._send_to_peer(state, bus, peer_id,
                                     channel_ciphertext, msg_id)

    async def _send_to_peer(self, state: GroupState, bus: GroupBus,
                            peer_id: str, channel_ciphertext: str, msg_id: str):
        """Wrap channel_ciphertext in a bilateral edge packet and deliver."""
        if peer_id not in state.send_edges:
            return

        send_edge = state.send_edges[peer_id]
        async with state.send_locks[peer_id]:
            # Capture pre-ratchet hash atomically inside the send lock
            _prev_matrix = send_edge.state_hex()
            packet = await send_edge.create_packet(channel_ciphertext, msg_id)
            await bus.send_to(peer_id, {
                "type": "edge_packet",
                "from": self.node_id,
                "packet": packet,
            })

        # CHRONOVERTICAL_TICK — matrix has ratcheted on the send side
        ledger.chronovertical_tick(
            group=state.group_name,
            n=state.n,
            drag=send_edge.last_drag,
            prev_hash=_prev_matrix,
            new_hash=send_edge.state_hex(),
            hd_coefficient=send_edge.holographic_density,
            clock_delta=send_edge.last_delta,
        )

        # Telemetry tick — expose live drag and matrix state to the UI
        await self._send({
            "type": "telemetry_tick",
            "group": state.group_name,
            "drag": send_edge.last_drag,
            "matrix_hash": send_edge.state_hex(),
            "engine": state.physics_engine,
            "direction": "send",
            "peer": peer_id,
            "local_N_index": state.n,
            "local_E_address": state.e_value,
            "hd": round(send_edge.holographic_density, 4),
            "delta": round(send_edge.last_delta, 4),
        })

        # Periodically refresh the causal beacon (every 5 sent packets)
        self._packets_since_beacon += 1
        if self._packets_since_beacon >= 5:
            self._packets_since_beacon = 0
            asyncio.create_task(self._push_causal_signature())

    # ------------------------------------------------------------------
    # DM tunnels (CR LDD-Alpha3-007)
    # ------------------------------------------------------------------

    def _derive_dm_seed(self, peer_id: str) -> Optional[tuple]:
        """
        Derive the shared DM seed from the canonical bilateral edge matrices
        of the two shallowest shared groups where both nodes hold direct edges.

        Both sides independently arrive at the same seed because the canonical
        edge (lower-N sender) is ratcheted identically on both sides:
          lower-N node uses send_edges[peer].matrix.get_hash()
          higher-N node uses recv_edges[peer].matrix.get_hash()
          These are the same EdgeCrypto instance state ✓

        Returns (dm_seed, n_self, n_peer, g1, g2) or None if requirements
        are not met (< 2 shared groups with direct bilateral edges to peer).
        """
        peer = self._sessions.get(peer_id)
        if not peer:
            return None

        # Only groups where both nodes have direct bilateral edges to each other
        shared = sorted(
            gname for gname, state in self._groups.items()
            if gname in peer._groups
            and peer_id in state.send_edges
            and peer_id in state.recv_edges
        )
        if len(shared) < 2:
            return None

        g1, g2 = shared[0], shared[1]
        state1, state2 = self._groups[g1], self._groups[g2]
        n_self = state1.n
        n_peer = peer._groups[g1].n
        n_lo, n_hi = min(n_self, n_peer), max(n_self, n_peer)

        # Canonical rule: always hash the edge where the lower-N node is sender
        if n_self < n_peer:
            hash_g1 = state1.send_edges[peer_id].matrix.get_hash()
            hash_g2 = state2.send_edges[peer_id].matrix.get_hash()
        else:
            hash_g1 = state1.recv_edges[peer_id].matrix.get_hash()
            hash_g2 = state2.recv_edges[peer_id].matrix.get_hash()

        dm_seed = hashlib.sha256(
            f"{hash_g1}::{hash_g2}::{n_lo}::{n_hi}".encode()
        ).hexdigest()

        return dm_seed, n_self, n_peer, g1, g2

    def _build_dm_state(self, peer_id: str, dm_seed: str,
                        clock_delta: float) -> DMState:
        """
        Construct a DMState and apply Spanning-Tree Polarization (CR LDD-Alpha6-001)
        to the DM tunnel's OWN two directed edges.

        Why only the DM edges:
          orient_toward() permanently mutates the 4×21 firmware.  A directed
          edge stays usable only while both copies (sender's send_edge and
          receiver's recv_edge) hold identical firmware.  The previous
          implementation oriented every *group* edge of the two anchor groups
          on the initiator's side alone, which desynchronised those edges from
          all other peers (the receivers never applied the same mutation),
          silently breaking subsequent group-message verification.  The DM
          tunnel's own edges are freshly minted here, so polarizing them is the
          only place orientation can be applied without corrupting shared state.

        Why it stays symmetric across both endpoints:
          The orientation target is derived from dm_seed — the one value both
          ends independently agree on — and is applied at genesis (before any
          ratchet).  Both endpoints therefore compute the identical orient_bytes
          (same peer_hash, same genesis firmware hash) and the two copies of
          each directed edge remain in lockstep.  This helper is the single
          construction path for both the eager (_init_dm) and lazy
          (_dm_listener) sides, guaranteeing they orient identically.
        """
        dm = DMState(
            peer_id=peer_id,
            send_edge=EdgeCrypto(self.node_id, peer_id, "dm", dm_seed),
            recv_edge=EdgeCrypto(peer_id, self.node_id, "dm", dm_seed),
            channel_crypto=ChannelConfinement("dm", dm_seed),
            clock_delta=clock_delta,
        )
        # Symmetric polarization target: dm_seed is shared by both endpoints,
        # so both derive the same peer_hash and apply the same orientation.
        dm_peer_hash = int(hashlib.sha256(dm_seed.encode()).hexdigest()[:16], 16)
        dm.send_edge.orient_toward(dm_peer_hash)
        dm.recv_edge.orient_toward(dm_peer_hash)
        return dm

    async def _init_dm(self, peer_id: str):
        """Establish a DM tunnel to peer_id (idempotent)."""
        if peer_id in self._dms:
            await self._send({"type": "dm_ready", "peer_id": peer_id,
                              "anchored_in": []})
            return

        result = self._derive_dm_seed(peer_id)
        if not result:
            await self._send({
                "type": "error",
                "text": (f"Cannot DM {peer_id}: requires direct bilateral edges "
                         f"in at least 2 shared groups."),
            })
            return

        dm_seed, n_self, n_peer, g1, g2 = result

        # CR LDD-Alpha6-001: clock delta from the Z-strata spread of the two
        # anchor groups.  Canonical alphabetical ordering ensures both ends of
        # the tunnel compute the same Δ independently.
        state1 = self._groups[g1]
        state2 = self._groups[g2]
        z1 = Z_STRATUM.get(state1.physics_engine, 100)
        z2 = Z_STRATUM.get(state2.physics_engine, 100)
        clock_delta = (z1 - z2) / 20.0   # 100 Z units → 5 delta units

        # CR LDD-Alpha6-001: build the tunnel and apply spanning-tree
        # polarization to its own edges (symmetric across both endpoints).
        # Group/anchor edges are intentionally left untouched — orienting them
        # one-sidedly would desync them from every other peer.
        self._dms[peer_id] = self._build_dm_state(peer_id, dm_seed, clock_delta)

        log.info(
            "[%s] DM tunnel → %s (anchored in %s/%s; N_self=%d N_peer=%d Δ=%.1f)",
            self.node_id, peer_id, g1, g2, n_self, n_peer, clock_delta,
        )

        # PHASE_LOCK_ESTABLISHED — bilateral DM tunnel derived from shared matrix history
        ledger.phase_lock_established(
            n_self=n_self,
            n_peer=n_peer,
            shared_groups=[g1, g2],
        )

        await self._send({
            "type": "dm_ready",
            "peer_id": peer_id,
            "anchored_in": [g1, g2],
            "n_self": n_self,
            "n_peer": n_peer,
            "clock_delta": clock_delta,
        })

    async def _send_dm(self, peer_id: str, text: str):
        """Encrypt and deliver a DM to peer_id."""
        if peer_id not in self._dms:
            await self._init_dm(peer_id)
            if peer_id not in self._dms:
                return

        dm = self._dms[peer_id]
        msg_id = hashlib.sha256(
            f"{self.node_id}{datetime.now(timezone.utc).isoformat()}{text}".encode()
        ).hexdigest()[:16]

        if msg_id in dm.seen_msg_ids:
            return
        dm.seen_msg_ids.add(msg_id)

        payload = {
            "msg_id": msg_id,
            "sender": self.node_id,
            "display_name": self.display_name,
            "text": text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        channel_ciphertext = dm.channel_crypto.encrypt(payload)

        # Show immediately in sender's UI
        await self._send({
            "type": "dm_message",
            "peer_id": peer_id,
            "sender": "You",
            "text": text,
            "timestamp": payload["timestamp"],
        })

        # Route directly to the target session's DM queue
        target = self._sessions.get(peer_id)
        if not target:
            log.warning("[%s] DM target %s not found in sessions",
                        self.node_id, peer_id)
            return

        async with dm.send_lock:
            # CR LDD-Alpha6-001: pass clock_delta so Phase D blueshift is applied
            packet = await dm.send_edge.create_packet(
                channel_ciphertext, msg_id, delta=dm.clock_delta
            )

        # CR LDD-Alpha6-001: surface the DM tunnel's live holographic density so
        # the UI can watch H_d climb toward saturation before any rupture.
        await self._send({
            "type": "dm_telemetry",
            "peer_id": peer_id,
            "direction": "send",
            "drag": dm.send_edge.last_drag,
            "matrix_hash": dm.send_edge.state_hex(),
            "hd": round(dm.send_edge.holographic_density, 4),
            "delta": round(dm.clock_delta, 4),
        })

        # CR LDD-Alpha6-001: check for Event Horizon Rupture after ratchet
        if dm.send_edge.holographic_density >= H_D_SATURATION:
            await self._handle_horizon_rupture(peer_id, dm)
            return   # tunnel terminated — do not deliver the rupture-triggering packet

        await target._dm_queue.put({
            "type": "dm_packet",
            "from": self.node_id,
            "packet": packet,
        })

    async def _dm_listener(self):
        """Receive and process incoming DM packets."""
        while True:
            try:
                msg = await asyncio.wait_for(self._dm_queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break

            sender_id = msg.get("from")
            packet    = msg.get("packet")
            if not sender_id or not packet:
                continue

            # Lazily set up the recv side of the DM if not yet initialised
            if sender_id not in self._dms:
                result = self._derive_dm_seed(sender_id)
                if not result:
                    log.warning("[%s] DM from %s — no shared bilateral history",
                                self.node_id, sender_id)
                    continue
                dm_seed, _, _, g1_lazy, g2_lazy = result
                # CR LDD-Alpha6-001: compute clock_delta from anchor group engines
                gs1_lazy = self._groups.get(g1_lazy)
                gs2_lazy = self._groups.get(g2_lazy)
                z1_lazy = Z_STRATUM.get(
                    gs1_lazy.physics_engine if gs1_lazy else "pi_spigot", 100
                )
                z2_lazy = Z_STRATUM.get(
                    gs2_lazy.physics_engine if gs2_lazy else "pi_spigot", 100
                )
                # Same construction + symmetric polarization as the eager
                # _init_dm side, so this receiver's DM edges orient identically.
                self._dms[sender_id] = self._build_dm_state(
                    sender_id, dm_seed, (z1_lazy - z2_lazy) / 20.0
                )

            dm = self._dms[sender_id]
            # CR LDD-Alpha6-001: pass clock_delta so blueshift Phase D is applied
            success, channel_ciphertext = await dm.recv_edge.process_packet(
                packet, delta=dm.clock_delta
            )
            if not success:
                log.warning("[%s] DM packet from %s failed verification — "
                            "matrix state mismatch", self.node_id, sender_id)
                continue

            # CR LDD-Alpha6-001: surface the DM tunnel's live holographic density.
            await self._send({
                "type": "dm_telemetry",
                "peer_id": sender_id,
                "direction": "recv",
                "drag": dm.recv_edge.last_drag,
                "matrix_hash": dm.recv_edge.state_hex(),
                "hd": round(dm.recv_edge.holographic_density, 4),
                "delta": round(dm.clock_delta, 4),
            })

            # CR LDD-Alpha6-001: check for Event Horizon Rupture after ratchet
            if dm.recv_edge.holographic_density >= H_D_SATURATION:
                await self._handle_horizon_rupture(sender_id, dm)
                continue   # tunnel terminated; do not deliver the ruptured message

            payload = dm.channel_crypto.decrypt(channel_ciphertext)
            if payload is None:
                continue

            msg_id = payload.get("msg_id", "")
            if msg_id in dm.seen_msg_ids:
                continue
            dm.seen_msg_ids.add(msg_id)

            await self._send({
                "type": "dm_message",
                "peer_id": sender_id,
                "sender": payload.get("display_name", sender_id),
                "text": payload.get("text", ""),
                "timestamp": payload.get("timestamp"),
            })

    async def _handle_horizon_rupture(self, peer_id: str, dm: "DMState") -> None:
        """
        CR LDD-Alpha6-001 — Event Horizon Rupture handler.

        Called when H_d ≥ H_D_SATURATION on a DM edge.  Executes an atomic
        three-step rupture sequence:
          1. Emit HORIZON_RUPTURE to the causal ledger (algorithmic exhaust record).
          2. Notify the local UI with a horizon_rupture WebSocket event.
          3. Remove the DM tunnel from _dms (phase-lock broken).
        """
        hd = max(dm.send_edge.holographic_density, dm.recv_edge.holographic_density)
        sheared = dm.recv_edge.envelope.membrane_hash()

        # Resolve local N and peer N for the ledger event
        n_self = next((gs.n for gs in self._groups.values()), 0)
        n_peer = 0
        peer_session = self._sessions.get(peer_id)
        if peer_session:
            n_peer = next((gs.n for gs in peer_session._groups.values()), 0)

        # Anchor group: first shared group that has a direct edge to the peer
        anchor_group = "dm"
        for gname, gs in self._groups.items():
            if peer_id in gs.send_edges:
                anchor_group = gname
                break

        ledger.horizon_rupture(
            group=anchor_group,
            n=n_self,
            peer_n=n_peer,
            hd_coefficient=hd,
            sheared_membrane_hash=sheared,
        )

        await self._send({
            "type": "horizon_rupture",
            "peer_id": peer_id,
            "hd_coefficient": round(hd, 4),
            "cause": "ALGORITHMIC_EXHAUST",
        })

        self._dms.pop(peer_id, None)
        log.warning(
            "[%s] HORIZON RUPTURE — DM tunnel to %s terminated  H_d=%.3f",
            self.node_id, peer_id, hd,
        )

    async def _send_dm_peers(self):
        """Report which live peers are eligible for DM (2+ shared groups, direct edges)."""
        eligible = []
        for pid, session in list(self._sessions.items()):
            if pid == self.node_id:
                continue
            result = self._derive_dm_seed(pid)
            if result:
                _, n_self, n_peer, g1, g2 = result
                eligible.append({
                    "peer_id": pid,
                    "anchored_in": [g1, g2],
                    "n_self":  n_self,
                    "n_peer":  n_peer,
                })
        await self._send({"type": "dm_peers", "peers": eligible})

    async def _push_causal_signature(self):
        """Push current causal footprint to the SoA Ontological Beacon."""
        signature = {
            "display_name": self.display_name,
            "groups": {
                gname: {
                    "physics_engine": state.physics_engine,
                    "n":            state.n,
                    "e_value":      state.e_value,
                    "depth":        state.depth,
                    "matrix_digest": self._edge_summary(state),
                }
                for gname, state in self._groups.items()
            },
        }
        async with httpx.AsyncClient(headers=exo_boundary.auth_headers()) as c:
            try:
                await c.post(
                    f"{self.soa_url}/nodes/{self.node_id}/causal_signature",
                    json=signature,
                    timeout=3.0,
                )
            except Exception:
                pass

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _edge_summary(self, state: GroupState) -> str:
        """Returns a compact hex summary of all send-edge matrix states."""
        if not state.send_edges:
            return "genesis"
        combined = "".join(e.state_hex() for e in state.send_edges.values())
        return hashlib.sha256(combined.encode()).hexdigest()[:16]

    async def _send(self, msg: dict):
        try:
            await self.ws.send(json.dumps(msg))
        except ConnectionClosed:
            pass


# ---------------------------------------------------------------------------
# Gateway
# ---------------------------------------------------------------------------

class Gateway:
    """
    Accepts browser WebSocket connections and spawns a NodeSession per tab.
    Maintains one GroupBus per active channel and a shared live sessions
    registry for DM routing and causal signature lookups.
    """

    def __init__(self, config: dict):
        self.soa_url = config.get("soa_url", "http://localhost:8000")
        self.port = config.get("gateway_port", 8765)
        self._genesis: dict = {}
        self._group_buses: Dict[str, GroupBus] = {}
        self._sessions: Dict[str, NodeSession] = {}   # live node_id → NodeSession

    async def start(self):
        # [EXO] fetch the genesis seed across the boundary, presenting the
        # bearer credential when the boundary is armed (no-op header in dev).
        log.info("Fetching genesis from %s…", self.soa_url)
        async with httpx.AsyncClient(headers=exo_boundary.auth_headers()) as client:
            resp = await client.get(f"{self.soa_url}/genesis")
            resp.raise_for_status()
            self._genesis = resp.json()
        log.info("Genesis: seed=%s", self._genesis["seed"])

        # [EXO] transport boundary — wss:// when TLS is configured (OOI_TLS_CERT
        # / OOI_TLS_KEY), else plaintext ws:// for localhost dev only.  The
        # [ENDO] node-to-node physics is byte-identical on either transport.
        ssl_ctx = exo_boundary.server_ssl_context()
        proto = "wss" if ssl_ctx else "ws"
        log.info("%s", exo_boundary.status_line())
        log.info("Gateway ready on %s://localhost:%d", proto, self.port)

        async with websockets.serve(self._on_connect, "localhost", self.port,
                                    ssl=ssl_ctx):
            await asyncio.Future()

    async def _on_connect(self, ws):
        session = NodeSession(ws, self.soa_url, self._genesis,
                              self._group_buses, self._sessions)
        log.info("Client connected → %s", session.node_id)
        await session.run()
