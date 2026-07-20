"""
[EXO] Holographic Ingress Surface — outbound QR diode (Alpha v6)
================================================================
The physical manifestation of the [EXO]/[ENDO] boundary: a passive, outbound
optical surface that broadcasts the internal substrate's confinement state to
external observers, WITHOUT any inbound pathway into the [ENDO] core.

It is a pure READER of the live causal substrate (the dashboard's tailing state)
and emits a self-contained **State-Space Domain Column** payload encoded as a
dynamic QR matrix.  It never calls the gateway/SoA and accepts no external input
— the diode only conducts outward.

Conceptual ladder (count of phase-synchronised VDF strata → resolution space):
    inert (≤1) · dyadic (2) · triadic (3) · quadratic (4 = 5th Wall, consensus 0)
    · quintic (quadratic sustained → 6th Wall projects super-positional 1)

Metabolic lifecycle (an open domain column imposes an internal cost):
    expired  — the active chronovertical tick sequence concluded (went stale)
    pruned   — emergency cull under drag surge / imminent HORIZON_RUPTURE
    inert    — nothing has resolved (sub-dyadic)
    live     — a valid, scannable domain column is being projected

Exo-Dynamic Inversion (CR LDD-Alpha7-001)
-----------------------------------------
The diode remains physically outbound-only — it still accepts no optical input.
"Inverting" it is a *presentation* change driven by the experiment registry that
the dashboard tails from the causal ledger and passes to `compute()`:

    intake      — no experiments + substrate inert → the dormant surface
                  re-presents as an "Intake Gateway": an invitation for an
                  authorised Experimenter to genesis a new experiment through the
                  [EXO] control plane (POST /admin/experiment/genesis on the SoA).
    experiment  — ≥1 active experiment → the diode comes back to life as an
                  outbound surface again, now projecting a context-aware routing
                  URL (…/capture?experiment_id=…) instead of a raw domain column.

All thresholds below translate the conceptual directives into concrete,
TUNABLE constants — adjust here if the substrate's calibration changes.
"""

import base64
import hashlib
import io
import json
import os
import time
from typing import List, Optional

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw

from . import engines

# ── Tunable semantics ────────────────────────────────────────────────────────
ZERO_DRAG: int        = 1      # stratum "converged" ⇔ avg drag ≤ this (0x1; cf. ABSOLUTE_ZERO)
MIN_STRATUM_POP: int  = 1      # a stratum needs ≥ this many active nodes to be "present"
QUINTIC_WINDOW: float = 30.0   # seconds quadratic confinement must hold → project the 6th-Wall 1
TTL: float            = 6.0    # tick-sequence staleness (≈ 3× the 2 s dashboard poll)
PRUNE_DRAG: int       = 14     # systemic avg drag ≥ this (0xE) → emergency cull
RUPTURE_GUARD: float  = 30.0   # a HORIZON_RUPTURE within this many seconds → cull

# Fixed strata Z-vector, straight from the engine registry (single source of truth).
VDF_VECTOR = [engines.Z_STRATUM[name] for name in engines.SUBSTRATE_ENGINES]   # [100,200,300,400]

_RESOLUTION_BY_COUNT = {2: "dyadic", 3: "triadic", 4: "quadratic"}

# Public base URL the context-aware routing QR points participants' phones at
# (CR LDD-Alpha7-001).  Overridable for staging/other domains via env; defaults
# to the production perimeter served by nginx-dev.opendata.ai.conf.
DEFAULT_PUBLIC_BASE_URL = "https://dev.opendata.ai"


def _public_base_url() -> str:
    return os.environ.get("OOI_PUBLIC_BASE_URL", DEFAULT_PUBLIC_BASE_URL).rstrip("/")


def _route_url(exp: dict) -> str:
    """Absolute capture URL for one active-experiment manifest dict."""
    route = exp.get("capture_route") or f"/capture?experiment_id={exp.get('experiment_id', '')}"
    if route.startswith(("http://", "https://")):
        return route
    if not route.startswith("/"):
        route = "/" + route
    return f"{_public_base_url()}{route}"

# assets/OOIOX.png lives at the project root (two levels above ooi_network/).
_LOGO_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "assets", "OOIOX.png",
)

# Module-level lifecycle memory — persists across dashboard interval calls.
_mem: dict = {
    "last_activity_seq": -1,    # last seen substrate event count (tick heartbeat)
    "last_activity_ts": 0.0,    # wall-clock when activity last advanced
    "quadratic_since": None,    # wall-clock when quadratic confinement began
}


def reset() -> None:
    """Reset lifecycle memory (used by tests)."""
    _mem.update(last_activity_seq=-1, last_activity_ts=0.0, quadratic_since=None)


# ── State reading (pure; never writes to the network) ────────────────────────

