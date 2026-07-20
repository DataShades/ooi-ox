#!/usr/bin/env python3
"""
[EXO] control-plane payload validation — Alpha 10 operational hardening.

A malformed grants / genesis body must fail closed with a graceful **422** that names
the offending field + the allowed vocabulary — NOT an opaque AttributeError -> **500**
(operational feedback). Driven through the SoA with FastAPI's TestClient; the boundary
is disarmed so the focus is payload validation, not auth.

Run from the project root:
    python ooi_network/tests/test_grants_api.py
Exit code 0 = all pass, 1 = failure.
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

os.environ.pop("OOI_BOUNDARY_TOKEN", None)              # disarm — exercise validation, not auth
_TMP = tempfile.mkdtemp(prefix="ooi_grants_api_")
os.environ["OOI_STATE_DIR"] = os.path.join(_TMP, "state")

from fastapi.testclient import TestClient                # noqa: E402
from soa import mock_server as ms                        # noqa: E402

_G = "/admin/experiments/causal_set/grants"
_GEN = "/admin/experiment/genesis"


def _run() -> int:
    failures = 0
    with TestClient(ms.app) as c:
        cases = [
            ("grants as a flat string -> 422",
             lambda: c.put(_G, json={"grants": "open"}), 422),
            ("grant value not an object -> 422",
             lambda: c.put(_G, json={"grants": {"max_operand": "open"}}), 422),
            ("grant bad mode -> 422",
             lambda: c.put(_G, json={"grants": {"max_operand": {"mode": "sometimes"}}}), 422),
            ("valid grant -> 200",
             lambda: c.put(_G, json={"grants": {"max_operand": {"mode": "open"}}}), 200),
            ("out-of-ceiling bounds -> 400 (semantic, not 422/500)",
             lambda: c.put(_G, json={"grants": {"max_operand": {"mode": "bounded",
                                                                "bounds": {"min": 0, "max": 999}}}}), 400),
            ("genesis settings not an object -> 422",
             lambda: c.post(_GEN, json={"slug": "causal_set", "settings": "stage"}), 422),
            ("genesis missing slug -> 422",
             lambda: c.post(_GEN, json={}), 422),
            ("ckan profile endpoint wired -> 200",
             lambda: c.get("/admin/ckan/profile"), 200),
            ("ckan doctor endpoint wired (never raises) -> 200",
             lambda: c.get("/admin/ckan/doctor"), 200),
        ]
        for label, fn, want in cases:
            got = fn().status_code
            ok = got == want
            failures += 0 if ok else 1
            print(f"{'PASS ' if ok else 'FAIL '} {label} (got {got})")

        # the 422 must carry an instructional body that names the allowed modes
        body = c.put(_G, json={"grants": {"max_operand": {"mode": "sometimes"}}}).text.lower()
        named = all(m in body for m in ("open", "bounded", "locked", "denied"))
        failures += 0 if named else 1
        print(f"{'PASS ' if named else 'FAIL '} 422 body names the allowed modes")

    total = len(cases) + 1
    print(f"\n{total - failures}/{total} passed")
    return failures


def _main() -> int:
    try:
        return 1 if _run() else 0
    finally:
        shutil.rmtree(_TMP, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(_main())
