"""
Signature survey core — oxexp-causal-set, the evidence instrument for Ring 4.

Ring 4 types KNOWLEDGE and verifies operators by a SIGNATURE — the reference TPU's
``18:7:2 /27`` triadic-cube (3^3 = 27) partition over the three SOLID states, plus the ``13/27``
epistemic slip — rather than by matching a classical answer.  That only holds if the signature
actually LIVES in our substrate.  This module MEASURES the substrate's statistics from first
COMPUTATIONS, so Ring 4 is grounded in evidence, not assumed from first principles.

METHOD: we move on a HYPOTHESIS basis.  The assumptions/expectations are built in as DECLARATIVE
a priori bias (the ``expectation`` of each Finding); the measured SLIP from each declared
expectation IS the evidence.  A large slip REFUTES a hypothesis (informative); a small slip
CONFIRMS it.  The declared bias is the reference frame against which a slip is even measurable.

Importable by both the CLI (``signature_survey.py``) and the SoA (the ``/signature`` apparatus
endpoint), so the substrate's measured signature can be surfaced on demand.  Read-only over the
substrate (the freeze invariant holds); deterministic + reproducible.
"""

from collections import Counter
from dataclasses import dataclass

from . import causal_alu


# ── Declared a priori bias — the reference TPU signature we measure FROM ──────────
# These are the SRS's claims.  Whether OUR substrate carries them is exactly the test.

REFERENCE_PARTITION = {"SharedHub": 18 / 27, "Deferred": 7 / 27, "Allocated": 2 / 27}  # 18:7:2 /27
REFERENCE_SLIP = 13 / 27                                        # the epistemic slip (~0.4815)

# Declared mapping (a HYPOTHESIS, open to refinement): our active regimes -> the 3 SOLID states.
#   triadic   = Triadic Closure / agreement   -> SharedHub (the knowledge node)
#   quadratic = saturation / rupture          -> Deferred  (the collision / equivocation)
#   dyadic    = a single open claim           -> Allocated (claimed, not closed)
REGIME_AS_SOLID = {"triadic": "SharedHub", "quadratic": "Deferred", "dyadic": "Allocated"}

CONFIRM_TV = 0.10        # total-variation slip below this CONFIRMS the partition hypothesis
CONFIRM_SLIP = 0.05      # |measured - reference| below this CONFIRMS a /27 target

# The precise horizon of determinism (the bounding conditions for projective linearity):
DETERMINISM_HORIZON = 110   # = 84 (NodeMatrix paired coherent states) + 26 (2x13 non-probable vector)
BIFURCATION_BITS = 22       # = 2 x 11 (past-present + forward-present causal steps) before collapse


# ── The swept operation space (declared + refinable) ─────────────────────────────

def operation_space(rng: int):
    """Deterministic enumeration of the operations the survey measures over.  Logic spans its
    full small input space; arithmetic + differential sweep a square ``[0, rng]^2``."""
    space = []
    for a in (0, 1):
        space.append(("NOT", [a]))
        for b in (0, 1):
            for op in ("AND", "OR", "XOR"):
                space.append((op, [a, b]))
    for a in range(rng + 1):
        for b in range(rng + 1):
            for op in ("ADD", "MUL", "SUB", "DIV"):
                space.append((op, [a, b]))
    return space


# ── Measurement (read-only over the substrate) ───────────────────────────────────

def measure(rng: int) -> dict:
    regimes: Counter = Counter()
    per_op: dict = {}
    witnesses: list = []
    triadic_witnesses: list = []
    claim_addrs: list = []
    triadic_claim_addrs: list = []
    drags: list = []
    for op, operands in operation_space(rng):
        out = causal_alu.resolve(op, operands)            # bare substrate readout
        c = causal_alu.claim(op, operands)                 # Ring 2 confined claim
        regimes[out["regime"]] += 1
        per_op.setdefault(op, Counter())[out["regime"]] += 1
        drags.append(out["drag"])
        claim_addrs.append(c.address)
        if out["witness"]:
            witnesses.append(out["witness"])
            if out["regime"] == "triadic":
                triadic_witnesses.append(out["witness"])
                triadic_claim_addrs.append(c.address)
    # the unit-interval '1' as it forms up (N=(N-1)+1) until it SATURATES — the proof-of-linearity
    # probe (and the natural horizon of linearity: where the projection collapses into rupture).
    acc = causal_alu._Accumulator()
    while acc.absorb_unit():
        pass
    unit_forming = list(acc.drags)
    total = sum(regimes.values())
    return {
        "total": total, "regimes": dict(regimes),
        "per_op": {k: dict(v) for k, v in per_op.items()},
        "witnesses": witnesses, "triadic_witnesses": triadic_witnesses,
        "claim_addrs": claim_addrs, "triadic_claim_addrs": triadic_claim_addrs,
        "unit_forming": unit_forming, "drags": drags,
    }


# ── Hypotheses — declared expectation, measured value, slip, verdict ──────────────

