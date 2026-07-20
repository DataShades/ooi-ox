"""
daemon/double_hinge.py — The Double Hinge engine (oxexp-double-hinge).
==================================================================================================
Crosses the two ends of the hinge staircase as ORTHOGONAL axes meeting at the fold (0.5, 0.5):

  X — ONTOLOGICAL (being):   the 'is' becomes resolvable.  The EMERGENCE — the inter-actor residual
      first resolves at the GROUND scale (a fixed reference precision ``DP_ONT`` = 1, the precision at
      which the *unit* difference emerges at the baseline's own bit-onset, lap 137).  Driven by the
      relational difference ``rate_eps``.
  Y — ONTO-EPISTEMIC (knowing):  an observer at precision ``Pi`` first REGISTERS the difference.  The
      HORIZON — the residual first exceeds the observer's Pi-quantum (10**-Pi).  Driven by ``Pi``.

Knowing tracks being when the observer's quantum matches the ground resolvability; then the cross sits
at the fold.  Coarser Pi -> knowing LAGS being; finer Pi -> knowing LEADS being (over-precision: the
observer resolves below the 'is' floor -- the Pi=5 knife-edge regime).  The slip is measured in
HALF-LIVES (octaves) from the fold: log2(knowing_lap / being_lap).

The WITNESS is the experimenter (the observer of the two-actors-plus-one of Pi=3); the collapse to
certitude is the human taking notice.  REUSES daemon/hinge (the residual) + the pinned
quad_slip.BASELINE; a readout over the frozen substrate, no new physics.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_REPO = Path(__file__).resolve().parents[2]          # repo root — for figure2_coincidence
_OOI = Path(__file__).resolve().parents[1]            # ooi_network — for `from daemon import ...`
for _p in (str(_REPO), str(_OOI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import figure2_coincidence as F          # noqa: E402  -- frozen, never modified
from daemon import quad_slip as Q        # noqa: E402  -- the pinned baseline 'is'

DP_ONT = 1          # the ground reference precision: the unit difference emerges at the baseline's
                    # own bit-onset (lap 137). The 'is' resolves at the ground half-bit 5*10**-(DP_ONT+3).
PI_MIN, PI_MAX = 1, 7
DEFAULT_LAPS = 262144   # 2^18 — enough headroom for the coarse-Pi horizons (knowing can lag far)


def _scan_onsets(rate_eps: float, dp_obs: int, laps: int) -> Tuple[Optional[int], Optional[int]]:
    """One fast figure-2 pass (no points list, so it scales): the ONTOLOGICAL onset — the first catch
    lap whose inter-actor residual reaches the GROUND half-bit (``5*10**-(DP_ONT+3)``) — and the
    ONTO-EPISTEMIC onset — the first catch lap whose residual exceeds the observer's quantum
    (``10**-dp_obs``).  Both are catch-quantised (the discreteness of the shared 'is')."""
    det_a = float(Q.BASELINE["z_detune"])
    det_b = det_a * (1.0 + float(rate_eps))
    ground_halfbit = 0.5 * 10.0 ** (-(DP_ONT + 3))
    obs_q = 10.0 ** (-int(dp_obs))
    T = F.loop_length(F.TRIADIC)
    yarc = F.resolve_yellow(BASE_YELLOW, F.TRIADIC)
    xb = [(0.0, 0.0), (11.5, 0.5)]
    zbA = [(0.0, 0.0), (11.5 + det_a, 0.5)]
    zbB = [(0.0, 0.0), (11.5 + det_b, 0.5)]
    Dx, DzA, DzB = F.loop_length(xb), F.loop_length(zbA), F.loop_length(zbB)
    _n, hits, _c = F.coincidences(F.TRIADIC, xb, BASE_MASK, yarc, int(laps))
    l_ont: Optional[int] = None
    l_epi: Optional[int] = None
    for (k, _leg, _ph) in hits:
        t = k * T + yarc
        r = abs(2.0 * (F.pos_on(zbB, t % DzB)[0] - F.pos_on(zbA, t % DzA)[0]))
        if l_ont is None and r >= ground_halfbit:
            l_ont = k
        if l_epi is None and r > obs_q:
            l_epi = k
        if l_ont is not None and l_epi is not None:
            break
    return l_ont, l_epi


BASE_YELLOW = Q.BASELINE["yellow"]
BASE_MASK = tuple(float(v) for v in Q.BASELINE["mask"])


def run(rate_eps: float = 1.0, laps: Optional[int] = None) -> Dict[str, Any]:
    """The double hinge at one relational difference.  BEING (the ontological onset) is fixed by
    ``rate_eps`` at the ground scale; then sweep the observer precision ``Pi`` (= dp) and read where
    KNOWING (the horizon) falls relative to being — the slip in half-lives (octaves) from the fold,
    and the regime (lags / coherent / leads).  Returns the being lap, the per-Pi knowing, and the
    coherent Pi (where knowing meets being)."""
    laps = int(laps) if laps else DEFAULT_LAPS
    l_ont, _ = _scan_onsets(float(rate_eps), DP_ONT, laps)     # being — dp_obs irrelevant here
    pts: List[Dict[str, Any]] = []
    for dp in range(PI_MIN, PI_MAX + 1):
        _, l_epi = _scan_onsets(float(rate_eps), dp, laps)
        slip = round(math.log2(l_epi / l_ont), 4) if (l_epi and l_ont) else None
        if slip is None:
            regime = "unread"                                  # knowing has not happened in the window
        elif slip > 0.5:
            regime = "lags"                                    # coarse Pi — the difference is real but unread
        elif slip < -0.5:
            regime = "leads"                                   # over-precision — reading below the 'is' floor
        else:
            regime = "coherent"                                # knowing tracks being (within half a half-life)
        pts.append({"pi": dp, "quantum": 10.0 ** (-dp), "knowing_lap": l_epi,
                    "slip_octaves": slip, "regime": regime})
    scored = [p for p in pts if p["slip_octaves"] is not None]
    coh = min(scored, key=lambda p: abs(p["slip_octaves"]), default=None)
    lags = any(p["slip_octaves"] > 0 for p in scored)      # a Pi observed on the being-side (knowing lags)
    leads = any(p["slip_octaves"] < 0 for p in scored)     # a Pi observed on the over-precision side (knowing leads)
    settled = bool(lags and leads)                          # the fold is BRACKETED — the coherent Pi is trustworthy
    # the WITNESS HORIZON — the laps needed to LOCATE the fold (= the coherent Pi's own knowing).  Self-referential:
    # you cannot know where knowing meets being until you have observed long enough for that knowing to happen.
    # Under-observed (laps below it) → only the leading side is visible → the reading mislocates into over-precision.
    witness_horizon = coh["knowing_lap"] if (settled and coh) else None
    return {
        "rate_eps": round(float(rate_eps), 6), "laps": laps, "dp_ont": DP_ONT,
        "being_lap": l_ont, "ground_halfbit": 0.5 * 10.0 ** (-(DP_ONT + 3)),
        "coherent_pi": coh["pi"] if coh else None,
        "coherent_slip": coh["slip_octaves"] if coh else None,
        "n_coherent": sum(1 for p in pts if p["regime"] == "coherent"),
        "settled": settled, "witness_horizon": witness_horizon,
        "points": pts,
    }


def cross(rate_min: float = 0.25, rate_max: float = 16.0, n: int = 9,
          laps: Optional[int] = None) -> Dict[str, Any]:
    """Sweep the relational difference ``rate_eps`` (log-spaced) and read, at each, the being lap and
    the coherent Pi.  Being and knowing both scale ~1/rate_eps, so their RATIO (the slip) — hence the
    coherent Pi — should be ~invariant to the difference: coherence is a property of the ground, not of
    the difference.  A DERIVED view — not recorded."""
    laps = int(laps) if laps else 8192   # the fold sits at Pi ~4-5 — no deep coarse-Pi horizon needed
    n = max(2, int(n))
    lo, hi = math.log2(float(rate_min)), math.log2(float(rate_max))
    pts: List[Dict[str, Any]] = []
    for i in range(n):
        re = 2.0 ** (lo + (hi - lo) * i / (n - 1))
        r = run(rate_eps=re, laps=laps)
        pts.append({"rate_eps": round(re, 6), "being_lap": r["being_lap"],
                    "coherent_pi": r["coherent_pi"], "coherent_slip": r["coherent_slip"]})
    cps = [p["coherent_pi"] for p in pts if p["coherent_pi"] is not None]
    return {"rate_min": round(float(rate_min), 6), "rate_max": round(float(rate_max), 6), "n": n,
            "laps": laps, "coherent_pi_invariant": (len(set(cps)) == 1),
            "coherent_pi_mode": max(set(cps), key=cps.count) if cps else None, "points": pts}


def pi_sweep(rate_eps: float = 1.0, pi_min: float = 3.0, pi_max: float = 6.0, n: int = 31,
             laps: Optional[int] = None) -> Dict[str, Any]:
    """Sweep the observer precision Pi at FRACTIONAL resolution (quantum = 10**-pi) to pin the fold — the
    precision where knowing meets being (slip = 0).  ``being`` is fixed by ``rate_eps`` at the ground scale.
    The fold is a narrow Pi-PLATEAU (knowing sits on being's own catch for a range of Pi); its analytic edge
    is ``-log10(residual at being's lap)``.  A DERIVED view — not recorded."""
    laps = int(laps) if laps else DEFAULT_LAPS
    n = max(2, int(n))
    det_a = float(Q.BASELINE["z_detune"])
    det_b = det_a * (1.0 + float(rate_eps))
    ghb = 0.5 * 10.0 ** (-(DP_ONT + 3))
    T = F.loop_length(F.TRIADIC)
    yarc = F.resolve_yellow(BASE_YELLOW, F.TRIADIC)
    xb = [(0.0, 0.0), (11.5, 0.5)]
    zbA = [(0.0, 0.0), (11.5 + det_a, 0.5)]
    zbB = [(0.0, 0.0), (11.5 + det_b, 0.5)]
    DzA, DzB = F.loop_length(zbA), F.loop_length(zbB)
    _n, hits, _c = F.coincidences(F.TRIADIC, xb, BASE_MASK, yarc, laps)
    res: List[Tuple[int, float]] = []
    for (k, _leg, _ph) in hits:
        t = k * T + yarc
        res.append((k, abs(2.0 * (F.pos_on(zbB, t % DzB)[0] - F.pos_on(zbA, t % DzA)[0]))))
    being = next((k for k, r in res if r >= ghb), None)
    res_at_being = next((r for k, r in res if k == being), None) if being else None
    fold_pi_analytic = round(-math.log10(res_at_being), 4) if res_at_being else None
    pts: List[Dict[str, Any]] = []
    for i in range(n):
        pi = pi_min + (pi_max - pi_min) * i / (n - 1)
        q = 10.0 ** (-pi)
        kn = next((k for k, r in res if r > q), None)
        slip = round(math.log2(kn / being), 4) if (kn and being) else None
        regime = ("coherent" if slip == 0.0 else "lags" if (slip is not None and slip > 0)
                  else "leads" if (slip is not None and slip < 0) else "unread")
        pts.append({"pi": round(pi, 4), "quantum": q, "knowing_lap": kn,
                    "slip_octaves": slip, "regime": regime})
    zero = [p["pi"] for p in pts if p["slip_octaves"] == 0.0]
    fold_lo, fold_hi = (min(zero), max(zero)) if zero else (None, None)
    fold_pi = round((fold_lo + fold_hi) / 2, 4) if zero else None
    return {
        "rate_eps": round(float(rate_eps), 6), "laps": laps, "being_lap": being,
        "fold_pi": fold_pi, "fold_pi_lo": fold_lo, "fold_pi_hi": fold_hi,
        "fold_pi_analytic": fold_pi_analytic,
        "pi_min": round(float(pi_min), 4), "pi_max": round(float(pi_max), 4),
        "points": pts,
    }


def fold_of(rate_eps: float = 1.0, laps: Optional[int] = None) -> Dict[str, Any]:
    """A folded double-hinge's SIGNATURE — the reusable unit the quad hinge composes.  Returns the being
    (the '0' reference), the analytic **fold precision** (`−log₁₀(residual at being's lap)` ≈ 4.23, the
    ground-invariant fixed point), the **witness horizon** (the '1' ≈ 2·being), `coherent_pi`,
    `coherent_slip`, `settled`, and the per-Pi **regime profile** (for the XOR co-measure)."""
    r = run(rate_eps=rate_eps, laps=laps)
    being = r["being_lap"]
    fold_pi: Optional[float] = None
    if being:
        det_a = float(Q.BASELINE["z_detune"])
        det_b = det_a * (1.0 + float(rate_eps))
        T = F.loop_length(F.TRIADIC)
        yarc = F.resolve_yellow(BASE_YELLOW, F.TRIADIC)
        zbA = [(0.0, 0.0), (11.5 + det_a, 0.5)]
        zbB = [(0.0, 0.0), (11.5 + det_b, 0.5)]
        DzA, DzB = F.loop_length(zbA), F.loop_length(zbB)
        t = being * T + yarc
        rb = abs(2.0 * (F.pos_on(zbB, t % DzB)[0] - F.pos_on(zbA, t % DzA)[0]))
        fold_pi = round(-math.log10(rb), 4) if rb > 0 else None
    return {
        "rate_eps": round(float(rate_eps), 6), "being": being, "fold_pi": fold_pi,
        "witness_horizon": r["witness_horizon"], "coherent_pi": r["coherent_pi"],
        "coherent_slip": r["coherent_slip"], "settled": r["settled"],
        "regimes": {p["pi"]: p["regime"] for p in r["points"]},
    }


def record_for(seq: int, run_out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``run()`` into an oxexp-double-hinge record (matches the plugin schema)."""
    return {
        "seq": seq,
        "rate_eps": str(run_out["rate_eps"]), "laps": run_out["laps"], "dp_ont": run_out["dp_ont"],
        "being_lap": str(run_out["being_lap"]) if run_out["being_lap"] is not None else "none",
        "ground_halfbit": str(run_out["ground_halfbit"]),
        "coherent_pi": str(run_out["coherent_pi"]) if run_out["coherent_pi"] is not None else "none",
        "coherent_slip": str(run_out["coherent_slip"]) if run_out["coherent_slip"] is not None else "none",
        "n_coherent": run_out["n_coherent"],
        "settled": "true" if run_out.get("settled") else "false",
        "witness_horizon": str(run_out["witness_horizon"]) if run_out.get("witness_horizon") is not None else "none",
        "points": json.dumps(run_out["points"]),
    }
