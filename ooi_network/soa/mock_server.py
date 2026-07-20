"""
OOI Start of Authority - Mock Server  (Epic 1 edition)
=======================================================
The SoA's role is now strictly limited to bootstrapping:

  GET  /genesis            — canonical root seed
  POST /nodes/register     — node announces itself
  GET  /nodes              — peer discovery (filter by group)
  POST /groups             — declare a new channel
  GET  /groups             — list channels

There is NO WebSocket relay, NO global sequence counter, and NO fossil record.
All message routing happens directly between nodes via the Gateway's GroupBus
(in-process simulation of the production P2P WebSocket mesh).

Packet ordering is now a per-directed-edge concern — each EdgeCrypto instance
has exactly one writer, so no global clock is needed.

CR LDD-Alpha3-009 — Causal Ledger
----------------------------------
On startup the SoA creates logs/soa_causal_ledger_YYYYMMDD_HHMMSS.jsonl and
launches the async writer task.  The gateway's emit calls then populate the
ledger without ever blocking the event loop or the VDF physics engines.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Any, Dict, List, Literal, Optional

from daemon import causal_ledger as ledger
from daemon import exo_boundary   # [EXO] god-level boundary enforcement
from daemon import experiment_registry   # CR LDD-Alpha7-001 — experiment runtime
from daemon import grants                 # Alpha 9 — enablement + grant envelope
from daemon import causal_alu             # Alpha 9 — Causal ALU resolver (oxexp-causal-set)
from daemon import slip                    # Alpha 13 — The Slip engine (oxexp-slip)
from daemon import double_slip             # Alpha 13 — The Double Slip engine (oxexp-double-slip)
from daemon import quad_slip               # Alpha 13 — The Quad Slip engine (oxexp-quad-slip)
from daemon import hinge                    # The Hinge engine (oxexp-hinge, Phase A — the time hinge)
from daemon import double_hinge             # The Double Hinge engine (oxexp-double-hinge — being × knowing)
from daemon import quad_hinge               # The Quad Hinge engine (oxexp-quad-hinge — two folded double-hinges)
from daemon import xor as xor_gate          # The XOR Gate engine (oxexp-xor — the sponge witness)
from daemon import xor_mirror                # The XOR Mirror engine (oxexp-xor-mirror — origin resolved by confinements)
from daemon import coco                       # Co-Constructive Optimism (oxexp-coco — cooling → gravity emergence)
from daemon import walls                      # The Wall Ladder (oxexp-walls — the cascade cut 0..11; confinement → relaxation)
from daemon import unco                       # The Difference 1 Makes (oxexp-unco — the expansion fabric; pure arithmetic)
from daemon import horizon                    # The Horizon Hypothesis (oxexp-horizon — the relativistic engine's first instrument)
from daemon import rule_space                 # Holographic Relativity III — the Rule Space (oxexp-rule-space)
from daemon import channel as channel_eng   # The Being Channel engine (oxexp-channel — capacity band + budget relativity)
from daemon import signature              # the substrate signature survey (Ring 4 evidence)
from daemon import causal_history         # Alpha 10 — Causal History accretion (oxexp-causal-history)
from daemon import trust_decay            # trust-decay engine — the lineage trust readout (value-based)
from daemon import federation             # Phase 0.5 — federation root handshake (node<->root attestation)
from daemon import holographic_ca         # Alpha 10 — Holographic Relativity CA (oxexp-holographic-relativity)
from daemon import holographic_substrate  # Alpha 10 — Holographic Relativity substrate lens (Phase B)
from daemon import state_store            # Alpha 9 — durable control-plane persistence
from daemon import capture_store         # CR LDD-Alpha7-002 — image moderation
from daemon import ckan_publish          # CR LDD-Alpha7-002 — dataset export
from daemon import ckan_config           # Alpha 10 — CKAN profile + role credentials (Phase 1)
from daemon import code_anchor           # Alpha 13 — CX code-causal-history (oxexp code anchor)
from daemon import cx_phaselock          # Alpha 13 — CX phase-lock / moment-key (the 19th-position confinement)
from daemon import swarm_inject          # CR LDD-Alpha7-005 — echo injection engine
import asyncio                            # CR LDD-Alpha7-005 — background echo tasks
import json                               # Alpha 9 — Causal ALU operand encoding
import experiments                        # CR LDD-Alpha7-001 — plugin registry

log = logging.getLogger("soa")


@asynccontextmanager
async def _lifespan(app: FastAPI):
    # ── Startup: initialise the causal ledger ────────────────────────────────
    path = ledger.init_ledger()
    await ledger.start_writer()
    log.info("Causal ledger → %s", path.name)
    # [EXO] announce boundary posture so an operator sees at a glance whether
    # the root seed and reset control are protected.
    log.info("%s", exo_boundary.status_line())
    # Alpha 9 — restore the durable control plane (server-owner enablement + grant
    # envelopes + live experiments).  Crypto re-derives from the seed; we re-register
    # each restored experiment's channel group and re-emit EXPERIMENT_GENESIS so the
    # (ledger-driven) Observatory shows it again in this fresh epoch ledger.
    g_snap, e_snap = state_store.load()
    grants.restore(g_snap)
    restored = experiment_registry.restore(e_snap, GENESIS["seed"])
    for _fa in state_store.load_federation():     # Phase 0.5 — durable attestations (a brick survives a restart)
        try:
            federation_attestations[_fa["node_id"]] = federation.Attestation(**_fa)
        except (TypeError, KeyError):
            pass
    code_anchor_lineage.extend(state_store.load_code_anchor())   # Alpha 13 — CX code-history mirror (durable: mldata)
    _cx = state_store.load_cx()                                  # Alpha 13 — CX phase-lock registry + ratchet (durable)
    cx_registry.update(_cx.get("registry") or {})
    cx_ratchet[0] = int(_cx.get("ratchet") or 0)
    for exp in restored:
        groups.setdefault(exp.channel, {
            "name": exp.channel,
            "seed": f"{GENESIS['seed']}::{exp.channel}",
            "description": f"{exp.title} ({exp.slug})",
            "physics_engine": exp.physics_engine,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "history_depth": exp.settings.get("history_depth"),
        })
        ledger.experiment_genesis(
            experiment_id=exp.experiment_id, slug=exp.slug, title=exp.title,
            channel=exp.channel, physics_engine=exp.physics_engine,
            capture_route=exp.capture_route(), total_slots=exp.plugin.total_slots,
            settings=exp.settings,
        )
    if restored or g_snap:
        log.info("[state] restored %d experiment(s), %d envelope(s) from durable store",
                 len(restored), len(g_snap))
    _ensure_singleton("cx")                       # Alpha 13 — the 19th-position confinement (oxexp-cx)
    _ensure_singleton("atlas")                    # Alpha 13 — the self-presenting map (oxexp-atlas)
    _ensure_singleton("slip")                     # Alpha 13 — the slip animation + dataset (oxexp-slip)
    _ensure_singleton("double-slip")              # Alpha 13 — two independent slips + the gap gauge
    _ensure_singleton("quad-slip")                # Alpha 13 — four slips in 3D + the x/z gap gauge
    _ensure_singleton("hinge")                    # The Hinge — two actors on the shared baseline 'is'
    _ensure_singleton("double-hinge")             # The Double Hinge — being (emergence) × knowing (precision)
    _ensure_singleton("quad-hinge")               # The Quad Hinge — two folded double-hinges (Phase C)
    _ensure_singleton("xor")                      # The XOR Gate — open/closed + the sponge (v2 witness)
    _ensure_singleton("xor-mirror")               # The XOR Mirror — origin '1' resolved by back-propagating confinements
    _ensure_singleton("coco")                     # Co-Constructive Optimism — cooling → gravity-structural emergence
    _ensure_singleton("effect-variant")           # CONTRIB (starl3n) — the Effect Variant / the Fourth-Wall Test
    _ensure_singleton("rule-space")               # Holographic Relativity III — the 256 synthetic agreements
    _ensure_singleton("channel")                  # The Being Channel — capacity band + the observation-window relativity
    _ensure_singleton("walls")                    # The Wall Ladder — the cascade cut 0..11 (confinement → relaxation)
    _ensure_singleton("unco")                     # The Difference 1 Makes — the expansion fabric (un-constructive optimism)
    _ensure_singleton("horizon")                  # The Horizon Hypothesis — the relativistic engine's first instrument
    yield
    # ── Shutdown: drain pending events before the process exits ──────────────
    await ledger.stop_writer()
    log.info("Causal ledger closed.")


def _ensure_singleton(slug: str) -> None:
    """Alpha 13 — ensure a platform SINGLETON experiment (`slug`) is live + Observatory-visible.
    Idempotent: if an instance was restored (or genesis'd earlier) this is a no-op; otherwise enable it
    (the platform's OWN experiment, not a user genesis) + genesis it + emit EXPERIMENT_GENESIS so the
    (ledger-driven) Observatory shows it.  Used for `cx` (the 19th-position confinement) and `atlas` (the
    self-presenting map).  Never raises."""
    if experiments.get(slug) is None:                       # plugin not installed -> nothing to do
        return
    restored = next((e for e in experiment_registry.active() if e.slug == slug), None)
    if restored is not None:                                # already live (restored / earlier boot)
        # Re-resolve a restored singleton's settings to the plugin's CURRENT defaults.  A platform
        # singleton is code-owned (no per-instance tuning UI), so a default snapshotted into durable
        # state before a code change must not shadow the plugin — e.g. an old laps_max=200 surviving a
        # redeploy.  cx/atlas (no settings) stay a no-op.
        try:
            defaults = {s.name: s.default for s in restored.plugin.settings_schema()}
            if defaults and any(restored.settings.get(k) != v for k, v in defaults.items()):
                restored.settings.update(defaults)
                _persist_state()
                log.info("[%s] singleton settings re-resolved to plugin defaults", slug)
        except Exception as exc:                            # noqa: BLE001 — never kill startup
            log.warning("[%s] singleton settings re-resolve skipped: %s", slug, exc)
        return
    grants.set_enabled(slug, True)                          # platform singleton -> enable (deny-by-default bypass)
    try:
        exp = experiment_registry.genesis(slug, GENESIS["seed"], envelope=grants.envelope_for(slug))
    except (KeyError, ValueError) as exc:                   # noqa: BLE001 — a bad plugin must not kill startup
        log.warning("[%s] singleton genesis skipped: %s", slug, exc)
        return
    groups.setdefault(exp.channel, {
        "name": exp.channel, "seed": f"{GENESIS['seed']}::{exp.channel}",
        "description": f"{exp.title} ({exp.slug})", "physics_engine": exp.physics_engine,
        "created_at": datetime.now(timezone.utc).isoformat(), "history_depth": None,
    })
    ledger.experiment_genesis(
        experiment_id=exp.experiment_id, slug=exp.slug, title=exp.title, channel=exp.channel,
        physics_engine=exp.physics_engine, capture_route=exp.capture_route(),
        total_slots=exp.plugin.total_slots, settings=exp.settings)
    _persist_state()
    log.info("[%s] singleton live — %s on %s", slug, exp.experiment_id, exp.channel)


app = FastAPI(title="OOI SoA Mock — Epic 1", lifespan=_lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Genesis seed
# ---------------------------------------------------------------------------
GENESIS = {
    "version": 1,
    "seed": "LAGRANGE_EARTH_MOON_1786_01_13_0039",
    "issued_at": datetime.now(timezone.utc).isoformat(),
    "network": "OOI_ALPHA",
}

# ---------------------------------------------------------------------------
# In-memory registries
# ---------------------------------------------------------------------------
nodes: Dict[str, dict] = {}               # node_id → metadata
groups: Dict[str, dict] = {}             # group_name → metadata
causal_signatures: Dict[str, dict] = {}  # node_id → causal footprint
federation_attestations: Dict[str, federation.Attestation] = {}  # node_id → root attestation (Phase 0.5)
code_anchor_lineage: list = []           # Alpha 13 — the CX code-causal-history lineage (durable home: mldata)
cx_registry: dict = {}                   # Alpha 13 — persona -> [phase-locked verified acts] (the CX registry mirror)
cx_ratchet: list = [0]                    # Alpha 13 — the CX experiment ratchet (advances ONLY on a phase-lock cause)


def _persist_state() -> None:
    """Snapshot the durable control plane (enablement + grants + live experiments)
    to disk after a mutation, so a restart restores it (Alpha 9).  Best-effort —
    `state_store.save` never raises.  `nodes`/`groups`/`causal_signatures` are live
    session state (re-populated as nodes reconnect) and are intentionally not
    persisted; an experiment's channel group is re-registered from the restored
    experiment on boot.  Federation root attestations (Phase 0.5) ARE persisted, so a
    brick survives a restart.  The whole snapshot is written each call — fine at research
    scale; per-experiment sharding is the future optimisation if records grow large."""
    state_store.save(grants.snapshot(), experiment_registry.snapshot(),
                     [a.public() for a in federation_attestations.values()],
                     list(code_anchor_lineage),
                     {"registry": cx_registry, "ratchet": cx_ratchet[0]})


def _feed_causal_history(source_id: str, op_event: dict) -> None:
    """Accrete a resolved Causal ALU op into every oxexp-causal-history experiment
    paired to `source_id` (its `source` setting = that id or 'all') -- Alpha 10, the
    GROW->OPERATE pairing.  Builds an addressed node, records it, emits the observation
    event, and closes the cycle at the `bound` (the lead hypothesis S=A/4).  Pure
    accretion on the ALU's output -- touches no core physics."""
    for h in experiment_registry.active():
        if h.slug != "causal_history":
            continue
        if (h.settings.get("source") or "all") not in (source_id, "all"):
            continue
        hist = causal_history.ordered_nodes(h.records)
        node = causal_history.addressed_node(hist, op_event, source_id)
        # Phase 2: when FDV is on, gate the node on a relational re-arrival check
        # (the OPERATE primitive wired into the GROW path — an integrity stamp).
        if h.settings.get("fdv"):
            node["fdv_status"] = ("verified"
                if causal_history.verify_delta(hist, node)["verified"] else "failed")
        else:
            node["fdv_status"] = "ungated"
        was_complete = h.cycle_complete
        ok, _ = h.submit(node)
        if not ok:
            continue
        ledger.experiment_history_node(
            experiment_id=h.experiment_id, slug=h.slug, seq=node["seq"],
            address=node["address"], impedance=node["impedance"],
            prime=node["prime"], regime=node["regime"] or "",
        )
        if h.cycle_complete and not was_complete:
            ledger.experiment_cycle_complete(
                experiment_id=h.experiment_id, slug=h.slug,
                filled=h.filled, total_slots=h.plugin.total_slots,
            )
            # Phase 2: publish the addressed honest topology — the externalised,
            # Fast-Delta-Verifiable memory (the proof artifact).
            summary = ckan_publish.publish_topology(
                h.experiment_id, h.slug, h.records.values(), title=h.title)
            log.info("Causal History confined at bound -- %s (%d nodes) topology published (%s)",
                     h.experiment_id, h.filled, summary["ckan"])


def _reground_history(exp) -> dict:
    """Re-potentiate a causal-history lineage (the trust-decay teeth): re-run the VDF for the head op
    -- the real GROW cost you are FORCED to pay when trust expires -- and mark it a fresh grounding
    boundary, so the value-based strike budget resets to the post-grounding results.  Freeze-safe
    (the resolver + the readout; no core physics)."""
    nodes = causal_history.ordered_nodes(exp.records)
    grounded_seq, claim = None, None
    if nodes:
        head = nodes[-1]
        grounded_seq = head["seq"]
        try:                                       # the cost: re-run the head op's VDF grounding
            admitted = causal_alu.resolve_admitted(
                head.get("operator"), json.loads(head.get("operands") or "null"))
            claim = {"address": admitted.address, "state": admitted.state, "witness": admitted.witness}
        except (ValueError, TypeError, json.JSONDecodeError):
            claim = None                           # an un-re-runnable op: still reset the boundary
        exp.records[grounded_seq]["grounded"] = True
        _persist_state()
    trust = trust_decay.lineage_trust(
        trust_decay.results_since_grounding(causal_history.ordered_nodes(exp.records)),
        exp.settings.get("decay_coefficient"))
    return {"status": "re-grounded", "experiment_id": exp.experiment_id,
            "grounded_seq": grounded_seq, "claim": claim, "trust": trust}


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/genesis")
async def get_genesis(authorization: Optional[str] = Header(None)):
    # [EXO] The genesis seed is the root confinement secret — every [EXO] and
    # [ENDO] key ultimately derives from it.  When the boundary is armed, an
    # entity outside the network cannot fetch it without the bearer token.
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    return GENESIS


@app.post("/nodes/register")
async def register_node(data: dict):
    node_id = data["node_id"]
    nodes[node_id] = {
        "node_id": node_id,
        "display_name": data.get("display_name", node_id),
        "host": data.get("host", "localhost"),
        "port": data.get("port", 0),
        "groups": data.get("groups", []),
        "registered_at": datetime.now(timezone.utc).isoformat(),
    }
    return {"status": "registered", "node_id": node_id}


@app.get("/nodes")
async def list_nodes(group: str = None):
    if group:
        return [v for v in nodes.values() if group in v.get("groups", [])]
    return list(nodes.values())


@app.post("/groups")
async def create_group(data: dict):
    name = data["name"]
    if name not in groups:
        groups[name] = {
            "name": name,
            "seed": f"{GENESIS['seed']}::{name}",
            "description": data.get("description", ""),
            "physics_engine": data.get("physics_engine", "pi_spigot"),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
    return groups[name]


@app.get("/groups/{name}")
async def get_group(name: str):
    if name not in groups:
        raise HTTPException(status_code=404, detail="Group not found")
    return groups[name]


@app.get("/groups")
async def list_groups():
    return list(groups.values())


# ---------------------------------------------------------------------------
# Ontological Beacon — causal signature store (CR LDD-Alpha3-007)
# ---------------------------------------------------------------------------

@app.post("/nodes/{node_id}/causal_signature")
async def push_causal_signature(node_id: str, data: dict):
    causal_signatures[node_id] = {
        **data,
        "node_id": node_id,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    return {"status": "ok", "node_id": node_id}


@app.get("/nodes/{node_id}/causal_signature")
async def get_causal_signature(node_id: str):
    if node_id not in causal_signatures:
        raise HTTPException(status_code=404, detail="No causal signature for this node")
    return causal_signatures[node_id]


@app.get("/causal_signatures")
async def list_causal_signatures():
    return list(causal_signatures.values())


# ---------------------------------------------------------------------------
# Epoch Reset — CR LDD-Alpha5-004
# ---------------------------------------------------------------------------

@app.post("/admin/reset")
async def admin_reset(authorization: Optional[str] = Header(None)):
    """
    Atomic state purge for the Stochastic Evolution Chamber.

    Executes the bilateral component of the four-step epoch reset:
      1. Stop the current ledger writer (flushes any buffered events).
      2. Rotate the ledger: init_ledger() creates a new timestamped JSONL file.
      3. Restart the ledger writer against the new file.
      4. Clear all in-memory node / group / causal-signature registries so
         the next epoch begins from a pristine genesis state.

    Returns the new ledger filename and UTC reset timestamp so the caller
    (EpochSupervisor / reset_epoch coroutine in swarm_simulator.py) can log
    the boundary event in its own records.
    """
    # [EXO] god-level control surface: purges all live state + rotates the
    # ledger.  Must be authenticated when the boundary is armed.
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    await ledger.stop_writer()
    path = ledger.init_ledger()
    await ledger.start_writer()
    nodes.clear()
    groups.clear()
    causal_signatures.clear()
    federation_attestations.clear()   # Phase 0.5 — drop root attestations (re-handshake after reset)
    code_anchor_lineage.clear()   # Alpha 13 — clear the CX code-history MIRROR; the durable record stays on mldata (rebuild from it)
    cx_registry.clear()           # Alpha 13 — clear the CX phase-lock registry mirror
    cx_ratchet[0] = 0             # Alpha 13 — reset the CX experiment ratchet (a fresh epoch of causes)
    experiment_registry.reset()   # CR LDD-Alpha7-001 — drop all live experiments
    grants.reset()                # Alpha 9 — clear enablement + grant envelopes
    state_store.clear()           # Alpha 9 — wipe the durable snapshot too (epoch reset)
    log.info("Epoch reset executed — new ledger: %s", path.name)
    return {
        "status": "reset",
        "ledger_file": path.name,
        "reset_at": datetime.now(timezone.utc).isoformat(),
    }


# ---------------------------------------------------------------------------
# Experimental Platform — CR LDD-Alpha7-001
# ---------------------------------------------------------------------------
# The [EXO] control plane for hosting structured experiments.  Experimenter
# genesis is an authenticated inbound operation through this god-level boundary
# (exactly like /admin/reset) — NOT through the outbound-only optical diode.
# Once instantiated, an experiment runs on its own isolated GroupCrypto channel
# (see daemon/experiment_registry.py) and is surfaced to the public dashboard via
# the causal ledger (EXPERIMENT_GENESIS), keeping the dashboard a pure reader.

# ── [EXO] request models — strict top-level validation (graceful 422, not a 500) ──
# A malformed body (e.g. a flat string where a nested object is expected, or an
# invalid mode) now fails closed with a 422 that NAMES the offending field and the
# allowed vocabulary, instead of an opaque AttributeError → 500 deep in the handler.

class GenesisIn(BaseModel):
    """Body of POST /admin/experiment/genesis."""
    slug: str
    physics_engine: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None


class GrantSpecIn(BaseModel):
    """One knob's grant.  `mode` is a closed vocabulary — an invalid mode (or a flat
    string where an object is expected) fails with a 422 listing the allowed values."""
    mode: Literal["open", "bounded", "locked", "denied"]
    bounds: Optional[Dict[str, Any]] = None
    value: Optional[Any] = None


class GrantsIn(BaseModel):
    """Body of PUT /admin/experiments/{slug}/grants — `{ "grants": { name: {mode,…} } }`."""
    grants: Dict[str, GrantSpecIn] = {}


class TickIn(BaseModel):
    """Body of POST /experiments/{id}/tick — one caused chronovertical tick
    (oxexp-holographic-relativity).  A non-integer / missing field returns 422.

    `vacuum_seed` (toy mode) is an optional end-user nonce: when present, BOTH observers
    use a random-vacuum frame salted by it (the 'Generate Random Vacuum' override) — caused
    + reproducible-given-the-nonce, leaving the immutable genesis seeds as the default."""
    local_vdf: int
    delta_vdf: int
    vacuum_seed: Optional[str] = None


class SweepIn(BaseModel):
    """Body of POST /experiments/{id}/sweep — a delta-range cadence run exported to CKAN
    (oxexp-holographic-relativity).  Defaults match the reference's −110→+366 button.
    `vacuum_seed` carries the active random-vacuum nonce (toy mode) into the export."""
    local_vdf: int
    delta_from: int = -110
    delta_to: int = 366
    vacuum_seed: Optional[str] = None


@app.post("/admin/experiment/genesis")
async def experiment_genesis(payload: GenesisIn, authorization: Optional[str] = Header(None)):
    """[EXO] Experimenter genesis — instantiate a new experiment state-space.

    Body: `{"slug": "<experiment slug>", "physics_engine"?: "<engine>", "settings"?: {…}}`.
    Authenticated when the boundary is armed.  Allocates an isolated channel,
    registers the live instance, and emits EXPERIMENT_GENESIS to the ledger.  A
    malformed body (missing slug, non-object settings) returns 422.
    """
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")

    slug = payload.slug
    if not slug:
        raise HTTPException(status_code=422, detail="'slug' is required")
    plugin_cls = experiments.get(slug)
    if plugin_cls is None:
        raise HTTPException(
            status_code=404,
            detail=f"unknown experiment slug '{slug}' — available: {experiments.slugs()}",
        )
    # CR LDD-Alpha7-005: augmentations act inside a host; they are never genesis'd
    # standalone — invoke them against a host via POST /experiments/{id}/echo.
    if getattr(plugin_cls, "kind", "standalone") == "augmentation":
        raise HTTPException(
            status_code=400,
            detail=(f"'{slug}' is an augmentation (augments "
                    f"{list(getattr(plugin_cls, 'augments', ()))}); invoke it on a "
                    f"host experiment, not via genesis"),
        )

    # Alpha 9: deny-by-default — the server-owner must enable the experiment first.
    if not grants.is_enabled(slug):
        raise HTTPException(
            status_code=409,
            detail=f"experiment '{slug}' is not enabled on this server",
        )

    try:
        exp = experiment_registry.genesis(
            slug, GENESIS["seed"], payload.physics_engine,
            settings=payload.settings, envelope=grants.envelope_for(slug),
        )
    except ValueError as exc:   # Alpha 9: settings outside the plugin ceiling / envelope
        raise HTTPException(status_code=400, detail=str(exc))
    manifest = exp.manifest()
    # CR LDD-Alpha7-003: register the experiment's dedicated channel as a group so
    # the gateway's existing join_group + engine-policy lookup resolve it directly
    # (the encrypted_chat mesh runs on this channel name; harmless otherwise).
    groups.setdefault(exp.channel, {
        "name": exp.channel,
        "seed": f"{GENESIS['seed']}::{exp.channel}",
        "description": f"{exp.title} ({exp.slug})",
        "physics_engine": exp.physics_engine,
        "created_at": datetime.now(timezone.utc).isoformat(),
        # Alpha 9: the gateway reads this to cap late-joiner catch-up on the
        # experiment's channel (None for experiments without the setting).
        "history_depth": exp.settings.get("history_depth"),
    })
    ledger.experiment_genesis(
        experiment_id=exp.experiment_id,
        slug=exp.slug,
        title=exp.title,
        channel=exp.channel,
        physics_engine=exp.physics_engine,
        capture_route=exp.capture_route(),
        total_slots=exp.plugin.total_slots,
        settings=exp.settings,
    )
    log.info("Experiment genesis — %s (%s) on channel %s",
             exp.experiment_id, exp.slug, exp.channel)
    _persist_state()
    return {"status": "genesis", **manifest}


@app.get("/experiments")
async def list_experiments():
    """Public registry of all currently active experiments (Observatory feed)."""
    return [e.manifest(public=True) for e in experiment_registry.active()]


@app.get("/experiments/available")
async def list_available_experiments():
    """Public registry of installed experiment plugin types (not yet instantiated).

    Alpha 9: each manifest carries the server-owner `enabled` flag (deny-by-default)
    + the settings schema, so the Experimenter console renders only the
    configurable, permitted knobs."""
    return [{**m, "enabled": grants.is_enabled(m["slug"])}
            for m in experiments.manifest_all()]


# ── Access control — enablement + grant envelope (Alpha 9, Phase B) ──────────
# The server-owner governs WHICH experiments are available and WHAT an
# Experimenter may configure (the bounds).  All [EXO], behind the boundary token.
# Spec: docs/experiment-settings-and-grants-design.md §6.
@app.post("/admin/experiments/{slug}/enable")
async def experiment_enable(slug: str, authorization: Optional[str] = Header(None)):
    """[EXO] Server-owner: make `slug` available for genesis (E1)."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    if experiments.get(slug) is None:
        raise HTTPException(status_code=404, detail=f"unknown experiment slug '{slug}'")
    grants.set_enabled(slug, True)
    ledger.experiment_enabled(slug=slug)
    _persist_state()
    return {"slug": slug, "enabled": True}


@app.post("/admin/experiments/{slug}/disable")
async def experiment_disable(slug: str, authorization: Optional[str] = Header(None)):
    """[EXO] Server-owner: withdraw `slug` (E2).  Running instances continue (D6)."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    if experiments.get(slug) is None:
        raise HTTPException(status_code=404, detail=f"unknown experiment slug '{slug}'")
    grants.set_enabled(slug, False)
    ledger.experiment_disabled(slug=slug)
    _persist_state()
    return {"slug": slug, "enabled": False}


@app.put("/admin/experiments/{slug}/grants")
async def experiment_set_grants(slug: str, payload: GrantsIn,
                                authorization: Optional[str] = Header(None)):
    """[EXO] Server-owner: set the per-knob grant envelope for `slug` (E3).

    Body: `{"grants": {"<setting>": {"mode": "open|bounded|locked|denied",
    "bounds": {...}?, "value": ...?}}}`.  The shape + the `mode` vocabulary are validated
    up front (422 on a malformed body); each grant MUST then stay within the plugin
    ceiling — 400 on an unknown setting or an out-of-ceiling bound/value."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    try:
        ok, err, env = grants.set_grants(slug, {
            name: {"mode": g.mode, "bounds": g.bounds, "value": g.value}
            for name, g in payload.grants.items()})
    except KeyError:
        raise HTTPException(status_code=404, detail=f"unknown experiment slug '{slug}'")
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    out = grants.envelope_dict(env)
    ledger.grant_set(slug=slug, grants=out["grants"])
    _persist_state()
    return out


@app.get("/admin/grants")
async def list_grants(authorization: Optional[str] = Header(None)):
    """[EXO] All envelopes — drives the server-owner + Experimenter consoles (E4)."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    return grants.manifest()


# ── CKAN portal — profile + connectivity doctor (Alpha 10, CKAN Phase 1) ─────
# Server-level config (URL / org / auth-header / license + which role tokens are
# present).  [EXO] only.  NO tokens are ever returned — public_profile() is secret-free.
@app.get("/admin/ckan/profile")
async def ckan_profile(authorization: Optional[str] = Header(None)):
    """[EXO] The CKAN portal profile: URL/org/auth-header/license + which role tokens
    are configured (booleans + usernames).  Tokens are NEVER returned."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    return ckan_config.public_profile()


@app.get("/admin/ckan/doctor")
async def ckan_doctor(authorization: Optional[str] = Header(None)):
    """[EXO] Run the non-mutating CKAN connectivity ladder (config -> reachable ->
    auth+org) and return the per-step result.  Creates nothing."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    return ckan_publish.doctor()


@app.post("/admin/experiment/{experiment_id}/retire")
async def experiment_retire(experiment_id: str,
                            authorization: Optional[str] = Header(None)):
    """[EXO] Tear down a live experiment; emits EXPERIMENT_RETIRED."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    exp = experiment_registry.retire(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    groups.pop(exp.channel, None)   # CR LDD-Alpha7-003: drop the channel group entry
    ledger.experiment_retired(experiment_id=exp.experiment_id, slug=exp.slug)
    log.info("Experiment retired — %s (%s)", exp.experiment_id, exp.slug)
    _persist_state()
    return {"status": "retired", "experiment_id": experiment_id, "slug": exp.slug}


# CR LDD-Alpha7-003: full manifest for one experiment (channel + slug + engine).
# Declared AFTER the literal `/experiments/available` so path-matching never
# captures "available" as an experiment_id.  The chat client resolves the channel
# to join from this (via the dashboard's /experiment-info proxy).
@app.get("/experiments/{experiment_id}")
async def get_experiment(experiment_id: str):
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    return exp.manifest(public=True)


# ---------------------------------------------------------------------------
# Participant capture plane — CR LDD-Alpha7-002 (Reconstructed Time, Phase 3)
# ---------------------------------------------------------------------------
# These are PUBLIC, NOT [EXO]: a participant binding a photo to a minute slot is
# a different (lower) trust class than Experimenter control.  The SoA stays
# localhost-only, so the only path to them is the dashboard's public proxy
# (which holds no boundary token).  Moderation (remove) is the one [EXO] action.

@app.get("/experiments/{experiment_id}/status")
async def experiment_status(experiment_id: str):
    """Hand the participant the next free slot + progress for this experiment."""
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    return {
        "experiment_id": exp.experiment_id,
        "slug": exp.slug,
        "minute_index": exp.next_free_minute(),
        "filled": exp.filled,
        "total_slots": exp.plugin.total_slots,
        "cycle_complete": exp.cycle_complete,
    }


@app.post("/experiments/{experiment_id}/record")
async def experiment_record(experiment_id: str, data: dict):
    """Bind a capture (already hashed + stored by the dashboard) to a slot.

    Returns 201 on accept, 409 on a filled slot (the 'already observed' path),
    400 on invalid, 404 on unknown experiment.  On the record that completes the
    cycle, emits EXPERIMENT_CYCLE_COMPLETE and triggers the CKAN export.
    """
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")

    record = {
        "minute_index": (data or {}).get("minute_index"),
        "image_hash": (data or {}).get("image_hash"),
        "image_url": (data or {}).get("image_url"),
        "timestamp": (data or {}).get("timestamp")
        or datetime.now(timezone.utc).isoformat(),
    }

    was_complete = exp.cycle_complete
    ok, err = exp.submit(record)
    if not ok:
        # "slot ... already filled" is the duplicate/atomic-lock path → 409.
        code = 409 if err and "already filled" in err else 400
        raise HTTPException(status_code=code, detail=err or "invalid record")

    ledger.experiment_record(
        experiment_id=exp.experiment_id, slug=exp.slug,
        minute_index=exp.plugin.record_key(record),
        image_hash=record["image_hash"], image_url=record["image_url"],
    )

    if exp.cycle_complete and not was_complete:
        ledger.experiment_cycle_complete(
            experiment_id=exp.experiment_id, slug=exp.slug,
            filled=exp.filled, total_slots=exp.plugin.total_slots,
        )
        summary = ckan_publish.publish(
            exp.experiment_id, exp.slug, exp.records.values(), title=exp.title,
        )
        log.info("Cycle complete — %s exported (%s)", exp.experiment_id, summary["ckan"])

    _persist_state()
    return JSONResponse(
        status_code=201,
        content={"status": "recorded",
                 "minute_index": exp.plugin.record_key(record),
                 "filled": exp.filled,
                 "cycle_complete": exp.cycle_complete},
    )


@app.get("/experiments/{experiment_id}/minutes")
async def experiment_minutes(experiment_id: str):
    """Filled-slot feed for the Observatory grid (empty slots inferred client-side)."""
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    return {"experiment_id": exp.experiment_id, "minutes": exp.minutes_view()}


@app.post("/admin/experiment/{experiment_id}/minute/{minute_index}/remove")
async def experiment_remove_minute(experiment_id: str, minute_index: int,
                                   authorization: Optional[str] = Header(None)):
    """[EXO] moderation — clear a filled slot + its stored image."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    if not exp.remove(minute_index):
        raise HTTPException(status_code=404, detail="slot not filled")
    capture_store.remove(experiment_id, minute_index)
    ledger.experiment_record_removed(
        experiment_id=exp.experiment_id, slug=exp.slug, minute_index=minute_index,
    )
    _persist_state()
    return {"status": "removed", "experiment_id": experiment_id,
            "minute_index": minute_index, "filled": exp.filled}


# ---------------------------------------------------------------------------
# Ontological Echoes — cross-experiment augmentation — CR LDD-Alpha7-005
# ---------------------------------------------------------------------------
# A participant's emoji projects intent into the host channel as a short-lived
# echo swarm.  EXO = the injected swarm; ENDO = the metabolic "voice" function
# (read from the author's causal history) that gates how much may be injected.
# Public (reached via the dashboard /echo proxy); the SoA stays localhost-only.

@app.post("/experiments/{host_id}/echo")
async def experiment_echo(host_id: str, data: dict):
    host = experiment_registry.get(host_id)
    if host is None:
        raise HTTPException(status_code=404, detail="host experiment not found")

    echo_cls = experiments.get("ontological_echoes")
    if echo_cls is None or host.slug not in getattr(echo_cls, "augments", ()):
        raise HTTPException(
            status_code=400,
            detail=f"ontological_echoes cannot augment host slug '{host.slug}'",
        )

    author_node_id = (data or {}).get("author_node_id")
    emoji = ((data or {}).get("emoji") or "smile").lower()
    if not author_node_id:
        raise HTTPException(status_code=422, detail="author_node_id required")

    # ENDO pump: effectual voice from the author's verified causal signature,
    # then clamped by the host experiment's agentic_allowance settings (Alpha 9).
    sig = causal_signatures.get(author_node_id)
    v = swarm_inject.apply_allowance(
        swarm_inject.metabolic_voice(sig, host.channel), host.settings)
    if not v["granted"]:
        return {"granted": False, "echoes": 0, "voice": v["voice"],
                "reason": v["reason"]}

    # EXO injection: fire-and-forget echo swarm derived from the author.
    plugin = echo_cls()
    theme = plugin.theme_for(emoji)
    author_n = v.get("n")
    asyncio.create_task(swarm_inject.inject_echoes(
        host.channel, author_node_id, author_n, emoji, v["echoes"], theme,
    ))
    ledger.experiment_echo(
        host_experiment_id=host.experiment_id, host_slug=host.slug,
        author_n=author_n, emoji=emoji, echoes=v["echoes"], voice=v["voice"],
    )
    log.info("Echo initiation — host %s author N%s emoji=%s echoes=%d voice=%.2f",
             host.experiment_id, author_n, emoji, v["echoes"], v["voice"])

    # Phase 3 (Alpha 10): feed the actor's [EXO] entropy through the diode bridge into
    # any paired causal_history topology — the author's metabolic voice (their [ENDO]
    # causal weight) accretes an addressed node, impedance += voice.  Observation only.
    _feed_causal_history(host.experiment_id, {
        "kind": "actor", "seq": f"echo#{author_n}", "operator": "ECHO",
        "operands": [author_n], "result": v["echoes"], "regime": "actor",
        "remainder": 0, "drag": v["voice"],
        "sheared_membrane_hash": causal_history.actor_witness(
            author_n, emoji, v["voice"], host.channel),
    })
    _persist_state()
    return {"granted": True, "echoes": v["echoes"], "voice": v["voice"],
            "depth": v["depth"], "n": author_n, "emoji": emoji}


# ---------------------------------------------------------------------------
# Causal ALU — compute (oxexp-causal-set, Alpha 9, Stage 1)
# ---------------------------------------------------------------------------
# Resolve one logic operation through the [ENDO] topology and record it.  Public
# (reached via the dashboard /compute proxy); the answer emerges from the physical
# regime (daemon/causal_alu), never from arithmetic on the operands.

_REGIME_E = {"unit": 1, "dyadic": 2, "triadic": 3, "quadratic": 4}


def _causal_op_inputs(exp, data: dict):
    """Validate + coerce a Causal ALU op request — shared by /compute and /potentiate.
    Enforces stage gating + the operand ceiling (Alpha 9 settings).  Returns
    (operator, operands) or raises HTTPException."""
    operator = (data or {}).get("operator")
    operands = (data or {}).get("operands")
    if operator is None or not isinstance(operands, list):
        raise HTTPException(status_code=422,
                            detail="'operator' and list 'operands' are required")
    stage = exp.settings.get("stage", "logic")
    if operator.upper() not in causal_alu.ops_for_stage(stage):
        raise HTTPException(
            status_code=400,
            detail=f"operator '{operator}' is not available in stage '{stage}'")
    max_operand = int(exp.settings.get("max_operand", 1) or 1)
    try:
        operands = [int(v) for v in operands]
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="operands must be integers")
    if any(v < 0 or v > max_operand for v in operands):
        raise HTTPException(status_code=422,
                            detail=f"operands must be in [0, {max_operand}]")
    return operator, operands


@app.post("/experiments/{experiment_id}/compute")
async def experiment_compute(experiment_id: str, data: dict):
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    if exp.slug != "causal_set":
        raise HTTPException(status_code=400, detail="not a causal_set experiment")

    operator, operands = _causal_op_inputs(exp, data)
    try:
        outcome = causal_alu.resolve(operator, operands)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # Ring 2-3 — the result AS A CLAIM: surfaced so the apparatus shows what KIND of thing a
    # result is (knowledge vs hypothesis), not only its value.  resolve() above stays the
    # truth-table engine; the claim rides on top.  Bare operands enter as hypotheticals
    # (asserted lineage, not grown), so a fresh compute is a hypothesis — admissible as
    # knowledge only once potentiated (Ring 3 — a later apparatus step).
    claim_obj = causal_alu.claim(operator, operands)

    seq = exp.filled
    record = {
        "seq": seq,
        "operator": outcome["operator"],
        "operands": json.dumps(outcome["operands"]),
        "result": outcome["result"],
        "regime": outcome["regime"],
        "remainder": outcome.get("remainder", 0),
        "sheared_membrane_hash": outcome["sheared_membrane_hash"],
    }
    was_complete = exp.cycle_complete
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)

    ruptured = bool(outcome["sheared_membrane_hash"])
    # Real-time observation: the Observatory feed …
    ledger.experiment_compute(
        experiment_id=exp.experiment_id, slug=exp.slug, seq=seq,
        operator=outcome["operator"], operands=outcome["operands"],
        result=outcome["result"], regime=outcome["regime"], ruptured=ruptured,
        remainder=outcome.get("remainder", 0),
    )
    # … and the 3D Macro-Lattice: place the operation on the Z=500 causal_set
    # stratum so the ALU's topological activity is visible in real time.
    ledger.node_graft(
        group=exp.channel, physics_engine=exp.physics_engine, n=seq + 1,
        e=_REGIME_E.get(outcome["regime"], 1), slot=outcome["regime"],
        parent_n=None, matrix_hash=(outcome["sheared_membrane_hash"] or f"alu{seq:04d}"),
    )
    if ruptured:
        # The exhaust valve fired — record the rupture witness (the dashboard
        # renders a rupture flash; the CKAN proof pairs it with the inputs).
        ledger.horizon_rupture(
            group=exp.channel, n=seq + 1, peer_n=0, hd_coefficient=1.5,
            sheared_membrane_hash=outcome["sheared_membrane_hash"],
        )

    ckan_summary = None
    if exp.cycle_complete and not was_complete:
        ledger.experiment_cycle_complete(
            experiment_id=exp.experiment_id, slug=exp.slug,
            filled=exp.filled, total_slots=exp.plugin.total_slots,
        )
        ckan_summary = ckan_publish.publish_proof(
            exp.experiment_id, exp.slug, exp.records.values(), title=exp.title,
        )
        log.info("Causal ALU cycle complete — %s proof published (%s)",
                 exp.experiment_id, ckan_summary["ckan"])

    # Alpha 10: feed the resolved op to any oxexp-causal-history experiment paired to
    # this ALU (the GROW → OPERATE pairing).  Synchronous in-SoA equivalent of the
    # ledger reader (single-process); the history accretes an addressed node.
    _feed_causal_history(exp.experiment_id, {
        "seq": seq, "operator": outcome["operator"], "operands": outcome["operands"],
        "result": outcome["result"], "regime": outcome["regime"],
        "remainder": outcome.get("remainder", 0),
        "sheared_membrane_hash": outcome["sheared_membrane_hash"],
        "drag": outcome.get("drag"),
    })

    _persist_state()
    return {
        "status": "computed", "experiment_id": exp.experiment_id, "seq": seq,
        "operator": outcome["operator"], "operands": outcome["operands"],
        "result": outcome["result"], "regime": outcome["regime"],
        "remainder": outcome.get("remainder", 0),
        "sheared_membrane_hash": outcome["sheared_membrane_hash"],
        "drag": outcome.get("drag"), "ticks": outcome.get("ticks"),
        "claim": {
            "address": claim_obj.address,
            "state": claim_obj.state,                       # "hypothetical" until potentiated
            "witness": claim_obj.witness,
            "admissible": causal_alu.admit(claim_obj),       # knowledge iff a grown state
            "type": causal_alu.knowledge_type(claim_obj),    # Ring 4: knowledge|hypothesis|conjecture
            "slip": signature.slip_of_value(claim_obj.value),  # per-op decoherence reading (observe-only)
        },
        "cycle_complete": exp.cycle_complete, "ckan": ckan_summary,
    }


# ---------------------------------------------------------------------------
# The Slip — run (oxexp-slip, Alpha 13)
# ---------------------------------------------------------------------------
# Run the figure-2 dynamical reading of the slip for a set of parameters and record it.  Public
# (reached via the dashboard /slip/run proxy); the outputs come from daemon/slip (which reuses the
# authoritative figure2_coincidence.py) — a readout over the frozen geometry, no core physics.

def _slip_singleton():
    """The live oxexp-slip instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "slip":
            return e
    return None


@app.post("/slip/run")
async def slip_run(data: dict):
    exp = _slip_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the slip experiment is not live")
    d = data or {}
    laps = d.get("laps")
    if laps is not None:
        try:
            laps = int(laps)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="laps must be an integer")
        laps_max = int(exp.settings.get("laps_max", 800) or 800)
        if laps < 1 or laps > laps_max:
            raise HTTPException(status_code=422, detail=f"laps must be in [1, {laps_max}]")
    mask = d.get("mask", [2, 0, 5, 1])
    try:
        mask = [float(v) for v in mask]
        if len(mask) != 4:
            raise ValueError
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="mask must be [x0, y0, x1, y1]")
    try:
        out = slip.run(mask=mask, yellow=d.get("yellow", "construct"), laps=laps)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"invalid run: {exc}")
    record = slip.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out}


@app.get("/slip/data")
async def slip_data():
    exp = _slip_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


# ---------------------------------------------------------------------------
# The Double Slip — run (oxexp-double-slip, Alpha 13)
# ---------------------------------------------------------------------------
# Two INDEPENDENT figure-2 slips (Slip 1 = base; Slip 2 = mirror over y + origin2) observed through
# the gap x_B2 - x_B1 at each catch.  Public (reached via the dashboard /double-slip/run proxy);
# outputs from daemon/double_slip (which reuses figure2_coincidence.py) — a readout, no core physics.

def _double_slip_singleton():
    """The live oxexp-double-slip instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "double-slip":
            return e
    return None


@app.post("/double-slip/run")
async def double_slip_run(data: dict):
    exp = _double_slip_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the double-slip experiment is not live")
    d = data or {}
    laps = d.get("laps")
    if laps is not None:
        try:
            laps = int(laps)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="laps must be an integer")
        laps_max = int(exp.settings.get("laps_max", 800) or 800)
        if laps < 1 or laps > laps_max:
            raise HTTPException(status_code=422, detail=f"laps must be in [1, {laps_max}]")
    mask = d.get("mask", [2, 0, 5, 1])
    try:
        mask = [float(v) for v in mask]
        if len(mask) != 4:
            raise ValueError
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="mask must be [x0, y0, x1, y1]")
    origin2 = d.get("origin2", [25, 0])
    try:
        origin2 = [float(v) for v in origin2]
        if len(origin2) != 2:
            raise ValueError
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="origin2 must be [x, y]")
    try:
        out = double_slip.run(origin2=origin2, mask=mask,
                              yellow=d.get("yellow", "construct"), laps=laps)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"invalid run: {exc}")
    record = double_slip.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out}


