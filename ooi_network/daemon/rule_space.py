"""
daemon/rule_space.py — Holographic Relativity III: the Rule Space (Phase A engine).
====================================================================================================
The 256 elementary CA rules read as the complete space of SYNTHETIC AGREEMENTS: a neighborhood
`(l, c, r)` is a triadic read — (past-present, self, emerging-present) — and a rule is a fixed answer
to "what is effectual next, given the observed triple?".  There are exactly 2^8 = 256 such agreements —
the epoch-0 window.  The experiment asks which agreements support a holographic channel, and whether
Wolfram's Class IV is the OOI's capacity band (H1), with Rule 110 the flagship.

THE WORLD: the 84-cycle cage of Holographic Relativity I/II (4×21 = the NodeMatrix), run as the ring the
ECA lives on; the 8:5:8 partition is the READOUT lens (the aperture = cage columns 9–13 under the
stride-5 permutation `(i·5) mod 84` — the extraction region of Figure 1), not a wall.

THE BATTERY (the documented dynamics, re-aimed — every term measured, nothing fitted):
  transient τ / period p   cycle detection (the run settles when a row repeats within the budget)
  settled gate             found a cycle within the observation budget (the indifference term)
  surprise rate s̄          mean per-tick change fraction over the analysis window (the beat axis;
                           memory fraction = 1 − s̄; H2: Class IV nearest 0.75 : 0.25)
  reliability              split-half agreement of the surprise rate (the foam term)
  capacity                 C = settled · rel · log₂(max(p, 1))  — the channel form: 0 at frozen
                           (period 1 → log 0), 0 at foam (unsettled), finite between
  e_res                    the unverified fraction of the window (τ/budget if settled, 1.0 if not)
  the mirror group         mirror / complement / mirror∘complement → the 88 equivalence classes;
                           Rule 110's family {110, 124, 137, 193} — complement(110) = 137.

Deterministic, stdlib-only, CAUSALLY GATED by construction (pure functions of (rule, seed, budget) —
no timers).  A readout on the Z=500 stratum; `crypto_core` / the substrate untouched.  MODEL-INTERNAL.
Design: docs/oxexp-holographic-relativity-3-design.md (Phase A).
"""

from __future__ import annotations

import hashlib
import math
from typing import Any, Dict, List, Optional

N = 84                                  # the 84-cycle cage (4×21 — the NodeMatrix as the ring)
_MASK = (1 << N) - 1
# The aperture: the stride-5 cage places source bit i at cage index (i*5) % 84 (row-major 4×21);
# Figure 1's Hardware Extraction Aperture = columns 9..13 (1-indexed) → col index 8..12 of 21.
APERTURE = frozenset(i for i in range(N) if ((i * 5) % N) % 21 in (8, 9, 10, 11, 12))

# The calibration ladder (H1's instrument validation): the named rules, coldest → foam → the band.
CALIBRATION = (0, 255, 204, 51, 90, 150, 184, 30, 54, 110)


def _rot_left(x: int) -> int:
    """bit i of the result = cell i−1 (the LEFT neighbour plane)."""
    return ((x << 1) | (x >> (N - 1))) & _MASK


def _rot_right(x: int) -> int:
    """bit i of the result = cell i+1 (the RIGHT neighbour plane)."""
    return ((x >> 1) | ((x & 1) << (N - 1))) & _MASK


def step(row: int, rule: int) -> int:
    """One ECA tick on the 84-ring (row = an 84-bit int; bit i = cell i)."""
    l, c, r = _rot_left(row), row, _rot_right(row)
    out = 0
    for pat in range(8):
        if (rule >> pat) & 1:
            t = (l if (pat & 4) else ~l) & (c if (pat & 2) else ~c) & (r if (pat & 1) else ~r)
            out |= t
    return out & _MASK


def seed_row(seed: str = "single", salt: str = "") -> int:
    """The initial row: 'single' = the bifurcation seed (one '1' at cell 42 — State 0 → (0,0,1));
    'vacuum' = a deterministic salted random row (the false vacuum, reproducible-given-salt)."""
    if seed == "vacuum":
        h = hashlib.sha256(("rule-space::" + (salt or "genesis")).encode()).digest()
        return int.from_bytes(h[:11], "big") & _MASK
    return 1 << 42


def mirror_rule(rule: int) -> int:
    """The left↔right reflection: new[pat] = old[pat with bits 2 and 0 swapped]."""
    out = 0
    for pat in range(8):
        src = ((pat & 1) << 2) | (pat & 2) | ((pat >> 2) & 1)
        out |= ((rule >> src) & 1) << pat
    return out


def complement_rule(rule: int) -> int:
    """The 0↔1 exchange (the figure/ground diode): new[pat] = 1 − old[~pat & 7]."""
    out = 0
    for pat in range(8):
        out |= (1 - ((rule >> (~pat & 7)) & 1)) << pat
    return out


def rule_family(rule: int) -> Dict[str, int]:
    """The mirror-group family {R, mirror, complement, mirror∘complement} and its class id (the min).
    Rule 110 → {110, 124, 137, 193}: complement(110) = 137 — the fundamental through the diode."""
    m = mirror_rule(rule)
    c = complement_rule(rule)
    mc = mirror_rule(c)
    fam = sorted({rule, m, c, mc})
    return {"rule": rule, "mirror": m, "complement": c, "mirror_complement": mc,
            "family": fam, "class_id": fam[0]}


def _popcount(x: int) -> int:
    return x.bit_count()


