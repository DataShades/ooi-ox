"""
ooi-federate (node side) -- the federation registration client logic.
======================================================================
Drives the node<->root-SoA handshake (design: docs/federation-root-handshake-design.md) from the NODE
side, against a remote root: ``GET /federation/root`` -> ``POST /federation/seed-grant`` -> fold the
grant into the local seed (``anchored_seed`` + commitment + proof) -> ``present`` a PoW grounding (local
VDF) -> ``POST /federation/attest`` -> ``POST /federation/confirm`` (the "ping"). "2 locks 1" -- the
node cannot certify itself; the root locks it.

Caller-injected + engine-using (so it is TestClient-testable, like ``fresh_slate`` / ``doctor``): the
``bin/ooi-federate.py`` CLI injects an ``httpx`` caller + persists the local identity; tests inject a
``TestClient`` caller. **The node's private seed never leaves the device** -- only its digest
(``node_id``) and the seed-anchor commitment cross the wire. Freeze-safe: the engine reads ALU output
only; ``crypto_core`` is untouched.
"""

import hashlib
from typing import Callable, List, Optional

from daemon import federation as F

Call = Callable[..., dict]   # call(method, path, body=None) -> parsed json dict


class FederateError(Exception):
    """A handshake failure surfaced with a node-operator-friendly message."""


def operands_for(node_seed: str) -> List[int]:
    """A node-specific PoW: two operands in ``[1, 8]`` derived from the node seed -- so each node does
    its own work, reproducibly, inside the 8x8 producible space."""
    h = int(hashlib.sha256(("ooi-pow|" + str(node_seed)).encode()).hexdigest()[:12], 16)
    return [h % 8 + 1, (h >> 8) % 8 + 1]


def register(call: Call, node_seed: str, *, decay_coefficient: float = 0.25,
             operator: str = "MUL", operands: Optional[List[int]] = None) -> dict:
    """The full handshake against the root (also the re-anchor path -- it re-presents + re-attests).
    Returns ``{node_id, root_id, network, anchored, authentic, seed_anchored, trust, reason, attestation}``."""
    node_id = F.node_id_of(node_seed)
    root = call("GET", "/federation/root") or {}
    if not root.get("root_id"):
        raise FederateError("the root's /federation/root returned no root identity "
                            "(is it on Alpha 12 with /federation/* exposed?)")
    grant = (call("POST", "/federation/seed-grant", {"node_id": node_id}) or {}).get("seed_grant")
    if not grant:
        raise FederateError("the root did not issue a seed grant")
    commitment = F.anchor_commitment(F.anchored_seed(grant, node_seed))
    proof = F.anchor_proof(grant, commitment)
    grounding = F.present(operator, operands or operands_for(node_seed))
    att = call("POST", "/federation/attest", {
        "node_id": node_id, "grounding": grounding, "decay_coefficient": decay_coefficient,
        "seed_anchor": {"commitment": commitment, "proof": proof}}) or {}
    if not att.get("root_witness"):
        raise FederateError(f"attest rejected (PoW or seed-anchor did not verify): {att}")
    confirmed = call("POST", "/federation/confirm", {"node_id": node_id, "node_results": []}) or {}
    return {"node_id": node_id, "root_id": root.get("root_id"), "network": root.get("network"),
            "anchored": confirmed.get("anchored"), "authentic": confirmed.get("authentic"),
            "seed_anchored": confirmed.get("seed_anchored"), "trust": confirmed.get("trust"),
            "reason": confirmed.get("reason"), "attestation": att}


def status(call: Call, node_seed: str, *, node_results: Optional[List] = None) -> dict:
    """The "ping" -- confirm the node's current standing with the root (anchored / trust / seed_anchored).
    ``node_results`` reports the node's operations since the anchor (they decay the trust window)."""
    node_id = F.node_id_of(node_seed)
    return call("POST", "/federation/confirm",
                {"node_id": node_id, "node_results": node_results or []}) or {}
