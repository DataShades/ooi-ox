"""
engine.py — the effect-variant instruments (W0 + W1), SELF-CONTAINED inside the contrib folder.
====================================================================================================
CONTRIBUTED EXPERIMENT (starl3n) — not part of OOI canon. Design + hypotheses (stated before
measurement): docs/starl3n-effect-variant-design.md (§§2, 2b, 3, 7). This module is stdlib-only,
deterministic, and imports NOTHING from the core daemons — the given tableaux and geometry are the
contribution's own reference constants; canon values quoted for cross-reference are stated as
constants, never imported.

  W0 — the effect primitive: the two GIVEN configurations analysed exactly (loops, the inverted
       P values, the orthogonal crossings, the x = 5/3 landing, the 99/100 ray intersection, the
       weight-2 necklace, the (1/3)·(3/4) = 1/4 conversion identity).
  W1 — the walled cascade: the (0,1,1) cascade against its own recurrence — the O/C propagation
       (exact), the E-conservation deviations (the boot ledger), the one-state lag, and the DENIED
       05 (the origin's own effectuality row, withheld by the wall).

Register: model-internal readouts of the given constructions; the photon/electron reading and all
physical identifications remain register-2 conjectures of the contributor — held, never claimed.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any, Dict, List, Optional, Tuple

# ── THE GIVEN (Steven, 2026-07-05; the contributor's design doc §§2, 2b, 2c) ───────────────────────
EFFECT_TABLEAU: List[Tuple[int, int, int]] = [
    (0, 1, 1), (1, 1, 0), (0, 0, -1), (-1, -1, 3), (3, 3, -5)]          # states 00..04 — WALLED at 04
ORIGIN_TABLEAU: List[Tuple[int, int, int]] = [
    (0, 0, 0), (0, 0, 1), (0, 0, 1), (-1, -1, 3), (3, 3, -5), (-5, -5, 11)]   # cross-reference
# THE THIRD WALL (part of the "thick present" — GIVEN 2026-07-05): the cascade that RENDERS the
# compact figure (its E column IS the figure's registers +1, 0, +1, −1); walled at 03, axis row 4.
COMPACT_TABLEAU: List[Tuple[int, int, int]] = [
    (0, 0, 1), (1, 0, 0), (0, 0, 1), (1, 1, -1)]
COMPACT_E: List[int] = [1, 0, 1, -1]                                    # the figure's E registers
NECKLACE: List[Tuple[int, int, int]] = [(0, 1, 1), (1, 1, 0), (1, 0, 1)]  # the weight-2 rotations

EFFECT_TRIAD = [(0.0, 0.0), (1.0, 3.0), (5.0, 1.0)]
EFFECT_DYADIC = (5.5, 0.5)
EFFECT_FOOT = (3.15, 0.0)                     # as given; derivation = an open W0 question
EFFECT_RAY_END = (3.0, 2.0)                   # the 2/3 ray
COMPACT_TRIAD = [(0.0, 0.0), (1.0, 3.0), (1.0, 1.0)]
COMPACT_DYADIC = (1.5, 0.5)
COMPACT_PERP_FROM = (1.0, 2.0)

# Canon values quoted for cross-reference only (constants, never imported):
ORIGIN_P = 45.2791                            # the origin comb period (canon, measured/derived)
ORIGIN_DYADIC_SLOPE_DEN = 23                  # origin dyadic slope 1/23


def _loop_metrics(triad: List[Tuple[float, float]], dyadic: Tuple[float, float]) -> Dict[str, Any]:
    """Leg lengths, T (the closed triadic loop), D (the doubled dyadic), and P = D/(D−T)."""
    pts = triad + [triad[0]]
    legs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    T = sum(legs)
    D = 2.0 * math.hypot(dyadic[0], dyadic[1])
    return {"legs": [round(x, 6) for x in legs],
            "legs_squared": [round(x * x, 6) for x in legs],
            "T": round(T, 6), "D": round(D, 6),
            "P": round(D / (D - T), 6) if abs(D - T) > 1e-12 else None,
            "regime_inverted": T > D}


def _effect_config() -> Dict[str, Any]:
    m = _loop_metrics(EFFECT_TRIAD, EFFECT_DYADIC)
    # the orthogonal from (3.15, 0), slope −11, against the dyadic y = x/11 — exact rationals
    xc = Fraction(693, 20) * Fraction(11, 122)            # (11·3.15)·11/122 = 7623/2440
    yc = xc / 11
    # the 2/3 ray (0,0)→(3,2) against the orthogonal — exact
    xr = Fraction(3465, 100) / (Fraction(2, 3) + 11)      # = 297/100
    yr = Fraction(2, 3) * xr                              # = 99/50
    t = xr / 3                                            # = 99/100
    abs_e = sum(abs(r[2]) for r in EFFECT_TABLEAU)
    abs_e_origin = sum(abs(r[2]) for r in ORIGIN_TABLEAU)
    return {
        "tableau": [list(r) for r in EFFECT_TABLEAU], "walled_at": 4,
        "abs_E_sum": abs_e, "abs_E_sum_origin": abs_e_origin,
        "triad": EFFECT_TRIAD, "dyadic": list(EFFECT_DYADIC), "dyadic_slope": "1/11",
        **m,
        "orthogonal": {"foot": list(EFFECT_FOOT), "slope": -11,
                       "crossing": [round(float(xc), 6), round(float(yc), 6)],
                       "crossing_exact": [str(xc), str(yc)],
                       "y3_end_x": round(3.15 - 3.0 / 11.0, 6)},
        "ray": {"end": list(EFFECT_RAY_END), "slope": "2/3",
                "length": round(math.sqrt(13), 6),
                "intersection": [float(xr), float(yr)], "intersection_exact": [str(xr), str(yr)],
                "t_along_ray": float(t), "t_exact": str(t),
                "overshoot": round(math.sqrt(13) / 100.0, 6)},
        "note": "P inverted vs the origin (+%s); the first leg squared = the |E| sum" % ORIGIN_P,
    }


def _compact_config() -> Dict[str, Any]:
    m = _loop_metrics(COMPACT_TRIAD, COMPACT_DYADIC)
    landing = Fraction(5, 3)                              # y = 0 on the ⊥ through (1,2), slope −3
    p_closed = math.sqrt(5) - math.sqrt(10)               # P = √5 − √10 (closed form)
    return {
        "tableau": [list(r) for r in COMPACT_TABLEAU],       # the THIRD WALL (thick present) — given
        "tableau_renders_figure": [r[2] for r in COMPACT_TABLEAU] == COMPACT_E,
        "E_registers": COMPACT_E, "walled_at": 3, "axis_row": 4,
        "abs_E_sum": sum(abs(e) for e in COMPACT_E),
        "triad": COMPACT_TRIAD, "dyadic": list(COMPACT_DYADIC), "dyadic_slope": "1/3",
        **m,
        "orthogonal": {"from_point": list(COMPACT_PERP_FROM), "slope": -3,
                       "crossing": [1.5, 0.5], "crossing_is_endpoint": True,
                       "from_is_vertical_leg_midpoint": True,
                       "landing_x": float(landing), "landing_exact": str(landing),
                       "perp_length": round(math.sqrt(2.5), 6),
                       "perp_equals_dyadic_length": True,
                       "tail_length": round(math.sqrt(10) / 6.0, 6)},
        "P_closed_form": "sqrt(5) - sqrt(10)", "P_closed_value": round(p_closed, 6),
        "D_equals_first_leg": abs(m["D"] - m["legs"][0]) < 1e-9,
        "note": "the perpendicular crossing IS the dyadic endpoint; D = 2*sqrt(2.5) = sqrt(10) exact",
    }


def primitive() -> Dict[str, Any]:
    """W0 — the effect primitive: both GIVEN configurations analysed exactly, plus the necklace and
    the conversion identity. Derived (not recorded)."""
    ident = Fraction(1, 3) * Fraction(3, 4)
    return {
        "effect": _effect_config(),
        "compact": _compact_config(),
        "necklace": {"rotations": [list(r) for r in NECKLACE],
                     "weights": [sum(r) for r in NECKLACE],
                     "reading": "dark (011) -> visible (110) -> boundary (101); constant weight 2",
                     "register": "the photon/electron reading is HELD (register-2) — combinatorics only"},
        "conversion_identity": {"lhs": "E* x present-value = (1/3)(3/4)",
                                "value": float(ident), "exact": str(ident),
                                "equals_quarter": ident == Fraction(1, 4)},
        "slope_ladder_flag": {"denominators": [ORIGIN_DYADIC_SLOPE_DEN, 11, 3],
                              "status": "FLAGGED, HELD — no pattern claimed"},
        "law": ("W0: the two given constructions are exact — both invert the origin's regime "
                "(T > D, P < 0); the compact one closes on its own dyadic endpoint and lands at "
                "x = 5/3. Model-internal; the physical readings stay held. CONTRIBUTED (starl3n) — "
                "not part of OOI canon."),
    }


def _free_run(seed: Tuple[int, int, int], n: int) -> List[Tuple[int, int, int]]:
    """The un-walled recurrence from `seed`: O' = C' = E, E' = 1 − O' − C' (the origin law)."""
    out = [seed]
    for _ in range(n - 1):
        e = out[-1][2]
        out.append((e, e, 1 - 2 * e))
    return out


