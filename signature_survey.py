#!/usr/bin/env python3
"""
Signature survey (CLI) — oxexp-causal-set, the evidence instrument for Ring 4.

A thin command-line wrapper over ``daemon.signature`` (the core, also imported by the SoA
``/signature`` apparatus endpoint).  Runs the survey and prints the per-hypothesis report; the
measured SLIP from each declared a-priori expectation IS the evidence.  Read-only over the
substrate (the freeze invariant holds); deterministic + reproducible.

Run from the project root:
    python signature_survey.py [--range K] [--report PATH]
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "ooi_network"))
from daemon.signature import run                              # noqa: E402  (re-exported for tests)


def _print(report: dict) -> None:
    print(f"\nSIGNATURE SURVEY  -  {report['total_ops']} operations (range 0..{report['range']})")
    print("=" * 74)
    for f in report["findings"]:
        print(f"\n[{f['verdict']}]  {f['name']}")
        print(f"  declares:    {f['declares']}")
        print(f"  expectation: {f['expectation']}")
        print(f"  measured:    {f['measured']}")
        if f["verdict"] not in ("DESCRIPTIVE",):
            print(f"  slip:        {f['slip']}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Causal-ALU signature survey (Ring 4 evidence).")
    ap.add_argument("--range", type=int, default=12, help="operand sweep 0..K (default 12)")
    ap.add_argument("--report", type=Path, help="write the JSON report to this path")
    args = ap.parse_args()
    report = run(args.range)
    _print(report)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\nreport -> {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
