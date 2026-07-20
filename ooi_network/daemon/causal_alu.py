"""
Causal ALU resolver — oxexp-causal-set, Stage 1 (Alpha 9)
=========================================================
Resolves logic operations by driving the network's [ENDO] topology into one of
four physical REGIMES and reading out *which regime occurred* — never by evaluating
a boolean/arithmetic of the operands (the approved Two-Layer Rule; see
docs/oxexp-causal-set-design.md §1).

Each operation is a DM-tunnel-style triad (design §8): a `NodeMatrix` + a
`HolographicEnvelope` — the only place H_d / saturation / rupture live.  Operands are
encoded into the physics as ratchet injections (the EXO→ENDO bridge, §3); the
*operator* decides the injection pattern; the regime that emerges is mapped to a
result via a fixed lookup table — the one place a result is produced, and it never
touches the operands.

Four referentials → physical regimes (§4):
  unit       — no claim: the baseline VDF tick.
  dyadic     — one vector claimed.
  triadic    — Triadic Closure: both gate slots (O and C) claimed → agreement.
  quadratic  — saturation: H_d ≥ H_D_SATURATION → bounded rupture → equivocation to 0.

Stages 1-3 (logic AND/OR/NOT/XOR · arithmetic ADD/MUL · differential SUB/DIV).  This
module imports `crypto_core`, so it lives in `daemon/` (not in the stdlib-only
plugin); the plugin + SoA wire it in.
"""

import hashlib
from dataclasses import dataclass
from typing import List, Optional

from .crypto_core import (
    NodeMatrix, HolographicEnvelope, calculate_drag_coefficient, H_D_SATURATION,
)

ENGINE = "causal_set"

# Δ injected on a destructive collision: a far-stratum mismatch blueshifts H_d past
# saturation within a few ticks (the measured ~2-packet cross-stratum rupture —
# tests/test_physics_conformance.py).  Bounded so a collision never spins forever.
_COLLISION_DELTA = -10.0
_SAT_CAP = 24

# The four referentials, as an ordered vocabulary (reference only; not arithmetic).
REGIMES = ("unit", "dyadic", "triadic", "quadratic")


def _telemetry(drags: list) -> dict:
    """Per-operation metabolic signature: the mean topological drag the substate
    carried while resolving, and the number of ratchet ticks (work).  Telemetry,
    not the ALU result — surfaced so the simulator can baseline the engine."""
    if not drags:
        return {"drag": 0.0, "ticks": 0}
    return {"drag": round(sum(drags) / len(drags), 2), "ticks": len(drags)}


def _settle_witness(state) -> Optional[str]:
    """Capture the **FDV settle witness** for any triad-like substate (`_Triad` /
    `_Accumulator` / `_Differential`): the sheared membrane on rupture, else the coherent
    membrane coordinate it traversed to.  Gated on `drags` so a settle that did **no**
    traversal stays witness-light — it is not a knowledge node (its address binds no PoW,
    so it is honestly un-FDV-able).  Reads the envelope membrane read-only (the freeze
    invariant holds).  This lets `causal_history` address — and `verify_delta` re-arrive on
    — a coherent *agreement* (a Shared Hub), not only a rupture."""
    if state.witness is None:
        if state.sheared_membrane_hash is not None:
            state.witness = state.sheared_membrane_hash      # rupture: the sheared coordinate
        elif state.drags:                                    # >=1 ratchet tick of real work
            state.witness = state._env.membrane_hash()       # the agreement coordinate
    return state.witness


