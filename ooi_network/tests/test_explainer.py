#!/usr/bin/env python3
"""Tests for the initiative explainer page (/explainer) — the plain-words account of Linked
Digital Dynamics and the OOI: the conjecture taken literally, the seal-before-run method, the
wall-ladder arc, the officers, the specificity control, and the external-anchor close.

Verifies the dashboard wiring with Flask's test client (no live server, no SoA).
Run from the project root:  python ooi_network/tests/test_explainer.py
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_ROOT))

import dashboard  # noqa: E402  (self-adds ooi_network/ to sys.path on import)


def _client():
    dashboard.server.config.update(TESTING=True)
    return dashboard.server.test_client()


def test_explainer_served():
    """GET /explainer serves the reading page with the load-bearing content present: the title, the
    why-card (bicycle science — the participants' framing), the conjecture, the derived heartbeat,
    the seal method, the officers, the register-discipline line, and the live-instrument links."""
    r = _client().get("/explainer")
    assert r.status_code == 200, r.status_code
    for marker in (b"The Universe That Refused to Close", b"1 = O + C + E", b"45.27910",
                   b"0.0007%", b"the seal", b"officers", b"Linked Digital", b"2 locks 1",
                   b"/walls", b"/unco", b"/coco", b"/onto", b"/atlas", b"/horizon",
                   b"Bicycle science", b"it takes two to lock one",
                   b"the art of bicycle maintenance", b"co-constructive optimism",
                   b"build a better bicycle", b"stay the learner"):
        assert marker in r.data, marker


def test_explainer_register_discipline():
    """The public page carries the discipline explicitly: no physics claimed; the readings held
    apart; the external anchor named."""
    r = _client().get("/explainer")
    for marker in (b"not physics", b"model-internal", b"claims no physics", b"external",
                   b"mldata.opendata.ai/dataset/walls-exp_19be23b1",
                   b"this page is the memory", b"memory machine",
                   b"what was effectual becomes observable"):
        assert marker in r.data, marker


def _main() -> int:
    tests = [test_explainer_served, test_explainer_register_discipline]
    fails = 0
    for t in tests:
        try:
            t()
            print("PASS ", t.__name__)
        except AssertionError as exc:
            fails += 1
            print("FAIL ", t.__name__, "—", exc)
        except Exception as exc:  # noqa: BLE001
            fails += 1
            print("ERROR", t.__name__, "—", type(exc).__name__, exc)
    print(f"\n{len(tests) - fails}/{len(tests)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(_main())