@dataclass
class Finding:
    name: str
    declares: str
    expectation: dict
    measured: dict
    slip: float
    verdict: str


def h_census(m: dict) -> Finding:
    """Foundational — establish the regime base rates (no strong prior)."""
    frac = {r: round(c / m["total"], 4) for r, c in m["regimes"].items()}
    return Finding(
        "regime-census", "foundational: establish the base rates (no strong prior)",
        {"prior": "agnostic"},
        {"counts": m["regimes"], "fractions": frac, "per_op": m["per_op"]},
        0.0, "DESCRIPTIVE",
    )


def h_linearity(m: dict) -> Finding:
    """Proof-of-linearity (the onto-epistemic frame): N=(N-1)+1 forms up to a fixed numericality
    only if the unit-interval '1' is FIXED.  A drifting '1' means numbers here are an onto-
    epistemic PROJECTION of linearity (the slip is the projection's deviation), not a grid-forming
    determinism — so an approximate partition is the predicted signature, not a near-miss."""
    seq = m["unit_forming"]
    n = len(seq)
    c = Counter(seq)
    modal = c.most_common(1)[0][0] if seq else 0
    drift = sum(1 for d in seq if d != modal) / (n or 1)
    dist = {v: round(c[v] / (n or 1), 4) for v in sorted(c)}
    return Finding(
        "proof-of-linearity", "N=(N-1)+1 forms up to a FIXED unit '1' (deterministic linearity)",
        {"fixed_unit": True, "drift": 0.0},
        {"horizon": n, "modal_unit": modal, "distinct_units": sorted(c),
         "unit_distribution": dist, "drift": round(drift, 4)},
        round(drift, 4), "DETERMINISTIC" if drift < CONFIRM_SLIP else "PROJECTIVE",
    )


def h_horizon(m: dict) -> Finding:
    """The PRECISE horizon of determinism (the bounding conditions): linearity forms up
    deterministically to 110 (= 84 + 26 -- the NodeMatrix's paired coherent states crossed by the
    2x13 non-probable vector), then carries 22 = 2x11 bits of bifurcation freedom (past-present +
    forward-present causal steps) before the projection collapses into rupture at 132."""
    seq = m["unit_forming"]
    depth = len(seq)
    declared = DETERMINISM_HORIZON + BIFURCATION_BITS
    bif = seq[DETERMINISM_HORIZON:]
    coherent_in_zone = sum(1 for d in bif if d == (Counter(seq).most_common(1)[0][0] if seq else 0))
    return Finding(
        "determinism-horizon",
        "deterministic to 110 (=84+26), then 22 (=2x11) bifurcation bits -> collapse at 132",
        {"horizon": DETERMINISM_HORIZON, "bifurcation": BIFURCATION_BITS, "collapse": declared},
        {"measured_collapse": depth, "bifurcation_zone": len(bif), "coherent_in_zone": coherent_in_zone,
         "past_present[110:121]": seq[110:121], "forward_present[121:132]": seq[121:132]},
        abs(depth - declared), "CONFIRMED" if depth == declared else "REFUTED",
    )


def h_partition(m: dict) -> Finding:
    """The 3 active (non-unit) regimes carry the SRS 18:7:2 /27 partition (declared mapping)."""
    active = {r: c for r, c in m["regimes"].items() if r in REGIME_AS_SOLID}
    tot = sum(active.values()) or 1
    measured = {REGIME_AS_SOLID[r]: c / tot for r, c in active.items()}
    states = set(REFERENCE_PARTITION) | set(measured)
    tv = 0.5 * sum(abs(measured.get(s, 0.0) - REFERENCE_PARTITION.get(s, 0.0)) for s in states)
    return Finding(
        "triadic-partition-18:7:2", "the 3 active regimes carry the SRS 18:7:2 /27 partition",
        {k: round(v, 4) for k, v in REFERENCE_PARTITION.items()},
        {k: round(v, 4) for k, v in measured.items()},
        round(tv, 4), "CONFIRMED" if tv < CONFIRM_TV else "REFUTED",
    )


def h_slip(m: dict) -> Finding:
    """Some observable lands at the 13/27 epistemic slip — probe candidates, report the closest.
    Both whole-space and active-only normalisations (the unit-heavy arithmetic washes the raw)."""
    total, regimes = m["total"], m["regimes"]
    active = sum(c for r, c in regimes.items() if r in REGIME_AS_SOLID) or 1
    cands = {}
    for r in REGIME_AS_SOLID:
        cands[f"{r}/all"] = regimes.get(r, 0) / total
        cands[f"{r}/active"] = regimes.get(r, 0) / active
    closest = min(cands, key=lambda k: abs(cands[k] - REFERENCE_SLIP))
    slip = abs(cands[closest] - REFERENCE_SLIP)
    return Finding(
        "epistemic-slip-13/27", "some observable lands at the 13/27 epistemic slip",
        {"target": round(REFERENCE_SLIP, 4)},
        {"candidates": {k: round(v, 4) for k, v in cands.items()},
         "closest": closest, "closest_value": round(cands[closest], 4)},
        round(slip, 4), "CONFIRMED" if slip < CONFIRM_SLIP else "REFUTED",
    )