@app.get("/double-slip/data")
async def double_slip_data():
    exp = _double_slip_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


@app.post("/double-slip/sweep")
async def double_slip_sweep(data: dict):
    """Sweep Slip 2's origin-x and read the gap band at each — the differential (no recording).
    Runs the slip once and projects gap = origin2 - 2*x_B1 across the range at the `readout` quantum."""
    exp = _double_slip_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the double-slip experiment is not live")
    d = data or {}
    try:
        x_start, x_end = float(d.get("x_start", 0)), float(d.get("x_end", 26))
        steps = max(2, min(int(d.get("steps", 53)), 600))
        readout = max(0, min(int(d.get("readout", 4)), 10))
        laps = int(d["laps"]) if d.get("laps") is not None else None
        mask = [float(v) for v in d.get("mask", [2, 0, 5, 1])]
        if len(mask) != 4:
            raise ValueError
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="bad sweep params")
    if laps is not None:
        laps_max = int(exp.settings.get("laps_max", 800) or 800)
        if laps < 1 or laps > laps_max:
            raise HTTPException(status_code=422, detail=f"laps must be in [1, {laps_max}]")
    return double_slip.sweep(x_start=x_start, x_end=x_end, steps=steps,
                             origin2_y=float(d.get("origin2_y", 0)), mask=mask,
                             yellow=d.get("yellow", "construct"), laps=laps, readout=readout)


