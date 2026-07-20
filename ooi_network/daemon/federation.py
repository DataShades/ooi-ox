"""
Federation root handshake (Phase 0.5) — the node<->root-SoA attestation primitive.
====================================================================================
Design: ``docs/federation-root-handshake-design.md`` (roadmap A0). The FIRST federation
iteration: a node presents a proof-of-work grounding to the root SoA; the root witnesses it
under its seed and issues a decaying **attestation**; the node "pings itself" by confirming that
attestation back. The control lever (renew / brick) is the attestation, never the node's CPU.

**"2 locks 1" at network scale** — a node cannot certify its own state (the solitary ``1`` is
ambiguous); the root is the second, independent arrival that *locks* it.

Freeze-safe: built only on the ALU grounding (``causal_alu.resolve_admitted`` — the VDF
first-arrival), the trust-decay window (``trust_decay.lineage_trust`` — the OPERATE half), and an
``hmac`` root-seal at the ``[EXO]`` boundary. It reads their output; it never touches
``crypto_core`` (the freeze holds). Deterministic.

The seal is symmetric (HMAC under ``root_seed``): only the holder of the root seed can produce or
confirm a witness. That fits the loopback ("ping itself" round-trips to the root); independent
peer-side verification via a published root key is a documented Phase-1 refinement.
"""

import hashlib
import hmac
from dataclasses import dataclass, asdict
from typing import List, Optional

from daemon import causal_alu, trust_decay

_DEFAULT_POLICY = "dev"
_DEFAULT_DECAY = 0.2        # the dev trust budget (-> 2 strikes); the policy's window


def node_id_of(node_seed: str) -> str:
    """A node's stable public identity = a digest of its (private) seed."""
    return hashlib.sha256(("ooi-node|" + str(node_seed)).encode()).hexdigest()[:16]


def present(operator: str, operands) -> dict:
    """Node side — compute a PoW grounding to present to the root (a real VDF first-arrival)."""
    a = causal_alu.resolve_admitted(operator, list(operands))
    return {"operator": operator, "operands": list(operands),
            "address": a.address, "state": a.state, "witness": a.witness, "value": a.value}


def verify_grounding(grounding: dict) -> bool:
    """Root side — confirm the node's PoW: re-resolve its declared work and check the address
    re-arrives (``resolve_admitted`` is deterministic). (True FDV without a re-run — via the agreed
    lineage + witness — is the Phase-1 refinement; see the design's open questions.)"""
    try:
        a = causal_alu.resolve_admitted(grounding.get("operator"), list(grounding.get("operands") or []))
    except (ValueError, TypeError):
        return False
    return a.address == grounding.get("address")


# ── Seed anchor (build 2) — the deep functional protection ──────────────────────────────────────
# The root mints a per-node, per-epoch grant the node FOLDS into its operating seed; the root verifies
# the fold WITHOUT ever seeing the node's local seed or its [ENDO] interior. Stop minting the grant
# (next epoch) or revoke, and the node can no longer anchor — its fresh output is not accepted.

def seed_grant(root_seed: str, node_id: str, epoch: int = 0) -> str:
    """Root side — mint the node's seed anchor (only the root can; HMAC under root_seed)."""
    msg = f"{node_id}|seed-anchor|{epoch}".encode()
    return hmac.new(("ooi-root|" + str(root_seed)).encode(), msg, hashlib.sha256).hexdigest()[:32]


def anchored_seed(grant: str, local_seed: str) -> str:
    """Node side — fold the root's grant into the local seed = the anchored operating seed (the
    `[EXO]` value the frozen sponge runs on). The root never sees ``local_seed``."""
    return hashlib.sha256(f"{grant}|{local_seed}".encode()).hexdigest()


def anchor_commitment(anchored: str) -> str:
    """Node side — a digest commitment to the anchored seed (reveals nothing about it)."""
    return hashlib.sha256(("ooi-anchor|" + str(anchored)).encode()).hexdigest()[:24]


def anchor_proof(grant: str, commitment: str) -> str:
    """Node side — bind knowledge of the root's grant to the seed commitment (no seed leak)."""
    return hashlib.sha256(f"{grant}|{commitment}".encode()).hexdigest()[:24]


