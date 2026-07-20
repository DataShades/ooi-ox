#!/usr/bin/env python3
"""H0 (trust calibration) hypothesis test — docs/trust-decay-design.md.

A *hypothesis* test, not plumbing: it asserts the H0 PREDICTION, so a failure here FALSIFIES H0
(and the design says: promote a queued candidate H2-H4).  Deterministic via the seeded harness.

Run from the project root:
    python ooi_network/tests/test_trust_decay.py
"""

import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO))

import trust_experiment as T                                   # noqa: E402  (re-exports run_h0/h1/strikes; sets path)
from daemon import trust_decay as TD                           # noqa: E402  (the pure governance helpers)


def _row(r, ratio):
    return next(x for x in r["rows"] if x["ratio"] == ratio)


def test_no_differential_at_1to1():
    # 1:1 — re-ground every hop: zero trusted hops, zero accumulated slip (nothing to trust).
    r = T.run_h0()
    one = _row(r, "1:1")
    assert one["trusted_hops"] == 0, one
    assert one["accumulated_slip"] == 0.0, one


def test_differential_opens_at_2to1():
    # 2:1 — the first skipped grounding opens a checkable differential, and it is bounded.
    r = T.run_h0()
    two = _row(r, "2:1")
    assert two["accumulated_slip"] > 0.0, two
    assert two["peak_hop_slip"] < 1.0, two            # bounded — the forming-up saturates


def test_verifiable_not_blind():
    # Trust extends the window, never the verification: at EVERY cadence the FDV re-arrival
    # verifies honest hops and CATCHES a tampered (forged-result) hop — even un-grounded ones.
    r = T.run_h0()
    for row in r["rows"]:
        assert row["fdv_all_verified"], row
        assert row["tamper_all_caught"], row


def test_two_to_one_leverage():
    # 2:1 does about half the VDF groundings of 1:1 (the 2x leverage) while staying verifiable.
    r = T.run_h0()
    assert _row(r, "2:1")["groundings"] <= r["n"] / 2 + 1


def test_more_trust_more_slip():
    # Monotone: looser grounding (higher g) trusts more hops and accumulates more slip.
    r = T.run_h0()
    accs = [_row(r, f"{g}:1")["accumulated_slip"] for g in (1, 2, 3, 4)]
    assert accs == sorted(accs), accs
    assert accs[0] == 0.0 and accs[-1] > accs[1]


def test_H0_supported_and_deterministic():
    a, b = T.run_h0(), T.run_h0()
    assert a == b, "the harness must be deterministic"
    assert a["H0"]["H0_supported"], a["H0"]


def test_h1_three_difference_of_squares_checkpoints():
    # Structural: past 21 the only unit-step-clean (adjacent producible) pairs are the three
    # difference-of-squares double-dots -- measured from the ALU's producible set, not assumed.
    r = T.run_h1()
    assert r["checkpoints"] == [(24, 25), (35, 36), (48, 49)], r["checkpoints"]
    assert [c["n"] for c in r["checks"]] == [5, 6, 7]


def test_h1_checkpoints_isolated_and_verifiable():
    r = T.run_h1()
    for c in r["checks"]:
        assert c["difference_of_squares"], c      # hi = n^2, lo = (n-1)(n+1)
        assert c["isolated_by_gaps"], c            # flanked by non-producibles (a 2-state island)
        assert c["both_re_arrive"], c              # both values FDV-re-arrive; a tampered step is caught


def test_h1_supported():
    assert T.run_h1()["H1"]["H1_supported"]


def test_governance_decay_to_budget_mapping():
    # H3: the granted decay_coefficient maps to the strikes budget in bands over [0.0, 0.3].
    got = [TD.budget_from_decay(x) for x in (0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.5)]
    assert got == [1, 1, 1, 2, 2, 3, 3, 3], got