class _Triad:
    """One operation's DM-tunnel-style triad: a matrix + envelope + an O/C gate."""

    def __init__(self, engine: str = ENGINE):
        self._m = NodeMatrix()
        self._env = HolographicEnvelope()
        self._engine = engine
        self._O: Optional[str] = None      # the two Triadic-Closure slots
        self._C: Optional[str] = None
        self.ruptured: bool = False
        self.sheared_membrane_hash: Optional[str] = None
        self.witness: Optional[str] = None  # FDV re-arrival coordinate at settle (agreement or shear)
        self.drags: list = []              # topological drag per ratchet tick (telemetry)

    def _tick(self, harmonic: bytes, delta: float) -> None:
        """One VDF pass-through — the Unit-Interval Measure.  Ratchets the matrix
        and feeds the exhaust to the envelope; trips the exhaust valve on saturation."""
        drag = calculate_drag_coefficient(self._m.derive_target(),
                                          self._m.get_hash(), self._engine)
        exhaust, drag_int = self._m.ratchet(harmonic, drag)
        self._env.absorb_exhaust(exhaust, drag_int, delta=delta)
        self.drags.append(drag_int)
        if not self.ruptured and self._env.compute_hd() >= H_D_SATURATION:
            # Exhaust valve: a bounded HORIZON_RUPTURE scoped to THIS operation
            # triad (the channel survives).  Records the sheared membrane witness.
            self.ruptured = True
            self.sheared_membrane_hash = self._env.membrane_hash()

    def _saturate(self, harmonic: bytes) -> None:
        for _ in range(_SAT_CAP):
            self._tick(harmonic, _COLLISION_DELTA)
            if self.ruptured:
                return

    def claim(self, target: str, destructive: bool) -> None:
        """Inject one operand as a claim on `target` (the EXO→ENDO bridge)."""
        if self.ruptured:
            return
        h = hashlib.sha256(target.encode()).digest()
        occupied = target in (self._O, self._C)
        if occupied:
            if destructive:
                self._saturate(h)          # collision → quadratic saturation
            else:
                self._tick(h, 0.0)         # coherent repeat → idempotent (stays dyadic)
        elif self._O is None:
            self._tick(h, 0.0)
            self._O = target               # first claim → dyadic
        elif self._C is None:
            self._tick(h, 0.0)
            self._C = target               # second distinct claim → Triadic Closure
        else:
            self._saturate(h)              # a third distinct claim over-fills → saturate

    def regime(self) -> str:
        if self.ruptured:
            return "quadratic"
        if self._O is not None and self._C is not None:
            return "triadic"
        if self._O is not None:
            return "dyadic"
        return "unit"

    def seal(self) -> Optional[str]:
        """Capture this triad's FDV settle witness (the agreement coordinate, or the
        sheared membrane on rupture) — see `_settle_witness`."""
        return _settle_witness(self)


@dataclass(frozen=True)
class _Plan:
    shared: bool        # both operands claim the same vector?
    destructive: bool   # a repeat claim collides destructively (→ saturation)?
    baseline: bool      # inject an implicit baseline-1 claim first (NOT)?


# The operator decides the INJECTION PATTERN — not the answer.
_PLANS = {
    "AND": _Plan(shared=False, destructive=False, baseline=False),
    "OR":  _Plan(shared=True,  destructive=False, baseline=False),
    "XOR": _Plan(shared=True,  destructive=True,  baseline=False),
    "NOT": _Plan(shared=True,  destructive=True,  baseline=True),
}

# Readout: (operator, regime) → result.  A fixed lookup keyed by the *physical
# regime* — the only place a result is produced, and it never touches the operands.
_RESULT = {
    "AND": {"unit": 0, "dyadic": 0, "triadic": 1, "quadratic": 0},
    "OR":  {"unit": 0, "dyadic": 1, "triadic": 1, "quadratic": 1},
    "XOR": {"unit": 0, "dyadic": 1, "triadic": 0, "quadratic": 0},
    "NOT": {"unit": 1, "dyadic": 1, "triadic": 1, "quadratic": 0},
}

_SHARED = "vec::S"
_DISTINCT = ("vec::O", "vec::C", "vec::X")

