#!/usr/bin/env python3
"""Live SoA test for the federation root handshake (Phase 0.5) -- the "ping itself" loopback.

Design: docs/federation-root-handshake-design.md (roadmap A0). Drives the real SoA via TestClient
(boundary disarmed, temp state): a node presents a PoW grounding (the federation engine, in-process),
the root SoA attests it, the node pings itself (anchored), operates until the window decays (not
anchored -> re-anchor), and the root bricks it (revoke -> not anchored, still authentic).

Run from the project root:
    python ooi_network/tests/test_federation_handshake_live.py
"""

import os
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

os.environ.pop("OOI_BOUNDARY_TOKEN", None)             # disarm -- the brick (admin) passes open
os.environ["OOI_VDF_MODE"] = "inline"                  # no worker pool under the sync TestClient
os.environ["OOI_STATE_DIR"] = os.path.join(tempfile.mkdtemp(prefix="ooi_fed_"), "state")

from fastapi.testclient import TestClient                # noqa: E402
from soa import mock_server as ms                        # noqa: E402
from daemon import federation as F                       # noqa: E402


def _run() -> int:
    failures, checks = 0, []
    with TestClient(ms.app) as c:
        def call(method, path, body=None):
            r = c.request(method, path, json=body) if body is not None else c.request(method, path)
            assert r.status_code == 200, f"{method} {path} -> {r.status_code}: {r.text[:200]}"
            return r.json()

        node_id = F.node_id_of("LIVE_NODE_SEED")
        grounding = F.present("MUL", [3, 3])                       # the node's PoW (in-process)

        root = call("GET", "/federation/root")
        checks.append(("root advertises an id", bool(root.get("root_id"))))

        att = call("POST", "/federation/attest",
                   {"node_id": node_id, "grounding": grounding, "decay_coefficient": 0.2})
        checks.append(("attest issues a sealed attestation",
                       att.get("node_id") == node_id and bool(att.get("root_witness"))))

        ping = call("POST", "/federation/confirm", {"node_id": node_id, "node_results": []})
        checks.append(("ping itself -> anchored", ping["anchored"] and ping["authentic"]))

        aged = call("POST", "/federation/confirm", {"node_id": node_id, "node_results": [36, 49]})
        checks.append(("operating decays the window -> not anchored",
                       not aged["anchored"] and aged["trust"]["state"] == "expired"))

        call("POST", "/federation/attest",
             {"node_id": node_id, "grounding": grounding, "decay_coefficient": 0.2})
        re = call("POST", "/federation/confirm", {"node_id": node_id, "node_results": []})
        checks.append(("re-anchor -> anchored again", re["anchored"]))

        rev = call("POST", "/admin/federation/revoke", {"node_id": node_id})
        bricked = call("POST", "/federation/confirm", {"node_id": node_id, "node_results": []})
        checks.append(("brick (revoke) -> not anchored, still authentic",
                       rev["status"] == "revoked" and bricked["authentic"] and not bricked["anchored"]))

        # build 2 -- seed-anchor derivation: the root mints a grant, the node folds it (the root never
        # sees the local seed), the node proves the fold, and the root verifies + seals it.
        node2 = F.node_id_of("LIVE_NODE_SEED_2")
        grant = call("POST", "/federation/seed-grant", {"node_id": node2})["seed_grant"]
        anchored = F.anchored_seed(grant, "NODE2_LOCAL_SECRET")     # in-process (node side)
        commitment = F.anchor_commitment(anchored)
        proof = F.anchor_proof(grant, commitment)
        g2 = F.present("MUL", [4, 4])
        a2 = call("POST", "/federation/attest",
                  {"node_id": node2, "grounding": g2,
                   "seed_anchor": {"commitment": commitment, "proof": proof}})
        checks.append(("seed-anchored attestation issued", a2.get("seed_anchored") is True))
        c2 = call("POST", "/federation/confirm", {"node_id": node2, "node_results": []})
        checks.append(("seed-anchored node anchored + seed_anchored",
                       c2["anchored"] and c2["seed_anchored"]))

        # durable revocation: the brick survives a restart -- reconstruct the registry from the
        # persisted snapshot, exactly as the SoA does on boot, then confirm it is still bricked.
        ms.federation_attestations.clear()
        for d in ms.state_store.load_federation():
            ms.federation_attestations[d["node_id"]] = F.Attestation(**d)
        after = call("POST", "/federation/confirm", {"node_id": node_id, "node_results": []})
        checks.append(("brick survives restart (durable revocation)",
                       after["revoked"] and not after["anchored"]))

    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
