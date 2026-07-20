#!/usr/bin/env python3
"""Tests for daemon/federate_client -- the ooi-federate node-side handshake.

Drives the client orchestration against the real root SoA via a TestClient caller (boundary
disarmed, inline VDF): register -> anchored + seed_anchored; status (ping); operate -> decay -> not
anchored; re-anchor. Mirrors the federation engine's loopback, but from the node-client surface.

Run from the project root:
    python ooi_network/tests/test_federate_client.py
"""

import os
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

os.environ.pop("OOI_BOUNDARY_TOKEN", None)
os.environ["OOI_VDF_MODE"] = "inline"
os.environ["OOI_STATE_DIR"] = os.path.join(tempfile.mkdtemp(prefix="ooi_fc_"), "state")

from fastapi.testclient import TestClient                # noqa: E402
from soa import mock_server as ms                        # noqa: E402
from daemon import federate_client as FC                 # noqa: E402


def _caller(client):
    def call(method, path, body=None):
        r = client.request(method, path, json=body) if body is not None else client.request(method, path)
        assert r.status_code == 200, f"{method} {path} -> {r.status_code}: {r.text[:200]}"
        return r.json()
    return call


def _run() -> int:
    failures, checks = 0, []
    with TestClient(ms.app) as c:
        call = _caller(c)

        r = FC.register(call, "NODE_SEED_A", decay_coefficient=0.25)
        checks.append(("register -> anchored + seed_anchored + verified",
                       r["anchored"] and r["seed_anchored"] and r["trust"]["state"] == "verified"))
        checks.append(("register reports node_id + root_id", bool(r["node_id"]) and bool(r["root_id"])))

        s = FC.status(call, "NODE_SEED_A")
        checks.append(("status ping -> anchored", s["anchored"]))

        d = FC.status(call, "NODE_SEED_A", node_results=[36, 49])     # cross the checkpoints
        checks.append(("operating decays the window -> not anchored",
                       not d["anchored"] and d["trust"]["state"] == "expired"))

        r2 = FC.register(call, "NODE_SEED_A")                          # re-anchor
        checks.append(("re-anchor -> anchored again", r2["anchored"]))

        rb = FC.register(call, "NODE_SEED_B")
        checks.append(("a distinct seed -> a distinct node_id", rb["node_id"] != r["node_id"]))

    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
