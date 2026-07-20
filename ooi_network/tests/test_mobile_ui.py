#!/usr/bin/env python3
"""
Tests for the Alpha 8 responsive / consistency wiring (CR LDD-Alpha8-001/002/003).

Pure / Flask-test-client coverage (the visual responsiveness itself is verified by
the preview run):
  * the dashboard sets the mobile viewport meta tag (root-cause fix),
  * the shared OOI palette sheet is served at /shared/ooi.css,
  * the Observatory rows are tappable links to each experiment's capture_route.

Run from the project root:
    python ooi_network/tests/test_mobile_ui.py
Exit code 0 = all pass, 1 = failure.
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent   # repo root (has dashboard.py)
sys.path.insert(0, str(_ROOT))

import dashboard  # noqa: E402  (self-adds ooi_network/ to sys.path)


def _client():
    dashboard.server.config.update(TESTING=True)
    return dashboard.server.test_client()


def test_dashboard_has_viewport_meta():
    r = _client().get("/")
    assert r.status_code == 200
    assert b"width=device-width" in r.data, "dashboard must set a mobile viewport meta"


def test_shared_palette_served():
    r = _client().get("/shared/ooi.css")
    assert r.status_code == 200
    assert b"--ooi-" in r.data, "the shared OOI design tokens must be served at /shared/ooi.css"


def test_observatory_rows_are_links():
    exps = {
        "exp_x": {
            "experiment_id": "exp_x", "title": "Ephemeral Encrypted Chat",
            "slug": "encrypted_chat", "physics_engine": "pi_spigot",
            "capture_route": "/chat?experiment_id=exp_x",
            "total_slots": None, "filled": 0, "cycle_complete": False,
        },
    }
    rows = dashboard._observatory_children(exps)
    assert rows, "expected at least one Observatory row"
    card = rows[0]
    assert getattr(card, "href", None) == "/chat?experiment_id=exp_x", \
        "each Observatory row must be an html.A linking to the experiment's capture_route"
    # CR LDD-Alpha8-004: launcher cards open in a new tab.
    assert getattr(card, "target", None) == "_blank", "Observatory cards must open a new tab"


def test_observatory_empty_state():
    rows = dashboard._observatory_children({})
    assert rows and getattr(rows[0], "href", None) is None, \
        "empty Observatory shows a placeholder, not a link"


def _main() -> int:
    tests = [
        test_dashboard_has_viewport_meta,
        test_shared_palette_served,
        test_observatory_rows_are_links,
        test_observatory_empty_state,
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
