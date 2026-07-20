"""
daemon/xor.py — The XOR Gate engine (oxexp-xor — the v2 sponge witness).
==================================================================================================
The XOR read FROM THE A-PRIORI: not a comparator (a posteriori *match*) but an OPEN/CLOSED GATE with the
shared immutable prior as the reference input, plus the SPONGE that absorbs an open difference.

  GATE  ``XOR(claim, prior)`` — CLOSED iff the claim IS the prior (claim_rate == 0, a-priori identity);
        OPEN iff the claim differs (a relational difference).  This is the LDD O/C.
  SPONGE  the witness (a folded double-hinge) ABSORBS an open difference by RE-GROUNDING the claim on the
        shared prior (relocating it on the witness's fold — this is *attest*).  Grounded (folded) claim →
        re-expressible → ABSORBED, the gate re-closes (the difference metabolised).  Un-groundable claim
        (bare, or not-yet-folded) → a RESIDUAL E (the anti-causal bit; the trust-decay signal).

Absorption is RE-GROUNDING on the prior, NEVER a tolerance — a grounded difference of ANY size absorbs; an
ungrounded one leaves the residual E regardless of size.  Reuses ``daemon/double_hinge`` (``fold_of``); a
readout over the frozen substrate, no new physics.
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

from daemon import double_hinge as DH        # noqa: E402  -- the folded double-hinge unit (the sponge's ground)


def run(claim_rate: float = 1.0, witness_rate: float = 3.0, claim_bare: bool = False,
        claim_laps: Optional[int] = None, laps: Optional[int] = None) -> Dict[str, Any]:
    """Present a CLAIM to the a-priori XOR gate + the sponge.

    ``claim_rate``  — the claim's relational stance (0 = the claim IS the prior → gate CLOSED / identity).
    ``claim_bare``  — a structurally un-groundable claim (no knowing axis → never folds → residual E).
    ``claim_laps``  — the claim's own observation window (too small → not-yet-folded → residual E for now).
    ``witness_rate`` / ``laps`` — the sponge (the folded witness) and its window.
    """
    witness = DH.fold_of(rate_eps=witness_rate, laps=laps)          # the sponge — must itself be folded to absorb
    if claim_bare:
        claim_fold, claim_being, claim_settled = None, None, False
    else:
        c = DH.fold_of(rate_eps=claim_rate, laps=(int(claim_laps) if claim_laps else laps))
        claim_fold, claim_being, claim_settled = c["fold_pi"], c["being"], c["settled"]

    # THE GATE — XOR(claim, prior): closed iff the claim is the prior (identity, rate 0), open iff it differs
    # (a bare claim is a difference by construction).
    gate_open = bool(claim_bare or float(claim_rate) != 0.0)

    # THE SPONGE — absorb iff the claim is GROUNDED on the shared prior (the witness folded + the claim folded,
    # hence re-expressible on the witness's fold). Re-grounding, not a tolerance.
    sponge_ready = bool(witness["settled"])
    absorbed = bool(gate_open and sponge_ready and claim_settled and not claim_bare)
    residual_E = 0 if (not gate_open or absorbed) else 1            # the anti-causal E bit (un-groundable remainder)
    re_closed = bool((not gate_open) or absorbed)

    if not gate_open:
        state, why = "closed-identity", "the claim IS the prior (a-priori identity) — sealed, nothing to absorb"
    elif absorbed:
        state, why = "closed-absorbed", "grounded → re-grounded on the shared prior (the difference metabolised)"
    elif claim_bare:
        state, why = "open-residual", "bare / un-groundable → residual E (never folds on the prior)"
    elif not sponge_ready:
        state, why = "open-residual", "the sponge (witness) is not yet folded — raise laps so it can absorb"
    else:
        state, why = "open-residual", "the claim is not yet folded (under-observed) → residual E; grounds with more laps"

    return {
        "claim_rate": round(float(claim_rate), 6), "witness_rate": round(float(witness_rate), 6),
        "claim_bare": bool(claim_bare),
        "claim_laps": int(claim_laps) if claim_laps else None,
        "laps": int(laps) if laps else int(DH.DEFAULT_LAPS),
        "witness_fold": witness["fold_pi"], "sponge_ready": sponge_ready,
        "claim_fold": claim_fold, "claim_being": claim_being, "claim_settled": claim_settled,
        "gate_open": gate_open, "absorbed": absorbed, "residual_E": residual_E, "re_closed": re_closed,
        "state": state, "why": why,
    }


def grounding_sweep(claim_rate: float = 0.2333016, witness_rate: float = 1.0,
                    n_min: int = 8, n_max: int = 12) -> Dict[str, Any]:
    """The metabolic transition: sweep the CLAIM's own observation window (laps = 2^n) and watch the residual
    E drop to 0 the moment the claim FOLDS (grounds) on the shared prior — the sponge then absorbs it.  Not a
    difference-size threshold (that would be a tolerance): a grounded claim of any size absorbs.  This shows
    *grounding*, not tolerance — the claim crosses its own **witness horizon** and the E vanishes.

    O(1) per octave: the witness never changes and grounding depends only on the claim's fixed witness
    horizon (~2·being) versus each window — so both folds are computed ONCE (was: a full fold per octave,
    which recomputed the deep witness every time and hung at large n)."""
    n_min, n_max = max(1, int(n_min)), min(20, int(n_max))
    deep = min(2 ** n_max, 262144)                                  # deep enough to bracket a horizon in range
    witness = DH.fold_of(rate_eps=witness_rate, laps=deep)          # the sponge — computed ONCE
    claim = DH.fold_of(rate_eps=claim_rate, laps=deep)             # the claim's being + witness horizon — ONCE
    horizon = claim["witness_horizon"]                              # the claim grounds when its window >= this
    pts: List[Dict[str, Any]] = []
    for ne in range(n_min, n_max + 1):
        laps = 2 ** ne
        settled = bool(horizon is not None and horizon <= laps)     # grounds once the window exceeds the horizon
        absorbed = bool(witness["settled"] and settled)
        pts.append({"n": ne, "claim_laps": laps, "claim_settled": settled,
                    "absorbed": absorbed, "residual_E": 0 if absorbed else 1})
    ground_octave = next((p["n"] for p in pts if p["absorbed"]), None)
    return {"claim_rate": round(float(claim_rate), 6), "witness_rate": round(float(witness_rate), 6),
            "n_min": n_min, "n_max": n_max, "being": claim["being"], "witness_horizon": horizon,
            "ground_octave": ground_octave, "points": pts}


def record_for(seq: int, run_out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``run()`` into an oxexp-xor record (matches the plugin schema)."""
    return {
        "seq": seq,
        "claim_rate": str(run_out["claim_rate"]), "witness_rate": str(run_out["witness_rate"]),
        "claim_bare": "true" if run_out["claim_bare"] else "false",
        "claim_laps": str(run_out["claim_laps"]) if run_out["claim_laps"] is not None else "none",
        "laps": run_out["laps"],
        "claim_fold": str(run_out["claim_fold"]) if run_out["claim_fold"] is not None else "none",
        "witness_fold": str(run_out["witness_fold"]) if run_out["witness_fold"] is not None else "none",
        "gate_open": "true" if run_out["gate_open"] else "false",
        "absorbed": "true" if run_out["absorbed"] else "false",
        "residual_E": run_out["residual_E"],
        "re_closed": "true" if run_out["re_closed"] else "false",
        "state": run_out["state"],
    }
