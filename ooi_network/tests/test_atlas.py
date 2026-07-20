#!/usr/bin/env python3
"""Tests for the Atlas page (/atlas) — the self-presenting map: the Complex Theory section's
series enumeration (the ten + the 'applied LDD' follow-on campaigns incl. the horizon), the
map-table doc-links, and the whitelisted /atlas/doc rendering route.

Verifies the dashboard wiring with Flask's test client (no live server, no SoA).
Run from the project root:  python ooi_network/tests/test_atlas.py
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_ROOT))

import dashboard  # noqa: E402  (self-adds ooi_network/ to sys.path on import)


def _client():
    dashboard.server.config.update(TESTING=True)
    return dashboard.server.test_client()


def test_atlas_served_with_series():
    """GET /atlas serves the map with the Complex Theory series present: the ten, the
    'applied' LDD follow-on campaigns (walls · unco · horizon), and the horizon doc-link +
    live link + external anchor."""
    r = _client().get("/atlas")
    assert r.status_code == 200, r.status_code
    for marker in (b"Complex Theory", b"the series of ten",
                   b"applied", b"Linked Digital Dynamics",
                   b"/walls", b"/unco", b"/horizon",
                   b"oxexp-horizon-design.md", b"The Horizon Hypothesis",
                   b"being, knowing and computing",
                   b"mldata.opendata.ai/dataset/horizon-exp_6ec1e777",
                   b"complex-theory-completion.md", b"the completion statement",
                   b"solid-domicile-fit-design.md", b"pod-holds",
                   b"pareto-observatory-fit-design.md", b"the record ranks",
                   b"sx-understanding-experiments-design.md", b"sxexp",
                   b"alpha-12-13-public-edition-design.md", b"the public edition"):
        assert marker in r.data, marker


def _doc(c, path: str, markers: tuple):
    """Fetch a whitelisted doc via /atlas/doc with the PRESENCE GUARD: on a node that holds
    the file (the private origin — every doc present, so every marker is still asserted at
    full strength) the route must 200 with the markers; on a node without it (the Alpha-12
    public cut excludes ooi_network/docs/) the route must refuse gracefully with the 404 —
    never a 500, never a leak."""
    r = c.get("/atlas/doc", query_string={"path": path})
    if (Path(dashboard.BASE_DIR) / path).exists():
        assert r.status_code == 200, (path, r.status_code)
        for marker in markers:
            assert marker in r.data, (path, marker)
    else:
        assert r.status_code == 404, (path, r.status_code)


def test_atlas_doc_route_resolves_series_docs():
    """The whitelisted /atlas/doc route renders the series' design docs in place — the
    horizon doc and the LDD formal statement both resolve, and the formal statement carries
    the follow-on-campaigns paragraph.  (Each fetch runs under the presence guard — see
    _doc — so the same suite is green on the public cut, where the corpus is absent.)"""
    c = _client()
    r1 = c.get("/atlas/doc", query_string={"path": "ooi_network/docs/oxexp-horizon-design.md"})
    if (Path(dashboard.BASE_DIR) / "ooi_network/docs/oxexp-horizon-design.md").exists():
        assert r1.status_code == 200, r1.status_code
        assert b"The Horizon Hypothesis" in r1.data or b"oxexp-horizon" in r1.data
    else:
        assert r1.status_code == 404, r1.status_code
    _doc(c, "ooi_network/docs/linked-digital-dynamics.md",
         (b"applied", b"The Horizon Hypothesis", b"/horizon",
          b"horizon-exp_6ec1e777"))
    _doc(c, "ooi_network/docs/complex-theory-completion.md",
         (b"the two characteristics", b"1 that locks 2",
          b"participation dynamics", b"LM campaigns", b"MODEL-INTERNAL"))
    _doc(c, "ooi_network/docs/triad-participation-review.md",
         (b"LM-1", b"LM-2", b"LM-3", b"the opt-in grounding",
          b"the accord registry", b"RACI", b"participation = effect",
          b"sx-prior-art-and-port-design.md"))
    _doc(c, "ooi_network/docs/sx-prior-art-and-port-design.md",
         (b"dev.opendata.ly", b"recognized", b"witnessed-at-publish",
          b"H_intent", b"LM2-S5 ACCORD", b"starl3n", b"Link Digital",
          b"the first non-root node",
          b"Domicile", b"Observatory", b"pre-projection",
          b"non-categorised embodiment", b"OOI_NODE_MODE"))
    _doc(c, "ooi_network/docs/oaooa-jurisdiction-sync-and-modules-design.md",
         (b"jurisdiction", b"THE CONNECT ACT", b"zero egress",
          b"module IS a construct", b"grants triple", b"LocalDynamics",
          b"LM1-S1 THE DIODE", b"small-world"))
    _doc(c, "ooi_network/docs/solid-domicile-fit-design.md",
         (b"Solid", b"custody", b"pod-holds", b"the connect act",
          b"SolidPodKV", b"two-key", b"zero egress", b"WAC",
          b"Community Solid Server", b"never pod-resident"))
    _doc(c, "ooi_network/docs/pareto-observatory-fit-design.md",
         (b"the two Paretos", b"the vital few", b"never as a law",
          b"outside of mind", b"mindful observance", b"The record ranks",
          b"THE FLAT KILL", b"19/46", b"EOS", b"observatory-paradigm",
          b"ideal / aught / actual", b"No \xce\xb8 default"))
    _doc(c, "ooi_network/docs/sx-understanding-experiments-design.md",
         (b"the SX understanding experiments", b"sxexp-curious-skeptic",
          b"NEVER THE VISITOR", b"E-only", b"deliberate act",
          b"the understanding ladder", b"SXU-P", b"THE E-ONLY KILL",
          b"THE HONESTY CARRY", b"persona constructs"))
    _doc(c, "ooi_network/docs/alpha-12-13-public-edition-design.md",
         (b"THE CODE GOES CLEAR", b"PUB-P", b"matters of note",
          b"fresh genesis", b"release-public", b"OOI-RESTRICTED-ALPHA13",
          b"witnessed-at-publish", b"the ingress diode"))


def _main() -> int:
    tests = [test_atlas_served_with_series, test_atlas_doc_route_resolves_series_docs]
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