def verify_anchor(root_seed: str, node_id: str, epoch: int, commitment: str, proof: str) -> bool:
    """Root side — confirm the node folded THIS root's grant into the committed seed: re-mint the
    grant, recompute the proof, compare. Confirms the node holds the root's grant + bound it to its
    seed-commitment — **without ever seeing the seed or the `[ENDO]` interior**."""
    if not (commitment and proof):
        return False
    g = seed_grant(root_seed, node_id, int(epoch))
    return hmac.compare_digest(anchor_proof(g, commitment), proof)


def _root_witness(root_seed: str, node_id: str, policy: str, epoch: int, grounding_address: str,
                  seed_commitment: str = "") -> str:
    """The root's unforgeable binding of (node, policy, epoch, grounding, seed-commitment) under its
    authority — the seal. Only the holder of ``root_seed`` can produce or confirm it."""
    msg = f"{node_id}|{policy}|{epoch}|{grounding_address}|{seed_commitment or ''}".encode()
    return hmac.new(("ooi-root|" + str(root_seed)).encode(), msg, hashlib.sha256).hexdigest()[:24]


@dataclass
class Attestation:
    """A root-issued anchor: *node X, under policy P, at epoch E, with a decay budget* — sealed by
    ``root_witness``. ``revoked`` is the brick (set by the root; checked on confirm)."""
    node_id: str
    policy: str
    epoch: int
    decay_coefficient: float
    grounding_address: str
    root_witness: str
    revoked: bool = False
    seed_anchored: bool = False              # build 2 — the node folded the root's seed grant
    seed_commitment: Optional[str] = None    # the [EXO] commitment to the anchored seed (no [ENDO] leak)

    def public(self) -> dict:
        return asdict(self)


def attest(root_seed: str, node_id: str, grounding: dict, *, policy: str = _DEFAULT_POLICY,
           epoch: int = 0, decay_coefficient: float = _DEFAULT_DECAY,
           seed_anchor: Optional[dict] = None) -> Optional[Attestation]:
    """Root side — witness a node's *verified* grounding into the root's authority and issue an
    attestation (anchored, under policy, with a decay window). When ``seed_anchor``
    ``{commitment, proof, epoch?}`` is supplied, the root verifies the node folded its seed grant (the
    deep functional protection) and seals the commitment. Returns ``None`` if the PoW or the anchor fails."""
    if not verify_grounding(grounding):
        return None
    seed_anchored, seed_commitment = False, None
    if seed_anchor:
        commitment = seed_anchor.get("commitment")
        if not verify_anchor(root_seed, node_id, int(seed_anchor.get("epoch", epoch)),
                             commitment, seed_anchor.get("proof")):
            return None        # the node does not hold this root's seed grant — no anchor
        seed_anchored, seed_commitment = True, commitment
    rw = _root_witness(root_seed, node_id, policy, epoch, grounding.get("address", ""), seed_commitment or "")
    return Attestation(node_id=node_id, policy=policy, epoch=int(epoch),
                       decay_coefficient=float(decay_coefficient),
                       grounding_address=grounding.get("address", ""), root_witness=rw,
                       seed_anchored=seed_anchored, seed_commitment=seed_commitment)


def confirm(root_seed: str, attestation: Attestation, *, node_results: Optional[List] = None) -> dict:
    """Root side — the "ping": confirm an attestation. Re-derives the seal (authenticity), checks the
    brick (``revoked``), and reads the live trust window over the node's lineage since the anchor.
    ``anchored`` is the acceptance decision the network consumes."""
    expect = _root_witness(root_seed, attestation.node_id, attestation.policy,
                           attestation.epoch, attestation.grounding_address,
                           attestation.seed_commitment or "")
    authentic = hmac.compare_digest(expect, attestation.root_witness)
    trust = trust_decay.lineage_trust(node_results or [], attestation.decay_coefficient)
    anchored = bool(authentic and not attestation.revoked and trust["state"] != "expired")
    reason = ("anchored" if anchored
              else "forged" if not authentic
              else "revoked" if attestation.revoked
              else "trust_expired -- re-present (re-anchor) required")
    return {"anchored": anchored, "authentic": authentic, "revoked": attestation.revoked,
            "trust": trust, "node_id": attestation.node_id, "policy": attestation.policy,
            "seed_anchored": attestation.seed_anchored, "reason": reason}