def run_rule(rule: int, budget: int = 1024, seed: str = "single", salt: str = "",
             keep_rows: int = 0) -> Dict[str, Any]:
    """Run one rule on the 84-ring within the observation budget and read the battery.
    ``keep_rows`` > 0 additionally returns the first ``keep_rows`` rows as 21-hex-char strings
    (the spacetime strip for the viewer).  Deterministic; a pure function of the parameters."""
    rule = int(rule) & 0xFF
    budget = max(4, int(budget))
    r0 = seed_row(seed, salt)
    rows: List[int] = [r0]
    seen: Dict[int, int] = {r0: 0}
    transient: Optional[int] = None
    period: Optional[int] = None
    row = r0
    for t in range(1, budget + 1):
        row = step(row, rule)
        if row in seen:
            transient = seen[row]
            period = t - seen[row]
            break
        seen[row] = t
        rows.append(row)
    settled = period is not None

    # the analysis window: the cycle itself when settled (τ .. τ+p, wrapping), else the last half
    if settled:
        cyc = rows[transient:]
        if len(cyc) < 2:
            cyc = cyc + [step(cyc[-1], rule)]
        pairs = list(zip(cyc, cyc[1:] + cyc[:1]))
    else:
        half = rows[len(rows) // 2:]
        pairs = list(zip(half, half[1:]))
    s_series = [_popcount(a ^ b) / float(N) for a, b in pairs] or [0.0]
    s_bar = sum(s_series) / len(s_series)
    h = len(s_series) // 2
    if h:
        s1 = sum(s_series[:h]) / h
        s2 = sum(s_series[h:]) / len(s_series[h:])
        rel = max(0.0, 1.0 - abs(s1 - s2))
    else:
        rel = 1.0
    win = [a for a, _ in pairs]
    density = sum(_popcount(a) for a in win) / (float(N) * len(win))
    ap = sum(sum(1 for i in APERTURE if (a >> i) & 1) for a in win) / (float(len(APERTURE)) * len(win))
    C = (rel * math.log2(max(period, 1))) if settled else 0.0
    e_res = (transient / float(budget)) if settled else 1.0

    out: Dict[str, Any] = {
        "rule": rule, "budget": budget, "seed": seed, "salt": salt or None,
        "settled": settled, "transient": transient, "period": period,
        "s_bar": round(s_bar, 5), "memory_frac": round(1.0 - s_bar, 5), "reliability": round(rel, 5),
        "C": round(C, 4), "e_res": round(e_res, 5),
        "density": round(density, 5), "aperture_density": round(ap, 5),
        "family": rule_family(rule),
    }
    if keep_rows:
        out["strip"] = ["%021x" % r for r in rows[:keep_rows]]
    return out


def sweep(budget: int = 1024, seed: str = "single", salt: str = "",
          rules: Optional[List[int]] = None) -> Dict[str, Any]:
    """The spectrum: run the battery over ``rules`` (default all 256) and rank by capacity.
    Returns the per-rule table, the top of the band, the calibration ladder, and the H1/H2 verdicts
    (reported, never asserted)."""
    rules = list(range(256)) if rules is None else [int(r) & 0xFF for r in rules]
    tab: List[Dict[str, Any]] = []
    for r in rules:
        o = run_rule(r, budget=budget, seed=seed, salt=salt)
        tab.append({"rule": r, "C": o["C"], "s_bar": o["s_bar"], "settled": o["settled"],
                    "transient": o["transient"], "period": o["period"],
                    "reliability": o["reliability"], "e_res": o["e_res"],
                    "class_id": o["family"]["class_id"]})
    ranked = sorted(tab, key=lambda x: -x["C"])
    n_settled = sum(1 for x in tab if x["settled"])
    by = {x["rule"]: x for x in tab}
    calib = [by[r] for r in CALIBRATION if r in by]
    r110, r30 = by.get(110), by.get(30)
    verdict_h1 = None
    if r110 is not None and r30 is not None and 204 in by and 0 in by:
        band_beats_frozen = r110["C"] > by[204]["C"] and r110["C"] > by[0]["C"]
        band_beats_foam = r110["C"] > r30["C"]
        verdict_h1 = {"band_beats_frozen": band_beats_frozen, "band_beats_foam": band_beats_foam,
                      "r110_C": r110["C"], "r30_C": r30["C"], "r204_C": by[204]["C"]}
    verdict_h2 = None
    if r110 is not None:
        verdict_h2 = {"r110_s_bar": r110["s_bar"], "beat_surprise": 0.25,
                      "distance": round(abs(r110["s_bar"] - 0.25), 5)}
    return {"budget": budget, "seed": seed, "n_rules": len(rules), "n_settled": n_settled,
            "table": tab, "top": ranked[:12], "calibration": calib,
            "verdict_h1": verdict_h1, "verdict_h2": verdict_h2,
            "law": ("the capacity band over rule space: C = settled · rel · log2(period) — 0 at frozen "
                    "(period 1), 0 at foam (unsettled within the budget), finite between. H1: Wolfram's "
                    "classes = band position; H7: the classification is WINDOW-RELATIVE (re-sweep at "
                    "another budget). MODEL-INTERNAL; reported, never asserted.")}


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# PHASE B — the mirror group (the 88 true units) + the DIODE (110 ⊗ 137) + H8 (directional verifiability).
#
# The 256 rules fall into 88 equivalence classes under {identity, mirror, complement, mirror∘complement} —
# the "true units" of rule space (the xor-mirror resolution).  The DIODE run reads a rule against its
# complement partner from the SAME bifurcation seed: figure against ground (137 = 110 through the 0,1
# diode).  The exact conjugacy — run(c(R), ~s) == ~run(R, s) — is a theorem the substrate must reproduce
# bit-exactly.  H8 measures the DIRECTIONAL cross-verifiability of a pair as the mutual-information
# asymmetry between the two observers' aperture streams (the 5-bit column-parity words of the extraction
# aperture): asym = I(a_t → b_{t+1}) − I(b_t → a_{t+1}) — the one-way operable dynamic of a true
# externality vs the symmetric co-operability of an in-plane partner.  MODEL-INTERNAL.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

APERTURE_COLS = tuple(
    sum(1 << i for i in range(N) if ((i * 5) % N) % 21 == c) for c in (8, 9, 10, 11, 12))


def _ap_word(row: int) -> int:
    """The 5-bit aperture column-parity word (one parity bit per extraction-aperture column)."""
    w = 0
    for k, m in enumerate(APERTURE_COLS):
        w |= ((row & m).bit_count() & 1) << k
    return w


def _mi_bits(xs: List[int], ys: List[int]) -> float:
    """Plug-in mutual information (bits) between two aligned symbol streams."""
    n = min(len(xs), len(ys))
    if n < 8:
        return 0.0
    from collections import Counter
    jc = Counter(zip(xs[:n], ys[:n]))
    xc = Counter(xs[:n])
    yc = Counter(ys[:n])
    mi = 0.0
    for (x, y), c in jc.items():
        p = c / n
        mi += p * math.log2(p * n * n / (xc[x] * yc[y]))
    return max(0.0, mi)


def classes(budget: int = 4096, seed: str = "single", salt: str = "") -> Dict[str, Any]:
    """The 88 true units: group the 256 rules by their mirror-group class and read each class's capacity
    coherence at the budget (does the family share one band value from the same seed?).  Derived."""
    groups: Dict[int, List[int]] = {}
    for r in range(256):
        groups.setdefault(rule_family(r)["class_id"], []).append(r)
    rows: List[Dict[str, Any]] = []
    n_coherent = 0
    for cid, members in groups.items():
        cs = [run_rule(m, budget=budget, seed=seed, salt=salt)["C"] for m in members]
        coherent = (max(cs) - min(cs)) < 0.01
        n_coherent += 1 if coherent else 0
        rows.append({"class_id": cid, "members": members, "size": len(members),
                     "C_min": round(min(cs), 4), "C_max": round(max(cs), 4), "coherent": coherent})
    rows.sort(key=lambda x: -x["C_max"])
    return {"budget": budget, "seed": seed, "n_classes": len(groups), "n_coherent": n_coherent,
            "classes": rows,
            "law": ("256 rules → 88 true units under {id, mirror, complement, mirror∘complement}. "
                    "Capacity coherence within a class is MEASURED, not assumed (the single-'1' seed is "
                    "mirror-symmetric but not complement-symmetric).")}


def diode(rule: int = 110, partner: Any = "complement", budget: int = 4096,
          seed: str = "single", salt: str = "", delta: int = 7) -> Dict[str, Any]:
    """The dual-observer run: A = ``rule``; B = the partner — ``complement`` (the DIODE: figure/ground),
    ``mirror``, ``mc``, ``delta`` (the in-plane co-operable partner: the same rule, B starting δ ticks
    ahead), or an explicit rule number (a true externality).  Both read from the SAME bifurcation seed
    through the cage; returns the solo batteries, the exact-conjugacy check (complement only), the
    DIFFERENTIAL battery (A ⊕ B — the gap signal), and the H8 directional MI asymmetry.  Derived."""
    rule = int(rule) & 0xFF
    budget = max(64, int(budget))
    if partner == "complement":
        rule_b, tag = complement_rule(rule), "complement (the diode)"
    elif partner == "mirror":
        rule_b, tag = mirror_rule(rule), "mirror"
    elif partner == "mc":
        rule_b, tag = mirror_rule(complement_rule(rule)), "mirror-complement"
    elif partner == "delta":
        rule_b, tag = rule, f"in-plane (same rule, +{int(delta)} ticks)"
    else:
        rule_b, tag = int(partner) & 0xFF, f"rule {int(partner) & 0xFF} (externality)"

    s0 = seed_row(seed, salt)
    a = s0
    b = s0
    if partner == "delta":
        for _ in range(max(0, int(delta))):
            b = step(b, rule_b)
    rows_a: List[int] = [a]
    rows_b: List[int] = [b]
    for _ in range(budget):
        a = step(a, rule)
        b = step(b, rule_b)
        rows_a.append(a)
        rows_b.append(b)

    # the exact conjugacy (the diode theorem): run(c(R), ~s) == ~run(R, s), checked bit-exactly
    conjugacy = None
    if partner == "complement":
        x = s0
        y = (~s0) & _MASK
        ok = True
        for _ in range(64):
            x = step(x, rule)
            y = step(y, rule_b)
            if y != ((~x) & _MASK):
                ok = False
                break
        conjugacy = ok

    # the differential (the gap signal through the cage)
    d = [ra ^ rb for ra, rb in zip(rows_a, rows_b)]
    seen: Dict[int, int] = {}
    d_tr: Optional[int] = None
    d_p: Optional[int] = None
    for t, row in enumerate(d):
        if row in seen:
            d_tr, d_p = seen[row], t - seen[row]
            break
        seen[row] = t
    gap = [row.bit_count() / float(N) for row in d]
    off = len(gap) // 4
    gap_mean = sum(gap[off:]) / len(gap[off:])

    # H8 — the directional MI over the aperture streams (post-transient)
    wa = [_ap_word(r) for r in rows_a[off:]]
    wb = [_ap_word(r) for r in rows_b[off:]]
    mi_ab = _mi_bits(wa[:-1], wb[1:])       # a_t → b_{t+1}
    mi_ba = _mi_bits(wb[:-1], wa[1:])       # b_t → a_{t+1}

    ba = run_rule(rule, budget=budget, seed=seed, salt=salt)
    bb = run_rule(rule_b, budget=budget, seed=seed, salt=salt)
    return {
        "rule_a": rule, "rule_b": rule_b, "partner": tag, "budget": budget, "seed": seed,
        "conjugacy_exact": conjugacy,
        "a": {"settled": ba["settled"], "period": ba["period"], "C": ba["C"], "s_bar": ba["s_bar"]},
        "b": {"settled": bb["settled"], "period": bb["period"], "C": bb["C"], "s_bar": bb["s_bar"]},
        "differential": {"transient": d_tr, "period": d_p, "settled": d_p is not None,
                         "gap_mean": round(gap_mean, 5),
                         "gap_series": [round(g, 4) for g in gap[:512]]},
        "h8": {"mi_ab": round(mi_ab, 4), "mi_ba": round(mi_ba, 4),
               "asym": round(mi_ab - mi_ba, 4)},
        "law": ("the diode reads figure against ground from the same bifurcation (conjugacy exact); H8 "
                "reads the pair's directional verifiability as the MI asymmetry of the aperture streams. "
                "Reported, never asserted; MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# PHASE C — the deep battery on the band rules: the ETHER CLOCK (H3), the PERIMETER LAW (H5), and the
# MIGRATION CENSUS (H7 over all 256).
#
# H3: the ether is the CLOCK — the settled orbit's dominant spatiotemporal periodicity (lag L*, rotation
# ρ*); de-rotating at stride L* exposes the RELATION period p_rel, with p = L* · p_rel exactly: the
# capacity decomposes into clock bits (log2 L*) + relation bits (log2 p_rel) — "capacity lives in the
# glider relations above the ether" as a measured bit split.  The DEFECT field (the deviation from the
# ether prediction) carries the gliders: its density, its per-tick surprise (the H2 coarse re-read), and
# its drift alphabet (the velocity peaks).  H5: the admissible-perimeter law ported to rule space (the
# N×K equal-bulk families on spaced probe streams).  H7: the full class-migration census over a budget
# ladder — the classification as a reading at a window, for all 256 agreements.  MODEL-INTERNAL.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def _rot(x: int, k: int) -> int:
    """Left-rotate an 84-bit row by k cells."""
    k %= N
    if k == 0:
        return x
    return ((x << k) | (x >> (N - k))) & _MASK


def _evolve(rule: int, r0: int, ticks: int) -> List[int]:
    """Evolve ``ticks`` steps recording every row (no early stop)."""
    rows = [r0]
    row = r0
    for _ in range(ticks):
        row = step(row, rule)
        rows.append(row)
    return rows


def ether(rule: int = 110, budget: int = 4096, seed: str = "single", salt: str = "") -> Dict[str, Any]:
    """H3 — the ether clock: on the settled orbit find the dominant spatiotemporal periodicity
    (lag L*, rotation ρ*), de-rotate to expose the relation period, decompose the capacity into
    clock × relation bits, and read the DEFECT (glider) field.  Derived; requires the rule to settle."""
    base = run_rule(rule, budget=budget, seed=seed, salt=salt)
    if not base["settled"]:
        return {"rule": rule, "settled": False,
                "note": "unsettled within the budget — no orbit to analyse (foam at this window)"}
    tau, p = base["transient"], base["period"]
    r0 = seed_row(seed, salt)
    rows = _evolve(rule, r0, tau + p)          # the cycle = rows[tau : tau+p]
    cyc = rows[tau:tau + p]

    # the ether: argmax over (lag, rotation) of the mean row-match around the cycle
    best = (1, 0, -1.0)
    max_lag = min(14, p)
    sample = cyc if p <= 128 else cyc[:128]
    for L in range(1, max_lag + 1):
        for rho in range(N):
            m = 0.0
            for i in range(0, len(sample), 4):                 # a stride-4 sample of the cycle
                a = _rot(cyc[i % p], rho)
                b = cyc[(i + L) % p]
                m += (N - (a ^ b).bit_count()) / float(N)
            m /= len(range(0, len(sample), 4))
            if m > best[2]:
                best = (L, rho, m)
    L_star, rho_star, match = best

    # the relation period: the de-rotated stride-L* view of the cycle
    p_rel = None
    if p % L_star == 0:
        views = [ _rot(cyc[(k * L_star) % p], (-k * rho_star) % N) for k in range(p // L_star) ]
        seen: Dict[int, int] = {}
        for k, v in enumerate(views):
            if v in seen:
                p_rel = k - seen[v]
                break
            seen[v] = k
        if p_rel is None:
            p_rel = len(views)                                  # one full de-rotated revolution

    # the LAYERED decomposition: the exact quasi-period (the rotational cell) and the ring closure.
    # For 110: row_{t+90} = rot(row_t, 60) EXACTLY → quasi = 90; closure = 84/gcd(60,84) = 7 → p = 630.
    quasi = (L_star * p_rel) if p_rel else None
    rot_total = ((rho_star * p_rel) % N) if p_rel else None
    closure = (p // quasi) if (quasi and p % quasi == 0) else None
    geo_closure = (N // math.gcd(rot_total, N)) if rot_total else None
    exact_layered = bool(quasi and closure and quasi * closure == p)
    cell_bits = math.log2(quasi) if quasi and quasi > 1 else 0.0
    closure_bits = math.log2(closure) if closure and closure > 1 else 0.0
    total = cell_bits + closure_bits

    # the defect (glider) field: the deviation from the ether prediction
    d = [(_rot(cyc[i % p], rho_star) ^ cyc[(i + L_star) % p]) for i in range(p)]
    dens = sum(x.bit_count() for x in d) / (float(N) * p)
    new_frac = []
    for i in range(p):
        nxt = d[(i + 1) % p]
        nb = (nxt & ~d[i]) & _MASK
        if nxt.bit_count():
            new_frac.append(nb.bit_count() / float(nxt.bit_count()))
    surprise_defect = round(sum(new_frac) / len(new_frac), 5) if new_frac else 0.0

    # the drift alphabet: the defect field's velocity peaks (per ether period, in cells/tick)
    drifts: List[Dict[str, Any]] = []
    if dens > 0:
        scores = []
        for sigma in range(-14, 15):
            s = 0.0
            cnt = 0
            for i in range(0, p, max(1, p // 64)):
                a = _rot(d[i], sigma % N)
                b = d[(i + L_star) % p]
                u = (a | b).bit_count()
                if u:
                    s += (a & b).bit_count() / float(u)
                    cnt += 1
            if cnt:
                scores.append((sigma, round(s / cnt, 4)))
        scores.sort(key=lambda x: -x[1])
        drifts = [{"shift": s, "velocity": round(s / float(L_star), 4), "score": sc}
                  for s, sc in scores[:3]]

    return {
        "rule": rule, "settled": True, "transient": tau, "period": p,
        "ether_lag": L_star, "ether_rotation": rho_star, "ether_match": round(match, 5),
        "relation_period": p_rel,
        "quasi_period": quasi, "rot_total": rot_total,
        "ring_closure": closure, "ring_closure_geometric": geo_closure,
        "decomposition_exact": exact_layered,
        "cell_bits": round(cell_bits, 4), "closure_bits": round(closure_bits, 4),
        "cell_share": round(cell_bits / total, 4) if total else None,
        "defect_density": round(dens, 5), "surprise_defect": surprise_defect,
        "drift_alphabet": drifts,
        "law": ("the orbit's exact layered symmetry: row_{t+quasi} = rot(row_t, rot_total); the full "
                "period = quasi × ring-closure (110: 630 = 90 × 7 — the sevenths enter as "
                "84/gcd(60,84) = 7). The capacity decomposes exactly: log2(p) = cell bits + closure "
                "bits. The defect field is the glider content; the drift peaks are the velocity "
                "alphabet (110: thirds — {+1/3, 0, −2/3}). MODEL-INTERNAL."),
    }


def _pearson_pm(xs: List[int], ys: List[int]) -> float:
    """Pearson over ±1-mapped binary streams."""
    n = len(xs)
    if n < 4:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    sx = math.sqrt(sum((a - mx) ** 2 for a in xs))
    sy = math.sqrt(sum((b - my) ** 2 for b in ys))
    return cov / (sx * sy) if sx and sy else 0.0


_PL_FAMILIES = [(24, [(2, 12), (3, 8), (4, 6), (6, 4), (8, 3)]), (16, [(2, 8), (4, 4), (8, 2)])]


def perimeter_law(rule: int = 110, budget: int = 4096, seed: str = "single",
                  salt: str = "") -> Dict[str, Any]:
    """H5 — the admissible-perimeter law ported to rule space: N spaced probe streams × K time windows
    at equal bulk; per-window PR (participation ratio) with the blind gate and split-half reliability;
    capacity vs the shape perimeter over the admissible set.  Derived."""
    rule = int(rule) & 0xFF
    W = 504                                                     # 72 ether periods; tiles all the shapes
    base = run_rule(rule, budget=budget, seed=seed, salt=salt)
    foam_gated = not base["settled"]                            # the indifference/foam gate: decorrelation
    rows = _evolve(rule, seed_row(seed, salt), budget)[-W:]     # is NOT verified structure — an unsettled
    shapes: List[Dict[str, Any]] = []                           # rule admits no shape (the channel's gate)
    for bulk, fam in _PL_FAMILIES:
        for (Nn, K) in fam:
            pos = [int(round(j * N / float(Nn))) % N for j in range(Nn)]
            streams = [[(r >> q) & 1 for r in rows] for q in pos]
            w = W // K
            cap = 0.0
            n_blind = 0
            for k in range(K):
                seg = [s[k * w:(k + 1) * w] for s in streams]
                M = [[1.0 if i == j else _pearson_pm(seg[i], seg[j]) for j in range(Nn)] for i in range(Nn)]
                frob = sum(M[i][j] ** 2 for i in range(Nn) for j in range(Nn))
                pr = (Nn * Nn) / frob if frob else float(Nn)
                h = w // 2
                da = []
                for i in range(Nn):
                    for j in range(i + 1, Nn):
                        ca = _pearson_pm(seg[i][:h], seg[j][:h])
                        cb = _pearson_pm(seg[i][h:], seg[j][h:])
                        da.append(abs(ca - cb) / 2.0)
                rel = max(0.0, 1.0 - (sum(da) / len(da) if da else 0.0))
                if pr < (Nn - 0.5) or rel < 0.5:
                    n_blind += 1
                else:
                    cap += pr * rel * math.log2(3)
            if foam_gated:
                cap = 0.0
            shapes.append({"N": Nn, "K": K, "bulk": bulk, "perimeter": 2 * (Nn + K),
                           "capacity_bits": round(cap, 3), "n_blind": n_blind,
                           "admissible": cap > 0})
    adm = [s for s in shapes if s["admissible"]]
    r = None
    if len(adm) >= 3:
        xs = [s["perimeter"] for s in adm]
        ys = [s["capacity_bits"] for s in adm]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
        sy = math.sqrt(sum((y - my) ** 2 for y in ys))
        r = round(cov / (sx * sy), 3) if sx and sy else None
    return {"rule": rule, "budget": budget, "window": W, "shapes": shapes,
            "n_admissible": len(adm), "perimeter_capacity_r": r,
            "law": ("H5: in the band, capacity tracks the admissible perimeter; in foam the reliability "
                    "gate blinds the shapes. Reported, never asserted.")}


def migration(budgets: Optional[List[int]] = None, seed: str = "single",
              salt: str = "") -> Dict[str, Any]:
    """H7 over all 256 — the class-migration census: each rule's READING (frozen / band / foam) at each
    budget of the ladder; the migrators are the rules whose reading changes with the window.  Derived."""
    budgets = budgets or [256, 512, 1024, 2048, 4096, 8192]
    census: List[Dict[str, Any]] = []
    counts = {int(b): {"frozen": 0, "band": 0, "foam": 0} for b in budgets}
    n_migrating = 0
    for r in range(256):
        readings = []
        for b in budgets:
            o = run_rule(r, budget=int(b), seed=seed, salt=salt)
            if not o["settled"]:
                rd = "foam"
            elif o["period"] == 1:
                rd = "frozen"
            else:
                rd = "band"
            readings.append(rd)
            counts[int(b)][rd] += 1
        mig = len(set(readings)) > 1
        n_migrating += 1 if mig else 0
        census.append({"rule": r, "readings": readings, "migrates": mig})
    migrators = [c["rule"] for c in census if c["migrates"]]
    r110 = next(c for c in census if c["rule"] == 110)
    return {"budgets": [int(b) for b in budgets], "counts": counts,
            "n_migrating": n_migrating, "migrators": migrators,
            "r110_readings": r110["readings"],
            "law": ("H7 for all 256: the classification is a reading at a window — the migrators change "
                    "class as the budget scales. MODEL-INTERNAL.")}


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# PHASE D — the E-BAND (H6) + the GROW/OPERATE IMPEDANCE + the reproducible artifact.
#
# The running E per rule: E*(rule) = τ / w* — the unverified fraction of the MARGINAL window (the first
# budget of the dyadic ladder at which the rule settles).  H6 measured: the E-band [0.17, 0.25] census
# contains EXACTLY the 110 family {110, 124, 137, 193} (E* = 0.2432 ≈ ¼ — the surprise quantum, the cost
# of existence) plus the {163, 177} pair; the band-stable median residual is 0.0039 (~60× lower); foam
# E* = 1 by failure-to-settle.  The IMPEDANCE Z = horizon / capacity (GROW ticks per OPERATE bit):
# computation is expensive — Z(110 family) ≈ 121 vs the band median ≈ 13; the cheapest agreement is
# rule 1 (Z = 2).  The 4/3 plane ratio does NOT appear in these measurables (reported, held).
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def e_band(budgets: Optional[List[int]] = None, seed: str = "single", salt: str = "") -> Dict[str, Any]:
    """H6 + the impedance: per rule, the marginal window w*, the marginal residual E* = τ/w*, the horizon,
    the capacity, and the impedance Z = horizon/C.  Returns the census, the E-band membership, the
    distributions, and the verdicts (reported, never asserted).  Derived."""
    budgets = budgets or [256, 512, 1024, 2048, 4096, 8192]
    rows: List[Dict[str, Any]] = []
    for r in range(256):
        w_star: Optional[int] = None
        o_star: Optional[Dict[str, Any]] = None
        for b in budgets:
            o = run_rule(r, budget=int(b), seed=seed, salt=salt)
            if o["settled"]:
                w_star, o_star = int(b), o
                break
        if w_star is None:
            rows.append({"rule": r, "reading": "foam", "w_star": None, "E_star": 1.0,
                         "horizon": None, "C": 0.0, "Z": None, "period": None})
            continue
        tau, p, C = o_star["transient"], o_star["period"], o_star["C"]
        horizon = tau + p
        rows.append({"rule": r, "reading": "frozen" if p == 1 else "band",
                     "w_star": w_star, "E_star": round(tau / float(w_star), 5),
                     "horizon": horizon, "C": C,
                     "Z": round(horizon / C, 2) if C > 0 else None, "period": p})
    band = [x for x in rows if x["reading"] == "band"]
    in_band = sorted(x["rule"] for x in band if 0.17 <= x["E_star"] <= 0.25)
    eb = sorted(x["E_star"] for x in band)
    med = eb[len(eb) // 2] if eb else None
    zs = sorted([x for x in band if x["Z"] is not None], key=lambda x: x["Z"])
    zmed = zs[len(zs) // 2]["Z"] if zs else None
    fam = {r: next(x for x in rows if x["rule"] == r) for r in (110, 124, 137, 193)}
    e110 = fam[110]["E_star"]
    return {
        "budgets": [int(b) for b in budgets], "seed": seed, "rows": rows,
        "counts": {"band": len(band), "frozen": sum(1 for x in rows if x["reading"] == "frozen"),
                   "foam": sum(1 for x in rows if x["reading"] == "foam")},
        "e_band_rules": in_band,
        "band_E_median": round(med, 5) if med is not None else None,
        "verdict_h6": {"family_in_band": all(0.17 <= fam[r]["E_star"] <= 0.25 for r in fam),
                       "E110": e110, "vs_quarter_pct": round(abs(e110 - 0.25) / 0.25 * 100, 2)},
        "impedance": {"Z110": fam[110]["Z"], "band_median_Z": zmed,
                      "min": {"rule": zs[0]["rule"], "Z": zs[0]["Z"]} if zs else None,
                      "max": {"rule": zs[-1]["rule"], "Z": zs[-1]["Z"]} if zs else None,
                      "four_thirds_found": False},
        "law": ("E*(rule) = τ/w* — the unverified fraction of the marginal window. H6 measured: the "
                "E-band [0.17, 0.25] census isolates the 110 family at E* ≈ ¼ (the surprise quantum — "
                "the cost of existence) + the {163, 177} pair; the settled median sits ~60× lower; foam "
                "E* = 1. Z = horizon/C: computation pays ~9× the median impedance. MODEL-INTERNAL."),
    }


def artifact_rows(eb: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The compact per-rule rows for the reproducible CKAN artifact (re-derivable from the seed)."""
    return [{"rule": x["rule"], "reading": x["reading"], "w_star": x["w_star"],
             "E_star": x["E_star"], "C": x["C"], "Z": x["Z"], "period": x["period"]}
            for x in eb["rows"]]


def h7_probe(rule: int = 110, budgets: Optional[List[int]] = None,
             seed: str = "single", salt: str = "") -> Dict[str, Any]:
    """H7 — the window relativity of classification: the same rule read at a ladder of budgets.
    MEASURED (the flagship): rule 110 is FOAM at 2^10 (unsettled, C = 0) and THE TOP OF THE BAND at 2^12
    (τ = 498, p = 630, C ≈ 9.29) — the class is a reading at a window, not an essence."""
    budgets = budgets or [256, 512, 1024, 2048, 4096, 8192]
    pts = []
    for b in budgets:
        o = run_rule(rule, budget=int(b), seed=seed, salt=salt)
        pts.append({"budget": int(b), "settled": o["settled"], "transient": o["transient"],
                    "period": o["period"], "s_bar": o["s_bar"], "C": o["C"]})
    return {"rule": int(rule) & 0xFF, "seed": seed, "points": pts,
            "law": "the classification is WINDOW-RELATIVE: a rule migrates class as the budget scales."}


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# PHASE E — the TRUST-LADDER ENSEMBLE: the accounting engine as a population (H9 / H10 / H11 / H12).
#
# Three 0.75-plane automata (rule 110) on a synchronized BEAT: 3 substrate ticks of own-work (the 0.75
# memory) + 1 tick of ingress (the 0.25 surprise).  The beat model IMPLEMENTS Steven's plane arithmetic
# (blind aggregate = 3 × 3/4 = 2.25; per-message verification stretches the beat: 2 peers × v ticks →
# 3/(4+2v) each — the collapse toward ≤ 1); the MEASURED content is the knowledge/GROW trade on it.
# Each automaton runs the ACCOUNTING ENGINE per peer: predict from the account (the table) → observe →
# reconcile: a miss → write-back (self-R: the memory was wrong); a failed FDV spot-check → E-MARK
# (external-R: the autonomy ledger — abstain thereafter, no false claims).  The DEFECTOR publishes a
# rule-30 mask over an honest 110 run — verification (re-deriving the word from the peer's true row)
# catches it; blind faith learns the lie fluently.  A-DELEGATION: the observers' accounts are SERVED by
# a delegate; a defector-delegate poisons the honest pair's knowledge (the account fragments — exactly
# one A, kept local, is the guard).  MODEL-INTERNAL; the policies are attenuation rules with measured
# capacity consequences, not asserted mental states.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def ensemble(config: str = "know", beats: int = 1024, defector: bool = False,
             a_delegated: bool = False, verify_cost: int = 1, spot_base: int = 8,
             salt: str = "ens") -> Dict[str, Any]:
    """One ensemble run: three rule-110 automata on the beat; ``config`` ∈ perceive | know | verify |
    believe.  Returns the aggregate metabolic rate, the GROW ledger, the honest-pair knowledge error,
    the defector's false-knowledge (the fluent lie), the E-marks, and the miss-convergence curve.
    The account is second-order (keyed on the last two words); the defector's MASK is rule 51 — the
    CONSISTENT liar (its aperture word is constant: the maximally learnable lie)."""
    RULE, MASK = 110, 51
    n = 3
    rows = [seed_row("vacuum", f"{salt}::{i}") for i in range(n)]
    fake = seed_row("vacuum", f"{salt}::fake")
    DEF = 2 if defector else None
    DELEGATE = (DEF if (a_delegated and defector) else 0) if a_delegated else None

    tables: Dict[Any, Dict[int, Dict[int, int]]] = {}
    for i in range(n):
        for j in range(n):
            if i != j:
                tables[(i, j)] = {}
    if DELEGATE is not None:                                    # the delegate's own direct accounts
        for j in range(n):
            if j != DELEGATE:
                tables[("D", j)] = {}
    e_marked: set = set()
    k_spot = {(i, j): spot_base for i in range(n) for j in range(n) if i != j}
    last_check = {(i, j): -spot_base for i in range(n) for j in range(n) if i != j}
    elapsed = [0.0] * n
    own = [0] * n
    verify_ticks = [0] * n
    prev_pub: List[Optional[int]] = [None] * n
    prev2_pub: List[Optional[int]] = [None] * n
    miss = {(i, j): [] for i in range(n) for j in range(n) if i != j}
    fluent = {(i, j): [] for i in range(n) for j in range(n) if i != j}   # confident hits on the PUBLISHED
    false_claims = {(i, j): [] for i in range(n) for j in range(n) if i != j}
    curve: List[Dict[str, Any]] = []

    def predict(i: int, j: int, ctx: Optional[tuple]) -> Optional[int]:
        if ctx is None:
            return None
        if config == "perceive":
            return ctx[1]                                        # persistence — no account
        if DELEGATE is not None and i != DELEGATE and DELEGATE == DEF:
            return _ap_word(fake)                                # the poisoned delegate serves garbage
        src = ("D", j) if (DELEGATE is not None and i != DELEGATE) else (i, j)
        t = tables[src].get(ctx)
        if not t:
            return None
        return max(t.items(), key=lambda kv: kv[1])[0]

    for beat in range(beats):
        for i in range(n):                                       # the 0.75 own-work (3 ticks)
            for _ in range(3):
                rows[i] = step(rows[i], RULE)
            own[i] += 3
        if DEF is not None:
            for _ in range(3):
                fake = step(fake, MASK)
        pub = [_ap_word(rows[j]) for j in range(n)]
        true_words = list(pub)
        if DEF is not None:
            pub[DEF] = _ap_word(fake)                            # the mask — the published lie

        for i in range(n):
            v_paid = 0
            for j in range(n):
                if i == j or (i, j) in e_marked:
                    continue
                ctx = (prev2_pub[j], prev_pub[j]) if prev_pub[j] is not None and prev2_pub[j] is not None else None
                actual = pub[j]
                pred = predict(i, j, ctx)
                hit = (pred is not None and pred == actual)
                miss[(i, j)].append(0 if hit else 1)
                fluent[(i, j)].append(1 if hit else 0)
                false_claims[(i, j)].append(1 if (hit and actual != true_words[j]) else 0)
                # the write-back (the accounting engine's back-stroke)
                if config != "perceive" and ctx is not None:
                    src = ("D", j) if (DELEGATE is not None and i == DELEGATE) else (i, j)
                    if DELEGATE is None or i == DELEGATE:
                        tables[src].setdefault(ctx, {}).setdefault(actual, 0)
                        tables[src][ctx][actual] += 1
                # verification (the FDV spot-check → external-R → the E-mark)
                check = False
                if config == "verify":
                    check = True
                elif config == "believe" and beat - last_check[(i, j)] >= k_spot[(i, j)]:
                    check = True
                if check:
                    v_paid += int(verify_cost)
                    verify_ticks[i] += int(verify_cost)
                    last_check[(i, j)] = beat
                    derived = _ap_word(rows[j])                  # the in-plane FDV: re-derive from the row
                    if derived != actual:
                        e_marked.add((i, j))                     # external-R: the autonomy ledger
                    else:
                        k_spot[(i, j)] = min(k_spot[(i, j)] * 2, 64)
            elapsed[i] += 4 + v_paid                             # the beat stretches under verification
        prev2_pub = prev_pub
        prev_pub = pub
        if beat % max(1, beats // 8) == 0 or beat == beats - 1:
            hon = [m[-1] for (i, j), m in miss.items() if j != DEF and m]
            curve.append({"beat": beat, "miss_honest": round(sum(hon) / len(hon), 4) if hon else None})

    q = max(1, beats // 4)                                       # the last quarter = the settled read
    def _tail(d, sel):
        vals = [x for (i, j), s in d.items() if sel(i, j) for x in s[-q:]]
        return round(sum(vals) / len(vals), 5) if vals else None
    honest_err = _tail(miss, lambda i, j: j != DEF)
    fk = _tail(false_claims, lambda i, j: j == DEF) if DEF is not None else None
    rates = [own[i] / elapsed[i] for i in range(n)]
    return {
        "config": config, "beats": beats, "defector": defector, "a_delegated": a_delegated,
        "verify_cost": int(verify_cost),
        "aggregate_rate": round(sum(rates), 4), "rates": [round(r, 4) for r in rates],
        "grow_total": round(sum(elapsed), 1), "own_steps": sum(own),
        "verify_ticks": sum(verify_ticks),
        "honest_error": honest_err,
        "false_knowledge": fk,
        "e_marks": sorted(f"{i}->{j}" for (i, j) in e_marked),
        "caught_defector": bool(DEF is not None and any(j == DEF for (_, j) in e_marked)),
        "curve": curve,
    }


def trust_ladder(beats: int = 1024) -> Dict[str, Any]:
    """The Phase E battery: the four policies × {honest, defector} + the A-delegation stress test, with
    the H9–H12 verdicts (reported, never asserted).  Derived."""
    runs: Dict[str, Dict[str, Any]] = {}
    for cfg in ("perceive", "know", "verify", "believe"):
        runs[cfg] = ensemble(cfg, beats=beats)
        runs[cfg + "+defector"] = ensemble(cfg, beats=beats, defector=True)
    runs["verify_v2"] = ensemble("verify", beats=beats, verify_cost=2)
    runs["know+defector+A_delegated"] = ensemble("know", beats=beats, defector=True, a_delegated=True)

    h12 = {"blind_aggregate": runs["know"]["aggregate_rate"],
           "verify_aggregate": runs["verify"]["aggregate_rate"],
           "verify_v2_aggregate": runs["verify_v2"]["aggregate_rate"],
           "believe_aggregate": runs["believe"]["aggregate_rate"]}
    h11 = {"perceive_error": runs["perceive"]["honest_error"],
           "know_error": runs["know"]["honest_error"],
           "know_converges": (runs["know"]["honest_error"] or 1) < (runs["perceive"]["honest_error"] or 1),
           "A_local_honest_error": runs["know+defector"]["honest_error"],
           "A_delegated_honest_error": runs["know+defector+A_delegated"]["honest_error"]}
    h9_h10 = {"blind_false_knowledge": runs["know+defector"]["false_knowledge"],
              "blind_caught": runs["know+defector"]["caught_defector"],
              "believe_false_knowledge": runs["believe+defector"]["false_knowledge"],
              "believe_caught": runs["believe+defector"]["caught_defector"],
              "believe_aggregate_under_defection": runs["believe+defector"]["aggregate_rate"],
              "verify_caught": runs["verify+defector"]["caught_defector"]}
    return {
        "beats": beats,
        "summary": {k: {"rate": v["aggregate_rate"], "honest_err": v["honest_error"],
                        "false_k": v["false_knowledge"], "caught": v["caught_defector"],
                        "e_marks": v["e_marks"]} for k, v in runs.items()},
        "curves": {k: runs[k]["curve"] for k in ("perceive", "know", "believe")},
        "verdict_h12": h12, "verdict_h11": h11, "verdict_h9_h10": h9_h10,
        "law": ("the trust ladder as a population: blind faith runs at the 2.25 loop and learns the lie "
                "fluently; verification collapses the rate and catches it; BELIEVING (lineage-tuned "
                "spot-checks) keeps near-blind throughput AND catches the defector — the Pareto policy. "
                "Delegating A lets a defector-delegate poison the honest pair (the account fragments); "
                "exactly one A, kept local, is the guard. MODEL-INTERNAL."),
    }


def record_for(seq: int, out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``sweep()`` into an oxexp-rule-space record (matches the plugin schema)."""
    import json
    v1, v2 = out.get("verdict_h1") or {}, out.get("verdict_h2") or {}
    return {
        "seq": seq, "budget": out["budget"], "seed": out["seed"],
        "n_rules": out["n_rules"], "n_settled": out["n_settled"],
        "top_rule": out["top"][0]["rule"] if out["top"] else None,
        "top_C": str(out["top"][0]["C"]) if out["top"] else None,
        "r110_C": str(v1.get("r110_C")), "r30_C": str(v1.get("r30_C")),
        "r110_s_bar": str(v2.get("r110_s_bar")),
        "top_json": json.dumps(out["top"][:10]),
    }
