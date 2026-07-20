"""
daemon/quad_slip.py — the Quad Slip engine (oxexp-quad-slip).
==================================================================================================
Four INDEPENDENT figure-2 slips in 3D — two facing pairs sharing a centre and the vertical y-axis:

  * Slip 1 / 2 — face along **X** in the x-y plane (z = 0): origins (0,0,0) and (25,0,0).  The
    double-slip pair, unchanged.
  * Slip 3 / 4 — Slip 1/2 **rotated 90° about the y-axis** to face along **Z**, in the y-z plane
    (x = 12.5): origins (12.5,0,12.5) and (12.5,0,-12.5).  The height (+y) is preserved.

All four share the centre (12.5,0,0) and the vertical y-axis through it.  The observable is the pair
of gaps at the centre — the **x-gap** ``x_B2 - x_B1`` (Slip 1/2) and the **z-gap** ``z_B3 - z_B4``
(Slip 3/4): the confinement now spans both axes of the x-z plane.  Each slip is a full, independent
figure-2 slip (its own catches), so when the placements diverge the two gaps separate.

REUSES ``figure2_coincidence`` unmodified (the frozen generator); a READOUT over the substrate
geometry, no core physics, stdlib + the generator only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Sequence, Tuple

_REPO = Path(__file__).resolve().parents[2]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

import figure2_coincidence as F  # noqa: E402  -- reused, never modified

BASE_MASK: Tuple[float, float, float, float] = (2.0, 0.0, 5.0, 1.0)
CENTRE: Tuple[float, float, float] = (12.5, 0.0, 0.0)
SEP: float = 25.0   # facing separation along each axis

# ---------------------------------------------------------------------------------------------------
# THE INSTRUMENT BASELINE — the sub-spacetime calibration (the RESULT of the slip -> double-slip ->
# quad-slip series).  At this one calibration the y-projection is an ontologically pure 'is': a
# featureless linear coherence ramp (rate ∝ z_detune, no spacetime content of its own), read through
# the 4-dp floor as a PRE-SPACETIME GROUND — an a-priori origin + 5 zeros (the 6x6 pre-spacetime),
# after which the onto-epistemic 'bit' resolves (~10 segments / epoch).  The hypothesis: this is the
# OOI's functional sub-spacetime calibration — the 'is' onto which time/space epistemics are anchored.
# (The 6 and the ~10 are calibration outcomes of beat x z_detune x readout-dp, robust over a detune
# band; the invariant is the pure 'is' — the ramp.  Readout precision is fixed at 4 dp in run().)
BASELINE: Dict[str, Any] = {
    "mask": (2.0, 0.0, 3.0, 1.0),
    "yellow": "construct",
    "x_sep": 1.575,
    "z_sep": 1.575,
    "z_detune": 1.1e-7,        # 0.00000011 — the calibrated detune (≈10 segments / epoch)
    "readout_dp": 4,           # Pi — the precision/time resolution (4 = the 6-node ground)
    "laps": 1024,              # PINNED canonical lap count — the reference row is always identical
}


def _fmt(v: float) -> str:
    """Compact number for records: an integer drops its .0; a decimal keeps up to 4 dp (trailing
    zeros trimmed).  So an integer mask reads ``2,0,3,1`` and a decimal mask keeps its precision."""
    v = round(float(v), 4)
    if v == int(v):
        return str(int(v))
    return ("%.4f" % v).rstrip("0").rstrip(".")


def _frame(raw_diffs: Sequence[float], laps_list: Sequence[int], dp: int = 4) -> Optional[Dict[str, Any]]:
    """The PRE-SPACETIME FRAME of a run (see BASELINE): the leading sub-readout 'zero nodes' — an
    a-priori origin + the pre-spacetime zeros — then the 'bit onset' lap where differentiation first
    resolves, and the segment count of the first resolved epoch.  Read from the RAW (unrounded)
    y-projection so the sign-alternation BELOW the readout floor (invisible in the rounded gaps) is
    counted.  ``zero_nodes`` = a_priori (1) + pre_spacetime_zeros."""
    if not raw_diffs:
        return None
    rounded = [round(float(r), dp) for r in raw_diffs]
    def _sgn(v: float) -> int:
        return 0 if v == 0 else (1 if v > 0 else -1)
    n_lead = 0
    while n_lead < len(rounded) and rounded[n_lead] == 0:
        n_lead += 1
    zero_nodes, prev = 0, None
    for r in raw_diffs[:n_lead]:          # raw sign-segments while the readout still reads 0
        s = _sgn(r)
        if s != prev:
            zero_nodes += 1
            prev = s
    bit_onset = laps_list[n_lead] if n_lead < len(laps_list) else None
    seg, prev = 0, None                   # segments in the first resolved amplitude band
    if n_lead < len(rounded):
        band = abs(rounded[n_lead])
        for r in rounded[n_lead:]:
            if abs(r) != band:
                break
            s = _sgn(r)
            if s != prev:
                seg += 1
                prev = s
    return {"a_priori_lap": laps_list[0], "zero_nodes": zero_nodes,
            "pre_spacetime_zeros": max(0, zero_nodes - 1), "bit_onset_lap": bit_onset,
            "segments_first_epoch": seg}


# Placement transforms: the base loop point (a, b) [a = along-facing, b = +y height] -> (x, y, z).
# x_sep = the Slip 1<->Slip 2 distance along x (default 25); the shared centre is (x_sep/2, 0, 0) and the
# z-pair re-centres there.  z_sep = the Slip 3<->Slip 4 separation along z (default 25; origins at ±z_sep/2).
def _transforms(x_sep: float, z_sep: float):
    cx = x_sep / 2.0                                   # the shared centre's x (the cross re-centres here)
    hz = z_sep / 2.0                                   # the z-pair's half-separation (origins at ±hz)
    return {
        "slip1": lambda a, b: (a, b, 0.0),             # origin (0,0,0),        faces +x
        "slip2": lambda a, b: (x_sep - a, b, 0.0),     # origin (x_sep,0,0),    faces -x
        "slip3": lambda a, b: (cx, b, hz - a),         # origin (cx,0,+hz),     faces -z (90° about y)
        "slip4": lambda a, b: (cx, b, -hz + a),        # origin (cx,0,-hz),     faces +z
    }


def _slip(name: str, xf, dyadic, mask, yellow: str, laps: Optional[int]) -> Dict[str, Any]:
    """One independent slip: its catches (via figure2_coincidence on its OWN ``dyadic``) + its 3D
    geometry under its placement ``xf``.  The z-pair may carry a detuned dyadic so its dynamics
    diverge from the x-pair."""
    yarc = F.resolve_yellow(yellow, F.TRIADIC)
    n, hits, ctx = F.coincidences(F.TRIADIC, dyadic, tuple(float(v) for v in mask), yarc, laps)
    return {
        "name": name,
        "triadic_abs": [[round(c, 4) for c in xf(p[0], p[1])] for p in F.TRIADIC],
        "dyadic_abs": [[round(c, 4) for c in xf(p[0], p[1])] for p in dyadic],
        "T": round(ctx["T"], 4), "D": round(ctx["D"], 4), "slip": round(ctx["slip"], 4),
        "beat": round(ctx["beat"], 2), "yellow_arc": round(yarc, 4), "laps": int(ctx["laps"]),
        "catches": [{"lap": k, "leg": leg, "phase": round(ph, 3)} for (k, leg, ph) in hits],
        "n": int(n),
    }


def run(mask: Sequence[float] = BASE_MASK, yellow: str = "construct",
        laps: Optional[int] = None, z_detune: float = 0.0, x_sep: float = 25.0,
        z_sep: float = 25.0, readout_dp: int = 4) -> Dict[str, Any]:
    """One quad-slip run.  The four slips + the gap points: at each x-pair catch the **x-gap**
    (Slip 1/2) and **z-gap** (Slip 3/4) read at that moment, with the **y-differential** ``x − z`` and
    the approaching/receding direction.

    ``z_detune`` lengthens the z-pair's dyadic bus (default 0 → congruent, x-gap == z-gap, y ≡ 0).
    Non-zero detunes the z-pair's slip so its gap DRIFTS and the y-projection lifts off 0 — while the
    x-pair (and its 35×21 gap=21 lock) is left untouched.  ``x_sep`` / ``z_sep`` (default 25 each) set the
    Slip 1<->Slip 2 and Slip 3<->Slip 4 separations — PLACEMENT diffs; the cross re-centres at x_sep/2.  The
    congruent baseline is x_sep == z_sep (y-projection 0); their difference is a CONSTANT y-projection
    x_sep − z_sep.  Knobs: placement (x_sep, z_sep) and dynamics (z_detune).

    ``readout_dp`` is **Pi** — the precision (decimal places) at which the continuous y-projection (the
    pure 'is', a featureless ramp) resolves to a DISCRETE bit.  It sets the pre-spacetime depth (the
    leading zero-nodes) and the bit-onset: finer dp ingresses the measure sooner (see BASELINE/_frame).
    dp = 4 is the baseline (6 = 1 a-priori + 5 pre-spacetime zeros)."""
    x_dy = [(0.0, 0.0), (11.5, 0.5)]
    z_dy = [(0.0, 0.0), (11.5 + float(z_detune), 0.5)]
    dyof = {"slip1": x_dy, "slip2": x_dy, "slip3": z_dy, "slip4": z_dy}
    XF = _transforms(float(x_sep), float(z_sep))
    slips = {name: _slip(name, XF[name], dyof[name], mask, yellow, laps) for name in ("slip1", "slip2", "slip3", "slip4")}
    s1 = slips["slip1"]
    T = F.loop_length(F.TRIADIC)                 # unrounded T / D / yarc, so the gap matches the
    yarc = F.resolve_yellow(yellow, F.TRIADIC)   # catches exactly (4-dp rounding drifts at high laps)
    Dx, Dz = F.loop_length(x_dy), F.loop_length(z_dy)
    eps = 1e-3

    def bpos(name: str, t: float):
        dy = dyof[name]
        D = Dx if name in ("slip1", "slip2") else Dz
        a, b = F.pos_on(dy, t % D)
        return XF[name](a, b)

    points = []
    raw_diffs = []
    for c in s1["catches"]:
        t = c["lap"] * T + yarc
        b1, b2, b3, b4 = bpos("slip1", t), bpos("slip2", t), bpos("slip3", t), bpos("slip4", t)
        xgap, zgap = b2[0] - b1[0], b3[2] - b4[2]
        raw_diffs.append(xgap - zgap)              # unrounded — for the pre-spacetime frame
        b1n, b2n = bpos("slip1", t + eps), bpos("slip2", t + eps)
        dxg = (b2n[0] - b1n[0]) - xgap
        points.append({"lap": c["lap"], "x_gap": round(xgap, 4), "z_gap": round(zgap, 4),
                       "diff": round(xgap - zgap, readout_dp), "direction": "approaching" if dxg < 0 else "receding"})

    xs = [p["x_gap"] for p in points]
    zs = [p["z_gap"] for p in points]
    ds = [p["diff"] for p in points]
    appr = sum(1 for p in points if p["direction"] == "approaching")
    frame = _frame(raw_diffs, [p["lap"] for p in points], dp=int(readout_dp))
    return {
        "centre": [round(float(x_sep) / 2.0, 3), 0.0, 0.0], "mask": [round(float(v), 4) for v in mask],
        "yellow": yellow, "x_sep": round(float(x_sep), 4), "z_sep": round(float(z_sep), 4),
        "z_detune": round(float(z_detune), 12),   # high precision — the baseline detune is ~1e-7
        "readout_dp": int(readout_dp),             # Pi := precision/time — the discrete-ingress resolution
        "laps": s1["laps"], "t_loop": s1["T"], "d_loop": s1["D"], "slip": s1["slip"], "beat": s1["beat"],
        "slips": slips, "gap_points": points,
        "catches_each": {k: slips[k]["n"] for k in slips},
        "x_gap_min": round(min(xs), 4) if xs else None, "x_gap_max": round(max(xs), 4) if xs else None,
        "z_gap_min": round(min(zs), 4) if zs else None, "z_gap_max": round(max(zs), 4) if zs else None,
        "diff_min": round(min(ds), readout_dp) if ds else None, "diff_max": round(max(ds), readout_dp) if ds else None,
        "diff_abs_max": round(max(abs(d) for d in ds), readout_dp) if ds else None,
        "frame": frame,
        "approaching": appr, "receding": len(points) - appr, "n_points": len(points),
    }


def baseline() -> Dict[str, Any]:
    """The canonical PINNED baseline reference run — ``run()`` at the full ``BASELINE`` calibration,
    including the pinned ``laps``.  Deterministic and parameter-free, so it always returns the identical
    reference row (the sub-spacetime ground): 6-node pre-spacetime (a-priori + 5 zeros), bit-onset 137,
    ~10 segments/epoch.  Use this (not a hand-set run) whenever the canonical reference is needed."""
    return run(mask=BASELINE["mask"], yellow=BASELINE["yellow"], laps=BASELINE["laps"],
               x_sep=BASELINE["x_sep"], z_sep=BASELINE["z_sep"], z_detune=BASELINE["z_detune"],
               readout_dp=BASELINE["readout_dp"])


def record_for(seq: int, run_out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``run()`` into an oxexp-quad-slip record (matches the plugin schema)."""
    ce = run_out["catches_each"]
    return {
        "seq": seq,
        "centre": ",".join(str(v) for v in run_out["centre"]),
        "mask": ",".join(_fmt(v) for v in run_out["mask"]),
        "yellow": run_out["yellow"], "laps": run_out["laps"],
        "x_sep": str(run_out["x_sep"]), "z_sep": str(run_out["z_sep"]),
        "z_detune": str(run_out["z_detune"]), "readout_dp": run_out["readout_dp"],
        "t_loop": str(run_out["t_loop"]), "d_loop": str(run_out["d_loop"]),
        "slip": str(run_out["slip"]), "beat": str(run_out["beat"]),
        "s1_catches": ce["slip1"], "s2_catches": ce["slip2"],
        "s3_catches": ce["slip3"], "s4_catches": ce["slip4"],
        "approaching": run_out["approaching"], "receding": run_out["receding"],
        "x_gap_min": str(run_out["x_gap_min"]), "x_gap_max": str(run_out["x_gap_max"]),
        "z_gap_min": str(run_out["z_gap_min"]), "z_gap_max": str(run_out["z_gap_max"]),
        "diff_abs_max": str(run_out["diff_abs_max"]),
        "gap_points": json.dumps(run_out["gap_points"]),
    }