# ---------------------------------------------------------------------------
# The Quad Slip — run (oxexp-quad-slip, Alpha 13)
# ---------------------------------------------------------------------------
# Four INDEPENDENT figure-2 slips in 3D (the double-slip x-pair + a z-pair rotated 90° about y),
# observed through the x-gap and z-gap at the shared centre.  Public (dashboard proxy); outputs from
# daemon/quad_slip (reuses figure2_coincidence.py) — a readout, no core physics.

def _quad_slip_singleton():
    """The live oxexp-quad-slip instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "quad-slip":
            return e
    return None


@app.post("/quad-slip/run")
async def quad_slip_run(data: dict):
    exp = _quad_slip_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the quad-slip experiment is not live")
    d = data or {}
    laps = d.get("laps")
    if laps is not None:
        try:
            laps = int(laps)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="laps must be an integer")
        laps_max = int(exp.settings.get("laps_max", 800) or 800)
        if laps < 1 or laps > laps_max:
            raise HTTPException(status_code=422, detail=f"laps must be in [1, {laps_max}]")
    mask = d.get("mask", [2, 0, 3, 1])
    try:
        mask = [float(v) for v in mask]
        if len(mask) != 4:
            raise ValueError
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="mask must be [x0, y0, x1, y1]")
    try:
        z_detune = float(d.get("z_detune", 0) or 0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="z_detune must be a number")
    try:
        x_sep = float(d.get("x_sep", 25) if d.get("x_sep") not in (None, "") else 25)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="x_sep must be a number")
    if x_sep <= 0:
        raise HTTPException(status_code=422, detail="x_sep (Slip 1<->Slip 2 distance) must be > 0")
    try:
        z_sep = float(d.get("z_sep", 25) if d.get("z_sep") not in (None, "") else 25)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="z_sep must be a number")
    if z_sep <= 0:
        raise HTTPException(status_code=422, detail="z_sep (Slip 3<->Slip 4 separation) must be > 0")
    try:
        readout_dp = int(d.get("readout_dp", 4) if d.get("readout_dp") not in (None, "") else 4)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="readout_dp (Pi) must be an integer")
    if readout_dp < 1 or readout_dp > 10:
        raise HTTPException(status_code=422, detail="readout_dp (Pi) must be in [1, 10]")
    try:
        out = quad_slip.run(mask=mask, yellow=d.get("yellow", "construct"), laps=laps,
                            z_detune=z_detune, x_sep=x_sep, z_sep=z_sep, readout_dp=readout_dp)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"invalid run: {exc}")
    record = quad_slip.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out}


@app.post("/quad-slip/baseline")
async def quad_slip_baseline():
    """Run + record the PINNED canonical baseline reference (always the identical reference row)."""
    exp = _quad_slip_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the quad-slip experiment is not live")
    out = quad_slip.baseline()
    record = quad_slip.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out,
            "baseline": {k: (list(v) if isinstance(v, tuple) else v) for k, v in quad_slip.BASELINE.items()}}


@app.post("/quad-slip/sweep")
async def quad_slip_sweep(data: dict):
    """Sweep z_detune and read the winding ratio + y-projection amplitude at each step (the
    mode-locking test). A DERIVED view — not recorded."""
    exp = _quad_slip_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the quad-slip experiment is not live")
    d = data or {}
    try:
        d0 = float(d.get("detune_start", 0) or 0)
        d1 = float(d.get("detune_end", 1.2) if d.get("detune_end") not in (None, "") else 1.2)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="detune_start / detune_end must be numbers")
    if d1 <= d0:
        raise HTTPException(status_code=422, detail="detune_end must be greater than detune_start")
    try:
        steps = int(d.get("steps", 60) or 60)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="steps must be an integer")
    if steps < 2 or steps > 240:
        raise HTTPException(status_code=422, detail="steps must be in [2, 240]")
    laps = d.get("laps")
    if laps is not None and laps != "":
        try:
            laps = int(laps)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="laps must be an integer")
        laps_max = int(exp.settings.get("laps_max", 800) or 800)
        if laps < 1 or laps > laps_max:
            raise HTTPException(status_code=422, detail=f"laps must be in [1, {laps_max}]")
    else:
        laps = None
    mask = d.get("mask", [2, 0, 8, 1])
    try:
        mask = [float(v) for v in mask]
        if len(mask) != 4:
            raise ValueError
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="mask must be [x0, y0, x1, y1]")
    try:
        x_sep = float(d.get("x_sep", 25) if d.get("x_sep") not in (None, "") else 25)
        z_sep = float(d.get("z_sep", 25) if d.get("z_sep") not in (None, "") else 25)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="x_sep / z_sep must be numbers")
    if x_sep <= 0 or z_sep <= 0:
        raise HTTPException(status_code=422, detail="x_sep / z_sep must be > 0")
    try:
        out = quad_slip.sweep(detune_start=d0, detune_end=d1, steps=steps, mask=mask,
                              yellow=d.get("yellow", "construct"), laps=laps, x_sep=x_sep, z_sep=z_sep)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"invalid sweep: {exc}")
    return {"sweep": out}


@app.get("/quad-slip/data")
async def quad_slip_data():
    exp = _quad_slip_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


def _hinge_singleton():
    """The live oxexp-hinge instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "hinge":
            return e
    return None


@app.post("/hinge/run")
async def hinge_run(data: dict):
    exp = _hinge_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the hinge experiment is not live")
    d = data or {}
    try:
        rate_eps = float(d.get("rate_eps", 0.1) if d.get("rate_eps") not in (None, "") else 0.1)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rate_eps must be a number")
    if rate_eps < 0:
        raise HTTPException(status_code=422, detail="rate_eps (relational difference) must be >= 0")
    try:
        readout_dp = int(d.get("readout_dp", 4) if d.get("readout_dp") not in (None, "") else 4)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="readout_dp (Pi) must be an integer")
    if readout_dp < 1 or readout_dp > 10:
        raise HTTPException(status_code=422, detail="readout_dp (Pi) must be in [1, 10]")
    try:
        space_offset = float(d.get("space_offset", 0) or 0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="space_offset must be a number")
    laps = d.get("laps")
    if laps is not None and laps != "":
        try:
            laps = int(laps)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="laps must be an integer")
        laps_max = int(exp.settings.get("laps_max", 8192) or 8192)
        if laps < 1 or laps > laps_max:
            raise HTTPException(status_code=422, detail=f"laps must be in [1, {laps_max}]")
    else:
        laps = None
    try:
        out = hinge.run(rate_eps=rate_eps, readout_dp=readout_dp, laps=laps, space_offset=space_offset)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"invalid run: {exc}")
    record = hinge.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out}


@app.post("/hinge/laps-sweep")
async def hinge_laps_sweep(data: dict):
    """Sweep laps over the octaves 2^n and read the residual/horizon staircase (the emergence + the
    effectual horizon over laps). A DERIVED view — not recorded."""
    exp = _hinge_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the hinge experiment is not live")
    d = data or {}
    try:
        rate_eps = float(d.get("rate_eps", 1.0) if d.get("rate_eps") not in (None, "") else 1.0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rate_eps must be a number")
    if rate_eps < 0:
        raise HTTPException(status_code=422, detail="rate_eps must be >= 0")
    try:
        readout_dp = int(d.get("readout_dp", 1) if d.get("readout_dp") not in (None, "") else 1)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="readout_dp (Pi) must be an integer")
    if readout_dp < 1 or readout_dp > 10:
        raise HTTPException(status_code=422, detail="readout_dp (Pi) must be in [1, 10]")
    try:
        n_max = int(d.get("n_max", 19) if d.get("n_max") not in (None, "") else 19)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="n_max must be an integer")
    if n_max < 1 or n_max > 20:
        raise HTTPException(status_code=422, detail="n_max must be in [1, 20] (octave 2^n)")
    out = hinge.laps_sweep(rate_eps=rate_eps, readout_dp=readout_dp, n_min=1, n_max=n_max)
    return {"laps_sweep": out}


@app.get("/hinge/data")
async def hinge_data():
    exp = _hinge_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


