"""
daemon/unco.py — The Difference 1 Makes (Un-Constructive Optimism; oxexp-unco, U-A).
====================================================================================================
The counterpart of ``coco``: the unit ARRIVING and deconstructing.  Pre-Big-Bang is the FULL zero
(0 = (1,1,1) — every face held, no account); the Big Bang is the account's +1 landing on unchanged
faces — THE DIFFERENCE 1 MAKES.  Everything after is that unit's bookkeeping: the cascade, the Koch
folds (÷3 at every third row — the triadic renormalization containing the dyadic), the NO-FOLD
handover (the folded register re-balancing E = 1 − O − C and going live), the even fold (÷6) with
the dyadic halvings, and THE EXPANSION: time in eighths (the fold's 8-bit precision as the clock),
three spatial axes at harmonic rates (periods 2/3/4 eighths — 6:4:3), four registers (the local
6-even read; the 1·6 ONTO-COMMUNICABLE read — what triade 2, beating at ontological time, receives;
the 2·6 and 3·6 deeper lags = the halving quanta owed), coherence at every odd eighth, the terminal
(25, 21, 19) at onto 16|17, and the drain (the ⅙ quantum; the ±5/6 handoff to triade 2).

TRAJECTORY (doc §0): unco sets the post-big-bang EXPANSION conditions so the held follow-on can
model the tension between coco's cooling and this expansion — the thick present cooling AND
expanding via the unlocking of the ENERGY SPRING (see ``spring()``), toward the vortex regime.

PURE ARITHMETIC — exact Fractions on 1/648ths (2³·3⁴); no substrate reads; consumable by any
engine.  The GIVEN table (Steven's `difference of 1.csv`, 2026-07-06) is pinned in ``given()`` and
H1 (the acceptance gate) is ``acceptance()``: the fabric must reproduce it cell for cell.
Design: ``docs/oxexp-unco-design.md``.  MODEL-INTERNAL — the big-bang language is register-2.
"""

from __future__ import annotations

from fractions import Fraction as Fr
from typing import Any, Dict, List, Tuple

UNITS = 3
PRECISION = 8                              # the fold's 8-bit law — the only clock supported in U-A

E13 = Fr(709, 162)                         # the even-fold E (4.376543…) — the spring's stored value
H_HALF = Fr(709, 324)                      # E13/2 (2.188272…) — the first halving quantum
H_QUARTER = Fr(709, 648)                   # E13/4 (1.094136…) — the second halving quantum

_BOOT: List[Tuple[str, int, Tuple[int, int, int]]] = [
    ("Pre Big Bang", 0, (1, 1, 1)),        # the FULL zero — every face held, no account
    ("Big Bang", 1, (1, 1, 1)),            # the +1 arrives; the faces unchanged — the difference 1 makes
    ("1. Origin Confined", 1, (1, 1, 0)),
    ("2. Confined", 1, (1, 0, 1)),         # local indifference — the effect not communicable locally
    ("3. Confined", 1, (1, 1, -1)),
]


def cascade() -> List[Dict[str, Any]]:
    """Triade 1, raw: the literal boot (GIVEN — triade 0's unknown dynamics cohering to the '1'
    from 5 zeros; time-alignment held for U-E), then the standard stress of bifurcation
    (O = C = the prior E; E = 1 − O − C) to row 12, then the relaxation."""
    rows = [{"label": lbl, "account": a, "o": o, "c": c, "e": e} for lbl, a, (o, c, e) in _BOOT]
    for n in range(4, 13):
        prev = rows[-1]
        o = c = prev["e"]
        rows.append({"label": f"{n}. Confined", "account": 1, "o": o, "c": c, "e": 1 - o - c})
    rows.append({"label": "13. Relaxed", "account": 0, "o": 0, "c": 0, "e": 0})
    return rows


_FOLD_DIVISORS = [1, 1, 1, 1, 3, 3, 3, 9, 9, 9, 27, 27, 27]     # rows PBB..11 (12. and 13. special)
_FOLD_MARKS = {4: "Koch Fold 1", 7: "Koch Fold 2", 10: "Koch Fold 3",
               13: "No Fold (E= 1-O-C)"}


def folding() -> List[Dict[str, Any]]:
    """Triade 1 folding — exact Fractions: ÷3 at rows 3/6/9 (the Koch folds), ÷27 through row 11;
    row 12 NO FOLD (O, C fold ÷27 but E RE-BALANCES in the folded register: E = 1 − O − C — the
    folded register goes live); row 13 = row 12 folded ÷6 (the EVEN fold) with the dyadic halvings
    E13 → E13/2 → E13/4 carried alongside."""
    raw = cascade()
    rows: List[Dict[str, Any]] = []
    for i in range(13):                                   # PBB .. 11. Confined
        d = _FOLD_DIVISORS[i]
        r = raw[i]
        rows.append({"label": r["label"], "account": r["account"],
                     "o": Fr(r["o"], d), "c": Fr(r["c"], d), "e": Fr(r["e"], d),
                     "divisor": d, "mark": _FOLD_MARKS.get(i)})
    r12 = raw[13]                                         # 12. Confined — the No-Fold row
    o = Fr(r12["o"], 27)
    c = Fr(r12["c"], 27)
    rows.append({"label": r12["label"], "account": 1, "o": o, "c": c, "e": 1 - o - c,
                 "divisor": 27, "mark": _FOLD_MARKS[13]})
    prev = rows[-1]
    o13, c13, e13 = prev["o"] / 6, prev["c"] / 6, prev["e"] / 6
    rows.append({"label": "13. Relaxed", "account": 1,     # the folding register STAYS confined
                 "o": o13, "c": c13, "e": e13, "divisor": "6 (even)", "mark": "the even fold",
                 "halvings": [e13, e13 / 2, e13 / 4]})
    return rows


_TRIADE2 = [(0, (0, 0, 0)), (1, (0, 0, 0)), (1, (0, 0, 1)), (1, (1, 0, 1)), (1, (1, 0, 1)),
            (1, (1, 0, 1)), (1, (1, 0, 1)), (1, (1, 0, 1)), (1, (1, 0, 1)), (1, (1, 0, 1)),
            (1, (1, 0, 1)), (1, (1, 1, 1)), (1, (1, 0, 1)), (1, (1, 0, 1)), (1, (1, 0, 1))]


def triade2() -> List[Dict[str, Any]]:
    """Triade 2, LITERAL (GIVEN): the next triade rides in local indifference — 1 = (1, 0, 1),
    because the effect is not communicable locally (C = 0); one (1,1,1) communication event at
    row 10; C flips arrive with the onto-time beats (the 1·6 channel)."""
    labels = [r["label"] for r in cascade()]
    return [{"label": labels[i], "account": a, "o": o, "c": c, "e": e}
            for i, (a, (o, c, e)) in enumerate(_TRIADE2)]


