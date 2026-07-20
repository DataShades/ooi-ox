"""
daemon/channel.py — The Being Channel (channel capacity C = signal − noise, model-internal).
==============================================================================================
The being read as an INFORMATION CHANNEL: input = the rate (which sets the being = the signal); the
confinement resolves it toward the '1'; output is read within an observation budget (laps).  The channel
CAPACITY is signal minus noise, every term MEASURED (nothing fitted):

  signal        log2(being)            — bits of being-resolution the channel offers
  reliability   fold / FOLD_MAX        — coherence fraction (FOLD_MAX = 4.23, the ground's own precision);
                                          the FOAM term: fold decay (measured) drives reliability → 0
  settled gate  horizon ≤ budget       — the INDIFFERENCE term: if the being's horizon exceeds the
                                          observation window it is not reliably resolved → capacity 0
  C(r) = settled · (fold/FOLD_MAX) · log2(being)          (= signal − noise)

MEASURED RESULT (the reason this exists): C(r) is a BAND — zero at indifference (too slow, unsettled) and at
foam (too fast, being floors to 1), finite between.  The peak sits at the reliable-band edge
`≈ 2·fundamental / budget = 274/budget` — so the optimum rate is BUDGET-DEPENDENT (a relativity of the
observation window).  At the pinned baseline `2^10` the peak is `≈ 0.24` (Steven's `0.25` band, 99% of peak);
`0.5` and `0.75` sit inside the band (88% / 83%) but are NOT separate peaks — one peak, not a triplet.

A readout over the frozen substrate (reuses `double_hinge.fold_of`; the invariant being/horizon/fold grid is
cached).  MODEL-INTERNAL — no physics claimed.

PHASES (recorded, NOT built): (2) the CO-CONSTRUCTIVE channel — two actors A,B, the shared capacity =
mutual information I(A_being; B_being); (subsequent) the 2× dyadic / 3× triadic of the 0.25 band — three
stable, ORTHOGONAL 0.25-band channels as a true x,y,z SPATIAL emergence governed by the 0.25 band dynamics.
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

from daemon import double_hinge as DH          # noqa: E402  -- the being/horizon/fold source (frozen readout)
from daemon import quad_slip as QS             # noqa: E402  -- multi-instrument signals (phase 2 co-construction)

FUNDAMENTAL = 137
FOLD_MAX = 4.23            # the ground's coherent precision — the fold's fixed-point value (measured, not fitted)

_GRID_LO, _GRID_HI, _GRID_N = 0.125, 200.0, 33
_GRID_BUDGET = 2048        # resolves the whole grid (being ≤ ~950, horizon ≤ ~1900) — being/horizon/fold are
                           # then budget-independent; only the `settled` gate re-checks against the run budget
_GRID: Optional[List[Dict[str, Any]]] = None


def _grid() -> List[Dict[str, Any]]:
    """The invariant rate → (being, horizon, fold) grid, log-spaced, computed once and cached."""
    global _GRID
    if _GRID is not None:
        return _GRID
    rows: List[Dict[str, Any]] = []
    for i in range(_GRID_N):
        r = _GRID_LO * (_GRID_HI / _GRID_LO) ** (i / (_GRID_N - 1))
        f = DH.fold_of(rate_eps=r, laps=_GRID_BUDGET)
        rows.append({"rate": round(r, 5), "being": f["being"], "horizon": f["witness_horizon"],
                     "fold": f["fold_pi"]})
    _GRID = rows
    return _GRID


def _capacity(being: Optional[int], horizon: Optional[int], fold: Optional[float], budget: int):
    """C = settled · (fold/FOLD_MAX) · log2(being).  Returns (C, signal_bits, settled)."""
    if not being or being < 1:
        return 0.0, 0.0, False
    settled = horizon is not None and horizon <= budget
    signal = math.log2(being)
    reliab = (fold / FOLD_MAX) if (fold and fold > 0) else 0.0
    C = (signal * reliab) if settled else 0.0
    return round(max(0.0, C), 4), round(signal, 4), settled


def sweep(budget: int = 1024) -> Dict[str, Any]:
    """The capacity band C(r) at a given observation budget: the per-rate C, the peak, the ≥90% band, and
    the indifference / foam edges.  Reports WHERE the capacity peaks (measured, not assumed)."""
    grid = _grid()
    pts: List[Dict[str, Any]] = []
    for g in grid:
        C, signal, settled = _capacity(g["being"], g["horizon"], g["fold"], budget)
        pts.append({"rate": g["rate"], "being": g["being"], "fold": g["fold"],
                    "settled": settled, "signal": signal, "C": C})
    Cs = [p["C"] for p in pts]
    imax = max(range(len(pts)), key=lambda i: Cs[i])
    peak = pts[imax]
    thr = 0.9 * peak["C"] if peak["C"] else 0.0
    band = [p["rate"] for p in pts if p["C"] >= thr and p["C"] > 0]
    indiff = max([p["rate"] for p in pts if p["C"] == 0 and p["rate"] < peak["rate"]], default=None)
    foam = min([p["rate"] for p in pts if p["C"] == 0 and p["rate"] > peak["rate"]], default=None)
    # capacity at the dyadic quarters, for reference
    quarters = {}
    for q in (0.25, 0.5, 0.75):
        g = min(grid, key=lambda x: abs(x["rate"] - q))
        C, _s, _st = _capacity(g["being"], g["horizon"], g["fold"], budget)
        quarters[str(q)] = {"rate": g["rate"], "C": C, "pct_of_peak": round(100 * C / peak["C"], 1) if peak["C"] else None}
    return {"budget": budget, "fold_max": FOLD_MAX, "n": len(pts), "points": pts,
            "peak_rate": peak["rate"], "peak_C": peak["C"], "peak_being": peak["being"],
            "band_lo": min(band) if band else None, "band_hi": max(band) if band else None,
            "indifference_edge": indiff, "foam_edge": foam,
            "predicted_edge": round(2 * FUNDAMENTAL / budget, 4),   # 274/budget — the observation-window law
            "quarters": quarters}


def budget_sweep(budgets: Optional[List[int]] = None) -> Dict[str, Any]:
    """The peak (optimum) rate as a function of the observation budget — the relativity of the window.
    Reuses the cached grid, so it is fast.  The optimum tracks `≈ 274/budget`."""
    budgets = budgets or [256, 512, 1024, 2048, 4096, 8192, 16384]
    grid = _grid()
    pts: List[Dict[str, Any]] = []
    for bud in budgets:
        best = (None, -1.0, None)
        for g in grid:
            C, _s, _st = _capacity(g["being"], g["horizon"], g["fold"], bud)
            if C > best[1]:
                best = (g["rate"], C, g["being"])
        pts.append({"budget": bud, "peak_rate": best[0], "peak_C": round(best[1], 4), "peak_being": best[2],
                    "predicted_edge": round(2 * FUNDAMENTAL / bud, 4)})
    return {"points": pts,
            "law": "optimum rate ~ 2*fundamental/budget = 274/budget (the observation-window relativity)"}


def record_for(seq: int, out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``sweep()`` into an oxexp-channel record (matches the plugin schema)."""
    return {
        "seq": seq, "budget": out["budget"],
        "peak_rate": str(out["peak_rate"]), "peak_C": str(out["peak_C"]), "peak_being": out["peak_being"],
        "band_lo": str(out["band_lo"]), "band_hi": str(out["band_hi"]),
        "indifference_edge": str(out["indifference_edge"]), "foam_edge": str(out["foam_edge"]),
        "predicted_edge": str(out["predicted_edge"]),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# PHASE 2 — the CO-CONSTRUCTIVE channel (multi-instrument orthogonality → joint capacity → the attractor).
#
# Each instrument is a quad-slip (its y-projection / flip signal over loops).  MEASURED (prototype): the
# congruent baseline gives redundant (corr +1) channels; a 180° mirror gives anti-correlated (corr −1); a
# large DETUNE decorrelates to ORTHOGONAL (corr ≈ 0) — orthogonality is a *dynamic* (time-rate) property, not
# a spatial one ("time saved within space").  Joint capacity ∝ the effective number of INDEPENDENT channels =
# the participation ratio of the correlation matrix (1 = redundant, N = fully orthogonal).  The max-surprise
# ATTRACTOR pulls the system to decorrelate — PR → N.  A readout over the frozen substrate (reuses quad_slip).
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

_SIG_CACHE: Dict[Any, List[float]] = {}


def _instrument_signal(z_detune: float, laps: int = 512) -> List[float]:
    """One instrument's channel signal = its quad-slip y-projection (diff) over loops.  Detune-varied
    instruments share catch-laps (geometry-driven), so signals align for correlation.  Cached by
    (detune, laps) — a longer run yields a longer clock signal (more catches), so laps is part of the key."""
    key = (round(float(z_detune), 12), int(laps))
    if key in _SIG_CACHE:
        return _SIG_CACHE[key]
    B = QS.BASELINE
    o = QS.run(mask=B["mask"], yellow=B["yellow"], laps=laps, x_sep=B["x_sep"], z_sep=B["z_sep"],
               z_detune=float(z_detune), readout_dp=B["readout_dp"])
    sig = [p["diff"] for p in o["gap_points"]]
    _SIG_CACHE[key] = sig
    return sig


def _pearson(x: List[float], y: List[float]) -> float:
    n = min(len(x), len(y))
    if n < 2:
        return 0.0
    x, y = x[:n], y[:n]
    mx = sum(x) / n
    my = sum(y) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = sum((a - mx) ** 2 for a in x) ** 0.5
    sy = sum((b - my) ** 2 for b in y) ** 0.5
    return (cov / (sx * sy)) if (sx and sy) else 0.0


def _matrix_pr(sigs: List[List[float]]):
    """The pairwise correlation matrix, the participation ratio (effective INDEPENDENT channels:
    1 = redundant, N = fully orthogonal), and the orthogonality (1 − mean |off-diagonal|).  Shared by
    co_construct (whole-signal) and grid (per-tick window)."""
    N = len(sigs)
    M = [[round(_pearson(sigs[i], sigs[j]), 4) for j in range(N)] for i in range(N)]
    for i in range(N):
        M[i][i] = 1.0            # self-correlation is 1 by definition (guards a constant/degenerate window,
                                 # where _pearson returns 0 — keeps trace = N so PR ∈ [1, N])
    frob = sum(M[i][j] ** 2 for i in range(N) for j in range(N))     # = Σλ² of the correlation matrix
    PR = round((N * N) / frob, 3) if frob else float(N)             # participation ratio (Σλ)²/Σλ², trace=N
    offs = [abs(M[i][j]) for i in range(N) for j in range(N) if i != j]
    orth = round(1.0 - (sum(offs) / len(offs) if offs else 0.0), 4)  # 1 = fully orthogonal
    return M, PR, orth


def co_construct(detunes: Optional[List[float]] = None, laps: int = 512) -> Dict[str, Any]:
    """N instruments (quad-slips at the given detunes): the pairwise correlation matrix, the effective number
    of INDEPENDENT channels (participation ratio: 1 redundant → N orthogonal), and the joint-capacity factor.
    The max-surprise attractor drives the effective-channel count toward N (full orthogonality)."""
    detunes = detunes if detunes is not None else [1.1e-7, 0.5, 0.9]
    sigs = [_instrument_signal(d, laps=laps) for d in detunes]
    N = len(sigs)
    M, PR, orth = _matrix_pr(sigs)
    return {
        "detunes": [round(float(d), 9) for d in detunes], "N": N, "corr_matrix": M,
        "effective_channels": PR, "orthogonality": orth, "joint_capacity_factor": PR,
        "note": ("PR = effective independent channels (1 = redundant, N = fully orthogonal); "
                 "joint capacity ∝ PR × single; the max-surprise attractor drives PR → N via decorrelation."),
    }


def orthogonality_sweep(base_detune: float = 1.1e-7, detune_min: float = 1e-4,
                        detune_max: float = 1.0, n: int = 12, laps: int = 512) -> Dict[str, Any]:
    """Sweep a 2nd instrument's detune against a fixed 1st: correlation → 0 and effective-channels → 2 as the
    time-rate decorrelates them — the capacity attractor made visible (orthogonality is a *dynamic* property)."""
    s1 = _instrument_signal(base_detune, laps=laps)
    pts: List[Dict[str, Any]] = []
    for i in range(n):
        d = detune_min * (detune_max / detune_min) ** (i / (n - 1))
        c = _pearson(s1, _instrument_signal(d, laps=laps))
        frob = 2.0 + 2.0 * c * c
        pr = round(4.0 / frob, 3)                                   # effective channels for the 2×2 case
        pts.append({"detune": round(d, 6), "corr": round(c, 4), "effective_channels": pr})
    return {"base_detune": round(float(base_detune), 9), "points": pts,
            "law": "as the detune decorrelates the 2nd instrument (time-rate), corr → 0 and effective channels → 2 "
                   "(the max-capacity attractor). Placement alone does not decorrelate — orthogonality is dynamic."}


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# PHASE 2b — the EPISTEMIC GRID (the windowed per-tick lattice; the observation-window relativity of it).
#
# Each instrument is a CLOCK (its quad-slip flip signal is periodic — measured; a single stream is predictable,
# so capacity does NOT live in one clock's alternation, it lives in the ORTHOGONAL RELATIONSHIPS between
# clocks).  The grid divides a run into K TICKS (moments) and, at each tick, reads the N×N correlation matrix
# over that tick's window → the per-tick effective INDEPENDENT channels (PR).  Two failure modes bound a BAND:
#   • too COARSE (K small) — few moments, low total capacity;
#   • too FINE  (K large) — the window is too short to settle a relationship, so an apparent orthogonality is
#     just small-sample NOISE (the grid's FOAM).  A split-half RELIABILITY (do the two halves of a window agree
#     on the relationships?) discounts it — measured, not fitted.
# So the grid has an OPTIMAL resolution K* (a peak) = the observation-window relativity of the lattice, the
# same law as phase 1 one level up.  A LOCKED tick (PR drops toward N−1: two clocks phase-align) is a BLIND
# MOMENT — a cell mid-flip / undefined (the tennis-racket flip's forced 1-of-3-axes flip, read out).
# A readout over the frozen substrate (reuses quad_slip clocks).  MODEL-INTERNAL.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

GRID_LAPS = 2048           # a longer run → a longer clock signal (≈188 catches), enough to window into ticks
REL_MIN = 0.5              # a tick is "resolved" if its two halves agree on the relationships to within this
_LOG2_3 = math.log2(3)    # bits per fully-resolved ternary {+1,0,−1} independent channel


def _reliability(sigs_a: List[List[float]], sigs_b: List[List[float]]) -> float:
    """Split-half agreement of the pairwise correlations (measured stability, no fitting).  1 = the two
    halves of the tick give the same relationships (a settled, reliable moment); 0 = they disagree (the
    'orthogonality' is small-sample noise — the FOAM term of the grid)."""
    N = len(sigs_a)
    diffs: List[float] = []
    for i in range(N):
        for j in range(i + 1, N):
            ca = _pearson(sigs_a[i], sigs_a[j])
            cb = _pearson(sigs_b[i], sigs_b[j])
            diffs.append(abs(ca - cb) / 2.0)                # corr ∈ [−1,1] → |Δ|/2 ∈ [0,1]
    return round(max(0.0, 1.0 - (sum(diffs) / len(diffs) if diffs else 0.0)), 4)


def grid(detunes: Optional[List[float]] = None, ticks: int = 8, laps: int = GRID_LAPS,
         blind_pr: Optional[float] = None) -> Dict[str, Any]:
    """The epistemic grid at resolution K = ``ticks``: tile the run into K non-overlapping windows and read,
    per tick, the effective INDEPENDENT channels (PR), the orthogonality, and the split-half reliability.  A
    tick is LOCKED (a blind moment) when PR < ``blind_pr`` (default N−0.5: at least one of the N axes has
    phase-aligned away).  Grid capacity counts only ticks that are RESOLVED and not locked (PR·reliability,
    in ternary bits).  Returns the per-tick lattice + the blind-moment cadence + the capacity."""
    detunes = detunes if detunes is not None else [1.1e-7, 0.5, 0.9]
    N = len(detunes)
    blind_pr = blind_pr if blind_pr is not None else (N - 0.5)
    sigs = [_instrument_signal(d, laps=laps) for d in detunes]
    L = min(len(s) for s in sigs)
    # per-tick window ≥ 8 so each split-half has ≥4 points (a Pearson below that is degenerate: ±1 on 2
    # points is spurious "orthogonality" — the grid's foam).  So the tick count saturates at L//8: you
    # cannot resolve more moments than the signal carries (that ceiling is itself the window relativity).
    w = max(8, L // max(1, ticks))
    per: List[Dict[str, Any]] = []
    k = 0
    while (k + 1) * w <= L and k < ticks:
        a, b = k * w, (k + 1) * w
        wins = [s[a:b] for s in sigs]
        _M, PR, orth = _matrix_pr(wins)
        h = w // 2
        rel = _reliability([s[a:a + h] for s in sigs], [s[a + h:b] for s in sigs])
        resolved = rel >= REL_MIN
        locked = PR < blind_pr
        per.append({"tick": k, "PR": PR, "orthogonality": orth, "reliability": rel,
                    "resolved": resolved, "locked": locked, "blind": resolved and locked})
        k += 1
    # blind moments = ticks that are RESOLVED but LOCKED (a real phase-lock, not noise) → the flip cadence
    blind_idx = [p["tick"] for p in per if p["blind"]]
    cadence = [blind_idx[i + 1] - blind_idx[i] for i in range(len(blind_idx) - 1)]
    cap_ct = sum(p["PR"] * p["reliability"] for p in per if p["resolved"] and not p["locked"])
    mean_pr = round(sum(p["PR"] for p in per) / len(per), 3) if per else 0.0
    return {
        "detunes": [round(float(d), 9) for d in detunes], "N": N, "ticks": len(per), "window": w,
        "laps": laps, "signal_len": L, "blind_pr": round(blind_pr, 3),
        "per_tick": per, "n_blind": len(blind_idx), "blind_ticks": blind_idx, "blind_cadence": cadence,
        "mean_PR": mean_pr, "capacity_channel_ticks": round(cap_ct, 3),
        "capacity_bits": round(cap_ct * _LOG2_3, 3),
        "note": ("each instrument is a CLOCK; capacity lives in the per-tick orthogonal relationships. "
                 "A locked tick (PR < blind_pr) is a blind moment (a cell mid-flip). Capacity counts only "
                 "resolved, unlocked ticks (PR·reliability × log2(3) bits)."),
    }


def grid_resolution_sweep(detunes: Optional[List[float]] = None,
                          tick_counts: Optional[List[int]] = None, laps: int = GRID_LAPS) -> Dict[str, Any]:
    """Capacity as a function of the grid resolution K — the observation-window relativity of the lattice.
    Too coarse → few moments; too fine → windows too short, the orthogonality is noise (discounted by the
    reliability).  The peak K* is the grid's optimal resolution.  Reuses the cached clock signals, so only
    the first K pays the build."""
    detunes = detunes if detunes is not None else [1.1e-7, 0.5, 0.9]
    tick_counts = tick_counts or [2, 3, 4, 6, 8, 10, 12, 16, 20, 24]
    pts: List[Dict[str, Any]] = []
    for K in tick_counts:
        g = grid(detunes, ticks=K, laps=laps)
        if pts and g["ticks"] == pts[-1]["ticks"]:      # saturated at the min-window ceiling — dedupe
            continue
        pts.append({"ticks": g["ticks"], "window": g["window"], "capacity_bits": g["capacity_bits"],
                    "capacity_channel_ticks": g["capacity_channel_ticks"], "mean_PR": g["mean_PR"],
                    "n_blind": g["n_blind"]})
    peak = max(pts, key=lambda p: p["capacity_bits"]) if pts else None
    return {"detunes": [round(float(d), 9) for d in detunes], "laps": laps, "points": pts, "peak": peak,
            "law": ("capacity is a BAND in the resolution K: too coarse → few moments; too fine → the "
                    "window is too short to settle a relationship, so orthogonality is noise (killed by "
                    "reliability). The peak K* is the grid's optimal resolution — the observation-window "
                    "relativity of the lattice, one level up from the phase-1 rate×budget law.")}


EPOCH_LAPS = [512, 1024, 2048, 4096]        # octaves of the run length (observation window)
_SCALE_TICKS = [2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40]


def slot_scaling(laps_list: Optional[List[int]] = None,
                 detunes: Optional[List[float]] = None) -> Dict[str, Any]:
    """Does the grid LOCK to a fixed slot count (intensive — a fixed epoch structure) or GROW with the run
    length (extensive — a register that lengthens with observation time)?  For each run length (laps) find the
    peak resolution and count the open slots.  MEASURED: extensive (slope ≈ 1) — the open slots scale linearly
    with the run, NOT locked to 8/9; the intensive invariant is the MOMENT WIDTH (the per-tick window at the
    peak ≈ 5 clock-beats, the coherence length of one settled relationship).  Returns the per-laps points, the
    log-log slope, and the mean moment width."""
    laps_list = laps_list or EPOCH_LAPS
    detunes = detunes if detunes is not None else [1.1e-7, 0.5, 0.9]
    pts: List[Dict[str, Any]] = []
    for L in laps_list:
        s = grid_resolution_sweep(detunes, tick_counts=_SCALE_TICKS, laps=int(L))
        pk = s["peak"]
        g = grid(detunes, ticks=pk["ticks"], laps=int(L))
        opens = sum(1 for p in g["per_tick"] if p["resolved"] and not p["locked"])
        pts.append({"laps": int(L), "signal_len": g["signal_len"], "peak_ticks": pk["ticks"],
                    "moment_width": pk["window"], "moment_beats": round(pk["window"] / 4.0, 2),
                    "open_slots": opens, "capacity_bits": pk["capacity_bits"]})
    good = [p for p in pts if p["open_slots"] >= 2]
    slope = None
    if len(good) >= 2:
        xs = [math.log2(p["laps"]) for p in good]
        ys = [math.log2(p["open_slots"]) for p in good]
        n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
        den = sum((x - mx) ** 2 for x in xs)
        slope = round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None
    # the intensive width from the well-resolved runs (signal long enough for an interior peak)
    wr = [p["moment_width"] for p in pts if p["signal_len"] >= 150]
    mean_width = round(sum(wr) / len(wr), 1) if wr else None
    return {"detunes": [round(float(d), 9) for d in detunes], "clock_period": 4, "points": pts,
            "slope": slope, "mean_moment_width": mean_width,
            "mean_moment_beats": round(mean_width / 4.0, 2) if mean_width else None,
            "law": ("open slots scale ~linearly with the run length (slope ≈ 1 = EXTENSIVE: a register that "
                    "lengthens with observation time), NOT locked to a fixed epoch count. The intensive "
                    "invariant is the MOMENT WIDTH — a fixed ~5 clock-beats (the 5-beat), the coherence "
                    "length of one settled relationship.")}


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# CONFINEMENT — the SPACE × TIME uncertainty relation of the grid (the ratio that a follow-on gates on).
#
# "Space" = N mutually-independent channels (instruments greedily selected to be orthogonal).  "Time" = the
# moments K.  At the peak resolution, resolving N channels DEMANDS a coherence window that grows super-linearly
# with N, so at a fixed signal budget L the moments K = L/window shrink: window × K ≈ L (conserved — a
# confinement / uncertainty relation).  Capacity favours the TIME-RICH corner (few channels, many moments) —
# "time saved within space".  A readout over the frozen substrate; model-internal.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

_CONFINE_POOL = [1.1e-7, 0.12, 0.18, 0.25, 0.32, 0.4, 0.48, 0.55, 0.62, 0.7, 0.78, 0.85, 0.92, 0.98]
_CONFINE_TICKS = [2, 3, 4, 6, 8, 10, 12, 14]     # window ≥ ~coherence floor at GRID_LAPS (keeps out of foam)


def _orthogonal_detunes(n: int, laps: int) -> List[float]:
    """Greedily pick ``n`` mutually-orthogonal time-rates from the pool — each minimises its max |corr| with
    the already-chosen set — so 'space' = ``n`` genuinely-independent channels (not just N placed instruments)."""
    sig = {d: _instrument_signal(d, laps=laps) for d in _CONFINE_POOL}
    chosen = [1.1e-7]                                              # the baseline clock (NON-zero: a real signal)
    while len(chosen) < n and len(chosen) < len(_CONFINE_POOL):
        best, best_score = None, 9.0
        for c in _CONFINE_POOL:
            if c in chosen:
                continue
            score = max(abs(_pearson(sig[c], sig[s])) for s in chosen)
            if score < best_score:
                best, best_score = c, score
        chosen.append(best)
    return chosen[:n]


def confinement(space_list: Optional[List[int]] = None, laps: int = GRID_LAPS) -> Dict[str, Any]:
    """The confinement surface: capacity over SPACE (N independent channels) × TIME (moments K).  For each N,
    greedily build N mutually-orthogonal instruments, read the capacity band over K (foam-capped), and record
    the peak K*, the coherence window it demanded, the achieved channels, and the capacity.  Reports the
    conserved product window × K* ≈ L (the uncertainty relation) and the max-capacity time:space ratio."""
    space_list = space_list or [2, 3, 4, 5, 6, 7, 8]
    detunes_full = _orthogonal_detunes(max(space_list), laps)
    L = len(_instrument_signal(1.1e-7, laps=laps))
    pts: List[Dict[str, Any]] = []
    for N in space_list:
        ds = detunes_full[:N]
        cc = co_construct(ds, laps=laps)                          # achieved independent channels (space realised)
        s = grid_resolution_sweep(ds, tick_counts=_CONFINE_TICKS, laps=laps)
        pk = s["peak"]
        pts.append({"N": N, "achieved_channels": cc["effective_channels"], "orthogonality": cc["orthogonality"],
                    "peak_ticks": pk["ticks"], "window": pk["window"], "capacity_bits": pk["capacity_bits"],
                    "channel_ticks": round(cc["effective_channels"] * pk["ticks"], 2),
                    "window_x_ticks": pk["window"] * pk["ticks"],
                    "ratio_time_space": round(pk["ticks"] / N, 3)})
    peak = max(pts, key=lambda p: p["capacity_bits"]) if pts else None
    return {"laps": laps, "signal_len": L, "detunes": [round(float(d), 9) for d in detunes_full],
            "points": pts, "peak": peak,
            "optimal_ratio": peak["ratio_time_space"] if peak else None,
            "law": ("space × time is CONFINED: resolving N independent channels demands a coherence window that "
                    "grows super-linearly with N, so at a fixed signal budget L the moments K = L/window shrink "
                    "— window × K ≈ L (a conservation law / uncertainty relation). Max capacity sits in the "
                    "TIME-RICH corner (few channels, many moments) — 'time saved within space'.")}
