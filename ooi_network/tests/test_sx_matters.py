#!/usr/bin/env python3
"""Tests for THE MATTERS DIODE (Alpha 12): /sx/matters serves SX-mode-only, zero-script,
with honest operator-declared statuses; /sx/matters.json is the machine read of the same
module; the namespace invariants hold over the grown path set; and v0 adds NO statement-of-
intent write surface (the sheet stays the only write path).

Discharges PUB-P4 THE MATTERS DIODE + PUB-P5 THE RECOGNITION PATH HOLDS of
docs/alpha-12-13-public-edition-design.md §9 (private origin).

Verifies with Flask's test client (no live server, no SoA, no network).
Run from the project root:  python ooi_network/tests/test_sx_matters.py
"""

import os
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_ROOT))

import dashboard  # noqa: E402
from ooi_social import matters  # noqa: E402


def _client():
    dashboard.server.config.update(TESTING=True)
    return dashboard.server.test_client()


def test_matters_serves_in_sx_mode():
    """The diode page serves with its markers: the framing, the three statuses, the matter
    ids, THE SOI PATH (the inbox + the operator's recognition), and the overt design record."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        r = _client().get("/sx/matters")
        assert r.status_code == 200, r.status_code
        for m in (b"The matters of note", b"good for contribution",
                  b"DESIGN", b"PARTIAL", b"OPEN",
                  b"lm2-s4-node-join", b"sxexp-build2-act-store", b"a1-ratchet-resync",
                  b"statement of intent", b"SoI:", b"github.com/starl3n/ooi-ox",
                  b"operator", b"recognized", b"witnessed-at-publish",
                  b"alpha-12-13-public-edition-design.md", b"2026-07-17"):
            assert m in r.data, m
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_matters_json_matches_module():
    """/sx/matters.json IS the module (one source of truth): same ids, same as-of, same count."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        j = _client().get("/sx/matters.json").get_json()
        assert j["as_of"] == matters.MATTERS_AS_OF
        assert j["count"] == len(matters.MATTERS)
        assert [row["matter_id"] for row in j["matters"]] == \
            [m.matter_id for m in matters.MATTERS]
        assert set(j["statuses"]) == set(matters.STATUSES)
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_matters_404_in_ox_mode():
    """THE MODE EXCLUSIVITY RULE extends to the diode: on an OX node both reads 404."""
    os.environ.pop("OOI_NODE_MODE", None)
    c = _client()
    for path in ("/sx/matters", "/sx/matters/", "/sx/matters.json"):
        r = c.get(path)
        assert r.status_code == 404, (path, r.status_code)
        assert b"OX node" in r.data, path


def test_namespace_owned_with_matters_paths():
    """The gate's invariants hold over the grown set: the new paths canonicalize, unknown
    /sx paths still 404, the catch-all is still refused in SX mode and preserved in OX."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        c = _client()
        r = c.get("/sx/matters/")
        assert r.status_code == 302 and r.headers["Location"].endswith("/sx/matters")
        r2 = c.get("/sx/matters.json/", query_string={"x": "1"})
        assert r2.status_code == 302 and r2.headers["Location"].endswith("/sx/matters.json?x=1")
        r3 = c.get("/sx/bogus")
        assert r3.status_code == 404 and b"SX surface" in r3.data
        r4 = c.get("/hjgjhg")
        assert r4.status_code == 404 and b"SX node" in r4.data
    finally:
        os.environ.pop("OOI_NODE_MODE", None)
    assert _client().get("/hjgjhg").status_code == 200


def test_e_only_firewall_matters_page():
    """PUB-P4 + PUB-P5, byte-inspected: the diode carries zero script, zero egress surface,
    and — the recognition path — zero forms: v0 adds NO statement-of-intent write surface."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        r = _client().get("/sx/matters")
        assert r.status_code == 200, r.status_code
        for forbidden in (b"<script", b"fetch(", b"gtag", b"analytics", b"XMLHttpRequest",
                          b"sendBeacon", b"<iframe", b"<img", b"<form"):
            assert forbidden not in r.data, forbidden
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_matters_inventory_fail_closed():
    """The inventory hygiene: validate() passes on the shipped set; an unknown status is
    refused at construction (never rendered); statuses are the declared vocabulary only."""
    matters.validate()
    assert all(m.status in matters.STATUSES for m in matters.MATTERS)
    try:
        matters.Matter("x", "t", "a", "BUILT", "s", "d", "del", "src")
        raise AssertionError("an unknown status was accepted")
    except ValueError as exc:
        assert "unknown matter status" in str(exc)


def test_landing_carries_matters():
    """The SX landing offers the diode — and every pre-existing landing marker still holds
    (the understanding ladder + the three orientations; no weakening)."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        r = _client().get("/sx")
        assert r.status_code == 200, r.status_code
        for m in (b"Good for contribution", b'href="/sx/matters"',
                  b"understanding ladder", b'href="/sx/explainer"', b'href="/sx/outline"',
                  b"Domicile", b"Observatory", b"Atlas", b"controlled web property",
                  b"statements of intent"):
            assert m in r.data, m
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def _main() -> int:
    tests = [test_matters_serves_in_sx_mode, test_matters_json_matches_module,
             test_matters_404_in_ox_mode, test_namespace_owned_with_matters_paths,
             test_e_only_firewall_matters_page, test_matters_inventory_fail_closed,
             test_landing_carries_matters]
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