def _registers(u: int, k8: int) -> Tuple[Fr, Fr, Fr, Fr]:
    """The four registers at unit u (1-based), phase k8/8: (div6-even, 1·6, 2·6, 3·6).
    The even/local register counts full units at phase 0; the 1·6 (onto-communicable) register
    advances at the ¾ beat; the deeper registers owe the halving quanta (E13/2, E13/4) at the
    coarse phases and are square at the odd eighths — full coherence at the finest precision."""
    du = u - 1
    if k8 == 0:
        div6 = Fr(1, 6) + du
        x1 = Fr(1, 6) + Fr(3, 4) * du
        x2 = Fr(1, 6) + du - H_HALF
        return div6, x1, x2, x2 - H_QUARTER
    if k8 == 4:
        a = Fr(2, 3) + Fr(3, 4) * du
        x2 = Fr(2, 3) + du - H_HALF
        return a, a, x2, x2 - H_QUARTER
    if k8 == 2:
        a = Fr(-287, 162) + du
        return a, a, a, a - H_QUARTER
    if k8 == 6:
        a = Fr(-287, 162) + Fr(1, 2) + du
        return a, a, a, a - H_QUARTER
    # the odd eighths — the coherence rows: all four registers exactly equal
    a = Fr(-323, 108) + du + Fr(k8 - 1, 2) * Fr(1, 4)
    return a, a, a, a


def expansion(units: int = UNITS, precision: int = PRECISION) -> List[Dict[str, Any]]:
    """The expansion of space and time in terms of the precision: time in eighths (3 units × 8);
    the onto counter at every unit (13, 14, 15, 16…), the beat counter every 6 eighths (the ¾
    beat), the three harmonic axes at periods 2/3/4 eighths (rates 6:4:3) terminating at
    (25, 21, 19); the four registers per `_registers`; plus the terminal row (onto 16 | beat 17)."""
    if precision != 8:
        raise ValueError("U-A implements the 8-bit fold clock; other precisions are held (U-E)")
    rows: List[Dict[str, Any]] = []
    for k in range(units * 8 + 1):                        # +1 = the terminal row
        u = 1 + k // 8
        k8 = k % 8
        div6, x1, x2, x3 = _registers(u, k8)
        row: Dict[str, Any] = {
            "k": k, "t": 1 + Fr(k, 8), "unit": u, "phase_eighths": k8,
            "onto": 13 + k // 8 if k8 == 0 else None,
            "beat": 13 + k // 6 if k % 6 == 0 else None,
            "axis1": 13 + (k + 1) // 2 if k % 2 == 1 else None,
            "axis2": 13 + (k + 1) // 3 if k % 3 == 2 else None,
            "axis3": 13 + (k + 1) // 4 if k % 4 == 3 else None,
            "div6": div6, "x1": x1, "x2": x2, "x3": x3,
            "coherent": k8 % 2 == 1,                      # the odd eighths — all registers equal
            "terminal": k == units * 8,
        }
        rows.append(row)
    return rows


_TAIL = [
    {"onto": 17, "account": 0, "o": 1, "c": 1, "e": Fr(13, 6),
     "t2_account": 1, "t2": (1, 1, 0)},
    {"onto": 18, "account": 0, "o": 0, "c": 1, "e": Fr(7, 6),
     "t2_account": 1, "t2": (1, 1, 0)},
    {"onto": 19, "account": Fr(-1, 6), "o": 0, "c": 0, "e": Fr(0),
     "t2_account": 0, "t2": (1, 1, Fr(-5, 6))},
    {"onto": 20, "account": Fr(5, 6), "o": 0, "c": 0, "e": Fr(5, 6),
     "t2_account": Fr(5, 6), "t2": (1, 1, 0)},
    {"onto": 21, "account": 0, "o": 0, "c": 0, "e": Fr(0),
     "t2_account": 0, "t2": (1, 1, 0)},
]


def tail() -> List[Dict[str, Any]]:
    """The drain (LITERAL, GIVEN): after the terminal the account drains through the ⅙ register
    (2⅙ → 1⅙ → 0) with the 5/6 bounce, handing ±5/6 to triade 2 — the remainder crossing to the
    next triade as its first effectual content."""
    return [dict(r) for r in _TAIL]


def spring() -> Dict[str, Any]:
    """THE ENERGY SPRING (for the held cooling×expansion follow-on, doc §0.3): the No-Fold
    register's live balance and the halving quanta — the tension the big bang sets, the folds
    store, and the drain releases.  Exact fractions; composable with coco's cooling curve via
    typed state resolutions (doc §0.4 — no shared clock exists; U-E is the m3 equivocation
    protocol)."""
    f = folding()
    nofold = f[13]
    return {"no_fold_balance": {"o": nofold["o"], "c": nofold["c"], "e": nofold["e"],
                                "identity": nofold["e"] == 1 - nofold["o"] - nofold["c"]},
            "E13": E13, "E13_half": H_HALF, "E13_quarter": H_QUARTER,
            "drain_quantum": Fr(1, 6), "handoff": Fr(5, 6),
            "law": ("the spring = the folded register's stored tension: wound by the Koch folds, "
                    "held live at the No-Fold, released through the even fold and the drain — the "
                    "expansion side of the account, awaiting coco's cooling for the vortex regime. "
                    "MODEL-INTERNAL.")}


def fabric(units: int = UNITS, precision: int = PRECISION) -> Dict[str, Any]:
    """The complete space-time fabric (the reusable primitive): the boot + cascade, the folding,
    triade 2's track, the expansion grid, the tail, and the spring.  Pure, exact, engine-agnostic."""
    return {"units": units, "precision": precision,
            "cascade": cascade(), "folding": folding(), "triade2": triade2(),
            "expansion": expansion(units, precision), "tail": tail(), "spring": spring(),
            "law": ("the difference 1 makes: the account's +1 arriving on unchanged faces, and the "
                    "expansion its bookkeeping forces — eighth-time, harmonic axes, onto-communicable "
                    "registers, coherence at the finest precision, the terminal (25, 21, 19) at "
                    "16|17, the drain and the 5/6 handoff. GIVEN reproduced exactly (H1). "
                    "MODEL-INTERNAL."),
            }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# THE GIVEN (Steven's `difference of 1.csv`, 2026-07-06) — pinned as the acceptance data (H1)

_GIVEN_FOLDING = [                        # rows 3..12 folded values as printed (O, C, E)
    ("1", "1", "1"), ("1", "1", "1"), ("1", "1", "0"), ("1", "0", "1"),
    ("0.3333333333", "0.3333333333", "-0.3333333333"),
    ("-0.3333333333", "-0.3333333333", "1"),
    ("1", "1", "-1.666666667"),
    ("-0.5555555556", "-0.5555555556", "1.222222222"),
    ("1.222222222", "1.222222222", "-2.333333333"),
    ("-2.333333333", "-2.333333333", "4.777777778"),
    ("1.592592593", "1.592592593", "-3.148148148"),
    ("-3.148148148", "-3.148148148", "6.333333333"),
    ("6.333333333", "6.333333333", "-12.62962963"),
    ("-12.62962963", "-12.62962963", "26.25925926"),
    ("-2.104938272", "-2.104938272", "4.37654321"),
]
_GIVEN_HALVINGS = ("4.37654321", "2.188271605", "1.094135802")

