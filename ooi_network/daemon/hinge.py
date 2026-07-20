"""
daemon/hinge.py — The Hinge engine (oxexp-hinge, Phase A: the time hinge).
==================================================================================================
Two causal ACTORS each instantiate the pinned quad-slip baseline (the shared 'is').  A relational
TIME-RATE difference ``rate_eps`` separates them (actor B's bus-detune = actor A's × (1 + rate_eps)),
so B's 'is' drifts relative to A's.  Each actor reads an ADDRESS on the shared 'is' (here: the
y-projection at the catch, rounded to the readout precision Pi = ``readout_dp``).

A claim by A is EFFECTUAL for B iff their addresses agree to within one Pi-quantum (10**-dp).  With
no difference (rate_eps = 0) the two 'is' are identical → effectual forever (a pure time offset is
absorbed; the address is frame-independent).  With a difference, the residual grows ≈ k·δ·rate_eps·lap
and effectuality is bounded by the EFFECTUAL HORIZON ≈ quantum / (k·δ·rate_eps) — the cross-actor form
of the coherence-horizon 1/difference law.  The residual is the slip.

REUSES the frozen ``figure2_coincidence`` + the pinned ``quad_slip.BASELINE``; a readout over the
substrate, no new physics.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_REPO = Path(__file__).resolve().parents[2]          # repo root — for figure2_coincidence
_OOI = Path(__file__).resolve().parents[1]           # ooi_network — for `from daemon import ...`
for _p in (str(_REPO), str(_OOI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import figure2_coincidence as F          # noqa: E402  -- frozen, never modified
from daemon import quad_slip as Q        # noqa: E402  -- the pinned baseline 'is'

BASE = Q.BASELINE


def _actor_y(det: float, laps: int) -> List[Tuple[int, float]]:
    """One actor's raw y-projection (its 'is') at the baseline catch laps, for bus-detune ``det``.
    The catch laps are detune-invariant at this scale, so both actors are read at the same laps."""
    T = F.loop_length(F.TRIADIC)
    yarc = F.resolve_yellow(BASE["yellow"], F.TRIADIC)
    xb = [(0.0, 0.0), (11.5, 0.5)]
    zb = [(0.0, 0.0), (11.5 + det, 0.5)]
    Dx, Dz = F.loop_length(xb), F.loop_length(zb)
    _n, hits, _ctx = F.coincidences(F.TRIADIC, xb, tuple(float(v) for v in BASE["mask"]), yarc, laps)
    out: List[Tuple[int, float]] = []
    for (k, _leg, _ph) in hits:
        t = k * T + yarc
        ax = F.pos_on(xb, t % Dx)[0]
        az = F.pos_on(zb, t % Dz)[0]
        out.append((k, 2.0 * (az - ax)))
    return out


def run(rate_eps: float = 0.1, readout_dp: int = 4, laps: Optional[int] = None,
        space_offset: float = 0.0) -> Dict[str, Any]:
    """The hinge.  Two actors on the shared baseline 'is', separated by a relational difference:
    ``rate_eps`` is the TIME-rate difference (Phase A — B's bus-detune = A's × (1+rate_eps)); and
    ``space_offset`` is the SPACE difference (Phase B — B's placement non-congruence, a constant added
    to B's y-projection).

    Because the 'is' is footprint-blind (the separation cancels in y), the space difference is a pure
    CONSTANT — a known transform.  The EFFECTUAL ``residual`` subtracts it (so it is the time-drift only),
    hence the effectual horizon is purely time-rate driven and INDEPENDENT of ``space_offset``.
    ``raw_residual`` keeps the constant (the un-transformed disagreement).  Returns the per-catch
    residuals + addresses, the effectual horizon, and the effectual fraction."""
    laps = int(laps) if laps else int(BASE["laps"])
    dp = int(readout_dp)
    so = float(space_offset)
    det_a = float(BASE["z_detune"])
    det_b = det_a * (1.0 + float(rate_eps))
    ya, yb = _actor_y(det_a, laps), _actor_y(det_b, laps)
    quantum = 10.0 ** (-dp)
    pts: List[Dict[str, Any]] = []
    horizon: Optional[int] = None
    for (la, va), (_lb, vb) in zip(ya, yb):
        d = vb - va                       # signed time-drift between the actors
        r_t = abs(d)                      # effectual residual — the known space transform applied (space removed)
        r_raw = abs(so + d)               # raw residual — carries the absorbed constant space offset
        eff = r_t <= quantum
        pts.append({"lap": la, "addr_a": round(va, dp), "addr_b": round(vb + so, dp),
                    "residual": round(r_t, dp + 3), "raw_residual": round(r_raw, dp + 3), "effectual": eff})
        if horizon is None and not eff:
            horizon = la
    n_eff = sum(1 for p in pts if p["effectual"])
    return {
        "rate_eps": round(float(rate_eps), 6), "space_offset": round(so, 6),
        "readout_dp": dp, "quantum": quantum, "laps": laps,
        "actor_a_detune": det_a, "actor_b_detune": round(det_b, 15),
        "effectual_horizon": horizon, "n_catches": len(pts), "n_effectual": n_eff,
        "effectual_frac": round(n_eff / len(pts), 4) if pts else None,
        "residual_max": round(max((p["residual"] for p in pts), default=0.0), dp + 3),
        "raw_residual_max": round(max((p["raw_residual"] for p in pts), default=0.0), dp + 3),
        "points": pts,
    }


def _scan(rate_eps: float, laps: int, dp: int) -> Tuple[float, Optional[int], int, int]:
    """Summary-only pass (no per-catch points) so the laps sweep scales to 2^19+.  Returns
    (residual_max, horizon, n_effectual, n_catches).  The residual is the effectual one (space-free —
    space_offset is a constant the transform absorbs, so it does not enter here)."""
    det_a = float(BASE["z_detune"])
    det_b = det_a * (1.0 + float(rate_eps))
    q = 10.0 ** (-int(dp))
    T = F.loop_length(F.TRIADIC)
    yarc = F.resolve_yellow(BASE["yellow"], F.TRIADIC)
    xb = [(0.0, 0.0), (11.5, 0.5)]
    zbA = [(0.0, 0.0), (11.5 + det_a, 0.5)]
    zbB = [(0.0, 0.0), (11.5 + det_b, 0.5)]
    Dx, DzA, DzB = F.loop_length(xb), F.loop_length(zbA), F.loop_length(zbB)
    _n, hits, _c = F.coincidences(F.TRIADIC, xb, tuple(float(v) for v in BASE["mask"]), yarc, int(laps))
    rmax, horizon, neff, n = 0.0, None, 0, 0
    for (k, _l, _p) in hits:
        t = k * T + yarc
        azA = F.pos_on(zbA, t % DzA)[0]
        azB = F.pos_on(zbB, t % DzB)[0]
        r = abs(2.0 * (azB - azA))
        n += 1
        if r <= q:
            neff += 1
        elif horizon is None:
            horizon = k
        if r > rmax:
            rmax = r
    return round(rmax, int(dp) + 3), horizon, neff, n


def laps_sweep(rate_eps: float = 1.0, readout_dp: int = 1, n_min: int = 1, n_max: int = 19) -> Dict[str, Any]:
    """Sweep laps over the OCTAVES 2^n_min .. 2^n_max (summary-only, so it reaches 2^19+ cheaply): the
    residual-max, effectual horizon, and effectual fraction at each octave.  Reports the EMERGENCE octave
    (where the residual first resolves at the readout) and the HORIZON octave (where it first crosses the
    Pi-quantum).  A DERIVED view — not recorded.  (space_offset is absorbed, so it does not appear here.)"""
    dp = int(readout_dp)
    n_min = max(1, int(n_min))
    n_max = min(20, max(n_min, int(n_max)))
    quantum = 10.0 ** (-dp)
    pts: List[Dict[str, Any]] = []
    emergence: Optional[int] = None
    horizon_oct: Optional[int] = None
    for ne in range(n_min, n_max + 1):
        laps = 2 ** ne
        rmax, hz, neff, n = _scan(float(rate_eps), laps, dp)
        if emergence is None and rmax > 0.0:
            emergence = ne
        if horizon_oct is None and hz is not None:
            horizon_oct = ne
        pts.append({"n": ne, "laps": laps, "residual_max": rmax, "horizon": hz,
                    "eff_frac": round(neff / n, 4) if n else None, "n_catches": n})
    return {
        "rate_eps": round(float(rate_eps), 6), "readout_dp": dp, "quantum": quantum,
        "n_min": n_min, "n_max": n_max, "emergence_octave": emergence, "horizon_octave": horizon_oct,
        "points": pts,
    }


def record_for(seq: int, run_out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``run()`` into an oxexp-hinge record (matches the plugin schema)."""
    h = run_out["effectual_horizon"]
    return {
        "seq": seq,
        "rate_eps": str(run_out["rate_eps"]), "space_offset": str(run_out["space_offset"]),
        "readout_dp": run_out["readout_dp"],
        "actor_a_detune": str(run_out["actor_a_detune"]), "actor_b_detune": str(run_out["actor_b_detune"]),
        "laps": run_out["laps"], "quantum": str(run_out["quantum"]),
        "effectual_horizon": str(h) if h is not None else "none",
        "n_catches": run_out["n_catches"], "n_effectual": run_out["n_effectual"],
        "effectual_frac": str(run_out["effectual_frac"]),
        "residual_max": str(run_out["residual_max"]), "raw_residual_max": str(run_out["raw_residual_max"]),
        "points": json.dumps(run_out["points"]),
    }
