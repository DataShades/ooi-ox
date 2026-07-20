"""
Trust-decay H0 harness — the calibration pass (hypothesis-led)
==============================================================
Instruments the LEAD hypothesis of ``docs/trust-decay-design.md`` on the GROW->OPERATE rig.

  **H0 (the trust unit).** Trust is the slip between onto (VDF / GROW) and onto-epistemic
  (FDV / OPERATE) time, calibrated **1:1** un-challenged and **2:1** (epistemic = 2 x onto)
  for *verifiable* trust.  *Prediction:* re-grounding every hop (1:1) carries **zero** slip and
  no differential; skipping a grounding (2:1 — the first un-grounded hop) opens a **bounded,
  checkable** differential while FDV **still catches tampering** — trust extends the window,
  never the verification.

Model.  A lineage of resolved ALU ops is accreted into an addressed causal history.  At cadence
``g`` every ``g``-th hop is GROUND (re-`potentiate` — the VDF re-run that cleans its slip to 0)
and the rest are TRUSTED (accepted on the FDV re-arrival only).  ``g`` is the epistemic:onto
ratio: ``g=1`` -> 1:1 (ground every hop), ``g=2`` -> 2:1 (one grounding per two hops; the
epistemic unit spans two onto ticks).  We measure the accumulated trusted slip and whether the
FDV re-arrival stays sound (honest hops verify; tampered hops are caught) at every cadence.

Reuses the real primitives only — ``causal_alu.resolve`` (GROW op events) + ``slip_of_value``,
``causal_history.addressed_node`` / ``verify_delta`` (OPERATE: address + FDV re-arrival).  It
reads their output; it never touches ``crypto_core`` (the freeze holds).  Deterministic (seeded).
"""

import random
from typing import Dict, List

from daemon import causal_alu, causal_history, signature

_OPS = ("ADD", "MUL")          # Stage-2 ops: results span the 8x8 producible space (slip is defined there)


def _lineage(seed: int, n: int) -> List[dict]:
    """A deterministic stream of resolved ALU ops, accreted into an addressed causal history."""
    rng = random.Random(seed)
    history: List[dict] = []
    for i in range(n):
        operator = _OPS[rng.randrange(len(_OPS))]
        operands = [rng.randint(1, 8), rng.randint(1, 8)]
        ev = causal_alu.resolve(operator, operands)
        ev["seq"] = i
        history.append(causal_history.addressed_node(history, ev, source_id="trust-h0"))
    return history


def _slip(value) -> float:
    """The local epistemic slip carried by a hop = the registered metric on its result value."""
    return float(signature.slip_of_value(int(value or 0))["value"])


def _verifiable(history: List[dict], i: int) -> Dict:
    """At a TRUSTED (un-grounded) hop: does the honest node re-arrive (FDV verified), and is a
    TAMPERED variant (a forged result) CAUGHT?  This is "trust extends the window, never the
    verification" — FDV re-derives the address from the lineage, so even a hop we *skip*
    re-grounding still catches forgery; trust is never blind."""
    node = history[i]
    honest = causal_history.verify_delta(history[:i], node)["verified"]
    tampered = dict(node)
    tampered["result"] = int(node["result"] or 0) + 1          # forge the result, keep the address
    caught = not causal_history.verify_delta(history[:i], tampered)["verified"]
    return {"honest_verified": honest, "tamper_caught": caught}