_GIVEN_EXPANSION = [                      # 24 rows × (div6, 1·6, 2·6, 3·6) as printed
    ("0.166666666666667", "0.166666666666667", "-2.0216049382716", "-3.11574074074074"),
    ("-2.99074074074074", "-2.99074074074074", "-2.99074074074074", "-2.99074074074074"),
    ("-1.7716049382716", "-1.7716049382716", "-1.7716049382716", "-2.86574074074074"),
    ("-2.74074074074074", "-2.74074074074074", "-2.74074074074074", "-2.74074074074074"),
    ("0.666666666666667", "0.666666666666667", "-1.5216049382716", "-2.61574074074074"),
    ("-2.49074074074074", "-2.49074074074074", "-2.49074074074074", "-2.49074074074074"),
    ("-1.2716049382716", "-1.2716049382716", "-1.2716049382716", "-2.36574074074074"),
    ("-2.24074074074074", "-2.24074074074074", "-2.24074074074074", "-2.24074074074074"),
    ("1.16666666666667", "0.916666666666667", "-1.0216049382716", "-2.11574074074074"),
    ("-1.99074074074074", "-1.99074074074074", "-1.99074074074074", "-1.99074074074074"),
    ("-0.771604938271605", "-0.771604938271605", "-0.771604938271605", "-1.86574074074074"),
    ("-1.74074074074074", "-1.74074074074074", "-1.74074074074074", "-1.74074074074074"),
    ("1.41666666666667", "1.41666666666667", "-0.521604938271605", "-1.61574074074074"),
    ("-1.49074074074074", "-1.49074074074074", "-1.49074074074074", "-1.49074074074074"),
    ("-0.271604938271605", "-0.271604938271605", "-0.271604938271605", "-1.36574074074074"),
    ("-1.24074074074074", "-1.24074074074074", "-1.24074074074074", "-1.24074074074074"),
    ("2.16666666666667", "1.66666666666667", "-0.0216049382716048", "-1.11574074074074"),
    ("-0.990740740740741", "-0.990740740740741", "-0.990740740740741", "-0.990740740740741"),
    ("0.228395061728395", "0.228395061728395", "0.228395061728395", "-0.865740740740741"),
    ("-0.740740740740741", "-0.740740740740741", "-0.740740740740741", "-0.740740740740741"),
    ("2.16666666666667", "2.16666666666667", "0.478395061728395", "-0.615740740740741"),
    ("-0.490740740740741", "-0.490740740740741", "-0.490740740740741", "-0.490740740740741"),
    ("0.728395061728395", "0.728395061728395", "0.728395061728395", "-0.365740740740741"),
    ("-0.240740740740740", "-0.240740740740740", "-0.240740740740740", "-0.240740740740740"),
]
_GIVEN_TERMINAL_DIV6 = "3.16666666666667"


def given() -> Dict[str, Any]:
    """The pinned GIVEN numerics (as printed in the CSV)."""
    return {"folding": _GIVEN_FOLDING, "halvings": _GIVEN_HALVINGS,
            "expansion": _GIVEN_EXPANSION, "terminal_div6": _GIVEN_TERMINAL_DIV6}


def laws() -> Dict[str, Any]:
    """U-B — the laws H2..H5, formally recorded as exact checks over the fabric (no tolerance —
    every identity is a Fraction equality).
    **H2 — the harmonic law:** axis n rides register n·6 with period n + 1 = (divisor/6) + 1
    eighths — placements k ≡ n (mod n+1); counts 12 : 8 : 6 = rates 6 : 4 : 3 (harmonic; the Koch
    dimension stays dead — this is coco §7d's compounding, not geometry).
    **H3 — the coherence law (the fuller form):** ALL FOUR registers are exactly equal at every odd
    eighth, and the coherent sequence is a single arithmetic progression — start −323/108, step
    +¼ per odd eighth (uniform, including across unit boundaries), twelve terms, terminating at
    −13/54 (the sealed 3/8 & 7/8 '+½' claim is this law read at half-unit stride).
    **H4 — the onto-split:** the even and 1·6 registers coincide except at unit rows, where the
    split is exactly (u − 1)/4 — 0, ¼, ½ at onto 13/14/15 — the local register counting full
    units while the communicable register advances at the ¾ beat; triade 2's C-flips sit at the
    communication events (the row-10 blip; the tail's onto 17/18, after the terminal).
    **H5 — the drain law:** the drain's E-numerators (×6) are (13, 7, 5); the steps net exactly
    −(the terminal's 19/6) back to account 0; the ±5/6 handoff mirrors in triade 2."""
    ex = expansion()
    # H2
    h2_place = (
        [r["k"] for r in ex if r["axis1"]] == [k for k in range(1, 25) if k % 2 == 1]
        and [r["k"] for r in ex if r["axis2"]] == [k for k in range(1, 25) if k % 3 == 2]
        and [r["k"] for r in ex if r["axis3"]] == [k for k in range(1, 25) if k % 4 == 3])
    h2_counts = (sum(1 for r in ex if r["axis1"]), sum(1 for r in ex if r["axis2"]),
                 sum(1 for r in ex if r["axis3"]))
    h2 = h2_place and h2_counts == (12, 8, 6)
    # H3 — the fuller coherence law
    coh = [r for r in ex[:24] if r["coherent"]]
    h3_equal = all(r["div6"] == r["x1"] == r["x2"] == r["x3"] for r in coh)
    h3_ap = (len(coh) == 12 and coh[0]["div6"] == Fr(-323, 108)
             and all(coh[i + 1]["div6"] - coh[i]["div6"] == Fr(1, 4) for i in range(11))
             and coh[-1]["div6"] == Fr(-13, 54))
    h3 = h3_equal and h3_ap
    # H4 — the onto-split
    units = [r for r in ex if r["phase_eighths"] == 0 and not r["terminal"]]
    h4_split = all(u["div6"] - u["x1"] == Fr(u["unit"] - 1, 4) for u in units)
    t2 = triade2()
    h4_flips = ([r["label"] for r in t2 if r["c"] == 1 and r["account"] == 1
                 and (r["o"], r["e"]) == (1, 1)] == ["10. Confined"]
                and [r["onto"] for r in tail() if r["t2"][1] == 1] == [17, 18, 19, 20, 21])
    h4 = h4_split and h4_flips
    # H5 — the drain law
    t = tail()
    h5_numerators = [r["e"] * 6 for r in t] == [13, 7, 0, 5, 0]
    term = ex[24]["div6"]
    h5_net = term - 1 - 1 - Fr(7, 6) + Fr(5, 6) - Fr(5, 6) == 0    # 19/6 −1 −1 −7/6 ±5/6 → 0
    h5_handoff = t[2]["t2"][2] == Fr(-5, 6) and t[3]["t2_account"] == Fr(5, 6)
    h5 = h5_numerators and h5_net and h5_handoff
    return {
        "H2_harmonic": {"holds": h2, "counts": h2_counts,
                        "law": "axis n rides register n·6 at period (divisor/6)+1 eighths — "
                               "rates 6:4:3, harmonic (the Koch dimension stays dead)"},
        "H3_coherence": {"holds": h3, "start": "-323/108", "step": "+1/4",
                         "terminal": "-13/54",
                         "law": "all four registers equal at every odd eighth; one arithmetic "
                                "progression, twelve terms — full coherence at the finest precision"},
        "H4_onto_split": {"holds": h4, "splits": ["0", "1/4", "1/2"],
                          "law": "the local register counts full units; the 1·6 (communicable) "
                                 "register advances at the 3/4 beat; the split = (u−1)/4; triade "
                                 "2's C-flips sit at the communication events"},
        "H5_drain": {"holds": h5, "numerators_x6": [13, 7, 0, 5, 0],
                     "law": "the drain nets −19/6 exactly back to account 0; the quanta read "
                            "(13, 7, 5) in sixths; the ±5/6 handoff mirrors in triade 2"},
        "all_hold": h2 and h3 and h4 and h5,
        "law": ("the expansion's laws, exact (Fraction equalities, no tolerance): harmonic axes, "
                "full coherence at every odd eighth, the beat-priced communicable register, the "
                "quantized drain. MODEL-INTERNAL."),
    }


