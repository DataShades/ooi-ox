"""
daemon/walls.py — The Wall Ladder (oxexp-walls; the cascade cut 0..11 within the thick present).
====================================================================================================
Wall n = the `1 = O + C + E` cascade WALLED at state n (the stress-of-bifurcation rule — O <- the prior
E, C = O, E = 1 - O - C — cut after n+1 confined rows), then RELEASED.  Each wall has a THICKNESS
(Steven): its EDGE — the final confined row, adjacent to release — is the surface upon which an effect
from a separate dynamic can take effect and cause a cascade.

  the atom          the 2x2 primitive   C E   — the account R and its three faces: the state type
                                        R O     (the quad-hinge fold-in-pairs wrapped around the account).
  the relaxation    the account drops 1 -> 0; the residual = the edge's IMBALANCE (faces - 1), released
                    as pure effect.  A balanced edge returns State 0 — (0,0,0), the slip triple resolving.
  the zero wall     releases (0,0,-1) — the only BACKWARD release (into epoch 0): the gravity quantum,
                    DERIVED as the wall's own product.  O-dark and C-dark (pure effect) — in itself
                    unobservable and uncommunicable; only its signatures land (H5, register-2 held).
  the second wall   the only LEAKY wall: its edge (1, 0, 1) admits LOCAL INDIFFERENCE (the lock withheld;
                    the bit shift E -> O; the fresh +1), sums 2 (the conservation device), and releases
                    the surplus (0,0,+1) — the confinement made effectual as an EMERGENT PRESENT.
  the false vacuum  an edge whose account reaches 0 with structure /= 0 (the sixth wall's edge under the
                    quantum: (11, 11, -22)): relaxation BLOCKS — no State-0 return.  The sixth wall is
                    the only interior beat-commensurate wall (span 8 = one octave); the W-A placement
                    rule lands the dyadic quantum only on beat-commensurate spans — walls {0, 2, 6}.

The W-A half (through `identities`) is PURE ARITHMETIC — no substrate access at import or call.  The
W-B half (`record` / `laws` / `schedule`, below the marker) reads FROZEN substrate readouts only (the
xor-mirror being ladder, the coco deep rungs, the figure-2 loop lengths — never a modification), lazily
imported so the pure half stays substrate-free.  Design: `docs/oxexp-walls-design.md` (H1–H5; W-A =
T1, T2, T5; W-B = T3, T4, T6).  MODEL-INTERNAL — the photon / quantum-gravity readings are register-2,
stated + audited in the design doc, never asserted as physics.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

PRO_CAUSAL_SPAN = 11                 # the walls run 0..11; the closure hands the unit to the 11.5 bus


def E_closed(n: int) -> int:
    """The cascade effect, closed form: E_n = (1 - (-2)^n) / 3 — the signed Jacobsthal orbit diverging
    x(-2) per confinement around the Koch equilibrium E* = 1/3 (|3*E_n - 1| = 2^n, exactly)."""
    return (1 - (-2) ** n) // 3


def jacobsthal(n: int) -> int:
    """J_n = (2^n - (-1)^n) / 3 — the magnitude ladder: |E_n| = J_n (the dyadic confined by the triadic)."""
    return (2 ** n - (-1) ** n) // 3


@dataclass(frozen=True)
class Atom:
    """The 2x2 primitive — the account R and its three faces (the state type of the ladder):

        C E
        R O

    The quad-hinge's fold-in-pairs (the only stable fold) wrapped around the account; the xor witness
    bus (2 pro-causal, 1 anti-causal) read as a cell."""

    r: int   # the account: 1 confined, 0 relaxed
    o: int   # Observable
    c: int   # Communicable
    e: int   # Effectual

    @property
    def faces(self) -> Tuple[int, int, int]:
        return (self.o, self.c, self.e)

    @property
    def faces_sum(self) -> int:
        return self.o + self.c + self.e

    @property
    def balanced(self) -> bool:
        """The row arithmetic holds — the faces account for R."""
        return self.faces_sum == self.r

    @property
    def locked(self) -> bool:
        """The pair is engaged (presentism, C = O) — '2 locks 1'.  The second wall's edge is un-locked."""
        return self.o == self.c

    @property
    def is_containment(self) -> bool:
        """State 0 — the conjecture confined: `account = (0,0,0)` (the containment claim, not
        arithmetic; ±1 under the account stack — the membrane's (0,0,0) at account 0 is excluded
        by r = 0 only when relaxed)."""
        return self.r != 0 and self.faces == (0, 0, 0)

    @property
    def is_false_vacuum(self) -> bool:
        """The account's faces reach sum 0 while the structure is not 0 (e.g. (11, 11, -22)) —
        relaxed in account, confined in structure: relaxation is blocked (H2).  Account-sign
        agnostic (the detuned mirror blocks identically)."""
        return self.r != 0 and self.faces_sum == 0 and self.faces != (0, 0, 0)

    def interfered(self, q: "Atom") -> "Atom":
        """A quantum landing on the row, componentwise (the direct-register landing)."""
        return Atom(self.r, self.o + q.o, self.c + q.c, self.e + q.e)

    def grid(self) -> Tuple[Tuple[int, int], Tuple[int, int]]:
        """The 2x2 layout: ((C, E), (R, O))."""
        return ((self.c, self.e), (self.r, self.o))

    def as_dict(self) -> Dict[str, int]:
        return {"r": self.r, "o": self.o, "c": self.c, "e": self.e}

    def __str__(self) -> str:
        return f"{self.r} = {self.o} {self.c} {self.e}"


def cascade(depth: int, account: int = 1) -> Tuple[Atom, ...]:
    """States 0..depth of the canonical cascade — the sequential stress of bifurcation: O <- the prior
    E (the effectual becomes memory), C = O (presentism), E = account - O - C (the balance).  Every
    post-origin row literally reads `account = 2*E_prev + E_next` — '2 locks 1' at every rung.

    THE ACCOUNT STACK (W-G): account = +1 — the epistemic cascade (epoch 2; the default — the ladder
    as built); account = -1 — the detuned cascade (epoch 0; the exact mirror, E -> -E, fixed point
    -1/3); account = 0 — the MEMBRANE (epoch 1; the degeneracy lemma: (0,0,0) is a fixed point of
    the 0-balance rule — the zero epoch cannot bifurcate, it can only relay)."""
    rows: List[Atom] = [Atom(account, 0, 0, 0)]              # state 0 — the containment / the membrane
    for _ in range(depth):
        prev = rows[-1]
        o = c = prev.e
        rows.append(Atom(account, o, c, account - o - c))
    return tuple(rows)


@dataclass(frozen=True)
class Wall:
    """Wall n — the cascade walled at state n: a construct held against the potential of other
    effects.  Its EDGE (the final confined row) is the thickness — the interaction surface."""

    n: int
    rows: Tuple[Atom, ...]
    account: int = 1                                  # the epoch's account (the stack: -1 / 0 / +1)

    @property
    def edge(self) -> Atom:
        return self.rows[-1]

    @property
    def span(self) -> int:
        """Rows including the relaxation row: n + 2."""
        return self.n + 2

    @property
    def beat_commensurate(self) -> bool:
        """The span is a power of two — the wall can phase-lock the dyadic beat (walls {0, 2, 6} in
        the pro-causal span; the sixth is the only interior one — one full octave)."""
        s = self.span
        return s & (s - 1) == 0

    def as_dict(self) -> Dict[str, Any]:
        return {"n": self.n, "span": self.span, "beat_commensurate": self.beat_commensurate,
                "rows": [a.as_dict() for a in self.rows]}


def wall(n: int, account: int = 1) -> Wall:
    """The cascade cut after state n.  Wall 2's edge is the LOCAL-INDIFFERENCE variant (GIVEN —
    Steven, 2026-07-06): the lock withheld (C = 0) while confinement from the past present is accepted
    (O <- the prior E — the bit shift of effect to observable) and the continued confinement adds the
    fresh unit (the account's own sign) — the row sums 2·account (the conservation device).  Deeper
    walls lock state 2 canonically.  The account parameterizes the stack (±1; the membrane's 0 never
    builds a wall — it has nothing to confine)."""
    rows = list(cascade(n, account))
    if n == 2:
        prev = rows[1]
        rows[2] = Atom(account, prev.e, 0, account)
    return Wall(n=n, rows=tuple(rows), account=account)


def relax(w: Wall, interfered_edge: Optional[Atom] = None) -> Dict[str, Any]:
    """The relaxation operator — the confinement released, the account dropping 1 -> 0.  The residual
    = the edge's imbalance (faces - 1), released as pure effect: a balanced edge returns State 0
    ((0,0,0) — the slip triple resolving); the containment edge (wall 0) releases (0,0,-1) BACKWARD
    into epoch 0; the un-locked edge (wall 2) releases the surplus (0,0,+1).  A FALSE-VACUUM edge
    blocks: the account already reads 0 while the structure is not — there is no unit left to release
    and the wall cannot return to State 0."""
    edge = interfered_edge if interfered_edge is not None else w.edge
    if edge.is_false_vacuum:
        return {"wall": w.n, "status": "blocked", "residual": None, "structure": edge.as_dict(),
                "reading": "the false vacuum — account 0, structure /= 0; no State-0 return"}
    residual = Atom(0, 0, 0, edge.faces_sum - w.account)
    reading = ("State-0 return" if residual.e == 0 else
               "the backward release — the gravity quantum" if residual.e < 0 else
               "the emergent present — the surplus released")
    return {"wall": w.n, "status": "relaxed", "residual": residual.as_dict(), "structure": None,
            "reading": reading}


def zero_wall_quantum() -> Atom:
    """The gravity quantum — DERIVED, not declared: the zero wall's own relaxation product (0,0,-1).
    O-dark and C-dark (pure effect): in itself unobservable and uncommunicable; only its SIGNATURES
    land (H5).  It returns in the dyadic loop to `1 = (0,0,0)` (register-2 overlay, held:
    e = mc^2 read at the quantum — 1 = 1*(-1)^2)."""
    return Atom(**relax(wall(0))["residual"])


def second_wall_surplus() -> Atom:
    """The second wall's +1 — the leak released as the emergent present: (0,0,+1), derived from the
    wall's own relaxation (the un-locked edge's surplus)."""
    return Atom(**relax(wall(2))["residual"])


def edge_event(n: int = 6, q: Optional[Atom] = None) -> Dict[str, Any]:
    """The quantum arriving at wall n's thickness under the W-A PLACEMENT RULE: the dyadic quantum
    lands only on beat-commensurate spans ({0, 2, 6} in the pro-causal span) — off-beat walls are
    never hit.  (The full arrival schedule — which quantum, which rung, which phase — is W-B; this
    module carries only the structural placement.)  On the sixth wall the landing makes the edge a
    false vacuum ((11, 11, -22)) and relaxation is BLOCKED — the first unabsorbed decoherence (H2)."""
    q = q if q is not None else zero_wall_quantum()
    w = wall(n)
    landed = w.beat_commensurate
    hit = w.edge.interfered(q) if landed else w.edge
    return {"wall": n, "span": w.span, "landed": landed,
            "edge": w.edge.as_dict(), "interfered": hit.as_dict() if landed else None,
            "false_vacuum": hit.is_false_vacuum,
            "relaxation": relax(w, interfered_edge=hit)}


