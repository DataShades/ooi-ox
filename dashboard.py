#!/usr/bin/env python3
"""OOI Network — Real-Time Causal Ledger Telemetry Dashboard
CR LDD-Alpha5-001: 3D Stratified Cellular Automata
CR LDD-Alpha5-003: Indifference Drive Visual Rendering
CR LDD-Alpha5-004: Epoch Boundary Topology Reset
CR LDD-Alpha6-001: Nested Spacetime Wavefronts, Holographic Density, Horizon Rupture

Usage:
    pip install dash plotly
    python dashboard.py          (from project root, one level above ooi_network/)
    Open http://127.0.0.1:8050

Tails the newest soa_causal_ledger_* file in ooi_network/logs/ and renders
a live Plotly Dash UI with:
  - Component A: 3D Stratified Macro-Lattice — VDF engines as stacked Z-planes,
                 nodes on their correct stratum, agency threads for cross-strata
                 agents, phase-lock pillars for DM-tunnelled pairs.
  - Component B: Entropy & Population Metrics — dual-axis time-series.
"""

import glob
import json
import os
import time
from datetime import datetime

import dash
from dash import Input, Output, State, dcc, html
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Config ─────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGS_DIR = os.path.join(BASE_DIR, "ooi_network", "logs")
POLL_MS             = 2_000
MAX_HIST            = 500
HIGH_HEAT_THRESHOLD = 8     # drag > 0x8 → node enters "High Heat" state (CR LDD-Alpha5-003)

# ── Physics Engine metadata — sourced from the shared registry ───────────────
# daemon/engines.py is the single source of truth; the dashboard reads it so the
# strata, colours and labels never drift from the gateway's definitions.  The
# registry is dependency-free, so this does NOT pull cryptography / gmpy2 in.
import sys
_OOI_NETWORK_DIR = os.path.join(BASE_DIR, "ooi_network")
if _OOI_NETWORK_DIR not in sys.path:
    sys.path.insert(0, _OOI_NETWORK_DIR)
from daemon import engines, ingress, ingress_store, capture_store

ENGINE_Z: dict[str, int]     = engines.Z_STRATUM
ENGINE_LABEL: dict[int, str] = engines.LABELS_BY_Z
ENGINE_COLOR: dict[str, str] = engines.COLORS
_Z_TO_ENGINE: dict[int, str] = {v: k for k, v in ENGINE_Z.items()}

# Z-axis ticks derived from the engine registry, so a new engine (e.g. the
# causal_set Causal ALU at Z=500) labels its own stratum automatically.
_Z_TICKS = sorted(ENGINE_Z.items(), key=lambda kv: kv[1])
Z_TICKVALS = [z for _, z in _Z_TICKS]
Z_TICKTEXT = [name for name, _ in _Z_TICKS]

# ── Group node-marker palette (warm/pastel — distinct from stratum colors) ────
_NODE_PALETTE = [
    "#fde68a",  # warm yellow
    "#fb7185",  # rose
    "#6ee7b7",  # seafoam
    "#c4b5fd",  # lavender
    "#fca5a5",  # salmon
    "#93c5fd",  # sky blue
    "#f9a8d4",  # blush
    "#86efac",  # mint
]
_group_colors: dict[str, str] = {}

# ── Theme → Plotly colour palettes ───────────────────────────────────────────
_DARK: dict[str, str] = {
    "paper_bg"     : "#211D1A",
    "scene_bg"     : "#3E2723",
    "plot_bg"      : "#3E2723",
    "font_color"   : "#C6AC8E",
    "title_color"  : "#E2725B",
    "tick_color"   : "#988B7E",
    "zgrid_color"  : "rgba(198,172,142,0.12)",
    "xgrid_color"  : "rgba(198,172,142,0.12)",
    "legend_bg"    : "rgba(33,29,26,0.90)",
    "legend_border": "rgba(111,96,80,0.30)",
    "text_label"   : "rgba(242,239,234,0.80)",
    "pop_color"    : "#E2725B",
    "pop_fill"     : "rgba(226,114,91,0.07)",
    "drag_color"   : "#C6AC8E",
}
_LIGHT: dict[str, str] = {
    "paper_bg"     : "#FAF8F5",
    "scene_bg"     : "#EAE0D5",
    "plot_bg"      : "#F2EFEA",
    "font_color"   : "#5E503F",
    "title_color"  : "#CC5500",
    "tick_color"   : "#8D6E63",
    "zgrid_color"  : "rgba(94,80,63,0.14)",
    "xgrid_color"  : "rgba(94,80,63,0.14)",
    "legend_bg"    : "rgba(250,248,245,0.95)",
    "legend_border": "rgba(213,201,188,0.50)",
    "text_label"   : "rgba(62,39,35,0.75)",
    "pop_color"    : "#CC5500",
    "pop_fill"     : "rgba(204,85,0,0.07)",
    "drag_color"   : "#8D6E63",
}
_THEMES: dict[str, dict] = {"dark": _DARK, "light": _LIGHT}


