#!/usr/bin/env python3
"""
Tests for the OaOooa standard protocol page routing — CR LDD-Alpha7-004.

Verifies the dashboard's terminal-screen wiring with Flask's test client (no live
server, no gateway):
  * GET /o serves the OaOooa page,
  * the no-experiment_id dead-ends on /capture and /chat redirect to
    /o?state=notfound,
  * a valid experiment_id still serves the capture/chat app.

Run from the project root:
    python ooi_network/tests/test_oaooa.py
Exit code 0 = all pass, 1 = failure.
"""

import sys
from pathlib import Path

# dashboard.py lives at the repo root (one level above ooi_network/).
_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_ROOT))

import dashboard  # noqa: E402  (self-adds ooi_network/ to sys.path on import)


def _client():
    dashboard.server.config.update(TESTING=True)
    return dashboard.server.test_client()


def test_o_page_served():
    r = _client().get("/o?state=closed")
    assert r.status_code == 200
    assert b"OaOooa" in r.data, "the /o page must render the OaOooa screen"


def test_capture_without_id_redirects_to_oaooa():
    r = _client().get("/capture")
    assert r.status_code in (301, 302), f"expected redirect, got {r.status_code}"
    assert "/o?state=notfound" in r.headers.get("Location", "")


def test_chat_without_id_redirects_to_oaooa():
    r = _client().get("/chat")
    assert r.status_code in (301, 302), f"expected redirect, got {r.status_code}"
    assert "/o?state=notfound" in r.headers.get("Location", "")


def test_capture_with_id_serves_app():
    r = _client().get("/capture?experiment_id=exp_x")
    assert r.status_code == 200
    assert b"Time Capture" in r.data, "a valid experiment_id should serve the capture app"


def _main() -> int:
    tests = [
        test_o_page_served,
        test_capture_without_id_redirects_to_oaooa,
        test_chat_without_id_redirects_to_oaooa,
        test_capture_with_id_serves_app,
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
