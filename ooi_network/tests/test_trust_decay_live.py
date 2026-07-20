#!/usr/bin/env python3
"""Live SoA wiring test for the trust-decay engine — docs/trust-decay-design.md.

Drives the real SoA via FastAPI's TestClient (boundary disarmed, temp state dir): genesis a Causal
ALU + a paired Causal History with a granted decay_coefficient, run ALU ops that cross the
difference-of-squares checkpoints, and assert GET /history surfaces the lineage trust state
(verified -> degrading -> expired) per the value-based strike count vs the budget.

Run from the project root:
    python ooi_network/tests/test_trust_decay_live.py
"""

import os
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

os.environ.pop("OOI_BOUNDARY_TOKEN", None)             # disarm — focus on the wiring, not auth
os.environ["OOI_VDF_MODE"] = "inline"                  # no worker pool under the sync TestClient
os.environ["OOI_STATE_DIR"] = os.path.join(tempfile.mkdtemp(prefix="ooi_trust_"), "state")

from fastapi.testclient import TestClient                # noqa: E402
from soa import mock_server as ms                        # noqa: E402


def _run() -> int:
    failures, checks = 0, []
    with TestClient(ms.app) as c:
        def call(method, path, body=None):
            r = c.request(method, path, json=body) if body is not None else c.request(method, path)
            assert r.status_code == 200, f"{method} {path} -> {r.status_code}: {r.text[:200]}"
            return r.json()

        call("POST", "/admin/reset")
        for slug in ("causal_set", "causal_history"):
            call("POST", f"/admin/experiments/{slug}/enable")
            avail = {m["slug"]: m for m in call("GET", "/experiments/available")}
            grants = {s["name"]: {"mode": "open"} for s in (avail[slug].get("settings") or [])}
            call("PUT", f"/admin/experiments/{slug}/grants", {"grants": grants})
        alu = call("POST", "/admin/experiment/genesis",
                   {"slug": "causal_set", "settings": {"stage": "arithmetic", "max_operand": 8}})["experiment_id"]
        hist = call("POST", "/admin/experiment/genesis",
                    {"slug": "causal_history",
                     "settings": {"source": alu, "fdv": True, "decay_coefficient": 0.25}})["experiment_id"]

        def trust():
            return call("GET", f"/experiments/{hist}/history")["trust"]

        t0 = trust()                                                       # empty lineage, budget 3
        checks += [("decay 0.25 grants budget 3", t0["budget"] == 3),
                   ("empty lineage verified", t0["state"] == "verified" and t0["strikes"] == 0)]

        call("POST", f"/experiments/{alu}/compute", {"operator": "MUL", "operands": [6, 6]})   # -> 36
        t1 = trust()
        checks.append(("result 36 -> 2 strikes -> degrading (budget 3)",
                       t1["strikes"] == 2 and t1["state"] == "degrading"))

        call("POST", f"/experiments/{alu}/compute", {"operator": "MUL", "operands": [7, 7]})   # -> 49
        t2 = trust()
        checks.append(("result 49 -> 3 strikes -> expired (budget 3)",
                       t2["strikes"] == 3 and t2["state"] == "expired"))

        # the GATE has teeth: an expired lineage refuses ACCEPTANCE on /verify (the node still
        # cryptographically re-arrives) until re-potentiate.
        head = call("GET", f"/experiments/{hist}/history")["nodes"][-1]
        v_exp = call("POST", f"/experiments/{hist}/verify", head)
        checks.append(("expired: re-arrives (verified) but NOT accepted",
                       v_exp["verified"] and not v_exp["accepted"]))

        # re-potentiate re-grounds the lineage -> the budget resets to verified.
        rg = call("POST", f"/experiments/{hist}/potentiate", {})
        checks.append(("re-potentiate -> re-grounded + trust verified",
                       rg["status"] == "re-grounded" and rg["trust"]["state"] == "verified"))
        checks.append(("history trust reset to verified (persisted boundary)",
                       trust()["state"] == "verified"))

        # acceptance is released: the same re-arrival is now accepted.
        v_ok = call("POST", f"/experiments/{hist}/verify", head)
        checks.append(("after re-potentiate: re-arrives AND accepted",
                       v_ok["verified"] and v_ok["accepted"]))

    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
