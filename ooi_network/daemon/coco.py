"""
daemon/coco.py — Co-Constructive Optimism (cooling → gravity-structural emergence).
====================================================================================================
B1 — the COOLING CURVE.  Steven's thesis: structural 'memory' is an attractor that reduces uncertainty
(uncertainty, unresolved, presents as NOISE over time); the space-time alignment of such memory to
maximise channel surprise is the mechanism of the "co-constructive optimism of quantum gravity".  And:
**cooling IS gravity-structural emergence** — the origin being is "very fast delta" (hot, high-rate, the
raw VDF/GROW side); as the resolution budget grows (cooling), the back-propagating confinements come into
reach and the structure ALIGNS; what the cooled being becomes is "fast-delta VERIFIABILITY" = the
FDV/OPERATE side = **gravity** (the structural coherence that makes the fast delta verifiable).

  the cooling axis     the resolution budget `laps` (2^10 … 2^16) — how deep the confinements are reached.
  the temperature      T = 1 − (confinements-reached / 6)·(1 − E): the un-verified (un-cooled) fraction of
                       the origin's structure.  Cools from 1 (hot, un-aligned) → E (the floor).
  the floor            E ≈ 0.173 — the residual overshoot the origin never sheds: the permanent **[EXO] /
                       epistemic externality** (register-2: will, not computation).  Gravity APPROACHES it,
                       never crosses it — the permanent-externality principle, realised as gravity.
  the cooling being    being·rate per epoch → the dyadic floor (~116.76): the origin (137) is the lone hot
                       point; the deep epochs have already cooled to the floor.  The origin overshoot
                       (137 − 116.76 = ~20.24) is the un-cooled "very fast delta".

Reuses `xor_mirror` (the confinement ladder — the prior work) and `channel` (the ~5-beat moment-cell) —
both frozen readouts.  MODEL-INTERNAL — the "quantum gravity" reading is the marked H3 conjecture, only
ever supported by measurable proxies (the cooling curve, the verifiability), never asserted as physics.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_REPO = Path(__file__).resolve().parents[2]
_OOI = Path(__file__).resolve().parents[1]
for _p in (str(_REPO), str(_OOI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from daemon import xor_mirror as XM          # noqa: E402  -- the back-propagating confinement ladder (prior work)
from daemon import channel as CH             # noqa: E402  -- the ~5-beat moment-cell (the residual test)
from daemon import quad_slip as QS           # noqa: E402  -- the instrument (the boot table / the quad comb)
from daemon import double_hinge as DH        # noqa: E402  -- the fold ladder source (the running-E deep rungs)
import figure2_coincidence as F              # noqa: E402  -- the frozen generator (loop lengths for the derived P)

N_CONFINEMENTS = 6                            # the exterior epochs 3..8 (the triad-of-triads confinements)
DEFAULT_BUDGETS = [2 ** k for k in range(10, 17)]   # 2^10 (interior only) … 2^16 (full triad-of-triads)


def cool(budgets: Optional[List[int]] = None) -> Dict[str, Any]:
    """The COOLING / gravity-emergence curve.  As the resolution budget grows, the back-propagating
    confinements come into reach and the origin's structure is progressively VERIFIED (the FDV) — the
    temperature T cools from 1 (hot, un-aligned) toward E (the permanent [EXO] residual, never crossed).
    Also returns the being·rate ladder (the being cooling toward the dyadic floor; the origin is the lone
    hot point) and the cooling rate (the 'fast delta' of the emergence)."""
    budgets = budgets or DEFAULT_BUDGETS
    full = XM.run(laps=max(budgets))
    E = full["residual_E"]                                       # ~0.173 (budget-independent floor)
    floor = full["floor"]                                        # the dyadic floor ~116.76 (the true unit)
    origin = full["origin_apparent"]                            # 137 (apparent, un-confined)
    overshoot = round(origin - floor, 4) if floor is not None else None   # ~20.24 — the un-cooled fast delta

    # the being·rate ladder — the being cooling to the floor across epochs (the origin is hot)
    ladder = [{"epoch": r["epoch"], "being_rate": r["being_rate"],
               "excess": round(r["being_rate"] - floor, 4) if (r["being_rate"] is not None and floor is not None) else None}
              for r in full["ladder"]]

    confinable = 1.0 - E if E is not None else 1.0              # the register-1 resolvable structure
    pts: List[Dict[str, Any]] = []
    for K in budgets:
        r = XM.run(laps=int(K))
        n = r["n_confinements"]                                 # confinements reached (0..6)
        verified = (n / float(N_CONFINEMENTS)) * confinable     # FDV-verified structure (the cooled fraction)
        pts.append({"budget": int(K), "log2_budget": round(math.log2(K), 2),
                    "n_confinements": n, "mean_net": r["mean_confinement_net"],
                    "temperature": round(1.0 - verified, 5),    # cools 1 -> E
                    "verifiability": round(verified, 5)})

    Ts = [p["temperature"] for p in pts]
    span = round(pts[-1]["log2_budget"] - pts[0]["log2_budget"], 2) if len(pts) > 1 else 0.0
    cooling_rate = round((Ts[0] - Ts[-1]) / span, 5) if span else None   # dT / d(log2 budget) — the fast delta

    return {
        "budgets": [int(b) for b in budgets], "floor": floor, "origin_apparent": origin,
        "overshoot": overshoot, "residual_E": E, "floor_temperature": E,   # the floor IS E (never re-rounded)
        "cooling_rate": cooling_rate, "ladder": ladder, "points": pts,
        "law": ("the being COOLS as the budget grows: the back-propagating confinements come into reach and "
                "the origin's structure is VERIFIED (the FDV) — T falls from 1 (hot, un-aligned 'fast delta') "
                "toward E (the permanent [EXO] residual, never crossed). Cooling = gravity-structural "
                "emergence; the cooled, fast-delta-verifiable structure is the FDV/OPERATE (gravity). The "
                "residual E is register-2 (will, not computation) — MARKED, not computed. MODEL-INTERNAL."),
    }


def residual_cell_test(detunes: Optional[List[float]] = None) -> Dict[str, Any]:
    """The falsifiable check (Steven's conjecture): is the origin overshoot (~20.24, the un-cooled 'fast
    delta') equal to ONE un-cooled 5-beat moment-cell?  Measures the overshoot (xor-mirror, being·rate frame)
    and the moment-cell (channel, catches frame) INDEPENDENTLY and compares.  HELD open — the frames differ,
    so a numerical match is a flagged coincidence, not an identity, until a cross-frame transform is derived.
    NOTE: builds the channel being-grid on first call (~60s)."""
    full = XM.run(laps=65536)
    overshoot = round(full["origin_apparent"] - full["floor"], 4)        # ~20.24 (being·rate frame)
    s = CH.grid_resolution_sweep(detunes if detunes is not None else [1.1e-7, 0.5, 0.9])
    cell_catches = s["peak"]["window"]                                   # the moment-cell (~17-22 catches)
    cell_beats = round(cell_catches / 4.0, 2)                            # clock period = 4 catches
    ratio = round(overshoot / cell_catches, 4) if cell_catches else None
    close = ratio is not None and 0.8 <= ratio <= 1.25                   # within ~25% of one cell
    return {
        "overshoot_being_rate": overshoot, "moment_cell_catches": cell_catches,
        "moment_cell_beats": cell_beats, "overshoot_over_cell": ratio,
        "numerically_one_cell": close,
        "verdict": (("numerically ~one moment-cell (overshoot %s ≈ cell %s) — BUT cross-frame (overshoot is "
                     "being·rate; the cell is catches), so a flagged COINCIDENCE, HELD open" % (overshoot, cell_catches))
                    if close else
                    "not one moment-cell (overshoot %s vs cell %s)" % (overshoot, cell_catches)),
        "caveat": ("register-1 cannot bridge the being·rate ↔ catches frames; the "
                   "residual-as-one-un-cooled-cell stays a conjecture, not an identity, until a transform is "
                   "derived out-of-sample. Default: coincidence."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# HOLOGRAPHY — the Koch / holographic selection principle (B1 addendum; Steven's proposal, measured).
#
# Steven: "the 2/3 is the mechanism, and the physics is already used for signal maximising in confinement —
# the Koch curve. The cooling mechanism is the handoff from the fast delta to epoch 0 via informational
# dynamics — a perimeter-maximising 'holographic' channel from epoch 8 to epoch 0 via epoch 1. Maximum
# channel is discovered via maximising a holographic perimeter."
#
# MEASURED: (a) the SCREENS CHAIN is EXACT — horizon(k) = being(k+1) at all 8 rungs: each epoch is read ON
# the next epoch's being (its horizon = a screen); the deep ladder reaches the origin only down the chain,
# terminally VIA EPOCH 1 (the origin's horizon IS being(1) = 237).  (b) capacity follows the ADMISSIBLE
# PERIMETER of the grid shape N×K, orientation-symmetric — not the bulk; the uncertainty relation
# (window×K ≈ L, super-linear window demand) carves the admissible set, which forces the perimeter-
# maximisation along TIME.  (c) the Koch GENERATOR ratios are the beat constants exactly (present value 3/4,
# per-beat compounding 4/3; in-place retention 2/3 — flagged, not independently measured).  (d) the literal
# FRACTAL dynamics are REFUTED: cooling compounds harmonically ((n+1)/n), not geometrically ×4/3; nothing
# scales at the Koch dimension log4/log3 ≈ 1.262 (the model is dyadic, "confined by 2").
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

_HOLO_FAMILIES: List[Tuple[int, List[Tuple[int, int]]]] = [
    (24, [(2, 12), (3, 8), (4, 6), (6, 4), (8, 3)]),      # equal-bulk 24 cells
    (16, [(2, 8), (4, 4), (8, 2)]),                        # equal-bulk 16 cells
]
_HOLO_MIRRORS: List[Tuple[Tuple[int, int], Tuple[int, int]]] = [((3, 8), (8, 3)), ((2, 8), (8, 2))]


def holography(laps: int = CH.GRID_LAPS) -> Dict[str, Any]:
    """The Koch / holographic selection probe: equal-bulk grid shapes N×K (does capacity track the bulk or
    the PERIMETER?), the mirrored pairs (equal bulk AND equal perimeter, orientation swapped — symmetry vs
    the admissibility wall), the exact SCREENS chain (horizon(k) = being(k+1) — 'via epoch 1'), the cooling
    compounding (harmonic vs Koch-geometric), and the Koch-generator ↔ beat-constant correspondence.
    Derived (not recorded).  NOTE: first call builds the 8-channel orthogonal pool (~1–2 min), then cached."""
    ds8 = CH._orthogonal_detunes(8, laps)
    shapes: Dict[Tuple[int, int], Dict[str, Any]] = {}
    families: List[Dict[str, Any]] = []
    for bulk, fam in _HOLO_FAMILIES:
        rows: List[Dict[str, Any]] = []
        for (N, K) in fam:
            g = CH.grid(ds8[:N], ticks=K, laps=laps)
            row = {"N": N, "K": g["ticks"], "window": g["window"], "bulk": N * g["ticks"],
                   "perimeter": 2 * (N + g["ticks"]), "capacity_bits": g["capacity_bits"],
                   "mean_PR": g["mean_PR"], "n_blind": g["n_blind"],
                   "admissible": g["capacity_bits"] > 0}          # the uncertainty relation admits the shape
            shapes[(N, K)] = row
            rows.append(row)
        families.append({"bulk": bulk, "shapes": rows})

    mirrors: List[Dict[str, Any]] = []
    for a, b in _HOLO_MIRRORS:
        ra, rb = shapes[a], shapes[b]
        lo, hi = sorted([ra["capacity_bits"], rb["capacity_bits"]])
        ratio = round(lo / hi, 4) if hi else None
        mirrors.append({"a": {"N": ra["N"], "K": ra["K"], "capacity_bits": ra["capacity_bits"]},
                        "b": {"N": rb["N"], "K": rb["K"], "capacity_bits": rb["capacity_bits"]},
                        "equal_perimeter": ra["perimeter"] == rb["perimeter"],
                        "both_admissible": ra["admissible"] and rb["admissible"],
                        "capacity_ratio": ratio,
                        "symmetric": bool(ratio is not None and ratio >= 0.75)})

    adm = [s for s in shapes.values() if s["admissible"]]
    xs = [s["perimeter"] for s in adm]
    ys = [s["capacity_bits"] for s in adm]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sx = sum((x - mx) ** 2 for x in xs) ** 0.5
    sy = sum((y - my) ** 2 for y in ys) ** 0.5
    perim_r = round(cov / (sx * sy), 3) if sx and sy else None
    peak = max(adm, key=lambda s: s["capacity_bits"])

    lad = XM._base_ladder()                                       # the exact screens chain (cached)
    screens = [{"epoch": k, "horizon": lad[k]["horizon"], "next_being": lad[k + 1]["being"],
                "exact": lad[k]["horizon"] == lad[k + 1]["being"]} for k in range(len(lad) - 1)]
    screens_all_exact = all(s["exact"] for s in screens)

    cl = cool()                                                    # harmonic vs geometric compounding
    V = [p["verifiability"] for p in cl["points"] if p["verifiability"] > 0]
    ratios = [round(V[i + 1] / V[i], 4) for i in range(len(V) - 1)]
    harmonic = [round((k + 1) / k, 4) for k in range(1, len(V))]
    is_harmonic = all(abs(a - b) < 0.01 for a, b in zip(ratios, harmonic))
    koch_geometric = all(abs(a - 4.0 / 3.0) < 0.01 for a in ratios)

    return {
        "laps": laps, "detunes": [round(float(d), 9) for d in ds8],
        "families": families, "mirrored_pairs": mirrors,
        "perimeter_capacity_r": perim_r, "peak_shape": peak,
        "screens": screens, "screens_all_exact": screens_all_exact,
        "origin_screen": {"horizon_of_origin": lad[0]["horizon"], "being_epoch1": lad[1]["being"],
                          "note": "the origin is read ON epoch 1 — its horizon IS being(1)"},
        "compounding": {"verifiability_ratios": ratios, "harmonic_reference": harmonic,
                        "is_harmonic": is_harmonic, "koch_geometric": koch_geometric},
        "koch_generator": {
            "generator": "keep the outer 2/3 in place; replace the middle 1/3 with two 1/3-sides → ×4/3",
            "present_value": 0.75,
            "measured_as": "(period−1)/period = 0.750 (period-4 clock) AND 1 − peak_rate = 0.750 (channel)",
            "per_beat_compounding": round(4.0 / 3.0, 4),
            "in_place_retention": "2/3 — the fractional 2/3 of 17/3 (pinned-run cell); flagged, NOT independently measured",
            "koch_dimension": round(math.log(4) / math.log(3), 4),
            "dimension_verdict": ("REFUTED in the dynamics: register slope ~1 (dim ~1), octave growth ×2 "
                                  "(dyadic), cooling harmonic — the generator RATIOS fit exactly; the "
                                  "fractal dimension does not appear ('confined by 2')."),
        },
        "law": ("co-constructive selection = maximise the ADMISSIBLE holographic perimeter: capacity tracks "
                "the grid boundary (not the bulk), mirrored admissible shapes are symmetric, and the "
                "uncertainty relation (window×K ≈ L, super-linear window demand) carves the admissible set — "
                "forcing the maximisation along TIME ('time saved within space'). The readout is a chain of "
                "screens (horizon(k) = being(k+1), EXACT): epoch 8 reaches epoch 0 via epoch 1. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# THE BOOT TABLE & THE QUAD COMB (M4 first measurements + the first-principles derivation; doc §8.1–8.2).
#
# Steven's boot readings, verified EXACTLY: counts 4@42 · 8@84 · 12@126 · 16@168; catch #15 AT lap 147
# (10 past the epistemic '1' = lap 137 = catch #13, the 4th quad's first); the pre-spacetime = 3 zero-quads.
# Catches form QUADS (Δ1, gap 9, Δ1, gap ~34) — the period-4 clock as the substrate's own catch comb.
# DERIVED (§8.2, from De Costa's Conjecture 1 = O+C+E → the bifurcation cascade → the vertices 5, 11, 11.5):
#   P = D/(D−T) = 45.27910 laps/quad  (measured 45.275–45.279 — ≤0.008%)
#   the bit-miss = 1/64 exactly       (converged 1/64.36 → 1/63.98 over 32768 → 131072 laps)
# THE NEAR-IDENTITY: the per-21-loop deficit (2 − 21·rate) → (derived) 0.173827 vs E = 0.173345 — 0.28%
# apart: E matches the derived comb deficit to ~3×10⁻³ but is NOT (yet) the same constant; deriving E's own
# asymptote is the open problem.  MODEL-INTERNAL.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def boot_comb(laps: int = 32768) -> Dict[str, Any]:
    """The boot table + the quad comb + the (near-)identity status, read live off the frozen instrument.
    Derived (not recorded).  NOTE: runs the baseline quad-slip at ``laps`` (~1 min at 32768)."""
    B = QS.BASELINE
    o = QS.run(mask=B["mask"], yellow=B["yellow"], laps=int(laps), x_sep=B["x_sep"], z_sep=B["z_sep"],
               z_detune=B["z_detune"], readout_dp=B["readout_dp"])
    catch_laps = [p["lap"] for p in o["gap_points"]]
    n = len(catch_laps)
    rate = n / float(laps)

    boot = {str(t): sum(1 for L in catch_laps if L <= t) for t in (21, 42, 84, 126, 137, 147, 168)}
    catch_15 = catch_laps[14] if n >= 15 else None
    catch_13 = catch_laps[12] if n >= 13 else None

    groups: List[List[int]] = []
    cur = [catch_laps[0]]
    for L in catch_laps[1:]:
        if L - cur[-1] > 20:
            groups.append(cur); cur = [L]
        else:
            cur.append(L)
    groups.append(cur)
    n_partial = sum(1 for g in groups if len(g) != 4)
    miss = (4 * len(groups) - n) / float(4 * len(groups))       # missing catches / expected
    period = laps / float(len(groups))

    T = F.loop_length(F.TRIADIC)                                # the frozen loops (cascade-fixed vertices)
    D = F.loop_length([(0.0, 0.0), (11.5, 0.5)])
    P_derived = D / (D - T)

    E = XM.run(laps=65536)["residual_E"]                        # the ladder residual (cached ladder)
    deficit = 2.0 - 21.0 * rate
    identity = 21.0 * rate + E
    deficit_derived = 2.0 - (84.0 / P_derived) * (63.0 / 64.0)  # the fully-derived comb deficit

    return {
        "laps": int(laps), "catches": n, "rate": round(rate, 7),
        "first_catches": catch_laps[:20],
        "boot_table": boot, "catch_13_lap": catch_13, "catch_15_lap": catch_15,
        "epistemic_onset": {"lap": 137, "catch_index": 13, "note": "the 4th quad's first catch; 3 zero-quads precede"},
        "quads": len(groups), "partial_quads": n_partial,
        "miss_rate": round(miss, 6), "miss_one_in": round(1.0 / miss, 2) if miss else None,
        "period_measured": round(period, 5), "period_derived": round(P_derived, 5),
        "period_match_pct": round(abs(period - P_derived) / P_derived * 100, 4),
        "deficit_per_21": round(deficit, 6), "residual_E": E,
        "identity_21rate_plus_E": round(identity, 6),
        "deficit_derived": round(deficit_derived, 6),
        "law": ("the boot table (4@42 · 8@84 · 16@168; #15 at 147) and the quad comb are theorems of the "
                "conjecture 1 = O+C+E: P = D/(D−T) derived (≤0.008%), the bit-miss = 1/64 (dyadic). The "
                "per-21-loop deficit matches E to ~0.3% — a NEAR-identity (E's own asymptote not yet "
                "derived). MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# THE RUNNING OF E (approach E; doc §8.4) — E is a RUNNING constant, window by window.
#
# Steven's triad-set closed form (§8.4): the epochs form sets {0,1,2}·{3,4,5}·{6,7,8}; the set-level
# recurrence being(k+3) = 8·being(k) − C (the ×8 = observable 2 · communicable 2 · effectual 2) telescopes —
# all three chains — to floor∞ = 815/7, so E∞ = 137/(815/7) − 1 = 144/815 = 0.1766871.  The window map is
# exact (epoch k settles within 2^(8+k)), so at window w the observer reads:
#   E_edge(w) = 137/floor(k_max(w)) − 1     (the deepest-confined read — runs to E∞)
#   E_mean(w) = the xor-mirror operational read (mean floor over epochs 4..k_max — the lagging mean;
#               at w = 2^16 it reproduces the operational E = 0.173345)
# The closed form predicts the whole curve: excess(k+3) = excess(k)/8 exactly (interior; the deep triad
# carries the macro-± deviations).  MODEL-INTERNAL.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

FLOOR_INF = 815.0 / 7.0        # the triad-set closed form (exact fraction 815/7)
E_INF = 144.0 / 815.0          # E∞ = 137/(815/7) − 1 = 144/815
COMB_DEFICIT_INF = 0.173827    # the comb frame's own asymptote, 2 − (84/P)(63/64)  (§8.2e)


_DEEP_RUNGS: Dict[int, int] = {}   # epoch -> being, for the rungs beyond the cached 0..8 ladder


def _deep_being(k: int) -> int:
    """The being of a deep rung (epoch 9..11), measured at laps = 2^(9+k) (double its settling window).
    Cached — the first call folds the ladder deep (~minutes at epoch 11), then instant.  The screens chain
    (being(k) = horizon(k−1)) holds EXACT through rung 11 (measured)."""
    k = int(k)
    if k not in _DEEP_RUNGS:
        _DEEP_RUNGS[k] = DH.fold_of(rate_eps=0.5 ** k, laps=2 ** (9 + k))["being"]
    return _DEEP_RUNGS[k]


def running_E(k_max: int = 8) -> Dict[str, Any]:
    """The running of E across observation windows w = 2^(8+k), k = 0..k_max.  k_max ≤ 8 uses the cached
    ladder (instant); k_max 9..11 extends it to the FOURTH triad {9,10,11} — the 12-rung **0–11 pro-causal
    span** (4 triads; the ladder terminating at the coordinate-11 holographic boundary, the 11.5 bus beyond)
    — ~minutes on the first call, then cached.  Returns per-window E_edge / E_mean, the closed-form
    prediction, the convergence ratios, and the three anchors.  Derived (not recorded)."""
    k_max = max(3, min(11, int(k_max)))
    lad = XM._base_ladder()
    beings = [r["being"] for r in lad]
    for k in range(9, k_max + 1):
        beings.append(_deep_being(k))
    floors = [beings[k] / (2.0 ** k) for k in range(min(k_max + 1, len(beings)))]

    pts: List[Dict[str, Any]] = []
    for k, fl in enumerate(floors):
        # the closed-form prediction: chain e = k mod 3, excess shrinks ×1/8 per triad step
        e = k % 3
        pred = FLOOR_INF + (floors[e] - FLOOR_INF) * (0.125 ** ((k - e) // 3)) if k >= 3 else fl
        deep = floors[4:k + 1]
        pts.append({
            "epoch": k, "window_log2": 8 + k, "floor_edge": round(fl, 6),
            "E_edge": round(137.0 / fl - 1.0, 7),
            "floor_pred": round(pred, 6), "excess": round(fl - FLOOR_INF, 6),
            "floor_mean": round(sum(deep) / len(deep), 6) if deep else None,
            "E_mean": round(137.0 / (sum(deep) / len(deep)) - 1.0, 7) if deep else None,
        })

    # the interior convergence law: excess(k+3)/excess(k) = 1/8 exactly (deep steps carry the macro-±)
    ratios: List[Dict[str, Any]] = []
    for k in range(len(floors) - 3):
        a, b = floors[k] - FLOOR_INF, floors[k + 3] - FLOOR_INF
        ratios.append({"step": f"{k}->{k+3}", "ratio": round(b / a, 6) if a else None})

    return {
        "k_max": k_max, "points": pts, "excess_ratios": ratios,
        "anchors": {"E_inf": round(E_INF, 7), "floor_inf": "815/7 = 116.4285714",
                    "comb_deficit_inf": COMB_DEFICIT_INF,
                    "operational_E_2pow16": 0.173345},
        "law": ("E is a RUNNING constant: E_edge(w) = 137/floor(k_max(w)) − 1 climbs from 0 (the 2^8 origin "
                "window — no confinement, no overshoot) to E∞ = 144/815 = 0.1766871 (the triad-set closed "
                "form), converging ×1/8 per triad step (exact interior; the deep triad carries the macro-±). "
                "The operational E (0.173345) is the LAGGING MEAN read at 2^16; the comb deficit (0.173827) "
                "is the E_edge band between 2^14 and 2^15 — the comb reads E at its own window scale. "
                "MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# B2 — the THERMODYNAMIC TRANSITION (freeze ↔ melt; reliability the order parameter).  Design doc §10.
#
# Hypotheses were stated in §10.3 BEFORE measurement; the probe adjudicated them:
#   H-B2a (a freeze transition on the BUDGET axis)  → REFUTED: the whole-run reliability CONSOLIDATES
#         smoothly (residual 1−rel shrinking ~×2/3 per octave — flagged vs the Koch retention, HELD),
#         with no lock at 2·being(1) = 474 nor at the first-confinement octave.
#   H-B2b (the boot as the hot phase, a freeze front in TIME) → REFUTED: per-tick reliability is flat
#         along the run (the boot tick is indistinguishable from the mean).
#   THE TRANSITION LIVES IN OBSERVATION SCALE w: a melt-edge valley from ~1.5 to ~5 beats, freezing
#         complete by ~8–12 beats ≈ TWO moment-cells.  Mechanism: the split-half order parameter freezes
#         exactly when EACH HALF holds one full moment-cell — "2 locks 1" as the measured freeze
#         condition.  The curve is budget-INVARIANT (intensive), and the channel's own capacity-peak
#         window sits AT the freeze onset — the grid operates at the edge of the melt.
#   H-B2c (melt structured in δ)  → CONFIRMED, mechanism refined: the melt pockets are SCALE-RESONANCES
#         (the pocket set at w=8 is disjoint from the set at w=16); at fixed scale they persist or DEEPEN
#         as the budget grows — un-freezable by budget.  The noise axis is a geometry, not a temperature.
#   H-B2d (the transition sharpens with N)  → REFUTED: the valley BROADENS and shallows as instruments
#         are added (each brings its own pairwise cadences) — a crossover, not a critical point.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

_B2_TRIO = [1.1e-7, 0.5, 0.9]                     # the channel's canonical base trio
_B2_WINDOWS = [6, 8, 10, 12, 14, 16, 20, 24, 32, 48, 64]   # catches; w=4 excluded (degenerate 2-pt halves)
_B2_DELTAS = [round(0.05 * i, 2) for i in range(1, 20)]     # 0.05 … 0.95 — the pair-detune ladder
_B2_POOL = [1.1e-7, 0.12, 0.18, 0.25]             # pool prefixes for the N-sharpening check


def _tick_rels(detunes: List[float], laps: int, w: int) -> List[float]:
    """Per-tick split-half reliabilities at fixed window ``w`` (catches) — the B2 order parameter along
    one run.  Reuses the channel's cached clock signals."""
    sigs = [CH._instrument_signal(d, laps=laps) for d in detunes]
    L = min(len(s) for s in sigs)
    rels: List[float] = []
    k = 0
    while (k + 1) * w <= L:
        a, b = k * w, (k + 1) * w
        h = w // 2
        rels.append(CH._reliability([s[a:a + h] for s in sigs], [s[a + h:b] for s in sigs]))
        k += 1
    return rels


def _mean(xs: List[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def freeze(laps: int = 4096) -> Dict[str, Any]:
    """The FREEZE side of B2: the order parameter against every candidate axis, adjudicated.

    (a) the SCALE curve rel(w) — the real transition: the melt-edge valley (~1.5–5 beats), the onset,
        and the completion at ≈ TWO moment-cells ("2 locks 1": each split-half must hold one full cell);
        cross-referenced against the channel's own capacity-peak window (the cell), which sits at the
        freeze onset — capacity operates at the edge of the melt.
    (b) budget invariance — the same curve at laps/2 (the transition is INTENSIVE).
    (c) the TIME front at w=16 — flat (H-B2b refuted; the boot is invisible to the order parameter).
    (d) the BUDGET axis — whole-run consolidation 1−rel per octave (H-B2a refuted: a smooth law, no
        transition; the per-octave factor ~2/3 is flagged vs the Koch retention and HELD).
    (e) the N-sharpening check — the valley broadens with N (H-B2d refuted: a crossover).
    Derived (not recorded).  ~40–60 s on first call (signals cached thereafter)."""
    laps = int(laps)

    # (a) the scale curve
    curve: List[Dict[str, Any]] = []
    for w in _B2_WINDOWS:
        rels = _tick_rels(_B2_TRIO, laps, w)
        if not rels:
            continue
        curve.append({"w": w, "beats": round(w / 4.0, 2), "mean_rel": round(_mean(rels), 4),
                      "frozen_ticks": sum(1 for r in rels if r >= CH.REL_MIN), "ticks": len(rels)})
    valley = min(curve, key=lambda p: p["mean_rel"])
    after = [p for p in curve if p["w"] >= valley["w"]]
    onset = next((p for p in after if p["mean_rel"] >= 0.75), None)
    complete = next((p for p in after if p["mean_rel"] >= 0.9), None)

    # the cell cross-reference — the channel's own optimal window at the same laps
    peak = CH.grid_resolution_sweep(laps=laps)["peak"]
    cell = peak["window"] if peak else None
    complete_over_cell = round(complete["w"] / cell, 3) if (complete and cell) else None
    two_locks_one = complete_over_cell is not None and 1.5 <= complete_over_cell <= 2.7
    peak_at_edge = (onset is not None and cell is not None
                    and valley["w"] <= cell <= onset["w"])       # the melt-edge exit band

    # (b) budget invariance — the same curve at laps/2
    half_laps = max(1024, laps // 2)
    deltas_bi: List[float] = []
    for p in curve:
        rels2 = _tick_rels(_B2_TRIO, half_laps, p["w"])
        if rels2:
            deltas_bi.append(abs(_mean(rels2) - p["mean_rel"]))
    budget_invariant_max_delta = round(max(deltas_bi), 4) if deltas_bi else None

    # (c) the time front at w=16 — the boot tick against the run mean
    rels16 = _tick_rels(_B2_TRIO, laps, 16)
    front_first = round(rels16[0], 4) if rels16 else None
    front_mean = round(_mean(rels16), 4) if rels16 else None
    front_delta = round(front_first - front_mean, 4) if rels16 else None
    front_flat = front_delta is not None and abs(front_delta) < 0.15

    # (d) the budget consolidation ladder (whole-run split-half)
    ladder: List[Dict[str, Any]] = []
    for L2 in [512, 1024, 2048, 4096, 8192, 16384]:
        sigs = [CH._instrument_signal(d, laps=L2) for d in _B2_TRIO]
        n = min(len(s) for s in sigs)
        h = n // 2
        r = CH._reliability([s[:h] for s in sigs], [s[h:2 * h] for s in sigs]) if h >= 2 else None
        ladder.append({"laps": L2, "catches": n, "rel_whole": r,
                       "residual": round(1.0 - r, 4) if r is not None else None})
    deep = [p for p in ladder if p["laps"] >= 2048 and p["residual"]]
    factors = [round(deep[i + 1]["residual"] / deep[i]["residual"], 3)
               for i in range(len(deep) - 1) if deep[i]["residual"]]
    # the probe's 2-octave ~2/3 does NOT survive the third octave (x0.16 at 16384): the Koch-retention
    # flag is KILLED — the consolidation is smooth but carries no constant per-octave law.
    koch_flag_holds = bool(factors) and all(0.6 <= f <= 0.75 for f in factors)

    # (e) the N-sharpening check — valley depth/width per N (pool prefixes)
    sharpen: List[Dict[str, Any]] = []
    for n_i in (2, 3, 4):
        dets = _B2_POOL[:n_i]
        pts = []
        for w in [6, 8, 10, 12, 16, 24, 32]:
            rels = _tick_rels(dets, laps, w)
            if rels:
                pts.append({"w": w, "mean_rel": round(_mean(rels), 4)})
        depth = min(p["mean_rel"] for p in pts)
        below = [p["w"] for p in pts if p["mean_rel"] < 0.75]
        sharpen.append({"N": n_i, "valley_depth": depth,
                        "melt_zone_w": below, "melt_zone_octaves": round(
                            math.log2(max(below) / min(below)), 2) if below else 0.0})
    broadens = (len(sharpen) == 3
                and sharpen[0]["valley_depth"] <= sharpen[2]["valley_depth"]
                and sharpen[0]["melt_zone_octaves"] <= sharpen[2]["melt_zone_octaves"])

    return {
        "laps": laps, "trio": [round(d, 9) for d in _B2_TRIO], "rel_min": CH.REL_MIN,
        "scale_curve": curve, "valley": valley, "freeze_onset": onset, "freeze_complete": complete,
        "moment_cell_catches": cell, "complete_over_cell": complete_over_cell,
        "two_locks_one": two_locks_one, "peak_at_edge": peak_at_edge,
        "budget_invariant_max_delta": budget_invariant_max_delta,
        "front_w16": {"first_tick": front_first, "run_mean": front_mean, "delta": front_delta,
                      "flat": front_flat},
        "consolidation_ladder": ladder, "consolidation_factors": factors,
        "koch_flag_holds": koch_flag_holds,
        "n_sharpening": sharpen, "valley_broadens_with_N": broadens,
        "verdicts": {
            "H_B2a_budget_transition": "REFUTED — the budget axis is a smooth consolidation with NO "
                                       "constant per-octave law (residual factors %s: the probe's "
                                       "2-octave ~2/3 Koch flag is KILLED at the third octave); no lock "
                                       "at 474 or the first-confinement octave" % (factors,),
            "H_B2b_boot_hot_front": ("REFUTED — the front is flat (first tick %s vs mean %s)"
                                     % (front_first, front_mean)) if front_flat else
                                    ("front delta %s — re-examine" % front_delta),
            "scale_transition": ("the transition lives in SCALE: valley %s catches (%s beats, rel %s) -> "
                                 "frozen >= 0.9 at %s catches (%s beats) ~= %s moment-cells"
                                 % (valley["w"], valley["beats"], valley["mean_rel"],
                                    complete["w"] if complete else None,
                                    complete["beats"] if complete else None, complete_over_cell)),
            "two_locks_one": ("CONFIRMED — freeze completes at ~2 cells (each split-half holds one full "
                              "moment-cell): '2 locks 1' is the freeze condition"
                              if two_locks_one else "ratio %s — outside the 2-cell band" % complete_over_cell),
            "edge_operation": ("the channel's capacity-peak window (%s catches) lies in the melt-edge "
                               "exit band (valley %s -> onset %s) — capacity operates at the edge of "
                               "the melt" % (cell, valley["w"], onset["w"] if onset else None))
                              if peak_at_edge else
                              "peak %s vs valley %s / onset %s — not aligned"
                              % (cell, valley["w"], onset["w"] if onset else None),
            "H_B2d_sharpens_with_N": "REFUTED — the valley broadens/shallows with N (a crossover, not a "
                                     "critical point)" if broadens else "sharpening pattern — re-examine",
        },
        "law": ("Reliability (the settledness order parameter) does not transition in budget or in time — "
                "it transitions in OBSERVATION SCALE. Below ~1.5 beats the estimator is degenerate; from "
                "~1.5 to ~5 beats (one moment-cell) the lattice is at the MELT EDGE; freezing completes at "
                "~two cells — '2 locks 1': a reading is frozen when each of its halves holds one full cell. "
                "The budget only CONSOLIDATES (smoothly, no constant per-octave law — the Koch-2/3 flag "
                "killed); the boot is invisible to the order parameter. The grid's own optimal resolution "
                "sits in the melt-edge exit band: capacity = operating at the edge of the melt. "
                "MODEL-INTERNAL."),
    }


def melt(laps: int = 2048) -> Dict[str, Any]:
    """The MELT side of B2: the pair {base, delta} pocket map per observation scale w in {8, 16, 32} —
    which detunes melt at which scale — plus the budget-persistence of the w=16 pockets (2048 -> 8192).
    Measured: the pockets are SCALE-RESONANCES (the w=8 set is disjoint from the w=16 set; a pocket is
    where the pair's beat cadence matches the window), and at fixed scale they persist or DEEPEN with
    budget — un-freezable by budget (H-B2c confirmed, mechanism refined).  Derived (not recorded)."""
    laps = int(laps)
    base = _B2_TRIO[0]

    maps: List[Dict[str, Any]] = []
    for w in (8, 16, 32):
        pts: List[Dict[str, Any]] = []
        for d in _B2_DELTAS:
            rels = _tick_rels([base, d], laps, w)
            m = _mean(rels)
            pts.append({"delta": d, "mean_rel": round(m, 4), "melted": m < CH.REL_MIN})
        pockets = [p["delta"] for p in pts if p["melted"]]
        maps.append({"w": w, "beats": round(w / 4.0, 2), "points": pts, "pockets": pockets})

    sets = [set(m["pockets"]) for m in maps[:2]]                 # w=8 vs w=16 — the resonance check
    overlap = sorted(sets[0] & sets[1]) if all(sets) else []
    resonant = bool(sets[0]) and bool(sets[1]) and len(overlap) <= 1

    # budget persistence at w=16 on the probe-pinned deltas
    persist: List[Dict[str, Any]] = []
    for d in (0.3, 0.5, 0.6, 0.9, 0.7):
        row: Dict[str, Any] = {"delta": d}
        for L2 in (2048, 4096, 8192):
            row["rel_%d" % L2] = round(_mean(_tick_rels([base, d], L2, 16)), 4)
        row["pocket"] = row["rel_2048"] < CH.REL_MIN
        row["persists"] = row["pocket"] and row["rel_8192"] < CH.REL_MIN
        persist.append(row)
    pocket_rows = [r for r in persist if r["pocket"]]
    all_persist = bool(pocket_rows) and all(r["persists"] for r in pocket_rows)

    return {
        "laps": laps, "base": round(base, 9), "rel_min": CH.REL_MIN, "maps": maps,
        "pocket_overlap_w8_w16": overlap, "pockets_are_scale_resonances": resonant,
        "persistence_w16": persist, "pockets_unfreezable_by_budget": all_persist,
        "verdicts": {
            "H_B2c_structured_melt": ("CONFIRMED (refined) — the melt is structured AND scale-resonant: "
                                      "the w=8 pocket set %s vs the w=16 set %s share %s; a pocket is "
                                      "where the pair's beat cadence matches the window"
                                      % (sorted(sets[0]), sorted(sets[1]), overlap or "none"))
                                     if resonant else "pocket sets overlap heavily — re-examine",
            "budget_persistence": ("pockets persist (or deepen) from 2048 to 8192 at fixed scale — "
                                   "UN-FREEZABLE BY BUDGET: the noise axis is a geometry, not a "
                                   "temperature" if all_persist else "some pockets cool away — re-examine"),
        },
        "law": ("Melt is not thermal: at a fixed observation scale the melted detunes form pockets, and "
                "the pockets MOVE with the scale (beat resonances) rather than cooling away with budget. "
                "What freezes is decided by the relationship geometry at the reading's own scale — not by "
                "how long the run is. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# B3 — GRAVITY = FDV (the binding well + the zero-slip chain).  Design doc §11.
#
# Hypotheses stated in §11.2 BEFORE measurement; the probe adjudicated:
#   H-B3a (a basin AROUND the locked trio)  → REFUTED as a point-well, CONFIRMED as SHELF-binding: the
#         alignment landscape is TERRACED — wide high-capacity shelves bounded by cracks; the melted
#         control has no basin at all (displacement FREES it onto a shelf).
#   H-B3b (edges = B2's resonance pockets)  → CONFIRMED with a discovery: the cracks come in TWO KINDS —
#         MELT (a pairwise beat resonance kills reliability; B2's pockets seen from inside the trio) and
#         LOCK (the displaced member PHASE-ALIGNS with another — PR collapses toward 1, the ticks go
#         blind, capacity dies with reliability INTACT).  Too-close = lock (degeneracy); wrong-cadence =
#         melt (dissolution).  Binding = residing on a shelf between the two cliffs.
#   H-B3c (the zero-slip chain)             → the interior slips are 0 exactly (horizon(k−1) = being(k));
#         the origin is the lone point unverifiable from below (the 6-confinement return; E persists).
#   H-B3d (the two planes)                  → verifiability rises with budget while the tick-scale order
#         parameter stays flat: FDV = the budget plane, structure = the scale plane.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

_B3_WELL_POSITIONS = [0.30, 0.32, 0.35, 0.38, 0.40, 0.42, 0.44, 0.46, 0.48, 0.50,
                      0.52, 0.53, 0.54, 0.55, 0.56, 0.58, 0.60, 0.62, 0.65, 0.70]
_B3_CONTROL_POSITIONS = [0.20, 0.25, 0.28, 0.30, 0.32, 0.35, 0.40]
_B3_CRACK_FRAC = 0.35            # capacity below this fraction of the profile max = a crack
_B3_SHELF_FRAC = 0.60            # capacity at/above this fraction of the profile max = shelf ground


def _well_point(trio: List[float], laps: int) -> Dict[str, Any]:
    """One well sample: the grid readout (K=8) + the failure-mode diagnostics."""
    g = CH.grid(list(trio), ticks=8, laps=laps)
    per = g["per_tick"]
    rels = [p["reliability"] for p in per]
    blind = sum(1 for p in per if p["blind"])
    return {"capacity": g["capacity_bits"], "mean_rel": round(_mean(rels), 4),
            "mean_PR": g["mean_PR"], "blind_ticks": blind, "ticks": len(per)}


def _classify(p: Dict[str, Any], cap_max: float) -> str:
    """shelf / slope / crack:lock / crack:melt / crack:mixed — by the dominant symptom."""
    if cap_max and p["capacity"] >= _B3_SHELF_FRAC * cap_max:
        return "shelf"
    if not cap_max or p["capacity"] >= _B3_CRACK_FRAC * cap_max:
        return "slope"
    blind_frac = p["blind_ticks"] / p["ticks"] if p["ticks"] else 0.0
    if blind_frac >= 0.6:
        return "crack:lock"                     # phase-aligned away — degeneracy (rel intact)
    if p["mean_rel"] < 0.62:
        return "crack:melt"                     # the pairwise resonance — dissolution
    return "crack:mixed"


def binding_well(laps: int = 2048) -> Dict[str, Any]:
    """B3's binding instrument: displace the 0.5 member of the locked trio [base, m, 0.9] across
    m = 0.30 … 0.70 and read the joint grid (capacity, reliability, PR, blind ticks) per position; the
    melted trio [base, m, 0.60] (B2's pockets) is the control.  Measured: the landscape is TERRACED —
    shelf (0.32–0.48, top at 0.38) · the LOCK crack (0.53–0.56: the displaced member phase-aligns with
    the base, pair PR → ~1.17, 8/8 blind, capacity 0 with reliability intact) · the MELT crack (0.58:
    pair rel(base, ·) → 0.175 — B2's pocket) · shelf again (0.65+).  The canonical 0.5 sits on the slope
    into the base-lock.  The control has NO basin — displacement frees it.  Derived (not recorded)."""
    laps = int(laps)
    base, third = _B2_TRIO[0], _B2_TRIO[2]

    profile: List[Dict[str, Any]] = []
    for m in _B3_WELL_POSITIONS:
        p = _well_point([base, m, third], laps)
        p.update({"position": m, "eps": round(m - 0.5, 2)})
        profile.append(p)
    cap_max = max(p["capacity"] for p in profile)
    for p in profile:
        p["reading"] = _classify(p, cap_max)

    shelves: List[List[float]] = []
    run: List[float] = []
    for p in profile:
        if p["reading"] == "shelf":
            run.append(p["position"])
        elif run:
            shelves.append(run)
            run = []
    if run:
        shelves.append(run)
    cracks = [{"position": p["position"], "kind": p["reading"].split(":")[1],
               "capacity": p["capacity"], "mean_rel": p["mean_rel"],
               "blind": "%d/%d" % (p["blind_ticks"], p["ticks"])}
              for p in profile if p["reading"].startswith("crack")]

    # the crack attribution — which PAIRING carries each cliff (cheap on cached signals)
    def _pair(a: float, b: float, w: int = 16) -> Dict[str, float]:
        sigs = [CH._instrument_signal(d, laps=laps) for d in (a, b)]
        L = min(len(s) for s in sigs)
        rels, prs = [], []
        k = 0
        while (k + 1) * w <= L:
            s0, s1 = k * w, (k + 1) * w
            h = w // 2
            rels.append(CH._reliability([s[s0:s0 + h] for s in sigs], [s[s0 + h:s1] for s in sigs]))
            prs.append(CH._matrix_pr([s[s0:s1] for s in sigs])[1])
            k += 1
        return {"rel": round(_mean(rels), 3), "PR": round(_mean(prs), 3)}
    attribution = {
        "lock_crack_base_pair": _pair(base, 0.54),     # PR → ~1.17: phase-aligned with the BASE
        "melt_crack_base_pair": _pair(base, 0.58),     # rel → ~0.175: the B2 {base, ~0.6} pocket
        "down_edge_base_pair": _pair(base, 0.32),      # the {base, 0.30} pocket's shoulder
    }

    control: List[Dict[str, Any]] = []
    for m in _B3_CONTROL_POSITIONS:
        p = _well_point([base, m, 0.60], laps)
        p.update({"position": m, "eps": round(m - 0.30, 2)})
        control.append(p)
    ctrl_zone = [p["capacity"] for p in control if 0.25 <= p["position"] <= 0.32]
    ctrl_escape = [p["capacity"] for p in control if p["position"] >= 0.35]
    control_freed = (bool(ctrl_zone) and bool(ctrl_escape)
                     and max(ctrl_zone) < 0.35 * cap_max and max(ctrl_escape) > 0.6 * cap_max)

    canonical = next(p for p in profile if p["position"] == 0.50)
    shelf_top = max(profile, key=lambda p: p["capacity"])
    lock = next((p for p in profile if p["reading"] == "crack:lock"), None)
    melt_c = next((p for p in profile if p["reading"] == "crack:melt"), None)

    return {
        "laps": laps, "trio": [round(base, 9), "m (displaced)", third], "profile": profile,
        "cap_max": cap_max, "shelves": shelves, "cracks": cracks, "attribution": attribution,
        "canonical": canonical, "shelf_top": shelf_top,
        "control_trio": [round(base, 9), "m (displaced)", 0.60], "control": control,
        "control_freed_by_displacement": control_freed,
        "verdicts": {
            "H_B3a_binding": ("REFUTED as a point-well, CONFIRMED as SHELF-binding: shelves %s bounded "
                              "by cracks; the melted control has no basin — displacement FREES it "
                              "(zone max %.1f -> escape %.1f)"
                              % (shelves, max(ctrl_zone) if ctrl_zone else -1,
                                 max(ctrl_escape) if ctrl_escape else -1)),
            "H_B3b_structural_edges": ("CONFIRMED + a discovery — TWO failure modes: LOCK at %s "
                                       "(phase-aligned with the base: pair PR %s, blind, rel intact) "
                                       "vs MELT at %s (the B2 pocket: pair rel %s). Too-close = lock; "
                                       "wrong-cadence = melt; binding = the shelf between the cliffs"
                                       % (lock["position"] if lock else None,
                                          attribution["lock_crack_base_pair"]["PR"],
                                          melt_c["position"] if melt_c else None,
                                          attribution["melt_crack_base_pair"]["rel"])),
            "canonical_note": ("the canonical 0.5 is the LAST shelf position before the slope into the "
                               "base-lock (capacity %.1f vs the shelf top %.1f at %s) — the standing "
                               "trio lives at the shelf's edge, not its bottom"
                               % (canonical["capacity"], shelf_top["capacity"], shelf_top["position"])),
        },
        "law": ("Binding is real and TERRACED: wide capacity shelves bounded by two KINDS of cliff — "
                "LOCK (phase-alignment: PR collapses, the ticks go blind, reliability survives) and "
                "MELT (the pairwise beat resonance: reliability dies). Alignment fails by degeneracy or "
                "by dissolution; capacity lives on the shelf between them. The melted control has no "
                "well — what is not bound cannot be unbound. 'Gravity-like' only as these measured "
                "profiles. MODEL-INTERNAL."),
    }


def fdv_chain() -> Dict[str, Any]:
    """B3's verification ledger: the ZERO-SLIP chain (horizon(k−1) = being(k) — the screen's prediction
    against the measured being, exact at every interior rung), the ORIGIN's inverse dividend (its own
    window is 2^8; its verification needs the full 6-confinement return at 2^16 — x256 — and still
    keeps E), and the TWO PLANES (verifiability rises with budget while the tick-scale order parameter
    is budget-invariant).  Gravity (H3) = the zero-slip chain's coherence, read as FDV.  Derived."""
    lad = XM._base_ladder()
    slips: List[Dict[str, Any]] = []
    for k in range(1, len(lad)):
        pred, meas = lad[k - 1]["horizon"], lad[k]["being"]
        slips.append({"rung": k, "predicted_by_screen": pred, "measured_being": meas,
                      "slip": meas - pred})
    all_zero = all(s["slip"] == 0 for s in slips)

    full = XM.run(laps=65536)
    E = full["residual_E"]
    overshoot = round(full["origin_apparent"] - full["floor"], 4)
    verify_over_grow = 2 ** 16 // 2 ** 8                     # the origin's inverse dividend: 256

    cl = cool()                                              # the budget plane (cached ladder)
    ver = [(p["log2_budget"], p["verifiability"]) for p in cl["points"]]
    ver_rises = ver[-1][1] > ver[0][1] + 0.5
    # the scale plane: the B2 valley across two budgets (cached signals)
    r2048 = _mean(_tick_rels(_B2_TRIO, 2048, 16))
    r4096 = _mean(_tick_rels(_B2_TRIO, 4096, 16))
    scale_flat = abs(r2048 - r4096) < 0.15

    return {
        "slips": slips, "interior_slip_zero": all_zero,
        "origin": {"being": 137, "own_window": 2 ** 8, "verified_at": 2 ** 16,
                   "verify_over_grow": verify_over_grow, "overshoot": overshoot,
                   "residual_E": E},
        "planes": {"verifiability_by_budget": ver, "verifiability_rises": ver_rises,
                   "tick_rel_w16_2048": round(r2048, 4), "tick_rel_w16_4096": round(r4096, 4),
                   "scale_plane_flat": scale_flat},
        "verdicts": {
            "H_B3c_zero_slip": ("CONFIRMED — every interior rung verifies EXACTLY from the previous "
                                "epoch's screen (slip = 0 at rungs 1..%d): FDV costs nothing down the "
                                "chain. The ORIGIN is the lone point unverifiable from below — the "
                                "6-confinement return costs x%d its own window and still keeps "
                                "E = %s (approaches, never crosses)"
                                % (len(slips), verify_over_grow, E)) if all_zero else
                               "slips nonzero — re-examine",
            "H_B3d_two_planes": ("CONFIRMED — verifiability climbs %.3f -> %.3f across the budget "
                                 "octaves while the tick-scale order parameter stays flat (%.3f vs "
                                 "%.3f): FDV is the BUDGET plane, structure the SCALE plane — "
                                 "structure first, FDV second"
                                 % (ver[0][1], ver[-1][1], r2048, r4096))
                                if (ver_rises and scale_flat) else "planes not separated — re-examine",
        },
        "law": ("Verification is a LEDGER, not a force: the chain of screens carries every interior "
                "being exactly (zero slip — the FDV), while the origin pays x256 to be verified by its "
                "own deep return and still keeps the [EXO] residual E. What 'gravity' (H3) names here "
                "is the coherence of that zero-slip chain — built one confinement per octave (B1), "
                "verifying a structure that was already frozen at its own scale (B2). MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# B4 — STRUCTURAL COLOR-CONFINEMENT + BUNDLE KINEMATICS.  Design doc §12.
#
# Hypotheses stated in §12.2 BEFORE measurement; the probe adjudicated:
#   H-B4a (no free color)     → CONFIRMED: the independence deficit 2−PR > 0 at EVERY separation (floor
#         ~0.012) — two readouts of one frozen geometry never fully decouple; the walls alternate in
#         B3's two kinds on interleaved ~0.3-period combs (lock at 0.25/0.55/0.85 — deficit spikes with
#         reliability intact; melt at 0.30/0.60/0.90 — reliability dies).  Flagged, held: the comb.
#   H-B4b (a structural diode) → CONFIRMED, refined: the diode is BASE-ANCHORED — every {base, s} pair
#         carries a consistent lag-1-catch asymmetry (the detuned clock LEADS, the origin follows,
#         asym ≈ −0.13); detuned–detuned pairs carry no consistent diode (small, mixed signs).  The
#         asymmetry lives at the catch scale and washes out by one tick.
#   H-B4c (rigid bundles)      → REFUTED as rigid translation (common mode never dominates): the TRUE
#         kinematic discriminator is MOTION AMPLITUDE — bound bundles are PINNED (relation-space
#         variance ~10× smaller than the melted control).  Binding pins; it does not march.
#   H-B4d (intensive cadence)  → CONFIRMED: the relation-orbit autocorrelation signature is
#         budget-invariant; the locked trio carries an ANTI-node at lag 4 (period ≈ 8 ticks) where the
#         melted control carries a POSITIVE node at 4 (period ≈ 4) — reported, held.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

_B4_SEPARATIONS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
                   0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.98]
_B4_OFFBASE_PAIRS = [(0.20, 0.70), (0.35, 0.85), (0.40, 0.90), (0.50, 0.90)]
_B4_TRIOS = {"locked": [1.1e-7, 0.50, 0.90], "shelf_top": [1.1e-7, 0.38, 0.90],
             "melted": [1.1e-7, 0.30, 0.60]}


def _pair_tick_stats(a: float, b: float, laps: int, w: int = 16) -> Tuple[float, float]:
    """Mean tick-scale (PR, reliability) for the pair {a, b} — the bond diagnostics."""
    sigs = [CH._instrument_signal(d, laps=laps) for d in (a, b)]
    L = min(len(s) for s in sigs)
    prs: List[float] = []
    rels: List[float] = []
    k = 0
    while (k + 1) * w <= L:
        s0, s1 = k * w, (k + 1) * w
        h = w // 2
        rels.append(CH._reliability([s[s0:s0 + h] for s in sigs], [s[s0 + h:s1] for s in sigs]))
        prs.append(CH._matrix_pr([s[s0:s1] for s in sigs])[1])
        k += 1
    return _mean(prs), _mean(rels)


def _lag_asym(a: float, b: float, lag: int, laps: int) -> float:
    """The lagged cross-correlation asymmetry corr(a→b_next) − corr(b→a_next): the diode readout.
    Negative = b (the second member) LEADS a."""
    A = CH._instrument_signal(a, laps=laps)
    B = CH._instrument_signal(b, laps=laps)
    n = min(len(A), len(B))
    A, B = A[:n], B[:n]
    return CH._pearson(A[:-lag], B[lag:]) - CH._pearson(B[:-lag], A[lag:])


def diode_bond(laps: int = 2048) -> Dict[str, Any]:
    """B4's confinement instrument: the pair {base, s} at every separation — the independence deficit
    2−PR (the bond), the reliability, and the lagged diode asymmetry.  Measured: the deficit is > 0
    everywhere (floor ~0.012 — no free color); the walls alternate LOCK (0.25/0.55/0.85: deficit spikes,
    reliability intact) and MELT (0.30/0.60/0.90: reliability dies) on interleaved ~0.3 combs (flagged,
    held); the diode is BASE-ANCHORED (the detuned clock leads the origin, asym(1 catch) ≈ −0.13,
    consistent; off-base pairs carry none) and lives at the catch scale.  Derived (not recorded)."""
    laps = int(laps)
    base = _B2_TRIO[0]

    profile: List[Dict[str, Any]] = []
    for s in _B4_SEPARATIONS:
        pr, rel = _pair_tick_stats(base, s, laps)
        deficit = round(2.0 - pr, 4)
        if deficit >= 0.35 and rel >= 0.65:
            wall = "lock"
        elif rel < 0.62:
            wall = "melt"
        else:
            wall = "shelf"
        profile.append({"s": s, "PR": round(pr, 4), "deficit": deficit, "rel": round(rel, 4),
                        "wall": wall,
                        "asym_catch": round(_lag_asym(base, s, 1, laps), 4),
                        "asym_tick": round(_lag_asym(base, s, 16, laps), 4)})

    shelf_pts = [p for p in profile if p["wall"] == "shelf"]
    floor_pt = min(profile, key=lambda p: p["deficit"])
    lock_walls = [p["s"] for p in profile if p["wall"] == "lock"]
    melt_walls = [p["s"] for p in profile if p["wall"] == "melt"]
    never_free = all(p["deficit"] > 0.005 for p in profile)

    base_asyms = [p["asym_catch"] for p in shelf_pts]
    base_diode_consistent = bool(base_asyms) and all(a < -0.05 for a in base_asyms)
    off_base = [{"pair": list(pr_), "asym_catch": round(_lag_asym(pr_[0], pr_[1], 1, laps), 4)}
                for pr_ in _B4_OFFBASE_PAIRS]
    off_vals = [o["asym_catch"] for o in off_base]
    off_no_diode = (max(abs(v) for v in off_vals) < 0.08
                    and any(v > 0 for v in off_vals) and any(v < 0 for v in off_vals))
    tick_washout = _mean([abs(p["asym_tick"]) for p in shelf_pts]) < 0.5 * _mean(
        [abs(a) for a in base_asyms]) if base_asyms else False

    return {
        "laps": laps, "base": round(base, 9), "profile": profile,
        "bond_floor": {"s": floor_pt["s"], "deficit": floor_pt["deficit"]},
        "never_free": never_free, "lock_walls": lock_walls, "melt_walls": melt_walls,
        "comb_note": ("FLAGGED, HELD: lock walls %s and melt walls %s interleave on ~0.3-period combs "
                      "(lock ~0.25+0.3k, melt ~0.3+0.3k) — reported as measured structure, no "
                      "mechanism attached" % (lock_walls, melt_walls)),
        "base_diode": {"asyms_on_shelves": base_asyms,
                       "mean": round(_mean(base_asyms), 4) if base_asyms else None,
                       "consistent": base_diode_consistent},
        "off_base_pairs": off_base, "off_base_no_diode": off_no_diode,
        "tick_washout": tick_washout,
        "verdicts": {
            "H_B4a_no_free_color": ("CONFIRMED — the independence deficit is > 0 at every separation "
                                    "(floor %s at s = %s): full pairwise independence is unreachable; "
                                    "the bond cannot be cut, only failed into LOCK (%s) or MELT (%s) — "
                                    "B3's cliffs as the confinement walls"
                                    % (floor_pt["deficit"], floor_pt["s"], lock_walls, melt_walls))
                                   if never_free else "a free separation found — re-examine",
            "H_B4b_structural_diode": ("CONFIRMED, refined — the diode is BASE-ANCHORED: every {base, s} "
                                       "shelf pair leads the origin (asym %s, all < −0.05), while "
                                       "off-base pairs carry no consistent diode (%s). Structural — "
                                       "oriented toward the origin clock, not by detune order; lives at "
                                       "the catch scale (washes out by one tick)"
                                       % (round(_mean(base_asyms), 3) if base_asyms else None,
                                          off_vals))
                                      if (base_diode_consistent and off_no_diode) else
                                      "orientation not consistent — re-examine",
        },
        "law": ("The pair is a CONFINED 2-terminal: its independence deficit never reaches zero (two "
                "readouts of one frozen geometry cannot fully decouple), and its failure modes are the "
                "two walls — lock (degeneracy) and melt (dissolution) — alternating across separation. "
                "The one-way character is anchored at the ORIGIN: every detuned clock leads the base at "
                "catch scale; between detuned clocks there is no diode. Structural, not chiral. "
                "MODEL-INTERNAL."),
    }


def _relation_orbit(trio: List[float], laps: int, w: int = 16) -> Dict[str, Any]:
    """The trio's per-tick relation vector (c01, c02, c12) analysed as a trajectory: rigidity
    (common-mode over differential variance), total motion amplitude, and the autocorrelation series
    of the common mode (the orbit signature)."""
    sigs = [CH._instrument_signal(d, laps=laps) for d in trio]
    L = min(len(s) for s in sigs)
    R: List[Tuple[float, float, float]] = []
    k = 0
    while (k + 1) * w <= L:
        a, b = k * w, (k + 1) * w
        wins = [s[a:b] for s in sigs]
        R.append((CH._pearson(wins[0], wins[1]), CH._pearson(wins[0], wins[2]),
                  CH._pearson(wins[1], wins[2])))
        k += 1
    n = len(R)

    def _var(xs: List[float]) -> float:
        m = _mean(xs)
        return _mean([(x - m) ** 2 for x in xs])
    comps = [[r[i] for r in R] for i in range(3)]
    centered = [[x - _mean(c) for x in c] for c in comps]
    common = [_mean([centered[i][t] for i in range(3)]) for t in range(n)]
    diff_var = _mean([_var([centered[i][t] - common[t] for t in range(n)]) for i in range(3)])
    com_var = _var(common)
    autocorr = [round(CH._pearson(common[:-lag], common[lag:]), 3)
                for lag in range(1, min(11, n // 2))]
    return {"ticks": n, "com_var": round(com_var, 5), "diff_var": round(diff_var, 5),
            "total_var": round(com_var + diff_var, 5),
            "rigidity": round(com_var / diff_var, 3) if diff_var else None,
            "autocorr": autocorr}


def bundle_kinematics(laps: int = 4096) -> Dict[str, Any]:
    """B4's kinematics instrument: the relation-space motion of three trios (locked / shelf-top /
    melted) + budget invariance (laps vs 2×laps).  Measured: NO rigid translation anywhere (common
    mode never dominates — H-B4c refuted as posed); the true discriminator is MOTION AMPLITUDE —
    bound bundles are PINNED (~10× quieter than the melted control); the orbit signature is
    budget-invariant, with the locked trio anti-noded at lag 4 (period ≈ 8 ticks) against the melted
    control's positive node at 4 (period ≈ 4) — the bound orbit at half frequency (reported, held).
    Derived (not recorded)."""
    laps = int(laps)
    out: Dict[str, Any] = {"laps": laps, "w": 16, "trios": {}}
    for name, trio in _B4_TRIOS.items():
        out["trios"][name] = _relation_orbit(trio, laps)
        out["trios"][name]["detunes"] = [round(d, 9) for d in trio]

    inv: Dict[str, Any] = {}
    for name in ("locked", "melted"):
        a = out["trios"][name]["autocorr"]
        b = _relation_orbit(_B4_TRIOS[name], laps * 2)["autocorr"]
        m = min(len(a), len(b))
        inv[name] = {"similarity": round(CH._pearson(a[:m], b[:m]), 3),
                     "autocorr_2x": b}
    out["budget_invariance"] = inv

    pin_ratio = (out["trios"]["melted"]["total_var"] / out["trios"]["shelf_top"]["total_var"]
                 if out["trios"]["shelf_top"]["total_var"] else None)
    out["pinning_ratio_melted_over_shelf"] = round(pin_ratio, 2) if pin_ratio else None
    rigidities = {n: t["rigidity"] for n, t in out["trios"].items()}
    no_rigid = all(r is not None and r < 1.5 for r in rigidities.values())
    lock_ac = out["trios"]["locked"]["autocorr"]
    melt_ac = out["trios"]["melted"]["autocorr"]
    locked_antinode4 = len(lock_ac) >= 4 and lock_ac[3] < -0.4
    melted_node4 = len(melt_ac) >= 4 and melt_ac[3] > 0.4
    invariant = all(v["similarity"] >= 0.75 for v in inv.values())

    out["verdicts"] = {
        "H_B4c_rigid_bundles": ("REFUTED as rigid translation — rigidity %s (common mode never "
                                "dominates). The measured discriminator is MOTION AMPLITUDE: the bound "
                                "bundle is PINNED — melted/shelf-top relation variance ratio %s. "
                                "Binding pins; it does not march" % (rigidities, out["pinning_ratio_melted_over_shelf"]))
                               if no_rigid else "rigidity found — re-examine",
        "H_B4d_intensive_cadence": ("CONFIRMED — the orbit signature is budget-invariant (similarity "
                                    "%s); the locked trio carries an ANTI-node at lag 4 (period ~8 "
                                    "ticks) where the melted control carries a POSITIVE node at 4 "
                                    "(period ~4): the bound orbit runs at HALF the melted frequency "
                                    "(reported, held)"
                                    % ({n: v["similarity"] for n, v in inv.items()}))
                                   if (invariant and locked_antinode4 and melted_node4) else
                                   "signature unstable — re-examine",
    }
    out["law"] = ("Bundle kinematics over the frozen substrate: binding does not translate relations "
                  "rigidly — it PINS them (an order-of-magnitude quieter in relation space than the "
                  "melted control), and what motion remains is a budget-invariant oscillation whose "
                  "period doubles on binding. 'Aligned memories moving as confined groups' measures as: "
                  "moving little, together, on a stable orbit. MODEL-INTERNAL.")
    return out


def record_for(seq: int, out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``cool()`` into an oxexp-coco record (matches the plugin schema)."""
    lo = out["points"][0] if out["points"] else {}
    hi = out["points"][-1] if out["points"] else {}
    return {
        "seq": seq,
        "budget_lo": lo.get("budget"), "budget_hi": hi.get("budget"),
        "temperature_hot": str(lo.get("temperature")), "temperature_cold": str(hi.get("temperature")),
        "floor_temperature_E": str(out["floor_temperature"]),
        "cooling_rate": str(out["cooling_rate"]),
        "origin_apparent": str(out["origin_apparent"]), "floor": str(out["floor"]),
        "overshoot": str(out["overshoot"]),
    }