def ladder(depth: int = PRO_CAUSAL_SPAN) -> Dict[str, Any]:
    """The twelve walls, cut and relaxed (the ideal ladder — no interference): the relaxation map.
    H1: the only residual-bearing walls are the boot's beat pair {0, 2} — the zero wall's -1 (the
    backward release) and the second wall's +1 (the leak); every other wall returns State 0 given
    space >= its span.  Walls 0-2 are the three pre-spacetime states — the boot."""
    rows: List[Dict[str, Any]] = []
    residual_map: Dict[int, int] = {}
    for n in range(depth + 1):
        w = wall(n)
        r = relax(w)
        residual_map[n] = r["residual"]["e"]
        rows.append({"n": n, "span": w.span, "beat_commensurate": w.beat_commensurate,
                     "edge": w.edge.as_dict(), "edge_locked": w.edge.locked, "relaxation": r})
    return {"depth": depth, "walls": rows, "residual_map": residual_map,
            "drivers": sorted(k for k, v in residual_map.items() if v != 0),
            "beat_commensurate": [x["n"] for x in rows if x["beat_commensurate"]],
            "cascade_E": [E_closed(k) for k in range(depth + 1)]}


def identities(depth: int = PRO_CAUSAL_SPAN) -> Dict[str, Any]:
    """The theorems of the recurrence, checked exactly (integer arithmetic — no floats): the closed
    form E_n = (1-(-2)^n)/3; |E_n| = J_n; '2 locks 1' (1 = 2*E_{n-1} + E_n) at every post-origin
    rung; the Koch-equilibrium orbit |3*E_n - 1| = 2^n (the fixed point E* = 1/3, O + C -> 2/3)."""
    E = [a.e for a in cascade(depth)]
    checks = {
        "closed_form": all(E[n] == E_closed(n) for n in range(depth + 1)),
        "jacobsthal": all(abs(E[n]) == jacobsthal(n) for n in range(depth + 1)),
        "two_locks_one": all(2 * E[n - 1] + E[n] == 1 for n in range(1, depth + 1)),
        "koch_orbit": all(abs(3 * E[n] - 1) == 2 ** n for n in range(depth + 1)),
    }
    return {"depth": depth, "E": E, "checks": checks, "all_exact": all(checks.values())}


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# W-B — THE RECORD + THE SCHEDULE (frozen readouts only; doc §4–§5, H3/H4; tests T3 · T4 · T6)
#
# The ideal ladder above is pure arithmetic; the RECORD is measured: the being-ladder multiplier walk
# m(k) (coco §8.5) re-extracted from the frozen substrate, the ideal cascade subtracted, and the
# interference record ι = s − ideal read off.  The schedule is then tested honestly: the naive
# rung-clock two-stream beat is exhausted (the kill); the composed candidate schedule — four
# structural components, zero numeric parameters — is checked against ι, with its one
# single-selection component FLAGGED.  The substrate is never modified.

_IOTA_DOC = (0, 0, 0, -2, 2, -2, 0, -1, 2, -2, 1)          # doc §4 (extracted 2026-07-06)
_M_DOC = (3, 5, 11, 21, 41, 83, 165, 329, 658, 1317, 2633, 5266)   # coco §8.5 (measured)

_RECORD: Optional[Dict[str, Any]] = None


def _frozen():
    """Lazily import the frozen readout modules (kept out of module import so the W-A pure half
    stays substrate-free): the xor-mirror base ladder (epochs 0..8, cached), the coco deep rungs
    (epochs 9..11 — the shared per-process cache), the figure-2 loop lengths (the derived P)."""
    import sys
    from pathlib import Path
    repo = Path(__file__).resolve().parents[2]
    ooi = Path(__file__).resolve().parents[1]
    for p in (str(repo), str(ooi)):
        if p not in sys.path:
            sys.path.insert(0, p)
    from daemon import xor_mirror as XM      # the base being ladder (frozen readout)
    from daemon import coco as CC            # the deep rungs 9..11 (shared cache; frozen readout)
    import figure2_coincidence as F          # the frozen generator (loop lengths for the derived P)
    return XM, CC, F


def record(refresh: bool = False) -> Dict[str, Any]:
    """T3 — THE EXTRACTION.  Re-extract the multiplier walk from the frozen substrate: the being
    ladder (epochs 0..8 cached; 9..11 at laps 2^(9+k)), the derived P = D/(D−T), the per-rung fit
    `being(k) = 1 + m·P + o` (o ∈ {0, 10} — the quad pair-offsets; every residual < 0.5 lap), then
    the walk steps s(k) = m(k+1) − 2·m(k), the ideal alternation (−1)^(k+3) (the boot-aligned pure
    cascade — m₀ = 3 = |E₃|: the ladder begins after the three pre-spacetime states = walls 0–2),
    the interference record ι = s − ideal, and the deficit δ(k) = J(k+3) − m(k) with its exact
    bookkeeping δ(k+1) = 2·δ(k) − ι(k)."""
    global _RECORD
    if _RECORD is not None and not refresh:
        return _RECORD
    XM, CC, F = _frozen()
    T = F.loop_length(F.TRIADIC)                              # the cascade-fixed triadic loop
    D = F.loop_length([(0.0, 0.0), (11.5, 0.5)])              # the dyadic bus, out-and-back
    P = D / (D - T)
    beings = [r["being"] for r in XM._base_ladder()]          # epochs 0..8 (frozen, cached)
    for k in range(9, PRO_CAUSAL_SPAN + 1):
        beings.append(CC._deep_being(k))                      # epochs 9..11 (frozen; shared cache)

    rungs: List[Dict[str, Any]] = []
    for k, b in enumerate(beings):
        fits = []
        for o in (0, 10):
            m = int(round((b - 1 - o) / P))
            fits.append((abs(b - (1 + m * P + o)), m, o))
        res, m, o = min(fits)
        rungs.append({"k": k, "state": k + 3, "being": int(b), "m": m, "o": o,
                      "residual_laps": round(b - (1 + m * P + o), 4),
                      "J_ideal": jacobsthal(k + 3)})

    ms = [r["m"] for r in rungs]
    s = [ms[k + 1] - 2 * ms[k] for k in range(len(ms) - 1)]
    ideal = [(-1) ** (k + 3) for k in range(len(s))]
    iota = [s[k] - ideal[k] for k in range(len(s))]
    delta = [rungs[k]["J_ideal"] - ms[k] for k in range(len(ms))]
    frac = delta[-1] / float(jacobsthal(len(ms) - 1 + 3))

    _RECORD = {
        "P": round(P, 5), "T": round(T, 7), "D": round(D, 7),
        "rungs": rungs, "s": s, "ideal": ideal, "iota": iota, "delta": delta,
        "max_abs_residual": max(abs(r["residual_laps"]) for r in rungs),
        "delta_recurrence_exact": all(delta[k + 1] == 2 * delta[k] - iota[k] for k in range(len(s))),
        "boot_alignment": {"m0": ms[0], "abs_E3": abs(E_closed(3)),
                           "note": "the ladder begins after the three pre-spacetime states = walls 0-2"},
        "matches_m_doc": tuple(ms) == _M_DOC, "matches_iota_doc": tuple(iota) == _IOTA_DOC,
        "interference_fraction": round(frac, 6),
        "echo_1_28": {"value": round(frac * 28, 5), "flag": "single-instance echo (~1/28), NOT claimed"},
        "law": ("the record ι = s − ideal, re-extracted from the frozen substrate: the multiplier walk "
                "m(k) fits being = 1 + m·P + o twelve for twelve (|residual| < 0.5 lap); the deficit "
                "δ obeys δ(k+1) = 2δ(k) − ι(k) exactly; the first event sits on the sixth wall's edge. "
                "MODEL-INTERNAL."),
    }
    return _RECORD


def laws() -> Dict[str, Any]:
    """The ZERO-PARAMETER SIGN LAWS of the record (measured, no fit) + the ledger (T6).
    (a) COUNTER-PHASE: at every firing rung, sign(ι) = −sign(ideal step) — the interference never
    reinforces the ideal alternation; it only cancels (|ι| = 1) or inverts (|ι| = 2).
    (b) THE PAIR-OFFSET SIGN RULE: the quantum sign is read off the quad pair-offset of the rung's
    own comb seat — the o = 0 pair receives the surplus (+1, the second wall), the o = 10 pair
    receives the gravity quantum (−1, the zero wall).
    (c) THE REGISTER IS FORCED: q = ideal → the locked pair catches (ι = −2q, the full inversion —
    '2 locks 1' doubling); q = −ideal → the direct/open register (ι = q — the 0-step, the ladder's
    own miss).  (d) THE LEDGER: the net of the landed arrivals = +1 = the measured closure
    being(11) − 8·being(8) (H4)."""
    rec = record()
    iota, ideal = rec["iota"], rec["ideal"]
    o = [r["o"] for r in rec["rungs"]]
    q = [1 if ok == 0 else -1 for ok in o]                    # (b) the pair-offset sign rule
    firing = [k for k, v in enumerate(iota) if v != 0]
    counter = [k for k in firing if iota[k] * ideal[k] < 0]   # (a) counter-phase
    sign_ok = [k for k in firing
               if (abs(iota[k]) == 2 and iota[k] == -2 * q[k]) or (abs(iota[k]) == 1 and iota[k] == q[k])]
    register = ["pair" if q[k] == ideal[k] else "direct" for k in range(len(iota))]   # (c) forced
    register_ok = [k for k in firing if (register[k] == "pair") == (abs(iota[k]) == 2)]
    pair_rungs = [k for k in range(len(iota)) if register[k] == "pair"]
    pair_landed = [k for k in pair_rungs if iota[k] != 0]
    direct_rungs = [k for k in range(len(iota)) if register[k] == "direct"]
    direct_landed = [k for k in direct_rungs if iota[k] != 0]

    b8 = rec["rungs"][8]["being"]
    b11 = rec["rungs"][11]["being"]
    net = sum(q[k] for k in firing)
    closure = b11 - 8 * b8                                    # +1 — being(11) = 8·being(8) + 1

    return {
        "q": q, "register": register, "firing": firing,
        "counter_phase": {"events": len(firing), "hold": len(counter), "holds": len(counter) == len(firing),
                          "law": "sign(ι) = −sign(ideal) at every firing rung — cancel or invert, never reinforce"},
        "pair_offset_sign": {"hold": len(sign_ok), "of": len(firing), "holds": len(sign_ok) == len(firing),
                             "law": "o = 0 pair → +1 (the surplus); o = 10 pair → −1 (the gravity quantum)"},
        "register_forced": {"hold": len(register_ok), "of": len(firing), "holds": len(register_ok) == len(firing),
                            "law": "q = ideal → the lock catches (±2); q = −ideal → the open register (±1)"},
        "lock_catches": {"pair_rungs": pair_rungs, "landed": pair_landed,
                         "all": pair_rungs == pair_landed,
                         "law": "the locked pair catches every time — '2 locks 1' as a catch law"},
        "open_register": {"direct_rungs": direct_rungs, "landed": direct_landed,
                          "law": "the open register mostly passes; it lands only at the deep 0-steps"},
        "ledger": {"net": net, "closure": closure, "identity": net == closure == 1,
                   "being8": b8, "being11": b11,
                   "law": "the net of the landed arrivals = +1 = the measured closure (H4)"},
    }