def cascade(config: str = "effect") -> Dict[str, Any]:
    """W1 — the walled cascade: the GIVEN effect cascade against its own recurrence.

    Measured (all exact integer arithmetic).  config="effect" — THE FOURTH WALL: the O/C
    propagation holds at every state (O_k = C_k = E_{k-1}); the E-conservation deviations form the
    boot ledger (+1, +1, −2, 0, 0 — net ZERO: the boot borrows +2 and repays −2); the row sums
    settle to 1 from state 03; from state 03 the given cascade IS the free one delayed one state;
    the denied next is (−5, −5, 11) — the ORIGIN'S 05 row, withheld.  config="compact" — THE THIRD
    WALL (the thick present; the cascade that renders the compact figure): conservation is EXACT at
    every state (sums 1,1,1,1 — no boot anomaly; every state at the conjecture's own weight 1); the
    O-propagation is exact; the single anomaly is C HELD at state 01 (the held bit MOVES with the
    wall: C at the 3rd, E at the 4th — flagged, held); the E-books are exact everywhere; the denied
    next is (−1, −1, 3) — the ORIGIN'S 03 row.  Both configs are RECORDED."""
    if config == "compact":
        return _cascade_compact()
    if config != "effect":
        raise ValueError("config must be 'effect' or 'compact'")

    given = EFFECT_TABLEAU
    free = _free_run(given[0], len(given))
    oc_prop = all(given[k][0] == given[k][1] == given[k - 1][2] for k in range(1, len(given)))
    devs = [g[2] - (1 - g[0] - g[1]) for g in given]
    sums = [sum(g) for g in given]
    settle = next((k for k in range(len(sums)) if all(s == 1 for s in sums[k:])), None)
    lag_from = next((k for k in range(1, len(given)) if given[k] == free[k - 1]), None)
    lag_holds = lag_from is not None and all(given[k] == free[k - 1]
                                             for k in range(lag_from, len(given)))
    e4 = given[-1][2]
    denied = (e4, e4, 1 - 2 * e4)
    denied_is_origin_05 = list(denied) == list(ORIGIN_TABLEAU[5])
    third_rotation_present = any(tuple(g) == NECKLACE[2] for g in given)

    return {
        "config": "effect", "held": False,
        "given": [list(g) for g in given], "free": [list(f) for f in free],
        "oc_propagation_exact": oc_prop,
        "e_deviations": devs, "net_e_deviation": sum(devs),
        "row_sums": sums, "settle_state": settle,
        "lag_from_state": lag_from, "lag_holds": lag_holds,
        "denied_next": list(denied), "denied_is_origin_05": denied_is_origin_05,
        "denied_origin_row": 5 if denied_is_origin_05 else -1,
        "necklace_walk": {"state_00_is_dark_011": tuple(given[0]) == NECKLACE[0],
                          "state_01_is_visible_110": tuple(given[1]) == NECKLACE[1],
                          "third_rotation_101_present": third_rotation_present,
                          "w6_status": "the 110 -> 101 step is the open W6 test"},
        "verdicts": {
            "W1_boot_ledger": ("the O/C propagation is EXACT at every state; the E-book deviations "
                               "are %s (net %d — the boot borrows +2 and repays −2); the sums "
                               "settle to 1 from state %s" % (devs, sum(devs), settle)),
            "W1_the_wall": ("from state %s the given cascade IS the free recurrence delayed one "
                            "state, and the state the wall denies is %s — the ORIGIN'S 05 row "
                            "(the 11-emergence), withheld: %s"
                            % (lag_from, list(denied), denied_is_origin_05)),
        },
        "law": ("W1: the wall does not change the law — it delays it one state at the boot (the "
                "held beat at E=0) and cuts it before the 11-emergence; the denied next state is "
                "exactly the origin's own 05. Model-internal. CONTRIBUTED (starl3n) — not part of "
                "OOI canon."),
    }


