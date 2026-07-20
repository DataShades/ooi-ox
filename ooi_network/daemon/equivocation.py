"""
daemon/equivocation.py — The Quintic Equivocation (the prediction-series solver, model-internal).
==================================================================================================
The INVERTIBLE size ⇄ precision resolver over the **y-projection** (the dimensional / spatial coordinate),
plus the **discrete resonance spectrum** (the catch differentials the geometry actually produces + their
*dimensionless* ratios).

  y-projection  V(lap) = k·δ · lap   — the spatial coordinate (a length on the figure-2 geometry).
  precision     Pi = −log₁₀(V)       — the precision that makes a differential V a discrete '1'.
  quintic equivocation                — resolve size ⇄ precision (no closed form past quartic; iterative /
                                        computational ingress of a measure as discrete).

MODEL-INTERNAL ONLY (Steven's steer): no physics bridge yet — produce the dimensionless ratio ladder first
and see whether the fine band carries a *discrete* structure to map at all. Ratios are **scale-free** (no
geometry-unit → femtometre calibration involved). A readout over the frozen substrate; nothing modified.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

_REPO = Path(__file__).resolve().parents[2]
_OOI = Path(__file__).resolve().parents[1]
for _p in (str(_REPO), str(_OOI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import figure2_coincidence as F          # noqa: E402  -- frozen, never modified
from daemon import quad_slip as Q        # noqa: E402  -- the pinned baseline
from daemon import double_hinge as DH    # noqa: E402  -- the being/horizon confinement ladder

BASE = Q.BASELINE
FUNDAMENTAL = 137          # the ground's own bit-onset — the fundamental resonance (the 2^8 substrate resonance)

# Standard measured hadron radii (fm) — the out-of-sample baseline for falsify().  Well-established values,
# used ONLY on the measured side (never to tune the model).  proton: CODATA-2018 (muonic H); others: PDG.
HADRON_RADII_FM = {"proton": 0.8409, "pion_charged": 0.659, "deuteron": 2.1278, "He4_alpha": 1.6755}

_LADDER: Optional[List[Dict[str, Any]]] = None


def _geom():
    T = F.loop_length(F.TRIADIC)
    yc = F.resolve_yellow(BASE["yellow"], F.TRIADIC)
    det = float(BASE["z_detune"])
    xb = [(0.0, 0.0), (11.5, 0.5)]
    zb = [(0.0, 0.0), (11.5 + det, 0.5)]
    return T, yc, xb, zb, F.loop_length(xb), F.loop_length(zb)


def yprojection(lap: int) -> float:
    """The y-projection (2·(a_z − a_x)) at a catch lap — the dimensional / spatial coordinate."""
    T, yc, xb, zb, Dx, Dz = _geom()
    t = lap * T + yc
    return 2.0 * (F.pos_on(zb, t % Dz)[0] - F.pos_on(xb, t % Dx)[0])


def _kdelta() -> float:
    """The linear ramp constant of the y-projection: V(lap) = k·δ · lap (read off a mid lap, above the
    catch jitter and below the float floor)."""
    return abs(yprojection(65536)) / 65536.0


def resolve(target_v: Optional[float] = None, target_pi: Optional[float] = None) -> Dict[str, Any]:
    """The quintic equivocation, INVERTIBLE:  size (y-projection V) ⇄ precision (Pi) ⇄ lap ⇄ octave.

    - ``target_v`` — a spatial differential (a 'size' in geometry units): resolve the ingress precision
      ``Pi = −log₁₀(V)`` and the lap ``V / (k·δ)`` at which it differentiates.
    - ``target_pi`` — a target precision (e.g. the quintic Pi ≈ 5): resolve the differential ``V = 10⁻ᴾⁱ`` it
      excises and its lap.
    The y-projection is the dimensional coordinate; Pi is the precision that makes V a discrete '1'."""
    kd = _kdelta()
    if target_v is not None:
        V = abs(float(target_v))
    elif target_pi is not None:
        V = 10.0 ** (-float(target_pi))
    else:
        raise ValueError("give target_v (a size) or target_pi (a precision)")
    pi = -math.log10(V) if V > 0 else None
    lap = V / kd
    octave = math.ceil(math.log2(lap)) if lap >= 1 else 0
    return {"y_projection": V, "precision_pi": round(pi, 6) if pi is not None else None,
            "lap": round(lap, 4), "octave": octave, "kdelta": kd}


def spectrum(n_max: int = 16, ref: int = FUNDAMENTAL) -> Dict[str, Any]:
    """The discrete resonance spectrum: the **catch laps** the geometry actually produces up to ``2^n_max``
    (the differentials), each a y-projection ``V = k·δ·catch``, with **dimensionless ratios to the fundamental**
    (scale-free). Reveals whether the fine band carries a discrete structure to map."""
    n_max = min(20, int(n_max))
    laps = 2 ** n_max
    T, yc, xb, zb, Dx, Dz = _geom()
    _n, hits, _c = F.coincidences(F.TRIADIC, xb, tuple(float(v) for v in BASE["mask"]), yc, laps)
    kd = _kdelta()
    cat = [k for (k, _l, _p) in hits]
    pts = [{"catch": k, "octave": math.ceil(math.log2(k)) if k >= 1 else 0,
            "y_projection": kd * k, "ratio_to_fundamental": round(k / ref, 6)} for k in cat]
    return {"n_max": n_max, "fundamental": ref, "kdelta": kd, "n_catches": len(cat),
            "catches": cat, "points": pts}


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# The FALSIFICATION HARNESS (ready for further experimentation).
#
# The size-ratio prediction is the objective's payoff; the STANDING GUARD is that only a *dimensionless
# ratio*, predicted a-priori and tested out-of-sample, is a legitimate claim (the two registers meet only in
# the ratio — see the design doc §9).  This harness locks the model's register-1 ratios and compares them to
# measured ratios, reporting EVERY comparison with %-error, flagging the trivial octave (~2), and taking a
# match ONLY when it is < tol AND non-octave.  No free parameter; nothing tuned to fit.
#
# BASELINE RESULT (naive a-priori assignment = adjacent hadrons): NOT CONFIRMED — every non-trivial pairing
# misses by 8–21 %, the only sub-2 % match is the trivial octave.  Recorded so further experimentation starts
# from a known negative.  To reopen: supply a FORCED assignment (fixed by a principle, predicting ~1 %), via
# `ratios=` (a dict of predicted↔measured dimensionless ratios) or `radii=` (a dict of lengths).
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def _ladder():
    """The invariant being/horizon confinement ladder (epochs 0..8), cached."""
    global _LADDER
    if _LADDER is None:
        _LADDER = [DH.fold_of(rate_eps=0.5 ** k, laps=65536) for k in range(9)]
    return _LADDER


def confinement_ratios() -> Dict[str, Any]:
    """The LOCKED register-1 dimensionless ratios (the confinement ladder): the chain ÷ fundamental, the
    consecutive ratios (→ 2, the dyadic octave), the being:horizon per epoch, and the floor deviation.  The
    SIGNAL is the non-octave low-order set (floor-dev ≈ 1.17, being:horizon@fundamental ≈ 1.73); the octave
    ~2 (and its powers) are trivial."""
    folds = _ladder()
    b = [f["being"] for f in folds]
    h = [f["witness_horizon"] for f in folds]
    floor = sum(b[k] * 0.5 ** k for k in range(4, 9)) / 5.0
    return {
        "chain_over_fundamental": [round(x / b[0], 4) for x in b],
        "consecutive": [round(b[i + 1] / b[i], 4) for i in range(len(b) - 1)],
        "being_horizon": [round(h[i] / b[i], 4) for i in range(len(b)) if h[i]],
        "floor_deviation": round(b[0] / floor, 4),
        "floor": round(floor, 4),
        "signal": {"floor_dev": round(b[0] / floor, 4), "being_horizon_at_fundamental": round(h[0] / b[0], 4),
                   "chain2": round(b[2] / b[0], 4)},
        "note": "SIGNAL = non-octave low-order ratios; the octave ~2 is trivial (any doubling lands there).",
    }


def falsify(radii: Optional[Dict[str, float]] = None, ratios: Optional[Dict[str, float]] = None,
            tol_pct: float = 2.0) -> Dict[str, Any]:
    """Compare the LOCKED model ratios to measured dimensionless ratios and report every comparison.

    Supply ``ratios`` (label → measured dimensionless ratio, already assigned) OR ``radii`` (label → length,
    from which all >1 ratios are formed).  Defaults to the standard hadron radii → reproduces the NEGATIVE
    baseline.  A comparison is a **match** only if |err| < ``tol_pct`` AND it is not the trivial octave (~2).
    Discipline: the model side is locked before the measured side is touched; no parameter is tuned to fit."""
    cr = confinement_ratios()
    model = {"floor_dev": cr["floor_deviation"], "being:horizon@fund": cr["being_horizon"][0],
             "consec2": cr["consecutive"][1], "chain2": cr["chain_over_fundamental"][2], "octave": 2.0}
    if ratios is None:
        r = radii or HADRON_RADII_FM
        names = list(r)
        ratios = {f"{names[i]}/{names[j]}": round(r[names[i]] / r[names[j]], 4)
                  for i in range(len(names)) for j in range(len(names))
                  if i != j and r[names[i]] / r[names[j]] > 1.0}
    comps: List[Dict[str, Any]] = []
    for k, v in sorted(ratios.items(), key=lambda x: x[1]):
        best = min(model.items(), key=lambda m: abs(m[1] - v))
        err = 100.0 * (v - best[1]) / best[1]
        trivial = abs(best[1] - 2.0) < 0.01
        grade = ("match" if (abs(err) < tol_pct and not trivial)
                 else "octave-trivial" if abs(err) < tol_pct else "miss")
        comps.append({"measured": k, "value": v, "nearest_model": best[0], "model_ratio": best[1],
                      "err_pct": round(err, 1), "grade": grade})
    confirmed = [c for c in comps if c["grade"] == "match"]
    return {
        "model_ratios": cr, "comparisons": comps, "confirmed": confirmed,
        "verdict": "CONFIRMED" if confirmed else f"NOT CONFIRMED (no non-trivial match < {tol_pct}%)",
        "guard": "model locked first; every comparison reported; octave (~2) flagged trivial; no free parameter",
    }