def group_color(g: str) -> str:
    if g not in _group_colors:
        _group_colors[g] = _NODE_PALETTE[len(_group_colors) % len(_NODE_PALETTE)]
    return _group_colors[g]


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Parse a '#rrggbb' string into an (r, g, b) integer triple."""
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


# ── Substrate plane geometry (world-space XY extents) ────────────────────────
#   Groups sit at x = group_index × 14 + E-coord  (E ∈ {-5 … +11} typically)
#   Node N-coord runs 1 … ~15
PLANE_X  = (-8, 56)     # (x_min, x_max)
PLANE_Y  = (-2, 10)     # (y_min, y_max)
GRID_DX  = 5            # vertical grid-line spacing
GRID_DY  = 2            # horizontal grid-line spacing
PLANE_OPACITY  = 0.07   # fill opacity for Mesh3d substrate slab
GRID_OPACITY   = 0.20   # opacity of grid-line traces
LABEL_Y_OFFSET = 1.2    # how far past PLANE_Y[1] to place the edge label

# ── Shared mutable state ───────────────────────────────────────────────────────
_state: dict = {
    "nodes"       : {},    # uid -> node dict;  uid = "{group}:{node_signature}"
    "edges"       : set(), # frozenset({uid, uid}) — PHASE_LOCK pairs
    "history"     : [],    # [{t, pop, drag}]
    "ruptures"    : [],    # [{uid, ts, hd}] — CR LDD-Alpha6-001 HORIZON_RUPTURE events
    "experiments" : {},    # exp_id -> manifest — CR LDD-Alpha7-001 Observatory registry
    "file"        : None,
    "pos"         : 0,
    "events_total": 0,
    "updated"     : None,
}


# ── Log I/O helpers ────────────────────────────────────────────────────────────
def _drag_int(s) -> int:
    try:
        return int(str(s), 16)
    except (TypeError, ValueError):
        return 0


def _find_latest_log() -> str | None:
    files = glob.glob(os.path.join(LOGS_DIR, "soa_causal_ledger_*"))
    return max(files, key=os.path.getmtime) if files else None


def _tail(filepath: str, pos: int) -> tuple[list[dict], int]:
    events: list[dict] = []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            f.seek(pos)
            for line in f:
                s = line.strip()
                if s:
                    try:
                        events.append(json.loads(s))
                    except json.JSONDecodeError:
                        pass
            return events, f.tell()
    except OSError:
        return [], pos


# ── Event state machine ────────────────────────────────────────────────────────
def _process(ev: dict) -> None:
    etype = ev.get("event_type")

    if etype == "NODE_GRAFT":
        group, sig = ev["group"], ev["node_signature"]
        uid = f"{group}:{sig}"
        _state["nodes"][uid] = {
            "uid"    : uid,
            "group"  : group,
            "sig"    : sig,
            "physics": ev.get("physics_engine", ""),
            "coords" : ev.get("coordinates", {}),
            "drag"   : 0,
            "matrix" : ev.get("matrix_hash", ""),
            "hd"     : 0.0,    # CR LDD-Alpha6-001: holographic density coefficient
            "active" : True,
        }

    elif etype == "CHRONOVERTICAL_TICK":
        uid = f"{ev['group']}:{ev['node_signature']}"
        if uid in _state["nodes"]:
            _state["nodes"][uid]["drag"]   = _drag_int(ev.get("topological_drag", "0"))
            _state["nodes"][uid]["matrix"] = ev.get("new_matrix", "")
            _state["nodes"][uid]["hd"]     = float(ev.get("hd_coefficient", 0.0))

    elif etype == "HORIZON_RUPTURE":
        # CR LDD-Alpha6-001: record rupture for flash-marker rendering.
        uid = f"{ev.get('group', 'dm')}:{ev.get('node_signature', '')}"
        _state["ruptures"].append({
            "uid": uid,
            "ts" : ev.get("timestamp", time.time()),
            "hd" : float(ev.get("hd_coefficient", 0.0)),
        })
        if uid in _state["nodes"]:
            _state["nodes"][uid]["ruptured"] = True

    elif etype == "PHASE_LOCK_ESTABLISHED":
        sigs   = ev.get("intersecting_nodes", [])
        groups = ev.get("shared_groups", [])
        matched: list[str] = []
        for sig in sigs:
            # Prefer a uid that exists in one of the declared shared groups
            uid = next(
                (f"{g}:{sig}" for g in groups
                 if f"{g}:{sig}" in _state["nodes"]
                 and _state["nodes"][f"{g}:{sig}"]["active"]),
                None,
            )
            if uid is None:  # fallback: any active node with this sig
                uid = next(
                    (u for u, n in _state["nodes"].items()
                     if n["sig"] == sig and n["active"]),
                    None,
                )
            if uid:
                matched.append(uid)
        for i in range(len(matched)):
            for j in range(i + 1, len(matched)):
                _state["edges"].add(frozenset({matched[i], matched[j]}))

    elif etype == "NODE_PRUNE":
        uid = f"{ev['group']}:{ev['node_signature']}"
        if uid in _state["nodes"]:
            _state["nodes"][uid]["active"] = False
        _state["edges"] = {e for e in _state["edges"] if uid not in e}

    # ── Experimental platform events (CR LDD-Alpha7-001) ──────────────────────
    elif etype == "EXPERIMENT_GENESIS":
        eid = ev.get("experiment_id")
        if eid:
            _state["experiments"][eid] = {
                "experiment_id" : eid,
                "slug"          : ev.get("slug", ""),
                "title"         : ev.get("title", ""),
                "channel"       : ev.get("channel", ""),
                "physics_engine": ev.get("physics_engine", ""),
                "capture_route" : ev.get("capture_route", f"/capture?experiment_id={eid}"),
                "total_slots"   : ev.get("total_slots"),
                "filled"        : 0,
                "cycle_complete": False,
            }

    elif etype == "EXPERIMENT_RECORD":
        # CR LDD-Alpha7-002: a capture was bound to a slot — advance progress.
        eid = ev.get("experiment_id")
        if eid in _state["experiments"]:
            _state["experiments"][eid]["filled"] = \
                (_state["experiments"][eid].get("filled") or 0) + 1

    elif etype == "EXPERIMENT_RECORD_REMOVED":
        eid = ev.get("experiment_id")
        if eid in _state["experiments"]:
            _state["experiments"][eid]["filled"] = \
                max(0, (_state["experiments"][eid].get("filled") or 0) - 1)
            _state["experiments"][eid]["cycle_complete"] = False

    elif etype == "EXPERIMENT_CYCLE_COMPLETE":
        eid = ev.get("experiment_id")
        if eid in _state["experiments"]:
            _state["experiments"][eid]["cycle_complete"] = True
            _state["experiments"][eid]["filled"] = ev.get("filled")

    elif etype == "EXPERIMENT_RETIRED":
        _state["experiments"].pop(ev.get("experiment_id"), None)


def update_state() -> list:
    """Tail the active ledger; return the events processed this cycle (for the
    [EXO] ingress anchor's graft/prune history)."""
    latest = _find_latest_log()
    if not latest:
        return []
    if latest != _state["file"]:
        # CR LDD-Alpha5-004: new ledger file = epoch boundary.
        # Clear topology state so stale markers from the prior epoch do not
        # persist into the new epoch's 3D view.  uirevision on the figure is
        # preserved (not changed), so the user's 3D camera angle and zoom level
        # survive the epoch reset — satisfying acceptance criterion 5.
        _state["nodes"].clear()
        _state["edges"].clear()
        _state["history"].clear()
        _state["ruptures"].clear()   # CR LDD-Alpha6-001: clear rupture history too
        _state["experiments"].clear()  # CR LDD-Alpha7-001: epoch reset clears Observatory
        _state["file"] = latest
        _state["pos"]  = 0

    events, new_pos = _tail(_state["file"], _state["pos"])
    _state["pos"]          = new_pos
    _state["events_total"] += len(events)

    for ev in events:
        _process(ev)

    active = [n for n in _state["nodes"].values() if n["active"]]
    pop    = len(active)
    avg_d  = sum(n["drag"] for n in active) / pop if pop else 0.0
    _state["history"].append({"t": time.time(), "pop": pop, "drag": avg_d})
    if len(_state["history"]) > MAX_HIST:
        _state["history"] = _state["history"][-MAX_HIST:]
    _state["updated"] = datetime.now().strftime("%H:%M:%S")
    return events


# ── 3D position helper ─────────────────────────────────────────────────────────
def _xyz(n: dict, g_idx: dict) -> tuple[float, float, float]:
    """Return (x, y, z) world-space coordinates for a node.

    X  — group cluster offset (g_idx × 14) + onto-epistemic E address
    Y  — onto-epistemic N arrival index
    Z  — physics engine stratum (ENGINE_Z mapping; 50 = unknown)
    """
    x = g_idx.get(n["group"], 0) * 14 + n["coords"].get("E", 0)
    y = float(n["coords"].get("N", 0))
    z = float(ENGINE_Z.get(n["physics"], 50))
    return x, y, z


# ── Substrate plane builder ────────────────────────────────────────────────────
def _add_plane(fig: go.Figure, z: int) -> None:
    """Add one semi-transparent VDF substrate plane at the given Z level."""
    engine = _Z_TO_ENGINE.get(z, "")
    color  = ENGINE_COLOR.get(engine, "#888888")
    x0, x1 = PLANE_X
    y0, y1 = PLANE_Y

    # Filled slab — Mesh3d rectangle split into two triangles
    fig.add_trace(go.Mesh3d(
        x=[x0, x1, x1, x0],
        y=[y0, y0, y1, y1],
        z=[z,  z,  z,  z ],
        i=[0, 0], j=[1, 2], k=[2, 3],
        color=color,
        opacity=PLANE_OPACITY,
        flatshading=True,
        hoverinfo="none",
        showlegend=False,
        showscale=False,
        name=f"substrate_{z}",
    ))

    # Grid overlay — all lines for this plane in one Scatter3d trace
    gx: list = []
    gy: list = []
    gz: list = []
    for xv in range(x0, x1 + 1, GRID_DX):
        gx += [xv, xv, None];  gy += [y0, y1, None];  gz += [z, z, None]
    for yv in range(y0, y1 + 1, GRID_DY):
        gx += [x0, x1, None];  gy += [yv, yv, None];  gz += [z, z, None]
    fig.add_trace(go.Scatter3d(
        x=gx, y=gy, z=gz,
        mode="lines",
        line=dict(color=color, width=1),
        opacity=GRID_OPACITY,
        hoverinfo="none",
        showlegend=False,
    ))

    # Edge label — positioned just beyond the far Y edge of the plane
    fig.add_trace(go.Scatter3d(
        x=[x0],
        y=[y1 + LABEL_Y_OFFSET],
        z=[z],
        mode="text",
        text=[f"  {ENGINE_LABEL[z]}"],
        textfont=dict(size=9, color=color),
        hoverinfo="none",
        showlegend=False,
    ))


# ── Figure A: 3D Stratified Macro-Lattice ─────────────────────────────────────
def build_network_3d_fig(theme: str = "dark") -> go.Figure:
    tc      = _THEMES.get(theme, _DARK)
    active  = {uid: n for uid, n in _state["nodes"].items() if n["active"]}
    groups  = sorted({n["group"] for n in active.values()})
    g_idx   = {g: i for i, g in enumerate(groups)}
    pos     = {uid: _xyz(n, g_idx) for uid, n in active.items()}

    fig = go.Figure()

    # ── 1. Substrate planes (all four, always present) ─────────────────────────
    for z in sorted(ENGINE_LABEL.keys()):
        _add_plane(fig, z)

    # ── 2. Agency threads — same node_signature spanning multiple Z strata ─────
    #   Group active UIDs by their bare node_signature ("N:1", "N:2", …).
    #   If a signature appears on ≥2 distinct Z levels the agent is multi-strata:
    #   draw a dashed connector threading through all its plane intersections.
    sig_map: dict[str, list[str]] = {}
    for uid, n in active.items():
        sig_map.setdefault(n["sig"], []).append(uid)

    thread_x: list = []
    thread_y: list = []
    thread_z: list = []
    multi_strata_count = 0

    for sig, uids in sig_map.items():
        z_levels = {pos[u][2] for u in uids}
        if len(z_levels) < 2:
            continue
        multi_strata_count += 1
        for u in sorted(uids, key=lambda u: pos[u][2]):
            x, y, z = pos[u]
            thread_x.append(x)
            thread_y.append(y)
            thread_z.append(z)
        thread_x.append(None)
        thread_y.append(None)
        thread_z.append(None)

    if thread_x:
        fig.add_trace(go.Scatter3d(
            x=thread_x, y=thread_y, z=thread_z,
            mode="lines",
            line=dict(color="rgba(190,185,255,0.6)", width=2, dash="dash"),
            hoverinfo="none",
            showlegend=True,
            name="Agency Thread",
        ))

    # ── 3. Phase-lock pillars — H_d causal distortion (CR LDD-Alpha6-001) ────────
    #   Pillars are bucketed by average endpoint H_d:
    #     nominal  (H_d < 0.5):  golden  — stable phase-lock
    #     elevated (0.5 ≤ H_d < 1.0): orange — rising blueshift pressure
    #     critical (H_d ≥ 1.0):  red    — approaching Event Horizon Rupture
    _pillar_specs = {
        "nominal" : {
            "px": [], "py": [], "pz": [],
            "glow": "rgba(255,220,55,0.10)", "core": "rgba(255,220,55,0.92)",
            "glow_w": 22, "core_w": 5, "label": "Phase-Lock Pillar",
        },
        "elevated": {
            "px": [], "py": [], "pz": [],
            "glow": "rgba(255,140,20,0.15)", "core": "rgba(255,140,20,0.92)",
            "glow_w": 26, "core_w": 7, "label": "⚠ Elevated H_d  (≥0.5)",
        },
        "critical": {
            "px": [], "py": [], "pz": [],
            "glow": "rgba(255,30,30,0.20)",  "core": "rgba(255,60,60,0.95)",
            "glow_w": 30, "core_w": 9, "label": "🔴 Critical H_d  (≥1.0)",
        },
    }
    for edge in _state["edges"]:
        a, b = list(edge)
        if a in pos and b in pos:
            ax, ay, az = pos[a]
            bx, by, bz = pos[b]
            hd_a = active.get(a, {}).get("hd", 0.0)
            hd_b = active.get(b, {}).get("hd", 0.0)
            avg_hd = (hd_a + hd_b) / 2
            bucket = "critical" if avg_hd >= 1.0 else ("elevated" if avg_hd >= 0.5 else "nominal")
            spec = _pillar_specs[bucket]
            spec["px"] += [ax, bx, None]
            spec["py"] += [ay, by, None]
            spec["pz"] += [az, bz, None]

    for spec in _pillar_specs.values():
        if not spec["px"]:
            continue
        fig.add_trace(go.Scatter3d(
            x=spec["px"], y=spec["py"], z=spec["pz"],
            mode="lines",
            line=dict(color=spec["glow"], width=spec["glow_w"]),
            hoverinfo="none",
            showlegend=False,
        ))
        fig.add_trace(go.Scatter3d(
            x=spec["px"], y=spec["py"], z=spec["pz"],
            mode="lines",
            line=dict(color=spec["core"], width=spec["core_w"]),
            hoverinfo="none",
            showlegend=True,
            name=spec["label"],
        ))

    # ── 4. Node markers — one Scatter3d trace per group ────────────────────────
    #   Drag is encoded in BOTH size (5–23 px) and opacity (0.45–0.95) via
    #   per-node RGBA colour strings.  High-heat nodes (drag > HIGH_HEAT_THRESHOLD)
    #   are collected across all groups and rendered as a separate halo trace.
    n_high_heat = 0
    hot_xs: list = []; hot_ys: list = []; hot_zs: list = []; hot_sizes: list = []

    for group in groups:
        base_hex = group_color(group)
        rc, gc_, bc = _hex_to_rgb(base_hex)
        g_nodes = {uid: n for uid, n in active.items() if n["group"] == group}
        if not g_nodes:
            continue

        xs: list = []; ys: list = []; zs: list = []
        sizes: list = []; hovers: list = []; labels: list = []
        rgba_colors: list = []

        for uid, n in g_nodes.items():
            x, y, z = pos[uid]
            d = n["drag"]
            xs.append(x);  ys.append(y);  zs.append(z)
            # drag=0 → 5 px (frictionless)  |  drag=F → 23 px (max gravity)
            sz = 5 + (d / 15) * 18
            sizes.append(sz)
            # Opacity scales with drag: 0.45 (cold/dim) → 0.95 (hot/bright)
            alpha = 0.45 + (d / 15) * 0.50
            rgba_colors.append(f"rgba({rc},{gc_},{bc},{alpha:.2f})")
            labels.append(n["sig"])
            stratum_label = ENGINE_LABEL.get(int(z), f"Z={z}")
            heat_flag = "  ⚡ HIGH HEAT" if d > HIGH_HEAT_THRESHOLD else ""
            hd_val = n.get("hd", 0.0)
            hd_flag = "  🔴 HORIZON RISK" if hd_val >= 1.0 else ""
            hovers.append(
                f"<b>{uid}</b>{heat_flag}{hd_flag}<br>"
                f"Stratum: {stratum_label}<br>"
                f"Physics: {n['physics']}<br>"
                f"Drag: 0x{d:X}  ({d}/15){heat_flag}<br>"
                f"H_d: {hd_val:.3f}{hd_flag}<br>"
                f"Matrix: {n['matrix']}<br>"
                f"N={n['coords'].get('N')}  "
                f"E={n['coords'].get('E')}  "
                f"Slot={n['coords'].get('Slot')}"
            )
            # Accumulate high-heat halo data
            if d > HIGH_HEAT_THRESHOLD:
                n_high_heat += 1
                hot_xs.append(x); hot_ys.append(y); hot_zs.append(z)
                hot_sizes.append(sz + 7)   # halo ring slightly larger than marker

        fig.add_trace(go.Scatter3d(
            x=xs, y=ys, z=zs,
            mode="markers+text",
            name=group,
            text=labels,
            textposition="top center",
            textfont=dict(size=8, color=tc["text_label"]),
            marker=dict(
                size=sizes,
                color=rgba_colors,         # per-node RGBA encodes drag opacity
                line=dict(width=1, color="rgba(255,255,255,0.25)"),
            ),
            hovertemplate="%{customdata}<extra></extra>",
            customdata=hovers,
        ))

    # ── 5. High-Heat Halo — hollow ring overlay on overheated nodes ───────────
    #   Nodes with drag > HIGH_HEAT_THRESHOLD gain an orange ring border,
    #   visually rendering the "time-dilated entropic border" described in
    #   CR LDD-Alpha5-003 §4 (Congestion and Dilation).
    if hot_xs:
        fig.add_trace(go.Scatter3d(
            x=hot_xs, y=hot_ys, z=hot_zs,
            mode="markers",
            name=f"⚡ High Heat  (drag > 0x{HIGH_HEAT_THRESHOLD:X})",
            marker=dict(
                size=hot_sizes,
                color="rgba(0,0,0,0)",                        # transparent fill
                line=dict(width=2, color="rgba(255,90,20,0.90)"),  # orange ring
            ),
            hoverinfo="none",
            showlegend=True,
        ))

    # ── 6. Horizon Rupture flash markers (CR LDD-Alpha6-001) ─────────────────
    #   HORIZON_RUPTURE events within the last 30 seconds render as large
    #   red hollow rings around the ruptured node — "causal collapse witness".
    now_ts = time.time()
    rupt_xs: list = []; rupt_ys: list = []; rupt_zs: list = []
    for r in _state["ruptures"]:
        if now_ts - r["ts"] < 30.0 and r["uid"] in pos:
            rx, ry, rz = pos[r["uid"]]
            rupt_xs.append(rx); rupt_ys.append(ry); rupt_zs.append(rz)

    n_ruptures = len(_state["ruptures"])
    if rupt_xs:
        fig.add_trace(go.Scatter3d(
            x=rupt_xs, y=rupt_ys, z=rupt_zs,
            mode="markers",
            name=f"◎ Horizon Rupture  ({n_ruptures} total)",
            marker=dict(
                size=36,
                color="rgba(0,0,0,0)",                         # transparent fill
                line=dict(width=3, color="rgba(255,30,30,0.95)"),  # bright red ring
            ),
            hoverinfo="none",
            showlegend=True,
        ))

    # ── Layout ─────────────────────────────────────────────────────────────────
    n_active = len(active)
    n_edges  = len(_state["edges"])
    fig.update_layout(
        paper_bgcolor=tc["paper_bg"],
        font=dict(color=tc["font_color"], family="monospace, Courier New"),
        title=dict(
            text=(
                f"3D Stratified Macro-Lattice  ·  {n_active} nodes  ·  "
                f"{n_edges} pillars  ·  {multi_strata_count} cross-strata  ·  "
                f"{n_high_heat} high-heat  ·  {n_ruptures} ruptures"
            ),
            font=dict(size=13, color=tc["title_color"]),
            x=0.01, xanchor="left",
        ),
        scene=dict(
            bgcolor=tc["scene_bg"],
            xaxis=dict(
                showgrid=False, zeroline=False, showticklabels=False,
                showline=False, showspikes=False, title="",
                backgroundcolor=tc["scene_bg"],
            ),
            yaxis=dict(
                showgrid=False, zeroline=False, showticklabels=False,
                showline=False, showspikes=False, title="",
                backgroundcolor=tc["scene_bg"],
            ),
            zaxis=dict(
                showgrid=True,
                gridcolor=tc["zgrid_color"],
                zeroline=False,
                tickvals=Z_TICKVALS,
                ticktext=Z_TICKTEXT,
                tickfont=dict(size=9, color=tc["tick_color"]),
                showline=False, showspikes=False, title="",
                backgroundcolor=tc["scene_bg"],
            ),
            # Initial camera angle: elevated front-right to reveal Z-stacking
            camera=dict(
                up=dict(x=0, y=0, z=1),
                center=dict(x=0, y=0, z=0),
                eye=dict(x=1.6, y=-1.6, z=1.1),
            ),
            aspectmode="manual",
            aspectratio=dict(x=2.2, y=1.0, z=1.4),
        ),
        showlegend=True,
        legend=dict(
            bgcolor=tc["legend_bg"],
            bordercolor=tc["legend_border"],
            borderwidth=1,
            font=dict(size=11),
            x=1.0, xanchor="right",
            y=1.0, yanchor="top",
        ),
        margin=dict(l=0, r=0, t=40, b=0),
        # uirevision preserves 3D camera orientation across live data refreshes
        uirevision="macro-lattice-3d",
    )
    return fig


# ── Figure B: Entropy & Population Metrics (dual-axis, unchanged) ─────────────
def build_metrics_fig(theme: str = "dark") -> go.Figure:
    tc   = _THEMES.get(theme, _DARK)
    fig  = make_subplots(specs=[[{"secondary_y": True}]])
    hist = _state["history"]

    if hist:
        ts    = [datetime.fromtimestamp(h["t"]) for h in hist]
        pops  = [h["pop"]  for h in hist]
        drags = [h["drag"] for h in hist]

        fig.add_trace(go.Scatter(
            x=ts, y=pops,
            name="Active Nodes",
            mode="lines",
            line=dict(color=tc["pop_color"], width=2),
            fill="tozeroy",
            fillcolor=tc["pop_fill"],
        ), secondary_y=False)

        fig.add_trace(go.Scatter(
            x=ts, y=drags,
            name="Avg Topological Drag",
            mode="lines",
            line=dict(color=tc["drag_color"], width=2),
        ), secondary_y=True)

    fig.update_yaxes(
        title_text="Active Node Population",
        title_font=dict(color=tc["pop_color"], size=11),
        tickfont=dict(color=tc["pop_color"]),
        gridcolor=tc["xgrid_color"],
        secondary_y=False,
    )
    fig.update_yaxes(
        title_text="Systemic Drag  (0=frictionless … F=max gravity)",
        title_font=dict(color=tc["drag_color"], size=11),
        tickfont=dict(color=tc["drag_color"]),
        range=[0, 16],
        tickvals=[0, 5, 10, 15],
        ticktext=["0", "5", "A", "F"],
        secondary_y=True,
    )
    fig.update_xaxes(
        gridcolor=tc["xgrid_color"],
        tickfont=dict(color=tc["tick_color"]),
    )
    fig.update_layout(
        paper_bgcolor=tc["paper_bg"],
        plot_bgcolor=tc["plot_bg"],
        font=dict(color=tc["font_color"], family="monospace, Courier New"),
        title=dict(
            text="Entropy & Population Metrics",
            font=dict(size=13, color=tc["title_color"]),
            x=0.01, xanchor="left", y=0.98, yanchor="top",
        ),
        legend=dict(
            bgcolor=tc["legend_bg"],
            bordercolor=tc["legend_border"],
            borderwidth=1,
            font=dict(size=11),
            x=1.0, xanchor="right",
            y=1.0, yanchor="top",
        ),
        margin=dict(l=70, r=80, t=35, b=40),
        uirevision="metrics",
    )
    return fig


# ── Dash app ──────────────────────────────────────────────────────────────────
app = dash.Dash(
    __name__,
    title="OOI Causal Ledger | 3D Telemetry",
    update_title=None,
    # CR LDD-Alpha8-001: without a viewport meta, mobile browsers render the
    # dashboard at desktop width and shrink it — the root cause of the broken
    # phone layout.  This makes the media queries in assets/theme.css take effect.
    meta_tags=[{"name": "viewport",
                "content": "width=device-width, initial-scale=1"}],
)
# WSGI entrypoint for production servers (e.g. `gunicorn dashboard:server`).
# IMPORTANT: run a SINGLE worker — the ledger-tailing state and the [EXO] ingress
# lifecycle memory are per-process module globals (see ooi_network/deploy/).
server = app.server


# ── Participant capture plane (CR LDD-Alpha7-002, Phase 3) ───────────────────
# The dashboard is the PUBLIC boundary: it serves the capture/grid frontend and
# proxies the participant's status/submit/minutes calls to the localhost-only
# SoA.  The [EXO] boundary token is never involved here (participant capture is a
# public, lower-trust operation).  This module stays crypto-free — it imports
# only capture_store (stdlib) and httpx (a core dep) for the localhost proxy.
import httpx                                                   # noqa: E402
from flask import (                                            # noqa: E402
    request, send_from_directory, jsonify, Response, redirect,
)

CLIENT_CAPTURE_DIR = os.path.join(BASE_DIR, "ooi_network", "client", "capture")
CLIENT_CHAT_DIR    = os.path.join(BASE_DIR, "ooi_network", "client", "chat")
CLIENT_O_DIR       = os.path.join(BASE_DIR, "ooi_network", "client", "o")
CLIENT_SHARED_DIR  = os.path.join(BASE_DIR, "ooi_network", "client", "shared")
CLIENT_SX_DIR      = os.path.join(BASE_DIR, "ooi_social", "client")
CLIENT_CAUSAL_DIR  = os.path.join(BASE_DIR, "ooi_network", "client", "causal")
CLIENT_CONSOLE_DIR = os.path.join(BASE_DIR, "ooi_network", "client", "console")
CLIENT_HISTORY_DIR = os.path.join(BASE_DIR, "ooi_network", "client", "history")
CLIENT_RELATIVITY_DIR = os.path.join(BASE_DIR, "ooi_network", "client", "relativity")
CLIENT_CX_DIR      = os.path.join(BASE_DIR, "ooi_network", "client", "cx")
CLIENT_ATLAS_DIR   = os.path.join(BASE_DIR, "ooi_network", "client", "atlas")
CLIENT_CONTRIB_DIR = os.path.join(BASE_DIR, "ooi_network", "client", "contrib")
SOA_URL = os.environ.get("OOI_SOA_URL", "http://localhost:8000").rstrip("/")


@server.route("/shared/<path:subpath>")
def shared_assets(subpath):
    """Shared OOI design tokens (ooi.css) — the canonical aesthetic linked by
    every participant page (CR LDD-Alpha8-003)."""
    return send_from_directory(CLIENT_SHARED_DIR, subpath)


# ── The SX node mode + surfaces (LM-2 BUILD 1; docs/sx-prior-art-and-port-design.md §3a/§3b) ──
# One codebase, two experiences: OOI_NODE_MODE = ox (default) | sx.  An SX node is a
# CONTROLLED WEB PROPERTY — the SX landing roots the experience; the OX landing stays at /ox.
# The SX registry/ingest are [EXO]/resolver-layer (ooi_social/) — no SoA, no crypto_core.

from ooi_social import ingest as sx_ingest  # noqa: E402
from ooi_social import matters as sx_matters_mod  # noqa: E402  (the matters diode, Alpha 12)
from ooi_social.registry import Registry as SxRegistry  # noqa: E402  (typing/debug aid)


def node_mode() -> str:
    """The node's granted experience — read dynamically so tests/services can switch."""
    mode = os.environ.get("OOI_NODE_MODE", "ox").strip().lower()
    return mode if mode in ("ox", "sx") else "ox"


_SX_KNOWN_PATHS = frozenset({"/sx", "/sx/atlas", "/sx/observatory", "/sx/domicile",
                             "/sx/explainer", "/sx/outline",
                             "/sx/matters", "/sx/matters.json",
                             "/sx/registry", "/sx/personas", "/sx/ingest", "/sx/status"})


@server.before_request
def _sx_mode_gate():
    """THE MODE EXCLUSIVITY RULE (the GIVEN, 2026-07-12): a node set as an OX node cannot
    also be an SX node or REPRESENT as an SX surface — every /sx path 404s unless the node
    runs in SX mode.  In SX mode the gate OWNS the /sx namespace: trailing slashes
    canonicalize and unknown /sx paths 404 here — nothing may fall through to the Dash
    catch-all (which would serve the OX telemetry for any unmatched path).  The root serves
    the SX landing; the OX telemetry stays reachable at /ox."""
    p = request.path
    sx_path = p == "/sx" or p.startswith("/sx/")
    if sx_path and node_mode() != "sx":
        return Response("not found: this node is an OX node — the SX surface is not "
                        "granted here (OOI_NODE_MODE)", status=404,
                        mimetype="text/plain")
    if sx_path and node_mode() == "sx":
        if p != "/sx" and p.endswith("/"):
            canonical = p.rstrip("/") or "/sx"
            qs = request.query_string.decode()
            return redirect(canonical + (f"?{qs}" if qs else ""))
        if p not in _SX_KNOWN_PATHS and not p.startswith("/sx/persona/"):
            return Response("not found on the SX surface", status=404,
                            mimetype="text/plain")
    if node_mode() == "sx":
        if p == "/":
            return redirect("/sx")
        # An SX node never presents the OX dashboard on arbitrary paths: any request that
        # resolved only via the DASH CATCH-ALL (/<path:path> — Dash's deep-link fallback,
        # which answers EVERY unmatched path with the telemetry index) 404s here.  The OX
        # experience stays reachable only through its explicit routes (/ox, the named
        # pages).
        rule = str(request.url_rule) if request.url_rule is not None else ""
        if rule == "/<path:path>":
            return Response("not found on this SX node", status=404,
                            mimetype="text/plain")
    return None


@server.route("/ox")
def ox_landing():
    """The OX landing (the Dash telemetry index) — the alias that keeps the OX experience
    reachable when the node runs in SX mode."""
    return app.index()


@server.route("/sx")
def sx_landing():
    """The SX landing — the three orientations (Domicile · Observatory · Atlas)."""
    return send_from_directory(CLIENT_SX_DIR, "sx.html")


@server.route("/sx/atlas")
def sx_atlas():
    """SX Atlas — being: the map of personas and statements of intent."""
    return send_from_directory(CLIENT_SX_DIR, "sx_atlas.html")


@server.route("/sx/observatory")
def sx_observatory():
    """SX Observatory — knowing: the persona oriented to their interests; the ingress."""
    return send_from_directory(CLIENT_SX_DIR, "sx_observatory.html")


@server.route("/sx/domicile")
def sx_domicile():
    """SX Domicile — the projection: the persona—construct embodiments; the twin."""
    return send_from_directory(CLIENT_SX_DIR, "sx_domicile.html")


@server.route("/sx/explainer")
def sx_explainer():
    """SX understanding Experiment #1 (sxexp-curious-skeptic) — the OOI explained without
    the vocabulary; Observer: 'The Curious Skeptic'.  A static instrument, zero script,
    E-only: nothing a visitor does here is recorded in this build (the deliberate-act
    ledger is BUILD 2 — docs/sx-understanding-experiments-design.md §7)."""
    return send_from_directory(CLIENT_SX_DIR, "sx_explainer.html")


@server.route("/sx/outline")
def sx_outline():
    """The OOI Figurative Outline — the seven-figure transcription (the understanding
    ladder's rung after /sx/explainer); [ENDO]/[EXO] tags kept; persona constructs
    non-canon.  Static, zero script."""
    return send_from_directory(CLIENT_SX_DIR, "sx_outline.html")


@server.route("/sx/matters")
def sx_matters():
    """THE MATTERS OF NOTE — the ingress diode (Alpha 12): the planned/designed-but-unfinished
    business presented 'good for contribution'; a statement of intent to work on delivery is
    the way across.  Server-rendered ZERO-SCRIPT from ooi_social/matters.py (one source of
    truth); E-only — no forms, no tracking (docs/alpha-12-13-public-edition-design.md §6;
    probes PUB-P4 + PUB-P5)."""
    return Response(sx_matters_mod.render_html(), mimetype="text/html; charset=utf-8")


@server.route("/sx/matters.json")
def sx_matters_json():
    """The machine-communicable read of the matters inventory (the /sx/registry precedent)."""
    return jsonify(sx_matters_mod.as_view())


@server.route("/sx/registry")
def sx_registry_json():
    """The accord registry (schema v0) — the whole read: summary + personas + SoIs +
    constructs (with the embodiment handles) + the atlas view."""
    reg = sx_ingest.current_registry()
    return jsonify({"summary": reg.summary(),
                    "personas": [p.__dict__ for p in reg.personas],
                    "sois": [s.__dict__ for s in reg.sois],
                    "constructs": reg.constructs_for(),
                    "atlas": reg.atlas_view()})


@server.route("/sx/personas")
def sx_personas_json():
    reg = sx_ingest.current_registry()
    return jsonify([p.__dict__ for p in reg.personas])


@server.route("/sx/persona/<persona_id>")
def sx_persona_json(persona_id: str):
    """One persona's full read: the version tree (the PHP grammar), the constructs, the
    observatory + domicile views."""
    reg = sx_ingest.current_registry()
    p = reg.persona(persona_id)
    if p is None:
        return jsonify({"error": f"unknown persona: {persona_id}"}), 422
    return jsonify({"persona": p.__dict__,
                    "branches": reg.branches_for(persona_id),
                    "constructs": reg.constructs_for(persona_id),
                    "observatory": reg.observatory_view(persona_id),
                    "domicile": reg.domicile_view(persona_id)})


@server.route("/sx/ingest", methods=["POST"])
def sx_ingest_trigger():
    """Refresh the registry from the sheet's published CSVs (the operator surface kept, v0).
    Graceful: fetch failures fall back to cache/genesis — 422 with detail, never a 500."""
    body = request.get_json(silent=True) or {}
    cache_minutes = int(body.get("cache_minutes", 60))
    try:
        result = sx_ingest.ingest(cache_minutes=cache_minutes)
    except Exception as exc:  # noqa: BLE001 — graceful per the deploy convention
        return jsonify({"error": "ingest failed", "detail": str(exc)}), 422
    return jsonify(result)


@server.route("/sx/status")
def sx_status():
    reg = sx_ingest.current_registry()
    return jsonify({"mode": node_mode(), "summary": reg.summary()})


@server.route("/o")
def oaooa_landing():
    """OaOooa standard protocol page — the platform's terminal/fallback screen
    (CR LDD-Alpha7-004).  State + session detail are read from the URL + the
    /experiment-info proxy client-side."""
    return send_from_directory(CLIENT_O_DIR, "oaooa.html")


@server.route("/capture")
def capture_landing():
    """Serve the mobile capture app.  Validity of experiment_id is confirmed by
    the app's own /status call against the authoritative SoA."""
    if not request.args.get("experiment_id", ""):
        return redirect("/o?state=notfound")
    return send_from_directory(CLIENT_CAPTURE_DIR, "capture.html")


@server.route("/grid")
def grid_landing():
    """Serve the read-only Observatory snapshot grid for an experiment."""
    return send_from_directory(CLIENT_CAPTURE_DIR, "grid.html")


@server.route("/alu")
def alu_landing():
    """Serve the Causal ALU participant compute UI (oxexp-causal-set, Alpha 9).

    The page resolves the experiment via /experiment-info (stage + max_operand →
    which operators + the operand range) and POSTs operations to the /compute
    proxy.  No experiment_id → the OaOooa not-found screen."""
    if not request.args.get("experiment_id", ""):
        return redirect("/o?state=notfound")
    return send_from_directory(CLIENT_CAUSAL_DIR, "compute.html")


@server.route("/onto")
def onto_landing():
    """Serve the onto-epistemic charts page — the live §7 companion to
    docs/onto-epistemic-number.md (the endo/exo complement, the 5th-wall alignment,
    the thick present, and the exo scaling).  Observation only; no experiment_id is
    needed — phase 1 renders the fixed 64-slip table client-side (Chart.js vendored
    at /shared/chart.umd.js).  Phase 2 will feed the live /signature metric."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "onto.html")


@server.route("/slip")
def slip_landing():
    """Serve The Slip experiment page (oxexp-slip) — the figure-2 dynamical reading animation + the
    dataset it generates.  A platform singleton; no experiment_id needed (the page reads /slip/data)."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "slip.html")


@server.route("/double-slip")
def double_slip_landing():
    """Serve The Double Slip experiment page (oxexp-double-slip) — two independent slips (Slip 2
    mirrored over y, origin at 25,0) + the midpoint gap gauge.  A platform singleton; the page
    reads /double-slip/data."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "double-slip.html")


@server.route("/quad-slip")
def quad_slip_landing():
    """Serve The Quad Slip page (oxexp-quad-slip) — four slips in 3D (the double-slip x-pair + a
    z-pair rotated 90° about y), the drag-to-orbit scene + the x/z gap gauge.  The page reads
    /quad-slip/data."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "quad-slip.html")


@server.route("/hinge")
def hinge_landing():
    """Serve The Hinge page (oxexp-hinge, Phase A) — two actors on the shared baseline 'is', the
    effectual trace + the effectual horizon.  The page reads /hinge/data."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "hinge.html")


@server.route("/double-hinge")
def double_hinge_landing():
    """Serve The Double Hinge page (oxexp-double-hinge) — the ontological emergence (being) crossed with
    its onto-epistemic reading (knowing, driven by precision), meeting at the fold. Reads /double-hinge/data."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "double-hinge.html")


@server.route("/quad-hinge")
def quad_hinge_landing():
    """Serve The Quad Hinge page (oxexp-quad-hinge, Phase C) — two folded double-hinges mutually assure a
    shared 0 (the fold) and a 1 (the witness horizon), with the chaos contrast alongside. Reads /quad-hinge/data."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "quad-hinge.html")


@server.route("/xor")
def xor_landing():
    """Serve The XOR Gate page (oxexp-xor) — the open/closed gate from the a-priori + the sponge that absorbs
    (re-grounds) an open difference or leaves a residual E. Reads /xor/data."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "xor.html")


@server.route("/xor-mirror")
def xor_mirror_landing():
    """Serve The XOR Mirror page (oxexp-xor-mirror) — the origin '1' resolved by the back-propagating
    confinements of the triad-of-triads (each a '2 forward, 1 back' step, net → 1); the residual E marked
    as the [EXO]/epistemic (register-2) boundary. Reads /xor-mirror/data."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "xor-mirror.html")


@server.route("/coco")
def coco_landing():
    """Serve the Co-Constructive Optimism page (oxexp-coco) — the cooling curve: the origin being cools
    (structure verified as the confinements come into reach) toward E, the permanent [EXO] residual. Cooling
    = gravity-structural emergence. Reads /coco/data."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "coco.html")


@server.route("/unco")
def unco_landing():
    """Serve The Difference 1 Makes page (oxexp-unco) — un-constructive optimism: the +1 arriving
    on unchanged faces, the Koch-folded cascade (the No-Fold handover), the expansion of space and
    time in eighths with the harmonic axes and the onto-communicable register, the coherence
    ladder, the drain and the spring. Reads /unco/fabric · /unco/laws."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "unco.html")


@server.route("/horizon")
def horizon_landing():
    """Serve The Horizon Hypothesis page (oxexp-horizon) — the relativistic engine's first
    dedicated instrument: being (epoch 0) · knowing (epoch 1) · computing (epoch 2), each a
    non-referential linearity (0,0,0,0,0,0,0,0), folded as typed state resolutions — never a clock
    map — toward 1 = O + C + E at every differential point of sub-spacetime. Reads
    /horizon/acceptance · the seven sealed probes."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "horizon.html")


@server.route("/explainer")
def explainer_landing():
    """Serve the initiative explainer — 'The Universe That Refused to Close': the conjecture
    1 = O + C + E taken literally, the seal-before-run method, the wall-ladder arc, the officers,
    the specificity control, and the external-anchor close. A static reading page (no backend)."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "explainer.html")


@server.route("/walls")
def walls_landing():
    """Serve The Wall Ladder page (oxexp-walls) — the cascade cut 0..11 within the thick present:
    confinement → relaxation (the drivers {0, 2}; the sixth-wall false vacuum), the interference
    record ι + its zero-parameter laws (the lock catches every time), and the signature account
    (register-2, held). Reads /walls/ladder · /walls/record · /walls/schedule · /walls/signature-account."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "walls.html")


@server.route("/rule-space")
def rule_space_landing():
    """Serve the Holographic Relativity III page (oxexp-rule-space) — the 256 elementary rules as synthetic
    agreements on the 84-cycle cage: the spacetime strip, the capacity spectrum (H1), the window-relativity
    ladder (H7). Reads /rule-space/data."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "rule-space.html")


@server.route("/channel")
def channel_landing():
    """Serve The Being Channel page (oxexp-channel) — the capacity band C = signal − noise (the peak at the
    reliable edge ~274/budget) and the budget-dependence (the optimum rate ~ 2^8/budget, the observation-window
    relativity). Reads /channel/sweep + /channel/budget-sweep."""
    return send_from_directory(CLIENT_CAUSAL_DIR, "channel.html")


@server.route("/history")
def history_landing():
    """Serve the read-only Causal History viewer (oxexp-causal-history, Alpha 10) —
    the addressed, drag-weighted causal poset grown from a paired Causal ALU's work.
    The page resolves the experiment via /experiment-info and reads /history-data."""
    if not request.args.get("experiment_id", ""):
        return redirect("/o?state=notfound")
    return send_from_directory(CLIENT_HISTORY_DIR, "history.html")


@server.route("/cx")
def cx_landing():
    """Serve the read-only CX registry view (oxexp-cx, Alpha 13) — the 19th-position
    confinement: personas and their phase-locked, moment-keyed code commitments.  The page
    reads the /cx/registry proxy (no experiment_id needed — CX is the singleton confinement)."""
    return send_from_directory(CLIENT_CX_DIR, "cx.html")


@server.route("/atlas")
def atlas_landing():
    """Serve the OOI Atlas — the three-layer self-presenting map: the Idea Model encapsulating the CX/OX/SX
    logical models, built upon the LDD Complex Theory. Reads the live registries + serves the codebase's own
    docs as content (/atlas/doc). Design: docs/ooi-atlas-design.md."""
    return send_from_directory(CLIENT_ATLAS_DIR, "atlas.html")


# The Atlas docs-as-content allow-list (Phase 2): the diagram nodes open these repo .md files in place.
# A FIXED whitelist (no traversal, .md only) -> the Atlas presents the codebase's own docs without exposing
# arbitrary files. Paths are repo-root-relative (BASE_DIR).
ATLAS_DOCS = frozenset({
    "README.md",
    "ooi_network/README.md",
    "ooi_network/docs/cx-experiment-design.md",
    "ooi_network/docs/grants-verification-raci-design.md",
    "ooi_network/docs/roadmap-alpha-to-beta.md",
    "ooi_network/docs/federation-root-handshake-design.md",
    "ooi_network/docs/federation-clustering-design.md",
    "ooi_network/docs/causal-actor-iam-design.md",
    "ooi_network/docs/onto-epistemic-number.md",
    "ooi_network/docs/oxexp-slip-design.md",
    "ooi_network/docs/oxexp-double-slip-design.md",
    "ooi_network/docs/oxexp-quad-slip-design.md",
    "ooi_network/docs/oxexp-hinge-design.md",
    "ooi_network/docs/oxexp-double-hinge-design.md",
    "ooi_network/docs/oxexp-quad-hinge-design.md",
    "ooi_network/docs/oxexp-xor-design.md",
    "ooi_network/docs/oxexp-xor-mirror-design.md",
    "ooi_network/docs/oxexp-channel-design.md",
    "ooi_network/docs/oxexp-coco-design.md",
    "ooi_network/docs/oxexp-walls-design.md",
    "ooi_network/docs/oxexp-unco-design.md",
    "ooi_network/docs/oxexp-horizon-design.md",
    "ooi_network/docs/axiom-of-ontological-coherence.md",
    "ooi_network/docs/linked-digital-dynamics.md",
    "ooi_network/docs/complex-theory-completion.md",
    "ooi_network/docs/triad-participation-review.md",
    "ooi_network/docs/sx-prior-art-and-port-design.md",
    "ooi_network/docs/oaooa-jurisdiction-sync-and-modules-design.md",
    "ooi_network/docs/solid-domicile-fit-design.md",
    "ooi_network/docs/pareto-observatory-fit-design.md",
    "ooi_network/docs/oxexp-holographic-relativity-design.md",
    "ooi_network/docs/oxexp-holographic-relativity-3-design.md",
    "ooi_network/docs/ooi-atlas-design.md",
    "ooi_network/experiments/oxexp-cx/README.md",
    "ooi_network/deploy/code-anchor-infrastructure.md",
    "ooi_oaooa/DESIGN.md",
    "ooi_oaooa/README.md",
    "ooi_oaooa/docs/status-and-follow-on.md",
    "ooi_oaooa/TOOLCHAIN.md",
    "ooi_oaooa/core/README.md",
    "ooi_network/docs/oaooa-loop-and-scale-invariance.md",
    "ooi_network/docs/oaooa-self-agreement-design.md",
    "ooi_network/docs/ooi-social-sx-design.md",
    "ooi_network/docs/sx-understanding-experiments-design.md",
    "ooi_network/docs/alpha-12-13-public-edition-design.md",
})


@server.route("/atlas/doc")
def atlas_doc():
    """Serve a WHITELISTED codebase .md as raw markdown (the Atlas docs-as-content). Only paths in
    ATLAS_DOCS are served; the page renders the markdown client-side."""
    p = (request.args.get("path") or "").strip()
    if p not in ATLAS_DOCS:
        return jsonify({"error": "not in the atlas allow-list"}), 404
    full = os.path.abspath(os.path.join(BASE_DIR, p))
    if not full.startswith(os.path.abspath(BASE_DIR)) or not full.endswith(".md"):
        return jsonify({"error": "forbidden"}), 403
    try:
        with open(full, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return jsonify({"error": "doc not found on this node"}), 404
    return Response(text, mimetype="text/markdown; charset=utf-8")


# Images an Atlas doc may embed (e.g. docs/figures/FIGURE-2.png). A dir-prefixed allow-list + image
# extensions + no traversal -- only figure assets, never arbitrary files.
ATLAS_ASSET_DIRS = ("ooi_network/docs/figures/",            # doc illustrations (private origin)
                    "ooi_network/client/causal/figures/")   # runtime gallery assets (public edition)
ATLAS_ASSET_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".svg")


@server.route("/atlas/asset")
def atlas_asset():
    """Serve a WHITELISTED image referenced by an Atlas doc (figures only)."""
    p = (request.args.get("path") or "").strip().replace("\\", "/")
    full = os.path.abspath(os.path.join(BASE_DIR, p))
    if (not full.startswith(os.path.abspath(BASE_DIR) + os.sep)
            or not p.lower().endswith(ATLAS_ASSET_EXTS)
            or not any(p.startswith(d) for d in ATLAS_ASSET_DIRS)):
        return jsonify({"error": "forbidden"}), 404
    if not os.path.isfile(full):
        return jsonify({"error": "asset not found on this node"}), 404
    return send_from_directory(os.path.dirname(full), os.path.basename(full))


@server.route("/relativity")
def relativity_landing():
    """Serve the Holographic Relativity viewer (oxexp-holographic-relativity, Alpha 10) —
    two observer frames + the 4×21 phase-locked microstate + the sheared exhaust. Each
    slider/step is a caused tick (POST /relativity-tick); there is no free-running loop."""
    if not request.args.get("experiment_id", ""):
        return redirect("/o?state=notfound")
    return send_from_directory(CLIENT_RELATIVITY_DIR, "relativity.html")


_CONTRIB_SLUG_CHARS = set("abcdefghijklmnopqrstuvwxyz0123456789-")


@server.route("/contrib/effect-variant/primitive", methods=["POST"])
def contrib_effect_variant_primitive_proxy():
    """Proxy → SoA: CONTRIB W0 — the effect primitive (starl3n effect-variant)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/contrib/effect-variant/primitive", json=body, timeout=60.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/contrib/effect-variant/cascade", methods=["POST"])
