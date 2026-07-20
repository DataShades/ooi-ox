"""
Swarm Injection — the "bot-farm" capability (CR LDD-Alpha7-005)
===============================================================
Distils the reusable agent core of `swarm_simulator.py` (the headless test
harness) into an active **localized intent-projection** engine: given a host
channel, an author, and an emoji, it spawns a short-lived swarm of *echo* nodes
that join the channel, inject themed pleasantries derived from the author, and
leave.  `swarm_simulator.py` is left intact; this module is the productised
capability the SoA invokes.

Two halves:

  metabolic_voice()  — the ENDO "pump".  A pure function of the author's verified
                       causal history that decides how much EXO energy (how many
                       echoes) the node may inject.  Effectual voice RISES with
                       earned network centrality: the reality of node centrality
                       becomes the effectual capability of nodes.

  inject_echoes()    — the EXO injection.  Ephemeral gateway WS clients whose
                       identity + content derive from the author's signature, so
                       they read as geometric extensions of the author, not bots.

v1 metabolic model (informational-metabolic scaling; tunable; later becomes part
of the emergent digital physics):

    voice = ECHO_BASE · volume^0.75 · proximity(depth) · seniority(N)

  * volume    — informational mass: the number of channels the node spans
                (Kleiber-style 3/4 power on mass).
  * proximity — interval from the Experimenter-origin: 1/(1+depth); the genesis
                node (depth 0) is the origin and carries the fullest voice.
  * seniority — arrival time: 1/(1+ln(N)); earlier arrivals carry more.
  * surface (peer degree) is a v2 input the SoA does not yet track.

Peripheral newcomers compute ~0 (the gate); central/senior nodes approach
ECHO_MAX.  Flip the direction by inverting `proximity`/`seniority` here in one
place if the policy ever changes.
"""

import asyncio
import hashlib
import json
import logging
import math
import os
import random
from typing import List, Optional

import websockets
from websockets.exceptions import ConnectionClosed, WebSocketException

log = logging.getLogger("swarm_inject")

# ── Tunable v1 metabolic constants ───────────────────────────────────────────
ECHO_BASE: float = 7.0     # voice of an origin node (depth 0, N 1, single channel)
ECHO_MAX: int = 7          # hard cap on echoes per initiation (bounded exo-injection)
ECHO_MSGS_EACH: int = 1    # themed messages each echo posts before leaving
ECHO_TTL: float = 8.0      # seconds an echo agent lingers before disconnecting


def default_gateway_url() -> str:
    return os.environ.get("OOI_GATEWAY_URL", "ws://localhost:8765")


# ── ENDO pump — pure, testable ───────────────────────────────────────────────

def metabolic_voice(signature: Optional[dict], host_channel: str) -> dict:
    """Compute the author's effectual voice (echo budget) in `host_channel`.

    `signature` is the author's causal-signature beacon as stored by the SoA:
    `{groups: {channel: {n, e_value, depth, …}}, …}` (or None if the node has
    never beaconed).  Returns a transparent dict — `echoes` is the granted count.
    """
    groups = (signature or {}).get("groups", {}) if signature else {}
    g = groups.get(host_channel)
    if not g:
        return {"granted": False, "echoes": 0, "voice": 0.0,
                "reason": "no verified causal presence in the host channel",
                "depth": None, "n": None, "volume": 0}

    depth = int(g.get("depth", 0) or 0)          # interval from origin (N:1 = depth 0)
    n = int(g.get("n", 0) or 1)                  # arrival seniority (1 = genesis)
    volume = max(1, len(groups))                 # informational mass (channels spanned)

    proximity = 1.0 / (1.0 + depth)
    seniority = 1.0 / (1.0 + math.log1p(max(0, n - 1)))
    voice = ECHO_BASE * (volume ** 0.75) * proximity * seniority
    # floor (not round): sub-unit voice gates cleanly to 0 — a node must earn a
    # full unit of standing before any effectual voice is conferred.
    echoes = max(0, min(ECHO_MAX, int(voice)))

    return {
        "granted": echoes > 0,
        "echoes": echoes,
        "voice": round(voice, 3),
        "reason": "ok" if echoes > 0 else "insufficient metabolic standing",
        "depth": depth, "n": n, "volume": volume,
    }


# ── agentic_allowance (Alpha 9) — experimenter clamp on the ENDO pump ─────────