def _double_hinge_singleton():
    """The live oxexp-double-hinge instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "double-hinge":
            return e
    return None


@app.post("/double-hinge/run")
async def double_hinge_run(data: dict):
    """One relational difference: BEING (the ontological onset) is fixed by rate_eps; sweep the observer
    precision Pi and read where KNOWING (the horizon) falls relative to being — the slip in half-lives."""
    exp = _double_hinge_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the double-hinge experiment is not live")
    d = data or {}
    try:
        rate_eps = float(d.get("rate_eps", 1.0) if d.get("rate_eps") not in (None, "") else 1.0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rate_eps must be a number")
    if rate_eps <= 0:
        raise HTTPException(status_code=422, detail="rate_eps (the difference driving being) must be > 0")
    laps = d.get("laps")
    if laps is not None and laps != "":
        try:
            laps = int(laps)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="laps must be an integer")
        laps_max = int(exp.settings.get("laps_max", 262144) or 262144)
        if laps < 1 or laps > laps_max:
            raise HTTPException(status_code=422, detail=f"laps must be in [1, {laps_max}]")
    else:
        laps = None
    try:
        out = double_hinge.run(rate_eps=rate_eps, laps=laps)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"invalid run: {exc}")
    record = double_hinge.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out}


@app.post("/double-hinge/cross")
async def double_hinge_cross(data: dict):
    """Sweep the relational difference rate_eps and read the coherent Pi at each — the coherent-precision
    invariance (coherence is a property of the ground, not the difference). A DERIVED view — not recorded."""
    exp = _double_hinge_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the double-hinge experiment is not live")
    d = data or {}
    try:
        rate_min = float(d.get("rate_min", 0.25) if d.get("rate_min") not in (None, "") else 0.25)
        rate_max = float(d.get("rate_max", 16.0) if d.get("rate_max") not in (None, "") else 16.0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rate_min / rate_max must be numbers")
    if rate_min <= 0 or rate_max <= rate_min:
        raise HTTPException(status_code=422, detail="require 0 < rate_min < rate_max")
    try:
        n = int(d.get("n", 9) if d.get("n") not in (None, "") else 9)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="n must be an integer")
    if n < 2 or n > 24:
        raise HTTPException(status_code=422, detail="n must be in [2, 24]")
    out = double_hinge.cross(rate_min=rate_min, rate_max=rate_max, n=n)
    return {"cross": out}


@app.post("/double-hinge/pi-sweep")
async def double_hinge_pi_sweep(data: dict):
    """Sweep the observer precision Pi at FRACTIONAL resolution (quantum = 10**-pi) to pin the fold — the
    precision where knowing meets being (slip = 0). A DERIVED view — not recorded."""
    exp = _double_hinge_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the double-hinge experiment is not live")
    d = data or {}
    try:
        rate_eps = float(d.get("rate_eps", 1.0) if d.get("rate_eps") not in (None, "") else 1.0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rate_eps must be a number")
    if rate_eps <= 0:
        raise HTTPException(status_code=422, detail="rate_eps must be > 0")
    try:
        pi_min = float(d.get("pi_min", 3.0) if d.get("pi_min") not in (None, "") else 3.0)
        pi_max = float(d.get("pi_max", 6.0) if d.get("pi_max") not in (None, "") else 6.0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="pi_min / pi_max must be numbers")
    if pi_min < 0.5 or pi_max > 10 or pi_max <= pi_min:
        raise HTTPException(status_code=422, detail="require 0.5 <= pi_min < pi_max <= 10")
    try:
        n = int(d.get("n", 31) if d.get("n") not in (None, "") else 31)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="n must be an integer")
    if n < 2 or n > 200:
        raise HTTPException(status_code=422, detail="n must be in [2, 200]")
    out = double_hinge.pi_sweep(rate_eps=rate_eps, pi_min=pi_min, pi_max=pi_max, n=n)
    return {"pi_sweep": out}


@app.get("/double-hinge/data")
async def double_hinge_data():
    exp = _double_hinge_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


def _quad_hinge_singleton():
    """The live oxexp-quad-hinge instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "quad-hinge":
            return e
    return None


@app.post("/quad-hinge/run")
async def quad_hinge_run(data: dict):
    """Two FOLDED double-hinges; parallel co-measurement (an XOR match). Records the quad: the shared 0 (the
    fold), the 1 (the witness horizon), the XOR agreement, and whether it is mutually assured."""
    exp = _quad_hinge_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the quad-hinge experiment is not live")
    d = data or {}
    try:
        rate_a = float(d.get("rate_a", 1.0) if d.get("rate_a") not in (None, "") else 1.0)
        rate_b = float(d.get("rate_b", 3.0) if d.get("rate_b") not in (None, "") else 3.0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rate_a / rate_b must be numbers")
    if rate_a <= 0 or rate_b <= 0:
        raise HTTPException(status_code=422, detail="rate_a and rate_b must be > 0")
    laps = d.get("laps")
    if laps is not None and laps != "":
        try:
            laps = int(laps)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="laps must be an integer")
        laps_max = int(exp.settings.get("laps_max", 262144) or 262144)
        if laps < 1 or laps > laps_max:
            raise HTTPException(status_code=422, detail=f"laps must be in [1, {laps_max}]")
    else:
        laps = None
    try:
        out = quad_hinge.run(rate_a=rate_a, rate_b=rate_b, laps=laps)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"invalid run: {exc}")
    record = quad_hinge.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out}


@app.post("/quad-hinge/chaos")
async def quad_hinge_chaos(data: dict):
    """The fold-fixed-point vs being-moving-target contrast (the anti-chaos rule — why compose folded pairs,
    not a bare hinge). A DERIVED view — not recorded."""
    exp = _quad_hinge_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the quad-hinge experiment is not live")
    d = data or {}
    try:
        rate_min = float(d.get("rate_min", 0.7) if d.get("rate_min") not in (None, "") else 0.7)
        rate_max = float(d.get("rate_max", 3.0) if d.get("rate_max") not in (None, "") else 3.0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rate_min / rate_max must be numbers")
    if rate_min <= 0 or rate_max <= rate_min:
        raise HTTPException(status_code=422, detail="require 0 < rate_min < rate_max")
    try:
        n = int(d.get("n", 9) if d.get("n") not in (None, "") else 9)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="n must be an integer")
    if n < 2 or n > 24:
        raise HTTPException(status_code=422, detail="n must be in [2, 24]")
    out = quad_hinge.chaos(rate_min=rate_min, rate_max=rate_max, n=n)
    return {"chaos": out}


@app.get("/quad-hinge/data")
async def quad_hinge_data():
    exp = _quad_hinge_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


def _xor_singleton():
    """The live oxexp-xor instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "xor":
            return e
    return None


@app.post("/xor/run")
async def xor_run(data: dict):
    """Present a claim to the a-priori XOR gate + the sponge. Records the gate (open/closed), whether the
    sponge re-grounded the claim (absorbed), the residual E, and the state."""
    exp = _xor_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the xor experiment is not live")
    d = data or {}
    try:
        claim_rate = float(d.get("claim_rate", 1.0) if d.get("claim_rate") not in (None, "") else 1.0)
        witness_rate = float(d.get("witness_rate", 3.0) if d.get("witness_rate") not in (None, "") else 3.0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="claim_rate / witness_rate must be numbers")
    if claim_rate < 0 or witness_rate <= 0:
        raise HTTPException(status_code=422, detail="require claim_rate >= 0 and witness_rate > 0")
    claim_bare = bool(d.get("claim_bare", False))
    lm = int(exp.settings.get("laps_max", 262144) or 262144)

    def _optlaps(key):
        v = d.get(key)
        if v in (None, ""):
            return None
        try:
            v = int(v)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail=f"{key} must be an integer")
        if v < 1 or v > lm:
            raise HTTPException(status_code=422, detail=f"{key} must be in [1, {lm}]")
        return v

    claim_laps = _optlaps("claim_laps")
    laps = _optlaps("laps")
    out = xor_gate.run(claim_rate=claim_rate, witness_rate=witness_rate, claim_bare=claim_bare,
                       claim_laps=claim_laps, laps=laps)
    record = xor_gate.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out}


@app.post("/xor/grounding-sweep")
async def xor_grounding_sweep(data: dict):
    """Sweep the claim's own window and read the residual E dropping to 0 the moment the claim grounds (folds)
    — the metabolic transition (grounding, not a difference tolerance). A DERIVED view — not recorded."""
    exp = _xor_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the xor experiment is not live")
    d = data or {}
    try:
        claim_rate = float(d.get("claim_rate", 0.2333016) if d.get("claim_rate") not in (None, "") else 0.2333016)
        witness_rate = float(d.get("witness_rate", 1.0) if d.get("witness_rate") not in (None, "") else 1.0)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="claim_rate / witness_rate must be numbers")
    try:
        n_min = int(d.get("n_min", 8) if d.get("n_min") not in (None, "") else 8)
        n_max = int(d.get("n_max", 12) if d.get("n_max") not in (None, "") else 12)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="n_min / n_max must be integers")
    if n_min < 1 or n_max > 20 or n_max < n_min:
        raise HTTPException(status_code=422, detail="require 1 <= n_min <= n_max <= 20")
    out = xor_gate.grounding_sweep(claim_rate=claim_rate, witness_rate=witness_rate, n_min=n_min, n_max=n_max)
    return {"grounding_sweep": out}


@app.get("/xor/data")
async def xor_data():
    exp = _xor_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


def _xor_mirror_singleton():
    """The live oxexp-xor-mirror instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "xor-mirror":
            return e
    return None


@app.post("/xor-mirror/run")
async def xor_mirror_run(data: dict):
    """Resolve the origin '1' by the back-propagating confinements reachable within `laps`. Records the
    reach (epochs/confinements), the origin overshoot vs the dyadic floor, and the residual E (the
    [EXO]/epistemic register-2 boundary — marked, not computed)."""
    exp = _xor_mirror_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the xor-mirror experiment is not live")
    d = data or {}
    lm = int(exp.settings.get("laps_max", 262144) or 262144)
    try:
        laps = int(d.get("laps", 65536) if d.get("laps") not in (None, "") else 65536)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="laps must be an integer")
    if laps < 1024 or laps > lm:
        raise HTTPException(status_code=422, detail=f"laps must be in [1024, {lm}]")
    out = xor_mirror.run(laps=laps)
    record = xor_mirror.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out}


@app.get("/xor-mirror/data")
async def xor_mirror_data():
    exp = _xor_mirror_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


def _walls_singleton():
    """The live oxexp-walls instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "walls":
            return e
    return None


@app.post("/walls/ladder")
async def walls_ladder(data: dict):
    """The Wall Ladder: cut-and-relax the twelve walls (the ideal ladder — no interference). The
    relaxation residual = the edge's imbalance: wall 0 → (0,0,−1) the gravity quantum (backward into
    epoch 0); wall 2 → (0,0,+1) the leak (the emergent present); else the State-0 return. Pure
    arithmetic (instant). Records the run."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    d = data or {}
    default_depth = int(exp.settings.get("depth", 11) or 11)
    try:
        depth = int(d.get("depth", default_depth) if d.get("depth") not in (None, "") else default_depth)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="depth must be an integer")
    if depth < 7 or depth > 11:
        raise HTTPException(status_code=422, detail="depth must be in [7, 11]")
    out = walls.ladder(depth)
    record = walls.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "ladder": out}


@app.post("/walls/record")
async def walls_record(data: dict):
    """The record ι — the measured multiplier walk re-extracted from the frozen substrate minus the
    ideal cascade (T3): being = 1 + m·P + o twelve for twelve; ι = s − ideal; δ with its exact
    bookkeeping. Derived (not recorded). NOTE: the deep rungs 9..11 run at laps 2^18..2^20 on the
    first call (~minutes), then cached."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    out = walls.record()
    return {"record": out}


@app.post("/walls/schedule")
async def walls_schedule(data: dict):
    """The laws + the schedule verdicts (T4/T6): counter-phase (the interference never reinforces);
    the pair-offset sign rule (o=0 → +1, o=10 → −1); the register forced (the lock catches every
    time); the ledger (+1 = the closure); the naive rung-clock beat killed; the composed candidate
    schedule (its C-position component flagged). Derived (not recorded). Uses the cached record —
    first call may compute the deep rungs (~minutes)."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    return {"laws": walls.laws(), "schedule": walls.schedule()}


@app.post("/walls/signature-account")
async def walls_signature_account(data: dict):
    """T7/H5 — the signature account (the photon reading, register-2 HELD): the quantum (0,0,−1) is
    O-dark and C-dark; the surface reads only its SIGNATURES. The cumulative signature count per rung
    against the running E_edge(w) — direction (E climbs as signatures accumulate), endpoints, and the
    closure identity. Derived (not recorded). First call may compute the deep rungs (~minutes)."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    return {"signature_account": walls.signature_account()}


@app.post("/walls/fifth-triad")
async def walls_fifth_triad(data: dict):
    """W-E — the fifth triad (beyond the bus; the finale-close test), read against the SEALED §4.2
    pre-registration (commit b9bef92, before the run). Default: the PINNED measurements (instant);
    body {"live": true} re-runs the three folds at laps 2^21..2^23 (~1–2 min) and verifies the pins.
    Verdicts as sealed: Frame L KILLED at the first letter; Frame F's first letter CONFIRMED, its
    settlement FAILED (C_E = +54); the screens EXACT; the diode's signature, HELD. Derived (not
    recorded)."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    d = data or {}
    return {"fifth_triad": walls.fifth_triad(live=bool(d.get("live", False)))}


@app.post("/walls/sixth-triad")
async def walls_sixth_triad(data: dict):
    """W-F — the sixth triad + 1/3 (rungs 15..18 → states 18..21; the 21-close test), read against
    the SEALED §4.4 pre-registration (commit a60187f, before the run). Default: the PINNED
    measurements (instant); body {"live": true} re-runs the four folds at laps 2^24..2^27 (~16 min)
    and verifies the pins. The verdict as sealed: assignment 4 — the FIRST projection break (rung
    15), a one-rung excursion, the exact snap-back (being(16) = 2·horizon(14)); Track Z KILLED (the
    21 is not the close); Track C split. Derived (not recorded)."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    d = data or {}
    return {"sixth_triad": walls.sixth_triad(live=bool(d.get("live", False)))}


@app.post("/walls/account-stack")
async def walls_account_stack(data: dict):
    """W-G — the account stack (the detune completed): epoch 0's −1 = (0,0,0), epoch 1's 0 (the
    membrane — cannot bifurcate, only relay), epoch 2's +1 (the epistemic containment — the ladder
    as built). Retrodiction + consistency over already-measured signs (the boot walls emit the
    stack; the mirror exact; the book balances; three sign ties). Derived (not recorded). First
    call may compute the frozen ladder (~minutes)."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    return {"account_stack": walls.account_stack()}


@app.post("/walls/officers")
async def walls_officers(data: dict):
    """W-H — the officers (Euler's 36 within the stack): the impossibility set {2, 6} = the
    confinement signatures (exact); the membrane lift 9 → 18 → 36 (constructed); the collapse
    theorem (the fold's ½ the unique admissible weight — derived); the sealed ½-search verdict:
    FOUND (constructive, verified — the triadic MOLS(3) on the block grid × the dyadic fold).
    Derived (not recorded); instant (pinned + exact re-verifications)."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    return {"officers": walls.officers()}


@app.post("/walls/comb-seats")
async def walls_comb_seats(data: dict):
    """W-J/W-K — the comb-seat campaign (sealed §4.11, verdicts §4.12): the seat anatomy grounded
    (the beings ARE catches; o = the intra-quad pair; the quad index = m) with the member tie
    MEMBER-BLIND (the stack's decider stays open); the firing-law-as-miss-phase-lock KILLED.
    Default pinned (instant); {"live": true} re-runs the 2^18 instrument (~seconds) and verifies.
    Derived (not recorded)."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    d = data or {}
    return {"comb_seats": walls.comb_seats(live=bool(d.get("live", False)))}


@app.post("/walls/control")
async def walls_control(data: dict):
    """W-I — the conjecture-perturbation control (sealed §4.9): the fixed geometry schema
    (validity-gated against the frozen generator) run over the ten-axiom menu; the specificity
    verdict. Instant. Derived (not recorded)."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    return {"control": walls.conjecture_control()}


@app.post("/walls/publish")
async def walls_publish(data: dict):
    """W-D — the external anchor ('2 locks 1'): the walls/triads/officers/control dataset published
    to CKAN (live when OOI_CKAN_* is configured; otherwise the simulated dummy-node push). First
    call may fold the frozen ladder (~minutes)."""
    exp = _walls_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the walls experiment is not live")
    rows = walls.artifact_rows()
    summary = ckan_publish.publish_walls(
        exp.experiment_id, exp.slug, rows,
        title="The Wall Ladder — walls · triads · the officers · the control (oxexp-walls)",
        meta={"phases": "W-A..W-K",
              "seals": ["b9bef92 (W-E0)", "a60187f (W-F0)", "b50c8a2 (W-H0)", "11b68e4 (W-I0)",
                        "768555b (W-J0/W-K0)"],
              "verification": {
                  "wall": "the faces sum to the account; residual_e = edge sum − 1; the drivers are walls 0 (−1) and 2 (+1)",
                  "rung": "being = 1 + m·45.27910 + o with |residual| < 0.52 lap; delta = J(state) − m where J(n) = (2^n − (−1)^n)/3",
                  "step": "iota = s − ideal where ideal = (−1)^(k+3); delta(k+1) = 2·delta(k) − iota(k), exact",
                  "seat": "the quad index equals m; o = 0/10 is the quad's first/second pair; every being is an exact catch lap",
                  "crossing": "phase = frac(quad · 0.27910); the landings (k = 7, 10) lie OUTSIDE the miss window",
                  "officer_cell": "each label appears twice, never twice in a row or column; each rank-pair and regiment-pair type twice per row and column",
                  "control": "P = D/(D−T) from the loop (0,0)·(|E4|,2)·(|E5|,1) and the bus ((2|E5|+1)/2, 0.5)",
                  "constant": "the derived P vs the measured comb agree to 0.0007%; the closure: being(11) = 8·being(8) + 1",
              }})
    return {"status": "published", "count": len(rows), "ckan": summary}


def _unco_singleton():
    """The live oxexp-unco instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "unco":
            return e
    return None


@app.post("/unco/fabric")
async def unco_fabric(data: dict):
    """The Difference 1 Makes: the complete space-time fabric (pure arithmetic, exact — served as
    floats): the boot (the +1 on unchanged faces), the Koch-folded cascade with the No-Fold
    handover, the expansion (eighth-time; the harmonic axes 6:4:3 → (25, 21, 19) at 16|17; the
    onto-communicable register), the drain (the ±5/6 handoff), and the spring. Records the run."""
    exp = _unco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the unco experiment is not live")
    out = unco.fabric()
    record = unco.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled,
            "fabric": unco.fabric_public(), "acceptance": unco.acceptance()}


@app.post("/unco/laws")
async def unco_laws(data: dict):
    """U-B — the laws H2..H5 as exact Fraction identities (no tolerance): the harmonic axes; full
    coherence at every odd eighth (one arithmetic progression to −13/54); the onto-split (the
    beat-priced communicable register); the quantized drain. Derived (not recorded)."""
    exp = _unco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the unco experiment is not live")
    return {"laws": unco.laws()}


