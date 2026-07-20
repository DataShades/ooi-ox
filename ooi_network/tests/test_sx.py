#!/usr/bin/env python3
"""Tests for the SX surface (LM-2 BUILD 1): the accord registry (schema v0) over the
recognized genesis snapshot, the honesty rule, the embodiment handle, the three orientation
pages, and the node mode (OOI_NODE_MODE ox|sx).

Verifies with Flask's test client (no live server, no SoA, no network).
Run from the project root:  python ooi_network/tests/test_sx.py
"""

import os
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_ROOT))

import dashboard  # noqa: E402
from ooi_social import ingest as sx_ingest  # noqa: E402
from ooi_social.registry import (  # noqa: E402
    EMBODY, Registry, WITNESS_RECOGNIZED, construct_handle, embodiment)


def _client():
    dashboard.server.config.update(TESTING=True)
    return dashboard.server.test_client()


def test_genesis_counts_and_binding():
    """The genesis snapshot: 2 personas · 7 SoIs · 36 constructs; every construct's SoI_ID
    resolves (the E-attribution edge intact); starl3n's Main chain is the contiguous
    v1 → v2 → v3 (each version's publish date follows the prior version's end date)."""
    reg = sx_ingest.genesis_registry()
    assert reg.summary()["personas"] == 2
    assert reg.summary()["sois"] == 7
    assert reg.summary()["constructs"] == 36
    soi_ids = {s.soi_id for s in reg.sois}
    assert all(c.soi_id in soi_ids for c in reg.constructs)
    main = sorted((s for s in reg.sois
                   if s.persona_id == "starl3n" and s.branch == "Main"),
                  key=lambda s: s.date_published)
    assert [s.version for s in main] == ["v1.0", "v2.0", "v3.0"]
    assert main[0].end_date == "2025-06-21" and main[1].date_published == "2025-06-22"
    assert main[1].end_date == "2025-11-01" and main[2].date_published == "2025-11-02"
    assert main[2].status == "active" and main[2].end_date == ""


def test_the_honesty_rule():
    """Every genesis record is `recognized`; a genesis import claiming witnessed-at-publish
    raises (the accord never asserts an unwitnessed past — §2, the LM2-S2 clause)."""
    reg = sx_ingest.genesis_registry()
    assert all(s.witness == WITNESS_RECOGNIZED for s in reg.sois)
    doctored = ("SoI_ID,PersonaID,Branch,Version,Title,GoogleDocURL,EditURL,"
                "DatePublished,EndDate,Changes,Status,Witness\n"
                "x-Main-v1.0,x,Main,v1.0,T,u,u,2025-01-01,,c,active,witnessed-at-publish\n")
    try:
        Registry.from_csv_texts("PersonaID,DisplayName,Description,DateCreated,Status\n",
                                doctored,
                                "ConstructID,Title,Description,ObservableURL,Type,Platform,"
                                "Series,SeriesNumber,SoI_ID,PersonaID,DatePublished\n",
                                genesis=True)
        raise AssertionError("the honesty rule did not fire")
    except ValueError as exc:
        assert "honesty rule" in str(exc)


def test_embodiment_handle():
    """The em-dash convention: [persona handle]—[construct handle] (§0a)."""
    assert EMBODY == "—"
    assert construct_handle("Odious Xers Block Builds") == "odious-xers-block-builds"
    assert embodiment("starl3n", "Knock on Wood for GovHack 2025") == \
        "starl3n—knock-on-wood-for-govhack-2025"
    reg = sx_ingest.genesis_registry()
    c001 = next(c for c in reg.constructs if c.construct_id == "c001")
    assert c001.embodiment.startswith("starl3n—")
    assert all(c.fitness == "unconsidered" for c in reg.constructs)