def contrib_effect_variant_cascade_proxy():
    """Proxy → SoA: CONTRIB W1 — the walled cascade (recorded for config='effect')."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/contrib/effect-variant/cascade", json=body, timeout=60.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/contrib/effect-variant/publish", methods=["POST"])
def contrib_effect_variant_publish_proxy():
    """Proxy → SoA: CONTRIB — publish the recorded runs (contrib_dataset, attributed)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/contrib/effect-variant/publish", json=body, timeout=180.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/contrib/effect-variant/data")
def contrib_effect_variant_data_proxy():
    """Proxy → SoA: CONTRIB — the recorded effect-variant dataset."""
    try:
        r = httpx.get(f"{SOA_URL}/contrib/effect-variant/data", timeout=30.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/contrib/<slug>")
def contrib_landing(slug):
    """Serve a CONTRIBUTED experiment page (docs/contrib-experiments-design.md).

    Generic — one route for every contrib experiment: a strict slug guard (lowercase kebab,
    no traversal) + file existence, so only pages that actually ship under client/contrib/
    resolve. The page itself carries the shared .contrib-banner (the visible register)."""
    s = (slug or "").strip()
    if (not s or len(s) > 64 or s[0] == "-"
            or any(ch not in _CONTRIB_SLUG_CHARS for ch in s)):
        return jsonify({"error": "not found"}), 404
    if not os.path.isfile(os.path.join(CLIENT_CONTRIB_DIR, f"{s}.html")):
        return jsonify({"error": "contrib page not found"}), 404
    return send_from_directory(CLIENT_CONTRIB_DIR, f"{s}.html")


@server.route("/capture-assets/<path:subpath>")
def capture_assets(subpath):
    """Static css/js for the capture + grid pages."""
    return send_from_directory(CLIENT_CAPTURE_DIR, subpath)


@server.route("/captures/<experiment_id>/<path:filename>")
def serve_capture_image(experiment_id, filename):
    """Serve a stored capture image (same-origin → CSP img-src 'self')."""
    return send_from_directory(str(capture_store.base_dir() / experiment_id), filename)


# ── Encrypted-chat experiment (CR LDD-Alpha7-003) ────────────────────────────
@server.route("/chat")
def chat_landing():
    """Serve the scope-locked single-tunnel chat client.  The client resolves +
    validates the experiment via /experiment-info before opening the gateway WS."""
    if not request.args.get("experiment_id", ""):
        return redirect("/o?state=notfound")
    return send_from_directory(CLIENT_CHAT_DIR, "chat.html")


@server.route("/experiment-info")
def experiment_info():
    """Proxy → SoA: one experiment's manifest (channel, slug, engine, …).

    The chat client uses this to discover the channel to join and to detect a
    retired/unknown experiment (404 → 'this chat has closed')."""
    eid = request.args.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.get(f"{SOA_URL}/experiments/{eid}", timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/echo", methods=["POST"])
def echo_proxy():
    """Proxy → SoA: project an author's intent (emoji) into a host channel as an
    Ontological Echo swarm (CR LDD-Alpha7-005)."""
    body = request.get_json(silent=True) or {}
    eid = body.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.post(
            f"{SOA_URL}/experiments/{eid}/echo",
            json={"author_node_id": body.get("author_node_id"),
                  "emoji": body.get("emoji", "smile")},
            timeout=10.0,
        )
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/compute", methods=["POST"])
def compute_proxy():
    """Proxy → SoA: resolve one Causal ALU operation through the [ENDO] topology
    (oxexp-causal-set, Alpha 9)."""
    body = request.get_json(silent=True) or {}
    eid = body.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.post(
            f"{SOA_URL}/experiments/{eid}/compute",
            json={"operator": body.get("operator"), "operands": body.get("operands")},
            timeout=15.0,
        )
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/slip/run", methods=["POST"])
def slip_run_proxy():
    """Proxy → SoA: run one figure-2 reading of the slip and record it (oxexp-slip)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/slip/run", json=body, timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/slip/data")
def slip_data_proxy():
    """Proxy → SoA: the recorded slip-run dataset (oxexp-slip)."""
    try:
        r = httpx.get(f"{SOA_URL}/slip/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/double-slip/run", methods=["POST"])
def double_slip_run_proxy():
    """Proxy → SoA: run one double-slip reading and record it (oxexp-double-slip)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/double-slip/run", json=body, timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/double-slip/data")
def double_slip_data_proxy():
    """Proxy → SoA: the recorded double-slip dataset (oxexp-double-slip)."""
    try:
        r = httpx.get(f"{SOA_URL}/double-slip/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/double-slip/sweep", methods=["POST"])
def double_slip_sweep_proxy():
    """Proxy → SoA: sweep Slip 2's origin-x and read the gap band at each (the differential)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/double-slip/sweep", json=body, timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/quad-slip/run", methods=["POST"])
def quad_slip_run_proxy():
    """Proxy → SoA: run one quad-slip reading and record it (oxexp-quad-slip)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/quad-slip/run", json=body, timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/quad-slip/baseline", methods=["POST"])
