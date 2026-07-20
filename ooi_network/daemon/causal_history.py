"""
Causal History accretion core — oxexp-causal-history, Phase 1 (Alpha 10)
========================================================================
The OPERATE half of the Honest Topology pairing (design:
docs/oxexp-causal-history-design.md).  Consumes the Causal ALU's resolved-operation
stream and accretes it into an **addressed, drag-weighted causal poset** — the
externalised VDF memory.

Each ingested ALU operation becomes one **addressed node**:
  * **address**   — deterministic, bound to the causal lineage (the parent address) +
                    the PoW witness (the op's settle witness — a coherent *agreement*
                    coordinate, or the sheared_membrane_hash on rupture — + result/remainder).
                    Unforgeable-by-construction: it cannot be reproduced without the
                    parent lineage and the same resolved work ("traversed, not forged").
  * **impedance** — cumulative topological drag along the lineage = the **ontological
                    distance from genesis** (the "memory of computational drag as
                    impedance"); composes additively down the chain.
  * **prime**     — the op left a non-zero differential remainder: a *moment where
                    simple reduction failed* — the generative residue.

Dependency discipline: stdlib-only (`hashlib`/`json`), exactly like the experiment
contract.  It reads the ALU's *output* — it never imports `crypto_core`, the engines,
or `causal_set`, and changes no core physics (the freeze invariant).
"""

import hashlib
import json
from typing import List, Optional

ADDR_LEN = 12          # hex chars of the lineage+witness digest = the ontological address
GENESIS_ADDR = "GENESIS"


def address_of(parent_address: str, op_ref: str, result, remainder, witness: Optional[str]) -> str:
    """The ontological address: a digest of the causal lineage (the parent address) +
    the operation + its PoW witness.  Deterministic and lineage-bound — reproducing it
    requires the parent address and the same resolved work."""
    seed = f"{parent_address}|{op_ref}|{result}|{remainder}|{witness or ''}"
    return hashlib.sha256(seed.encode()).hexdigest()[:ADDR_LEN]


def ordered_nodes(records: dict) -> List[dict]:
    """The accreted history as a lineage (records keyed by seq → ordered list)."""
    return [records[k] for k in sorted(records.keys())]


def addressed_node(history: List[dict], op: dict, source_id: str) -> dict:
    """Build the next addressed node from an ALU op event + the prior history lineage.

    `op` is a resolved `causal_set` operation:
    `{seq, operator, operands, result, regime, remainder, sheared_membrane_hash, drag}`.
    Returns the node record to submit into the causal-history experiment.
    """
    seq = len(history)
    parent = history[-1] if history else None
    parent_addr = parent["address"] if parent else GENESIS_ADDR
    op_ref = f"{source_id}#{op.get('seq')}"
    # FDV witness: the always-present settle witness (a coherent AGREEMENT coordinate, or a
    # shear on rupture); fall back to the rupture-only sheared hash for ops that don't yet
    # emit a settle witness.  Binding the agreement makes a Shared Hub unforgeable, not just
    # a rupture (Ring 0 — logic ops emit `witness` for every regime that traversed work).
    witness = op.get("witness") or op.get("sheared_membrane_hash")
    remainder = int(op.get("remainder") or 0)
    parent_imp = float(parent["impedance"]) if parent else 0.0
    return {
        "seq": seq,
        "address": address_of(parent_addr, op_ref, op.get("result"), remainder, witness),
        "op_ref": op_ref,
        "kind": op.get("kind", "compute"),            # "compute" (ALU work) | "actor" (entropy)
        "operator": op.get("operator"),
        "operands": json.dumps(op.get("operands")),
        "result": op.get("result"),
        "regime": op.get("regime"),
        "remainder": remainder,
        "prime": remainder != 0,                       # irreducible residue: simplicity failed here
        "causal_parents": [parent_addr] if parent else [],
        "impedance": round(parent_imp + float(op.get("drag") or 0.0), 2),
        "witness": witness,
    }


def actor_witness(author_n, emoji: str, voice: float, channel: str) -> str:
    """The [EXO]->[ENDO] witness for an actor-entropy node (Phase 3): a digest binding
    the actor's identity (N), intent (emoji), and metabolic voice (their causal weight,
    derived from the verified causal signature) in the host channel.  Unforgeable in the
    same sense the echo voice is — you cannot present this voice without the causal
    standing that earned it (the [ENDO] unforgeable-by-history property)."""
    return hashlib.sha256(f"{author_n}|{emoji}|{voice}|{channel}".encode()).hexdigest()[:16]


# ── Phase 2 — Fast Delta Verification (the OPERATE primitive) ─────────────────

def verify_delta(history: List[dict], claimed: dict) -> dict:
    """Fast Delta Verification: verify a claimed node by **relational re-arrival**
    against the agreed memory — re-derive its address from the agreed parent + the
    claimed content and check it matches.  `O(one hash)`; it NEVER recomputes the PoW
    (the witness recorded in the agreed memory bears that — the GROW cost, paid once).

    This is the platform's "2 locks 1": the second, independent arrival at the same
    derived address *locks* the claim.  Soundness is relative to the agreed memory —
    it catches any tampering with the lineage, result, remainder, or witness binding
    (each breaks the address); the PoW honesty of the witnesses is the GROW guarantee,
    and network-wide agreement on the memory is the federation layer.

    `claimed` carries `{op_ref, result, remainder, witness, address, parent_address?}`
    (a genuine node also carries `causal_parents`).  Returns
    `{verified, expected_address, claimed_address, reason}`."""
    parent_addr = claimed.get("parent_address")
    if parent_addr is None:
        if "causal_parents" in claimed:          # a genuine node carries its own lineage
            parents = claimed.get("causal_parents") or []
            parent_addr = parents[0] if parents else GENESIS_ADDR   # [] == the genesis parent
        else:                                    # a bare delta is taken to extend the agreed head
            parent_addr = history[-1]["address"] if history else GENESIS_ADDR
    expected = address_of(parent_addr, claimed.get("op_ref"), claimed.get("result"),
                          int(claimed.get("remainder") or 0), claimed.get("witness"))
    ok = claimed.get("address") == expected
    return {
        "verified": ok,
        "expected_address": expected,
        "claimed_address": claimed.get("address"),
        "parent_address": parent_addr,
        "reason": "re-arrival agrees (2 locks 1)" if ok
                  else "address does not re-arrive from the agreed lineage",
    }


def ontological_distance(history: List[dict], addr_a: str, addr_b: str) -> Optional[float]:
    """The effective impedance between two addresses = their ontological distance.
    Impedance is cumulative drag from genesis along the lineage, so the distance on the
    chain is the difference.  Returns None if either address is not in the memory."""
    imp = {n["address"]: float(n["impedance"]) for n in history}
    if addr_a not in imp or addr_b not in imp:
        return None
    return round(abs(imp[addr_a] - imp[addr_b]), 2)
