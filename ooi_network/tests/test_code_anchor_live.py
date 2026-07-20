#!/usr/bin/env python3
"""Tests for the CX code-causal-history SoA endpoints (Alpha 13) -- the closed loop, via TestClient.

Drives POST /admin/code-anchor (record + publish) + GET /code-anchor/history + /code-anchor/genesis
against the real SoA app (boundary disarmed; CKAN unconfigured -> stub publish to a temp dummy node).
Covers: record genesis, the public reads, idempotency, lineage extension (chaining to the head), seal
rejection (a forged signal), and the epoch-reset mirror clear (the durable record stays on mldata).

Run from the project root:
    python ooi_network/tests/test_code_anchor_live.py
"""

import os
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

os.environ.pop("OOI_BOUNDARY_TOKEN", None)          # disarm the [EXO] boundary for the test
os.environ.pop("OOI_CKAN_URL", None)                # unconfigured CKAN -> stub publish (no live portal)
os.environ["OOI_VDF_MODE"] = "inline"
_TMP = tempfile.mkdtemp(prefix="ooi_ca_live_")
os.environ["OOI_STATE_DIR"] = os.path.join(_TMP, "state")
os.environ["OOI_CKAN_DUMMY_DIR"] = os.path.join(_TMP, "ckan_dummy")

from fastapi.testclient import TestClient            # noqa: E402
from soa import mock_server as ms                    # noqa: E402
from daemon import code_anchor as CA                 # noqa: E402


def _caller(client):
    def call(method, path, body=None):
        r = client.request(method, path, json=body) if body is not None else client.request(method, path)
        ct = r.headers.get("content-type", "")
        return r.status_code, (r.json() if ct.startswith("application/json") else {})
    return call


def _signal(files: dict, key: str, *, intent="seal", sealed_at="2026-06-24T00:00:00Z") -> dict:
    d = Path(tempfile.mkdtemp(prefix="ooi_ca_tree_"))
    for rel, content in files.items():
        p = d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    sig, _ = CA.seal_tree(d, signing_key_hex=key, persona="Starl3n", handle="github.com/starl3n",
                          statement_of_intent=intent, sealed_at=sealed_at)
    return sig


def _run() -> int:
    checks = []
    key = CA.generate_signing_key()
    s1 = _signal({"README.md": "alpha13\n", "src/a.py": "x = 1\n"}, key, intent="genesis")
    s2 = _signal({"README.md": "alpha13.1\n", "src/a.py": "x = 2\n"}, key, intent="second",
                 sealed_at="2026-06-25T00:00:00Z")

    with TestClient(ms.app) as c:
        call = _caller(c)

        st, r = call("POST", "/admin/code-anchor", {"signal": s1})
        checks.append(("record genesis -> 200, recorded, seq 0, count 1, mldata stub",
                       st == 200 and r.get("recorded") and r["node"]["seq"] == 0
                       and r["count"] == 1 and (r.get("mldata") or {}).get("ckan") == "stub"))

        st, h = call("GET", "/code-anchor/history")
        checks.append(("public history -> the genesis node",
                       st == 200 and h["count"] == 1 and h["nodes"][0]["commitment"] == s1["commitment"]))

        st, g = call("GET", "/code-anchor/genesis")
        checks.append(("public genesis -> the first node",
                       st == 200 and g["genesis"]["commitment"] == s1["commitment"]))

        st, r2 = call("POST", "/admin/code-anchor", {"signal": s1})
        checks.append(("re-record the same signal -> idempotent (not recorded, count stays 1)",
                       st == 200 and not r2.get("recorded") and r2["count"] == 1))

        st, r3 = call("POST", "/admin/code-anchor", {"signal": s2})
        checks.append(("record a second anchor -> seq 1, chained to the genesis commitment, count 2",
                       st == 200 and r3.get("recorded") and r3["node"]["seq"] == 1
                       and r3["node"]["causal_parents"] == [s1["commitment"]] and r3["count"] == 2))

        forged = dict(s1)
        forged["statement_of_intent"] = "forged -- not what was sealed"
        st, _ = call("POST", "/admin/code-anchor", {"signal": forged})
        checks.append(("a forged signal (broken seal) -> 400 rejected", st == 400))

        call("POST", "/admin/reset", {})
        st2, h2 = call("GET", "/code-anchor/history")
        checks.append(("epoch reset clears the SoA mirror (the durable record stays on mldata)",
                       st2 == 200 and h2["count"] == 0))

        st3, rh = call("POST", "/admin/code-anchor/rehydrate", {})
        reason = rh.get("reason") or ""
        checks.append(("rehydrate with mldata unconfigured -> mirror unchanged (no wipe; honest fallback)",
                       st3 == 200 and rh.get("rehydrated") is False and rh.get("count") == 0
                       and ("unconfigured" in reason or "unreachable" in reason)))

    failures = 0
    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
