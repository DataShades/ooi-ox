#!/usr/bin/env python3
"""Tests for the SX understanding experiments (BUILD 1): Experiment #1's two instrument
pages (/sx/explainer + /sx/outline) serve SX-mode-only with their content markers, the
namespace invariants hold over the grown path set, the instruments are overt and
zero-script (the E-only firewall, byte-inspected), and the landing carries the
understanding ladder.

Discharges SXU-P1 and SXU-P3 (and, with test_explainer.py + an empty diff on
client/causal/, SXU-P2) of docs/sx-understanding-experiments-design.md §9.

Verifies with Flask's test client (no live server, no SoA, no network).
Run from the project root:  python ooi_network/tests/test_sx_understanding.py
"""

import os
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_ROOT))

import dashboard  # noqa: E402


def _client():
    dashboard.server.config.update(TESTING=True)
    return dashboard.server.test_client()


def test_explainer_serves_in_sx_mode():
    """Experiment #1's instrument serves with its markers: the overt declaration, the six
    movements, the map-back, the reveal affordance, and the next-read link."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        r = _client().get("/sx/explainer")
        assert r.status_code == 200, r.status_code
        for m in (b"Experiment #1", b"Curious Skeptic", b"sxexp-curious-skeptic",
                  b"wet cement", b"1 = O + C + E", b"root recession", b"RACI",
                  b"[ENDO]", b"[EXO]", b"<details", b'href="/sx/outline"',
                  b"sx-understanding-experiments-design.md",
                  b"nothing you do here is recorded"):
            assert m in r.data, m
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_outline_serves_in_sx_mode():
    """The figurative-outline transcription serves with its markers: the seven figures,
    the legend, and the onward links to the live surfaces (the ladder's rung 3)."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        r = _client().get("/sx/outline")
        assert r.status_code == 200, r.status_code
        for m in (b"Figurative Outline", b"Concentric Envelope", b"2-bit bus",
                  b"2 locks 1", b"RACI", b"OaOooa", b"non-canon", b"Causal ALU",
                  b"golden anchor", b'href="/sx/atlas"', b'href="/sx/observatory"',
                  b'href="/sx/domicile"'):
            assert m in r.data, m
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_understanding_pages_404_in_ox_mode():
    """THE MODE EXCLUSIVITY RULE extends to the new rungs: on an OX node the understanding
    pages 404 like every other /sx path (SXU-P1)."""
    os.environ.pop("OOI_NODE_MODE", None)
    c = _client()
    for path in ("/sx/explainer", "/sx/explainer/", "/sx/outline", "/sx/outline/"):
        r = c.get(path)
        assert r.status_code == 404, (path, r.status_code)
        assert b"OX node" in r.data, path


def test_namespace_owned_with_new_paths():
    """The gate's namespace invariants hold over the GROWN path set: the new paths
    canonicalize (query preserved), unknown /sx paths still 404, the Dash catch-all is
    still refused in SX mode and still preserved in OX mode."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        c = _client()
        r = c.get("/sx/explainer/")
        assert r.status_code == 302 and r.headers["Location"].endswith("/sx/explainer")
        r2 = c.get("/sx/outline/", query_string={"x": "1"})
        assert r2.status_code == 302 and r2.headers["Location"].endswith("/sx/outline?x=1")
        r3 = c.get("/sx/bogus")
        assert r3.status_code == 404 and b"SX surface" in r3.data
        r4 = c.get("/hjgjhg")
        assert r4.status_code == 404 and b"SX node" in r4.data
        assert c.get("/ox").status_code == 200
    finally:
        os.environ.pop("OOI_NODE_MODE", None)
    # and in OX mode the Dash deep-link catch-all keeps its normal behavior
    assert _client().get("/hjgjhg").status_code == 200


def test_e_only_firewall_zero_script():
    """THE E-ONLY FIREWALL, byte-inspected (SXU-P3): the instruments carry zero script and
    zero egress surface — no page a visitor reads for understanding may measure them; the
    reveal is a native <details> disclosure. (The landing legitimately reads /sx/status
    and is deliberately NOT held to this.)"""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        c = _client()
        for path in ("/sx/explainer", "/sx/outline"):
            r = c.get(path)
            assert r.status_code == 200, (path, r.status_code)
            for forbidden in (b"<script", b"fetch(", b"gtag", b"analytics",
                              b"XMLHttpRequest", b"sendBeacon", b"<iframe", b"<img"):
                assert forbidden not in r.data, (path, forbidden)
        assert b"<details" in c.get("/sx/explainer").data
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_landing_carries_the_ladder():
    """The SX landing offers the understanding ladder (rung 0) — and every pre-existing
    landing marker still holds (no weakening of test_sx.py's surface)."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        r = _client().get("/sx")
        assert r.status_code == 200, r.status_code
        for m in (b"understanding ladder", b'href="/sx/explainer"',
                  b'href="/sx/outline"',
                  b"Domicile", b"Observatory", b"Atlas", b"controlled web property",
                  b"statements of intent"):
            assert m in r.data, m
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_overt_declaration():
    """OVERTNESS (SXU-P3's other half): each instrument declares the initiative and names
    the design record on-page; the outline carries the deck's non-canon legend."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        c = _client()
        exp = c.get("/sx/explainer").data
        out = c.get("/sx/outline").data
        assert b"Experiment #1" in exp
        assert b"sx-understanding-experiments-design.md" in exp
        assert b"sx-understanding-experiments-design.md" in out
        assert b"persona constructs" in out and b"non-canon" in out
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def _main() -> int:
    tests = [test_explainer_serves_in_sx_mode, test_outline_serves_in_sx_mode,
             test_understanding_pages_404_in_ox_mode, test_namespace_owned_with_new_paths,
             test_e_only_firewall_zero_script, test_landing_carries_the_ladder,
             test_overt_declaration]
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
