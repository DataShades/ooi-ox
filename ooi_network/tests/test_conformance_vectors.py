#!/usr/bin/env python3
"""Conformance-vector determinism test (OaOooa, `ooi_oaooa/DESIGN.md` §5).

Asserts the committed golden vectors (`ooi_oaooa/conformance/vectors.json`) still match the FROZEN core --
i.e. the deterministic, freeze-safe readout functions the OaOooa client port must reproduce byte-exact (the
VDF grounding, the seed-anchor fold, the CX moment-seal) have not drifted. The vectors are the contract the
client matches; this is the server-side half (and a regression on the core's determinism).

Run from the project root:
    python ooi_network/tests/test_conformance_vectors.py
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # ooi_network on the path
os.environ["OOI_VDF_MODE"] = "inline"

from daemon import conformance   # noqa: E402


def _run() -> int:
    ok, drift = conformance.verify()
    n = conformance.count()
    for d in drift:
        print(f"FAIL  drift: {d}")
    print(f"{'PASS ' if ok else 'FAIL '} conformance vectors match the frozen core ({n} cases)")
    print(f"\n{'1/1' if ok else '0/1'} passed")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(_run())