def _stratum_drag(state: dict):
    """Return (avg_drag_per_engine, population_per_engine) over active nodes."""
    sums = {e: 0 for e in engines.SUBSTRATE_ENGINES}
    pops = {e: 0 for e in engines.SUBSTRATE_ENGINES}
    for n in state.get("nodes", {}).values():
        if not n.get("active"):
            continue
        e = n.get("physics", "")
        if e in sums:
            sums[e] += n.get("drag", 0)
            pops[e] += 1
    avg = {e: (sums[e] / pops[e] if pops[e] else None) for e in engines.SUBSTRATE_ENGINES}
    return avg, pops


def _synced(avg: dict, pops: dict) -> dict:
    """{engine: bool} — a stratum is phase-synchronised when present AND drag ≈ 0."""
    return {
        e: (pops[e] >= MIN_STRATUM_POP and avg[e] is not None and avg[e] <= ZERO_DRAG)
        for e in engines.SUBSTRATE_ENGINES
    }


def compute(state: dict, experiments: Optional[List[dict]] = None,
            now: Optional[float] = None) -> dict:
    """
    Read the live [ENDO] substrate (+ the active-experiment registry) and return
    the outbound ingress result:
      {lifecycle, resolution_space, domain_column, payload, caption,
       systemic_drag, synced, vdf_drag,
       mode, intake_gateway, route_url, featured_experiment, experiment_count}
    Pure read — no network or DB side effects.

    `experiments` is the list of active-experiment manifest dicts the dashboard
    has tailed from the causal ledger (each carries experiment_id, slug, title,
    capture_route, …).  When None/empty the surface behaves exactly as Alpha v6
    (back-compatible — the substrate alone drives it).  CR LDD-Alpha7-001.
    """
    now = time.time() if now is None else now
    avg, pops = _stratum_drag(state)
    synced = _synced(avg, pops)
    n_synced = sum(1 for v in synced.values() if v)

    active = [n for n in state.get("nodes", {}).values() if n.get("active")]
    systemic = (sum(n.get("drag", 0) for n in active) / len(active)) if active else 0.0

    # Substrate activity heartbeat — the chronovertical tick sequence proxy.
    activity = state.get("events_total", 0)
    if activity != _mem["last_activity_seq"]:
        _mem["last_activity_seq"] = activity
        _mem["last_activity_ts"] = now

    # ── Resolution ladder ──
    if n_synced >= 4:
        if _mem["quadratic_since"] is None:
            _mem["quadratic_since"] = now
        resolution = ("quintic"
                      if now - _mem["quadratic_since"] >= QUINTIC_WINDOW
                      else "quadratic")
    else:
        _mem["quadratic_since"] = None
        resolution = _RESOLUTION_BY_COUNT.get(n_synced, "inert")

    # ── Metabolic lifecycle ──
    recent_rupture = any(
        now - r.get("ts", 0.0) <= RUPTURE_GUARD for r in state.get("ruptures", [])
    )
    if systemic >= PRUNE_DRAG or recent_rupture:
        lifecycle = "pruned"
    elif now - _mem["last_activity_ts"] > TTL:
        lifecycle = "expired"
    elif resolution == "inert":
        lifecycle = "inert"
    else:
        lifecycle = "live"

    # ── Domain column — updates on every tick / drag / epoch shift ──
    drag_vec = [round(avg[e], 2) if avg[e] is not None else -1 for e in engines.SUBSTRATE_ENGINES]
    ledger_file = os.path.basename(state.get("file") or "")
    seed = f"{drag_vec}::{resolution}::{activity}::{ledger_file}"
    domain_column = "0x" + hashlib.sha256(seed.encode()).hexdigest()[:12].upper()

    payload = {
        "epoch_timestamp": int(now),
        "domain_column": domain_column,
        "resolution_space": resolution,
        "vdf_vector": VDF_VECTOR,
    }

    # ── Exo-Dynamic Inversion (CR LDD-Alpha7-001) ──
    # Active experiments take over what the *surface projects*: the diode comes
    # back to life as an outbound routing surface.  With no experiments, a
    # dormant (inert) surface re-presents as an Intake Gateway invitation.
    active_exps = [e for e in (experiments or []) if e]
    mode = "substrate"
    route_url: Optional[str] = None
    featured: Optional[dict] = None
    intake_gateway = False
    if active_exps:
        mode = "experiment"
        featured = active_exps[-1]        # most recent genesis drives the optical surface
        route_url = _route_url(featured)
        lifecycle = "live"                # the surface is live — projecting the experiment
    elif lifecycle == "inert":
        mode = "intake"
        intake_gateway = True

    caption = _experiment_caption(mode, active_exps, featured) \
        if mode != "substrate" else _caption(lifecycle, resolution, domain_column, synced)

    return {
        "lifecycle": lifecycle,
        "resolution_space": resolution,
        "domain_column": domain_column,
        "payload": payload,
        "caption": caption,
        "systemic_drag": systemic,
        "synced": synced,
        "vdf_drag": {e: avg[e] for e in engines.SUBSTRATE_ENGINES},
        # CR LDD-Alpha7-001 — experiment-aware surface fields
        "mode": mode,                      # "substrate" | "experiment" | "intake"
        "intake_gateway": intake_gateway,
        "route_url": route_url,
        "featured_experiment": featured,
        "experiment_count": len(active_exps),
    }


