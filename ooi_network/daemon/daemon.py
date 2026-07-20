"""
OOI Node Daemon
================
Headless background process that:

  1. Fetches the genesis seed from the SoA on boot.
  2. Registers itself with the SoA.
  3. Connects to the SoA WebSocket relay for each group it joins.
  4. Processes incoming sequenced packets via GroupCrypto.
  5. Exposes a local WebSocket API (default port 8766) for the web UI client.

Group isolation:
  Each named group runs an entirely separate GroupCrypto instance (its own
  DomainWall, matrix, and SoA WebSocket connection).  A single daemon can
  participate in multiple groups simultaneously.  A client can join or create
  groups at runtime via the UI WebSocket API.

Send-lock protocol:
  Because the DH shared secret depends on the sender's current matrix state,
  and all nodes must ratchet in the same sequence order, each group enforces
  a per-group send lock:
    - The sender creates the packet (no ratchet yet).
    - Sends to SoA.
    - Waits for the SoA echo (the sequenced_packet it just caused).
    - Only then does it release the lock and allow the next send.
  This prevents simultaneous sends from diverging matrix states.
"""

import asyncio
import json
import uuid
import sys
import logging
from datetime import datetime, timezone
from typing import Dict, Set

import httpx
import websockets
from websockets.exceptions import ConnectionClosed

from .crypto_core import GroupCrypto, calculate_pi_hex_digit

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("daemon")


# ---------------------------------------------------------------------------
# Per-group state
# ---------------------------------------------------------------------------

class GroupState:
    def __init__(self, group_name: str, crypto: GroupCrypto):
        self.group_name = group_name
        self.crypto = crypto
        self.soa_ws = None               # WebSocket to SoA relay
        self.send_lock = asyncio.Lock()  # one packet in flight at a time
        self.own_echo = asyncio.Event()  # set when our own packet echoes back
        self.peers: Set[str] = set()
        self.listener_task = None


# ---------------------------------------------------------------------------
# Daemon
# ---------------------------------------------------------------------------

