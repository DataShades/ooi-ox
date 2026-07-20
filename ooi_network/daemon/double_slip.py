"""
daemon/double_slip.py — the Double Slip engine (oxexp-double-slip).
==================================================================================================
Two INDEPENDENT figure-2 slips, observed through the gap between them.

  * Slip 1 = the base slip (origin (0,0), opening right) -- exactly oxexp-slip.
  * Slip 2 = the base slip INVERTED over the y-axis (x -> -x) with its origin translated to
    ``origin2`` (default (25,0)) -- so it opens LEFT, facing Slip 1.

Each slip computes its OWN catches (its own ``figure2_coincidence`` pass on the base dynamics), so
the two are dynamically independent even when -- as here, the slips being congruent -- their catches
fall on the SAME laps.  The OBSERVABLE is the projected gap ``x_B2 - x_B1`` sampled at each catch
moment, plotted as a height at the fixed midpoint, and coloured by direction: approaching while the
gap closes (B1 outbound), receding while it opens (B1 return).

``origin2`` is a parameter -- this is the kernel for SLIP-DIFFERENTIAL RELATIVITY over loops: Slip
2's origin moving away from Slip 1 under a variety of conditions.  REUSES ``figure2_coincidence``
unmodified (the frozen generator, repo root); a READOUT over the substrate geometry -- no core
physics, stdlib + the generator only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Sequence, Tuple

# The authoritative generator lives at the repo root (one level above ooi_network); reuse it.
_REPO = Path(__file__).resolve().parents[2]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

import figure2_coincidence as F  # noqa: E402  -- reused, never modified

BASE_MASK: Tuple[float, float, float, float] = (2.0, 0.0, 5.0, 1.0)


def _xf(mirror: bool, origin: Tuple[float, float]):
    """The placement transform: optional mirror over y (x -> -x), then translate to ``origin``."""
    ox, oy = origin

    def f(p):
        x, y = p
        return ((-x if mirror else x) + ox, y + oy)

    return f


def _slip(origin=(0.0, 0.0), mirror=False, mask=BASE_MASK, yellow="construct",
          laps: Optional[int] = None) -> Dict[str, Any]:
    """One INDEPENDENT slip: catches via ``figure2_coincidence`` (the base dynamics) + the absolute
    geometry (the base loops under the mirror+origin transform)."""
    xf = _xf(mirror, origin)
    yarc = F.resolve_yellow(yellow, F.TRIADIC)
    n, hits, ctx = F.coincidences(F.TRIADIC, F.DYADIC, tuple(float(v) for v in mask), yarc, laps)
    catches = [{"lap": k, "leg": leg, "phase": round(ph, 3)} for (k, leg, ph) in hits]
    return {
        "origin": [float(origin[0]), float(origin[1])], "mirror": bool(mirror),
        "triadic_abs": [[round(c, 4) for c in xf(p)] for p in F.TRIADIC],
        "dyadic_abs": [[round(c, 4) for c in xf(p)] for p in F.DYADIC],
        "T": round(ctx["T"], 4), "D": round(ctx["D"], 4), "slip": round(ctx["slip"], 4),
        "beat": round(ctx["beat"], 2), "yellow_arc": round(yarc, 4),
        "windows": [[round(a, 3), round(b, 3)] for a, b in ctx["windows"]],
        "laps": int(ctx["laps"]), "catches": catches, "n": int(n), "_xf": xf,
    }


def _b_abs(slip: Dict[str, Any], t: float) -> Tuple[float, float]:
    """B's ABSOLUTE position at absolute (arc-)time ``t`` -- B's phase, placed by the transform."""
    return slip["_xf"](F.pos_on(F.DYADIC, t % slip["D"]))


def run(origin2: Sequence[float] = (25.0, 0.0), mask: Sequence[float] = BASE_MASK,
        yellow: str = "construct", laps: Optional[int] = None,
        midpoint: Optional[float] = None) -> Dict[str, Any]:
    """One double-slip run.  Slip 1 = base; Slip 2 = mirror + ``origin2``.  Returns both slips'
    geometry + catches and the gap-plot points (the gap ``x_B2 - x_B1`` at each catch moment, with
    the approaching/receding direction).  Deterministic; reproducible."""
    o2 = (float(origin2[0]), float(origin2[1]))
    s1 = _slip((0.0, 0.0), False, mask, yellow, laps)
    s2 = _slip(o2, True, mask, yellow, laps)
    mid = float(midpoint) if midpoint is not None else (s1["origin"][0] + o2[0]) / 2.0
    eps = 1e-3

    def sample(src: str, lap: int, T: float, yarc: float) -> Dict[str, Any]:
        t = lap * T + yarc                                  # absolute time of this slip's catch
        b1, b2 = _b_abs(s1, t), _b_abs(s2, t)
        b1n, b2n = _b_abs(s1, t + eps), _b_abs(s2, t + eps)
        gap = b2[0] - b1[0]
        dgap = (b2n[0] - b1n[0]) - gap                      # gap velocity along x (finite diff)
        return {"source": src, "lap": lap, "x_b1": round(b1[0], 4), "x_b2": round(b2[0], 4),
                "gap": round(gap, 4), "direction": "approaching" if dgap < 0 else "receding"}

    points = [sample("slip1", c["lap"], s1["T"], s1["yellow_arc"]) for c in s1["catches"]]
    points += [sample("slip2", c["lap"], s2["T"], s2["yellow_arc"]) for c in s2["catches"]]
    points.sort(key=lambda p: (p["lap"], p["source"]))
    gaps = [p["gap"] for p in points]
    appr = sum(1 for p in points if p["direction"] == "approaching")
    for s in (s1, s2):
        s.pop("_xf", None)                                  # drop the closure before serialising
    return {
        "origin2": [o2[0], o2[1]], "midpoint": round(mid, 3),
        "mask": [round(float(v), 3) for v in mask], "yellow": yellow,
        "laps": s1["laps"], "t_loop": s1["T"], "d_loop": s1["D"], "slip": s1["slip"],
        "beat": s1["beat"], "slip1": s1, "slip2": s2, "gap_points": points,
        "s1_catches": s1["n"], "s2_catches": s2["n"], "n_points": len(points),
        "gap_min": round(min(gaps), 4) if gaps else None,
        "gap_max": round(max(gaps), 4) if gaps else None,
        "approaching": appr, "receding": len(points) - appr,
    }


def sweep(x_start: float = 0.0, x_end: float = 26.0, steps: int = 53, origin2_y: float = 0.0,
          mask: Sequence[float] = BASE_MASK, yellow: str = "construct",
          laps: Optional[int] = None, readout: int = 4) -> Dict[str, Any]:
    """Sweep Slip 2's origin-x over [x_start, x_end] and read the GAP band at each -- the differential.
    The catches (hence x_B1) are origin-INVARIANT (the dynamics are congruent), so this runs the slip
    ONCE and projects the exact relation ``gap = origin2 - 2*x_B1`` across the range, quantised to the
    ``readout`` resolution (the readout floor the data shows).  Returns the swept bands, the gap=0
    crossing band, and the invariant catch facts.  A DERIVED view -- not recorded."""
    yarc = F.resolve_yellow(yellow, F.TRIADIC)
    n, hits, ctx = F.coincidences(F.TRIADIC, F.DYADIC, tuple(float(v) for v in mask), yarc, laps)
    xb1 = [F.pos_on(F.DYADIC, ph)[0] for (_k, _leg, ph) in hits]   # full-precision catch positions
    steps = max(2, int(steps))
    pts = []
    if xb1:
        for i in range(steps):
            ox = x_start + i * (x_end - x_start) / (steps - 1)
            gaps = [round(ox - 2.0 * x, int(readout)) for x in xb1]   # the readout quantum
            pts.append({"origin2": round(ox, max(int(readout), 6)),
                        "gap_min": min(gaps), "gap_max": max(gaps)})
    lo = 2.0 * min(xb1) if xb1 else 0.0
    hi = 2.0 * max(xb1) if xb1 else 0.0
    return {
        "points": pts, "catches": int(n), "slip": round(ctx["slip"], 4), "beat": round(ctx["beat"], 2),
        "crossing_lo": round(lo, 4), "crossing_hi": round(hi, 4),     # gap=0 for origin2 in [lo, hi]
        "x_start": float(x_start), "x_end": float(x_end), "steps": steps, "readout": int(readout),
        "mask": [round(float(v), 3) for v in mask], "laps": int(ctx["laps"]),
    }


def record_for(seq: int, run_out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``run()`` output into an oxexp-double-slip record (matches the plugin schema).
    The full geometry + per-point detail are re-derivable from the parameters; gap_points is kept
    as a JSON string for the gauge/plot."""
    return {
        "seq": seq,
        "origin2": ",".join(str(v) for v in run_out["origin2"]),
        "mask": ",".join(str(v) for v in run_out["mask"]),
        "yellow": run_out["yellow"], "laps": run_out["laps"],
        "midpoint": str(run_out["midpoint"]),
        "t_loop": str(run_out["t_loop"]), "d_loop": str(run_out["d_loop"]),
        "slip": str(run_out["slip"]), "beat": str(run_out["beat"]),
        "s1_catches": run_out["s1_catches"], "s2_catches": run_out["s2_catches"],
        "approaching": run_out["approaching"], "receding": run_out["receding"],
        "gap_min": str(run_out["gap_min"]), "gap_max": str(run_out["gap_max"]),
        "gap_points": json.dumps(run_out["gap_points"]),
    }
