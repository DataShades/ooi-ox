#!/usr/bin/env python3
"""
Tests for the Causal ALU participant compute UI route — Alpha 9 (oxexp-causal-set).

Verifies the dashboard wiring with Flask's test client (no live server, no SoA):
  * GET /alu?experiment_id=… serves the compute UI,
  * GET /alu with no experiment_id dead-ends on /o?state=notfound.

Run from the project root:
    python ooi_network/tests/test_causal_ui.py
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


def test_alu_page_served_with_id():
    r = _client().get("/alu?experiment_id=exp_x")
    assert r.status_code == 200
    assert b"Causal ALU" in r.data, "a valid experiment_id should serve the compute UI"
    assert b"/compute" in r.data and b"/experiment-info" in r.data, \
        "the UI must POST to /compute and resolve via /experiment-info"


def test_alu_without_id_redirects_to_oaooa():
    r = _client().get("/alu")
    assert r.status_code in (301, 302), f"expected redirect, got {r.status_code}"
    assert "/o?state=notfound" in r.headers.get("Location", "")


def test_alu_ui_exposes_differential_stage_ops():
    # Stage 3 (Alpha 10): the differential stage + its SUB/DIV ops are wired into the
    # stage->ops map the UI renders from.
    r = _client().get("/alu?experiment_id=exp_x")
    for marker in (b"differential", b"SUB", b"DIV"):
        assert marker in r.data, marker


def test_alu_ui_surfaces_the_claim():
    # Ring 2-3 in the apparatus: the compute UI surfaces a result as a CLAIM (knowledge vs
    # hypothesis), not just a value.
    r = _client().get("/alu?experiment_id=exp_x")
    for marker in (b"claimWrap", b"hypothesis", b"knowledge", b"conjecture", b"potentiated",
                   b"decoherence slip"):
        assert marker in r.data, marker


def test_alu_ui_offers_potentiate():
    # Ring 3 in the apparatus: a hypothesis result can be GROWN to knowledge via /potentiate.
    r = _client().get("/alu?experiment_id=exp_x")
    for marker in (b"/potentiate", b"Potentiate", b'id="grow"'):
        assert marker in r.data, marker


def test_alu_ui_surfaces_the_signature():
    # Apparatus step 3: the substrate signature survey is surfaced live in /alu.
    r = _client().get("/alu?experiment_id=exp_x")
    for marker in (b"/signature", b"Substrate signature", b'id="sigBtn"'):
        assert marker in r.data, marker


def test_history_viewer_served_with_id():
    # Alpha 10: the Causal History viewer (oxexp-causal-history) — reads /history-data.
    r = _client().get("/history?experiment_id=exp_x")
    assert r.status_code == 200
    assert b"Causal History" in r.data
    assert b"/history-data" in r.data and b"/experiment-info" in r.data


def test_history_without_id_redirects_to_oaooa():
    r = _client().get("/history")
    assert r.status_code in (301, 302)
    assert "/o?state=notfound" in r.headers.get("Location", "")


def test_relativity_viewer_served_with_id():
    # Alpha 10: the Holographic Relativity viewer (oxexp-holographic-relativity).
    r = _client().get("/relativity?experiment_id=exp_x")
    assert r.status_code == 200
    assert b"Holographic Relativity" in r.data
    assert b"/relativity-tick" in r.data and b"/experiment-info" in r.data


def test_relativity_without_id_redirects_to_oaooa():
    r = _client().get("/relativity")
    assert r.status_code in (301, 302)
    assert "/o?state=notfound" in r.headers.get("Location", "")


def test_onto_charts_page_served():
    # The onto-epistemic charts page (the live §7 companion) — static, no experiment_id.
    r = _client().get("/onto")
    assert r.status_code == 200
    assert b"Onto-epistemic" in r.data
    for marker in (b'id="c1"', b'id="c2"', b'id="c3"', b'id="c4"', b'id="c5"',
                   b'id="kmax"', b'id="km5"', b'id="z5i"', b'id="z5yi"',
                   b"requestFullscreen", b"/shared/chart.umd.js"):
        assert marker in r.data, marker


def test_onto_vendored_chartjs_served():
    # Chart.js is vendored locally (the CSP forbids CDNs) and served from /shared.
    r = _client().get("/shared/chart.umd.js")
    assert r.status_code == 200
    assert b"Chart.js v4" in r.data


def _main() -> int:
    tests = [
        test_alu_page_served_with_id,
        test_alu_without_id_redirects_to_oaooa,
        test_alu_ui_exposes_differential_stage_ops,
        test_alu_ui_surfaces_the_claim,
        test_alu_ui_offers_potentiate,
        test_alu_ui_surfaces_the_signature,
        test_history_viewer_served_with_id,
        test_history_without_id_redirects_to_oaooa,
        test_relativity_viewer_served_with_id,
        test_relativity_without_id_redirects_to_oaooa,
        test_onto_charts_page_served,
        test_onto_vendored_chartjs_served,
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