def sweep(detune_start: float = 0.0, detune_end: float = 1.2, steps: int = 60,
          mask: Sequence[float] = BASE_MASK, yellow: str = "construct", laps: Optional[int] = None,
          x_sep: float = 25.0, z_sep: float = 25.0) -> Dict[str, Any]:
    """Sweep z_detune over [start, end] and read, at each step: the x-pair / z-pair catch counts, their
    winding ratio z/x, the y-projection amplitude (max|x−z|), and the y-projection's sign-flips.

    The two pairs are INDEPENDENT (each its own figure2_coincidence pass — no coupling).  Mode-locking
    (Arnold tongues / a devil's staircase / a golden-mean-privileged plateau) needs COUPLED oscillators,
    so the prediction here is the NULL one: the winding ratio descends smoothly, with no wide rung.  The
    widest contiguous equal-ratio plateau is returned so the absence (or presence) is read from the data,
    not asserted.  A DERIVED view — not recorded."""
    steps = max(2, int(steps))
    a, b = float(detune_start), float(detune_end)
    pts: list = []
    laps_used = None
    for i in range(steps):
        d = a + i * (b - a) / (steps - 1)
        r = run(mask=mask, yellow=yellow, laps=laps, x_sep=float(x_sep), z_sep=float(z_sep), z_detune=d)
        laps_used = r["laps"]
        xc, zc = r["catches_each"]["slip1"], r["catches_each"]["slip3"]
        diffs = [p["diff"] for p in r["gap_points"]]
        flips = sum(1 for j in range(1, len(diffs)) if (diffs[j] >= 0) != (diffs[j - 1] >= 0))
        pts.append({"z_detune": round(d, 4), "x_catches": xc, "z_catches": zc,
                    "ratio": round(zc / xc, 4) if xc else None,
                    "y_amp": r["diff_abs_max"], "flips": flips})

    # the widest contiguous equal-ratio plateau (the mode-locking test: wide rung => a lock)
    widest, i = None, 0
    while i < len(pts):
        j = i
        while j + 1 < len(pts) and pts[j + 1]["ratio"] == pts[i]["ratio"]:
            j += 1
        span = round(pts[j]["z_detune"] - pts[i]["z_detune"], 4)
        if widest is None or span > widest["width"]:
            widest = {"ratio": pts[i]["ratio"], "z_catches": pts[i]["z_catches"],
                      "from": pts[i]["z_detune"], "to": pts[j]["z_detune"], "width": span}
        i = j + 1

    ratios = [p["ratio"] for p in pts if p["ratio"] is not None]
    return {
        "points": pts, "detune_start": a, "detune_end": b, "steps": steps,
        "x_catches": pts[0]["x_catches"] if pts else None, "widest_rung": widest,
        "distinct_ratios": len(set(ratios)), "ratio_first": ratios[0] if ratios else None,
        "ratio_last": ratios[-1] if ratios else None,
        "y_amp_max": round(max((p["y_amp"] for p in pts), default=0.0), 4),
        "mask": [round(float(v), 4) for v in mask], "laps": laps_used,
        "x_sep": round(float(x_sep), 4), "z_sep": round(float(z_sep), 4),
    }