def test_governance_state_machine_and_expiry():
    # Under budget k, crossing checkpoints 1..k-1 is degrading and the k-th expires; a
    # re-potentiate resets to verified. "Expires after the k-th checkpoint, not before."
    r = T.run_strikes()
    for run in r["runs"]:
        k = run["budget"]
        for i, s in enumerate(run["states"], start=1):
            assert s["status"] == ("degrading" if i < k else "expired"), (k, i, s)
        assert run["expired_at_checkpoint"] == k, run
        assert run["after_repotentiate"] == "verified", run


def test_governance_supported():
    assert T.run_strikes()["governance"]["governance_supported"]


def test_sweep_h0_robust_across_seeds():
    h0 = T.run_sweep(seeds=range(20))["H0"]
    assert h0["all_supported"], h0
    assert h0["always_zero_at_1to1"] and h0["always_opens_at_2to1"], h0


def test_sweep_h1_clean_through_8_breaks_beyond():
    # The clean 3-difference-of-squares structure is a PROPERTY OF THE 8x8 space, not universal:
    # it holds up to M=8 (exactly 3 there) and breaks at M>=9 (other adjacent pairs appear). Honest.
    r = T.run_sweep(seeds=range(2))   # only the H1 part matters here
    assert r["H1"]["canonical_8_clean_with_3"], r["H1_rows"]
    assert r["H1"]["max_clean_operand"] == 8, r["H1_rows"]
    assert r["H1"]["breaks_beyond_8"], r["H1_rows"]


def test_sweep_governance_deterministic():
    assert T.run_sweep(seeds=range(2))["governance_deterministic"]


def test_lineage_trust_value_based():
    # The live readout: one strike per checkpoint square (25,36,49) the lineage's results reach.
    f = TD.lineage_trust
    assert f([20], 0.25)["strikes"] == 0 and f([20], 0.25)["state"] == "verified"
    assert (f([25], 0.25)["strikes"], f([36], 0.25)["strikes"], f([49], 0.25)["strikes"]) == (1, 2, 3)
    assert f([36], 0.25)["state"] == "degrading"      # 2 strikes, budget 3
    assert f([49], 0.25)["state"] == "expired"        # 3 strikes, budget 3
    assert f([25], 0.05)["state"] == "expired"        # budget 1: the first checkpoint expires
    assert f([], 0.25)["state"] == "verified"         # empty lineage
    assert f([60], 0.25)["checkpoints_passed"] == [25, 36, 49]


def test_results_since_grounding_resets_at_marker():
    # Re-grounding marks the head node; the budget is measured only over results AFTER it.
    nodes = [{"seq": 0, "result": 36}, {"seq": 1, "result": 49}]
    assert TD.results_since_grounding(nodes) == [36, 49]      # no grounding yet
    nodes[1]["grounded"] = True                               # re-ground at the head
    assert TD.results_since_grounding(nodes) == []            # nothing after the boundary -> verified
    nodes.append({"seq": 2, "result": 30})
    assert TD.results_since_grounding(nodes) == [30]          # the budget re-accrues past the boundary


def _main() -> int:
    tests = [test_no_differential_at_1to1, test_differential_opens_at_2to1,
             test_verifiable_not_blind, test_two_to_one_leverage,
             test_more_trust_more_slip, test_H0_supported_and_deterministic,
             test_h1_three_difference_of_squares_checkpoints,
             test_h1_checkpoints_isolated_and_verifiable, test_h1_supported,
             test_governance_decay_to_budget_mapping,
             test_governance_state_machine_and_expiry, test_governance_supported,
             test_sweep_h0_robust_across_seeds, test_sweep_h1_clean_through_8_breaks_beyond,
             test_sweep_governance_deterministic, test_lineage_trust_value_based,
             test_results_since_grounding_resets_at_marker]
    fails = 0
    for t in tests:
        try:
            t()
        except AssertionError as exc:
            fails += 1
            print(f"FAIL  {t.__name__}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            fails += 1
            print(f"ERROR {t.__name__}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS  {t.__name__}")
    print(f"\n{len(tests) - fails}/{len(tests)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(_main())