@app.post("/unco/cross")
async def unco_cross(data: dict):
    """U-D — the cross-engine tooth (H6; seal 294e76a; verdict H6 CONFIRMED): the fabric's onto
    points 13-17 against the frozen comb's catches 13-17 as a TYPED STATE-RESOLUTION SET (doc
    §0.4 — no universal clock map exists; m1 confinement / m2 relaxed change; m3 reserved for
    U-E).  Default: the pinned run.  ``{"live": true}`` regenerates the comb on the frozen
    quad-slip baseline (2^12 laps, ~seconds) and re-reads the resolutions against it."""
    exp = _unco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the unco experiment is not live")
    live = bool(data.get("live", False))
    catch_laps = None
    if live:
        from daemon import quad_slip as QS            # the frozen instrument (lazy)
        B = QS.BASELINE
        o = QS.run(mask=B["mask"], yellow=B["yellow"], laps=2 ** 12, x_sep=B["x_sep"],
                   z_sep=B["z_sep"], z_detune=B["z_detune"], readout_dp=B["readout_dp"])
        catch_laps = [p["lap"] for p in o["gap_points"]][:24]
    out = unco.cross_engine(catch_laps)
    out["live"] = live
    return out


@app.post("/unco/ejection")
async def unco_ejection(data: dict):
    """CAMPAIGN 2 (U-F/U-G) — the ejection readout: the hold family + the release ladder (the
    halving law — the anti-causal '2 locks 1') and the pro-causal channels (the disruption seat
    candidates, register-2).  Default: the pinned seats.  ``{"live": true}`` re-reads the seat
    classes from the walls engine's pinned campaign records (instant)."""
    exp = _unco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the unco experiment is not live")
    live = bool(data.get("live", False))
    seat_o = deep_o = None
    if live:
        from daemon import walls as W                          # lazy
        seat_o = {s["k"]: s["o"] for s in W.comb_seats()["seats"]}
        deep_o = {r["k"]: r["o"] for r in W.fifth_triad()["rungs"] + W.sixth_triad()["rungs"]}
    return {"holds": unco.holds(), "pro_causal": unco.pro_causal(seat_o, deep_o), "live": live}


@app.post("/unco/mirror")
async def unco_mirror(data: dict):
    """U-H — the mirror attribution (seal b95dc8e; verdict TYPES-(a): the membrane relay grounds
    the regression).  Default: the pinned run.  ``{"live": true}`` re-runs the frozen xor-mirror
    ladder (cached, ~seconds) + the walls record and re-reads the sealed checks against them."""
    exp = _unco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the unco experiment is not live")
    live = bool(data.get("live", False))
    ladder = walls_beings = None
    if live:
        from daemon import xor_mirror as XM, walls as W        # lazy
        o = XM.run(65536, readout_dp=6)
        ladder = [{"epoch": r["epoch"], "being": r["being"], "horizon": r["horizon"],
                   "forward": r["forward"], "back": r["back"], "net": r["net"]}
                  for r in o["ladder"]]
        walls_beings = [r.get("being") for r in W.record()["rungs"]][:9]
    out = unco.mirror_attribution(ladder, walls_beings)
    out["live"] = live
    return out


@app.post("/unco/cooling")
async def unco_cooling(data: dict):
    """U-J — the cooling-epoch ejection (seal 010eae3; verdict H-J PARTIAL — the terminal at 2,
    the floor leaking at exactly δ = 0.25).  Default: the pinned run.  ``{"live": true}`` re-runs
    coco.freeze(4096) + the pocket maps at 32768 laps (~minutes)."""
    exp = _unco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the unco experiment is not live")
    live = bool(data.get("live", False))
    freeze = p16 = psup = None
    dz = None
    if live:
        from daemon import coco as C                           # lazy
        from daemon import channel as CHN
        F = C.freeze(4096)
        freeze = {"valley_w": F["valley"]["w"], "valley_beats": F["valley"]["beats"],
                  "valley_rel": F["valley"]["mean_rel"], "onset_w": F["freeze_onset"]["w"],
                  "complete_w": F["freeze_complete"]["w"], "cell": F["moment_cell_catches"],
                  "complete_over_cell": F["complete_over_cell"],
                  "two_locks_one": F["two_locks_one"], "peak_at_edge": F["peak_at_edge"]}
        w_super = 64 if F["freeze_complete"]["w"] < 64 else 128
        base = C._B2_TRIO[0]

        def _pockets(w: int) -> list:
            out = []
            for d in C._B2_DELTAS:
                rels = C._tick_rels([base, d], 32768, w)
                m = (sum(rels) / len(rels)) if rels else None
                if m is not None and m < CHN.REL_MIN:
                    out.append(d)
            return out

        p16, psup = _pockets(16), _pockets(w_super)
        dz = sum(1 for r in unco.tail() if r["e"] == 0)
    out = unco.cooling_ejection(freeze, p16, psup, dz)
    out["live"] = live
    return out


@app.post("/unco/triangulate")
async def unco_triangulate(data: dict):
    """U-K — the triangulation capstone (seal 7c32d37; verdict TRIANGULATED).  Default: the
    pinned numerics.  ``{"live": true}`` recomputes running_E(8) on the cached ladder (instant)
    and re-reads the edges against it."""
    exp = _unco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the unco experiment is not live")
    live = bool(data.get("live", False))
    kw: dict = {}
    if live:
        from daemon import coco as C                           # lazy
        R = C.running_E(8)
        pts = {p["epoch"]: p for p in R["points"]}
        kw = {"floor8": pts[8]["floor_edge"], "e_mean16": pts[8]["E_mean"],
              "e_edge6": pts[6]["E_edge"], "e_edge7": pts[7]["E_edge"],
              "comb_deficit": C.COMB_DEFICIT_INF}
    out = unco.triangulate(**kw)
    out["live"] = live
    return out


def _horizon_singleton():
    """The live oxexp-horizon instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "horizon":
            return e
    return None


def _horizon_probe(name: str, data: dict):
    """The shared probe surface (oxexp-horizon): 404 when not live; unknown probe → 422 (graceful,
    never 500); UNSEALED until the probe's pre-registration commit lands its function."""
    exp = _horizon_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the horizon experiment is not live")
    live = bool((data or {}).get("live", False))
    try:
        return horizon.probe(name, live=live)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@app.post("/horizon/acceptance")
async def horizon_acceptance(data: dict):
    """THE GATE (oxexp-horizon) — the exact census (16 affine · 20 monotone · 5 both · 225
    both-class), the ANF spot identities, the fold arithmetic (¼ × 2 → ½), the pure-arithmetic
    stack emission, unco's laws + the ÷27 folds, the module constants, and the pinned-vs-live
    re-verification of every sealed read.  Includes the live zero-rules triple (rule 0 / rule 1 /
    rule 255).  Derived (not recorded)."""
    exp = _horizon_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the horizon experiment is not live")
    try:
        budget = int((data or {}).get("budget", 4096))
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="budget must be an integer")
    return {"acceptance": horizon.acceptance(), "census": horizon.gate_census(),
            "zero_rules": horizon.zero_rules(budget)}


@app.post("/horizon/impedance")
async def horizon_impedance(data: dict):
    """HZ-A — the impedance table (P1): interior par · surface ¼ · plane 4/3, each cell
    independently checked; conflation = KILLED.  Pinned once read; ``{"live": true}`` re-runs the
    cheap slices."""
    return _horizon_probe("impedance", data)


@app.post("/horizon/double-not")
async def horizon_double_not(data: dict):
    """HZ-B — the double NOT (P5+P6): −1 —NOT→ 0 —NOT→ +1 read from the membrane; ¼ per stroke;
    the fold at ½ (the collapse theorem); the book still balances."""
    return _horizon_probe("double-not", data)


@app.post("/horizon/carrier")
async def horizon_carrier(data: dict):
    """HZ-C — the carrier (P2): the gravity quantum (0, 0, −1) — O-dark, C-dark, E = −1; the
    signatures-only surface; the sealed mass candidate set (epoch-0 units, primary m = 1).
    Register-2 overlay ('photon') stated + audited, never asserted."""
    return _horizon_probe("carrier", data)


@app.post("/horizon/eight-zeros")
async def horizon_eight_zeros(data: dict):
    """HZ-D — the eight zeros: rule 0 = the non-referential linearity (0,0,0,0,0,0,0,0); rule 255
    its NOT-image; rule 1 = '1 = (0,0,0)' — the minimal confined existence (Z = 2); positive
    control: 110 must fail the null profile."""
    return _horizon_probe("eight-zeros", data)


@app.post("/horizon/ledger")
async def horizon_ledger(data: dict):
    """HZ-E — the ledger (P3+P4): the ¼ surprise inflow never overdrawn (E_edge < ¼, monotone to
    E∞); the being-effect = the E-account; the knowing-effect = grounded structure (the write-back
    ties)."""
    return _horizon_probe("ledger", data)


@app.post("/horizon/gate-memory")
async def horizon_gate_memory(data: dict):
    """HZ-F — gates → memory (P7): the exact 16/20/5/225 census joined to the measured marker sets
    (the E-band six; the migrating six); the affine plane closed to the existence band; the audit
    loop, A singular."""
    return _horizon_probe("gate-memory", data)


@app.post("/horizon/ledger-depth")
async def horizon_ledger_depth(data: dict):
    """HZ-H (campaign 2) — the ledger at depth: the contraction law to the bus, the inversion
    beyond it, the excursion spike, the snap-back; no-overdraw over all 19 rungs."""
    return _horizon_probe("ledger-depth", data)


@app.post("/horizon/circulation")
async def horizon_circulation(data: dict):
    """HZ-I (campaign 2) — the circulation asymmetry: the two-bit discriminant (front-feed
    without self-sustain), the mirror anatomy, the rotations, the direction."""
    return _horizon_probe("circulation", data)


@app.post("/horizon/three-nulls")
async def horizon_three_nulls(data: dict):
    """HZ-J (campaign 2) — the three eight-zero linearities: the modal nulls + the epoch
    involution table."""
    return _horizon_probe("three-nulls", data)


@app.post("/horizon/period-primes")
async def horizon_period_primes(data: dict):
    """HZ-K (campaign 2) — the primes: the period-prime census + the account probe."""
    return _horizon_probe("period-primes", data)


@app.post("/horizon/unnatural-census")
async def horizon_unnatural_census(data: dict):
    """HZ-L (campaign 3) — the unnatural census: U == the 110 family exactly; the outliers
    clean; the family window-stable; the prime refusal persistent at every horizon."""
    return _horizon_probe("unnatural-census", data)


@app.post("/horizon/transport-census")
async def horizon_transport_census(data: dict):
    """HZ-M (campaign 3) — the transport census: the necessity law (unit transport requires
    front-feed without self-sustain), the mirror closure, the velocity alphabet."""
    return _horizon_probe("transport-census", data)


@app.post("/horizon/assemble-second")
async def horizon_assemble_second(data: dict):
    """HZ-N (campaign 3) — the second assembly: the eleven standing edges folded, the ledger
    edge carried by HZ-H under supersession (HZ-E's kill on the record, not an edge)."""
    return _horizon_probe("assemble-second", data)


@app.post("/horizon/mathematician")
async def horizon_mathematician(data: dict):
    """HZ-O (campaign 4) — the mathematician's instrument: the deterministic perceptron over
    the 256 agreement-features; the acceptance identities (determinism, the triadic reach, the
    feature exactness)."""
    return _horizon_probe("mathematician", data)


@app.post("/horizon/five-components")
async def horizon_five_components(data: dict):
    """HZ-P (campaign 4) — the five components of the line's LDD: the unit; the capacity band =
    the beat (the band-pair); the dyadic/triadic residue shares; the both-confined net surprise."""
    return _horizon_probe("five-components", data)


@app.post("/horizon/interference")
async def horizon_interference(data: dict):
    """HZ-Q (campaign 4) — the mathematician's interference: natural vs both-confined per N;
    the repeaters 173/229; the (N+5)−2−3 account."""
    return _horizon_probe("interference", data)


@app.post("/horizon/spanning-gap")
async def horizon_spanning_gap(data: dict):
    """HZ-S (campaign 4) — the spanning tree & the structural gap: the 1:2:3:5 ladder at
    P = 256; the gap [1025, 1280); the P ∈ {128, 512} panels."""
    return _horizon_probe("spanning-gap", data)


@app.post("/horizon/postures")
async def horizon_postures(data: dict):
    """HZ-T (campaign 5) — the three postures at the re-origined zero: KNOW (frozen) /
    BELIEVE (continuing) / FAITH (zero-born) read THE GAP [1025, 1280]; the proximal-surprise
    cardinalities; the −0 sign candidate (HELD)."""
    return _horizon_probe("postures", data)


@app.post("/horizon/left-face")
async def horizon_left_face(data: dict):
    """HZ-U (campaign 5) — the left face −0 = 1 + P − N: the inversion 1 = (N, 0, P); the seam
    1281; the travelling gap (the faith learner's re-origined 1:2:3:5 ladder)."""
    return _horizon_probe("left-face", data)


@app.post("/horizon/assemble-left")
async def horizon_assemble_left(data: dict):
    """HZ-V (campaign 5) — the left-face assembly: the fold of HZ-T/HZ-U + the frames + the
    §0.8 right-face held frame into the diode's LEFT FACE; grammar ASSEMBLED / NOT-ASSEMBLED."""
    return _horizon_probe("assemble-left", data)


@app.post("/horizon/calibration")
async def horizon_calibration(data: dict):
    """HZ-W (campaign 6) — the calibration of '2': the N observer (half-born, frozen at 2048)
    vs the origin observer; the frontier read (2048, 2304]; the three-way decomposition."""
    return _horizon_probe("calibration", data)


@app.post("/horizon/specificity")
async def horizon_specificity(data: dict):
    """HZ-X (campaign 6) — the specificity of '2': the freeze-transport census over the
    origin-reach multiples {1536, 2048, 2560, 3072} (+ the declared 4096/8192 collapses)."""
    return _horizon_probe("specificity", data)


@app.post("/horizon/ingress")
async def horizon_ingress(data: dict):
    """HZ-Y (campaign 6) — the ingress: the '2'-graph read BACKWARD over the old gap (the +0
    approach); the diode ledger's four crossings; the diode closed."""
    return _horizon_probe("ingress", data)


@app.post("/horizon/external-history")
async def horizon_external_history(data: dict):
    """HZ-Z (campaign 7) — the external history: 2 = (((3−1)+1)−1) — the '3'-graph reads the
    '2' frontier; does the arrival path change the read (the graph-level attractor test)?"""
    return _horizon_probe("external-history", data)


@app.post("/horizon/interstitials")
async def horizon_interstitials(data: dict):
    """HZ-AA (campaign 7) — the seven interstitials: the chain (N−1):1:2:3:5:N:1:2 at N = 3
    as the integer address walk; the seven freeze-crossing legs incl. the ×5 column."""
    return _horizon_probe("interstitials", data)


@app.post("/horizon/resolution")
async def horizon_resolution(data: dict):
    """HZ-AB (campaign 7) — the resolution: the refused address (2560) read via an admitted
    history (the '3'-graph); the orientation fold — knowing oriented to being."""
    return _horizon_probe("resolution", data)


@app.post("/horizon/publish")
async def horizon_publish(data: dict):
    """HZ-EXT — the external anchor (oxexp-horizon): the campaign-1 dataset to CKAN — live when
    OOI_CKAN_* is set, the dummy-node fallback otherwise; never raises.  '2 locks 1': the second
    lock is the immutable external record."""
    exp = _horizon_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the horizon experiment is not live")
    rows = horizon.artifact_rows()
    summary = ckan_publish.publish_horizon(
        exp.experiment_id, exp.slug, rows,
        title="OOI — The Horizon Hypothesis (oxexp-horizon, campaigns 1–7)",
        meta={"seals_campaign_1": ["6ac1100", "600bac4", "ffd8301", "f80a54b", "32dfb0e",
                                   "78af1f8", "a217edd"],
              "seals_campaign_2": ["e698983", "fb677af", "f9ced99", "0f89d56"],
              "seals_campaign_3": ["2764093", "cad16e7", "d141932"],
              "seals_campaign_4": ["72c2da6", "a01bc9a", "9db6627", "ab58d1e", "33dde28"],
              "seals_campaign_5": ["9be5953", "07c1c5f", "7c06f4f"],
              "seals_campaign_6": ["6fdd45b", "a64db9f", "8a2f139"],
              "seals_campaign_7": ["5d1e7fa", "14ebf0f", "ef43146"],
              "grammar_seal": "f0b8f70", "tests": "60/60",
              "verdict": ("campaign 1: HZ-G OPEN-EDGE; campaign 2 (PRECEDENCE): H/I/J "
                          "CONFIRMED · K PARTIAL; campaign 3 (REFINEMENT): L/M KILLED as "
                          "sealed (the discoveries held) · N ASSEMBLED — the read closes "
                          "WHOLE; campaign 4 (THE MATHEMATICIAN): O REJECTED→O′ ACCEPTED "
                          "(the 2/7 double-ambiguity) · P KILLED by 0.006 (the heart ¼ HELD "
                          "at 0.24438; the empty-graph quantum) · Q KILLED (ZERO rescues on "
                          "primes) · S CONFIRMED (the surprise emerges in the structural "
                          "gap, scale-bounded); campaign 5 (THE INVERTED ORIGIN): T KILLED "
                          "(the frozen graph collides — the knowing lives in the correcting; "
                          "faith's ¼ EXACT; the sign flips with the origin) · U KILLED (the "
                          "gap does not travel; the exact-tie −0 at the 4′-slot) · V "
                          "ASSEMBLED (the left face pinned whole — the diode's left side "
                          "for campaign 6); campaign 6 (THE INGRESS): W CONFIRMED (the N "
                          "observer transports at the extended observer's EXACT count — "
                          "'2's payload wholly the (N/2, N] span) · X KILLED (the admitting "
                          "set {3/2, 2, 3}; the unnatural 5/2 refuses) · Y CONFIRMED (the "
                          "+0 admits — THE DIODE CLOSED; the all-composite mechanism: what "
                          "crosses is the non-differentiated 0); campaign 7 (THE "
                          "RESOLUTION): Z CONFIRMED (the history WASHES — 2-via-3 = "
                          "2-direct = 33 EXACT; the attractor GRAPH-LEVEL) · AA CONFIRMED "
                          "(the seven interstitials split 4/7 : 3/7; the ×5 column fires at "
                          "168 — the fate is the SOURCE's) · AB CONFIRMED (the refused "
                          "address resolves via the history — 34 = the prime count; knowing "
                          "oriented to being) — the first all-CONFIRMED campaign")})
    return {"published": summary, "rows": len(rows)}


