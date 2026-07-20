#!/usr/bin/env python3
"""
Tests for daemon/fresh_slate — the sysadmin reset + reinitialize slate (Alpha 10).

Driven end-to-end through the SoA with FastAPI's TestClient (boundary disarmed, a temp
state dir).  Asserts the slate's intentful dynamics: Epoch Reset, enable + open-grant
all, the dependency-ordered genesis (differential ALU; history paired to it; both
holographic editions; stub excluded), and the echo wiring probe on the chat host.

Run from the project root:
    python ooi_network/tests/test_fresh_slate.py
"""

import os
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

os.environ.pop("OOI_BOUNDARY_TOKEN", None)             # disarm — focus on the slate, not auth
_TMP = tempfile.mkdtemp(prefix="ooi_slate_")
os.environ["OOI_STATE_DIR"] = os.path.join(_TMP, "state")

from fastapi.testclient import TestClient                # noqa: E402
from soa import mock_server as ms                        # noqa: E402
from daemon import fresh_slate                            # noqa: E402


def _call_factory(c):
    def call(method, path, body=None):
        r = c.request(method, path, json=body) if body is not None else c.request(method, path)
        assert r.status_code == 200, f"{method} {path} -> {r.status_code}: {r.text[:200]}"
        return r.json()
    return call


def _run() -> int:
    failures = 0
    with TestClient(ms.app) as c:
        call = _call_factory(c)
        summary = fresh_slate.build_slate(
            call, holo="both", alu_stages=("differential",),
            history_source="paired", include_stub=False, fire_echo=True)

        by_slug = {}
        for g in summary["genesis"]:
            by_slug.setdefault(g["slug"], []).append(g)
        active = call("GET", "/experiments")

        checks = [
            ("epoch reset ran", summary["reset"] is not None),
            ("every available experiment opened", len(summary["opened"]) >= 6),
            ("one causal_set at the differential stage",
             len(by_slug.get("causal_set", [])) == 1
             and by_slug["causal_set"][0]["settings"]["stage"] == "differential"),
            ("causal_history paired to that causal_set id",
             len(by_slug.get("causal_history", [])) == 1
             and by_slug["causal_history"][0]["settings"]["source"]
             == by_slug["causal_set"][0]["experiment_id"]),
            ("causal_history carries the Alpha-12 trust (fdv + decay_coefficient 0.25)",
             by_slug["causal_history"][0]["settings"].get("fdv") is True
             and by_slug["causal_history"][0]["settings"].get("decay_coefficient") == 0.25),
            ("both holographic editions (toy + substrate)",
             sorted(g["settings"]["mode"] for g in by_slug.get("holographic_relativity", []))
             == ["substrate", "toy"]),
            ("encrypted_chat + reconstructed_time instantiated",
             "encrypted_chat" in by_slug and "reconstructed_time" in by_slug),
            ("stub excluded by default", "stub" not in by_slug),
            ("ontological_echoes NOT genesis'd (augmentation)", "ontological_echoes" not in by_slug),
            ("echo probe fired at the chat host",
             summary["echo"] is not None
             and summary["echo"]["host"] == by_slug["encrypted_chat"][0]["experiment_id"]),
            ("live registry matches the genesis count", len(active) == len(summary["genesis"])),
        ]
        for label, ok in checks:
            failures += 0 if ok else 1
            print(f"{'PASS ' if ok else 'FAIL '} {label}")
        print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