class OOIDaemon:

    def __init__(self, config: dict):
        self.node_id = config.get("node_id", f"node_{uuid.uuid4().hex[:6]}")
        self.display_name = config.get("display_name", self.node_id)
        self.soa_url = config.get("soa_url", "http://localhost:8000").rstrip("/")
        self.client_port = config.get("client_port", 8766)

        self._genesis: dict = {}
        self._groups: Dict[str, GroupState] = {}
        self._ui_clients: Set[websockets.WebSocketServerProtocol] = set()

    # ------------------------------------------------------------------
    # Boot
    # ------------------------------------------------------------------

    async def start(self):
        log.info("Daemon starting — node_id=%s", self.node_id)

        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{self.soa_url}/genesis")
            resp.raise_for_status()
            self._genesis = resp.json()
            log.info("Genesis fetched: seed=%s", self._genesis["seed"])

            await client.post(f"{self.soa_url}/nodes/register", json={
                "node_id": self.node_id,
                "display_name": self.display_name,
                "host": "localhost",
                "port": self.client_port,
                "groups": [],
            })
            log.info("Registered with SoA as %s", self.node_id)

        # Start the UI WebSocket server
        log.info("UI WebSocket listening on ws://localhost:%d", self.client_port)
        server = await websockets.serve(
            self._handle_ui_client,
            "localhost",
            self.client_port,
        )

        log.info("Daemon ready.  Open client/index.html in your browser.")
        await server.wait_closed()

    # ------------------------------------------------------------------
    # Group management
    # ------------------------------------------------------------------

    async def join_group(self, group_name: str) -> bool:
        if group_name in self._groups:
            return True  # already joined

        root_seed = self._genesis.get("seed", "")
        group_seed = f"{root_seed}::{group_name}"
        crypto = GroupCrypto(self.node_id, group_name, group_seed)
        state = GroupState(group_name, crypto)
        self._groups[group_name] = state

        state.listener_task = asyncio.create_task(
            self._soa_listener(group_name),
            name=f"listener:{group_name}",
        )
        log.info("Joined group '%s'", group_name)
        return True

    async def leave_group(self, group_name: str):
        state = self._groups.pop(group_name, None)
        if state:
            if state.listener_task:
                state.listener_task.cancel()
            if state.soa_ws:
                await state.soa_ws.close()

    # ------------------------------------------------------------------
    # SoA WebSocket listener (one per group)
    # ------------------------------------------------------------------

    async def _soa_listener(self, group_name: str):
        soa_ws_url = (
            self.soa_url
            .replace("http://", "ws://")
            .replace("https://", "wss://")
        )
        uri = f"{soa_ws_url}/ws/{group_name}/{self.node_id}"

        while True:
            try:
                async with websockets.connect(uri) as ws:
                    state = self._groups[group_name]
                    state.soa_ws = ws
                    log.info("Connected to SoA relay for group '%s'", group_name)

                    async for raw in ws:
                        await self._handle_soa_message(group_name, raw)

            except ConnectionClosed:
                log.warning("SoA relay closed for group '%s', reconnecting…", group_name)
            except Exception as e:
                log.error("SoA listener error for '%s': %s", group_name, e)

            await asyncio.sleep(2)  # reconnect delay

    async def _handle_soa_message(self, group_name: str, raw: str):
        msg = json.loads(raw)
        state = self._groups.get(group_name)
        if not state:
            return

        t = msg.get("type")

        if t == "welcome":
            state.peers = set(msg.get("peers", []))
            await self._to_ui({
                "type": "group_joined",
                "group": group_name,
                "peers": list(state.peers),
                "matrix": state.crypto.matrix.state_hex(),
            })

        elif t == "peer_joined":
            peer = msg["node_id"]
            state.peers.add(peer)
            await self._to_ui({
                "type": "system",
                "group": group_name,
                "text": f"{peer} joined the group",
                "timestamp": msg.get("timestamp"),
                "peers": list(state.peers),
            })

        elif t == "peer_left":
            peer = msg["node_id"]
            state.peers.discard(peer)
            await self._to_ui({
                "type": "system",
                "group": group_name,
                "text": f"{peer} left the group",
                "timestamp": msg.get("timestamp"),
                "peers": list(state.peers),
            })

        elif t == "sequenced_packet":
            await self._process_sequenced_packet(group_name, msg)

        elif t == "pong":
            pass

    async def _process_sequenced_packet(self, group_name: str, msg: dict):
        state = self._groups.get(group_name)
        if not state:
            return

        packet = msg["packet"]
        seq = msg["seq"]

        is_own, payload = state.crypto.process_packet(packet)

        # If this was our own packet echoed back, release the send lock
        if is_own:
            state.own_echo.set()
            log.debug("[%s] Own packet seq=%d echoed, matrix=%s",
                      group_name, seq, state.crypto.matrix.state_hex())
            return

        if payload is None:
            log.warning("[%s] Packet seq=%d failed decryption/verification", group_name, seq)
            return

        action = packet.get("action", "")
        sender = packet.get("sender", "unknown")
        log.debug("[%s] seq=%d action=%s from=%s", group_name, seq, action, sender)

        if action == "CHAT_MESSAGE":
            await self._to_ui({
                "type": "message",
                "group": group_name,
                "sender": payload.get("display_name", sender),
                "node_id": sender,
                "text": payload.get("text", ""),
                "timestamp": payload.get("timestamp"),
                "matrix": state.crypto.matrix.state_hex(),
            })

    # ------------------------------------------------------------------
    # Send a chat message
    # ------------------------------------------------------------------

    async def send_message(self, group_name: str, text: str):
        state = self._groups.get(group_name)
        if not state or not state.soa_ws:
            log.warning("Not connected to group '%s'", group_name)
            return

        async with state.send_lock:
            state.own_echo.clear()

            payload = {
                "text": text,
                "display_name": self.display_name,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            packet = state.crypto.create_packet("CHAT_MESSAGE", payload)

            await state.soa_ws.send(json.dumps({
                "type": "packet",
                "packet": packet,
            }))

            # Wait for our own echo to come back so the matrix advances
            # before we allow the next send.
            try:
                await asyncio.wait_for(state.own_echo.wait(), timeout=10.0)
            except asyncio.TimeoutError:
                log.error("Echo timeout for group '%s' — possible SoA disconnect", group_name)

    # ------------------------------------------------------------------
    # UI WebSocket handler
    # ------------------------------------------------------------------

    async def _handle_ui_client(self, ws: websockets.WebSocketServerProtocol):
        self._ui_clients.add(ws)
        log.info("UI client connected (%d total)", len(self._ui_clients))

        # Send current state to new client
        await ws.send(json.dumps({
            "type": "init",
            "node_id": self.node_id,
            "display_name": self.display_name,
            "groups": [
                {
                    "name": g,
                    "peers": list(s.peers),
                    "matrix": s.crypto.matrix.state_hex(),
                }
                for g, s in self._groups.items()
            ],
        }))

        try:
            async for raw in ws:
                await self._handle_ui_command(ws, json.loads(raw))
        except ConnectionClosed:
            pass
        finally:
            self._ui_clients.discard(ws)
            log.info("UI client disconnected (%d remaining)", len(self._ui_clients))

    async def _handle_ui_command(self, ws, cmd: dict):
        t = cmd.get("type")

        if t == "join_group":
            group = cmd["group"]
            await self.join_group(group)

        elif t == "leave_group":
            await self.leave_group(cmd["group"])

        elif t == "send_message":
            asyncio.create_task(
                self.send_message(cmd["group"], cmd["text"])
            )

        elif t == "get_groups":
            async with httpx.AsyncClient() as client:
                try:
                    resp = await client.get(f"{self.soa_url}/groups")
                    groups = resp.json()
                except Exception:
                    groups = []
            await ws.send(json.dumps({"type": "group_list", "groups": groups}))

        elif t == "create_group":
            async with httpx.AsyncClient() as client:
                try:
                    resp = await client.post(
                        f"{self.soa_url}/groups",
                        json={"name": cmd["group"], "description": cmd.get("description", "")},
                    )
                    group_info = resp.json()
                    await ws.send(json.dumps({"type": "group_created", "group": group_info}))
                except Exception as e:
                    await ws.send(json.dumps({"type": "error", "text": str(e)}))

        elif t == "set_display_name":
            self.display_name = cmd["name"]
            await ws.send(json.dumps({"type": "display_name_set", "name": self.display_name}))

        elif t == "get_matrix":
            group = cmd.get("group")
            state = self._groups.get(group)
            if state:
                await ws.send(json.dumps({
                    "type": "matrix_state",
                    "group": group,
                    "hash": state.crypto.matrix.state_hex(),
                    "packets_processed": state.crypto.packets_processed,
                }))

        elif t == "ping":
            await ws.send(json.dumps({"type": "pong"}))

    async def _to_ui(self, message: dict):
        if not self._ui_clients:
            return
        payload = json.dumps(message)
        dead = set()
        for ws in self._ui_clients:
            try:
                await ws.send(payload)
            except ConnectionClosed:
                dead.add(ws)
        self._ui_clients -= dead


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

async def main(config: dict):
    daemon = OOIDaemon(config)
    await daemon.start()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="OOI Node Daemon")
    parser.add_argument("--node-id", default=None)
    parser.add_argument("--display-name", default=None)
    parser.add_argument("--soa-url", default="http://localhost:8000")
    parser.add_argument("--client-port", type=int, default=8766)
    args = parser.parse_args()

    cfg = {
        "node_id": args.node_id or f"node_{uuid.uuid4().hex[:6]}",
        "display_name": args.display_name or args.node_id,
        "soa_url": args.soa_url,
        "client_port": args.client_port,
    }

    asyncio.run(main(cfg))