@app.post("/horizon/assemble")
async def horizon_assemble(data: dict):
    """HZ-G — the assembly (the capstone): the fold of HZ-A..F into the horizon read; verdict
    grammar ASSEMBLED / OPEN-EDGE / KILLED.  Records one row per read."""
    out = _horizon_probe("assemble", data)
    exp = _horizon_singleton()
    if exp is not None and out.get("status") != "UNSEALED":
        record = horizon.record_for(exp.filled, out)
        ok, err = exp.submit(record)
        if not ok:
            raise HTTPException(status_code=400, detail=err)
        _persist_state()
        out = {**out, "recorded": True, "seq": record["seq"], "filled": exp.filled}
    return out


def _coco_singleton():
    """The live oxexp-coco instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "coco":
            return e
    return None


@app.post("/coco/cool")
async def coco_cool(data: dict):
    """B1: the COOLING / gravity-emergence curve — as the resolution budget grows the back-propagating
    confinements come into reach and the origin's structure is verified (the FDV); the temperature cools
    from 1 (hot) toward E (the permanent [EXO] residual, never crossed). Records the sweep."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    d = data or {}
    bm = int(exp.settings.get("budget_max", 65536) or 65536)
    budgets = d.get("budgets")
    if budgets in (None, ""):
        budgets = None
    else:
        try:
            budgets = [int(x) for x in budgets]
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="budgets must be a list of integers")
        if not (2 <= len(budgets) <= 10) or any(x < 1024 or x > bm for x in budgets):
            raise HTTPException(status_code=422, detail=f"give 2..10 budgets in [1024, {bm}]")
    out = coco.cool(budgets=budgets)
    record = coco.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "cool": out}


@app.post("/coco/residual-test")
async def coco_residual_test(data: dict):
    """B1: the falsifiable check — is the origin overshoot (~20.24, the un-cooled 'fast delta') one un-cooled
    5-beat moment-cell? Compares the overshoot (being·rate frame) to the moment-cell (catches frame). Derived
    (not recorded); HELD open (cross-frame → flagged coincidence). NOTE: builds the channel grid (~60s)."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    out = coco.residual_cell_test()
    return {"residual_test": out}


@app.post("/coco/holography")
async def coco_holography(data: dict):
    """B1 addendum: the Koch / holographic selection probe — capacity vs the ADMISSIBLE perimeter of the
    grid shape (equal-bulk families + mirrored pairs), the exact screens chain (horizon(k) = being(k+1) —
    'via epoch 1'), the cooling compounding (harmonic, not Koch-geometric), and the Koch-generator ↔
    beat-constant correspondence. Derived (not recorded). NOTE: first call builds the 8-channel orthogonal
    pool + the ladder (~1–2 min), then cached."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    out = coco.holography()
    return {"holography": out}


@app.post("/coco/boot-comb")
async def coco_boot_comb(data: dict):
    """M4 first measurements: the boot table (4@42 · 8@84 · 16@168; #15 at 147) + the quad comb (period
    P = D/(D−T), DERIVED from 1 = O+C+E; the 1/64 bit-miss) + the E near-identity status. Derived (not
    recorded). NOTE: runs the baseline instrument at the given laps (~1 min at 32768)."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    d = data or {}
    try:
        laps = int(d.get("laps", 32768) if d.get("laps") not in (None, "") else 32768)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="laps must be an integer")
    if laps < 4096 or laps > 131072:
        raise HTTPException(status_code=422, detail="laps must be in [4096, 131072]")
    out = coco.boot_comb(laps=laps)
    return {"boot_comb": out}


@app.post("/coco/running-e")
async def coco_running_e(data: dict):
    """Approach E (§8.4): the RUNNING of E across observation windows — E_edge(w) climbing from 0 (the 2^8
    origin window) to E∞ = 144/815 (the triad-set closed form), ×1/8 per triad step (exact interior; the
    deep triad carries the macro-±); E_mean(w) = the lagging operational read (0.173345 at 2^16). k_max
    9..11 extends to the FOURTH triad — the 12-rung 0–11 pro-causal span (~minutes first time, then
    cached; the screens chain holds exact through rung 11). Derived (not recorded)."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    d = data or {}
    try:
        k_max = int(d.get("k_max", 8) if d.get("k_max") not in (None, "") else 8)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="k_max must be an integer")
    if k_max < 3 or k_max > 11:
        raise HTTPException(status_code=422, detail="k_max must be in [3, 11]")
    out = coco.running_E(k_max=k_max)
    return {"running_e": out}


@app.post("/coco/freeze")
async def coco_freeze(data: dict):
    """B2 — the FREEZE side (design doc §10): the order parameter (split-half reliability) against every
    candidate axis, adjudicated. Measured: NO transition in budget (a smooth consolidation with no
    constant per-octave law — the Koch-2/3 flag killed) and NO front in time (the boot is invisible);
    the transition lives in OBSERVATION SCALE — the melt-edge valley ~1.5–5 beats, frozen at ~2
    moment-cells ('2 locks 1': each split-half holds one full cell), budget-invariant; the channel's
    capacity peak sits in the melt-edge exit band. Derived (not recorded). ~40–60 s on first call."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    d = data or {}
    try:
        laps = int(d.get("laps", 4096) if d.get("laps") not in (None, "") else 4096)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="laps must be an integer")
    if laps < 2048 or laps > 16384:
        raise HTTPException(status_code=422, detail="laps must be in [2048, 16384]")
    out = coco.freeze(laps=laps)
    return {"freeze": out}


@app.post("/coco/melt")
async def coco_melt(data: dict):
    """B2 — the MELT side (§10): the pair {base, δ} pocket map per observation scale w ∈ {8, 16, 32} +
    the budget persistence of the w=16 pockets (2048 → 8192). Measured: the pockets are
    SCALE-RESONANCES (the w=8 and w=16 sets are disjoint — a pocket is where the pair's beat cadence
    matches the window) and persist or DEEPEN with budget at fixed scale — un-freezable by budget: the
    noise axis is a geometry, not a temperature. Derived (not recorded)."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    d = data or {}
    try:
        laps = int(d.get("laps", 2048) if d.get("laps") not in (None, "") else 2048)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="laps must be an integer")
    if laps < 1024 or laps > 8192:
        raise HTTPException(status_code=422, detail="laps must be in [1024, 8192]")
    out = coco.melt(laps=laps)
    return {"melt": out}


@app.post("/coco/binding-well")
async def coco_binding_well(data: dict):
    """B3 — the binding well (design doc §11): displace the 0.5 member of the locked trio and read the
    joint grid per position. Measured: the landscape is TERRACED — shelves bounded by TWO KINDS of
    crack: LOCK (phase-alignment with the base — PR collapses, ticks go blind, reliability intact) and
    MELT (the B2 pairwise resonance — reliability dies). The melted control has no basin (displacement
    frees it). Derived (not recorded). ~30–60 s on first call (signals cached)."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    d = data or {}
    try:
        laps = int(d.get("laps", 2048) if d.get("laps") not in (None, "") else 2048)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="laps must be an integer")
    if laps < 1024 or laps > 8192:
        raise HTTPException(status_code=422, detail="laps must be in [1024, 8192]")
    out = coco.binding_well(laps=laps)
    return {"binding_well": out}


@app.post("/coco/fdv-chain")
async def coco_fdv_chain(data: dict):
    """B3 — the verification ledger (§11): the ZERO-SLIP chain (horizon(k−1) = being(k), exact at every
    interior rung — FDV costs nothing down the chain), the origin's inverse dividend (verified only by
    the 6-confinement return at ×256 its own window, still keeping E), and the TWO PLANES
    (verifiability rises with budget; the tick-scale order parameter is flat). Derived (not recorded)."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    out = coco.fdv_chain()
    return {"fdv_chain": out}


@app.post("/coco/diode-bond")
async def coco_diode_bond(data: dict):
    """B4 — the confined 2-terminal (design doc §12): the pair {base, s} at every separation — the
    independence deficit 2−PR (never zero: no free color; floor ~0.012), the LOCK/MELT walls on
    interleaved ~0.3 combs (flagged, held), and the BASE-ANCHORED diode (the detuned clock leads the
    origin at catch scale, asym ≈ −0.12 consistent; off-base pairs carry none). Derived (not
    recorded)."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    d = data or {}
    try:
        laps = int(d.get("laps", 2048) if d.get("laps") not in (None, "") else 2048)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="laps must be an integer")
    if laps < 1024 or laps > 8192:
        raise HTTPException(status_code=422, detail="laps must be in [1024, 8192]")
    out = coco.diode_bond(laps=laps)
    return {"diode_bond": out}


@app.post("/coco/bundle-kinematics")
async def coco_bundle_kinematics(data: dict):
    """B4 — bundle kinematics (§12): the relation-space motion of three trios (locked / shelf-top /
    melted). Measured: NO rigid translation (common mode never dominates); the bound bundle is PINNED
    (~10× quieter than the melted control); the orbit signature is budget-invariant, the bound orbit at
    half the melted frequency (anti-node vs node at lag 4). Derived (not recorded)."""
    exp = _coco_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the coco experiment is not live")
    d = data or {}
    try:
        laps = int(d.get("laps", 4096) if d.get("laps") not in (None, "") else 4096)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="laps must be an integer")
    if laps < 2048 or laps > 8192:
        raise HTTPException(status_code=422, detail="laps must be in [2048, 8192]")
    out = coco.bundle_kinematics(laps=laps)
    return {"bundle_kinematics": out}


@app.get("/coco/data")
async def coco_data():
    exp = _coco_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


def _rule_space_singleton():
    """The live oxexp-rule-space instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "rule-space":
            return e
    return None


def _rs_params(d: dict, exp) -> tuple:
    """Validate the shared rule-space params (budget, seed, salt) → 422 on bad input."""
    bm = int(exp.settings.get("budget_max", 16384) or 16384)
    try:
        budget = int(d.get("budget", 4096) if d.get("budget") not in (None, "") else 4096)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="budget must be an integer")
    if budget < 64 or budget > bm:
        raise HTTPException(status_code=422, detail=f"budget must be in [64, {bm}]")
    seed = d.get("seed") or "single"
    if seed not in ("single", "vacuum"):
        raise HTTPException(status_code=422, detail="seed must be 'single' or 'vacuum'")
    salt = str(d.get("salt") or "")[:64]
    return budget, seed, salt


@app.post("/rule-space/run")
async def rule_space_run(data: dict):
    """HR-III Phase A: one caused evaluation of one rule on the 84-ring — the battery + the spacetime
    strip for the viewer. Derived (not recorded); deterministic in (rule, seed, budget)."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    d = data or {}
    try:
        rule = int(d.get("rule", 110) if d.get("rule") not in (None, "") else 110)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rule must be an integer")
    if rule < 0 or rule > 255:
        raise HTTPException(status_code=422, detail="rule must be in [0, 255]")
    budget, seed, salt = _rs_params(d, exp)
    out = rule_space.run_rule(rule, budget=budget, seed=seed, salt=salt, keep_rows=256)
    return {"run": out}


@app.post("/rule-space/sweep")
async def rule_space_sweep(data: dict):
    """HR-III Phase A: the spectrum — the battery over all 256 rules (or a given list), ranked by
    capacity; the calibration ladder + the H1/H2 verdicts (reported, never asserted). RECORDS the sweep."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    d = data or {}
    budget, seed, salt = _rs_params(d, exp)
    rules = d.get("rules")
    if rules in (None, ""):
        rules = None
    else:
        try:
            rules = [int(x) for x in rules]
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="rules must be a list of integers")
        if not (1 <= len(rules) <= 256) or any(x < 0 or x > 255 for x in rules):
            raise HTTPException(status_code=422, detail="rules must be 1..256 values in [0, 255]")
    out = rule_space.sweep(budget=budget, seed=seed, salt=salt, rules=rules)
    record = rule_space.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "sweep": out}


@app.post("/rule-space/h7")
async def rule_space_h7(data: dict):
    """HR-III Phase A: the window relativity of classification — one rule read at a ladder of budgets
    (H7: the class is a reading at a window). Derived (not recorded)."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    d = data or {}
    try:
        rule = int(d.get("rule", 110) if d.get("rule") not in (None, "") else 110)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rule must be an integer")
    if rule < 0 or rule > 255:
        raise HTTPException(status_code=422, detail="rule must be in [0, 255]")
    bm = int(exp.settings.get("budget_max", 16384) or 16384)
    budgets = [b for b in (256, 512, 1024, 2048, 4096, 8192) if b <= bm]
    out = rule_space.h7_probe(rule, budgets=budgets)
    return {"h7": out}


@app.post("/rule-space/classes")
async def rule_space_classes(data: dict):
    """HR-III Phase B: the 88 true units — the mirror-group census with per-class capacity coherence
    (measured, not assumed: the single-'1' seed is mirror-symmetric but not complement-symmetric).
    Derived (not recorded)."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    d = data or {}
    budget, seed, salt = _rs_params(d, exp)
    out = rule_space.classes(budget=budget, seed=seed, salt=salt)
    return {"classes": out}


@app.post("/rule-space/diode")
async def rule_space_diode(data: dict):
    """HR-III Phase B: the dual-observer diode run — A = the rule, B = a mirror-group partner
    ('complement' = the diode, 'mirror', 'mc', 'delta' = the in-plane co-operable, or an explicit rule
    number = a true externality). Returns the exact-conjugacy check, the differential (gap) battery, and
    the H8 directional MI asymmetry. Derived (not recorded)."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    d = data or {}
    try:
        rule = int(d.get("rule", 110) if d.get("rule") not in (None, "") else 110)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rule must be an integer")
    if rule < 0 or rule > 255:
        raise HTTPException(status_code=422, detail="rule must be in [0, 255]")
    partner = d.get("partner", "complement")
    if partner not in ("complement", "mirror", "mc", "delta"):
        try:
            partner = int(partner)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="partner must be complement|mirror|mc|delta or a rule number")
        if partner < 0 or partner > 255:
            raise HTTPException(status_code=422, detail="partner rule must be in [0, 255]")
    try:
        delta = int(d.get("delta", 7) if d.get("delta") not in (None, "") else 7)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="delta must be an integer")
    if delta < 0 or delta > 4096:
        raise HTTPException(status_code=422, detail="delta must be in [0, 4096]")
    budget, seed, salt = _rs_params(d, exp)
    out = rule_space.diode(rule, partner=partner, budget=budget, seed=seed, salt=salt, delta=delta)
    return {"diode": out}


@app.post("/rule-space/ether")
async def rule_space_ether(data: dict):
    """HR-III Phase C: the ether clock — the settled orbit's layered symmetry (quasi-period × ring
    closure; 110: 630 = 90 × 7), the capacity decomposition, the defect field + drift alphabet. Derived."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    d = data or {}
    try:
        rule = int(d.get("rule", 110) if d.get("rule") not in (None, "") else 110)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rule must be an integer")
    if rule < 0 or rule > 255:
        raise HTTPException(status_code=422, detail="rule must be in [0, 255]")
    budget, seed, salt = _rs_params(d, exp)
    out = rule_space.ether(rule, budget=budget, seed=seed, salt=salt)
    return {"ether": out}


@app.post("/rule-space/perimeter")
async def rule_space_perimeter(data: dict):
    """HR-III Phase C: the admissible-perimeter law in rule space (H5) — the N×K equal-bulk families on
    spaced probe streams; foam-gated by settledness. Derived."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    d = data or {}
    try:
        rule = int(d.get("rule", 110) if d.get("rule") not in (None, "") else 110)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="rule must be an integer")
    if rule < 0 or rule > 255:
        raise HTTPException(status_code=422, detail="rule must be in [0, 255]")
    budget, seed, salt = _rs_params(d, exp)
    out = rule_space.perimeter_law(rule, budget=budget, seed=seed, salt=salt)
    return {"perimeter": out}


@app.post("/rule-space/migration")
async def rule_space_migration(data: dict):
    """HR-III Phase C: the H7 migration census over all 256 — each rule's reading (frozen/band/foam) per
    budget; the migrators are the rules whose class changes with the window. Derived (~seconds)."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    bm = int(exp.settings.get("budget_max", 16384) or 16384)
    budgets = [b for b in (256, 512, 1024, 2048, 4096, 8192) if b <= bm]
    out = rule_space.migration(budgets=budgets)
    return {"migration": out}


@app.post("/rule-space/e-band")
async def rule_space_e_band(data: dict):
    """HR-III Phase D: the E-band (H6) + the impedance — per rule the marginal window w*, the marginal
    residual E* = τ/w*, and Z = horizon/capacity. Measured: the E-band [0.17, 0.25] isolates the 110
    family at E* ≈ ¼ (+ the {163, 177} pair). Derived (~seconds)."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    bm = int(exp.settings.get("budget_max", 16384) or 16384)
    budgets = [b for b in (256, 512, 1024, 2048, 4096, 8192) if b <= bm]
    out = rule_space.e_band(budgets=budgets)
    return {"e_band": out}


@app.post("/rule-space/publish")
async def rule_space_publish(data: dict):
    """HR-III Phase D: the reproducible artifact — the 256-rule E-band/impedance dataset published to
    CKAN (live when OOI_CKAN_* is configured; otherwise the simulated dummy-node push)."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    bm = int(exp.settings.get("budget_max", 16384) or 16384)
    budgets = [b for b in (256, 512, 1024, 2048, 4096, 8192) if b <= bm]
    eb = rule_space.e_band(budgets=budgets)
    rows = rule_space.artifact_rows(eb)
    summary = ckan_publish.publish_rule_space(
        exp.experiment_id, exp.slug, rows,
        title="Holographic Relativity III — the Rule Space (E-band + impedance)",
        meta={"budgets": eb["budgets"], "seed": eb["seed"], "counts": eb["counts"],
              "e_band_rules": eb["e_band_rules"], "verdict_h6": eb["verdict_h6"]})
    return {"status": "published", "count": len(rows), "ckan": summary,
            "e_band_rules": eb["e_band_rules"], "verdict_h6": eb["verdict_h6"],
            "impedance": eb["impedance"]}


@app.post("/rule-space/trust-ladder")
async def rule_space_trust_ladder(data: dict):
    """HR-III Phase E: the trust-ladder ensemble — three 0.75-plane automata (rule 110) on the beat, the
    accounting engine per peer (predict → observe → reconcile; miss → write-back; failed FDV → E-mark),
    four policies × {honest, defector} + the A-delegation stress test; the H9–H12 verdicts. Derived."""
    exp = _rule_space_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the rule-space experiment is not live")
    d = data or {}
    try:
        beats = int(d.get("beats", 1024) if d.get("beats") not in (None, "") else 1024)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="beats must be an integer")
    if beats < 128 or beats > 8192:
        raise HTTPException(status_code=422, detail="beats must be in [128, 8192]")
    out = rule_space.trust_ladder(beats=beats)
    return {"trust_ladder": out}


@app.get("/rule-space/data")
async def rule_space_data():
    exp = _rule_space_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