LOGIC_OPS = ("AND", "OR", "NOT", "XOR")
ARITH_OPS = ("ADD", "MUL")                 # Stage 2 — endothermic scaling
DIFF_OPS = ("SUB", "DIV")                  # Stage 3 — differential (excision)
OPERATORS = LOGIC_OPS + ARITH_OPS + DIFF_OPS

# Which operators each ALU stage unlocks (gated by the experiment's `stage`
# setting at the SoA).  Stages are CUMULATIVE — each presupposes the prior settled
# (design §9), so its vocabulary includes the earlier ops.  Only implemented stages
# are listed; an unimplemented stage falls back to logic-only (ops_for_stage).
_STAGE_OPS = {
    "logic": set(LOGIC_OPS),
    "arithmetic": set(LOGIC_OPS) | set(ARITH_OPS),
    "differential": set(LOGIC_OPS) | set(ARITH_OPS) | set(DIFF_OPS),
}


def ops_for_stage(stage: str) -> set:
    """The operators available in `stage` (defaults to the logic stage)."""
    return _STAGE_OPS.get(stage, set(LOGIC_OPS))


def _resolve_logic(op: str, operands) -> dict:
    """Stage 1 — resolve a logic op through the triad's regime (see _Triad)."""
    plan = _PLANS[op]
    triad = _Triad()
    if plan.baseline:
        triad.claim(_SHARED, destructive=plan.destructive)   # implicit unit/1
    distinct = iter(_DISTINCT)
    for bit in operands:
        if bit:                       # encode the input into the physics (bridge)
            target = _SHARED if plan.shared else next(distinct)
            triad.claim(target, destructive=plan.destructive)
    regime = triad.regime()
    triad.seal()                          # capture the FDV re-arrival witness (agreement or shear)
    return {
        "operator": op, "operands": list(operands), "regime": regime,
        "result": _RESULT[op][regime], "remainder": 0,
        "witness": triad.witness,
        "sheared_membrane_hash": triad.sheared_membrane_hash,
        **_telemetry(triad.drags),
    }


# ── Stage 2 — Addition & Multiplication (endothermic scaling) ─────────────────
# "Mass" is discrete Unit-Interval Measures absorbed by the substate.  Addition
# concatenates the operands' unit streams (succession); multiplication compounds
# them (nested groups; any 0 annihilates).  The result is the substate's metabolic
# tick tally at the exothermic release — read from the physics, never computed as
# a+b / a*b (the operands drive the injection loops; the substate counts its own
# ticks).  A tally beyond capacity over-fills the membrane → quadratic rupture.

_UNIT_HARMONIC = hashlib.sha256(b"causal-set::unit-interval").digest()
_MASS_DELTA = 0.0       # clean accumulation: H_d does not climb from Δ for valid mass
_MASS_CAP = 4096        # capacity: a tally beyond this over-fills → quadratic


class _Accumulator:
    """Endothermic scaling triad: absorbs Unit-Interval Measures as discrete mass;
    the exothermic release is the accumulated tick count (Stage 2)."""

    def __init__(self, engine: str = ENGINE):
        self._m = NodeMatrix()
        self._env = HolographicEnvelope()
        self._engine = engine
        self.mass: int = 0
        self.ruptured: bool = False
        self.sheared_membrane_hash: Optional[str] = None
        self.witness: Optional[str] = None  # FDV settle witness (see _settle_witness)
        self.drags: list = []              # topological drag per ratchet tick (telemetry)

    def absorb_unit(self) -> bool:
        """One Unit-Interval Measure → +1 mass.  Returns False once saturated."""
        if self.ruptured:
            return False
        drag = calculate_drag_coefficient(self._m.derive_target(),
                                          self._m.get_hash(), self._engine)
        exhaust, drag_int = self._m.ratchet(_UNIT_HARMONIC, drag)
        self._env.absorb_exhaust(exhaust, drag_int, delta=_MASS_DELTA)
        self.drags.append(drag_int)
        self.mass += 1                       # the substate's metabolic clock advances
        if self.mass >= _MASS_CAP or self._env.compute_hd() >= H_D_SATURATION:
            self.ruptured = True             # capacity exceeded → over-fill
            self.sheared_membrane_hash = self._env.membrane_hash()
            return False
        return True


