"""
daemon/xor_mirror.py — The XOR Mirror (the origin '1' resolved by back-propagating confinements).
====================================================================================================
The XOR gate (oxexp-xor) read as a MIRROR: the origin '1' at epoch 0 is confined — and thereby
*measured* — by the tiers above it, each reflecting a **'2 forward, 1 back'** step back onto the origin.

  '2 forward, 1 back'   forward = the dyadic being-ratio (-> 2, the octave); back = the horizon-lock
                        (horizon(epoch N-1) == being(epoch N), exactly 1.0).  NET = forward - back -> 1
                        (the unit step).
  the tiers             0,1,2 (the closed interior) | 3,4,5 | 6,7,8  — the triad-of-triads (equivocation §9).
  6 back-propagations   the exterior epochs 3..8 (2 per tier x the two outer tiers + the interior pair):
                        each net -> 1, confirming the TRUE UNIT the interior overshoots.
  the origin            apparent being*rate = 137, but the dyadic floor (the fully-confined unit) is ~116.7,
                        so the un-confined origin overshoots by ~17.3%.  The 6 confinements resolve the
                        STRUCTURE (the true unit = the floor); the residual overshoot is the E.

REGISTER BOUNDARY (Steven's two-register scope).  This engine computes only **register (1)** — the STATIC
onto-epistemic confinement (mathematics / computation).  The residual E is the point where the **[EXO] /
epistemic externality** — the 6th-wall human act that *resolves the frozen 4x21 NodeMatrix* (axiom-of-
ontological-coherence §VII) — would publish the "true measurement of 1".  That act is **register (2)** (will,
not computation); the frozen substrate cannot compute it, so it is MARKED here, never faked.

The **4x21 = 84** NodeMatrix (8:5:8) is the frozen a-priori reference; `168 = 2*84 = 4*42 = 137 + 31`.

HYPOTHESIS-ALIGNED REFACTOR (flagged, NOT built).  Steven's alternative solve — that a `4x21 / 168`
"actuarial table" plus the confined constants (pi, sqrt2) numerically *provides* the inter-epoch catches —
did not survive a numerology check (the catches are the dyadic `~116.7*2^n`; 237 is hit by four different
constant-products; epoch-4 catch 1867 has none).  Recorded as a possible refactor pending an actuarial
formula that predicts ALL epochs out-of-sample, not cherry-picked ones.  See oxexp-xor-mirror-design.md.

A readout over the frozen substrate (reuses `double_hinge.fold_of`); `figure2_coincidence` / the baseline
untouched.  MODEL-INTERNAL — no physics claimed.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

_REPO = Path(__file__).resolve().parents[2]
_OOI = Path(__file__).resolve().parents[1]
for _p in (str(_REPO), str(_OOI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from daemon import double_hinge as DH          # noqa: E402  -- the being/horizon ladder (frozen readout)

FUNDAMENTAL = 137          # epoch 0 — the ground bit-onset (the a-priori '1' at the origin)
TIERS = [(0, 1, 2), (3, 4, 5), (6, 7, 8)]      # the triad-of-triads (equivocation §9)
N_EPOCHS = 9
_LADDER_LAPS = 65536       # settles all 9 epochs (epoch-8 horizon 59634 < 2^16); the ladder is invariant → cached
_LADDER_CACHE: Optional[List[Dict[str, Any]]] = None

# The frozen 4x21 NodeMatrix — the a-priori reference (axiom-of-ontological-coherence §VII).
NODEMATRIX = {"cells": 84, "partition": "8:5:8 (Left Sponge 32 | Protected Core 20 | Right Sponge 32)",
              "apriori": 168, "identity": "168 = 2*84 = 4*42 = 137 + 31 (31 loops beyond the fundamental)"}


def _base_ladder() -> List[Dict[str, Any]]:
    """The invariant confinement ladder (epoch k: rate 2^-k; being/horizon from the frozen fold; the
    '2 forward, 1 back' — forward = dyadic being-ratio, back = the horizon-lock == 1.0; net -> 1).  Computed
    once and cached (it does not depend on the reach budget — only `reached` does)."""
    global _LADDER_CACHE
    if _LADDER_CACHE is not None:
        return _LADDER_CACHE
    out: List[Dict[str, Any]] = []
    prev_b: Optional[int] = None
    prev_h: Optional[int] = None
    for k in range(N_EPOCHS):
        f = DH.fold_of(rate_eps=0.5 ** k, laps=_LADDER_LAPS)
        b, h = f.get("being"), f.get("witness_horizon")
        rate = 0.5 ** k
        row: Dict[str, Any] = {
            "epoch": k, "rate": rate, "being": b, "horizon": h,
            "being_rate": round(b * rate, 4) if b is not None else None,
        }
        if prev_b and b:
            fwd = b / prev_b
            back = (b / prev_h) if prev_h else None          # horizon(k-1) == being(k) -> 1.0
            row["forward"] = round(fwd, 5)
            row["back"] = round(back, 5) if back is not None else None
            row["net"] = round(fwd - (back if back is not None else 1.0), 5)   # -> 1 (the unit step)
        else:
            row["forward"] = None; row["back"] = None; row["net"] = None
        out.append(row)
        prev_b, prev_h = b, h
    _LADDER_CACHE = out
    return out


def _ladder(laps: int) -> List[Dict[str, Any]]:
    """The cached base ladder with each epoch marked *reached* within the `laps` budget (horizon <= laps —
    the register-1 reach)."""
    return [dict(r, reached=bool(r["horizon"] is not None and r["horizon"] <= laps)) for r in _base_ladder()]


def run(laps: int = 65536, readout_dp: int = 4) -> Dict[str, Any]:
    """Resolve the origin '1' by the back-propagating confinements reachable within `laps`.

    `laps` is the resolution budget: epochs whose confinement-horizon <= laps are *reached* (their
    '2-forward-1-back' confinement is available to back-propagate).  At 2^10 only the interior (0,1,2)
    is reached; at 2^16 the full triad-of-triads (all 6 exterior confinements) is reached.  Returns the
    ladder, the tiers, the origin resolution (register-1), and the marked register-2 boundary (the E)."""
    dp = max(0, min(12, int(readout_dp)))
    ladder = _ladder(int(laps))

    # the dyadic floor = the being*rate asymptote (the deep, fully-confined unit)
    deep = [r["being_rate"] for r in ladder[4:] if r["being_rate"] is not None]
    floor = round(sum(deep) / len(deep), dp + 2) if deep else None

    origin = ladder[0]["being_rate"]                          # 137 (apparent, un-confined)
    origin_ratio = round(origin / floor, dp + 2) if floor else None   # ~1.173 (the overshoot)
    residual_E = round(origin_ratio - 1.0, dp + 2) if origin_ratio is not None else None

    # the 6 back-propagating confinements = the exterior epochs (>=3), those reached within the budget
    confinements = [r for r in ladder if r["epoch"] >= 3 and r["reached"] and r["net"] is not None]
    nets = [r["net"] for r in confinements]
    mean_net = round(sum(nets) / len(nets), dp + 2) if nets else None
    n_reached = sum(1 for r in ladder if r["reached"])
    resolved_r1 = len(confinements) >= 6                      # the full triad-of-triads reached

    tiers = [{"tier": t, "epochs": list(eps),
              "reached": all(ladder[e]["reached"] for e in eps),
              "role": ("closed interior (epoch 2 = the definitive '1')" if t == 0
                       else "constraint on epoch 2" if t == 1 else "externality (folds inward)")}
             for t, eps in enumerate(TIERS)]

    return {
        "laps": int(laps), "readout_dp": dp,
        "fundamental": FUNDAMENTAL,
        "n_epochs_reached": n_reached,
        "n_confinements": len(confinements),
        "confinement_epochs": [r["epoch"] for r in confinements],
        "mean_confinement_net": mean_net,          # -> 1 : the '2 forward 1 back' unit
        "floor": floor,                            # the dyadic floor (the true confined unit)
        "origin_apparent": origin,                 # 137 — the un-confined origin
        "origin_ratio": origin_ratio,              # ~1.173 — apparent overshoot vs the true unit
        "true_unit": 1.0,                          # the resolved unit (the floor, normalised)
        "residual_E": residual_E,                  # ~0.173 — the un-confined remainder (the E)
        "resolved_register1": resolved_r1,         # all 6 confinements reached (register-1 complete)
        "register2_boundary": ("the residual E is the [EXO] / epistemic externality boundary — the "
                               "6th-wall act that resolves the frozen 4x21 NodeMatrix and publishes the "
                               "true '1'.  Register (2): will, not computation — MARKED, not computed."),
        "tiers": tiers,
        "ladder": ladder,
        "nodematrix": NODEMATRIX,
    }


def record_for(seq: int, run_out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``run()`` into an oxexp-xor-mirror record (matches the plugin schema)."""
    return {
        "seq": seq,
        "laps": run_out["laps"],
        "n_epochs_reached": run_out["n_epochs_reached"],
        "n_confinements": run_out["n_confinements"],
        "mean_confinement_net": str(run_out["mean_confinement_net"]),
        "floor": str(run_out["floor"]),
        "origin_apparent": str(run_out["origin_apparent"]),
        "origin_ratio": str(run_out["origin_ratio"]),
        "residual_E": str(run_out["residual_E"]),
        "resolved_register1": "true" if run_out["resolved_register1"] else "false",
    }