def quad_slip_baseline_proxy():
    """Proxy → SoA: run + record the pinned canonical baseline reference (always the identical row)."""
    try:
        r = httpx.post(f"{SOA_URL}/quad-slip/baseline", timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/quad-slip/sweep", methods=["POST"])
def quad_slip_sweep_proxy():
    """Proxy → SoA: sweep z_detune and read the winding ratio + y-amplitude (the mode-locking test)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/quad-slip/sweep", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/quad-slip/data")
def quad_slip_data_proxy():
    """Proxy → SoA: the recorded quad-slip dataset (oxexp-quad-slip)."""
    try:
        r = httpx.get(f"{SOA_URL}/quad-slip/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/hinge/run", methods=["POST"])
def hinge_run_proxy():
    """Proxy → SoA: run + record one hinge reading (oxexp-hinge)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/hinge/run", json=body, timeout=60.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/hinge/laps-sweep", methods=["POST"])
def hinge_laps_sweep_proxy():
    """Proxy → SoA: the laps octave staircase (residual/horizon vs 2^n) — the emergence + horizon over laps."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/hinge/laps-sweep", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/hinge/data")
def hinge_data_proxy():
    """Proxy → SoA: the recorded hinge dataset (oxexp-hinge)."""
    try:
        r = httpx.get(f"{SOA_URL}/hinge/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/double-hinge/run", methods=["POST"])
def double_hinge_run_proxy():
    """Proxy → SoA: run + record one double-hinge reading (being × the precision sweep)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/double-hinge/run", json=body, timeout=60.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/double-hinge/cross", methods=["POST"])