# ---------------------------------------------------------------------------
# CONTRIB: effect-variant (starl3n) — the Effect Variant / the Fourth-Wall Test.
# The engine is reached THROUGH the plugin (self-containment: it lives inside the
# contrib folder, never in daemon/). Not part of OOI canon — the manifest carries
# the provenance block; the page carries the contrib banner.
# ---------------------------------------------------------------------------

def _effect_variant_singleton():
    """The live contrib effect-variant instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "effect-variant":
            return e
    return None


def _effect_variant_engine():
    import experiments as _exps
    cls = _exps.get("effect-variant")
    return getattr(cls, "ENGINE", None) if cls else None


@app.post("/contrib/effect-variant/primitive")
async def contrib_effect_variant_primitive(data: dict):
    """CONTRIB W0 — the effect primitive: both given configurations exactly (the inverted P values,
    the crossings, the x = 5/3 landing, the 99/100 ray intersection, the weight-2 necklace, the
    (1/3)(3/4) = 1/4 identity). Derived (not recorded)."""
    exp = _effect_variant_singleton()
    eng = _effect_variant_engine()
    if exp is None or eng is None:
        raise HTTPException(status_code=404, detail="the effect-variant contrib experiment is not live")
    return {"primitive": eng.primitive(), "contrib": exp.plugin.contrib_manifest()}


@app.post("/contrib/effect-variant/cascade")
async def contrib_effect_variant_cascade(data: dict):
    """CONTRIB W1 — the walled cascades against their own recurrence. config='effect' = THE FOURTH
    WALL (the boot ledger +1,+1,−2 net zero; the one-state lag; the denied 05 = the origin's own
    row); config='compact' = THE THIRD WALL of the thick present (conservation exact at every
    state; the single held C bit at 01; the denied next = the origin's 03). Both RECORDED."""
    exp = _effect_variant_singleton()
    eng = _effect_variant_engine()
    if exp is None or eng is None:
        raise HTTPException(status_code=404, detail="the effect-variant contrib experiment is not live")
    d = data or {}
    config = str(d.get("config", "effect") or "effect")
    if config not in ("effect", "compact"):
        raise HTTPException(status_code=422, detail="config must be 'effect' or 'compact'")
    out = eng.cascade(config)
    record = eng.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        record = None                          # duplicate seq etc. — the readout still returns
    return {"cascade": out, "record": record, "contrib": exp.plugin.contrib_manifest()}


@app.post("/contrib/effect-variant/publish")
async def contrib_effect_variant_publish(data: dict):
    """CONTRIB — publish the recorded cascade runs as a `contrib_dataset` (contributor attributed;
    live-push when configured, else the dummy node). Never raises."""
    exp = _effect_variant_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the effect-variant contrib experiment is not live")
    from daemon import ckan_publish
    rows = list(exp.records.values())
    summary = ckan_publish.publish_contrib(
        exp.experiment_id, exp.slug, rows, contributor=exp.plugin.contributor,
        title="The Effect Variant — the Fourth-Wall Test (contrib · starl3n)",
        meta={"phases": "W0+W1", "provenance": exp.plugin.provenance})
    return {"publish": summary, "count": len(rows)}


@app.get("/contrib/effect-variant/data")
async def contrib_effect_variant_data():
    exp = _effect_variant_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": [], "contrib": None}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values()), "contrib": exp.plugin.contrib_manifest()}


def _channel_singleton():
    """The live oxexp-channel instance (a platform singleton), or None."""
    for e in experiment_registry.active():
        if e.slug == "channel":
            return e
    return None


@app.post("/channel/sweep")
async def channel_sweep(data: dict):
    """The being-channel capacity band C(r) at an observation budget: per-rate C, the peak, the band, and the
    indifference / foam edges. Records one row. NOTE: the first call builds + caches the being grid (~60s)."""
    exp = _channel_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the channel experiment is not live")
    d = data or {}
    bm = int(exp.settings.get("budget_max", 262144) or 262144)
    try:
        budget = int(d.get("budget", 1024) if d.get("budget") not in (None, "") else 1024)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="budget must be an integer")
    if budget < 256 or budget > bm:
        raise HTTPException(status_code=422, detail=f"budget must be in [256, {bm}]")
    out = channel_eng.sweep(budget=budget)
    record = channel_eng.record_for(exp.filled, out)
    ok, err = exp.submit(record)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    _persist_state()
    return {"status": "recorded", "seq": record["seq"], "filled": exp.filled, "run": out}


@app.post("/channel/budget-sweep")
async def channel_budget_sweep(data: dict):
    """The optimum (peak) rate as a function of the observation budget — the window relativity
    (optimum ~ 2^8/budget). A DERIVED view — not recorded. Reuses the cached grid."""
    exp = _channel_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the channel experiment is not live")
    d = data or {}
    budgets = d.get("budgets")
    if budgets in (None, ""):
        budgets = None
    else:
        try:
            budgets = [int(b) for b in budgets]
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="budgets must be a list of integers")
    out = channel_eng.budget_sweep(budgets=budgets)
    return {"budget_sweep": out}


@app.post("/channel/co-construct")
async def channel_co_construct(data: dict):
    """Phase 2: N instruments (quad-slips at the given detunes) — the pairwise correlation matrix, the
    effective number of INDEPENDENT channels (participation ratio), and the joint-capacity factor. Derived
    (not recorded). NOTE: the first call runs the quad-slip instruments (~a few s each)."""
    exp = _channel_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the channel experiment is not live")
    d = data or {}
    detunes = d.get("detunes")
    if detunes in (None, ""):
        detunes = None
    else:
        try:
            detunes = [float(x) for x in detunes]
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="detunes must be a list of numbers")
        if not (2 <= len(detunes) <= 6):
            raise HTTPException(status_code=422, detail="give 2..6 detunes")
    out = channel_eng.co_construct(detunes=detunes)
    return {"co_construct": out}


@app.post("/channel/orthogonality-sweep")
async def channel_orthogonality_sweep(data: dict):
    """Phase 2: sweep a 2nd instrument's detune against a fixed 1st — the correlation → 0 and the effective
    channels → 2 as the time-rate decorrelates them (the capacity attractor). Derived (not recorded)."""
    exp = _channel_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the channel experiment is not live")
    d = data or {}
    try:
        n = int(d.get("n", 12) if d.get("n") not in (None, "") else 12)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="n must be an integer")
    if n < 3 or n > 40:
        raise HTTPException(status_code=422, detail="n must be in [3, 40]")
    out = channel_eng.orthogonality_sweep(n=n)
    return {"orthogonality_sweep": out}


@app.post("/channel/grid")
async def channel_grid(data: dict):
    """Phase 2b: the EPISTEMIC GRID — tile a run into K ticks (moments) and read, per tick, the effective
    INDEPENDENT channels (PR) over that window: the per-tick lattice, the blind (locked) moments, and the
    grid capacity. Derived (not recorded). NOTE: the first call builds the 2048-lap clock signals (~a few s
    each, then cached)."""
    exp = _channel_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the channel experiment is not live")
    d = data or {}
    detunes = d.get("detunes")
    if detunes in (None, ""):
        detunes = None
    else:
        try:
            detunes = [float(x) for x in detunes]
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="detunes must be a list of numbers")
        if not (2 <= len(detunes) <= 6):
            raise HTTPException(status_code=422, detail="give 2..6 detunes")
    try:
        ticks = int(d.get("ticks", 8) if d.get("ticks") not in (None, "") else 8)
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="ticks must be an integer")
    if ticks < 2 or ticks > 40:
        raise HTTPException(status_code=422, detail="ticks must be in [2, 40]")
    out = channel_eng.grid(detunes=detunes, ticks=ticks)
    return {"grid": out}


@app.post("/channel/grid-sweep")
async def channel_grid_sweep(data: dict):
    """Phase 2b: the capacity BAND over the grid resolution K — the observation-window relativity of the
    lattice (a peak K* = the optimal resolution). Derived (not recorded)."""
    exp = _channel_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the channel experiment is not live")
    d = data or {}
    detunes = d.get("detunes")
    if detunes in (None, ""):
        detunes = None
    else:
        try:
            detunes = [float(x) for x in detunes]
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="detunes must be a list of numbers")
        if not (2 <= len(detunes) <= 6):
            raise HTTPException(status_code=422, detail="give 2..6 detunes")
    out = channel_eng.grid_resolution_sweep(detunes=detunes)
    return {"grid_sweep": out}


@app.post("/channel/slot-scaling")
async def channel_slot_scaling(data: dict):
    """Phase 2b: does the grid LOCK to a fixed slot count or GROW with the run length? For each run length
    (laps) find the peak resolution and count the open slots — the extensive/intensive scaling + the moment
    width. Derived (not recorded). NOTE: builds clock signals at several run lengths (the largest ~tens of s)."""
    exp = _channel_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the channel experiment is not live")
    d = data or {}
    laps_list = d.get("laps_list")
    if laps_list in (None, ""):
        laps_list = None
    else:
        try:
            laps_list = [int(x) for x in laps_list]
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="laps_list must be a list of integers")
        if not (2 <= len(laps_list) <= 6) or any(x < 256 or x > 8192 for x in laps_list):
            raise HTTPException(status_code=422, detail="give 2..6 laps in [256, 8192]")
    out = channel_eng.slot_scaling(laps_list=laps_list)
    return {"slot_scaling": out}


@app.post("/channel/confinement")
async def channel_confinement(data: dict):
    """Phase 2b: the space × time confinement surface — capacity over N independent channels (space) × moments
    (time). Resolving N channels demands a coherence window that grows super-linearly with N, so at fixed
    budget the moments shrink (window × K ≈ L). Reports the conserved product + the max-capacity time:space
    ratio. Derived (not recorded). NOTE: builds the orthogonal-detune pool (~tens of s, then cached)."""
    exp = _channel_singleton()
    if exp is None:
        raise HTTPException(status_code=404, detail="the channel experiment is not live")
    d = data or {}
    space_list = d.get("space_list")
    if space_list in (None, ""):
        space_list = None
    else:
        try:
            space_list = [int(x) for x in space_list]
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="space_list must be a list of integers")
        if not (2 <= len(space_list) <= 7) or any(x < 2 or x > 8 for x in space_list):
            raise HTTPException(status_code=422, detail="give 2..7 channel counts in [2, 8]")
    out = channel_eng.confinement(space_list=space_list)
    return {"confinement": out}


@app.get("/channel/data")
async def channel_data():
    exp = _channel_singleton()
    if exp is None:
        return {"experiment_id": None, "filled": 0, "runs": []}
    return {"experiment_id": exp.experiment_id, "filled": exp.filled,
            "runs": list(exp.records.values())}


@app.post("/experiments/{experiment_id}/potentiate")
async def experiment_potentiate(experiment_id: str, data: dict):
    """Grow a hypothesis result into KNOWLEDGE (oxexp-causal-set, Ring 3 — the OPERATE side).

    The counterpart to /compute: it POTENTIATES the operands (real unit-interval VDF work — the
    active substrate, B) and re-resolves over the grown lineage, so the result is an admissible
    *statement of state* (knowledge), not a hypothesis.  Pure grounding — it does not re-record
    the op or advance the cycle (that was /compute's job); it returns the admitted claim.

    For a **causal_history** experiment this re-grounds the trust lineage (trust-decay): it re-runs
    the head op's VDF (the forced GROW cost) and marks a fresh grounding boundary, resetting the
    strike budget — the escape from an `expired` trust state back to `verified`."""
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    if exp.slug == "causal_history":               # trust-decay: re-ground the lineage (reset budget)
        return _reground_history(exp)
    if exp.slug != "causal_set":
        raise HTTPException(status_code=400, detail="not a causal_set or causal_history experiment")
    operator, operands = _causal_op_inputs(exp, data)
    try:
        admitted = causal_alu.resolve_admitted(operator, operands)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {
        "status": "potentiated",
        "operator": admitted.operator, "operands": operands,
        "value": admitted.value, "regime": admitted.regime,
        "claim": {
            "address": admitted.address,
            "state": admitted.state,                         # "state" — grown knowledge
            "witness": admitted.witness,
            "admissible": causal_alu.admit(admitted),         # True (a grown state)
            "type": causal_alu.knowledge_type(admitted),     # Ring 4: knowledge|conjecture
            "slip": signature.slip_of_value(admitted.value),   # per-op decoherence reading (observe-only)
        },
    }


@app.get("/experiments/{experiment_id}/signature")
async def experiment_signature(experiment_id: str, rng: int = 8):
    """The substrate's measured SIGNATURE (oxexp-causal-set) — the survey live in the apparatus:
    the regime census, the proof-of-linearity + the 110+22 determinism horizon, the 18:7:2 /27
    partition + 13/27 slip, and the bare-witness-vs-claim-address equivocation.  Read-only +
    deterministic (the fast inner loop); each declared a-priori expectation is reported with its
    measured SLIP, so the evidence is legible."""
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    if exp.slug != "causal_set":
        raise HTTPException(status_code=400, detail="not a causal_set experiment")
    return signature.run(max(2, min(int(rng), 24)))            # bound the sweep (stays interactive)


# ---------------------------------------------------------------------------
# Causal History — the accreted topology (oxexp-causal-history, Alpha 10)
# ---------------------------------------------------------------------------
# PUBLIC read (reached via the dashboard /history-data proxy): the addressed,
# drag-weighted causal poset grown from a paired Causal ALU's work.

@app.get("/experiments/{experiment_id}/history")
async def experiment_history(experiment_id: str):
    """The accreted causal-history topology — addressed nodes for the /history viewer."""
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    if exp.slug != "causal_history":
        raise HTTPException(status_code=400, detail="not a causal_history experiment")
    nodes = causal_history.ordered_nodes(exp.records)
    return {
        "experiment_id": exp.experiment_id,
        "source": exp.settings.get("source"),
        "bound": exp.settings.get("bound"),
        "filled": exp.filled,
        "cycle_complete": exp.cycle_complete,
        "nodes": nodes,
        # the lineage's live trust state under the granted decay_coefficient (trust-decay engine);
        # measured over the results since the last re-grounding (re-potentiate resets the budget)
        "trust": trust_decay.lineage_trust(trust_decay.results_since_grounding(nodes),
                                           exp.settings.get("decay_coefficient")),
    }


@app.post("/experiments/{experiment_id}/verify")
async def experiment_verify(experiment_id: str, data: dict):
    """Fast Delta Verification (Alpha 10, oxexp-causal-history Phase 2) — verify a
    claimed node by relational re-arrival against the agreed causal-history memory.
    The cheap OPERATE path: O(one hash), never recomputes the PoW.  Body carries the
    claimed `{op_ref, result, remainder, witness, address, causal_parents?}`."""
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    if exp.slug != "causal_history":
        raise HTTPException(status_code=400, detail="not a causal_history experiment")
    history = causal_history.ordered_nodes(exp.records)
    out = causal_history.verify_delta(history, data or {})
    # ontological distance of the (agreed) address from genesis = its cumulative impedance
    imp = {n["address"]: n["impedance"] for n in history}
    out["distance_from_genesis"] = imp.get((data or {}).get("address"))
    # the lineage's live trust state under the granted decay_coefficient (trust-decay engine)
    out["trust"] = trust_decay.lineage_trust(trust_decay.results_since_grounding(history),
                                             exp.settings.get("decay_coefficient"))
    # the trust GATE (teeth): an expired lineage must re-potentiate before a re-arrival is ACCEPTED
    # on trust -- the cryptographic `verified` still reports the relational fact, but `accepted` is
    # the trust-gated decision the OPERATE layer consumes (expired -> re-potentiate, then re-claim).
    out["accepted"] = bool(out.get("verified")) and out["trust"]["state"] != "expired"
    if out.get("verified") and out["trust"]["state"] == "expired":
        out["reason"] = "trust_expired: re-potentiate required before acceptance"
    return out


# ---------------------------------------------------------------------------
# Federation root handshake (Phase 0.5, roadmap A0 -- federation-root-handshake-design.md)
# ---------------------------------------------------------------------------
# This SoA plays the ROOT (dev: dev.opendata.ai). A node presents a PoW grounding; the
# root witnesses it under GENESIS["seed"] and issues a decaying attestation; the node
# "pings itself" by confirming it. brick = revoke (acceptance, never the CPU). Freeze-safe:
# the federation engine reads ALU + trust-decay output only; crypto_core is untouched.

@app.get("/federation/root")
async def federation_root():
    """The root identity a node handshakes with -- its public id, the network, the default policy."""
    return {"root_id": federation.node_id_of(GENESIS["seed"]),
            "network": GENESIS.get("network"), "policy": "dev"}


@app.post("/federation/seed-grant")
async def federation_seed_grant(data: dict):
    """Mint the node's seed anchor (build 2) -- the per-node, per-epoch grant the node folds into its
    operating seed. The root issues it; it never sees the node's local seed or `[ENDO]` interior. Body:
    `{node_id, epoch?}`. Stop minting it (next epoch) and the node can no longer anchor."""
    data = data or {}
    node_id = data.get("node_id")
    if not node_id:
        raise HTTPException(status_code=422, detail="'node_id' is required")
    epoch = int(data.get("epoch", 0) or 0)
    return {"node_id": node_id, "epoch": epoch,
            "seed_grant": federation.seed_grant(GENESIS["seed"], node_id, epoch)}


@app.post("/federation/attest")
async def federation_attest(data: dict):
    """Root attestation -- witness a node's presented PoW grounding under the root seed and issue a
    decaying attestation. Body: `{node_id, grounding{operator,operands,address,...}, policy?,
    decay_coefficient?}` (the node computed `grounding` via the federation engine's present())."""
    data = data or {}
    node_id = data.get("node_id")
    if not node_id:
        raise HTTPException(status_code=422, detail="'node_id' is required")
    att = federation.attest(GENESIS["seed"], node_id, (data.get("grounding") or {}),
                            policy=(data.get("policy") or "dev"),
                            decay_coefficient=float(data.get("decay_coefficient", 0.2) or 0.2),
                            seed_anchor=data.get("seed_anchor"))
    if att is None:
        raise HTTPException(status_code=400, detail="grounding PoW or seed-anchor did not verify")
    federation_attestations[node_id] = att
    _persist_state()                       # durable — survives restart
    return att.public()


@app.post("/federation/confirm")
async def federation_confirm(data: dict):
    """The "ping" -- confirm a node's attestation against the root's authoritative record: the seal
    (authenticity), the brick (`revoked`), and the live trust window. Body: `{node_id,
    node_results?}`. Returns `{anchored, authentic, revoked, trust, reason}` -- `anchored` is the
    acceptance decision the network consumes."""
    data = data or {}
    node_id = data.get("node_id")
    att = federation_attestations.get(node_id)
    if att is None:
        return {"anchored": False, "authentic": False, "revoked": False, "node_id": node_id,
                "reason": "no_attestation -- present to /federation/attest first"}
    return federation.confirm(GENESIS["seed"], att, node_results=(data.get("node_results") or []))


