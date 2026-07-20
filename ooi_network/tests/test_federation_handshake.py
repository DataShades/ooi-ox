#!/usr/bin/env python3
"""Federation root handshake (Phase 0.5) — the "ping itself" loopback, pure / in-process.

Design: docs/federation-root-handshake-design.md (roadmap A0). Proves the node<->root attestation
lifecycle on the real primitives (resolve_admitted PoW + lineage_trust window + the HMAC seal):
present -> attest -> ping -> (forge rejected) -> decay -> re-anchor -> brick. Freeze-safe.

Run from the project root:
    python ooi_network/tests/test_federation_handshake.py
"""

import os
import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

os.environ.setdefault("OOI_VDF_MODE", "inline")        # in-process grounding — no worker pool

from daemon import federation as F                      # noqa: E402

_ROOT = "TEST_ROOT_SEED"
_NODE = "TEST_NODE_SEED"


def _attest(decay=0.2, policy="dev", epoch=0):
    nid = F.node_id_of(_NODE)
    grounding = F.present("MUL", [3, 3])
    return nid, grounding, F.attest(_ROOT, nid, grounding, policy=policy, epoch=epoch, decay_coefficient=decay)


def test_present_and_attest():
    nid, g, att = _attest()
    assert F.verify_grounding(g)                        # the PoW re-arrives
    assert att is not None and att.node_id == nid
    assert att.grounding_address == g["address"]


def test_ping_round_trip_anchored():
    # the "ping itself": the node confirms its own attestation back through the root.
    _, _, att = _attest()
    out = F.confirm(_ROOT, att, node_results=[])
    assert out["anchored"] and out["authentic"] and out["reason"] == "anchored"


def test_forged_attestation_rejected():
    _, _, att = _attest()
    att.root_witness = "0" * 24                          # tampered seal
    out = F.confirm(_ROOT, att, node_results=[])
    assert not out["anchored"] and not out["authentic"] and out["reason"] == "forged"


def test_wrong_root_seed_cannot_confirm():
    _, _, att = _attest()
    out = F.confirm("SOME_OTHER_SEED", att, node_results=[])    # only the root seed confirms
    assert not out["anchored"] and not out["authentic"]


def test_bad_grounding_no_attestation():
    nid = F.node_id_of(_NODE)
    forged = {"operator": "MUL", "operands": [3, 3], "address": "deadbeef", "witness": "x", "value": 9}
    assert F.attest(_ROOT, nid, forged) is None         # PoW doesn't re-arrive -> no anchor


def test_decay_expires_then_re_anchor():
    # operating spends the window: results crossing the checkpoints expire the attestation (budget 2
    # at decay 0.2), so the node must re-present (re-anchor). Re-attesting resets to verified.
    _, _, att = _attest(decay=0.2)
    aged = F.confirm(_ROOT, att, node_results=[36, 49])         # peak 49 -> 3 strikes >= budget 2
    assert not aged["anchored"] and aged["trust"]["state"] == "expired"
    assert "re-anchor" in aged["reason"]
    _, _, att2 = _attest(decay=0.2)                             # re-present (re-consult)
    assert F.confirm(_ROOT, att2, node_results=[])["anchored"]


def test_brick_revocation():
    # the headline: the root revokes -> not anchored, though the seal is still authentic and the node
    # still runs locally (acceptance revoked, not the CPU).
    _, _, att = _attest()
    att.revoked = True
    out = F.confirm(_ROOT, att, node_results=[])
    assert out["authentic"] and not out["anchored"] and out["reason"] == "revoked"


def test_deterministic():
    a = _attest(); b = _attest()
    assert a[0] == b[0]                                  # node_id stable
    assert a[2].root_witness == b[2].root_witness        # the seal is deterministic


def test_seed_anchor_derivation():
    # build 2: the root mints a grant; the node folds it + proves the fold; the root verifies the fold
    # WITHOUT the node's local seed. A valid anchor -> seed_anchored; a bad proof -> no attestation.
    nid = F.node_id_of(_NODE)
    grant = F.seed_grant(_ROOT, nid, 0)                        # only the root can mint this
    s_anchored = F.anchored_seed(grant, "NODE_LOCAL_SECRET")   # node folds it (root never sees the secret)
    commitment = F.anchor_commitment(s_anchored)
    proof = F.anchor_proof(grant, commitment)
    assert F.verify_anchor(_ROOT, nid, 0, commitment, proof)              # the root verifies the fold
    assert not F.verify_anchor("OTHER_ROOT", nid, 0, commitment, proof)   # a different root cannot
    g = F.present("MUL", [3, 3])
    att = F.attest(_ROOT, nid, g, seed_anchor={"commitment": commitment, "proof": proof, "epoch": 0})
    assert att is not None and att.seed_anchored and att.seed_commitment == commitment
    out = F.confirm(_ROOT, att, node_results=[])
    assert out["anchored"] and out["seed_anchored"]
    # a node without the root's grant cannot anchor (bad proof) -> no attestation issued
    assert F.attest(_ROOT, nid, g, seed_anchor={"commitment": commitment, "proof": "0" * 24}) is None


def test_seed_commitment_sealed():
    # the seal binds the commitment: tampering it after issue breaks confirm (forged).
    nid = F.node_id_of(_NODE)
    grant = F.seed_grant(_ROOT, nid, 0)
    commitment = F.anchor_commitment(F.anchored_seed(grant, "X"))
    proof = F.anchor_proof(grant, commitment)
    g = F.present("MUL", [3, 3])
    att = F.attest(_ROOT, nid, g, seed_anchor={"commitment": commitment, "proof": proof})
    att.seed_commitment = "tampered" + "0" * 16              # tamper the sealed commitment
    out = F.confirm(_ROOT, att, node_results=[])
    assert not out["anchored"] and not out["authentic"]      # the seal no longer re-derives


def _main() -> int:
    tests = [test_present_and_attest, test_ping_round_trip_anchored, test_forged_attestation_rejected,
             test_wrong_root_seed_cannot_confirm, test_bad_grounding_no_attestation,
             test_decay_expires_then_re_anchor, test_brick_revocation, test_deterministic,
             test_seed_anchor_derivation, test_seed_commitment_sealed]
    fails = 0
    for t in tests:
        try:
            t()
        except AssertionError as exc:
            fails += 1
            print(f"FAIL  {t.__name__}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            fails += 1
            print(f"ERROR {t.__name__}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS  {t.__name__}")
    print(f"\n{len(tests) - fails}/{len(tests)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(_main())