def run_h0(seed: int = 13, n: int = 64, cadences=(1, 2, 3, 4)) -> Dict:
    """Run the H0 calibration sweep over the trust ratio ``g:1`` and return the report
    (rows + the falsifiable H0 verdict).  Deterministic and reproducible."""
    history = _lineage(seed, n)
    rows = []
    for g in cadences:
        trusted = [i for i in range(len(history)) if i % g != 0]      # not a grounding hop
        checks = [_verifiable(history, i) for i in trusted]
        rows.append({
            "ratio": f"{g}:1",
            "groundings": len(history) - len(trusted),                # VDF re-runs done
            "trusted_hops": len(trusted),                             # FDV-only hops
            "accumulated_slip": round(sum(_slip(history[i]["result"]) for i in trusted), 4),
            "peak_hop_slip": round(max((_slip(history[i]["result"]) for i in trusted), default=0.0), 4),
            "fdv_all_verified": all(c["honest_verified"] for c in checks) if checks else True,
            "tamper_all_caught": all(c["tamper_caught"] for c in checks) if checks else True,
        })

    by = {r["ratio"]: r for r in rows}
    one, two = by.get("1:1"), by.get("2:1")
    h0 = {
        # 1:1 (re-ground every hop) carries no differential — nothing to trust, nothing to check.
        "no_differential_at_1to1": bool(one and one["accumulated_slip"] == 0.0 and one["trusted_hops"] == 0),
        # 2:1 (the first skipped grounding) opens a checkable differential...
        "differential_opens_at_2to1": bool(two and two["accumulated_slip"] > 0.0),
        # ...that is bounded (the forming-up saturates; no runaway slip per hop).
        "slip_bounded": all(r["peak_hop_slip"] < 1.0 for r in rows),
        # FDV stays sound at every cadence: honest hops verify, tampered hops are caught (not blind).
        "verifiable_throughout": all(r["fdv_all_verified"] and r["tamper_all_caught"] for r in rows),
        # the 2x leverage: 2:1 does about half the VDF groundings of 1:1, while staying verifiable.
        "two_to_one_leverage": bool(two and two["groundings"] <= n / 2 + 1),
    }
    h0["H0_supported"] = all(h0.values())
    return {"seed": seed, "n": n, "rows": rows, "H0": h0}


# ── H1 — the difference-of-squares checkpoints (the half-life is *checked*, not smooth) ──

def _producible_ops(max_operand: int = 8) -> Dict[int, tuple]:
    """Map each Stage-2 result value the ALU can actually produce over the operand space to a
    real ``(operator, operands)`` that yields it — MEASURED from the substrate, not assumed."""
    m: Dict[int, tuple] = {}
    for operator in _OPS:
        for a in range(max_operand + 1):
            for b in range(max_operand + 1):
                v = int(causal_alu.resolve(operator, [a, b])["result"])
                m.setdefault(v, (operator, [a, b]))
    return m


def run_h1(max_operand: int = 8, above: int = 21) -> Dict:
    """Test H1: past ``above`` the only unit-step-clean checkpoints (adjacent producible pairs —
    where a +/-1 phase transition lands on a real, addressable, FDV-re-arrivable value) are the
    difference-of-squares double-dots ``(n^2-1, n^2)``.  Each is built as real nodes and checked
    for clean FDV re-arrival + tamper-catch.  Falsifiable: a different count / non-square pair /
    a checkpoint that does not re-arrive fails H1 (promote a candidate)."""
    ops = _producible_ops(max_operand)
    prod = set(ops)
    pairs = sorted((v, v + 1) for v in prod if v > above and (v + 1) in prod)

    def _dos(lo: int, hi: int) -> bool:                      # hi = n^2, lo = n^2-1 = (n-1)(n+1)
        n = round(hi ** 0.5)
        return n * n == hi and lo == hi - 1 and (n - 1) * (n + 1) == lo

    checks: List[dict] = []
    history: List[dict] = []
    for (lo, hi) in pairs:
        re_arrive = True
        for val in (lo, hi):
            operator, operands = ops[val]
            ev = causal_alu.resolve(operator, operands)
            ev["seq"] = len(history)
            node = causal_history.addressed_node(history, ev, "trust-h1")
            parent_hist = history[:]
            history.append(node)
            verified = causal_history.verify_delta(parent_hist, node)["verified"]
            tampered = dict(node)
            tampered["result"] = int(node["result"]) + 100      # forge the result
            caught = not causal_history.verify_delta(parent_hist, tampered)["verified"]
            re_arrive = re_arrive and verified and caught
        checks.append({
            "pair": [lo, hi], "n": round(hi ** 0.5),
            "difference_of_squares": _dos(lo, hi),
            "isolated_by_gaps": (lo - 1 not in prod) and (hi + 1 not in prod),
            "both_re_arrive": re_arrive,
        })

    h1 = {
        "exactly_three_checkpoints": len(pairs) == 3,
        "all_difference_of_squares": bool(checks) and all(c["difference_of_squares"] for c in checks),
        "n_is_5_6_7": [c["n"] for c in checks] == [5, 6, 7],
        "isolated_by_gaps": bool(checks) and all(c["isolated_by_gaps"] for c in checks),
        "checkpoints_re_arrive_and_tamper_caught": bool(checks) and all(c["both_re_arrive"] for c in checks),
        "three_strikes_available": len(pairs) == 3,
    }
    h1["H1_supported"] = all(h1.values())
    return {"max_operand": max_operand, "above": above,
            "producibles_above": sorted(v for v in prod if v > above),
            "checkpoints": pairs, "checks": checks, "H1": h1}