def test_sx_pages_serve_in_sx_mode():
    """The three orientations + the landing serve with their markers — IN SX MODE ONLY."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        c = _client()
        for path, markers in (
            ("/sx", (b"Domicile", b"Observatory", b"Atlas", b"controlled web property",
                     b"statements of intent")),
            ("/sx/atlas", (b"being", b"statements of intent", b"Google")),
            ("/sx/observatory", (b"knowing", b"ingress", b"capabilities of")),
            ("/sx/domicile", (b"non-categorised embodiment", b"4&times;4", b"diode",
                              b"synthetic agreement")),
        ):
            r = c.get(path)
            assert r.status_code == 200, (path, r.status_code)
            for m in markers:
                assert m in r.data, (path, m)
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_sx_registry_endpoints():
    """/sx/registry (2/7/36 + embodiments), /sx/personas, /sx/persona/<id>, /sx/status,
    and the unknown-persona 422 (graceful, never a 500) — in SX mode."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        c = _client()
        reg = c.get("/sx/registry").get_json()
        assert reg["summary"]["personas"] == 2
        assert reg["summary"]["sois"] == 7
        assert reg["summary"]["constructs"] == 36
        assert any("—" in row["embodiment"] for row in reg["constructs"])
        ps = c.get("/sx/personas").get_json()
        assert {p["persona_id"] for p in ps} == {"starl3n", "LinkDigital"}
        one = c.get("/sx/persona/starl3n").get_json()
        assert set(one["branches"].keys()) == {"Main", "ODSx", "ANU-Techlauncher", "GDB"}
        assert one["domicile"]["twin"]["status"] == "design-carried"
        assert c.get("/sx/persona/nobody").status_code == 422
        st = c.get("/sx/status").get_json()
        assert st["mode"] == "sx" and st["summary"]["constructs"] == 36
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_mode_default_ox_refuses_sx():
    """THE MODE EXCLUSIVITY RULE: with no OOI_NODE_MODE the node is OX — the root is NOT
    redirected, and EVERY /sx path returns 404 (an OX node never represents as an SX
    surface)."""
    os.environ.pop("OOI_NODE_MODE", None)
    c = _client()
    assert c.get("/").status_code == 200
    assert dashboard.node_mode() == "ox"
    for path in ("/sx", "/sx/", "/sx/atlas", "/sx/atlas/", "/sx/observatory",
                 "/sx/domicile", "/sx/registry", "/sx/personas",
                 "/sx/persona/starl3n", "/sx/status", "/sx/bogus"):
        r = c.get(path)
        assert r.status_code == 404, (path, r.status_code)
        assert b"OX node" in r.data, path
    assert c.post("/sx/ingest", json={}).status_code == 404


def test_mode_sx_root_swap():
    """In SX mode the root redirects to the SX landing; /ox keeps the OX telemetry."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        c = _client()
        r = c.get("/")
        assert r.status_code == 302 and r.headers["Location"].endswith("/sx"), r.status_code
        assert c.get("/ox").status_code == 200
        assert c.get("/sx/status").get_json()["mode"] == "sx"
    finally:
        os.environ.pop("OOI_NODE_MODE", None)


def test_sx_namespace_owned_in_sx_mode():
    """The gate OWNS /sx in SX mode: trailing slashes canonicalize (302 → the no-slash
    path — '/sx/' must NEVER fall through to the Dash catch-all and show the OX
    telemetry), and unknown /sx paths 404 on the SX surface."""
    os.environ["OOI_NODE_MODE"] = "sx"
    try:
        c = _client()
        r = c.get("/sx/")
        assert r.status_code == 302 and r.headers["Location"].endswith("/sx"), r.status_code
        r2 = c.get("/sx/atlas/")
        assert r2.status_code == 302 and r2.headers["Location"].endswith("/sx/atlas")
        r3 = c.get("/sx/atlas/", query_string={"x": "1"})
        assert r3.status_code == 302 and r3.headers["Location"].endswith("/sx/atlas?x=1")
        r4 = c.get("/sx/bogus")
        assert r4.status_code == 404 and b"SX surface" in r4.data
        # the canonical paths still serve
        assert c.get("/sx").status_code == 200
        assert c.get("/sx/atlas").status_code == 200
        # THE DASH CATCH-ALL IS REFUSED: an SX node never presents the OX dashboard on
        # arbitrary paths — a garbage URL 404s instead of serving the telemetry index
        r5 = c.get("/hjgjhg")
        assert r5.status_code == 404, r5.status_code
        assert b"SX node" in r5.data
        # the OX experience stays reachable ONLY through its explicit routes
        assert c.get("/ox").status_code == 200
    finally:
        os.environ.pop("OOI_NODE_MODE", None)
    # and in OX mode the Dash deep-link catch-all keeps its normal behavior
    assert _client().get("/hjgjhg").status_code == 200


def test_ingest_parse_offline():
    """The CSV → registry mapping on the genesis fixture (no network): from_csv_texts over
    the vendored files equals the genesis registry; the state round-trips."""
    reg = sx_ingest.genesis_registry()
    reg2 = Registry.from_state(reg.to_state())
    assert reg2.summary()["personas"] == 2
    assert reg2.summary()["sois"] == 7
    assert reg2.summary()["constructs"] == 36
    assert reg2.sois[0].witness == WITNESS_RECOGNIZED
    assert [c.construct_id for c in reg2.constructs] == \
        [c.construct_id for c in reg.constructs]


def _main() -> int:
    tests = [test_genesis_counts_and_binding, test_the_honesty_rule,
             test_embodiment_handle, test_sx_pages_serve_in_sx_mode,
             test_sx_registry_endpoints, test_mode_default_ox_refuses_sx,
             test_mode_sx_root_swap, test_sx_namespace_owned_in_sx_mode,
             test_ingest_parse_offline]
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
