#!/usr/bin/env python3
"""
Run the whole OOI test suite — one file per subprocess — and exit non-zero if any fail.

The suite is written as standalone scripts (each test file has its own `_main()` and does
module-level setup: env vars, temp dirs, the experiment-registry singleton). Running each
file in its **own process** preserves that isolation; a single pytest process would bleed
state across files. This is the runner CI uses, and it mirrors a from-root manual run.

Usage (from the repo root or anywhere):
    python ooi_network/tests/run_all_tests.py
    python ooi_network/tests/run_all_tests.py test_ckan_publish test_fresh_slate   # a subset

Exit 0 = all files pass · 1 = at least one failed (a TIMEOUT counts as a failure).

THE PER-FILE TIMEOUT (2026-07-18): a whole healthy sweep takes ~8 minutes, yet a single hung
file used to hang the runner FOREVER (observed: two background sweeps idle for 40h/26h in
`test_*_live.py` files that pass solo — the hang correlates with OVERLAPPED concurrent suite
runs, not with any one file).  A file that exceeds ``OOI_TEST_FILE_TIMEOUT`` seconds
(default 900 — ~100x any single file's honest runtime) is now KILLED and reported as a loud
TIMEOUT failure naming the file, so a hang costs minutes and a name, never silent hours.
Never run two sweeps concurrently against the same checkout.
"""

import os
import subprocess
import sys
from pathlib import Path

_TESTS_DIR = Path(__file__).resolve().parent
_FILE_TIMEOUT = int(os.environ.get("OOI_TEST_FILE_TIMEOUT") or 900)   # seconds per test file


def _discover(filters):
    files = sorted(_TESTS_DIR.glob("test_*.py"))
    if filters:
        wanted = {f if f.startswith("test_") else f"test_{f}" for f in filters}
        wanted = {w[:-3] if w.endswith(".py") else w for w in wanted}
        files = [f for f in files if f.stem in wanted]
    return files


def main(argv) -> int:
    files = _discover(argv)
    if not files:
        print("no test files matched", file=sys.stderr)
        return 1
    failed = []
    for t in files:
        try:
            r = subprocess.run([sys.executable, str(t)], capture_output=True, text=True,
                               timeout=_FILE_TIMEOUT)
        except subprocess.TimeoutExpired as exc:
            # the file HUNG — subprocess.run has already killed it; land the loud verdict
            failed.append(t.name)
            print(f"FAIL  {t.name:34s} TIMEOUT after {_FILE_TIMEOUT}s — the file hung and "
                  "was killed (OOI_TEST_FILE_TIMEOUT overrides)")
            tail = exc.stdout
            if isinstance(tail, bytes):
                tail = tail.decode(errors="replace")
            if tail:
                print((tail or "")[-2000:], flush=True)
            continue
        ok = r.returncode == 0
        summary = next((ln.strip() for ln in reversed((r.stdout or "").splitlines())
                        if ln.strip().endswith("passed")), "")
        print(f"{'PASS ' if ok else 'FAIL '} {t.name:34s} {summary}")
        if not ok:
            failed.append(t.name)
            # surface the tail of the failing file's output for the CI log
            tail = (r.stdout or "")[-2000:]
            err = (r.stderr or "")[-1000:]
            if tail:
                print(tail, end="" if tail.endswith("\n") else "\n")
            if err.strip():
                print("--- stderr ---\n" + err, file=sys.stderr)
    print(f"\n{len(files) - len(failed)}/{len(files)} test files passed")
    if failed:
        print("FAILED: " + ", ".join(failed), file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