def double_hinge_cross_proxy():
    """Proxy → SoA: the coherent-Pi-vs-difference sweep (coherence is a property of the ground)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/double-hinge/cross", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/double-hinge/pi-sweep", methods=["POST"])
def double_hinge_pi_sweep_proxy():
    """Proxy → SoA: the fractional-Pi sweep that pins the fold (slip = 0)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/double-hinge/pi-sweep", json=body, timeout=60.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/double-hinge/data")
def double_hinge_data_proxy():
    """Proxy → SoA: the recorded double-hinge dataset (oxexp-double-hinge)."""
    try:
        r = httpx.get(f"{SOA_URL}/double-hinge/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/quad-hinge/run", methods=["POST"])
def quad_hinge_run_proxy():
    """Proxy → SoA: run + record one quad (two folded double-hinges, parallel XOR co-measure)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/quad-hinge/run", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/quad-hinge/chaos", methods=["POST"])
def quad_hinge_chaos_proxy():
    """Proxy → SoA: the fold-fixed-point vs being-moving-target contrast (the anti-chaos rule)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/quad-hinge/chaos", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/quad-hinge/data")
def quad_hinge_data_proxy():
    """Proxy → SoA: the recorded quad-hinge dataset (oxexp-quad-hinge)."""
    try:
        r = httpx.get(f"{SOA_URL}/quad-hinge/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/xor/run", methods=["POST"])
def xor_run_proxy():
    """Proxy → SoA: present a claim to the XOR gate + sponge (oxexp-xor)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/xor/run", json=body, timeout=90.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/xor/grounding-sweep", methods=["POST"])
def xor_grounding_sweep_proxy():
    """Proxy → SoA: the grounding transition (E → 0 when the claim folds)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/xor/grounding-sweep", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/xor/data")
def xor_data_proxy():
    """Proxy → SoA: the recorded xor dataset (oxexp-xor)."""
    try:
        r = httpx.get(f"{SOA_URL}/xor/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/xor-mirror/run", methods=["POST"])
def xor_mirror_run_proxy():
    """Proxy → SoA: resolve the origin '1' by the back-propagating confinements at a laps budget (oxexp-xor-mirror)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/xor-mirror/run", json=body, timeout=90.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/xor-mirror/data")
def xor_mirror_data_proxy():
    """Proxy → SoA: the recorded xor-mirror dataset (oxexp-xor-mirror)."""
    try:
        r = httpx.get(f"{SOA_URL}/xor-mirror/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/coco/cool", methods=["POST"])
def coco_cool_proxy():
    """Proxy → SoA: the coco cooling curve — structure verified as the budget grows, T → E (oxexp-coco)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/cool", json=body, timeout=90.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/coco/residual-test", methods=["POST"])
def coco_residual_test_proxy():
    """Proxy → SoA: the flagged overshoot-vs-moment-cell check (oxexp-coco). Builds the channel grid (~60s)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/residual-test", json=body, timeout=150.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/coco/holography", methods=["POST"])
def coco_holography_proxy():
    """Proxy → SoA: the Koch/holographic selection probe — admissible-perimeter law + screens chain (oxexp-coco).
    First call builds the 8-channel pool + the ladder (~1–2 min)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/holography", json=body, timeout=300.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/coco/boot-comb", methods=["POST"])
def coco_boot_comb_proxy():
    """Proxy → SoA: the boot table + the quad comb + the E near-identity (oxexp-coco §8.1–8.2)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/boot-comb", json=body, timeout=300.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/coco/freeze", methods=["POST"])
def coco_freeze_proxy():
    """Proxy → SoA: B2 freeze — the order parameter vs scale/budget/time; the 2-cells lock (oxexp-coco §10)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/freeze", json=body, timeout=300.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/coco/melt", methods=["POST"])
def coco_melt_proxy():
    """Proxy → SoA: B2 melt — the pocket map per scale + budget persistence (oxexp-coco §10)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/melt", json=body, timeout=300.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/coco/binding-well", methods=["POST"])
def coco_binding_well_proxy():
    """Proxy → SoA: B3 binding well — the terraced alignment landscape (lock vs melt cracks) (oxexp-coco §11)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/binding-well", json=body, timeout=300.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/coco/fdv-chain", methods=["POST"])
