#!/usr/bin/env python3
"""Tests for daemon/doctor — the ooi-doctor config preflight.

The env / hygiene rungs are pure; the SoA-side rungs (soa / boundary / federation) are driven
against the real SoA via a TestClient caller (boundary disarmed, inline VDF).

Run from the project root:
    python ooi_network/tests/test_doctor.py
"""

import os
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

os.environ.pop("OOI_BOUNDARY_TOKEN", None)             # disarm -> the boundary rung should WARN
os.environ["OOI_VDF_MODE"] = "inline"
os.environ["OOI_STATE_DIR"] = os.path.join(tempfile.mkdtemp(prefix="ooi_doc_"), "state")

from fastapi.testclient import TestClient                # noqa: E402
from soa import mock_server as ms                        # noqa: E402
from daemon import doctor as D                            # noqa: E402


def _soa_call(client):
    def call(method, path, headers=None):
        r = client.request(method, path, headers=headers)
        try:
            return r.status_code, r.json()
        except ValueError:
            return r.status_code, r.text
    return call


def test_env_token_hygiene():
    assert D.check_env({"OOI_BOUNDARY_TOKEN": "cleantoken", "OOI_STATE_DIR": "/x"})[0].status == D.OK
    assert D.check_env({"OOI_BOUNDARY_TOKEN": 'has"quote'})[0].status == D.FAIL      # quotes
    assert D.check_env({"OOI_BOUNDARY_TOKEN": "trailingCR\r"})[0].status == D.FAIL    # CRLF footgun
    assert D.check_env({})[0].status == D.WARN                                        # unset -> disarmed


def test_state_dir_writable():
    assert D.check_state_dir().status == D.OK                # the temp OOI_STATE_DIR is writable
    assert D.check_state_dir({"OOI_STATE_DIR": ""}).status == D.WARN


def test_soa_rungs_live():
    with TestClient(ms.app) as c:
        call = _soa_call(c)
        assert D.check_soa(call).status == D.OK
        fed = D.check_federation(call)
        assert fed.status == D.OK and "root_id" in fed.detail
        assert D.check_boundary(call, None).status == D.WARN   # disarmed in tests


def test_overall_and_version():
    assert D.overall([D.Row(D.OK, "a", ""), D.Row(D.WARN, "b", "")]) == D.WARN
    assert D.overall([D.Row(D.OK, "a", ""), D.Row(D.FAIL, "b", "")]) == D.FAIL
    assert D.overall([D.Row(D.OK, "a", "")]) == D.OK
    assert D.version_row().status in (D.OK, D.WARN)


def test_parse_env_file():
    p = os.path.join(tempfile.mkdtemp(prefix="ooi_envf_"), "ooi-network.env")
    with open(p, "w", newline="") as f:                     # newline='' so the \r is written literally
        f.write("OOI_BOUNDARY_TOKEN=cleanval\nOOI_STATE_DIR=/var/lib/ooi-ox/state\n# comment\nBAD=has\rcr\n")
    e = D.parse_env_file(p)
    assert e["OOI_BOUNDARY_TOKEN"] == "cleanval"
    assert e["OOI_STATE_DIR"] == "/var/lib/ooi-ox/state"
    assert "\r" in e["BAD"]                                 # CR preserved -> the hygiene check can flag it
    assert D.parse_env_file("/no/such/env/file") == {}      # absent -> {}


def test_check_boundary_cases():
    def mk(without_code, withtok_code):
        return lambda method, path, headers=None: ((withtok_code if headers else without_code), None)
    assert D.check_boundary(mk(200, 200), "t").status == D.WARN      # disarmed (open without a token)
    assert D.check_boundary(mk(401, None), None).status == D.WARN    # armed, no token to verify with
    assert D.check_boundary(mk(401, 200), "t").status == D.OK        # armed + token authorizes
    assert D.check_boundary(mk(401, 401), "bad").status == D.FAIL    # token sent but rejected (footgun)


def _main() -> int:
    tests = [test_env_token_hygiene, test_state_dir_writable, test_soa_rungs_live,
             test_overall_and_version, test_parse_env_file, test_check_boundary_cases]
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