def _resolve_arith(op: str, operands) -> dict:
    """Stage 2 — resolve ADD/MUL by absorbing the operands as unit-interval mass."""
    counts = [max(0, int(v)) for v in operands]
    acc = _Accumulator()

    if op == "ADD":
        for c in counts:                     # concatenate the operands' unit streams
            for _ in range(c):
                if not acc.absorb_unit():
                    break
            if acc.ruptured:
                break
    else:  # MUL — geometric compounding (nested groups; any 0 annihilates)
        def _compound(idx: int) -> None:
            if acc.ruptured:
                return
            if idx == len(counts):
                acc.absorb_unit()            # one unit-interval per combination
                return
            for _ in range(counts[idx]):
                if acc.ruptured:
                    return
                _compound(idx + 1)
        if counts:
            _compound(0)

    _settle_witness(acc)                  # FDV settle witness (agreement coordinate or shear)
    return {
        "operator": op, "operands": list(operands),
        "regime": "quadratic" if acc.ruptured else "unit",
        "result": acc.mass, "remainder": 0,
        "witness": acc.witness,
        "sheared_membrane_hash": acc.sheared_membrane_hash,
        **_telemetry(acc.drags),
    }


# ── Stage 3 — Subtraction & Division (differential / excision) ────────────────
# The inverse of Stage 2: the substate first ACCUMULATES operand A's unit-interval
# mass, then EXCISES mass as algorithmic exhaust (the returned 6×6 buffer — design
# §9).  SUB excises operand B once and ejects the remaining mass; DIV excises B-sized
# groups repeatedly and the result is how many full groups the substate sustained
# (the excision-cycle tally).  Over-excision past the genesis baseline (B > A), or a
# div-by-zero, tears the operation tunnel → bounded HORIZON_RUPTURE → equivocation to
# 0.  The operands drive the build/excise loops; the result is read from the
# substate's own remaining mass / cycle tally — never computed as a−b / a//b.

_EXCISE_HARMONIC = hashlib.sha256(b"causal-set::excise").digest()


class _Differential:
    """Differential triad (Stage 3): accumulates unit-interval mass, then releases it
    as exhaust.  Releasing at the genesis baseline (mass 0) is over-excision — the
    differential exhaust blueshifts H_d past saturation and the tunnel ruptures."""

    def __init__(self, engine: str = ENGINE):
        self._m = NodeMatrix()
        self._env = HolographicEnvelope()
        self._engine = engine
        self.mass: int = 0
        self.ruptured: bool = False
        self.sheared_membrane_hash: Optional[str] = None
        self.witness: Optional[str] = None  # FDV settle witness (see _settle_witness)
        self.drags: list = []              # topological drag per ratchet tick (telemetry)

    def _tick(self, harmonic: bytes, delta: float) -> None:
        drag = calculate_drag_coefficient(self._m.derive_target(),
                                          self._m.get_hash(), self._engine)
        exhaust, drag_int = self._m.ratchet(harmonic, drag)
        self._env.absorb_exhaust(exhaust, drag_int, delta=delta)
        self.drags.append(drag_int)
        if not self.ruptured and self._env.compute_hd() >= H_D_SATURATION:
            self.ruptured = True
            self.sheared_membrane_hash = self._env.membrane_hash()

    def absorb_unit(self) -> bool:
        """Accumulate one Unit-Interval Measure → +1 mass (succession)."""
        if self.ruptured:
            return False
        self._tick(_UNIT_HARMONIC, _MASS_DELTA)
        self.mass += 1
        return not self.ruptured

    def excise_unit(self) -> bool:
        """Release one unit of mass as exhaust.  At the genesis baseline this is
        over-excision: the exhaust drives H_d past saturation → rupture (returns
        False).  Returns True on a clean release while mass remains."""
        if self.ruptured:
            return False
        if self.mass <= 0:
            for _ in range(_SAT_CAP):          # over-excision tears past genesis
                self._tick(_EXCISE_HARMONIC, _COLLISION_DELTA)
                if self.ruptured:
                    break
            return False
        self._tick(_EXCISE_HARMONIC, _MASS_DELTA)   # clean release while mass remains
        self.mass -= 1
        return not self.ruptured

    def force_rupture(self) -> None:
        """Div-by-zero: an instant HORIZON_RUPTURE (force H_d past saturation now)."""
        if self.ruptured:
            return
        for _ in range(_SAT_CAP):
            self._tick(_EXCISE_HARMONIC, _COLLISION_DELTA)
            if self.ruptured:
                return


