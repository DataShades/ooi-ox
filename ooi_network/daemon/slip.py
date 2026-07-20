"""
daemon/slip.py — the Slip engine (oxexp-slip).
==================================================================================================
Computes the figure-2 dynamical reading of THE SLIP for a given set of parameters, by REUSING the
authoritative generator ``figure2_coincidence.py`` (repo root) -- passing the mask / yellow-dot /
laps as arguments, never modifying it.  One call = one run = one dataset row.

The geometry is the corrected one (B = the (11.5, 0.5) bus line): A on the triadic loop
(0,0)->(5,2)->(11,1), B on the dyadic bus line (0,0)->(11.5,0.5); same speed; the slip ``T - D``
walks B's phase; the count is how often B is found in the prime mask at A's once-per-lap yellow-dot
arrival.

This is a READOUT over the frozen substrate's geometry -- no core physics; stdlib + the generator
only (the module is loaded by the SoA, which already runs the other daemon engines).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Sequence

# The authoritative generator lives at the repo root (one level above ooi_network); add it to the
# path and reuse it unmodified -- the same module figure2_coincidence's test pins.
_REPO = Path(__file__).resolve().parents[2]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

import figure2_coincidence as F  # noqa: E402  -- reused, never modified


def run(mask: Sequence[float] = (2, 0, 5, 1), yellow: str = "construct",
        laps: Optional[int] = None) -> Dict[str, Any]:
    """One slip run -> the figure-2 outputs for ``(mask, yellow, laps)``.

    ``mask`` = (x0, y0, x1, y1) prime-mask box; ``yellow`` = construct|origin|apex|node|<arc>;
    ``laps`` = laps to scan (default: one beat).  Deterministic; reproducible.
    """
    mask_t = tuple(float(v) for v in mask)
    if len(mask_t) != 4:
        raise ValueError("mask must be (x0, y0, x1, y1)")
    T = F.loop_length(F.TRIADIC)
    D = F.loop_length(F.DYADIC)
    arc = F.resolve_yellow(yellow, F.TRIADIC)
    n, hits, ctx = F.coincidences(F.TRIADIC, F.DYADIC, mask_t, arc, laps)
    yd = F.construct_yellow_perp() if yellow == "construct" else None
    return {
        "mask": [round(v, 3) for v in mask_t],
        "yellow": yellow,
        "yellow_arc": round(arc, 4),
        "yellow_dot": [round(yd[0], 4), round(yd[1], 4)] if yd else None,
        "laps": int(ctx["laps"]),
        "t_triadic": round(T, 4),
        "d_dyadic": round(D, 4),
        "slip": round(ctx["slip"], 4),
        "beat_laps": round(ctx["beat"], 2),
        "windows": [[round(a, 3), round(b, 3)] for a, b in ctx["windows"]],
        "coincidences": int(n),
        "first_catch_lap": hits[0][0] if hits else None,
        "first_catch_leg": hits[0][1] if hits else None,
        "catch_laps": [h[0] for h in hits],     # for the 4x21 NodeMatrix grid
        "catch_legs": [h[1] for h in hits],
    }


def record_for(seq: int, run_out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``run()`` output into an oxexp-slip record (matches the plugin schema).

    ``first_catch_lap`` is omitted when there is no catch (a None in an int field would fail
    validation); everything else is always present.
    """
    rec: Dict[str, Any] = {
        "seq": seq,
        "mask": ",".join(str(v) for v in run_out["mask"]),
        "yellow": run_out["yellow"],
        "laps": run_out["laps"],
        "t_triadic": run_out["t_triadic"],
        "d_dyadic": run_out["d_dyadic"],
        "slip": run_out["slip"],
        "beat_laps": run_out["beat_laps"],
        "windows": json.dumps(run_out["windows"]),
        "coincidences": run_out["coincidences"],
        "catch_laps": json.dumps(run_out.get("catch_laps", [])),
    }
    if run_out.get("first_catch_lap") is not None:
        rec["first_catch_lap"] = run_out["first_catch_lap"]
    return rec