def coco_fdv_chain_proxy():
    """Proxy → SoA: B3 FDV chain — the zero-slip screens + the origin's ×256 return + the two planes (§11)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/fdv-chain", json=body, timeout=300.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/coco/diode-bond", methods=["POST"])
def coco_diode_bond_proxy():
    """Proxy → SoA: B4 diode bond — no free color; lock/melt walls; the base-anchored diode (oxexp-coco §12)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/diode-bond", json=body, timeout=300.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/coco/bundle-kinematics", methods=["POST"])
def coco_bundle_kinematics_proxy():
    """Proxy → SoA: B4 bundle kinematics — pinning + the budget-invariant orbit (oxexp-coco §12)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/bundle-kinematics", json=body, timeout=300.0)
        return jsonify(r.json()), r.status_code
    except httpx.HTTPError:
        return jsonify({"error": "SoA unreachable"}), 502


@server.route("/coco/running-e", methods=["POST"])
def coco_running_e_proxy():
    """Proxy → SoA: the running of E across windows — E_edge → 144/815, E_mean = the operational lag (§8.4).
    k_max 9–11 folds the ladder deep on the first call (~minutes) — hence the long timeout."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/coco/running-e", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/ladder", methods=["POST"])
def walls_ladder_proxy():
    """Proxy → SoA: cut-and-relax the twelve walls (the ideal ladder; pure arithmetic — instant).
    Records the run (oxexp-walls)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/ladder", json=body, timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/record", methods=["POST"])
def walls_record_proxy():
    """Proxy → SoA: the interference record ι re-extracted from the frozen substrate (oxexp-walls T3).
    The deep rungs 9..11 run at laps 2^18..2^20 on the first call (~minutes) — hence the long timeout."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/record", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/schedule", methods=["POST"])
def walls_schedule_proxy():
    """Proxy → SoA: the laws + the schedule verdicts (oxexp-walls T4/T6). Uses the cached record —
    the first call may compute the deep rungs (~minutes)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/schedule", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/signature-account", methods=["POST"])
def walls_signature_account_proxy():
    """Proxy → SoA: the signature account (oxexp-walls T7/H5 — register-2, held). The first call may
    compute the deep rungs (~minutes)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/signature-account", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/fifth-triad", methods=["POST"])
def walls_fifth_triad_proxy():
    """Proxy → SoA: the fifth triad beyond the bus (oxexp-walls W-E) — the sealed two-frame verdict;
    pinned (instant) unless {"live": true} re-runs the folds (~1–2 min)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/fifth-triad", json=body, timeout=300.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/sixth-triad", methods=["POST"])
def walls_sixth_triad_proxy():
    """Proxy → SoA: the sixth triad + 1/3 to state 21 (oxexp-walls W-F) — the sealed two-track
    verdict; pinned (instant) unless {"live": true} re-runs the folds (~16 min)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/sixth-triad", json=body, timeout=1200.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/account-stack", methods=["POST"])
def walls_account_stack_proxy():
    """Proxy → SoA: the account stack (oxexp-walls W-G) — the detune completed: −1 / 0 / +1 across
    the three epochs; retrodiction + the sign ties. First call may fold the frozen ladder (~minutes)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/account-stack", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/officers", methods=["POST"])
def walls_officers_proxy():
    """Proxy → SoA: the officers (oxexp-walls W-H) — Euler's 36 within the stack: the confinement
    signatures {2, 6}; the membrane lift 9 → 18 → 36; the collapse theorem; the sealed ½-search
    verdict (FOUND). Instant (pinned + exact re-verifications)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/officers", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/unco/fabric", methods=["POST"])
def unco_fabric_proxy():
    """Proxy → SoA: the space-time fabric (oxexp-unco) — pure arithmetic, instant. Records the run."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/unco/fabric", json=body, timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/unco/laws", methods=["POST"])
def unco_laws_proxy():
    """Proxy → SoA: the fabric's laws H2..H5 (oxexp-unco U-B) — exact identities, instant."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/unco/laws", json=body, timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/unco/ejection", methods=["POST"])
def unco_ejection_proxy():
    """Proxy → SoA: the ejection readout (oxexp-unco U-F/U-G) — the hold family, the halving law,
    the pro-causal channels. Pinned instant; live re-reads the walls pins (instant)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/unco/ejection", json=body, timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/unco/mirror", methods=["POST"])
def unco_mirror_proxy():
    """Proxy → SoA: the U-H mirror attribution (oxexp-unco campaign 2) — pinned instant; live
    re-runs the frozen xor-mirror ladder (~seconds)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/unco/mirror", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/unco/cooling", methods=["POST"])
def unco_cooling_proxy():
    """Proxy → SoA: the U-J cooling-epoch ejection (oxexp-unco campaign 2) — pinned instant; live
    re-runs coco.freeze + the pocket maps (~minutes)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/unco/cooling", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/unco/triangulate", methods=["POST"])
def unco_triangulate_proxy():
    """Proxy → SoA: the U-K triangulation capstone (oxexp-unco campaign 2) — pinned instant;
    live recomputes running_E on the cached ladder (instant)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/unco/triangulate", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/unco/cross", methods=["POST"])
def unco_cross_proxy():
    """Proxy → SoA: the U-D cross-engine tooth (oxexp-unco H6) — pinned instant; {"live": true}
    regenerates the comb on the frozen quad-slip baseline (~seconds)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/unco/cross", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/acceptance", methods=["POST"])
def horizon_acceptance_proxy():
    """Proxy → SoA: THE GATE (oxexp-horizon) — the exact gate census (16/20/5/225), the ANF spot
    identities, the fold arithmetic, the stack emission, the pinned-vs-live re-verification, and
    the live zero-rules triple (rule 0 / rule 1 / rule 255). Instant-to-seconds."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/acceptance", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/impedance", methods=["POST"])
def horizon_impedance_proxy():
    """Proxy → SoA: HZ-A the impedance table (oxexp-horizon P1) — interior par · surface ¼ ·
    plane 4/3. Pinned once read; {"live": true} re-runs the cheap slices."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/impedance", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/double-not", methods=["POST"])
def horizon_double_not_proxy():
    """Proxy → SoA: HZ-B the double NOT (oxexp-horizon P5+P6) — −1 —NOT→ 0 —NOT→ +1 from the
    membrane; ¼ per stroke; the fold at ½; the balanced book."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/double-not", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/carrier", methods=["POST"])
def horizon_carrier_proxy():
    """Proxy → SoA: HZ-C the carrier (oxexp-horizon P2) — the (0,0,−1) quantum: O-dark, C-dark,
    E = −1; the sealed mass candidate set. The first live read may fold the deep rungs (~minutes)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/carrier", json=body, timeout=1200.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/eight-zeros", methods=["POST"])
def horizon_eight_zeros_proxy():
    """Proxy → SoA: HZ-D the eight zeros (oxexp-horizon) — rule 0 / rule 255 the non-referential
    pair; rule 1 = '1 = (0,0,0)' the minimal confined existence (Z = 2)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/eight-zeros", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/ledger", methods=["POST"])
def horizon_ledger_proxy():
    """Proxy → SoA: HZ-E the ledger (oxexp-horizon P3+P4) — the ¼ inflow never overdrawn; the
    being-effect = the E-account; the knowing-effect = grounded structure (the write-back ties)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/ledger", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/gate-memory", methods=["POST"])
def horizon_gate_memory_proxy():
    """Proxy → SoA: HZ-F gates → memory (oxexp-horizon P7) — the 16/20/5/225 census joined to the
    measured marker sets; the affine plane closed to the existence band; A singular."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/gate-memory", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/ledger-depth", methods=["POST"])
def horizon_ledger_depth_proxy():
    """Proxy → SoA: HZ-H the ledger at depth (oxexp-horizon campaign 2)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/ledger-depth", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/circulation", methods=["POST"])
def horizon_circulation_proxy():
    """Proxy → SoA: HZ-I the circulation asymmetry (oxexp-horizon campaign 2)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/circulation", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/three-nulls", methods=["POST"])
def horizon_three_nulls_proxy():
    """Proxy → SoA: HZ-J the three eight-zero linearities (oxexp-horizon campaign 2)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/three-nulls", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/period-primes", methods=["POST"])
def horizon_period_primes_proxy():
    """Proxy → SoA: HZ-K the primes (oxexp-horizon campaign 2)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/period-primes", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/unnatural-census", methods=["POST"])
def horizon_unnatural_census_proxy():
    """Proxy → SoA: HZ-L the unnatural census (oxexp-horizon campaign 3)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/unnatural-census", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/transport-census", methods=["POST"])
def horizon_transport_census_proxy():
    """Proxy → SoA: HZ-M the transport census (oxexp-horizon campaign 3)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/transport-census", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/assemble-second", methods=["POST"])
def horizon_assemble_second_proxy():
    """Proxy → SoA: HZ-N the second assembly (oxexp-horizon campaign 3)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/assemble-second", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/mathematician", methods=["POST"])
def horizon_mathematician_proxy():
    """Proxy → SoA: HZ-O the mathematician's instrument (oxexp-horizon campaign 4)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/mathematician", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/five-components", methods=["POST"])
def horizon_five_components_proxy():
    """Proxy → SoA: HZ-P the five components (oxexp-horizon campaign 4)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/five-components", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/interference", methods=["POST"])
def horizon_interference_proxy():
    """Proxy → SoA: HZ-Q the mathematician's interference (oxexp-horizon campaign 4)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/interference", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/spanning-gap", methods=["POST"])
def horizon_spanning_gap_proxy():
    """Proxy → SoA: HZ-S the spanning tree & the structural gap (oxexp-horizon campaign 4)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/spanning-gap", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/postures", methods=["POST"])
def horizon_postures_proxy():
    """Proxy → SoA: HZ-T the three postures (oxexp-horizon campaign 5)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/postures", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/left-face", methods=["POST"])
def horizon_left_face_proxy():
    """Proxy → SoA: HZ-U the left face −0 = 1 + P − N (oxexp-horizon campaign 5)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/left-face", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/assemble-left", methods=["POST"])
def horizon_assemble_left_proxy():
    """Proxy → SoA: HZ-V the left-face assembly (oxexp-horizon campaign 5)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/assemble-left", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/calibration", methods=["POST"])
def horizon_calibration_proxy():
    """Proxy → SoA: HZ-W the calibration of '2' (oxexp-horizon campaign 6)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/calibration", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/specificity", methods=["POST"])
def horizon_specificity_proxy():
    """Proxy → SoA: HZ-X the specificity of '2' (oxexp-horizon campaign 6)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/specificity", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/ingress", methods=["POST"])
def horizon_ingress_proxy():
    """Proxy → SoA: HZ-Y the ingress / the diode closed (oxexp-horizon campaign 6)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/ingress", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/external-history", methods=["POST"])
def horizon_external_history_proxy():
    """Proxy → SoA: HZ-Z the external history (oxexp-horizon campaign 7)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/external-history", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/interstitials", methods=["POST"])
def horizon_interstitials_proxy():
    """Proxy → SoA: HZ-AA the seven interstitials (oxexp-horizon campaign 7)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/interstitials", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/resolution", methods=["POST"])
def horizon_resolution_proxy():
    """Proxy → SoA: HZ-AB the resolution / the orientation fold (oxexp-horizon campaign 7)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/resolution", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/publish", methods=["POST"])
def horizon_publish_proxy():
    """Proxy → SoA: HZ-EXT the external anchor (oxexp-horizon) — the campaign-1 dataset to CKAN
    (live when OOI_CKAN_* is set; the dummy-node fallback otherwise)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/publish", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/horizon/assemble", methods=["POST"])
def horizon_assemble_proxy():
    """Proxy → SoA: HZ-G the assembly (oxexp-horizon capstone) — the fold of the six probes;
    ASSEMBLED / OPEN-EDGE / KILLED. Records one row per read."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/horizon/assemble", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/comb-seats", methods=["POST"])
def walls_comb_seats_proxy():
    """Proxy → SoA: the comb-seat campaign (oxexp-walls W-J/W-K) — the seat anatomy + the member
    tie + the firing-law verdicts. Pinned (instant); {"live": true} re-runs the instrument."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/comb-seats", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/control", methods=["POST"])
def walls_control_proxy():
    """Proxy → SoA: the conjecture-perturbation control (oxexp-walls W-I) — the specificity of the
    theorem chain over the sealed ten-axiom menu. Instant."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/control", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/walls/publish", methods=["POST"])
def walls_publish_proxy():
    """Proxy → SoA: the external anchor (oxexp-walls W-D) — the walls dataset to CKAN (live when
    configured, else the dummy-node fallback). First call may fold the frozen ladder (~minutes)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/walls/publish", json=body, timeout=600.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/coco/data")
def coco_data_proxy():
    """Proxy → SoA: the recorded coco dataset (oxexp-coco)."""
    try:
        r = httpx.get(f"{SOA_URL}/coco/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/run", methods=["POST"])
def rule_space_run_proxy():
    """Proxy → SoA: one caused rule evaluation on the 84-ring — the battery + the strip (HR-III)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/run", json=body, timeout=60.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/sweep", methods=["POST"])