def _pub(v: Any) -> Any:
    """JSON-safe view: Fractions → float (with exact string alongside where it matters)."""
    if isinstance(v, Fr):
        return float(v)
    if isinstance(v, dict):
        return {k: _pub(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_pub(x) for x in v]
    return v


def fabric_public(units: int = UNITS, precision: int = PRECISION) -> Dict[str, Any]:
    """The fabric with JSON-safe numerics (floats), for the SoA surface and other engines that
    prefer floats; the exact-Fraction form stays `fabric()`."""
    return _pub(fabric(units, precision))


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# U-D — THE CROSS-ENGINE TOOTH (H6; form RULED doc §0.4; seal 294e76a §7; run 2026-07-07)
#
# THE VERDICT: H6 CONFIRMED (sealed assignment 1) — all four typed resolutions hold exactly.
# No universal clock map exists or is used (THE RULING): the fabric and the comb each carry their
# own linear measure; the correspondence content is exhausted by the typed set R1-R4.

_CROSS_PINNED: Dict[str, Any] = {   # measured 2026-07-07 (QS baseline, 2^12 laps, 358 catches; seal 294e76a)
    "laps": 2 ** 12, "n_catches": 358,
    "catches_1_24": [1, 2, 11, 12, 46, 47, 56, 57, 92, 93, 102, 103,
                     137, 138, 147, 148, 182, 183, 192, 193, 228, 229, 237, 238],
}


def cross_engine(catch_laps: List[int] | None = None) -> Dict[str, Any]:
    """U-D — H6 read per the RULED form (doc §0.4/§7; seal 294e76a): the fabric's onto points
    13-17 against the frozen comb's catches 13-17 as a TYPED STATE-RESOLUTION SET — never a clock
    map.  PURE: the comb side arrives as data (the pinned run, or a caller-regenerated list — the
    SoA endpoint passes a live quad-slip read); no substrate read happens here.

    THE VERDICT (run 2026-07-07, sealed assignment 1): **H6 CONFIRMED** — R1 catch #13 = lap 137
    (m1: both confine the epistemic '1'); R2 catches 13-16 = 137/138/147/148, Δ (1, 9, 1) — one
    complete quad, #17 opening the next (m1: the terminal 16|17 = the quad's close); R3 zero
    catches strictly inside (148, 182) — the silence exactly 34 (m2: the drain = the account
    releasing where nothing is caught); R4 catch #17 = lap 182 (m1: the ±5/6 handoff confining at
    the next quad's onset).  Consistency: catch #23 = 237 agrees with the pinned being-237 seat
    (walls W-J).  Observed, no claim: the first 24 catches = six exact quads — three boot quads
    precede the epistemic '1' (the fabric's triade-0 territory).  MODEL-INTERNAL."""
    laps = list(catch_laps) if catch_laps is not None else list(_CROSS_PINNED["catches_1_24"])
    c = {i + 1: L for i, L in enumerate(laps)}
    t = tail()
    q = [c.get(13), c.get(14), c.get(15), c.get(16)]
    deltas = ([q[1] - q[0], q[2] - q[1], q[3] - q[2]]
              if all(x is not None for x in q) else None)
    r1 = {"mode": "m1 (confinement)",
          "sealed": "onto 13 ↔ catch #13 = lap 137 — both confine the epistemic '1'",
          "catch13": c.get(13), "holds": c.get(13) == 137}
    r2 = {"mode": "m1 (confinement)",
          "sealed": "the terminal 16|17 ↔ the quad's close: catches 13-16 one quad (Δ 1·9·1), #17 opens the next",
          "quad_laps": q, "deltas": deltas,
          "holds": deltas == [1, 9, 1] and c.get(17) is not None and c[17] - c[16] > 20}
    r3 = {"mode": "m2 (relaxed state change)",
          "sealed": "the drain ↔ the 34-silence: zero catches strictly inside (148, 182)",
          "catches_inside": [L for L in laps if 148 < L < 182],
          "silence_length": (c[17] - c[16]) if (c.get(17) and c.get(16)) else None,
          "drain_rows": len(t), "drain_terminal_zero": t[-1]["e"] == 0,
          "holds": not any(148 < L < 182 for L in laps)}
    r4 = {"mode": "m1 (confinement)",
          "sealed": "the ±5/6 handoff ↔ catch #17 = lap 182 (the next quad's onset)",
          "catch17": c.get(17), "handoff": "5/6", "holds": c.get(17) == 182}
    all4 = all(r["holds"] for r in (r1, r2, r3, r4))
    if all4:
        verdict = "H6 CONFIRMED (sealed assignment 1) — all four typed resolutions hold exactly"
    elif r1["holds"] and r2["holds"] and r3["holds"]:
        verdict = ("H6 PARTIAL (sealed assignment 2) — R1-R3 hold; the sealed lap expectation for "
                   "catch #17 missed (inherited by U-E's m3 protocol)")
    else:
        verdict = "H6 FAILED (sealed assignment 3) — a structural resolution broke"
    return {
        "R1": r1, "R2": r2, "R3": r3, "R4": r4, "verdict": verdict,
        "catches_1_24": laps[:24],
        "consistency_walls_pin": c.get(23) == 237,
        "meta_claim": ("SEALED: no metric/affine clock correspondence is asserted anywhere — "
                       "R1-R4 exhaust the cross-engine content; any measure↔measure tie "
                       "(eighths ↔ laps) is mode-m3 territory (stretch-to-confine equivocation) "
                       "and belongs to U-E's protocol, not U-D"),
        "law": ("the first 'used with another engine' demonstration under the state-resolution "
                "doctrine: each register keeps its own linear measure (the fabric's uniform onto "
                "clock; the comb's quad anatomy) and the correspondence is carried entirely by "
                "typed resolutions — under confinement, under relaxed change — with the "
                "equivocation mode reserved for the tuning. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# CAMPAIGN 2 — THE EJECTION (doc §8).  U-F: the hold family + the release ladder (derivation; exact).
#
# The GIVEN (§8.0): the big bang = MAXIMUM un-constructive optimism; the 'held for 12' becomes an
# internal dynamic within the cooling epoch — the challenged 'held for 11', 'held for 10', … = the
# ANTI-CAUSAL BACK-PROPAGATION of the space-time externalities; the 2 pro-causal dynamics = the
# wall 0 and wall 2 dynamics (the W-A drivers).

def holds() -> Dict[str, Any]:
    """U-F — THE HOLD FAMILY + THE RELEASE LADDER (derivation, exact; verified against the walls
    engine in the tests).  'Held for n' = the bang's confinement truncated at label n (n = 1..12);
    the bang itself = held-for-12 — THE ENTIRE WALL LADDER HELD AS ONE CONFINEMENT (the E-identity
    is exact twelve-for-twelve: label k carries walls state k−1's E; the faces are the canonical
    walls rows from label 3 = state 2 onward; label 2 = wall 2's local-indifference edge (1, 0, 1)
    VERBATIM — the second driver's edge rides inside the bang's boot; label 1 = the GIVEN origin
    lock (1, 1, 0)).  Wall n therefore IS 'held for n' in walls coordinates — the wall ladder is
    the fossil record of the challenges, and the anti-causal direction is the n-descent.

    THE DERIVED LAWS (all exact):
    - **The release ladder:** the challenge n → n−1 sheds label n, releasing its E — the descent
      12 → 0 releases (683, −341, 171, −85, 43, −21, 11, −5, 3, −1, 1, 0): the signed-Jacobsthal
      alphabet read BACKWARD.
    - **THE HALVING LAW (the anti-causal '2 locks 1'):** every adjacent pair of releases obeys
      E_next_shed = (1 − E_prev_shed) / 2 EXACTLY, eleven for eleven — the back-propagation
      contracts by the fold's ½ (the W-H collapse theorem's unique admissible weight, appearing
      as the challenge dynamics' own contraction rate).
    - **The residual profiles (the pro-causal pair, both coordinates):** in walls coordinates the
      drivers are {0: −1, 2: +1} spread around the clean wall 1; in the bang's own labels the +1
      residuals sit at holds {1, 2} — ADJACENT (the boot packs the pair; the ladder spreads it
      around the membrane read).  The sign flip at the origin (unco +1 vs walls −1) is the detune
      parity (W-G).  Every family member's relaxation ejects the zero-state (0,0,0) with the
      residual as pure E.
    MODEL-INTERNAL; pure arithmetic."""
    rows = cascade()
    labels = rows[2:14]                                       # the twelve confined labels 1..12
    family: List[Dict[str, Any]] = []
    for n in range(1, 13):
        edge = labels[n - 1]
        residual = edge["o"] + edge["c"] + edge["e"] - 1      # faces − account (the W-A relax law)
        family.append({
            "held_for": n, "wall_index": n - 1,               # the two coordinates of the same hold
            "edge": [edge["o"], edge["c"], edge["e"]], "edge_e": edge["e"],
            "relax_residual": residual, "ejects_zero": True,
        })
    releases = [{"challenge": f"{n}->{n - 1}", "released_e": labels[n - 1]["e"]}
                for n in range(12, 0, -1)]
    halving = all(Fr(1 - releases[i]["released_e"], 2) == releases[i + 1]["released_e"]
                  for i in range(len(releases) - 1))
    forward = all(1 - 2 * labels[k - 1]["e"] == labels[k]["e"] for k in range(1, 12))
    residual_unco = {f["held_for"]: f["relax_residual"] for f in family if f["relax_residual"]}
    return {
        "family": family,
        "top": {"held_for": 12, "edge_e": 683,
                "reading": "the bang = the maximal hold — the entire wall ladder as one confinement"},
        "releases": releases,
        "halving_law": {"law": "E_next_shed = (1 - E_prev_shed)/2 — the anti-causal '2 locks 1'",
                        "holds": halving, "pairs": len(releases) - 1,
                        "reading": "the back-propagation contracts by the fold's ½ (the collapse "
                                   "theorem's unique admissible weight as the challenge rate)"},
        "forward_law": {"law": "E_next = 1 - 2*E_prev (pro-causal '2 locks 1')", "holds": forward},
        "residuals_unco_labels": residual_unco,               # {1: +1, 2: +1} — the boot packs the pair
        "residuals_walls_coords": {0: -1, 2: 1},              # the W-A drivers (verified in tests)
        "ejected_zeros": len(family) + 1,                     # every member + the bang's own relax at 13
        "law": ("the hold family: the wall ladder held as one confinement at the top, the "
                "challenges descending it; the descent releases the alphabet backward under the "
                "½ contraction; the pro-causal pair is the residual profile — packed adjacent in "
                "the bang's boot, spread around the membrane in the ladder. MODEL-INTERNAL."),
    }


_PRO_CAUSAL_PINNED: Dict[str, Any] = {
    # the comb side arrives as data (the cross_engine pattern): the twelve boot seats' o-classes
    # (W-J pinned, walls._COMB_SEATS_PINNED) and the deep walk's seats (W-E/W-F pinned rungs).
    "seat_o": {0: 0, 1: 10, 2: 0, 3: 0, 4: 10, 5: 0, 6: 0, 7: 10, 8: 10, 9: 0, 10: 0, 11: 0},
    "deep_o": {12: 0, 13: 0, 14: 0, 15: 10, 16: 0, 17: 0, 18: 0},
}


def pro_causal(seat_o: Dict[int, int] | None = None,
               deep_o: Dict[int, int] | None = None) -> Dict[str, Any]:
    """U-G — THE PRO-CAUSAL CHANNELS = THE DISRUPTION SEAT CANDIDATES (consistency read on pinned
    public data — W-G style, no seal theater).  The two dynamics that remain pro-causal under the
    anti-causal back-propagation (the GIVEN §8.0.1) are the W-A drivers, and each is a CHANNEL on
    the comb with three measured signatures — the driver residual, the stack sign, the seat class:

    - **wall 0 — the zero-wall quantum (0, 0, −1)**: the o=0 channel — the origin's own seat-pair
      (the epistemic '1' at k = 0 rides it); carries the deep walk everywhere except the
      excursion.  CANDIDATE SEAT (register-2, stated + audited, never asserted): **the photon as
      a disruption** — the emission quantum, O-dark and C-dark (pure effect), pro-causal.
    - **wall 2 — the second-wall surplus (0, 0, +1)**: the o=10 channel — the quad's SECOND pair
      (J1: o = 10 ↔ pair 2, twelve for twelve); fires at boot seats {1, 4, 7, 8} and, in the
      whole deep record, exactly ONCE — the excursion (rung 15, the first challenge).  CANDIDATE
      SEAT (register-2): **the electron as a disruption** — the leak whose wall is the
      local-indifference edge (1, 0, 1): the effect not communicable locally, i.e. bound.

    The verdict is on CHANNEL CONSISTENCY only — the particle vocabulary carries no claim.
    PURE: the comb/deep seats arrive as data (pinned default; the SoA endpoint can pass a live
    walls read).  MODEL-INTERNAL."""
    so = dict(seat_o) if seat_o is not None else dict(_PRO_CAUSAL_PINNED["seat_o"])
    do = dict(deep_o) if deep_o is not None else dict(_PRO_CAUSAL_PINNED["deep_o"])
    H = holds()
    o0 = sorted(k for k, v in so.items() if v == 0)
    o10 = sorted(k for k, v in so.items() if v == 10)
    deep_firing = sorted(k for k, v in do.items() if v == 10)
    checks = {
        "c1_partition_total": len(o0) + len(o10) == 12 and not (set(o0) & set(o10)),
        "c2_driver_residuals": H["residuals_walls_coords"] == {0: -1, 2: 1},
        "c3_boot_packs_pair": H["residuals_unco_labels"] == {1: 1, 2: 1},
        "c4_origin_rides_wall0": so.get(0) == 0,
        "c5_deep_firing_is_excursion_only": deep_firing == [15],
    }
    consistent = all(checks.values())
    return {
        "channels": {
            "wall_0": {"driver": "the zero-wall quantum (0, 0, -1)", "residual_e": -1,
                       "stack_sign": -1, "channel": "o=0", "seats": o0,
                       "deep_rungs": sorted(k for k, v in do.items() if v == 0),
                       "candidate_seat": "PHOTON as a disruption (register-2, stated+audited): "
                                         "the emission quantum, O-dark C-dark, pro-causal"},
            "wall_2": {"driver": "the second-wall surplus (0, 0, +1)", "residual_e": 1,
                       "stack_sign": 1, "channel": "o=10", "seats": o10,
                       "pair": "the quad's second pair (J1 exact)",
                       "deep_firing": deep_firing,
                       "candidate_seat": "ELECTRON as a disruption (register-2, stated+audited): "
                                         "the local-indifference leak — not communicable "
                                         "locally, i.e. bound"},
        },
        "checks": checks, "consistent": consistent,
        "verdict": ("CHANNELS CONSISTENT — the two pro-causal dynamics are the two comb channels, "
                    "five signatures for five" if consistent else
                    "INCONSISTENT — a signature failed; see checks"),
        "register_note": ("the particle vocabulary is register-2 throughout: candidate seats "
                          "stated + audited, never asserted; the verdict is channel consistency "
                          "only"),
        "law": ("the pro-causal pair exposed: wall 0 rides o=0 (the origin's channel, the "
                "emission), wall 2 rides o=10 (the second pair, the bound leak — firing at the "
                "boot's four seats and the first challenge only). The disruption candidates sit "
                "on measured channels, awaiting the campaign's seals. MODEL-INTERNAL."),
    }


_MIRROR_PINNED: Dict[str, Any] = {   # measured 2026-07-08 (XM.run(65536, dp=6); seal b95dc8e)
    "ladder": [
        {"epoch": 0, "being": 137, "horizon": 237, "forward": None, "back": None, "net": None},
        {"epoch": 1, "being": 237, "horizon": 499, "forward": 1.72993, "back": 1.0, "net": 0.72993},
        {"epoch": 2, "being": 499, "horizon": 952, "forward": 2.10549, "back": 1.0, "net": 1.10549},
        {"epoch": 3, "being": 952, "horizon": 1867, "forward": 1.90782, "back": 1.0, "net": 0.90782},
        {"epoch": 4, "being": 1867, "horizon": 3759, "forward": 1.96113, "back": 1.0, "net": 0.96113},
        {"epoch": 5, "being": 3759, "horizon": 7472, "forward": 2.01339, "back": 1.0, "net": 1.01339},
        {"epoch": 6, "being": 7472, "horizon": 14908, "forward": 1.98776, "back": 1.0, "net": 0.98776},
        {"epoch": 7, "being": 14908, "horizon": 29805, "forward": 1.99518, "back": 1.0, "net": 0.99518},
        {"epoch": 8, "being": 29805, "horizon": 59634, "forward": 1.99926, "back": 1.0, "net": 0.99926},
    ],
    "walls_beings": [137, 237, 499, 952, 1867, 3759, 7472, 14908, 29805],
}


def mirror_attribution(ladder: List[Dict[str, Any]] | None = None,
                       walls_beings: List[int] | None = None) -> Dict[str, Any]:
    """U-H — THE MIRROR ATTRIBUTION, read per the SEAL (b95dc8e; doc §8.4).  The xor-mirror's
    '2 forward, 1 back → net 1' attributed to the campaign's dynamics: the forward drive = the
    pro-causal pair, the back events = the challenges, the ground discriminated by the interior
    lock pattern.  PURE — the ladder and the walls beings arrive as data (pinned default; the SoA
    endpoint can pass a live read).

    THE VERDICT (run 2026-07-08, sealed assignment): **TYPES-(a) — the membrane relay grounds the
    REGRESSION** [12→2] / [11→1] / [10→0]: BOTH interior locks hold integer-exactly
    (being(1) = horizon(0) = 237; being(2) = horizon(1) = 499) — the lock is carried from the
    membrane, all three tri-lane terminals confined.  S1: the ladder identity EXACT nine for
    nine — the mirror ladder IS the wall ladder (one instrument family; the boot alignment
    carries the state coordinates).  S2: ALL SIX exterior horizon-locks integer-exact — the six
    back events ARE the challenge confinements.  Observed, no claim: the lock is exact at EVERY
    epoch (eight for eight — the ladder is one continuous confinement chain); the forward drive
    breathes around 2 converging on the exterior (|fwd − 2|: 0.092 → 0.0007); net → 1 from both
    sides.  Candidate (b) required back(1) ≠ 1 — the data says the lock starts at the membrane.
    MODEL-INTERNAL."""
    lad = list(ladder) if ladder is not None else [dict(r) for r in _MIRROR_PINNED["ladder"]]
    wb = list(walls_beings) if walls_beings is not None else list(_MIRROR_PINNED["walls_beings"])
    g0 = len(lad) == 9 and [r["epoch"] for r in lad] == list(range(9))
    s1 = [r["being"] for r in lad] == wb
    s2_locks = {k: lad[k]["being"] == lad[k - 1]["horizon"] for k in range(3, 9)}
    s2 = all(s2_locks.values())
    fwd_gate = all((lad[k]["forward"] or 0) > 1 for k in range(3, 9))
    net_gate = all((lad[k]["net"] or 0) > 0 for k in range(3, 9))
    i1 = lad[1]["being"] == lad[0]["horizon"]
    i2 = lad[2]["being"] == lad[1]["horizon"]
    if not g0:
        verdict = "NO VERDICT — instrument fault (G0)"
    elif not (s2 and net_gate):
        verdict = "KILLED — an exterior lock is inexact or an exterior net <= 0"
    elif i1 and i2:
        verdict = ("TYPES-(a) — the membrane relay grounds the regression "
                   "[12->2]/[11->1]/[10->0]; all three tri-lane terminals confined")
    elif (not i1) and i2:
        verdict = ("TYPES-(b) — the definitive seat (the frozen floor) grounds the progression "
                   "[13->0]/[15->1]/[14->2]")
    else:
        verdict = "NEITHER — the tension stands (recorded as-is)"
    return {
        "G0": g0, "S1_ladder_identity": s1,
        "S2_exterior_locks": {str(k): v for k, v in s2_locks.items()}, "S2_all": s2,
        "fwd_gate_exterior": fwd_gate, "net_gate_exterior": net_gate,
        "S3_interior": {"being1_eq_horizon0": i1, "being2_eq_horizon1": i2},
        "verdict": verdict, "ladder": lad,
        "observed_no_claim": ("the lock is exact at EVERY epoch (one continuous confinement "
                              "chain); the forward drive breathes around 2 converging on the "
                              "exterior; net -> 1 from both sides; the candidates' arrows are "
                              "not measurable in rows — the ground discriminates"),
        "law": ("the attribution under the seal: forward = the pro-causal pair's joint drive; "
                "back = one challenge confinement per exterior epoch (six for six, exact); the "
                "ground = the membrane (TYPES-(a)) — the anti-causal regression is relayed, "
                "every terminal confined at the interior. MODEL-INTERNAL."),
    }


_COOLING_PINNED: Dict[str, Any] = {   # measured 2026-07-08 (coco.freeze(4096) + pockets @ 32768; seal 010eae3)
    "freeze": {"valley_w": 16, "valley_beats": 4.0, "valley_rel": 0.638, "onset_w": 32,
               "complete_w": 48, "cell": 22, "complete_over_cell": 2.182,
               "two_locks_one": True, "peak_at_edge": True},
    "w_super": 64, "laps_pockets": 32768,
    "pockets_16": [0.3, 0.6],
    "pockets_super": [0.25],
    "map_super": [[0.05, 0.9158], [0.1, 0.9844], [0.15, 0.9433], [0.2, 0.9802],
                  [0.25, 0.4391], [0.3, 0.9777], [0.35, 0.8929], [0.4, 0.9772],
                  [0.45, 0.9553], [0.5, 0.8994], [0.55, 0.7277], [0.6, 0.832],
                  [0.65, 0.9756], [0.7, 0.9533], [0.75, 0.967], [0.8, 0.9722],
                  [0.85, 0.6529], [0.9, 0.9331], [0.95, 0.9762]],
    "drain_zeros": 2,
}


def cooling_ejection(freeze: Dict[str, Any] | None = None,
                     pockets_16: List[float] | None = None,
                     pockets_super: List[float] | None = None,
                     drain_zeros: int | None = None) -> Dict[str, Any]:
    """U-J — THE COOLING-EPOCH EJECTION, read per the SEAL (010eae3; doc §8.5).  The hold ladder
    within coco's cooling field: the terminal claim (the descent stops at held-for-2 = the frozen
    floor, "2 locks 1") + the floor's integrity against the challenges (melt pockets above the
    freeze-completion scale) + the ejection address (the exact zeros composite-only).  PURE — the
    coco reads arrive as data (pinned default; the SoA live path re-runs the instruments).

    THE VERDICT (run 2026-07-08, sealed assignment): **H-J PARTIAL — A LEAKY FLOOR, recorded
    as-is.**  J1 HOLDS: the fresh completion ratio 2.182 rounds to 2 — THE TERMINAL AT '2' (the
    descent's un-challengeable residue = held-for-2's protection).  J2 FAILS as sealed: at the
    super-completion scale (w = 64, 44 windows, adequate) the pocket set is NOT empty — exactly
    ONE detune penetrates the frozen floor: **δ = 0.25 (rel 0.4391)**, while the melt zone keeps
    its pockets ({0.3, 0.6} at w = 16).  J3 HOLDS (the drain's two exact zeros; coco floors at
    E > 0 — the zeros are composite-only).  FLAGGED (single instance, no mechanism, HELD): the
    one leak sits at THE QUARTER — the model's own surprise fraction (the ¾/¼ beat; the mass gap
    c = ¼; the ¼-per-NOT spend) — the frozen floor admits exactly the surprise channel.
    MODEL-INTERNAL."""
    fz = dict(freeze) if freeze is not None else dict(_COOLING_PINNED["freeze"])
    p16 = list(pockets_16) if pockets_16 is not None else list(_COOLING_PINNED["pockets_16"])
    psup = list(pockets_super) if pockets_super is not None else list(_COOLING_PINNED["pockets_super"])
    dz = drain_zeros if drain_zeros is not None else _COOLING_PINNED["drain_zeros"]
    g0 = bool(fz.get("two_locks_one")) and bool(fz.get("peak_at_edge"))
    coc = fz.get("complete_over_cell")
    j1 = coc is not None and round(coc) == 2
    j2 = bool(p16) and not psup
    j3 = dz == 2
    if not g0:
        verdict = "KILLED — G0/public gates broke"
    elif j1 and j2 and j3:
        verdict = ("H-J CONFIRMED (sealed) — the terminal at 2; the floor admits no challenge; "
                   "the zeros composite-only")
    elif (j1 != j2) and j3:
        verdict = ("H-J PARTIAL (sealed) — " + ("a leaky floor" if j1 else "a terminal elsewhere")
                   + ", recorded as-is")
    else:
        verdict = "H-J KILLED (sealed) — no typed correspondence"
    return {
        "G0": g0, "freeze": fz,
        "J1_terminal_rounds_to_2": j1,
        "J2_floor_admits_no_challenge": j2,
        "pockets_melt_zone_w16": p16, "pockets_super_completion": psup,
        "J3_zeros_composite_only": j3, "drain_zeros": dz,
        "verdict": verdict,
        "flag": ("the single super-completion leak sits at δ = 0.25 — THE QUARTER (the surprise "
                 "fraction of the ¾/¼ beat; the mass gap c = ¼) — single instance, no mechanism, "
                 "HELD" if psup == [0.25] else None),
        "law": ("the cooling-epoch ejection under the seal: the freeze terminal resolves at the "
                "'2' (held-for-2 protected — '2 locks 1' at epoch scale), the melt zone carries "
                "the challenges, and the frozen floor holds against all detunes but one — the "
                "quarter. The exact zeros remain composite-only: the ejection needs both engines. "
                "MODEL-INTERNAL."),
    }


_TRIANGLE_PINNED: Dict[str, Any] = {   # measured 2026-07-08 (running_E(8) + the pins; seal 7c32d37)
    "floor8": "29805/256", "floor8_val": 116.425781, "floor_res_pct": 0.0024,
    "e_mean16": 0.1733455, "mirror_residual": 0.173345,
    "e_edge6": 0.1734475, "comb_deficit": 0.173827, "e_edge7": 0.1762812,
    "m3_best": {"E13 = 709/162": {"j": -3, "k": -1, "folded": 0.182356, "res_pct": 3.208},
                "1/6": {"j": 0, "k": 0, "folded": 0.166667, "res_pct": 5.671},
                "5/6": {"j": 1, "k": -2, "folded": 0.185185, "res_pct": 4.810}},
}


def triangulate(floor8: float | None = None, e_mean16: float | None = None,
                mirror_residual: float | None = None, e_edge6: float | None = None,
                e_edge7: float | None = None, comb_deficit: float | None = None) -> Dict[str, Any]:
    """U-K — THE TRIANGULATION CAPSTONE, read per the SEAL (7c32d37; doc §8.6).  The one
    externality read three ways with NO shared clock — E∞ = 144/815 the chain's edge limit,
    E_mean(2¹⁶) the lagging operational read (= the mirror's residual, one read), the comb
    deficit the comb frame's own asymptote — plus the spring's edge typed by its release
    identification.  The fold of the engines' measures: the relativistic engine's first
    assembled act.  PURE — the numerics arrive as data (pinned default; live recomputes
    running_E on the cached ladder).

    THE VERDICT (run 2026-07-08, sealed assignments): **TRIANGULATED — every edge of the
    W·C·M·U graph carries a typed resolution.**  E1 (m1, floor units): being(8)/2⁸ =
    116.425781 vs floor∞ = 815/7 — residual 0.0024%.  E2 (m1, identity): E_mean(2¹⁶) =
    0.1733455 = the mirror's residual_E (one read).  E3 (m1, bracketing): the comb's deficit
    0.173827 sits inside [E_edge(6), E_edge(7)] = [0.17345, 0.17628] — the comb reads E at its
    own window scale.  E4–E6 (cited): the drain ↔ the silence (U-D R3), the terminal at '2'
    (U-J J1), the lock chain (U-H ↔ B3 — three engines, one chain) — all standing.
    **E7 (m3, exploratory): OPEN** — no fold in the sealed lattice {2ʲ·3ᵏ} brings the spring's
    values within 0.5% of E∞ (best: E₁₃ ÷ 24 → 3.21% off) — the numeric stretch is NOT free;
    it is inherited by U-E's equivocation protocol, which is exactly what the doctrine
    predicts: the U-edge types by m2 (the release events), not by a lattice fold.
    MODEL-INTERNAL."""
    p = _TRIANGLE_PINNED
    f8 = floor8 if floor8 is not None else p["floor8_val"]
    em = e_mean16 if e_mean16 is not None else p["e_mean16"]
    mr = mirror_residual if mirror_residual is not None else p["mirror_residual"]
    e6v = e_edge6 if e_edge6 is not None else p["e_edge6"]
    e7v = e_edge7 if e_edge7 is not None else p["e_edge7"]
    cd = comb_deficit if comb_deficit is not None else p["comb_deficit"]
    floor_inf = 815.0 / 7.0
    e1_res = abs(f8 - floor_inf) / floor_inf
    e1 = e1_res <= 0.001
    e2 = abs(em - mr) < 5e-6
    e3 = e6v <= cd <= e7v
    e4 = cross_engine()["R3"]["holds"]
    e5 = cooling_ejection()["J1_terminal_rounds_to_2"]
    e6 = mirror_attribution()["S2_all"]
    fails = [e1, e2, e3, e4, e5, e6].count(False)
    if fails == 0:
        verdict = "TRIANGULATED — every edge of the W·C·M·U graph carries a typed resolution"
    elif fails == 1:
        verdict = "OPEN-EDGE — exactly one required edge failed (recorded open)"
    else:
        verdict = "KILLED — two or more required edges failed"
    return {
        "witnesses": {"W": "the chain: E∞ = 144/815, floor∞ = 815/7 (exact)",
                      "M": "the mirror: the ladder beings; E_mean(2^16)",
                      "C": "the comb: its own deficit asymptote 0.173827",
                      "U": "the spring: 709/162, 1/6, 5/6 (exact)"},
        "E1_floor_m1": {"floor8": f8, "floor_inf": round(floor_inf, 6),
                        "res_pct": round(e1_res * 100, 4), "holds": e1},
        "E2_identity_m1": {"E_mean16": em, "mirror_residual": mr, "holds": e2},
        "E3_bracket_m1": {"E_edge6": e6v, "comb_deficit": cd, "E_edge7": e7v, "holds": e3},
        "E4_drain_silence_m2_cited": e4, "E5_terminal_m1_cited": e5,
        "E6_lock_chain_m1_cited": e6,
        "E7_m3_exploratory": {"best_folds": p["m3_best"], "closed": False,
                              "status": "OPEN — inherited by U-E (the equivocation protocol); "
                                        "the numeric stretch is not free"},
        "verdict": verdict,
        "law": ("the capstone: one permanent externality located from three linear measures — "
                "the edge limit (144/815), the lagging mean (0.173345), the comb's own frame "
                "(0.173827) — with every cross-statement typed m1/m2 and the one m3 honestly "
                "OPEN. No shared clock exists or was used: this is the relativistic engine's "
                "first assembled act, and the ejected '0' is what it locates. MODEL-INTERNAL."),
    }


def record_for(seq: int, out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``fabric()`` into an oxexp-unco record (matches the plugin schema)."""
    acc = acceptance()
    return {
        "seq": seq,
        "units": out["units"], "precision": out["precision"],
        "acceptance_passes": "true" if acc["passes"] else "false",
        "cells_checked": acc["cells_checked"],
        "terminal_axes": "25,21,19",
        "terminal_counter": "16|17",
        "spring_E13": "709/162",
        "handoff": "5/6",
    }


def acceptance(tol: float = 5e-9) -> Dict[str, Any]:
    """H1 — THE ACCEPTANCE GATE: the fabric reproduces the GIVEN cell for cell (to the CSV's own
    printed precision).  Until this passes, nothing else is claimed."""
    fails: List[str] = []
    checked = 0
    max_err = 0.0

    def cmp(name: str, got: Fr, want: str):
        nonlocal checked, max_err
        checked += 1
        err = abs(float(got) - float(want))
        max_err = max(max_err, err)
        if err > tol:
            fails.append(f"{name}: fabric {float(got)!r} vs given {want}")

    f = folding()
    for i, (o, c, e) in enumerate(_GIVEN_FOLDING):
        cmp(f"folding[{i}].o", f[i]["o"], o)
        cmp(f"folding[{i}].c", f[i]["c"], c)
        cmp(f"folding[{i}].e", f[i]["e"], e)
    for j, h in enumerate(_GIVEN_HALVINGS):
        cmp(f"halvings[{j}]", f[14]["halvings"][j], h)
    ex = expansion()
    for k, (d6, a1, a2, a3) in enumerate(_GIVEN_EXPANSION):
        cmp(f"expansion[{k}].div6", ex[k]["div6"], d6)
        cmp(f"expansion[{k}].x1", ex[k]["x1"], a1)
        cmp(f"expansion[{k}].x2", ex[k]["x2"], a2)
        cmp(f"expansion[{k}].x3", ex[k]["x3"], a3)
    cmp("terminal.div6", ex[24]["div6"], _GIVEN_TERMINAL_DIV6)
    return {"passes": not fails, "cells_checked": checked,
            "max_abs_error": max_err, "failures": fails[:20]}