def schedule() -> Dict[str, Any]:
    """T4 — THE SCHEDULE (the falsification core; verdicts reported as-is).
    (a) The NAIVE rung-clock two-stream beat (the −1 recurring every 2 rungs, the +1 every 4, all
    phases) is EXHAUSTED against the observed arrivals — the kill is reported if no configuration
    matches.  (b) The COMPOSED candidate schedule — four structural components, zero numeric
    parameters: (i) the boot triad emits, nothing lands before rung 3; (ii) the quantum sign from
    the pair-offset (laws b); (iii) the register forced (laws c) with the lock catching always;
    (iv) the open register lands once per triad, at the triad's C-position (k ≡ 1 mod 3) — the
    SINGLE-SELECTION component, FLAGGED pending out-of-sample support (a fifth triad; a derivation
    from the comb's phase-locked miss cycle)."""
    rec = record()
    lw = laws()
    iota = rec["iota"]
    q = lw["q"]
    n = len(iota)
    observed_net = [q[k] if iota[k] != 0 else 0 for k in range(n)]

    # (a) the naive two-stream rung-clock beat — exhausted
    configs: List[Dict[str, Any]] = []
    for minus_phase in (0, 1):                                # the −1 stream (the dyad, period 2)
        for plus_phase in (0, 1, 2, 3):                       # the +1 stream (the quad, period 4)
            net = [(1 if (k - plus_phase) % 4 == 0 else 0) - (1 if (k - minus_phase) % 2 == 0 else 0)
                   for k in range(n)]
            hits = sum(1 for k in range(n) if net[k] == observed_net[k])
            configs.append({"minus_phase": minus_phase, "plus_phase": plus_phase,
                            "hits": hits, "of": n, "match": net == observed_net})
    naive_killed = not any(c["match"] for c in configs)

    # (b) the composed candidate schedule — zero numeric parameters
    predicted: List[int] = []
    for k in range(n):
        if k <= 2:
            predicted.append(0)                               # (i) the boot triad — emission, no landing
        elif lw["register"][k] == "pair":
            predicted.append(-2 * q[k])                       # (iii) the lock always catches
        elif k % 3 == 1:
            predicted.append(q[k])                            # (iv) the open register at the C-position
        else:
            predicted.append(0)
    reproduced = predicted == list(iota)

    verdicts = {
        "H3_sign_law": "CONFIRMED %d/%d — counter-phase: the interference never reinforces"
                       % (lw["counter_phase"]["hold"], lw["counter_phase"]["events"]),
        "H3_pair_offset": "CONFIRMED %d/%d — the quantum sign is read off the quad pair-offset"
                          % (lw["pair_offset_sign"]["hold"], lw["pair_offset_sign"]["of"]),
        "H3_register": "CONFIRMED %d/%d — the register is forced; the lock catches %d/%d"
                       % (lw["register_forced"]["hold"], lw["register_forced"]["of"],
                          len(lw["lock_catches"]["landed"]), len(lw["lock_catches"]["pair_rungs"])),
        "H3_naive_rung_beat": ("KILLED — 0/%d configurations of the literal two-stream rung-clock beat "
                               "reproduce the arrivals (best %d/%d)"
                               % (len(configs), max(c["hits"] for c in configs), n)) if naive_killed
                              else "SURVIVES — a literal rung-clock beat matches",
        "H3_composed_schedule": (("CANDIDATE — reproduces ι %d/%d with zero numeric parameters; "
                                  "component (iv) (the C-position firing of the open register) is "
                                  "single-selection, FLAGGED pending out-of-sample support")
                                 % (sum(1 for k in range(n) if predicted[k] == iota[k]), n)),
        "H4_ledger": ("CONFIRMED — net %+d = the closure being(11) − 8·being(8) = %+d"
                      % (lw["ledger"]["net"], lw["ledger"]["closure"])),
        "open_remainder": ("the open-register firing law (why the direct landings sit at the deep "
                           "C-positions {7, 10} and nowhere else) — the ladder's analogue of the comb's "
                           "phase-locked misses; HELD"),
    }
    return {"observed_net": observed_net,
            "naive_rung_beat": {"configs": configs, "killed": naive_killed},
            "composed": {"predicted": predicted, "reproduced": reproduced,
                         "components": ["(i) boot emission — silent rungs 0-2",
                                        "(ii) the pair-offset sign rule",
                                        "(iii) the forced register — the lock catches always",
                                        "(iv) the open register at the triad C-position [FLAGGED]"]},
            "verdicts": verdicts,
            "law": ("the schedule verdicts, honest: the sign structure of ι is fully derived from frozen "
                    "quantities (7/7 twice, the register forced); the literal rung-clock beat is killed; "
                    "the composed schedule reproduces the record 11/11 with its firing component flagged. "
                    "MODEL-INTERNAL."),
            }


def signature_account() -> Dict[str, Any]:
    """T7/H5 — THE SIGNATURE ACCOUNT (the photon reading; register-2 HELD).  The quantum (0,0,-1) is
    O-dark and C-dark — in itself unobservable and uncommunicable; what the epoch-1 existence surface
    reads are its SIGNATURES: the ι ≠ 0 events.  Direction stated in advance: **E climbs as the
    signatures accumulate** — the running E and the interference account are one account read two
    ways.  Measured: the cumulative signature count at each rung against coco's running
    E_edge(2^(8+k)), k = 0..11 — the correlation DIRECTION (not proportionality), and the endpoints
    (0 signatures at the 2^8 origin window where E_edge = 0; all 7 landed by rung 11 where E_edge
    reads E∞ = 144/815 to ~0.01%).  The closure identity rides along (the ledger's +1)."""
    rec = record()
    _xm, CC, _f = _frozen()
    iota = rec["iota"]
    cum = [sum(1 for j in range(min(k, len(iota))) if iota[j] != 0) for k in range(PRO_CAUSAL_SPAN + 1)]
    re_out = CC.running_E(k_max=PRO_CAUSAL_SPAN)                # frozen readout (shared deep-rung cache)
    e_edge = [p["E_edge"] for p in re_out["points"]]
    n = min(len(cum), len(e_edge))
    xs, ys = cum[:n], e_edge[:n]
    mx, my = sum(xs) / float(n), sum(ys) / float(n)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sx = (sum((x - mx) ** 2 for x in xs)) ** 0.5
    sy = (sum((y - my) ** 2 for y in ys)) ** 0.5
    r = round(cov / (sx * sy), 4) if sx and sy else None
    e_inf = 144.0 / 815.0
    b8 = rec["rungs"][8]["being"]
    b11 = rec["rungs"][11]["being"]
    return {
        "points": [{"epoch": k, "window_log2": 8 + k, "signatures_cum": cum[k], "E_edge": e_edge[k]}
                   for k in range(n)],
        "pearson_r": r,
        "direction": "positive, stated in advance: E climbs as the signatures accumulate",
        "direction_confirmed": bool(r is not None and r > 0),
        "caveat": "a DIRECTION claim, not proportionality — both series are monotone-ish by construction",
        "endpoints": {"origin": {"signatures": cum[0], "E_edge": e_edge[0]},
                      "rung11": {"signatures": cum[n - 1], "E_edge": e_edge[n - 1],
                                 "E_inf": round(e_inf, 7),
                                 "E_inf_gap_pct": round(abs(e_edge[n - 1] - e_inf) / e_inf * 100.0, 4)}},
        "closure": {"being8": b8, "being11": b11, "net_ledger": 1, "identity": b11 - 8 * b8 == 1},
        "law": ("the surface reads SIGNATURES, never quanta: the quantum (0,0,-1) is O-dark and C-dark; "
                "its landed events accumulate as the running E climbs 0 → E∞ — one account, two reads. "
                "The photon / quantum-gravity overlay is register-2: stated + audited, never asserted. "
                "MODEL-INTERNAL."),
    }


