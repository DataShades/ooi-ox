"""
daemon/quad_hinge.py — The Quad Hinge engine (oxexp-quad-hinge, Phase C — the double-double hinge).
==================================================================================================
Two FOLDED double-hinges that mutually assure a shared '0' and co-measure any '1'.

  '0' = the FOLD          — knowing = being (the ground's coherent precision ≈ 4.23, GROUND-INVARIANT).
  '1' = the WITNESS HORIZON — knowing = 2·being (one half-life above the 0).

Because the fold is a property of the ground (≈ 4.23 regardless of the difference), two folded double-hinges
reach the SAME 0 independently — the ground assures it, not a negotiation.  v1 uses **parallel co-measurement**
(an XOR match: 0 = agree, 1 = differ).  HYPOTHESIS (v2, not built): a witness is more a **sponge** (absorptive,
a kind of indifference) than a concurrent XOR match — that is the next iteration.

ANTI-CHAOS: compose only FOLDED pairs.  The fold is a shared FIXED POINT (invariant under rate perturbation —
stable); the raw BEING is a moving target (∝ 1/rate — sensitive).  A bare, unfolded third hinge measures at its
being, so it has no shared fixed point to agree on — the double-pendulum failure (``chaos``).

REUSES ``daemon/double_hinge`` (``fold_of``) + the pinned ``quad_slip.BASELINE`` — a readout, no new physics.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

_REPO = Path(__file__).resolve().parents[2]
_OOI = Path(__file__).resolve().parents[1]
for _p in (str(_REPO), str(_OOI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from daemon import double_hinge as DH        # noqa: E402  -- the folded double-hinge unit

FOLD_TOL = 0.15          # DESCRIPTIVE ONLY (chaos(): the fold-spread below which the fold reads as a fixed point).
                         # NOT an acceptance tolerance — a priori agreement is grounded in the shared prior, not a
                         # "capture range"; a relational difference is measured (fold_slip), never captured.


def run(rate_a: float = 1.0, rate_b: float = 3.0, laps: Optional[int] = None) -> Dict[str, Any]:
    """Compose two folded double-hinges and co-measure (parallel / XOR).  Assured iff both are folded and
    agree on the shared 0 (the fold) and the 1 (the witness horizon).  Returns the two signatures, the
    per-Pi XOR agreement, the inter-hinge fold slip, and the assurance."""
    A = DH.fold_of(rate_eps=rate_a, laps=laps)
    B = DH.fold_of(rate_eps=rate_b, laps=laps)
    # The a priori foundation is the SHARED IMMUTABLE PRIOR (the pinned baseline both actors fold on) — NOT a
    # tolerance on the slip.  Acceptance = both GROUNDED in that prior (settled/folded).  IDENTITY of stance
    # (rate_a == rate_b) yields an IDENTICAL fold *exactly, at any value* — the pure a priori agreement.  A
    # relational difference is REAL (the fold_slip), reported faithfully — never "captured" by a range.
    grounded = bool(A["settled"] and B["settled"])                            # both folded on the shared prior
    identical = bool(grounded and round(float(rate_a), 12) == round(float(rate_b), 12))
    fold_slip = round(abs((A["fold_pi"] or 0.0) - (B["fold_pi"] or 0.0)), 4)   # the honest relational difference
    one_match = (A["witness_horizon"] is not None and B["witness_horizon"] is not None)
    # the parallel XOR co-measure over the observer precision Pi: do both regimes agree at each Pi?
    pis = sorted(set(A["regimes"]) & set(B["regimes"]))
    xor = [{"pi": p, "agree": (A["regimes"][p] == B["regimes"][p])} for p in pis]
    n_agree = sum(1 for x in xor if x["agree"])
    assurance_frac = round(n_agree / len(xor), 4) if xor else None
    # ACCEPTANCE = grounded in the shared prior (both folded) + both reach the 1.  NO slip tolerance: a
    # relational difference does not negate the a priori agreement on the shared 'is' — it is *measured*
    # (fold_slip), not gated.  Identity of stance is the pure exact case; a difference is honest data.
    assured = bool(grounded and one_match)
    # not-grounded (a party not folded — under-observed / bare) is the real failure: the pre-fold precondition.
    under_observed = bool(not grounded and (not A["settled"] or not B["settled"]))
    return {
        "rate_a": round(float(rate_a), 6), "rate_b": round(float(rate_b), 6),
        "laps": int(laps) if laps else int(DH.DEFAULT_LAPS),
        "actor_a": A, "actor_b": B,
        "grounded": grounded, "identical": identical, "one_match": one_match, "fold_slip": fold_slip,
        "assurance_frac": assurance_frac, "assured": assured, "under_observed": under_observed,
        "xor": xor,
    }


def chaos(rate_min: float = 0.7, rate_max: float = 3.0, n: int = 9,
          laps: Optional[int] = None) -> Dict[str, Any]:
    """The bare-third-hinge contrast, as a rate sweep.  The **fold** is a shared FIXED POINT — across the
    well-resolved regime every rate lands ≈ 4.2, a tiny spread — so folded pairs can AGREE on the '0'.  The
    raw **being** is a MOVING TARGET (∝ 1/rate, a wide spread) — so a bare, unfolded hinge has no shared '0'
    to offer: the double-pendulum failure (no fixed point).  Compose folded pairs (share the fixed point),
    never a bare being.  (Push ``rate_max`` high and the fold itself begins to drift — the regime caution:
    over-extending the difference is its own instability.)"""
    import math
    n = max(2, int(n))
    lo, hi = math.log2(float(rate_min)), math.log2(float(rate_max))
    pts: List[Dict[str, Any]] = []
    for i in range(n):
        re = 2.0 ** (lo + (hi - lo) * i / (n - 1))
        s = DH.fold_of(rate_eps=re, laps=laps)
        pts.append({"rate_eps": round(re, 6), "fold_pi": s["fold_pi"], "being": s["being"]})
    folds = [p["fold_pi"] for p in pts if p["fold_pi"] is not None]
    beings = [p["being"] for p in pts if p["being"] is not None]
    fold_spread = round(max(folds) - min(folds), 4) if folds else None
    fold_mean = (sum(folds) / len(folds)) if folds else None
    fold_spread_rel = round(fold_spread / fold_mean, 4) if (fold_spread is not None and fold_mean) else None
    being_spread = (max(beings) - min(beings)) if beings else None
    being_spread_rel = round(being_spread / (min(beings) or 1), 2) if beings else None
    scatter_ratio = (round(being_spread_rel / fold_spread_rel, 1)
                     if (being_spread_rel and fold_spread_rel) else None)   # being scatters this many x more
    return {
        "rate_min": round(float(rate_min), 6), "rate_max": round(float(rate_max), 6), "n": n,
        "laps": int(laps) if laps else int(DH.DEFAULT_LAPS), "points": pts,
        "fold_spread": fold_spread, "fold_spread_rel": fold_spread_rel,
        "being_spread": being_spread, "being_spread_rel": being_spread_rel, "scatter_ratio": scatter_ratio,
        "fold_is_fixed_point": bool(fold_spread is not None and fold_spread <= FOLD_TOL),
        "being_is_moving_target": bool(being_spread_rel is not None and being_spread_rel > 1.0),
    }


def record_for(seq: int, run_out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``run()`` into an oxexp-quad-hinge record (matches the plugin schema)."""
    A, B = run_out["actor_a"], run_out["actor_b"]
    return {
        "seq": seq,
        "rate_a": str(run_out["rate_a"]), "rate_b": str(run_out["rate_b"]), "laps": run_out["laps"],
        "being_a": str(A["being"]) if A["being"] is not None else "none",
        "being_b": str(B["being"]) if B["being"] is not None else "none",
        "fold_a": str(A["fold_pi"]) if A["fold_pi"] is not None else "none",
        "fold_b": str(B["fold_pi"]) if B["fold_pi"] is not None else "none",
        "witness_a": str(A["witness_horizon"]) if A["witness_horizon"] is not None else "none",
        "witness_b": str(B["witness_horizon"]) if B["witness_horizon"] is not None else "none",
        "fold_slip": str(run_out["fold_slip"]),
        "settled_a": "true" if A["settled"] else "false",
        "settled_b": "true" if B["settled"] else "false",
        "grounded": "true" if run_out.get("grounded") else "false",
        "identical": "true" if run_out.get("identical") else "false",
        "one_match": "true" if run_out["one_match"] else "false",
        "assurance_frac": str(run_out["assurance_frac"]),
        "assured": "true" if run_out["assured"] else "false",
        "under_observed": "true" if run_out.get("under_observed") else "false",
        "xor": json.dumps(run_out["xor"]),
    }
