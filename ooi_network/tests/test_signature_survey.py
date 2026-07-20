#!/usr/bin/env python3
"""Tests for the signature survey (the Ring 4 evidence instrument, signature_survey.py).

Pins the instrument's determinism + structure, and the KEYSTONE finding: the bare substrate
witness equivocates (collides) while Ring 2's confined claim-address is uniquely addressable —
the empirical mandate that knowledge typing builds on the claim layer, not the bare witness.

Run from the project root:
    python ooi_network/tests/test_signature_survey.py
"""

import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO))

import signature_survey as S                                   # noqa: E402


def _findings(report: dict) -> dict:
    return {f["name"]: f for f in report["findings"]}


def test_survey_is_deterministic_and_structured():
    a = S.run(4)
    b = S.run(4)
    assert a == b, "the survey must be deterministic (reproducible evidence)"
    f = _findings(a)
    assert {"regime-census", "proof-of-linearity", "determinism-horizon",
            "triadic-partition-18:7:2", "epistemic-slip-13/27", "witness-addressability",
            "claim-addressability(Ring2)", "topological-drag"} <= set(f)
    census = f["regime-census"]["measured"]["counts"]
    assert sum(census.values()) == a["total_ops"], "the census must cover every operation"


def test_determinism_horizon_is_110_plus_22():
    """The unit-interval forming-up saturates at exactly 132 = 110 (deterministic; 84+26) + 22
    (= 2x11 bifurcation freedom) — the precise horizon of projective linearity, in the substrate."""
    h = _findings(S.run(4))["determinism-horizon"]
    assert h["verdict"] == "CONFIRMED", "the collapse must land at 110 + 22"
    assert h["measured"]["measured_collapse"] == 132
    assert h["measured"]["bifurcation_zone"] == 22


def test_epistemic_slip_is_pluggable():
    """Ring 4 — the report carries a pluggable epistemic-slip signature; a registered metric
    (the number-theory reading drops in here) replaces the default with no other change."""
    from daemon import signature                                # ooi_network is on the path now
    rep = S.run(4)
    assert "slip" in rep and "value" in rep["slip"], "the report must carry a slip signature"
    assert rep["slip"]["metric"] == "unit-drift"               # the default metric
    try:
        signature.set_slip_metric(lambda m: {"metric": "test-15:8:3:1", "value": 0.1234})
        rep2 = S.run(4)
        assert rep2["slip"]["metric"] == "test-15:8:3:1" and rep2["slip"]["value"] == 0.1234
    finally:
        signature.set_slip_metric(signature._default_slip)     # restore (test isolation)


def test_slip_of_value_is_a_local_per_operation_reading():
    """The slip read on a single value's forming-up -- the per-operation decoherence reading a
    claim carries.  Honors the registered metric; bounded; 0 for the non-existence baseline."""
    from daemon import signature
    assert signature.slip_of_value(0)["value"] == 0.0          # nothing forms up -> no drift
    s6 = signature.slip_of_value(6)
    assert s6["metric"] == "unit-drift" and 0.0 <= s6["value"] <= 1.0
    try:                                                       # honors the registered metric
        signature.set_slip_metric(lambda m: {"metric": "len", "value": len(m["unit_forming"])})
        assert signature.slip_of_value(6)["value"] == 6        # 6 unit-intervals formed up
    finally:
        signature.set_slip_metric(signature._default_slip)


def test_numbers_are_a_projection_not_a_grid():
    """Proof-of-linearity: the unit-interval '1' DRIFTS as N=(N-1)+1 forms up — so numbers here
    are an onto-epistemic projection of linearity, not a grid-forming determinism.  (This is why
    the reference partition lands approximately, not exactly — the slip IS the projection.)"""
    lin = _findings(S.run(6))["proof-of-linearity"]
    assert lin["verdict"] == "PROJECTIVE", "the unit '1' must drift (numbers are a projection)"
    assert lin["measured"]["drift"] > 0.0, "a fixed grid-unit would not drift"
    assert len(lin["measured"]["distinct_units"]) > 1, "more than one impedance => no fixed '1'"


def test_keystone_claim_address_resolves_bare_witness_equivocation():
    """The bare witness COLLIDES (a class address) where the Ring 2 confined claim-address is
    UNIQUE — knowledge is addressable only through the claim layer."""
    f = _findings(S.run(8))
    bare = f["witness-addressability"]["measured"]
    claim = f["claim-addressability(Ring2)"]["measured"]
    assert bare["collisions"] > 0, "the bare witness equivocates (path-independent collisions)"
    assert claim["collisions"] == 0, "the confined claim-address is uniquely addressable"
    assert f["claim-addressability(Ring2)"]["verdict"] == "CONFIRMED"


def _main() -> int:
    tests = [test_survey_is_deterministic_and_structured,
             test_numbers_are_a_projection_not_a_grid,
             test_determinism_horizon_is_110_plus_22,
             test_epistemic_slip_is_pluggable,
             test_slip_of_value_is_a_local_per_operation_reading,
             test_keystone_claim_address_resolves_bare_witness_equivocation]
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