@app.post("/admin/federation/revoke")
async def federation_revoke(data: dict, authorization: Optional[str] = Header(None)):
    """[EXO] The brick -- revoke a node's attestation. Acceptance revoked, not the node's CPU: the
    node keeps running, its output simply stops being accepted. Body: `{node_id}`."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    data = data or {}
    node_id = data.get("node_id")
    att = federation_attestations.get(node_id)
    if att is None:
        raise HTTPException(status_code=404, detail=f"no attestation for node '{node_id}'")
    att.revoked = True
    _persist_state()                       # the brick is durable — it survives a restart
    return {"status": "revoked", "node_id": node_id, "attestation": att.public()}


@app.get("/admin/federation/attestations")
async def federation_list(authorization: Optional[str] = Header(None)):
    """[EXO] The root's issued attestations -- the audit log of who is anchored / bricked."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    return {"root_id": federation.node_id_of(GENESIS["seed"]),
            "attestations": [a.public() for a in federation_attestations.values()]}


@app.get("/federation/nodes")
async def federation_nodes():
    """PUBLIC -- a non-sensitive summary of the federation for observers + the Atlas: the count of attested
    nodes, how many are bricked (revoked) or seed-anchored, the node ids + policy, and the root id. The full
    attestation audit (with the seal + commitments) stays [EXO] at /admin/federation/attestations."""
    nodes = [{"node_id": a.node_id, "policy": a.policy, "revoked": a.revoked, "seed_anchored": a.seed_anchored}
             for a in federation_attestations.values()]
    return {"root_id": federation.node_id_of(GENESIS["seed"]), "count": len(nodes),
            "revoked": sum(1 for n in nodes if n["revoked"]),
            "seed_anchored": sum(1 for n in nodes if n["seed_anchored"]),
            "nodes": nodes}


# ---------------------------------------------------------------------------
# CX code-causal-history (Alpha 13 -- cx-code-history-design.md)
# ---------------------------------------------------------------------------
# The closed loop: an operator records a sealed code anchor (the signal); the SoA verifies the Ed25519
# seal, appends it to the code-causal-history (genesis-first; later seals chain), persists the working
# mirror, and publishes the lineage to mldata (the DURABLE record -- the externality; this dev SoA holds
# only a mirror that can be rebuilt from it). Recording is [EXO] (it publishes under the server's CKAN
# role); reads are public. Freeze-safe: an Ed25519 seal + a digest; crypto_core is untouched.

@app.post("/admin/code-anchor")
async def code_anchor_record(data: dict, authorization: Optional[str] = Header(None)):
    """[EXO] Record a sealed code anchor as the next node of the CX code-causal-history (genesis if the
    lineage is empty), then publish the lineage to mldata. Body: `{signal}` (from `ooi-code-anchor seal`,
    or the signal object directly). Rejects a signal whose Ed25519 seal does not verify. Idempotent on
    the commitment."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    signal = (data or {}).get("signal") or data or {}
    if not signal.get("commitment") or not signal.get("signature"):
        raise HTTPException(status_code=422, detail="body must be a code-anchor signal (commitment + signature)")
    if not code_anchor.verify_signal(signal)["seal_valid"]:
        raise HTTPException(status_code=400, detail="signal seal did not verify (not an authentic anchor)")
    new_lineage, node, appended = code_anchor.append_to_lineage(code_anchor_lineage, signal)
    code_anchor_lineage[:] = new_lineage          # replace the module global's contents in place
    if appended:
        _persist_state()                          # the working mirror survives a restart
    published = ckan_publish.publish_code_history(code_anchor_lineage)   # the durable record on mldata
    return {"recorded": appended, "node": node, "count": len(code_anchor_lineage),
            "genesis": code_anchor_lineage[0] if code_anchor_lineage else None, "mldata": published}


@app.get("/code-anchor/history")
async def code_anchor_history():
    """PUBLIC -- the CX code-causal-history: the lineage of sealed code anchors (each node embeds its
    signal; the code stays confined). Reached via the dashboard /code-anchor/* proxy."""
    return {"count": len(code_anchor_lineage), "nodes": list(code_anchor_lineage)}


@app.get("/code-anchor/genesis")
async def code_anchor_genesis():
    """PUBLIC -- the genesis node of the code-causal-history (the first sealed anchor), or null."""
    return {"genesis": code_anchor_lineage[0] if code_anchor_lineage else None,
            "count": len(code_anchor_lineage)}


@app.post("/admin/code-anchor/rehydrate")
async def code_anchor_rehydrate(authorization: Optional[str] = Header(None)):
    """[EXO] Rebuild the SoA's code-causal-history MIRROR from mldata (the durable record) -- the
    self-healing fallback after an epoch reset / a rebuilt box. Fetches the lineage, VERIFIES it
    (`code_anchor.verify_lineage`: every Ed25519 seal + the chain), and replaces the mirror ONLY if it
    verifies. Never wipes a good mirror: on unreachable mldata or a failed verification it leaves the
    mirror unchanged (and reports why)."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    manifest = ckan_publish.fetch_code_history()
    if not manifest:
        return {"rehydrated": False, "count": len(code_anchor_lineage),
                "reason": "mldata unreachable / unconfigured / no record -- mirror unchanged"}
    nodes = manifest.get("nodes") or []
    ok, problems = code_anchor.verify_lineage(nodes)
    if not ok:
        return {"rehydrated": False, "count": len(code_anchor_lineage),
                "reason": "fetched lineage failed verification -- mirror unchanged", "problems": problems}
    code_anchor_lineage[:] = nodes
    _persist_state()
    return {"rehydrated": True, "count": len(code_anchor_lineage),
            "genesis": code_anchor_lineage[0] if code_anchor_lineage else None}


# ---------------------------------------------------------------------------
# CX experiment -- the phase-lock / moment-key registry (Alpha 13, cx-experiment-design.md)
# ---------------------------------------------------------------------------
# The 19th-position confinement: a persona PHASE-LOCKS to mint a MOMENT-KEY bound to the experiment's
# ratchet position, seals a signed folder under it, and registers the checksum here. The CX experiment is
# the federation ROOT for a persona's phase-locks: present (PoW) -> mint the moment-grant -> the persona
# folds it locally -> registers the seal. Causally-gated (the ratchet advances only on a phase-lock cause).
# Freeze-safe: HMAC (cx_phaselock) + the federation PoW readout; crypto_core untouched. (The per-persona
# mldata publish + the oxexp plugin are the next increment; today the registry is the SoA mirror.)

def _cx_seed() -> str:
    """The CX experiment's root seed (the 19th position) -- derived from GENESIS, like the federation root.
    A string is fine; the HMAC mint hashes it."""
    return GENESIS["seed"] + "::cx_code_anchor"


@app.post("/cx/phase-lock")
async def cx_phase_lock(data: dict):
    """A persona phase-locks for ONE signed folder. Body: `{persona, area, commitment, grounding}` (the
    persona computed `grounding` via `federation.present` -- a PoW). The experiment verifies the PoW,
    advances its causally-gated ratchet, and mints a MOMENT-GRANT bound to (persona, ratchet-moment, area,
    commitment). Returns `{grant, moment, root}` -- the persona folds the grant into a moment-key locally."""
    data = data or {}
    persona, area, commitment = data.get("persona"), data.get("area"), data.get("commitment")
    if not (persona and area and commitment):
        raise HTTPException(status_code=422, detail="'persona', 'area', 'commitment' are required")
    if not data.get("relock"):               # idempotent: an already-registered (area, commitment) is a no-op
        existing = next((a for a in cx_registry.get(persona, [])
                         if a.get("area") == area and a.get("commitment") == commitment), None)
        if existing:                         # no ratchet advance, no new grant -- the original moment stands
            return {"already_registered": True, "act": existing,
                    "root": federation.node_id_of(_cx_seed())}
    try:
        grounded = federation.verify_grounding(data.get("grounding") or {})
    except Exception:                        # noqa: BLE001 — a malformed grounding -> a clean 400, never a 500
        grounded = False
    if not grounded:
        raise HTTPException(status_code=400, detail="PoW grounding did not verify (present via federation.present)")
    cx_ratchet[0] += 1                       # causally-gated: advances only on a phase-lock (a cause)
    moment = f"{str((data.get('grounding') or {}).get('address', ''))[:16]}#cx{cx_ratchet[0]}"
    grant = cx_phaselock.moment_grant(_cx_seed(), persona=persona, moment=moment, area=area,
                                      commitment=commitment)
    _persist_state()                         # durable, MONOTONIC ratchet -- the moment survives a restart
    return {"grant": grant, "moment": moment, "root": federation.node_id_of(_cx_seed())}


@app.post("/cx/register")
async def cx_register(data: dict):
    """Register a phase-locked verified act. Body: `{persona, area, version, commitment, checksum, grant,
    moment}`. The experiment confirms the grant's moment binding (`verify_grant`) and records the act in the
    persona's registry. The checksum is verified at REVEAL by anyone (re-seal under the moment-key); the
    experiment only witnesses the verifiable moment + records. Idempotent on (area, commitment)."""
    data = data or {}
    req = ("persona", "area", "version", "commitment", "checksum", "grant", "moment")
    if not all(data.get(k) for k in req):
        raise HTTPException(status_code=422, detail=f"required: {', '.join(req)}")
    if not cx_phaselock.verify_grant(_cx_seed(), data["grant"], persona=data["persona"],
                                     moment=data["moment"], area=data["area"], commitment=data["commitment"]):
        raise HTTPException(status_code=400, detail="grant did not verify (not a valid phase-lock moment)")
    lineage = cx_registry.setdefault(data["persona"], [])
    idx = next((i for i, a in enumerate(lineage)
                if a["area"] == data["area"] and a["commitment"] == data["commitment"]), None)
    if idx is not None and not data.get("relock"):
        return {"registered": False, "act": lineage[idx], "count": len(lineage)}   # idempotent no-op
    act = {"seq": (lineage[idx]["seq"] if idx is not None else len(lineage)),
           **{k: data[k] for k in ("persona", "area", "version", "commitment", "checksum", "moment")}}
    if idx is not None:                       # relock: SUPERSEDE the prior moment for this (area, commitment)
        lineage[idx] = act
    else:
        lineage.append(act)
    _persist_state()                         # durable registry -- append-only across restarts (no truncation)
    seal = cx_phaselock.seal_registry(_cx_seed(), lineage)   # experiment-side seal -> rehydrate tamper-detection
    published = ckan_publish.publish_cx_registry(data["persona"], lineage, seal=seal)   # durable record -> mldata
    return {"registered": True, "act": act, "count": len(lineage),
            "mldata": published, "relocked": idx is not None}


@app.get("/cx/registry")
async def cx_registry_read(persona: Optional[str] = None):
    """PUBLIC -- the CX registry of phase-locked verified acts. With `?persona=`, that persona's acts; else
    the per-persona counts. (Reached via a dashboard /cx/* proxy -- next increment.)"""
    if persona:
        acts = cx_registry.get(persona, [])
        return {"persona": persona, "acts": acts, "count": len(acts)}
    return {"personas": {p: len(a) for p, a in cx_registry.items()}}


@app.post("/admin/cx/rehydrate")
async def cx_rehydrate(data: dict, authorization: Optional[str] = Header(None)):
    """[EXO] Rehydrate a persona's CX registry from mldata (the durable record) -- recovery after a rebuilt
    box / lost state. Body: `{persona}`. Fetches the canonical registry, restores the SoA mirror, and
    advances the ratchet PAST the rehydrated moments so new phase-locks stay monotonic. VERIFIES the
    experiment-side registry seal (when present) -- a tampered mldata record is REJECTED, not restored."""
    if not exo_boundary.authorize(authorization):
        raise HTTPException(status_code=401, detail="[EXO] boundary token required")
    persona = (data or {}).get("persona")
    if not persona:
        raise HTTPException(status_code=422, detail="'persona' is required")
    manifest = ckan_publish.fetch_cx_registry(persona)
    if manifest is None:
        return {"rehydrated": False, "count": len(cx_registry.get(persona, [])),
                "reason": "mldata unreachable / unconfigured / no record -- mirror unchanged"}
    acts = manifest.get("acts") or []
    published_seal = manifest.get("registry_seal")
    if published_seal is not None and not cx_phaselock.verify_registry(_cx_seed(), acts, published_seal):
        return {"rehydrated": False, "count": len(cx_registry.get(persona, [])),
                "reason": "registry seal MISMATCH -- the mldata record is tampered; NOT restored"}
    cx_registry[persona] = acts
    maxn = 0
    for a in acts:                            # advance the ratchet past any rehydrated moment (#cxN)
        m = str(a.get("moment", ""))
        if "#cx" in m:
            try:
                maxn = max(maxn, int(m.rsplit("#cx", 1)[-1]))
            except ValueError:
                pass
    cx_ratchet[0] = max(cx_ratchet[0], maxn)
    _persist_state()
    return {"rehydrated": True, "persona": persona, "count": len(acts), "ratchet": cx_ratchet[0],
            "sealed": published_seal is not None}


# ---------------------------------------------------------------------------
# Holographic Relativity — caused chronovertical tick (oxexp-holographic-relativity)
# ---------------------------------------------------------------------------
# PUBLIC (reached via the dashboard /relativity-tick proxy).  The engine advances ONLY
# when caused — each tick is one explicit, deterministic, stateless evaluation; there is
# no server-side loop (the causally-gated execution).

@app.post("/experiments/{experiment_id}/tick")
async def experiment_tick(experiment_id: str, payload: TickIn):
    """Evaluate one caused chronovertical tick at (local_vdf, delta_vdf) and record it.
    Returns the two observer frames, the 4x21 microstate + exhaust, and the entropy."""
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    if exp.slug != "holographic_relativity":
        raise HTTPException(status_code=400, detail="not a holographic_relativity experiment")
    lv, dv = payload.local_vdf, payload.delta_vdf
    lv_max = int(exp.settings.get("local_vdf_max", 512) or 512)
    d_range = int(exp.settings.get("delta_range", 512) or 512)
    if lv < 0 or lv > lv_max:
        raise HTTPException(status_code=422, detail=f"local_vdf must be in [0, {lv_max}]")
    if abs(dv) > d_range:
        raise HTTPException(status_code=422, detail=f"delta_vdf must be in [-{d_range}, {d_range}]")
    nonce = payload.vacuum_seed
    if exp.settings.get("mode") == "substrate":
        out = holographic_substrate.evaluate_substrate(exp.channel, lv, dv)   # Phase B lens
    elif nonce:                                                               # "Generate Random Vacuum"
        out = holographic_ca.evaluate(
            holographic_ca.seed_grid("vacuum", f"{exp.channel}::A::{nonce}"),
            holographic_ca.seed_grid("vacuum", f"{exp.channel}::B::{nonce}"), lv, dv)
    else:
        seed_a = holographic_ca.seed_grid(exp.settings.get("seed_a", "checkerboard"), exp.channel + "::A")
        seed_b = holographic_ca.seed_grid(exp.settings.get("seed_b", "stripes"), exp.channel + "::B")
        out = holographic_ca.evaluate(seed_a, seed_b, lv, dv)                 # Phase A toy CA
    seq = exp.filled
    exp.submit({"seq": seq, "local_vdf": lv, "delta_vdf": dv,
                "entropy": out["entropy"], "vacuum_seed": nonce})
    _persist_state()
    return {"seq": seq, "local_vdf": lv, "delta_vdf": dv, "vacuum_seed": nonce,
            "mode": exp.settings.get("mode", "toy"), **out}


@app.get("/experiments/{experiment_id}/cadence")
async def experiment_cadence(experiment_id: str):
    """The caused-tick log (the cadence) — each recorded {seq, local_vdf, delta_vdf,
    entropy}.  Frames re-derive from the seeds + params (deterministic)."""
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    if exp.slug != "holographic_relativity":
        raise HTTPException(status_code=400, detail="not a holographic_relativity experiment")
    ticks = sorted(exp.records.values(), key=lambda r: r["seq"])
    return {"experiment_id": exp.experiment_id, "seed_a": exp.settings.get("seed_a"),
            "seed_b": exp.settings.get("seed_b"), "ticks": ticks}


@app.post("/experiments/{experiment_id}/sweep")
async def experiment_sweep(experiment_id: str, payload: SweepIn):
    """Evaluate the entropy cadence across a delta range and **publish it to CKAN** — the
    dataset export (the reference's 'Export Dataset' button).  The connector live-pushes
    when OOI_CKAN_* are configured, else simulates to the dummy node.  Deterministic; this
    is the path that exercises the CKAN connector's export."""
    exp = experiment_registry.get(experiment_id)
    if exp is None:
        raise HTTPException(status_code=404, detail="experiment not found")
    if exp.slug != "holographic_relativity":
        raise HTTPException(status_code=400, detail="not a holographic_relativity experiment")
    lv, df, dt = payload.local_vdf, payload.delta_from, payload.delta_to
    lv_max = int(exp.settings.get("local_vdf_max", 512) or 512)
    d_range = int(exp.settings.get("delta_range", 512) or 512)
    if lv < 0 or lv > lv_max:
        raise HTTPException(status_code=422, detail=f"local_vdf must be in [0, {lv_max}]")
    if abs(df) > d_range or abs(dt) > d_range:
        raise HTTPException(status_code=422, detail=f"delta endpoints must be in [-{d_range}, {d_range}]")
    if abs(dt - df) > 2 * d_range:
        raise HTTPException(status_code=422, detail="sweep range too wide")
    mode = exp.settings.get("mode", "toy")
    nonce = payload.vacuum_seed
    if mode == "substrate":
        rows = holographic_substrate.sweep_substrate(exp.channel, lv, df, dt)   # Phase B lens
    elif nonce:                                                                 # random-vacuum override
        rows = holographic_ca.sweep(
            holographic_ca.seed_grid("vacuum", f"{exp.channel}::A::{nonce}"),
            holographic_ca.seed_grid("vacuum", f"{exp.channel}::B::{nonce}"), lv, df, dt)
    else:
        seed_a = holographic_ca.seed_grid(exp.settings.get("seed_a", "checkerboard"), exp.channel + "::A")
        seed_b = holographic_ca.seed_grid(exp.settings.get("seed_b", "stripes"), exp.channel + "::B")
        rows = holographic_ca.sweep(seed_a, seed_b, lv, df, dt)
    summary = ckan_publish.publish_relativity(
        exp.experiment_id, exp.slug, rows, title=exp.title,
        meta={"mode": mode, "local_vdf": lv, "delta_from": df, "delta_to": dt,
              "seed_a": exp.settings.get("seed_a"), "seed_b": exp.settings.get("seed_b"),
              "vacuum_seed": nonce})
    log.info("Holographic Relativity sweep -- %s (%d rows) published (%s)",
             exp.experiment_id, len(rows), summary.get("ckan"))
    return {"experiment_id": exp.experiment_id, "local_vdf": lv, "delta_from": df,
            "delta_to": dt, "count": len(rows), "ckan": summary,
            "cadence": [r["entropy"] for r in rows]}