# ── Governance — three-strikes over the checkpoints + the decay_coefficient wiring (H3) ──

_GRANT_CEILING = 0.3          # settings-grants §11: the decay_coefficient grant ceiling [0.0, 0.3]


def budget_from_decay(decay_coefficient: float) -> int:
    """Map the granted ``decay_coefficient`` to the strikes budget ``k in {1,2,3}`` (H3): a higher
    coefficient (within the ``[0.0, 0.3]`` grant ceiling) is more *liberal* — more checkpoints may
    be crossed on trust before a mandatory re-`potentiate`.  ``<= 0.1 -> 1``, ``<= 0.2 -> 2``,
    else ``3`` (clamped to the ceiling)."""
    dc = max(0.0, min(_GRANT_CEILING, float(decay_coefficient)))
    return 1 if dc <= 0.1 else 2 if dc <= 0.2 else 3


def fdv_status(strikes: int, decay_coefficient: float) -> str:
    """The trust state after crossing ``strikes`` checkpoints un-grounded, under the budget the
    ``decay_coefficient`` grants: ``verified`` (fresh) -> ``degrading`` (a strike spent, budget
    remaining) -> ``expired`` (budget exhausted; the app must re-`potentiate` before any downstream
    Triadic Closure).  This is the field the anchor design reserves on the manifest."""
    k = budget_from_decay(decay_coefficient)
    if strikes <= 0:
        return "verified"
    return "degrading" if strikes < k else "expired"


def run_strikes(max_operand: int = 8, above: int = 21) -> Dict:
    """Drive the three-strikes governance over the H1 checkpoints: a lineage crosses the three
    difference-of-squares double-dots un-grounded; under each granted budget ``k`` the trust state
    advances ``verified -> degrading -> expired``, expiring AT the ``k``-th checkpoint (a
    re-`potentiate` resets it).  Tests the state machine + the ``decay_coefficient -> budget`` map."""
    h1 = run_h1(max_operand, above)
    checkpoints = h1["checkpoints"]                       # [(24,25),(35,36),(48,49)] (FDV-verified in H1)
    bands = [(0.05, 1), (0.15, 2), (0.25, 3)]             # representative decay_coefficient per budget

    runs = []
    for dc, k in bands:
        states, expired_at = [], None
        for i, cp in enumerate(checkpoints, start=1):     # strikes = checkpoints crossed un-grounded
            st = fdv_status(i, dc)
            states.append({"checkpoint": list(cp), "strikes": i, "status": st})
            if st == "expired" and expired_at is None:
                expired_at = i
        runs.append({"decay_coefficient": dc, "budget": k, "states": states,
                     "expired_at_checkpoint": expired_at,
                     "after_repotentiate": fdv_status(0, dc)})   # re-ground resets the budget

    gov = {
        "checkpoints_re_arrive": h1["H1"]["checkpoints_re_arrive_and_tamper_caught"],
        "mapping_holds": [budget_from_decay(dc) for dc, _ in bands] == [1, 2, 3],
        "expires_at_kth_checkpoint": all(r["expired_at_checkpoint"] == r["budget"] for r in runs),
        "repotentiate_resets_to_verified": all(r["after_repotentiate"] == "verified" for r in runs),
    }
    gov["governance_supported"] = all(gov.values())
    return {"checkpoints": checkpoints, "runs": runs, "governance": gov}


# ── Robustness sweep — are H0 / H1 / governance artifacts of the defaults? ──