def _caption(lifecycle: str, resolution: str, domain_column: str, synced: dict) -> str:
    n = sum(1 for v in synced.values() if v)
    w5 = "CONFINED (0)" if resolution in ("quadratic", "quintic") else f"{n}/4 strata"
    w6 = "PROJECTED (1)" if resolution == "quintic" else "—"
    return (f"{resolution.upper()}  ·  5th Wall: {w5}  ·  6th Wall: {w6}\n"
            f"{domain_column}  ·  {lifecycle.upper()}")


def _experiment_caption(mode: str, active_exps: List[dict],
                        featured: Optional[dict]) -> str:
    """Caption for the inverted/experiment-driven surface (CR LDD-Alpha7-001)."""
    if mode == "intake":
        return ("⬡ INTAKE GATEWAY  ·  diode inverted\n"
                "Awaiting Experimenter genesis")
    title = (featured or {}).get("title") or (featured or {}).get("slug") or "experiment"
    n = len(active_exps)
    suffix = f"  (+{n - 1} more)" if n > 1 else ""
    return (f"OBSERVATORY  ·  {n} active experiment(s)\n"
            f"▶ {title}{suffix}  ·  scan to participate")


# ── QR rendering (logo-embedded; lifecycle-aware) ────────────────────────────

def _data_uri(img: "Image.Image") -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def _load_logo() -> Optional["Image.Image"]:
    try:
        return Image.open(_LOGO_PATH).convert("RGBA")
    except Exception:
        return None


def _qr_with_logo(data: str) -> "Image.Image":
    """A scannable QR (error-correction H) with the OOI logo on a center island.
    The logo occludes ≈6% of the QR area — well within H's ~30% recovery margin."""
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_H, box_size=8, border=3)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGBA")
    logo = _load_logo()
    if logo is not None:
        W, _ = img.size
        side = W // 4
        logo = logo.resize((side, side))
        island = Image.new("RGBA", (side + 14, side + 14), (255, 255, 255, 255))
        img.paste(island, ((W - island.width) // 2, (W - island.height) // 2), island)
        img.paste(logo, ((W - side) // 2, (W - side) // 2), logo)
    return img.convert("RGB")


def _shrouded(lifecycle: str) -> "Image.Image":
    """A non-scannable placeholder for non-live states (matrix dropped / circuit cut)."""
    tint = {"expired": (40, 40, 46), "pruned": (62, 20, 24), "inert": (30, 32, 40)}
    side = 272
    base = Image.new("RGB", (side, side), tint.get(lifecycle, (30, 30, 36)))
    logo = _load_logo()
    if logo is not None:
        s = side // 3
        lg = logo.resize((s, s))
        faded = lg.split()[3].point(lambda a: int(a * 0.30))   # dim the logo
        lg.putalpha(faded)
        base.paste(lg.convert("RGBA"), ((side - s) // 2, (side - s) // 2), lg)
    return base


def _intake_gateway() -> "Image.Image":
    """The inverted-diode "Intake Gateway" tile (CR LDD-Alpha7-001).

    Distinct from the dead `_shrouded` placeholder: an *inviting* aperture (a set
    of concentric rings around a full-brightness logo) signalling that the dormant
    surface is open for an Experimenter to genesis a new experiment through the
    [EXO] control plane.  Still non-scannable — the optical surface remains
    outbound-only; the actual inbound authority is the authenticated SoA endpoint.
    """
    side = 272
    base = Image.new("RGB", (side, side), (14, 26, 30))   # deep teal-black aperture field
    draw = ImageDraw.Draw(base)
    cx = cy = side // 2
    for i, r in enumerate(range(124, 44, -20)):
        shade = min(255, 70 + i * 30)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                     outline=(shade, int(shade * 0.78), 80), width=2)
    logo = _load_logo()
    if logo is not None:
        s = side // 3
        lg = logo.resize((s, s))
        base.paste(lg.convert("RGBA"), ((side - s) // 2, (side - s) // 2), lg)
    return base


def render(result: dict) -> str:
    """Return a base64 PNG data-URI for the dashboard <img> src.

    CR LDD-Alpha7-001 precedence:
      experiment mode → a scannable QR of the context-aware routing URL
                        (…/capture?experiment_id=…) — the diode is back to life.
      intake mode     → the inverted-diode Intake Gateway invitation tile.
      `live`          → a scannable QR of the substrate domain-column payload.
      anything else   → a shrouded, non-scannable placeholder (matrix dropped /
                        circuit cut), so the lifecycle state stays unmistakable.
    """
    if result.get("mode") == "experiment" and result.get("route_url"):
        return _data_uri(_qr_with_logo(result["route_url"]))
    if result.get("mode") == "intake" or result.get("intake_gateway"):
        return _data_uri(_intake_gateway())
    if result["lifecycle"] == "live":
        data = json.dumps(result["payload"], separators=(",", ":"))
        return _data_uri(_qr_with_logo(data))
    return _data_uri(_shrouded(result["lifecycle"]))
