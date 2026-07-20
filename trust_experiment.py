#!/usr/bin/env python3
"""
Trust-decay experiment (CLI) — the H0 calibration pass.

A thin command-line wrapper over ``daemon.trust_decay`` (the hypothesis-led harness for
``docs/trust-decay-design.md``).  It runs the 1:1-vs-2:1 trust calibration on the GROW->OPERATE
rig and prints the per-ratio report; the measured SLIP differential (and the FDV tamper-catch)
IS the evidence.  Read-only over the substrate (the freeze invariant holds); deterministic.

Run from the project root:
    python trust_experiment.py [--seed N] [--n N]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "ooi_network"))
from daemon.trust_decay import run_h0, run_h1, run_strikes, run_sweep   # noqa: E402  (re-exported for tests)


def _print(r: dict) -> None:
    print(f"Trust-decay H0 (calibration) -- seed {r['seed']}, lineage n={r['n']}\n")
    print(f"  {'ratio':<6}{'ground':>8}{'trusted':>9}{'acc.slip':>10}{'peak':>7}{'FDV':>6}{'tamper':>8}")
    for row in r["rows"]:
        print(f"  {row['ratio']:<6}{row['groundings']:>8}{row['trusted_hops']:>9}"
              f"{row['accumulated_slip']:>10}{row['peak_hop_slip']:>7}"
              f"{('ok' if row['fdv_all_verified'] else 'FAIL'):>6}"
              f"{('caught' if row['tamper_all_caught'] else 'MISS'):>8}")
    print("\n  H0 verdict:")
    for k, v in r["H0"].items():
        if k != "H0_supported":
            print(f"    {k:28} {v}")
    ok = r["H0"]["H0_supported"]
    print(f"\n  => H0 {'SUPPORTED' if ok else 'NOT supported -- promote a candidate (H2-H4)'}")


def _print_h1(r: dict) -> None:
    print(f"\nTrust-decay H1 (checkpoints) -- producibles measured over operands 0..{r['max_operand']}\n")
    print(f"  producibles past {r['above']}: {' '.join(str(v) for v in r['producibles_above'])}")
    cps = ' '.join(f"({lo},{hi})" for lo, hi in r['checkpoints'])
    ns = ','.join(str(c['n']) for c in r['checks'])
    print(f"  unit-step-clean pairs past {r['above']}: {cps}   [n = {ns}]")
    for c in r['checks']:
        print(f"    ({c['pair'][0]},{c['pair'][1]})  n={c['n']}  diff-of-squares={c['difference_of_squares']}"
              f"  isolated={c['isolated_by_gaps']}  re-arrive+tamper-caught={c['both_re_arrive']}")
    ok = r["H1"]["H1_supported"]
    print(f"\n  => H1 {'SUPPORTED' if ok else 'NOT supported -- promote a candidate (H2-H4)'}")


def _print_strikes(r: dict) -> None:
    print("\nTrust-decay governance -- three strikes over the checkpoints (decay_coefficient -> budget)\n")
    for run in r["runs"]:
        seq = " -> ".join(f"({s['checkpoint'][0]},{s['checkpoint'][1]}):{s['status']}" for s in run["states"])
        print(f"  decay={run['decay_coefficient']}  budget={run['budget']}  {seq}"
              f"   | expires@cp{run['expired_at_checkpoint']}, reset->{run['after_repotentiate']}")
    ok = r["governance"]["governance_supported"]
    print(f"\n  => governance {'SUPPORTED' if ok else 'NOT supported'}")


def _print_sweep(r: dict) -> None:
    print("\nTrust-decay robustness sweep\n")
    h0 = r["H0"]
    print(f"  H0 across {h0['n_seeds']} seeds: supported={h0['all_supported']}  "
          f"1:1=0 always={h0['always_zero_at_1to1']}  2:1 opens always={h0['always_opens_at_2to1']}  "
          f"2:1 slip in [{h0['slip_2to1_min']}, {h0['slip_2to1_max']}]")
    print("  H1 checkpoint structure across operand ranges:")
    for row in r["H1_rows"]:
        cps = ' '.join(f"({a},{b})" for a, b in row["checkpoints"]) or "(none)"
        flag = "all diff-of-squares" if row["all_difference_of_squares"] else f"NON-DoS {row['non_dos']}"
        print(f"    M={row['max_operand']:>2}  count={row['count']}  {cps:<32}{flag}")
    h1 = r["H1"]
    print(f"\n  => 8x8 clean with 3 checkpoints: {h1['canonical_8_clean_with_3']};  "
          f"max clean operand: {h1['max_clean_operand']};  breaks beyond 8: {h1['breaks_beyond_8']}")
    print(f"     governance deterministic: {r['governance_deterministic']}")


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Trust-decay experiment: H0 (calibration) + H1 (checkpoints) + governance [+ sweep].")
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--n", type=int, default=64, help="lineage length (H0)")
    ap.add_argument("--sweep", action="store_true", help="also run the robustness sweep (seeds + operand ranges)")
    args = ap.parse_args()
    _print(run_h0(seed=args.seed, n=args.n))
    _print_h1(run_h1())
    _print_strikes(run_strikes())
    if args.sweep:
        _print_sweep(run_sweep())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