def rule_space_sweep_proxy():
    """Proxy → SoA: the 256-rule capacity spectrum (recorded; H1/H2 verdicts) (HR-III)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/sweep", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/h7", methods=["POST"])
def rule_space_h7_proxy():
    """Proxy → SoA: the window-relativity ladder for one rule (H7) (HR-III)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/h7", json=body, timeout=90.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/classes", methods=["POST"])
def rule_space_classes_proxy():
    """Proxy → SoA: the 88 true units — the mirror-group census + capacity coherence (HR-III B)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/classes", json=body, timeout=90.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/diode", methods=["POST"])
def rule_space_diode_proxy():
    """Proxy → SoA: the dual-observer diode run + the H8 directional MI (HR-III B)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/diode", json=body, timeout=90.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/ether", methods=["POST"])
def rule_space_ether_proxy():
    """Proxy → SoA: the ether clock — the layered symmetry + decomposition + drift alphabet (HR-III C)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/ether", json=body, timeout=90.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/perimeter", methods=["POST"])
def rule_space_perimeter_proxy():
    """Proxy → SoA: the admissible-perimeter law in rule space (H5) (HR-III C)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/perimeter", json=body, timeout=90.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/migration", methods=["POST"])
def rule_space_migration_proxy():
    """Proxy → SoA: the H7 migration census over all 256 (HR-III C)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/migration", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/e-band", methods=["POST"])
def rule_space_e_band_proxy():
    """Proxy → SoA: the E-band (H6) + the impedance census over all 256 (HR-III D)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/e-band", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/publish", methods=["POST"])
def rule_space_publish_proxy():
    """Proxy → SoA: publish the 256-rule E-band/impedance dataset to CKAN (HR-III D artifact)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/publish", json=body, timeout=180.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/trust-ladder", methods=["POST"])
def rule_space_trust_ladder_proxy():
    """Proxy → SoA: the trust-ladder ensemble — the H9–H12 battery (HR-III E)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/rule-space/trust-ladder", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/rule-space/data")
def rule_space_data_proxy():
    """Proxy → SoA: the recorded rule-space dataset (oxexp-rule-space)."""
    try:
        r = httpx.get(f"{SOA_URL}/rule-space/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/channel/sweep", methods=["POST"])
def channel_sweep_proxy():
    """Proxy → SoA: the being-channel capacity band at a budget (oxexp-channel). First call builds the grid (~60s)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/channel/sweep", json=body, timeout=150.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/channel/budget-sweep", methods=["POST"])
def channel_budget_sweep_proxy():
    """Proxy → SoA: the optimum rate vs the observation budget (the window relativity, ~2^8/budget)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/channel/budget-sweep", json=body, timeout=150.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/channel/co-construct", methods=["POST"])
def channel_co_construct_proxy():
    """Proxy → SoA: phase-2 co-construction — N instruments' orthogonality + effective channels (oxexp-channel)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/channel/co-construct", json=body, timeout=90.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/channel/orthogonality-sweep", methods=["POST"])
def channel_orthogonality_sweep_proxy():
    """Proxy → SoA: phase-2 orthogonality sweep — decorrelation → orthogonality (the attractor)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/channel/orthogonality-sweep", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/channel/grid", methods=["POST"])
def channel_grid_proxy():
    """Proxy → SoA: phase-2b epistemic grid — the per-tick lattice (PR + blind moments) at resolution K."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/channel/grid", json=body, timeout=120.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/channel/grid-sweep", methods=["POST"])
def channel_grid_sweep_proxy():
    """Proxy → SoA: phase-2b capacity band over the grid resolution K (the window relativity of the lattice)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/channel/grid-sweep", json=body, timeout=150.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/channel/slot-scaling", methods=["POST"])