def _resolve_diff(op: str, operands) -> dict:
    """Stage 3 — resolve SUB/DIV by excising unit-interval mass (the differential)."""
    counts = [max(0, int(v)) for v in operands]
    a = counts[0] if counts else 0
    b = counts[1] if len(counts) > 1 else 0
    diff = _Differential()
    remainder = 0                            # the residue (surfaced for oxexp-causal-history)

    for _ in range(a):                       # stage one: accumulate operand A's mass
        if not diff.absorb_unit():
            break

    if op == "SUB":
        for _ in range(b):                   # stage two: excise operand B's mass
            if not diff.excise_unit():
                break
        result = diff.mass                   # the stabilised remaining mass
        if diff.ruptured:
            remainder = max(0, b - a)        # over-excision deficit (what couldn't be excised)
    elif b == 0:
        diff.force_rupture()                 # div-by-zero → instant rupture
        result = 0
    else:  # DIV — repeated excision; quotient = the full B-groups the substate sustained
        result = 0
        while not diff.ruptured and diff.mass >= b:
            for _ in range(b):               # excise one full B-group
                diff.excise_unit()
            result += 1                      # one sustained group = one excision cycle
        remainder = diff.mass                # the leftover mass = a mod b (the residue)

    if diff.ruptured:
        regime, result = "quadratic", 0      # over-excision / div-by-zero → equivocate to 0
    elif result > 0:
        regime = "triadic"                   # stabilised with a definite ejected result
    else:
        regime = "unit"                      # returned to the genesis baseline

    _settle_witness(diff)                 # FDV settle witness (agreement coordinate or shear)
    return {
        "operator": op, "operands": list(operands), "regime": regime,
        "result": result, "remainder": remainder,
        "witness": diff.witness,
        "sheared_membrane_hash": diff.sheared_membrane_hash,
        **_telemetry(diff.drags),
    }


def resolve(operator: str, operands: List[int]) -> dict:
    """Resolve one ALU operation through the topology.

    Stage 1 logic (AND/OR/NOT/XOR) resolves via the triad's regime; Stage 2
    arithmetic (ADD/MUL) via unit-interval mass accumulation; Stage 3 differential
    (SUB/DIV) via mass excision.  Returns `{operator, operands, regime, result, witness,
    sheared_membrane_hash}` — the result is always read from the physics, never from
    arithmetic on the operands.  `witness` (logic ops) is the **FDV re-arrival coordinate**
    at settle (the coherent agreement coordinate, or the sheared membrane on rupture), so a
    coherent agreement — a Shared Hub — is addressable, not only a rupture.
    """
    op = operator.upper()
    if op in LOGIC_OPS:
        return _resolve_logic(op, operands)
    if op in ARITH_OPS:
        return _resolve_arith(op, operands)
    if op in DIFF_OPS:
        return _resolve_diff(op, operands)
    raise ValueError(f"unknown operator '{operator}'")