def apply_allowance(voice: dict, settings: Optional[dict]) -> dict:
    """Clamp a `metabolic_voice()` result by the host experiment's
    `agentic_allowance` settings — the wire-now mechanic for chat setting #4.

      * echo_enabled=False → the experimenter switched echoes off entirely.
      * echo_max           → caps the granted echo count (min with the earned voice).

    (`echo_max_temp` is genesis-enforced but has no runtime surface in the current
    echo engine, which posts fixed-behaviour pleasantries; it is reserved for the
    temperature-aware swarm a follow-up CR introduces.)

    Returns a voice-shaped dict with the post-clamp grant; pure + testable."""
    settings = settings or {}
    if settings.get("echo_enabled", True) is False:
        return {**voice, "granted": False, "echoes": 0,
                "reason": "echoes disabled by the experimenter"}
    if not voice.get("granted"):
        return voice
    cap = settings.get("echo_max")
    echoes = voice["echoes"] if cap is None else min(int(voice["echoes"]), int(cap))
    if echoes <= 0:
        return {**voice, "granted": False, "echoes": 0,
                "reason": "agentic_allowance cap is 0"}
    return {**voice, "echoes": echoes}


# ── Echo identity / content derivation (geometric extension of the author) ────

def echo_display_name(author_n, index: int) -> str:
    return f"echo·N{author_n}·{index + 1}"


def _echo_seed(author_node_id: str, emoji: str, index: int) -> int:
    h = hashlib.sha256(f"{author_node_id}::{emoji}::{index}".encode()).hexdigest()
    return int(h[:8], 16)


def echo_message(theme: List[str], author_node_id: str, emoji: str, index: int) -> str:
    """Pick a themed pleasantry deterministically from the author's seed."""
    pool = theme or ["…"]
    return pool[_echo_seed(author_node_id, emoji, index) % len(pool)]


# ── EXO injection — ephemeral gateway agents ─────────────────────────────────

async def _await_type(ws, want: str, timeout: float) -> Optional[dict]:
    loop = asyncio.get_event_loop()
    deadline = loop.time() + timeout
    while loop.time() < deadline:
        try:
            raw = await asyncio.wait_for(ws.recv(), timeout=max(0.1, deadline - loop.time()))
        except asyncio.TimeoutError:
            return None
        except (ConnectionClosed, WebSocketException):
            return None
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if msg.get("type") == want:
            return msg
    return None


async def _echo_agent(gateway_url: str, channel: str, author_node_id: str,
                      author_n, emoji: str, theme: List[str], index: int) -> bool:
    """One ephemeral echo: connect → name → join → post → leave."""
    name = echo_display_name(author_n, index)
    try:
        async with websockets.connect(gateway_url, open_timeout=10,
                                      ping_interval=20, ping_timeout=10) as ws:
            if not await _await_type(ws, "init", 10.0):
                return False
            await ws.send(json.dumps({"type": "set_display_name", "name": name}))
            await ws.send(json.dumps({"type": "join_group", "group": channel}))
            if not await _await_type(ws, "group_joined", 10.0):
                return False
            # Stagger so the echoes ripple rather than burst.
            await asyncio.sleep(0.4 + 0.5 * index + random.uniform(0, 0.4))
            for m in range(ECHO_MSGS_EACH):
                text = echo_message(theme, author_node_id, emoji, index + m * 31)
                await ws.send(json.dumps({"type": "send_message",
                                          "group": channel, "text": text}))
                await asyncio.sleep(random.uniform(0.3, 0.8))
            await asyncio.sleep(min(ECHO_TTL, 1.0))
            await ws.send(json.dumps({"type": "leave_group", "group": channel}))
            await asyncio.sleep(0.2)
        return True
    except Exception as exc:  # noqa: BLE001 — an echo failing must not affect the rest
        log.debug("echo %d failed: %s", index, exc)
        return False


async def inject_echoes(channel: str, author_node_id: str, author_n,
                        emoji: str, count: int, theme: List[str],
                        gateway_url: Optional[str] = None) -> int:
    """Spawn `count` ephemeral echo agents into `channel`; returns the number
    that successfully grafted + spoke.  Safe to fire-and-forget via create_task."""
    count = max(0, min(ECHO_MAX, int(count)))
    if count == 0:
        return 0
    gw = gateway_url or default_gateway_url()
    log.info("Injecting %d echo(es) of N%s into %s (emoji=%s)",
             count, author_n, channel, emoji)
    results = await asyncio.gather(*[
        _echo_agent(gw, channel, author_node_id, author_n, emoji, theme, i)
        for i in range(count)
    ], return_exceptions=True)
    return sum(1 for r in results if r is True)