def _cascade_compact() -> Dict[str, Any]:
    """The THIRD WALL run (see cascade())."""
    given = COMPACT_TABLEAU
    sums = [sum(g) for g in given]
    conservation_exact = all(s == 1 for s in sums)
    o_prop = all(given[k][0] == given[k - 1][2] for k in range(1, len(given)))
    c_matches = [given[k][1] == given[k - 1][2] for k in range(1, len(given))]
    c_held_at_01 = (not c_matches[0]) and all(c_matches[1:]) and given[1][1] == 0
    devs = [g[2] - (1 - g[0] - g[1]) for g in given]
    e3 = given[-1][2]
    denied = (e3, e3, 1 - 2 * e3)
    denied_row = next((j for j, o in enumerate(ORIGIN_TABLEAU) if list(denied) == list(o)), -1)
    touch = [(k, j) for k, g in enumerate(given)
             for j, o in enumerate(ORIGIN_TABLEAU) if tuple(g) == tuple(o)]
    return {
        "config": "compact", "held": False,
        "given": [list(g) for g in given],
        "renders_figure": [g[2] for g in given] == COMPACT_E,
        "row_sums": sums, "conservation_exact_everywhere": conservation_exact,
        "settle_state": 0 if conservation_exact else None,
        "o_propagation_exact": o_prop, "c_held_at_01": c_held_at_01,
        "e_deviations": devs, "net_e_deviation": sum(devs),
        "weights_all_one": all(s == 1 for s in sums),
        "denied_next": list(denied), "denied_origin_row": denied_row,
        "denied_is_origin_05": denied_row == 5,
        "origin_touch_points": [list(t) for t in touch],
        "initiation_weight_ladder": {"origin": sum(ORIGIN_TABLEAU[0]),
                                     "third_wall": sum(COMPACT_TABLEAU[0]),
                                     "fourth_wall": sum(EFFECT_TABLEAU[0])},
        "held_bit_flag": ("the held bit MOVES with the wall: the 3rd wall holds C at state 01, "
                          "the 4th holds E at state 01 — FLAGGED, HELD (no mechanism attached)"),
        "verdicts": {
            "W1_third_wall_books": ("conservation is EXACT at every state (sums %s — no boot "
                                    "anomaly; every state at the conjecture's own weight 1); the "
                                    "O-propagation is exact; the single anomaly is C HELD at 01; "
                                    "the E-books are exact everywhere (devs %s)" % (sums, devs)),
            "W1_third_wall_denied": ("the denied next is %s — the ORIGIN'S 0%d row, withheld "
                                     "(the 4th wall denies the origin's 05; the 3rd denies its 03)"
                                     % (list(denied), denied_row)),
        },
        "law": ("W1 (the third wall): the thick present's inner wall keeps perfect books — the "
                "conjecture's 1 conserved at every state — and pays for it with one held C bit at "
                "the boot; what it denies is the origin's own 03. Model-internal. CONTRIBUTED "
                "(starl3n) — not part of OOI canon."),
    }


def record_for(seq: int, out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one recorded cascade run (either config) into the experiment's record schema.
    `lag_from_state` is −1 where the instrument does not apply (the compact/third-wall run)."""
    return {
        "seq": int(seq),
        "config": out.get("config", "effect"),
        "settle_state": int(out["settle_state"]),
        "net_e_deviation": int(out["net_e_deviation"]),
        "lag_from_state": int(out.get("lag_from_state", -1)),
        "denied_next": ",".join(str(x) for x in out["denied_next"]),
        "denied_is_origin_05": "true" if out["denied_is_origin_05"] else "false",
        "denied_origin_row": int(out.get("denied_origin_row", -1)),
    }