def channel_slot_scaling_proxy():
    """Proxy → SoA: phase-2b slot scaling — does the grid lock or grow with the run length (the moment-width invariant)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/channel/slot-scaling", json=body, timeout=180.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/channel/confinement", methods=["POST"])
def channel_confinement_proxy():
    """Proxy → SoA: phase-2b confinement surface — space×time uncertainty relation (window×K≈L, the optimal ratio)."""
    body = request.get_json(silent=True) or {}
    try:
        r = httpx.post(f"{SOA_URL}/channel/confinement", json=body, timeout=180.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/channel/data")
def channel_data_proxy():
    """Proxy → SoA: the recorded channel dataset (oxexp-channel)."""
    try:
        r = httpx.get(f"{SOA_URL}/channel/data", timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/potentiate", methods=["POST"])
def potentiate_proxy():
    """Proxy → SoA: grow a Causal ALU hypothesis result into knowledge — potentiate the
    operands (real VDF work) and re-resolve (oxexp-causal-set, Ring 3)."""
    body = request.get_json(silent=True) or {}
    eid = body.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.post(
            f"{SOA_URL}/experiments/{eid}/potentiate",
            json={"operator": body.get("operator"), "operands": body.get("operands")},
            timeout=30.0,                                      # the slow loop: real VDF work
        )
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/signature")
def signature_proxy():
    """Proxy → SoA: the substrate's measured signature (oxexp-causal-set) for the /alu panel."""
    eid = request.args.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.get(
            f"{SOA_URL}/experiments/{eid}/signature",
            params={"rng": request.args.get("rng", "8")}, timeout=20.0,
        )
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/history-data")
def history_data_proxy():
    """Proxy → SoA: the accreted causal-history topology (addressed nodes) for the
    /history viewer (oxexp-causal-history, Alpha 10)."""
    eid = request.args.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.get(f"{SOA_URL}/experiments/{eid}/history", timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/verify", methods=["POST"])
def verify_proxy():
    """Proxy → SoA: Fast Delta Verification of a claimed causal-history node — the
    cheap OPERATE path, relational re-arrival against the agreed memory (Alpha 10)."""
    body = request.get_json(silent=True) or {}
    eid = body.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.post(f"{SOA_URL}/experiments/{eid}/verify", json=body, timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


# ── Federation root handshake — the PUBLIC attestation API (Phase 0.5) ──────────
# Proxy → SoA the public federation endpoints so remote nodes can register against
# this root over the public surface, while the SoA itself stays localhost-only.  The
# [EXO] /admin/federation/* (revoke, attestations) are deliberately NOT proxied here —
# they remain token-gated / localhost (the maintainer surface consumes them).

@server.route("/federation/root")
def federation_root_proxy():
    """Proxy → SoA: the root identity a node handshakes with (public)."""
    try:
        r = httpx.get(f"{SOA_URL}/federation/root", timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/federation/seed-grant", methods=["POST"])
def federation_seed_grant_proxy():
    """Proxy → SoA: mint a node's seed-anchor grant (build 2)."""
    try:
        r = httpx.post(f"{SOA_URL}/federation/seed-grant",
                       json=(request.get_json(silent=True) or {}), timeout=10.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/federation/attest", methods=["POST"])
def federation_attest_proxy():
    """Proxy → SoA: attest a node's presented PoW grounding (+ optional seed-anchor)."""
    try:
        r = httpx.post(f"{SOA_URL}/federation/attest",
                       json=(request.get_json(silent=True) or {}), timeout=30.0)  # the slow VDF path
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/federation/confirm", methods=["POST"])
def federation_confirm_proxy():
    """Proxy → SoA: the "ping" — confirm a node's attestation (anchored / trust / seed_anchored)."""
    try:
        r = httpx.post(f"{SOA_URL}/federation/confirm",
                       json=(request.get_json(silent=True) or {}), timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


# Proxy -> SoA the PUBLIC code-causal-history reads (Alpha 13) so the sealed-anchor lineage
# is visible over the public surface.  The [EXO] POST /admin/code-anchor (record + publish to
# mldata) is deliberately NOT proxied -- it stays token-gated / localhost (the operator records
# on the box; only the read of the durable record is public).

@server.route("/code-anchor/history")
def code_anchor_history_proxy():
    """Proxy -> SoA: the CX code-causal-history (public) -- the lineage of sealed code anchors."""
    try:
        r = httpx.get(f"{SOA_URL}/code-anchor/history", timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/code-anchor/genesis")
def code_anchor_genesis_proxy():
    """Proxy -> SoA: the genesis node of the code-causal-history (public)."""
    try:
        r = httpx.get(f"{SOA_URL}/code-anchor/genesis", timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


# Proxy -> SoA the CX experiment endpoints (Alpha 13) so a persona can phase-lock + register over the
# public surface and anyone can read the registry. Persona-presented PoW (not the [EXO] token), so these
# ride location / like /federation/*; the SoA stays localhost.

@server.route("/cx/phase-lock", methods=["POST"])
def cx_phase_lock_proxy():
    """Proxy -> SoA: mint a moment-grant for a persona's phase-lock (PoW-presented)."""
    try:
        r = httpx.post(f"{SOA_URL}/cx/phase-lock", json=(request.get_json(silent=True) or {}), timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/cx/register", methods=["POST"])
def cx_register_proxy():
    """Proxy -> SoA: register a phase-locked verified act (the SoA publishes it to mldata)."""
    try:
        r = httpx.post(f"{SOA_URL}/cx/register", json=(request.get_json(silent=True) or {}), timeout=30.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/cx/registry")
def cx_registry_proxy():
    """Proxy -> SoA: read the CX registry of phase-locked verified acts (public)."""
    try:
        r = httpx.get(f"{SOA_URL}/cx/registry", params=request.args, timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/experiments")
def experiments_proxy():
    """Proxy -> SoA: the live experiment registry (public Observatory feed) -- Atlas registry grounding."""
    try:
        r = httpx.get(f"{SOA_URL}/experiments", timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/federation/nodes")
def federation_nodes_proxy():
    """Proxy -> SoA: the public federation node summary (counts + ids, no seal) -- Atlas registry grounding."""
    try:
        r = httpx.get(f"{SOA_URL}/federation/nodes", timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/relativity-tick", methods=["POST"])
def relativity_tick_proxy():
    """Proxy → SoA: one caused chronovertical tick of a Holographic Relativity experiment
    (oxexp-holographic-relativity, Alpha 10). The engine advances only on this caused call."""
    body = request.get_json(silent=True) or {}
    eid = body.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.post(
            f"{SOA_URL}/experiments/{eid}/tick",
            json={"local_vdf": body.get("local_vdf"), "delta_vdf": body.get("delta_vdf"),
                  "vacuum_seed": body.get("vacuum_seed")},
            timeout=15.0,
        )
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/relativity-sweep", methods=["POST"])
def relativity_sweep_proxy():
    """Proxy → SoA: a delta-sweep cadence run exported to CKAN (oxexp-holographic-relativity,
    Alpha 10).  Exercises the CKAN connector's export (live push when configured, else the
    simulated dummy node)."""
    body = request.get_json(silent=True) or {}
    eid = body.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.post(
            f"{SOA_URL}/experiments/{eid}/sweep",
            json={"local_vdf": body.get("local_vdf"),
                  "delta_from": body.get("delta_from"), "delta_to": body.get("delta_to"),
                  "vacuum_seed": body.get("vacuum_seed")},
            timeout=60.0,   # the sweep + CKAN push can take a few seconds
        )
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/status")
def capture_status():
    """Proxy → SoA: next free minute + progress for an experiment."""
    eid = request.args.get("experiment_id", "")
    if not eid:
        return jsonify({"error": "experiment_id required"}), 400
    try:
        r = httpx.get(f"{SOA_URL}/experiments/{eid}/status", timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/submit", methods=["POST"])
def capture_submit():
    """Proxy → SoA: hash + record a capture, then persist the image only on accept.

    Recording before writing avoids orphan files: if the SoA rejects the slot
    (409 already-filled / 400 invalid) nothing is written to disk.
    """
    eid = request.form.get("experiment_id", "")
    minute_raw = request.form.get("minute_index", "")
    file = request.files.get("image")
    if not eid or minute_raw == "" or file is None:
        return jsonify({"error": "experiment_id, minute_index and image are required"}), 400
    try:
        minute = int(minute_raw)
    except ValueError:
        return jsonify({"error": "minute_index must be an integer"}), 400

    blob = file.read()
    if not blob:
        return jsonify({"error": "empty image"}), 400

    image_hash = capture_store.hash_bytes(blob)
    image_url = capture_store.url(eid, minute)
    try:
        r = httpx.post(
            f"{SOA_URL}/experiments/{eid}/record",
            json={"minute_index": minute, "image_hash": image_hash, "image_url": image_url},
            timeout=10.0,
        )
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502

    if r.status_code == 201:
        capture_store.save(eid, minute, blob)   # persist only on accept — no orphans
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/api/cycle/<experiment_id>/minutes")
def capture_minutes(experiment_id):
    """Proxy → SoA: filled-slot feed for the Observatory grid."""
    try:
        r = httpx.get(f"{SOA_URL}/experiments/{experiment_id}/minutes", timeout=5.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


# ── Server console (Settings Phase C, Alpha 9) ───────────────────────────────
# The operator console for enable/disable, grant envelopes, and genesis. Gated on
# the [EXO] boundary token (decision D8): the operator enters the token in the
# browser; it is forwarded to the SoA's [EXO] admin endpoints on each call and is
# NEVER stored server-side. Only the console's curated endpoints are proxied here
# (NOT /admin/reset or /genesis). All routes are GET/POST so they ride the existing
# nginx `location /`; the grant-set POST is forwarded to the SoA as a PUT.
#
# Interim posture: token-gated on the public surface. The device-localised [EXO]
# key (access-hierarchy-design.md §3) is the eventual, tighter gate. For defence in
# depth, restrict `/console` + `/console/` in nginx (trusted IP / SSH tunnel).

def _soa_admin(soa_method: str, soa_path: str):
    """Forward a console call to a SoA endpoint, passing the operator's
    Authorization header through (the [EXO] bearer token lives only in the browser)."""
    headers = {}
    auth = request.headers.get("Authorization")
    if auth:
        headers["Authorization"] = auth
    try:
        if soa_method == "GET":
            r = httpx.get(f"{SOA_URL}{soa_path}", headers=headers, timeout=15.0)
        else:
            headers["Content-Type"] = "application/json"
            r = httpx.request(soa_method, f"{SOA_URL}{soa_path}",
                              headers=headers, content=request.get_data(), timeout=15.0)
    except Exception:                                          # noqa: BLE001
        return jsonify({"error": "backend unavailable"}), 502
    return Response(r.content, status=r.status_code, mimetype="application/json")


@server.route("/console")
def console_landing():
    """Serve the operator console (enable/disable + grant envelopes + genesis)."""
    return send_from_directory(CLIENT_CONSOLE_DIR, "console.html")


@server.route("/console/available")
def console_available():
    return _soa_admin("GET", "/experiments/available")          # catalog + schema + enabled


@server.route("/console/active")
def console_active():
    return _soa_admin("GET", "/experiments")                    # live experiments


@server.route("/console/grants")
def console_grants():
    return _soa_admin("GET", "/admin/grants")                   # [EXO] — needs the token


@server.route("/console/experiments/<slug>/enable", methods=["POST"])
def console_enable(slug):
    return _soa_admin("POST", f"/admin/experiments/{slug}/enable")


@server.route("/console/experiments/<slug>/disable", methods=["POST"])
def console_disable(slug):
    return _soa_admin("POST", f"/admin/experiments/{slug}/disable")


@server.route("/console/experiments/<slug>/grants", methods=["POST"])
def console_set_grants(slug):
    return _soa_admin("PUT", f"/admin/experiments/{slug}/grants")   # POST in → PUT out (nginx)


@server.route("/console/genesis", methods=["POST"])
def console_genesis():
    return _soa_admin("POST", "/admin/experiment/genesis")


@server.route("/console/experiment/<eid>/retire", methods=["POST"])
def console_retire(eid):
    return _soa_admin("POST", f"/admin/experiment/{eid}/retire")


@server.route("/console/ckan/profile")
def console_ckan_profile():
    return _soa_admin("GET", "/admin/ckan/profile")             # [EXO] — no tokens in the response


@server.route("/console/ckan/doctor")
def console_ckan_doctor():
    return _soa_admin("GET", "/admin/ckan/doctor")              # [EXO] — non-mutating connectivity ladder


# Empty placeholder figures shown before the first interval fires (dark defaults)
_EMPTY_3D = go.Figure(layout=dict(
    paper_bgcolor=_DARK["paper_bg"],
    scene=dict(bgcolor=_DARK["scene_bg"]),
    margin=dict(l=0, r=0, t=0, b=0),
))
_EMPTY_METRICS = go.Figure(layout=dict(
    paper_bgcolor=_DARK["paper_bg"],
    plot_bgcolor=_DARK["plot_bg"],
    margin=dict(l=70, r=80, t=35, b=40),
))

app.layout = html.Div(
    id="app-root",
    style={"minHeight": "100vh", "fontFamily": "'Courier New', Courier, monospace"},
    children=[
        # Theme state (persisted in browser localStorage)
        dcc.Store(id="theme-store", storage_type="local", data="dark"),
        # Dummy div — target for clientside data-theme attribute sync
        html.Div(id="theme-sync", style={"display": "none"}),

        # Header
        html.Div(className="dash-header", children=[
            html.Div([
                html.Span("◈ OOI Network", className="dash-title-primary"),
                html.Span("  3D Stratified Causal Ledger Telemetry",
                          className="dash-title-secondary"),
            ]),
            html.Div(className="dash-header-right", children=[
                html.Div(id="status-bar", className="dash-status-bar"),
                html.Button(
                    "☀",
                    id="theme-toggle",
                    className="theme-toggle-btn",
                    title="Toggle light / dark theme",
                    n_clicks=0,
                ),
            ]),
        ]),

        # Surface — charts + perimeter panels.  CSS (assets/theme.css) controls the
        # layout per device profile (CR LDD-Alpha8-001): desktop keeps the panels as
        # a fixed right-rail overlay over the charts; mobile reflows to an
        # Observatory-first stack (panels lead, telemetry compact below).
        html.Div(id="surface", children=[
            html.Div(id="charts", children=[
                dcc.Graph(
                    id="network-graph",
                    figure=_EMPTY_3D,
                    style={"height": "62vh"},
                    config={
                        "displayModeBar"        : True,
                        "modeBarButtonsToRemove": ["select2d", "lasso2d",
                                                   "resetCameraLastSave3d"],
                        "displaylogo"           : False,
                        "responsive"            : True,
                    },
                ),
                dcc.Graph(
                    id="metrics-graph",
                    figure=_EMPTY_METRICS,
                    style={"height": "28vh"},
                    config={"displayModeBar": False, "displaylogo": False,
                            "responsive": True},
                ),
            ]),

            # [EXO] Holographic Ingress Surface — outbound QR diode.
            html.Div(
                id="ingress-panel", className="perimeter-panel",
                children=[
                    html.Div("⬡ HOLOGRAPHIC INGRESS", className="panel-title"),
                    html.Img(id="ingress-qr", src="", className="ingress-qr-img"),
                    html.Div(id="ingress-caption", className="ingress-caption"),
                ],
            ),

            # [Observatory Index] — registry of active experiments (CR LDD-Alpha7-001
            # §2.4); each row is a tappable launcher into its capture/chat flow
            # (CR LDD-Alpha8-002).
            html.Div(
                id="observatory-panel", className="perimeter-panel",
                children=[
                    html.Div("🔭 OBSERVATORY INDEX", className="panel-title"),
                    html.Div(id="observatory-list"),
                ],
            ),
        ]),

        dcc.Interval(id="tick", interval=POLL_MS, n_intervals=0),
    ],
)


# ── Clientside callback: sync data-theme attribute to DOM root ────────────────
app.clientside_callback(
    """
    function(theme) {
        var root = document.getElementById('app-root');
        if (root) { root.setAttribute('data-theme', theme || 'dark'); }
        return '';
    }
    """,
    Output("theme-sync", "children"),
    Input("theme-store",  "data"),
)


# ── Theme toggle: flip store on button click ──────────────────────────────────
@app.callback(
    Output("theme-store", "data"),
    Input("theme-toggle", "n_clicks"),
    State("theme-store",  "data"),
    prevent_initial_call=True,
)
def toggle_theme(_clicks: int, current: str) -> str:
    return "light" if current == "dark" else "dark"


# ── Toggle button icon: ☀ = dark mode active, ☾ = light mode active ──────────
@app.callback(
    Output("theme-toggle", "children"),
    Input("theme-store",   "data"),
)
def update_toggle_icon(theme: str) -> str:
    return "☀" if (theme == "dark" or theme is None) else "☾"


def _ingress_color(ig: dict) -> str:
    """Caption colour by mode / lifecycle / resolution (CR LDD-Alpha7-001)."""
    mode = ig.get("mode")
    if mode == "experiment":
        return "#fde68a"   # amber — the inverted diode is projecting an experiment
    if mode == "intake":
        return "#5eead4"   # teal — Intake Gateway awaiting genesis
    if ig["resolution_space"] == "quintic":
        return "#fbbf24"
    return {"live": "#22c55e", "expired": "#94a3b8",
            "pruned": "#ef4444", "inert": "#64748b"}.get(ig["lifecycle"], "#94a3b8")


def _observatory_children(experiments: dict) -> list:
    """Build the Observatory Index rows from the live experiment registry."""
    if not experiments:
        return [html.Div("— no active experiments —",
                         style={"fontSize": "9.5px", "color": "#64748b",
                                "textAlign": "center", "padding": "6px 0"})]
    rows = []
    for e in experiments.values():
        total = e.get("total_slots")
        if total:
            prog = f"{e.get('filled') or 0}/{total}"
            if e.get("cycle_complete"):
                prog += "  ✓"
        else:
            prog = "open-ended"
        engine = e.get("physics_engine", "")
        engine_color = ENGINE_COLOR.get(engine, "#94a3b8")
        route = e.get("capture_route") or f"/capture?experiment_id={e['experiment_id']}"
        # CR LDD-Alpha8-002: each row is a tappable launcher into the experiment's
        # own capture/chat flow — the navigational decision between active experiments.
        rows.append(html.A(
            href=route, className="observatory-card",
            target="_blank", rel="noopener",   # CR LDD-Alpha8-004: launch in a new tab
            children=[
                html.Div([
                    html.Span(e.get("title") or e.get("slug") or e["experiment_id"],
                              style={"fontSize": "11px", "color": "#fde68a",
                                     "fontWeight": "bold"}),
                    html.Span("enter →", className="observatory-enter"),
                ], style={"display": "flex", "justifyContent": "space-between",
                          "alignItems": "baseline", "gap": "6px"}),
                html.Div([
                    html.Span(e["experiment_id"],
                              style={"fontSize": "8.5px", "color": "#988B7E"}),
                    html.Span(f"  ·  {engine}",
                              style={"fontSize": "8.5px", "color": engine_color}),
                ]),
                html.Div(f"slots: {prog}",
                         style={"fontSize": "8.5px", "color": "#94a3b8",
                                "marginTop": "2px"}),
            ],
        ))
    return rows


@app.callback(
    Output("network-graph",  "figure"),
    Output("metrics-graph",  "figure"),
    Output("status-bar",     "children"),
    Output("ingress-qr",     "src"),
    Output("ingress-caption", "children"),
    Output("ingress-caption", "style"),
    Output("observatory-list", "children"),
    Input("tick",            "n_intervals"),
    Input("theme-store",     "data"),
)
def refresh(_n: int, theme: str):
    events  = update_state()
    net_fig = build_network_3d_fig(theme=theme or "dark")
    met_fig = build_metrics_fig(theme=theme or "dark")

    active_count   = sum(1 for n in _state["nodes"].values() if n["active"])
    file_name      = os.path.basename(_state["file"]) if _state["file"] else "NO LOG FOUND"
    n_ruptures_hdr = len(_state["ruptures"])
    status = (
        f"FILE: {file_name}  ·  "
        f"EVENTS: {_state['events_total']}  ·  "
        f"ACTIVE: {active_count}  ·  "
        f"PILLARS: {len(_state['edges'])}  ·  "
        f"RUPTURES: {n_ruptures_hdr}  ·  "
        f"EXPERIMENTS: {len(_state['experiments'])}  ·  "
        f"TICK: {_state['updated'] or '—'}"
    )

    # ── [EXO] Holographic Ingress Surface — outbound only (read · render · anchor) ──
    # CR LDD-Alpha7-001: the active-experiment registry (tailed from the ledger)
    # drives Exo-Dynamic Inversion — Intake Gateway when dormant, routing QR when live.
    ig     = ingress.compute(_state, experiments=list(_state["experiments"].values()))
    qr_src = ingress.render(ig)
    ingress_store.persist(ig, _state, events)
    cap_style = {"fontSize": "9.5px", "marginTop": "8px", "whiteSpace": "pre-line",
                 "lineHeight": "1.5", "color": _ingress_color(ig)}

    obs = _observatory_children(_state["experiments"])

    return net_fig, met_fig, status, qr_src, ig["caption"], cap_style, obs


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print(f"[OOI Dashboard] CR LDD-Alpha5-001/003/004 + CR LDD-Alpha6-001 — Nested Wavefronts + Holographic Density + Horizon Rupture")
    print(f"[OOI Dashboard] Logs directory : {LOGS_DIR}")
    print(f"[OOI Dashboard] Poll interval  : {POLL_MS}ms")
    latest = _find_latest_log()
    print(f"[OOI Dashboard] Latest log     : {os.path.basename(latest) if latest else 'none found'}")
    import logging as _logging
    _logging.basicConfig(level=_logging.INFO, format="%(message)s")
    _anchored = ingress_store.init()   # [EXO] ontological anchor (Postgres, optional)
    print(f"[OOI Dashboard] Ingress anchor : {'Postgres ON' if _anchored else 'disabled (no DATABASE_URL)'}")
    print(f"[OOI Dashboard] Serving at     : http://127.0.0.1:8050")
    app.run(debug=False, host="127.0.0.1", port=8050)