def run_sweep(seeds=range(30), n: int = 64, max_operands=range(4, 13), above: int = 21) -> Dict:
    """Pressure-test the engine: H0 across many seeds, H1's checkpoint structure across operand
    ranges, and governance determinism.  Reports honestly *where each holds* — in particular it
    surfaces that H1's clean three-checkpoint form is a property of the 8x8 space, not universal."""
    seeds = list(seeds)
    h0_runs = [run_h0(seed=s, n=n) for s in seeds]

    def _row(run, ratio):
        return next(x for x in run["rows"] if x["ratio"] == ratio)

    h0 = {
        "n_seeds": len(seeds),
        "all_supported": all(r["H0"]["H0_supported"] for r in h0_runs),
        "always_zero_at_1to1": all(_row(r, "1:1")["accumulated_slip"] == 0.0 for r in h0_runs),
        "always_opens_at_2to1": all(_row(r, "2:1")["accumulated_slip"] > 0.0 for r in h0_runs),
        "slip_2to1_min": round(min(_row(r, "2:1")["accumulated_slip"] for r in h0_runs), 4),
        "slip_2to1_max": round(max(_row(r, "2:1")["accumulated_slip"] for r in h0_runs), 4),
    }

    h1_rows = []
    for M in max_operands:
        checks = run_h1(max_operand=M, above=above)["checks"]
        h1_rows.append({
            "max_operand": M,
            "checkpoints": [c["pair"] for c in checks],
            "count": len(checks),
            "all_difference_of_squares": all(c["difference_of_squares"] for c in checks),
            "non_dos": [c["pair"] for c in checks if not c["difference_of_squares"]],
        })
    clean = [r["max_operand"] for r in h1_rows if r["all_difference_of_squares"] and r["count"] > 0]
    h1 = {
        "canonical_8_clean_with_3": any(r["max_operand"] == 8 and r["count"] == 3
                                        and r["all_difference_of_squares"] for r in h1_rows),
        "max_clean_operand": max(clean) if clean else None,
        "breaks_beyond_8": any(r["max_operand"] >= 9 and not r["all_difference_of_squares"] for r in h1_rows),
    }
    return {"H0": h0, "H1_rows": h1_rows, "H1": h1,
            "governance_deterministic": run_strikes() == run_strikes()}


# ── Live readout — the lineage's trust state (the value-based wiring into causal_history) ──

_CHECKPOINT_SQUARES = (25, 36, 49)     # the n^2 of the 8x8 difference-of-squares checkpoints (H1)


def strikes_of_lineage(results) -> int:
    """Value-based strike count (the confirmed model): one strike per checkpoint square the lineage's
    results have reached/passed — ``|{25, 36, 49} <= max(results)|``."""
    peak = max((int(r or 0) for r in results), default=0)
    return sum(1 for sq in _CHECKPOINT_SQUARES if sq <= peak)


def results_since_grounding(nodes) -> list:
    """The result stream after the lineage's last re-grounding — the window the live trust budget is
    measured over. Re-``potentiate`` marks the head node ``grounded``, so the strikes reset to the
    post-grounding results (a node at/before the boundary is freshly VDF-certain, so it cannot strike)."""
    grounded_seq = max((int(n.get("seq", -1)) for n in nodes if n.get("grounded")), default=-1)
    return [n.get("result") for n in nodes if int(n.get("seq", -1)) > grounded_seq]


def lineage_trust(results, decay_coefficient) -> Dict:
    """The live trust state of a causal-history lineage under the granted ``decay_coefficient``: the
    value-based strike count vs the budget -> ``verified`` / ``degrading`` / ``expired`` (+ the budget,
    strike count, and checkpoints passed — the readout the SoA surfaces on /history and /verify)."""
    peak = max((int(r or 0) for r in results), default=0)
    strikes = strikes_of_lineage(results)
    return {
        "state": fdv_status(strikes, decay_coefficient),
        "strikes": strikes,
        "budget": budget_from_decay(decay_coefficient),
        "decay_coefficient": round(float(decay_coefficient or 0.0), 4),
        "checkpoints_passed": [sq for sq in _CHECKPOINT_SQUARES if sq <= peak],
    }