def h_addressability(m: dict) -> Finding:
    """Knowledge must be uniquely addressable: distinct operations settle to distinct witnesses
    (a collision is accidental equivocation — two ops sharing one coordinate)."""
    w, tw = m["witnesses"], m["triadic_witnesses"]
    collisions = len(w) - len(set(w))
    triadic_collisions = len(tw) - len(set(tw))
    rate = collisions / (len(w) or 1)
    return Finding(
        "witness-addressability", "distinct operations settle to distinct witnesses (no equivocation)",
        {"collision_rate": 0.0},
        {"witnessed_ops": len(w), "collisions": collisions,
         "triadic_witnessed": len(tw), "triadic_collisions": triadic_collisions},
        round(rate, 4), "CONFIRMED" if collisions == 0 else "SLIP",
    )


def h_claim_addressability(m: dict) -> Finding:
    """The CONFINED claim-address (Ring 2) makes knowledge uniquely addressable where the bare
    witness equivocates: distinct operations -> distinct addresses, because the operand lineage
    breaks the path-independent collisions h_addressability exposes."""
    ca, tca = m["claim_addrs"], m["triadic_claim_addrs"]
    collisions = len(ca) - len(set(ca))
    triadic_collisions = len(tca) - len(set(tca))
    rate = collisions / (len(ca) or 1)
    return Finding(
        "claim-addressability(Ring2)", "the confined claim-address makes knowledge uniquely addressable",
        {"collision_rate": 0.0},
        {"claims": len(ca), "collisions": collisions,
         "triadic_claims": len(tca), "triadic_collisions": triadic_collisions},
        round(rate, 4), "CONFIRMED" if collisions == 0 else "SLIP",
    )


def h_drag(m: dict) -> Finding:
    """The per-op mean drag carries structure (the impedance memory), not a constant."""
    d = m["drags"]
    uniq = sorted({round(x, 2) for x in d})
    return Finding(
        "topological-drag", "the per-op mean drag carries structure (impedance memory)",
        {"prior": "structured (not constant)"},
        {"mean": round(sum(d) / (len(d) or 1), 3), "distinct_values": len(uniq),
         "min": round(min(d), 2) if d else 0, "max": round(max(d), 2) if d else 0},
        0.0, "DESCRIPTIVE",
    )


HYPOTHESES = [h_census, h_linearity, h_horizon, h_partition, h_slip,
              h_addressability, h_claim_addressability, h_drag]


# ── The epistemic slip — a PLUGGABLE signature metric (Ring 4) ────────────────────
# The slip is the projection's deviation (the onto-epistemic gap that the forward projection
# cannot see).  The DEFAULT metric is the unit-drift of the forming-up; register the number-
# theory reading (e.g. the 15:8:3:1 unit distribution) via set_slip_metric() and Ring 4 picks
# it up with no other change.

def _default_slip(m: dict) -> dict:
    """Default slip = the unit-drift of the forming-up (how far the projected '1' departs from a
    fixed unit), reported against the 13/27 reference."""
    seq = m["unit_forming"]
    n = len(seq) or 1
    modal = Counter(seq).most_common(1)[0][0] if seq else 0
    drift = sum(1 for d in seq if d != modal) / n
    return {"metric": "unit-drift", "value": round(drift, 4),
            "reference": round(REFERENCE_SLIP, 4), "delta": round(abs(drift - REFERENCE_SLIP), 4)}


_SLIP_METRIC = _default_slip


def set_slip_metric(fn) -> None:
    """Plug in a different epistemic-slip metric — ``fn(measurement) -> {metric, value, ...}``.
    The number-theory reading (15:8:3:1) drops in here without touching Ring 4 or the apparatus."""
    global _SLIP_METRIC
    _SLIP_METRIC = fn


def slip(m: dict) -> dict:
    """The epistemic-slip signature under the currently registered metric."""
    return _SLIP_METRIC(m)


def slip_of_value(value: int) -> dict:
    """The LOCAL slip at a value — the registered slip metric read on *that value's* forming-up (the
    unit-'1' drift accruing to magnitude `value`).  A per-operation decoherence reading: a
    description carried by a claim, not a gate.  Bounded (the forming-up saturates ~132) and
    read-only over the substrate ratchet (the freeze holds)."""
    acc = causal_alu._Accumulator()
    for _ in range(max(0, int(value))):
        if not acc.absorb_unit():
            break
    return _SLIP_METRIC({"unit_forming": list(acc.drags)})


def run(rng: int) -> dict:
    """Run the full survey at operand-sweep range ``rng`` -> a report
    {range, total_ops, slip, findings:[{name, declares, expectation, measured, slip, verdict}]}."""
    m = measure(rng)
    return {"range": rng, "total_ops": m["total"], "slip": slip(m),
            "findings": [h(m).__dict__ for h in HYPOTHESES]}