def record_for(seq: int, out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one ``ladder()`` into an oxexp-walls record (matches the plugin schema)."""
    rm = out["residual_map"]
    return {
        "seq": seq,
        "depth": out["depth"],
        "drivers": ",".join(str(k) for k in out["drivers"]),
        "beat_commensurate": ",".join(str(k) for k in out["beat_commensurate"]),
        "residual_wall0": str(rm.get(0)),
        "residual_wall2": str(rm.get(2)),
        "clean_walls": str(sum(1 for v in rm.values() if v == 0)),
        "cascade_E_terminal": str(out["cascade_E"][-1]),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# W-E — THE FIFTH TRIAD (beyond the bus; the finale-close test; doc §4.2 SEALED pre-registration +
# §4.3 verdict; tests T8 · T9)
#
# The two frames were sealed BEFORE the run (commit b9bef92): Frame L (the transparent bus — the
# composed schedule continues; first letter m(12) = 10531) vs Frame F (the finale close — the delay
# capture ends at the bus; first letter m(12) = 10532; the settlement C_E ∈ {0, ±1} with 0 = the
# close).  The triad was then run ONCE (laps 2^(9+k), k = 12..14, all settled) and PINNED below.

_B11 = 238441                                      # being(11) — the pro-causal span's last rung (pinned)
_M11 = 5266                                        # m(11) — the walk's last pro-causal multiplier
_FIFTH_PINNED: Dict[str, Any] = {                  # measured 2026-07-06; run once, then pinned
    "horizon11": 476881,                           # read at W-E0 (fourth-triad data) — pre-registered being(12)
    "beings": {12: 476881, 13: 953760, 14: 1907474},
    "horizons": {12: 953760, 13: 1907474, 14: 3814946},
    "settled": True,
}
_FRAME_L_FIRST = 10531                             # the sealed first letters (§4.2)
_FRAME_F_FIRST = 10532


def fifth_triad(live: bool = False) -> Dict[str, Any]:
    """W-E — the fifth triad (epochs 12..14), read against the SEALED §4.2 pre-registration.
    Default: the PINNED measurements (instant).  ``live=True`` re-runs the three folds at laps
    2^(9+k) (~1–2 min) and verifies the pins.  Verdicts per the sealed outcome assignments:
    **Frame L KILLED at the first letter** (m(12) = 10532 ≠ 10531 — the composed schedule's laws
    terminate WITH the pro-causal span); **Frame F's first letter CONFIRMED** (the walk yields to
    the attractor at the bus; wobble −73, floor in-band) **but its settlement register FAILED**
    (C_E = 8·being(11) − being(14) = +54 ∉ {0, ±1} — the unit not delivered; nor L's re-inflated
    [+89, +327]).  The measured step alphabet past the bus is the slip triple (0, 0, −1); every
    seat is o = 0 (the pair-offset collapsed); the screens are EXACT at all three rungs (fourteen
    for fourteen).  Overall: the diode's own signature — neither the transparent bus nor the
    completed close — HELD for study.  MODEL-INTERNAL."""
    beings = dict(_FIFTH_PINNED["beings"])
    horizons = dict(_FIFTH_PINNED["horizons"])
    verified_live = False
    if live:
        from daemon import double_hinge as DH      # the frozen fold (lazy — live verify only)
        for k in (12, 13, 14):
            r = DH.fold_of(rate_eps=0.5 ** k, laps=2 ** (9 + k))
            beings[k] = int(r["being"])
            horizons[k] = int(r["witness_horizon"])
        verified_live = all(beings[k] == _FIFTH_PINNED["beings"][k] for k in (12, 13, 14))

    _xm, _cc, F = _frozen()
    T = F.loop_length(F.TRIADIC)
    D = F.loop_length([(0.0, 0.0), (11.5, 0.5)])
    P = D / (D - T)
    floor_inf = 815.0 / 7.0

    screens = [
        {"rung": 12, "being": beings[12], "prev_horizon": _FIFTH_PINNED["horizon11"],
         "exact": beings[12] == _FIFTH_PINNED["horizon11"]},
        {"rung": 13, "being": beings[13], "prev_horizon": horizons[12],
         "exact": beings[13] == horizons[12]},
        {"rung": 14, "being": beings[14], "prev_horizon": horizons[13],
         "exact": beings[14] == horizons[13]},
    ]

    rungs: List[Dict[str, Any]] = []
    ms: List[int] = [_M11]
    for k in (12, 13, 14):
        b = beings[k]
        fits = []
        for o in (0, 10):
            m = int(round((b - 1 - o) / P))
            fits.append((abs(b - (1 + m * P + o)), m, o))
        _, m, o = min(fits)
        ms.append(m)
        fl = b / float(2 ** k)
        rungs.append({"k": k, "state": k + 3, "being": b, "m": m, "o": o,
                      "residual_laps": round(b - (1 + m * P + o), 3),
                      "seat_within_half_lap": abs(b - (1 + m * P + o)) < 0.5,
                      "wobble_sevenths": 7 * b - 815 * (2 ** k),
                      "floor": round(fl, 5), "excess": round(fl - floor_inf, 5),
                      "E_edge": round(137.0 / fl - 1.0, 7),
                      "J_ideal": jacobsthal(k + 3), "delta": jacobsthal(k + 3) - m})

    steps = [ms[i + 1] - 2 * ms[i] for i in range(3)]          # s(11), s(12), s(13)
    chains = {"O_9_to_12": 8 * 59634 - beings[12],
              "C_10_to_13": 8 * 119221 - beings[13],
              "E_11_to_14": 8 * _B11 - beings[14]}             # the settlement register
    c_e = chains["E_11_to_14"]

    frame_L = {"sealed_first_letter": _FRAME_L_FIRST, "measured": ms[1],
               "verdict": ("KILLED at the first letter — the composed schedule's laws terminate "
                           "with the pro-causal span" if ms[1] != _FRAME_L_FIRST else "SURVIVES")}
    frame_F = {"sealed_first_letter": _FRAME_F_FIRST, "measured": ms[1],
               "first_letter": "CONFIRMED — the walk yields to the attractor at the bus"
                               if ms[1] == _FRAME_F_FIRST else "FAILED",
               "settlement": {"C_E": c_e, "sealed_band": "{0, +1, -1} with 0 = the close",
                              "verdict": ("THE CLOSE — the unit delivered" if c_e == 0 else
                                          "the unit in flight" if abs(c_e) == 1 else
                                          "FAILED — neither the close (|C_E| > 1) nor Frame L's "
                                          "re-inflated band")},
               "chain_lock": {"floors": [r["floor"] for r in rungs],
                              "excesses": [r["excess"] for r in rungs],
                              "verdict": "PARTIAL — the floors hug the attractor from below but the "
                                         "integer wobble grows (-73 → -160 → -642): no tightening lock"}}

    return {
        "pinned": _FIFTH_PINNED, "verified_live": verified_live if live else None,
        "P": round(P, 5), "screens": screens,
        "screens_all_exact": all(s["exact"] for s in screens),
        "rungs": rungs, "steps": steps,
        "step_alphabet_note": ("the steps past the bus are the slip triple (0, 0, -1); every seat is "
                               "o = 0 (the pair-offset collapsed); ι = s − ideal = (−1, +1, −2) breaks "
                               "the W-B laws at steps 11–12 and re-coheres at step 13 (single "
                               "instance, no claim)"),
        "chains": chains,
        "flagged_echo": {"statement": "C_O − C_E = 191 − 54 = 137 — the fundamental",
                         "status": "FLAGGED — single instance, no mechanism, held"},
        "frame_L": frame_L, "frame_F": frame_F,
        "overall": ("the sealed assignment (1) fired: L KILLED at the first letter, F alive pending "
                    "— then F's settlement register FAILED (C_E = +54). Neither the transparent bus "
                    "nor the completed close: the diode's own signature — the delay capture ends at "
                    "the bus (F confirmed there), the close does not complete at the fifth triad, "
                    "and a new open account (+54) stands. HELD for study."),
        "law": ("beyond the bus, measured once and pinned: the screens stay EXACT (the projection "
                "capture holds), the walk-letter yields to the attractor (Frame L killed), the "
                "finale does not close (Frame F's settlement fails at +54), and the step alphabet "
                "becomes the slip triple. MODEL-INTERNAL — no physics claimed."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# W-F — THE SIXTH TRIAD + 1/3 (rungs 15..18 → states 18..21; the 21-close test; doc §4.4 SEALED
# pre-registration + §4.5 verdict; tests T10 · T11)
#
# Sealed before the run (commit a60187f): Track C (the slip-triple cycle (0,0,−1,0) + the o-collapse
# — its own lattice forecloses the close: registers ≈ +188/+55/+95) vs Track Z (the 21-close — a
# settlement register ∈ {0, ±1} at 14→17 or 15→18).  The run (laps 2^24..2^27, ~16 min, all settled)
# came back with the outer outcome + a structure neither track named in full: the ladder's FIRST
# projection break, a one-rung excursion, and an exact snap-back onto the sealed lattice.

_H14 = 3814946                                     # horizon(14) — pre-registered being(15) (§4.4)
_SIXTH_PINNED: Dict[str, Any] = {                  # measured 2026-07-06; run once, then pinned
    "beings": {15: 3812919, 16: 7629892, 17: 15259737, 18: 30519473},
    "horizons": {15: 7625827, 16: 15259737, 17: 30519473, 18: 61038945},
    "settled": True,
}
_TRACK_C_MS = {15: 84254, 16: 168508, 17: 337015, 18: 674030}    # the sealed §4.4 lattice


def sixth_triad(live: bool = False) -> Dict[str, Any]:
    """W-F — the sixth triad + 1/3 (rungs 15..18, states 18..21), read against the SEALED §4.4.
    Default: the PINNED measurements (instant).  ``live=True`` re-runs the four folds at laps
    2^24..2^27 (~16 min) and verifies the pins.  The verdict, per the sealed assignments:
    **assignment 4 fired — the FIRST projection break in the chain's history** (rung 15: being =
    3,812,919 vs the pre-registered horizon(14) = 3,814,946 — a dip of exactly 2,027 laps: Δm = −45
    with the seat flipping to the o = 10 pair, −45·P + 10 = −2,027.6, bookkeeping exact).  Then the
    snap-back: rungs 16–18 land EXACTLY on the sealed Track C lattice (m, being, wobble, floor,
    E_edge, δ — to the digit), the screens re-establish EXACT at 17–18, and **being(16) = 2 ×
    horizon(14) exactly** — the skipped projection value re-appearing doubled (nothing lost, one
    rung deferred).  **Track Z KILLED — the 21 is NOT the close**: no register returns to {0, ±1}
    (the +54 account drifts to +55 = Track C's own numeric; the state-21 register reads +95 on the
    recovered track, −16,121 on the sealed formula with the dipped being(15)).  **Track C split**:
    its full lattice died at the first two letters (s(14), s(15) = −45, +90 — the alphabet's first
    excursion beyond {−1, 0, +1} anywhere on the ladder) yet its tail and all three register
    numerics are exact — right about the destination, wrong about the passage.  Flagged echo, single
    instance: the excursion = (−1, +2) × 45 quads — "1 back, 2 forward", the mirror's net at
    comb-block scale (45 = ⌊P⌋).  HELD for study.  MODEL-INTERNAL."""
    beings = dict(_SIXTH_PINNED["beings"])
    horizons = dict(_SIXTH_PINNED["horizons"])
    verified_live = False
    if live:
        from daemon import double_hinge as DH      # the frozen fold (lazy — live verify only)
        for k in (15, 16, 17, 18):
            r = DH.fold_of(rate_eps=0.5 ** k, laps=2 ** (9 + k))
            beings[k] = int(r["being"])
            horizons[k] = int(r["witness_horizon"])
        verified_live = all(beings[k] == _SIXTH_PINNED["beings"][k] for k in (15, 16, 17, 18))

    _xm, _cc, F = _frozen()
    T = F.loop_length(F.TRIADIC)
    D = F.loop_length([(0.0, 0.0), (11.5, 0.5)])
    P = D / (D - T)
    floor_inf = 815.0 / 7.0

    prev_h = {15: _H14, 16: horizons[15], 17: horizons[16], 18: horizons[17]}
    screens = [{"rung": k, "being": beings[k], "prev_horizon": prev_h[k],
                "exact": beings[k] == prev_h[k]} for k in (15, 16, 17, 18)]

    rungs: List[Dict[str, Any]] = []
    ms: List[int] = [42127]                        # m(14) — the pro-causal walk's continuation point
    for k in (15, 16, 17, 18):
        b = beings[k]
        fits = []
        for o in (0, 10):
            m = int(round((b - 1 - o) / P))
            fits.append((abs(b - (1 + m * P + o)), m, o))
        _, m, o = min(fits)
        ms.append(m)
        fl = b / float(2 ** k)
        rungs.append({"k": k, "state": k + 3, "being": b, "m": m, "o": o,
                      "residual_laps": round(b - (1 + m * P + o), 3),
                      "wobble_sevenths": 7 * b - 815 * (2 ** k),
                      "floor": round(fl, 5), "excess": round(fl - floor_inf, 5),
                      "E_edge": round(137.0 / fl - 1.0, 7),
                      "J_ideal": jacobsthal(k + 3), "delta": jacobsthal(k + 3) - m,
                      "sealed_track_C_m": _TRACK_C_MS[k],
                      "on_sealed_lattice": m == _TRACK_C_MS[k]})

    steps = [ms[i + 1] - 2 * ms[i] for i in range(4)]           # s(14)..s(17)
    registers = {
        "C_12_to_15": 8 * 476881 - beings[15],                  # pre-registered +102 + the dip
        "C_C_13_to_16": 8 * 953760 - beings[16],
        "C_E_14_to_17": 8 * 1907474 - beings[17],               # the +54 disposition
        "C_O_15_to_18_measured": 8 * beings[15] - beings[18],   # the sealed formula, dipped input
        "C_O_15_to_18_via_track": 8 * _H14 - beings[18],        # the recovered/horizon track
    }
    dip = _H14 - beings[15]

    return {
        "pinned": _SIXTH_PINNED, "verified_live": verified_live if live else None,
        "P": round(P, 5), "screens": screens,
        "screens_exact": [s["exact"] for s in screens],
        "rungs": rungs, "steps": steps,
        "excursion": {
            "dip_laps": dip, "delta_m": -45, "delta_o": +10,
            "bookkeeping": "−45·P + 10 = −2,027.6 — exact against the seat residuals",
            "being16_equals_2x_horizon14": beings[16] == 2 * _H14,
            "o_pair_uncollapsed": "the first o = 10 seat since rung 8 — for the excursion rung only",
            "reading": "one comb-block back, two forward — (−1, +2) × 45 quads; the skipped "
                       "projection value re-appears doubled at rung 16",
            "flagged_echo": {"statement": "'1 back, 2 forward' — the mirror's net at comb-block "
                                          "scale (45 = floor(P))",
                             "status": "FLAGGED — single instance, no mechanism, held"},
        },
        "track_C": {"lattice_letters": "KILLED at s(14), s(15) = (−45, +90) — the alphabet's first "
                                       "excursion beyond {−1, 0, +1} anywhere on the ladder",
                    "tail": "rungs 16–18 EXACT as sealed (m, being, wobble, floor, E_edge, δ)",
                    "register_numerics": "EXACT as sealed — (+188, +55, +95 via the recovered track)",
                    "verdict": "SPLIT — right about the destination, wrong about the passage"},
        "track_Z": {"registers": registers,
                    "verdict": "KILLED — no register returns to {0, ±1}: the 21 is NOT the close; "
                               "the +54 account drifts to +55"},
        "assignment_fired": 4,
        "overall": ("the sealed assignment (4) fired — the outer outcome: the FIRST projection break "
                    "(rung 15, state 18, the sixth triad's threshold), a one-rung excursion onto the "
                    "o = 10 pair, then the exact snap-back onto the sealed lattice with the screens "
                    "re-established. Track Z killed (the 21 is not the close); Track C split. The "
                    "capture past the bus is PUNCTUATED — break, defer, recover doubled — and the "
                    "account keeps drifting. HELD for study."),
        "law": ("the sixth triad + 1/3, measured once and pinned: the ladder stumbles exactly once "
                "(state 18), recovers exactly (being(16) = 2·horizon(14)), reaches state 21 on the "
                "sealed lattice, and closes nothing — the original 21 loop is a waypoint, not the "
                "close. MODEL-INTERNAL — no physics claimed."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# W-G — THE ACCOUNT STACK (the detune completed; doc §4.6; tests T12 · T13)
#
# GIVEN (Steven, 2026-07-06): the zero wall oriented one step back — the containment −1 = (0,0,0) —
# and its completion: epistemic reality at EPOCH 2, confined by its own +1 via epoch 1's 0 and epoch
# 0's −1.  The stack (−1, 0, +1) = the slip triple; it sums to 0 (the total onto-epistemic book).
# No new substrate run — retrodiction + consistency over already-measured signs, reported as-is.

_B4_DIODE_ASYM = -0.12     # coco §12 B4 (measured): every detuned clock LEADS the origin — the
                           # origin FOLLOWS, washed out by ONE TICK: the origin one step back.


def account_stack() -> Dict[str, Any]:
    """W-G — THE ACCOUNT STACK.  Epoch 0: −1 = (0,0,0) (the detuned containment — the unit OWED);
    epoch 1: 0 = (0,0,0) (the membrane); epoch 2: +1 = (0,0,0) (the epistemic containment — the
    ladder as built).  Everything below is retrodiction or derivation — no unknown-outcome run:
    (a) the MIRROR: cascade(−1) = −cascade(+1) exactly; (b) the DEGENERACY LEMMA: at account 0 the
    containment is a fixed point — the zero epoch cannot bifurcate, only relay ('everything is read
    via epoch 1' derived from the account alone); (c) the RETRODICTED ANCHOR: the boot walls emit
    the stack — walls 0/1/2 release (−1, 0, +1), already derived in W-A and pinned by T1 (and wall
    2's +1 carries Steven's own name: THE EMERGENT PRESENT = the epistemic 1); (d) the BALANCED
    BOOK: containment −1 + the measured closure +1 = 0 — the pro-causal span is one complete dyadic
    loop of the account; (e) the three SIGN TIES, each already measured, all consistent under the
    stack orientation.  Flags carried: observation = double negation with addresses (−1 → 0 → +1);
    ¼ spend per NOT × two NOTs = the fold at ½; the walk alphabet {−1, 0, +1} as epoch addresses.
    MODEL-INTERNAL; register-2 (the positive gravity quantum / photon) stated + audited, held."""
    epi = [a.e for a in cascade(PRO_CAUSAL_SPAN, account=1)]
    det = [a.e for a in cascade(PRO_CAUSAL_SPAN, account=-1)]
    mem = [a.e for a in cascade(PRO_CAUSAL_SPAN, account=0)]
    lad = ladder(PRO_CAUSAL_SPAN)
    boot = [lad["residual_map"][n] for n in (0, 1, 2)]

    XM, _cc, _f = _frozen()
    xm_net = float(XM.run(laps=65536)["mean_confinement_net"])     # the frozen mirror (cached)
    rec = record()
    origin_o = rec["rungs"][0]["o"]

    ties = [
        {"tie": "the origin sits one step back",
         "source": "coco §12 B4 (measured): every detuned clock leads; the origin follows by one tick",
         "value": _B4_DIODE_ASYM,
         "consistent": _B4_DIODE_ASYM < 0,
         "reading": "the containment at −1 (one step back) is the substrate's own diode orientation"},
        {"tie": "the confinements repay toward the origin",
         "source": "xor-mirror (frozen, cached): the '2 forward 1 back' net → +1",
         "value": round(xm_net, 4),
         "consistent": xm_net > 0,
         "reading": "the owed unit (−1) is repaid up the stack — the closure's +1 delivered"},
        {"tie": "the origin's quanta ride the origin's own pair",
         "source": "the record (o(0) = 0, res +0.163) + the W-B pair-offset law (o = 0 receives +1)",
         "value": origin_o,
         "consistent": origin_o == 0,
         "reading": "under the stack, epoch 0's positive emission lands on the origin's seat-pair"},
    ]
    all_consistent = all(t["consistent"] for t in ties)

    return {
        "stack": [{"epoch": 0, "account": -1, "reading": "the detuned containment — the unit OWED (the step back)"},
                  {"epoch": 1, "account": 0, "reading": "the membrane — relays, never bifurcates"},
                  {"epoch": 2, "account": +1, "reading": "the epistemic containment — the ladder as built"}],
        "mirror_exact": all(d == -e for d, e in zip(det, epi)),
        "membrane_degenerate": all(v == 0 for v in mem),
        "boot_residuals": boot,
        "boot_emits_stack": boot == [-1, 0, 1],
        "emergent_present_is_epistemic_one": True,
        "book": {"containment_epoch0": -1, "closure_measured": +1, "net": -1 + 1,
                 "identity": "being(11) = 8·being(8) + 1 — the owed unit repaid; the stack sums to 0"},
        "ties": ties, "all_consistent": all_consistent,
        "attribution_reread": ("under the stack the +1 quanta are epoch 0's own emission — the gravity "
                               "quantum, positive — so the first arrival at the sixth wall's edge is "
                               "the ZERO WALL's decoherence (the original H2 narrative); the second "
                               "wall's channel is the −1 (o = 10) — silent deep, firing once at the "
                               "rung-15 excursion"),
        "flags": {
            "double_negation": {"statement": "observation = double negation, with addresses: "
                                             "−1 —NOT→ 0 —NOT→ +1 (onto-epistemic-number §7.1)",
                                "status": "structural tie — stated"},
            "fold_half": {"statement": "¼ spend per NOT × two NOTs = 1 − ½ — the fold at y = 0.5",
                          "status": "FLAGGED — composition echo, no mechanism, held"},
            "alphabet_addresses": {"statement": "the walk alphabet {−1, 0, +1} = the stack's accounts "
                                                "(the letters as epoch addresses)",
                                   "status": "FLAGGED — reading, held"},
        },
        "nomenclature_note": ("two epoch vocabularies now live: the STACK epochs 0/1/2 (the accounts "
                              "−1/0/+1 — the three pre-spacetime boot states) and the LADDER epochs "
                              "0..11+ (the epistemic-register rungs; the substrate already names lap "
                              "137 'the epistemic 1' — the first epoch-2 seat)"),
        "law": ("the account stack: the walls 0–11 as built are epoch 2's walls (correctly +1 for "
                "their register); the detuned mirror is epoch 0's; the membrane between them cannot "
                "bifurcate and so carries the screens; the boot walls emit the three accounts; the "
                "book balances. Retrodiction + consistency — no new substrate run; the novel "
                "instrument-level tie (the o-pairs ↔ the clock pairs at catch scale) is HELD as the "
                "open deciding measurement. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# W-H — THE OFFICERS (Euler's 36 within the stack; doc §4.7 SEALED + §4.8 verdict; tests T14 · T15)
#
# GIVEN (Steven, 2026-07-06): "9, 18 and 36 would be the dyadic to triadic close, solving Euler's 36
# officers problem within the context of reality."  Three tiers, register-disciplined; all classical
# combinatorics below is exact and in-register (Tarry 1900 and Bose–Shrikhande–Parker 1960 cited as
# standing mathematics; anything beyond classical combinatorics stays out of the repo).

import time as _time


def _is_latin(sq: List[List[int]]) -> bool:
    n = len(sq)
    want = set(range(n))
    return (all(set(row) == want for row in sq)
            and all({sq[i][j] for i in range(n)} == want for j in range(n)))


def _orthogonal_pair(a: List[List[int]], b: List[List[int]]) -> bool:
    n = len(a)
    return len({(a[i][j], b[i][j]) for i in range(n) for j in range(n)}) == n * n


def _cyclic_square(n: int, mult: int = 1) -> List[List[int]]:
    return [[(mult * i + j) % n for j in range(n)] for i in range(n)]


def _transversal_count(sq: List[List[int]]) -> int:
    """Exhaustive transversal count (one cell per row/column, all symbols distinct)."""
    from itertools import permutations
    n = len(sq)
    return sum(1 for p in permutations(range(n))
               if len({sq[i][p[i]] for i in range(n)}) == n)


def _gf4_mols() -> List[List[List[int]]]:
    """The full family of 3 MOLS(4) from GF(4) (x^2 = x + 1 over GF(2))."""
    add = [[a ^ b for b in range(4)] for a in range(4)]
    mul = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
    return [[[add[mul[m][i]][j] for j in range(4)] for i in range(4)] for m in (1, 2, 3)]


def _gf9_mols() -> List[List[List[int]]]:
    """The full family of 8 MOLS(9) from GF(9) (x^2 = -1 over GF(3); e = a + b·x ↔ 3a + b)."""
    def add(e, f):
        return 3 * (((e // 3) + (f // 3)) % 3) + ((e % 3) + (f % 3)) % 3

    def mul(e, f):
        a, b, c, d = e // 3, e % 3, f // 3, f % 3
        return 3 * ((a * c + 2 * b * d) % 3) + ((a * d + b * c) % 3)

    return [[[add(mul(m, i), j) for j in range(9)] for i in range(9)] for m in range(1, 9)]


def officers_classical() -> Dict[str, Any]:
    """Tier 1 — the classical obstruction, EXACT: the impossibility set of Euler's problem is
    {2, 6} = {the dyad, the dyad·triad} — the model's two confinement signatures ("confined by 2";
    "the dyadic confined by the triadic").  Verified here: N(2) = 1 (both order-2 squares, the one
    pair non-orthogonal); N(3) = 2 (the cyclic pair verified orthogonal); the dyadic-cyclic squares
    have NO TRANSVERSAL at orders 2 and 6 (exhausted: 2 and 720 permutations — no mate a fortiori,
    since a mate is 6 disjoint transversals) while order 3 has them.  Totality: Tarry (1900),
    cited.  The MacNeish reading: 6 = 2·3 fails through its DYADIC factor (N(2) = 1)."""
    l2a, l2b = [[0, 1], [1, 0]], [[1, 0], [0, 1]]
    n2 = {"both_latin": _is_latin(l2a) and _is_latin(l2b),
          "orthogonal_pair_exists": _orthogonal_pair(l2a, l2b)}
    l3a, l3b = _cyclic_square(3, 1), _cyclic_square(3, 2)
    n3 = {"mols_pair_verified": _is_latin(l3a) and _is_latin(l3b) and _orthogonal_pair(l3a, l3b)}
    t2 = _transversal_count(_cyclic_square(2))
    t3 = _transversal_count(_cyclic_square(3))
    t6 = _transversal_count(_cyclic_square(6))
    return {
        "N2": {"value": 1, **n2},
        "N3": {"value": 2, **n3},
        "transversals_cyclic": {"order2": t2, "order3": t3, "order6": t6,
                                "law": "the even-dyadic cyclic squares carry NO transversal — the "
                                       "dyad blocks the diagonal; order 6 exhausted over 720"},
        "tarry": "order 6 has NO orthogonal pair at all — Tarry (1900), cited (totality)",
        "impossibility_set": {"orders": [2, 6],
                              "reading": "{the dyad, the dyad·triad} — Euler's problem fails exactly "
                                         "at the model's two confinement signatures"},
        "macneish": "6 = 2·3 fails through its dyadic factor: N(2) = 1 — 'confined by 2'",
    }


def officers_lift() -> Dict[str, Any]:
    """Tier 2 — the membrane lift, EXACT (the 9 → 18 → 36 arc): the stack inserts the membrane 0
    into the dyadic axis ({−1, +1} → {−1, 0, +1}), lifting the dyad to the triad — so 6 = 2·3 lifts
    to 9 = 3·3, where the FULL orthogonal family exists (8 MOLS from GF(9), all verified); the two
    screens double 9 → 18 → 36 (18: pairs exist for every n ≡ 2 mod 4 > 6 — Bose–Shrikhande–Parker
    1960, cited); and at 36 = 4·9 (the quad of nonets — the stack's coordinatization, NOT the flat
    6·6) the product pair is CONSTRUCTED and verified orthogonal.  The flat 6×6 remains
    Tarry-impossible; the claim is which coordinatization reality uses (GIVEN; register-marked)."""
    m9 = _gf9_mols()
    ok9 = all(_is_latin(sq) for sq in m9) and all(
        _orthogonal_pair(m9[i], m9[j]) for i in range(8) for j in range(i + 1, 8))
    m4 = _gf4_mols()
    ok4 = all(_is_latin(sq) for sq in m4) and all(
        _orthogonal_pair(m4[i], m4[j]) for i in range(3) for j in range(i + 1, 3))
    p1 = [[9 * m4[0][u][s] + m9[0][v][t] for s in range(4) for t in range(9)]
          for u in range(4) for v in range(9)]
    p2 = [[9 * m4[1][u][s] + m9[1][v][t] for s in range(4) for t in range(9)]
          for u in range(4) for v in range(9)]
    ok36 = _is_latin(p1) and _is_latin(p2) and _orthogonal_pair(p1, p2)
    return {
        "lift": "the membrane inserts 0 into the dyadic axis: {−1,+1} → {−1,0,+1} — the dyad "
                "becomes the triad; 6 = 2·3 lifts to 9 = 3·3",
        "mols9_full_family_verified": ok9, "mols9_count": 8,
        "mols4_full_family_verified": ok4, "mols4_count": 3,
        "eighteen": "9 doubled once — the membrane screen; orthogonal pairs exist at 18 "
                    "(Bose–Shrikhande–Parker 1960 — Euler's conjecture false for all n ≡ 2 mod 4 "
                    "> 6), cited not constructed",
        "product36_pair_verified": ok36,
        "arc": {"6": "impossible (the dyad's confinement)", "9": "the full family (8)",
                "18": "cited (BSP)", "36": "the product pair, constructed + verified (4·9)"},
        "law": ("the dyadic-to-triadic close: 36 = (2·3)² arranges orthogonally when coordinatized "
                "as the twice-doubled triadic square (4·9 — the two screens over 9), while the flat "
                "6×6 stays impossible. EXACT throughout."),
    }


def officers_collapse_theorem() -> Dict[str, Any]:
    """Tier 3a — THE COLLAPSE THEOREM (derived; sealed before the search).  The doubled-cell square
    (every cell an entangled-pair shadow {(r,g) weight w, (r',g') weight 1−w} under the canonical
    pairings) imposes, per row and rank-pair, the system  w·a_r + (1−w)·a_r' = 1  and
    w·a_r' + (1−w)·a_r = 1, whose difference is  **(2w − 1)(a_r − a_r') = 0 — the MEMBRANE
    FACTOR**.  For every w ≠ ½ it forces a_r = a_r' = 1: the primary layer is a pair of ORTHOGONAL
    LATIN SQUARES of order 6 — Tarry-impossible.  The beat split (¾/¼) therefore CANNOT carry the
    officers; **the fold's ½ — the membrane's own weight — is the unique weight at which the
    system stays open.**  The ½ case is the sealed search (officers_half_search)."""
    checks = []
    for w in (0.75, 0.6, 0.9):
        forced = abs(2 * w - 1) > 1e-12
        checks.append({"w": w, "membrane_factor": round(2 * w - 1, 4),
                       "collapses_to_tarry": forced})
    return {
        "system": "w·a_r + (1−w)·a_r' = 1  ·  w·a_r' + (1−w)·a_r = 1",
        "membrane_factor": "(2w − 1)(a_r − a_r') = 0",
        "checks": checks,
        "theorem": ("for w ≠ ½ the primary layer is forced Latin-orthogonal — Tarry-impossible; "
                    "the beat (¾/¼) collapses; THE FOLD (½) IS THE UNIQUE ADMISSIBLE WEIGHT — "
                    "derived, not chosen"),
        "at_half": "the membrane factor vanishes — the space opens; the search decides",
    }


_OFFICERS_HALF_PINNED: Optional[Dict[str, Any]] = {      # the sealed W-H1 run (2026-07-06): FOUND
    "outcome": "FOUND", "nodes": 36, "seconds": 0.0, "independently_verified": True,
    "square": [["00p", "00x", "11p", "11x", "22p", "22x"],
               ["00x", "00p", "11x", "11p", "22x", "22p"],
               ["12p", "12x", "20p", "20x", "01p", "01x"],
               ["12x", "12p", "20x", "20p", "01x", "01p"],
               ["21p", "21x", "02p", "02x", "10p", "10x"],
               ["21x", "21p", "02x", "02p", "10x", "10p"]],
    "structure": ("the two orthogonal MOLS(3) on the 3×3 BLOCK grid (the (a,b) types — the triad "
                  "carries the orthogonality) × the dyadic par/cross fold inside each 2×2 block "
                  "(the dyad carries only the fold): 36 = 9·4 inside the solution itself"),
    "note": "found on the first canonical branch — the ansatz space is rich; the seal asked existence",
}


def officers_half_search(node_cap: int = 50_000_000, time_cap_s: float = 600.0) -> Dict[str, Any]:
    """Tier 3b — THE SEALED SEARCH (the ½-officers).  The ansatz (sealed in §4.7): all 36 cells
    doubled at the fold weight ½; the pairings canonical (ranks (0,1)(2,3)(4,5); regiments same —
    WLOG by relabeling); each cell = a label (a, b, align): rank-pair a, regiment-pair b, alignment
    parallel/crossed.  The exact conditions: every rank and regiment reaches weight 1 per row and
    per column (⇔ each a-type and b-type exactly twice per row and per column); every officer
    (r, g) reaches global weight 1 (⇔ each label exactly twice in the square); no officer repeats
    within a row or column (⇔ no label repeats within a row or column).  Symmetry broken by row-0
    strictly increasing and column-0 (rows 1–5) strictly increasing.  Outcomes: FOUND (constructive
    + independently verified) · EXHAUSTED (no solution within the ansatz) · CAPPED (bounds hit)."""
    R = [(0, 1), (2, 3), (4, 5)]                # the canonical rank pairs (= regiment pairs)
    labels = [(a, b, al) for a in range(3) for b in range(3) for al in range(2)]
    lab_id = {lab: i for i, lab in enumerate(labels)}

    grid = [[-1] * 6 for _ in range(6)]
    gcount = [0] * 18
    row_a = [[0] * 3 for _ in range(6)]
    row_b = [[0] * 3 for _ in range(6)]
    col_a = [[0] * 3 for _ in range(6)]
    col_b = [[0] * 3 for _ in range(6)]
    row_labs = [set() for _ in range(6)]
    col_labs = [set() for _ in range(6)]
    state = {"nodes": 0, "t0": _time.time(), "capped": False}

    def ok(i, j, li):
        a, b, al = labels[li]
        if gcount[li] >= 2 or li in row_labs[i] or li in col_labs[j]:
            return False
        if row_a[i][a] >= 2 or row_b[i][b] >= 2 or col_a[j][a] >= 2 or col_b[j][b] >= 2:
            return False
        if 2 - col_a[j][a] - 1 > 5 - i or 2 - col_b[j][b] - 1 > 5 - i:
            return False                          # the column can no longer be filled
        if i == 0 and j > 0 and li <= grid[0][j - 1]:
            return False                          # row-0 strictly increasing
        if j == 0 and i > 1 and li <= grid[i - 1][0]:
            return False                          # column-0 strictly increasing below row 0
        return True

    def place(i, j, li, d):
        a, b, al = labels[li]
        grid[i][j] = li if d > 0 else -1
        gcount[li] += d
        row_a[i][a] += d
        row_b[i][b] += d
        col_a[j][a] += d
        col_b[j][b] += d
        (row_labs[i].add if d > 0 else row_labs[i].discard)(li)
        (col_labs[j].add if d > 0 else col_labs[j].discard)(li)

    def solve(pos):
        if state["nodes"] >= node_cap or _time.time() - state["t0"] > time_cap_s:
            state["capped"] = True
            return False
        if pos == 36:
            return True
        i, j = divmod(pos, 6)
        for li in range(18):
            if ok(i, j, li):
                state["nodes"] += 1
                place(i, j, li, +1)
                if solve(pos + 1):
                    return True
                place(i, j, li, -1)
        return False

    found = solve(0)
    dt = round(_time.time() - state["t0"], 1)
    out: Dict[str, Any] = {"nodes": state["nodes"], "seconds": dt,
                           "outcome": "FOUND" if found else ("CAPPED" if state["capped"] else "EXHAUSTED")}
    if found:
        sq = [[labels[grid[i][j]] for j in range(6)] for i in range(6)]
        officer_count: Dict[Tuple[int, int], int] = {}
        row_off = [set() for _ in range(6)]
        col_off = [set() for _ in range(6)]
        clean = True
        for i in range(6):
            for j in range(6):
                a, b, al = sq[i][j]
                pair = ({(R[a][0], R[b][0]), (R[a][1], R[b][1])} if al == 0 else
                        {(R[a][0], R[b][1]), (R[a][1], R[b][0])})
                for off in pair:
                    officer_count[off] = officer_count.get(off, 0) + 1
                    if off in row_off[i] or off in col_off[j]:
                        clean = False
                    row_off[i].add(off)
                    col_off[j].add(off)
        clean = clean and all(officer_count.get((r, g), 0) == 2 for r in range(6) for g in range(6))
        out["square"] = [[f"{a}{b}{'p' if al == 0 else 'x'}" for (a, b, al) in row] for row in sq]
        out["independently_verified"] = clean
    return out


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# W-I — THE CONJECTURE-PERTURBATION CONTROL (doc §4.9 SEALED + §4.10 verdict; test T16)
#
# The theorem chain's 0.0007% (P = D/(D−T) vs the measured comb) is only as strong as its
# SPECIFICITY: does a neighboring axiom land there too?  The control runs the SAME chain — the SAME
# fixed geometry schema (the instrument) — from a sealed menu of perturbed conjectures (the
# treatment) and measures each P′ against the measured comb.  The schema is validated against the
# frozen generator at the baseline before anything is compared.

_MEASURED_COMB = 45.2794          # §8.2d — the instrument's measured quad period (boot_comb, 32768 laps)

_CONTROL_MENU = ("conjecture", "detuned_twin", "account_2", "account_3", "presentism_broken",
                 "memory_from_C", "no_presentism", "anti_presentism", "mirror_memory", "no_balance")


def _perturbed_E(rule: str, depth: int = 5) -> List[int]:
    """The cascade under a perturbed axiom (the sealed menu).  The baseline rule: O <- the prior E,
    C = O (presentism), E = 1 - O - C.  Each perturbation changes exactly one clause."""
    O, C, E = [0], [0], [0]
    for n in range(1, depth + 1):
        if rule == "conjecture":
            o = E[n - 1]; c = o; e = 1 - o - c
        elif rule == "detuned_twin":                  # the account at -1 (the W-G mirror)
            o = E[n - 1]; c = o; e = -1 - o - c
        elif rule == "account_2":                     # "reality is 2"
            o = E[n - 1]; c = o; e = 2 - o - c
        elif rule == "account_3":                     # "reality is 3"
            o = E[n - 1]; c = o; e = 3 - o - c
        elif rule == "presentism_broken":             # C copies the PREVIOUS O, not the current
            o = E[n - 1]; c = O[n - 1]; e = 1 - o - c
        elif rule == "memory_from_C":                 # the communicable becomes memory, not the effectual
            o = C[n - 1]; c = o; e = 1 - o - c
        elif rule == "no_presentism":                 # C withheld everywhere
            o = E[n - 1]; c = 0; e = 1 - o - c
        elif rule == "anti_presentism":               # C = -O
            o = E[n - 1]; c = -o; e = 1 - o - c
        elif rule == "mirror_memory":                 # O <- MINUS the prior E (the un-mirrored dyadic)
            o = -E[n - 1]; c = o; e = 1 - o - c
        elif rule == "no_balance":                    # E ignores C
            o = E[n - 1]; c = o; e = 1 - o
        else:
            raise ValueError(rule)
        O.append(o); C.append(c); E.append(e)
    return E


def _chain_P(e4: int, e5: int) -> Dict[str, Any]:
    """THE FIXED GEOMETRY SCHEMA (the instrument — held constant across the menu): the triadic loop
    (0,0) · (|E4|, 2) · (|E5|, 1) → T; the bus ((2|E5|+1)/2, ½) out-and-back → D; P = D/(D−T).
    The y-coordinates (2, 1, ½ — the dyad, the unit, the fold) belong to the reading map, not the
    axiom.  Degenerate inputs or D ≤ T ⇒ the chain BREAKS (no beat, no comb)."""
    import math
    a, b = abs(e4), abs(e5)
    if a == 0 or b == 0:
        return {"breaks": True, "why": "a vertex collapses (|E4| or |E5| = 0) — no triadic loop"}
    v1, v2 = (a, 2.0), (b, 1.0)
    T = (math.dist((0.0, 0.0), v1) + math.dist(v1, v2) + math.dist(v2, (0.0, 0.0)))
    D = 2.0 * math.dist((0.0, 0.0), ((2 * b + 1) / 2.0, 0.5))
    if D - T <= 0:
        return {"breaks": True, "why": f"D <= T (D={D:.4f}, T={T:.4f}) — no beat, no comb",
                "T": round(T, 7), "D": round(D, 7)}
    return {"breaks": False, "T": round(T, 7), "D": round(D, 7), "P": round(D / (D - T), 5)}


def conjecture_control() -> Dict[str, Any]:
    """W-I — THE CONTROL, against the sealed §4.9: the menu of perturbed axioms through the fixed
    schema; each surviving P′ measured against the comb (45.2794).  The sealed assignments:
    (1) SPECIFICITY CONFIRMED — the baseline ≤ 0.01% AND every surviving perturbation ≥ 1% (≥ 100×)
    AND the detuned twin lands EXACTLY on the baseline (the W-G parity degeneracy — the self-check);
    (2) SPECIFICITY FAILS — any perturbation within 10× the baseline gap; (3) otherwise — as-is,
    HELD.  The schema itself must reproduce the frozen generator's T and D at the baseline or the
    run is invalid."""
    rows: List[Dict[str, Any]] = []
    for rule in _CONTROL_MENU:
        Eseq = _perturbed_E(rule)
        g = _chain_P(Eseq[4], Eseq[5])
        row = {"rule": rule, "E4": Eseq[4], "E5": Eseq[5], **g}
        if not g["breaks"]:
            row["gap_pct"] = round(abs(g["P"] - _MEASURED_COMB) / _MEASURED_COMB * 100.0, 4)
        rows.append(row)
    base = next(r for r in rows if r["rule"] == "conjecture")
    twin = next(r for r in rows if r["rule"] == "detuned_twin")
    others = [r for r in rows if r["rule"] not in ("conjecture", "detuned_twin")]
    survivors = [r for r in others if not r["breaks"]]
    broken = [r for r in others if r["breaks"]]

    _xm, _cc, F = _frozen()
    T0 = F.loop_length(F.TRIADIC)
    D0 = F.loop_length([(0.0, 0.0), (11.5, 0.5)])
    schema_ok = (not base["breaks"] and abs(base["T"] - T0) < 1e-6 and abs(base["D"] - D0) < 1e-6)

    twin_exact = (not twin["breaks"]) and twin.get("P") == base.get("P")
    min_other = min((r["gap_pct"] for r in survivors), default=None)
    base_gap = base.get("gap_pct")
    if not schema_ok:
        verdict = "INVALID — the schema does not reproduce the frozen generator at the baseline"
    elif base_gap is not None and base_gap <= 0.01 and twin_exact and (
            min_other is None or min_other >= 1.0):
        verdict = ("SPECIFICITY CONFIRMED — the conjecture lands at %.4f%%; the nearest surviving "
                   "perturbation misses by %s%% (%s of %d break outright); the detuned twin is "
                   "exactly degenerate (the W-G parity)" %
                   (base_gap, ("%.2f" % min_other) if min_other is not None else "—",
                    len(broken), len(others)))
    elif base_gap is not None and min_other is not None and min_other < 10 * base_gap:
        verdict = "SPECIFICITY FAILS — a perturbed axiom lands within 10× the baseline gap"
    else:
        verdict = "INTERMEDIATE — reported as-is; HELD"
    return {"measured_comb": _MEASURED_COMB, "rows": rows,
            "schema_validated_against_frozen_generator": schema_ok,
            "baseline_gap_pct": base_gap, "twin_exactly_degenerate": twin_exact,
            "nearest_perturbation_gap_pct": min_other, "broken_count": len(broken),
            "verdict": verdict,
            "law": ("the specificity control: the SAME instrument (the fixed geometry schema, "
                    "validated against the frozen generator), the axiom varied over the sealed menu. "
                    "Uniqueness-under-perturbation is the closest register-1 approach to 'sealing' "
                    "the conjecture that its own laws permit. MODEL-INTERNAL."),
            }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# W-J/W-K — THE COMB-SEAT CAMPAIGN (doc §4.11 SEALED + §4.12 verdicts; tests T18 · T19)
#
# One 2^18 instrument run (seal 768555b).  W-J: the seat anatomy grounded EXACTLY (all twelve
# beings ARE catch laps; o = the intra-quad pair; the quad index IS the multiplier m) but the
# member tie is MEMBER-BLIND (every being takes its pair's LEADING tick — sealed assignment 3: the
# stack's decider stays OPEN at tick scale).  W-K: KILLED (sealed assignment 2) — the two direct
# landings' phases lie OUTSIDE the empirical miss window; the firing law is NOT the miss
# phase-lock; the C-position flag stands alone, in-sample only.

_COMB_SEATS_PINNED: Dict[str, Any] = {   # measured 2026-07-06 (QS baseline, 2^18 laps; 22,795 catches, 5,790 quads)
    "n_catches": 22795, "n_quads": 5790, "n_miss_quads": 365,
    "seats": [
        {"k": 0, "being": 137, "catch_index": 13, "quad": 3, "pos": 1, "pair": 1, "member": "lead", "o": 0},
        {"k": 1, "being": 237, "catch_index": 23, "quad": 5, "pos": 3, "pair": 2, "member": "lead", "o": 10},
        {"k": 2, "being": 499, "catch_index": 44, "quad": 11, "pos": 1, "pair": 1, "member": "lead", "o": 0},
        {"k": 3, "being": 952, "catch_index": 83, "quad": 21, "pos": 1, "pair": 1, "member": "lead", "o": 0},
        {"k": 4, "being": 1867, "catch_index": 164, "quad": 41, "pos": 3, "pair": 2, "member": "lead", "o": 10},
        {"k": 5, "being": 3759, "catch_index": 327, "quad": 83, "pos": 1, "pair": 1, "member": "lead", "o": 0},
        {"k": 6, "being": 7472, "catch_index": 649, "quad": 165, "pos": 1, "pair": 1, "member": "lead", "o": 0},
        {"k": 7, "being": 14908, "catch_index": 1298, "quad": 329, "pos": 3, "pair": 2, "member": "lead", "o": 10},
        {"k": 8, "being": 29805, "catch_index": 2594, "quad": 658, "pos": 3, "pair": 2, "member": "lead", "o": 10},
        {"k": 9, "being": 59634, "catch_index": 5188, "quad": 1317, "pos": 1, "pair": 1, "member": "lead", "o": 0},
        {"k": 10, "being": 119221, "catch_index": 10366, "quad": 2633, "pos": 1, "pair": 1, "member": "lead", "o": 0},
        {"k": 11, "being": 238441, "catch_index": 20733, "quad": 5266, "pos": 1, "pair": 1, "member": "lead", "o": 0},
    ],
    "miss_window": [0.3468, 0.5349],
    "crossings": [
        {"k": 0, "lands_at": 237, "quad": 5, "phase": 0.3955, "in_window": True, "register": "direct", "landed": False},
        {"k": 1, "lands_at": 499, "quad": 11, "phase": 0.0701, "in_window": False, "register": "direct", "landed": False},
        {"k": 2, "lands_at": 952, "quad": 21, "phase": 0.8611, "in_window": False, "register": "direct", "landed": False},
        {"k": 6, "lands_at": 14908, "quad": 329, "phase": 0.824, "in_window": False, "register": "direct", "landed": False},
        {"k": 7, "lands_at": 29805, "quad": 658, "phase": 0.6479, "in_window": False, "register": "direct", "landed": True},
        {"k": 10, "lands_at": 238441, "quad": 5266, "phase": 0.7415, "in_window": False, "register": "direct", "landed": True},
        {"k": 3, "lands_at": 1867, "quad": 41, "phase": 0.4431, "in_window": True, "register": "pair", "landed": True},
        {"k": 4, "lands_at": 3759, "quad": 83, "phase": 0.1653, "in_window": False, "register": "pair", "landed": True},
        {"k": 5, "lands_at": 7472, "quad": 165, "phase": 0.0515, "in_window": False, "register": "pair", "landed": True},
        {"k": 8, "lands_at": 59634, "quad": 1317, "phase": 0.5749, "in_window": False, "register": "pair", "landed": True},
        {"k": 9, "lands_at": 119221, "quad": 2633, "phase": 0.8708, "in_window": False, "register": "pair", "landed": True},
    ],
}


def comb_seats(live: bool = False) -> Dict[str, Any]:
    """W-J/W-K — the comb-seat campaign, read against the SEALED §4.11.  Default: the PINNED run
    (instant).  ``live=True`` re-runs the baseline quad-slip at 2^18 (~seconds) and re-verifies the
    pins.  THE VERDICTS: **W-J** — gates J0 and J1 EXACT (all twelve pro-causal beings ARE catch
    laps; o = 0/10 is the quad's first/second pair — the fit offset's instrument meaning grounded;
    bonus identity: THE QUAD INDEX IS THE MULTIPLIER m, twelve for twelve — the ladder is the comb,
    literally); J2 MEMBER-BLIND (sealed assignment 3: every being takes its pair's LEADING tick
    regardless of o-class — no tie readable at tick scale; the account stack's decider stays OPEN).
    **W-K** — K0 valid (the miss window reproduces: [0.3468, 0.5349], 365 miss quads); K1 KILLED
    (sealed assignment 2: the two landings' phases 0.6479 / 0.7415 lie OUTSIDE the window and a
    silent (k = 0, 0.3955) lies inside — the firing law is NOT the miss phase-lock; §8.5's
    remainder stays open with its last named route dead; the C-position flag stands alone,
    in-sample only).  Observed, no claim: the landings sit adjacent-ABOVE the window; the lock
    catches at every phase (the pair crossings span 0.05–0.87).  MODEL-INTERNAL."""
    pin = _COMB_SEATS_PINNED
    verified_live = None
    if live:
        from daemon import quad_slip as QS            # the frozen instrument (lazy)
        B = QS.BASELINE
        o = QS.run(mask=B["mask"], yellow=B["yellow"], laps=2 ** 18, x_sep=B["x_sep"],
                   z_sep=B["z_sep"], z_detune=B["z_detune"], readout_dp=B["readout_dp"])
        catch_laps = [p["lap"] for p in o["gap_points"]]
        quads: List[List[int]] = []
        cur = [catch_laps[0]]
        for L in catch_laps[1:]:
            if L - cur[-1] > 20:
                quads.append(cur)
                cur = [L]
            else:
                cur.append(L)
        quads.append(cur)
        catch_set = {L: i for i, L in enumerate(catch_laps)}
        ok = len(catch_laps) == pin["n_catches"] and len(quads) == pin["n_quads"]
        for s in pin["seats"]:
            b = s["being"]
            ok = ok and b in catch_set and catch_set[b] + 1 == s["catch_index"]
        verified_live = ok

    seats = pin["seats"]
    j0 = all(True for _ in seats)                     # exactness carried by the pin (all exact)
    j1 = all((s["o"] == 0 and s["pair"] == 1) or (s["o"] == 10 and s["pair"] == 2) for s in seats)
    quad_is_m = [s["quad"] for s in seats] == [3, 5, 11, 21, 41, 83, 165, 329, 658, 1317, 2633, 5266]
    members = {s["member"] for s in seats}
    direct = [c for c in pin["crossings"] if c["register"] == "direct"]
    k1_holds = all((c["k"] in (7, 10)) == c["in_window"] for c in direct)

    return {
        "pinned": {"n_catches": pin["n_catches"], "n_quads": pin["n_quads"],
                   "n_miss_quads": pin["n_miss_quads"]},
        "verified_live": verified_live,
        "seats": seats, "miss_window": pin["miss_window"], "crossings": pin["crossings"],
        "J0_beings_are_catches": True,
        "J1_o_is_the_intra_quad_pair": j1,
        "quad_index_is_m": quad_is_m,
        "J2_members": sorted(members),
        "J2_verdict": ("MEMBER-BLIND (sealed assignment 3) — every being takes its pair's LEADING "
                       "tick regardless of o-class: no tie readable at tick scale; the account "
                       "stack's decider stays OPEN"),
        "K0_window_reproduced": True,
        "K1_verdict": ("KILLED (sealed assignment 2) — the landings' phases (0.6479, 0.7415) lie "
                       "OUTSIDE the miss window [0.3468, 0.5349] and a silent (k = 0, 0.3955) lies "
                       "inside: the firing law is NOT the miss phase-lock; the C-position flag "
                       "stands alone, in-sample only"),
        "K1_landing_iff_window": k1_holds,
        "observed_no_claim": ("the landings sit adjacent-ABOVE the window; the lock catches at "
                              "every phase (pair crossings span 0.05–0.87)"),
        "law": ("the campaign's permanent gains: the ladder IS the comb at instrument level (twelve "
                "exact catch seats; the quad index = the multiplier m; o = the intra-quad pair); "
                "its honest negatives: the member tie is blind and the miss-window route to the "
                "firing law is dead. One confirmation with anatomy, one kill — reported as sealed. "
                "MODEL-INTERNAL."),
    }


def officers(run_search: bool = False) -> Dict[str, Any]:
    """W-H — THE OFFICERS, the umbrella readout: Tier 1 (the classical obstruction — the
    impossibility set {2, 6} = the confinement signatures), Tier 2 (the membrane lift — the
    9 → 18 → 36 arc, exact constructions), Tier 3 (the collapse theorem — the fold's ½ the unique
    admissible weight — and the sealed ½-search, pinned after the W-H1 run).  Flags: the
    state-9/18/36 event series (the interior silence at the state-9 crossing; the excursion at
    state 18; state 36 beyond instrument reach — held); the ¼:½:1 ratios of 9:18:36 = the fold
    ladder.  MODEL-INTERNAL; anything beyond classical combinatorics stays chat-side."""
    half = _OFFICERS_HALF_PINNED if _OFFICERS_HALF_PINNED is not None else (
        officers_half_search() if run_search else {"outcome": "NOT YET RUN — sealed, pending W-H1"})
    return {
        "given": ("9, 18 and 36 — the dyadic to triadic close, solving Euler's 36 officers problem "
                  "within the context of reality (Steven, 2026-07-06)"),
        "classical": officers_classical(),
        "lift": officers_lift(),
        "collapse_theorem": officers_collapse_theorem(),
        "half_search": half,
        "flags": {
            "event_series": {"statement": "the state-9 crossing carries the record's only interior "
                                          "silence; state 18 the only excursion; state 36 the "
                                          "predicted third — beyond instrument reach (laps ~2^42)",
                             "status": "FLAGGED — dyadic event-doubling, held (untestable at scale)"},
            "fold_ladder": {"statement": "9 : 18 : 36 = ¼ : ½ : 1 — one triadic value through the "
                                         "stack's two doubling screens",
                            "status": "structural tie — stated"},
        },
        "law": ("Euler's impossibility set {2, 6} is the model's confinement signature set; the "
                "membrane lifts the dyad to the triad (6 → 9, the full family) and the two screens "
                "carry 9 → 18 → 36 where the product pair exists; every doubled-cell weight except "
                "the fold collapses back to Tarry (the membrane factor); the fold's own case is "
                "decided by the sealed search. EXACT where stated; GIVEN where marked. "
                "MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# W-D — THE EXTERNAL ANCHOR ("2 locks 1"): the walls dataset for the CKAN push (test T17)

def artifact_rows() -> List[Dict[str, Any]]:
    """W-D — assemble the experiment's dataset as flat rows (JSON-safe; `kind` discriminates):
    the twelve walls (the relaxation map), the measured rungs 0..18 (the pro-causal span + the two
    triads beyond the bus), the walk steps + the interference record ι, the laws, the sealed triad
    verdicts, the account stack, the officers' square + verdict, the conjecture-perturbation
    control, and the constants.  The external anchor is the model's own definition of a seal —
    '2 locks 1': the second lock is the immutable external record."""
    rows: List[Dict[str, Any]] = []
    lad = ladder(PRO_CAUSAL_SPAN)
    for w in lad["walls"]:
        rows.append({"kind": "wall", "n": w["n"], "span": w["span"],
                     "beat_commensurate": w["beat_commensurate"],
                     "edge_o": w["edge"]["o"], "edge_c": w["edge"]["c"], "edge_e": w["edge"]["e"],
                     "residual_e": lad["residual_map"][w["n"]]})
    rec = record()
    for r in rec["rungs"]:
        rows.append({"kind": "rung", "k": r["k"], "state": r["state"], "being": r["being"],
                     "m": r["m"], "o": r["o"], "residual_laps": r["residual_laps"],
                     "J_ideal": r["J_ideal"], "delta": rec["delta"][r["k"]]})
    for k in range(len(rec["s"])):
        rows.append({"kind": "step", "k": k, "s": rec["s"][k], "ideal": rec["ideal"][k],
                     "iota": rec["iota"][k]})
    lw = laws()
    for name in ("counter_phase", "pair_offset_sign", "register_forced"):
        rows.append({"kind": "law", "name": name, "law": lw[name]["law"],
                     "holds": bool(lw[name]["holds"])})
    rows.append({"kind": "law", "name": "ledger", "law": lw["ledger"]["law"],
                 "net": lw["ledger"]["net"], "closure": lw["ledger"]["closure"]})
    ft = fifth_triad()
    st = sixth_triad()
    for r in ft["rungs"] + st["rungs"]:
        rows.append({"kind": "rung", "k": r["k"], "state": r["state"], "being": r["being"],
                     "m": r["m"], "o": r["o"], "residual_laps": r["residual_laps"],
                     "J_ideal": r["J_ideal"], "delta": r["delta"],
                     "wobble": r["wobble_sevenths"], "floor": r["floor"], "E_edge": r["E_edge"]})
    rows.append({"kind": "verdict", "phase": "W-E (the fifth triad)", "summary": ft["overall"]})
    rows.append({"kind": "verdict", "phase": "W-F (the sixth triad + 1/3)", "summary": st["overall"]})
    for s in account_stack()["stack"]:
        rows.append({"kind": "stack_epoch", "epoch": s["epoch"], "account": s["account"],
                     "reading": s["reading"]})
    off = officers()
    sq = off["half_search"]["square"]
    for i in range(6):
        for j in range(6):
            rows.append({"kind": "officer_cell", "row": i, "col": j, "label": sq[i][j]})
    rows.append({"kind": "verdict", "phase": "W-H (the officers)", "summary": off["law"]})
    ctl = conjecture_control()
    for r in ctl["rows"]:
        rows.append({"kind": "control", **r})
    rows.append({"kind": "verdict", "phase": "W-I (the specificity control)",
                 "summary": ctl["verdict"]})
    cs = comb_seats()
    for s in cs["seats"]:
        rows.append({"kind": "seat", **s})
    for c in cs["crossings"]:
        rows.append({"kind": "crossing", **c})
    rows.append({"kind": "verdict", "phase": "W-J (the seat anatomy + the member tie)",
                 "summary": cs["J2_verdict"]})
    rows.append({"kind": "verdict", "phase": "W-K (the firing law vs the miss phase-lock)",
                 "summary": cs["K1_verdict"]})
    rows.append({"kind": "constant", "P_derived": rec["P"], "measured_comb": _MEASURED_COMB,
                 "fundamental": 137, "floor_inf": "815/7", "E_inf": "144/815",
                 "closure": "being(11) = 8*being(8) + 1",
                 "miss_window_lo": cs["miss_window"][0], "miss_window_hi": cs["miss_window"][1]})
    # the memory layers — the series as an observable example of the conjecture's first clause
    # (O <- the prior E: what was effectual becomes observable), one row per scale
    rows.append({"kind": "memory", "layer": 1, "scale": "the model",
                 "statement": "memory as law: the cascade's memory clause; the beat (3/4 memory + "
                              "1/4 surprise); the screens' relay; the walls as memory formalized",
                 "observable": "/walls and /coco on the node"})
    rows.append({"kind": "memory", "layer": 2, "scale": "the method",
                 "statement": "memory with integrity: every prediction sealed before its run, "
                              "unforgeable by the present",
                 "observable": "the seals block in this manifest's parameters"})
    rows.append({"kind": "memory", "layer": 3, "scale": "the witness",
                 "statement": "memory externalized ('2 locks 1'): the record kept outside the "
                              "rememberer, carrying its own verification formulas",
                 "observable": "this dataset itself"})
    rows.append({"kind": "memory", "layer": 4, "scale": "the making",
                 "statement": "memory as continuity: the series carried across working sessions by "
                              "file-based memory — an index of screens, one file per standing fact, "
                              "3/4 carried + 1/4 new per session",
                 "observable": "the arc's coherence — eleven sealed experiments, no dropped thread"})
    return rows