# ── Ring 2 — the Claim: operands are claims; the witness is CONFINED by their lineage ────
# Build up from primitives (path-dependent, pro-causal): the physical primitive — the truth
# table + its horizon witness from resolve() — is left UNTOUCHED (the freeze holds, the
# primitives stay stable), and the operand claim-addresses CONFINE that witness.  So the
# witness is path-dependent BY LINEAGE: *which* `6` (a verified state vs a hypothetical; a 6
# grown from 3+3 vs a primitive 6) confines a different witness + address.  A falsified
# operand-claim no longer re-arrives — the claim is "squeezed" out (sheared).  Additive: the
# dict `resolve()` path (the /compute UI, the simulator, Stages 1-3) is unchanged.

_ADDR_LEN = 12          # hex chars of a claim address (matches causal_history.ADDR_LEN)


@dataclass(frozen=True)
class Claim:
    """An ALU value as a CLAIM — a value with an onto-epistemic address + a verified state.
    `state` is a *statement of state* (potentiated; its lineage was grown) or a *statement of
    hypothetical state* (asserted + addressable, not yet grown — Ring 3 potentiates it via
    VDF).  `witness` is the horizon coordinate confined by the operand lineage."""
    value: int
    address: str
    regime: str
    witness: Optional[str]
    state: str                      # "state" | "hypothetical"
    operator: Optional[str] = None
    operand_addresses: tuple = ()


def literal_claim(value: int) -> "Claim":
    """A bare value entering the claim layer — an *asserted hypothetical*: addressable, but
    not lineage-grown (it potentiates to a state only via VDF — Ring 3)."""
    addr = hashlib.sha256(f"literal::{int(value)}".encode()).hexdigest()[:_ADDR_LEN]
    return Claim(int(value), addr, "unit", None, "hypothetical")


def _confine(horizon: Optional[str], operand_addresses) -> Optional[str]:
    """Confine the physical horizon witness by the operand claim-addresses — the primitive
    bound by the claims it was built from (path-dependent by lineage).  None stays None (a
    no-traversal settle has no horizon to confine)."""
    if horizon is None:
        return None
    return hashlib.sha256((horizon + "|" + "|".join(operand_addresses)).encode()).hexdigest()[:16]


def _claim_address(operator: str, operand_addresses, result, remainder, witness) -> str:
    """The operation's intrinsic claim address — binds the OPERANDS (their lineage), the
    operator, the result/remainder and the confined witness.  This is what distinguishes
    ADD[claim_2, claim_1] from ADD[claim_3, claim_0] (the Ring-1 gap, closed)."""
    seed = f"{operator}|{'|'.join(operand_addresses)}|{result}|{remainder}|{witness or ''}"
    return hashlib.sha256(seed.encode()).hexdigest()[:_ADDR_LEN]


def claim(operator: str, operands) -> "Claim":
    """Resolve an operation over operand CLAIMS into a result Claim (Ring 2).

    The truth tables are unchanged — `resolve()` produces the physical primitive — and the
    operand claim-addresses CONFINE its witness (path-dependent by lineage) and BIND the
    result's address.  Bare values are wrapped as hypothetical literal claims.  The result is
    a *state* only if every operand is a *state*, else a *hypothetical* (Ring 3 potentiates)."""
    ops = [o if isinstance(o, Claim) else literal_claim(o) for o in operands]
    out = resolve(operator, [o.value for o in ops])         # the physical primitive (untouched)
    addrs = tuple(o.address for o in ops)
    confined = _confine(out.get("witness"), addrs)
    state = "state" if ops and all(o.state == "state" for o in ops) else "hypothetical"
    addr = _claim_address(operator, addrs, out["result"], out["remainder"], confined)
    return Claim(out["result"], addr, out["regime"], confined, state,
                 operator=operator.upper(), operand_addresses=addrs)


