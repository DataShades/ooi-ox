#!/usr/bin/env python3
"""
Tests for the Server Console route wiring — Alpha 9, Settings Phase C.

Flask test client (no live server, no SoA):
  * GET /console serves the operator console,
  * the curated /console/* admin-proxy routes are registered,
  * the destructive /admin/reset and the /genesis seed are NOT proxied.

The end-to-end token-forwarding flow (enable -> grant -> genesis via the proxy)
is verified separately against a live SoA.

Run from the project root:
    python ooi_network/tests/test_console_ui.py
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_ROOT))

import dashboard  # noqa: E402


def _client():
    dashboard.server.config.update(TESTING=True)
    return dashboard.server.test_client()


def test_console_page_served():
    r = _client().get("/console")
    assert r.status_code == 200
    assert b"OOI Server Console" in r.data
    assert b"Boundary token" in r.data
    # wired to the console API (server-owner + experimenter actions)
    for marker in (b"/console/available", b"/console/grants", b"/console/genesis"):
        assert marker in r.data, marker


def test_console_proxy_routes_registered():
    rules = {r.rule for r in dashboard.server.url_map.iter_rules()}
    for path in ("/console", "/console/available", "/console/active", "/console/grants",
                 "/console/experiments/<slug>/enable", "/console/experiments/<slug>/disable",
                 "/console/experiments/<slug>/grants", "/console/genesis",
                 "/console/experiment/<eid>/retire"):
        assert path in rules, f"missing console route: {path}"


def test_destructive_admin_endpoints_not_proxied():
    rules = {r.rule for r in dashboard.server.url_map.iter_rules()}
    # the console proxies a curated allowlist only — never the epoch reset or the seed
    assert "/admin/reset" not in rules
    assert "/genesis" not in rules
    assert not any(r.startswith("/console") and "reset" in r for r in rules)


def _main() -> int:
    tests = [
        test_console_page_served,
        test_console_proxy_routes_registered,
        test_destructive_admin_endpoints_not_proxied,
    ]
    failures = 0
    for t in tests:
        try:
            t()
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {t.__name__}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"ERROR {t.__name__}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS  {t.__name__}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_main())