# ── Ring 3 — potentiation + the VDF-grounding admission (grow then verify) ────────
# Built from first COMPUTATIONS, not first principles: a hypothetical (an asserted value, the
# "agreed-to-not-be") becomes a *statement of state* (existence) only by REAL computation —
# growing the value through the substrate's own unit-interval ratchet (the active substrate, B)
# until it settles a witnessed coordinate (the proof-of-computation; the 0->1 chirality).  FDV
# (the fast, stationary readout, A) admits ONLY a grown state; a hypothetical is refused and
# routed to `potentiate` (VDF).  "Grow then verify" = active substrate (B) then stationary
# observer (A).  All of this is above the freeze line — it only READS the ratchet; the substrate
# stays frozen (the walls of the arena).  The MECHANISM is theory-agnostic: the educational
# models — the theories of learnable helpfulness — are built and tested ON it, not baked in.

def potentiate(claim_in: "Claim") -> "Claim":
    """Grow a hypothetical into a *statement of state* by REAL computation (the VDF grounding).

    Reuses the substrate's own unit-interval ratchet (`_Accumulator`) to grow the claim's value
    to a witnessed coordinate — the proof that the value was COMPUTED, not asserted.  Idempotent
    on a state.  A value of 0 is the non-existence baseline: grown by the empty computation
    (witness-light — there is nothing to externalise).  Reads the ratchet only; the freeze holds."""
    if claim_in.state == "state":
        return claim_in                              # already grown (idempotent)
    acc = _Accumulator()
    for _ in range(max(0, int(claim_in.value))):     # grow the value as unit-interval mass (real work)
        if not acc.absorb_unit():
            break
    _settle_witness(acc)                             # the grown coordinate (proof-of-computation)
    witness = (_confine(acc.witness, claim_in.operand_addresses)
               if claim_in.operand_addresses else acc.witness)
    return Claim(claim_in.value, claim_in.address, claim_in.regime, witness, "state",
                 operator=claim_in.operator, operand_addresses=claim_in.operand_addresses)


def admit(claim_in: "Claim") -> bool:
    """The VDF-grounding admission: FDV (the fast, stationary readout — A) admits ONLY a
    *statement of state* (a grown existence).  A *hypothetical* is refused — it must first be
    grown via `potentiate` (VDF — the active substrate, B)."""
    return claim_in.state == "state"


def resolve_admitted(operator: str, operands) -> "Claim":
    """Resolve with the admission applied: every hypothetical operand is first GROWN
    (`potentiate` — VDF / active B), so the result is an admissible *statement of state*
    (FDV-fast — A).  'Grow then verify.'  Where bare `claim()` over un-grown literals yields a
    hypothetical, this yields an admitted state of the same value + identity."""
    ops = [o if isinstance(o, Claim) else literal_claim(o) for o in operands]
    return claim(operator, [potentiate(o) for o in ops])


# ── Ring 4 — knowledge typing (the third causal-dynamical entity) ─────────────────
# A claim is typed against the precise structure: a grown, admissible *state* (Ring 3) whose
# value lies WITHIN the determinism horizon is KNOWLEDGE — a verified Shared Hub, the third entity
# (neither an [ENDO] private result nor an [EXO] asserted input).  An un-grown claim is a
# HYPOTHESIS; a grown claim whose value runs past the horizon (into the 2x11 bifurcation zone) is
# a CONJECTURE — free, not determined.  The epistemic SLIP is the substrate-level signature
# (daemon.signature.slip — a pluggable metric); knowledge typing here is per-claim + structural.

KNOWLEDGE_HORIZON = 110       # mirrors daemon.signature.DETERMINISM_HORIZON (= 84 + 26)


def knowledge_type(claim_in: "Claim") -> str:
    """Type a claim: 'hypothesis' (not grown), 'conjecture' (a grown state but beyond the
    determinism horizon — in the bifurcation / free zone), or 'knowledge' (a grown state within
    the horizon = a verified Shared Hub, the third entity)."""
    if claim_in.state != "state":
        return "hypothesis"
    if int(claim_in.value) > KNOWLEDGE_HORIZON:
        return "conjecture"
    return "knowledge"
