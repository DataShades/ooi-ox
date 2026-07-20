#!/usr/bin/env python3
"""
Tests for the CKAN live push (Alpha 9 — "actually push to CKAN").

The live path can't reach a real portal here, so httpx is mocked and the request
shape + control flow are asserted offline:
  * package upsert — create, and on a name conflict, update;
  * the manifest is uploaded as a real FILE resource (the fix — data persists,
    not inline records that CKAN would drop);
  * OOI_CKAN_ORG is sent as owner_org;
  * a resource-upload failure falls back to the dummy node (data preserved).

Live validation is separate:  python -m daemon.ckan_publish --selftest

Run from the project root:
    python ooi_network/tests/test_ckan_publish.py
"""

import contextlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import ckan_publish  # noqa: E402

_PROOF = [{"seq": 0, "operator": "XOR", "operands": "[1, 1]", "result": 0,
           "regime": "quadratic", "sheared_membrane_hash": "deadbeef" * 8}]


class _Resp:
    def __init__(self, body, status=200):
        self._b, self.status_code, self.text = body, status, json.dumps(body)

    def json(self):
        return self._b


_NAME_CONFLICT = {"name": ["That URL is already in use."]}


class _FakeClient:
    calls = []
    package_create_ok = True
    resource_create_ok = True
    package_create_error = _NAME_CONFLICT     # the create-failure body when package_create_ok is False
    # doctor() GET rungs:
    status_show_ok = True                     # reachability (no auth)
    auth_ok = True                            # token accepted by organization_list_for_user
    writable_orgs = []                        # org names the token's user can create datasets in

    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def post(self, url, headers=None, json=None, data=None, files=None):
        action = url.rsplit("/", 1)[-1]
        _FakeClient.calls.append({"action": action, "json": json, "data": data,
                                  "has_file": bool(files), "headers": headers or {}})
        if action == "package_create":
            if _FakeClient.package_create_ok:
                return _Resp({"success": True, "result": {"id": "pkgid", "name": (json or {}).get("name")}})
            return _Resp({"success": False, "error": _FakeClient.package_create_error}, 409)
        if action == "package_update":
            return _Resp({"success": True, "result": {"id": "pkgid"}})
        if action == "resource_create":
            if _FakeClient.resource_create_ok:
                return _Resp({"success": True, "result": {"id": "resid"}})
            return _Resp({"success": False, "error": {"message": "upload failed"}}, 500)
        return _Resp({"success": False, "error": {}}, 400)

    def get(self, url, headers=None, params=None):       # used by doctor()
        action = url.rsplit("/", 1)[-1]
        _FakeClient.calls.append({"action": action, "get": True,
                                  "headers": headers or {}, "params": params or {}})
        if action == "status_show":
            return _Resp({"success": _FakeClient.status_show_ok, "result": {}},
                         200 if _FakeClient.status_show_ok else 500)
        if action == "organization_list_for_user":
            if not _FakeClient.auth_ok:
                return _Resp({"success": False, "error": {"__type": "Authorization Error"}}, 403)
            return _Resp({"success": True, "result": [{"name": n} for n in _FakeClient.writable_orgs]})
        return _Resp({"success": False, "error": {}}, 400)


@contextlib.contextmanager
def _mock_ckan(org=None, package_create_ok=True, resource_create_ok=True,
               api_key="tok123", auth_header=None, license=None, package_create_error=None,
               status_show_ok=True, auth_ok=True, writable_orgs=None):
    import httpx
    orig = httpx.Client
    httpx.Client = _FakeClient
    _FakeClient.calls = []
    _FakeClient.package_create_ok = package_create_ok
    _FakeClient.resource_create_ok = resource_create_ok
    _FakeClient.package_create_error = package_create_error or _NAME_CONFLICT
    _FakeClient.status_show_ok = status_show_ok
    _FakeClient.auth_ok = auth_ok
    _FakeClient.writable_orgs = writable_orgs or []
    # clear the whole OOI_CKAN_* surface so ckan_config resolves deterministically
    keys = ("OOI_CKAN_URL", "OOI_CKAN_API_KEY", "OOI_CKAN_ORG", "OOI_CKAN_AUTH_HEADER",
            "OOI_CKAN_LICENSE", "OOI_CKAN_EDITOR_TOKEN", "OOI_CKAN_ADMIN_TOKEN", "OOI_CKAN_MEMBER_TOKEN")
    saved = {k: os.environ.get(k) for k in keys}
    for k in keys:
        os.environ.pop(k, None)
    os.environ["OOI_CKAN_URL"] = "https://ckan.example.org"
    os.environ["OOI_CKAN_API_KEY"] = api_key       # back-compat -> editor token
    if org:
        os.environ["OOI_CKAN_ORG"] = org
    if auth_header:
        os.environ["OOI_CKAN_AUTH_HEADER"] = auth_header
    if license:
        os.environ["OOI_CKAN_LICENSE"] = license
    try:
        yield
    finally:
        httpx.Client = orig
        _FakeClient.package_create_error = _NAME_CONFLICT
        _FakeClient.status_show_ok = True
        _FakeClient.auth_ok = True
        _FakeClient.writable_orgs = []
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def test_live_push_creates_package_then_uploads_file_resource():
    with _mock_ckan():
        out = ckan_publish.publish_proof("exp_a", "causal_set", _PROOF, title="t")
    assert out["ckan"] == "posted", out
    actions = [c["action"] for c in _FakeClient.calls]
    assert actions[0] == "package_create" and "resource_create" in actions
    # THE FIX: the proof data is uploaded as a FILE, not inline records CKAN drops.
    rc = next(c for c in _FakeClient.calls if c["action"] == "resource_create")
    assert rc["has_file"] and rc["data"]["format"] == "JSON"
    assert out["dataset_url"].endswith("/dataset/causal_set-exp_a")
    assert _FakeClient.calls[0]["headers"].get("Authorization") == "tok123"   # API token auth


def test_live_push_updates_on_name_conflict():
    with _mock_ckan(package_create_ok=False):
        out = ckan_publish.publish_proof("exp_b", "causal_set", _PROOF)
    actions = [c["action"] for c in _FakeClient.calls]
    assert out["ckan"] == "posted"
    assert actions[:2] == ["package_create", "package_update"] and "resource_create" in actions


def test_owner_org_included_when_set():
    with _mock_ckan(org="ooi"):
        ckan_publish.publish_proof("exp_c", "causal_set", _PROOF)
    pc = next(c for c in _FakeClient.calls if c["action"] == "package_create")
    assert pc["json"]["owner_org"] == "ooi"


def test_auth_header_configurable_and_token_stripped():
    # some CKANs read the token from X-CKAN-API-Key (ckan.apikey_header_name), not
    # Authorization; and the env value can carry CRLF/whitespace from the EnvironmentFile.
    with _mock_ckan(auth_header="X-CKAN-API-Key", api_key="  tok123\n"):
        ckan_publish.publish_proof("exp_h", "causal_set", _PROOF)
    h = _FakeClient.calls[0]["headers"]
    assert h.get("X-CKAN-API-Key") == "tok123"           # configured header + stripped token
    assert "Authorization" not in h                       # not the default header
    # default posture stays Authorization
    with _mock_ckan():
        ckan_publish.publish_proof("exp_h2", "causal_set", _PROOF)
    assert _FakeClient.calls[0]["headers"].get("Authorization") == "tok123"


def test_license_id_default_and_override():
    # sent under BOTH license_id (standard CKAN) and license (custom schemas like mldata's)
    with _mock_ckan():
        ckan_publish.publish_proof("exp_l1", "causal_set", _PROOF)
    pc = next(c for c in _FakeClient.calls if c["action"] == "package_create")
    assert pc["json"]["license_id"] == "cc-by" and pc["json"]["license"] == "cc-by"   # sensible default
    with _mock_ckan(license="cc-zero"):
        ckan_publish.publish_proof("exp_l2", "causal_set", _PROOF)
    pc = next(c for c in _FakeClient.calls if c["action"] == "package_create")
    assert pc["json"]["license_id"] == "cc-zero" and pc["json"]["license"] == "cc-zero"   # env override


def test_create_failure_surfaces_real_error_not_masked():
    # a non-conflict create failure (e.g. missing license) must surface its REAL cause
    # and NOT be retried as package_update (the Alpha-10 unmask fix).
    err = {"__type": "Validation Error", "license": ["Missing value"]}
    d = tempfile.mkdtemp(prefix="ckan_unmask_")
    saved = os.environ.get("OOI_CKAN_DUMMY_DIR")
    os.environ["OOI_CKAN_DUMMY_DIR"] = d
    try:
        with _mock_ckan(package_create_ok=False, package_create_error=err):
            out = ckan_publish.publish_proof("exp_u", "causal_set", _PROOF)
        actions = [c["action"] for c in _FakeClient.calls]
        assert "package_update" not in actions            # no masking via a spurious update
        assert out["ckan"] == "error"
        assert "package_create failed" in out["detail"] and "license" in out["detail"].lower()
        assert out["fallback"]["ckan"] == "simulated"     # data still preserved locally
    finally:
        shutil.rmtree(d, ignore_errors=True)
        if saved is None:
            os.environ.pop("OOI_CKAN_DUMMY_DIR", None)
        else:
            os.environ["OOI_CKAN_DUMMY_DIR"] = saved


def test_resource_failure_falls_back_to_dummy_node():
    d = tempfile.mkdtemp(prefix="ckan_fb_")
    saved = os.environ.get("OOI_CKAN_DUMMY_DIR")
    os.environ["OOI_CKAN_DUMMY_DIR"] = d
    try:
        with _mock_ckan(resource_create_ok=False):
            out = ckan_publish.publish_proof("exp_d", "causal_set", _PROOF)
        assert out["ckan"] == "error", out
        assert out["fallback"]["ckan"] == "simulated"
        # the proof is preserved locally despite the live failure
        assert Path(out["fallback"]["package_path"]).exists()
    finally:
        shutil.rmtree(d, ignore_errors=True)
        if saved is None:
            os.environ.pop("OOI_CKAN_DUMMY_DIR", None)
        else:
            os.environ["OOI_CKAN_DUMMY_DIR"] = saved


def test_reconstructed_time_publish_uploads_resource():
    d = tempfile.mkdtemp(prefix="cap_")
    saved = os.environ.get("OOI_CAPTURE_DIR")
    os.environ["OOI_CAPTURE_DIR"] = d
    try:
        with _mock_ckan():
            out = ckan_publish.publish(
                "exp_e", "reconstructed_time",
                [{"minute_index": 0, "image_hash": "h", "image_url": "/0.jpg", "timestamp": "t"}])
        assert out["ckan"] == "posted"
        assert any(c["action"] == "resource_create" and c["has_file"] for c in _FakeClient.calls)
    finally:
        shutil.rmtree(d, ignore_errors=True)
        if saved is None:
            os.environ.pop("OOI_CAPTURE_DIR", None)
        else:
            os.environ["OOI_CAPTURE_DIR"] = saved


def test_doctor_unconfigured_bails_at_config():
    saved = {k: os.environ.get(k) for k in
             ("OOI_CKAN_URL", "OOI_CKAN_API_KEY", "OOI_CKAN_EDITOR_TOKEN")}
    for k in saved:
        os.environ.pop(k, None)
    try:
        d = ckan_publish.doctor()
        assert d["ok"] is False
        assert d["checks"][0]["step"] == "config" and d["checks"][0]["ok"] is False
        assert len(d["checks"]) == 1, "must bail before any network call"
    finally:
        for k, v in saved.items():
            if v is not None:
                os.environ[k] = v


def test_doctor_passes_when_token_can_create_in_org():
    with _mock_ckan(org="link-digital", writable_orgs=["link-digital", "other"]):
        d = ckan_publish.doctor()
    steps = {c["step"]: c for c in d["checks"]}
    assert steps["config"]["ok"] and steps["reachable"]["ok"] and steps["auth_and_org"]["ok"]
    assert d["ok"] is True


def test_doctor_flags_anonymous_token():
    with _mock_ckan(org="link-digital", auth_ok=False):
        d = ckan_publish.doctor()
    aa = next(c for c in d["checks"] if c["step"] == "auth_and_org")
    assert aa["ok"] is False and "reject" in aa["detail"].lower()
    assert d["ok"] is False


def test_doctor_flags_org_not_writable():
    with _mock_ckan(org="link-digital", writable_orgs=["someone-else"]):
        d = ckan_publish.doctor()
    aa = next(c for c in d["checks"] if c["step"] == "auth_and_org")
    assert aa["ok"] is False and "not among" in aa["detail"].lower()


def _main() -> int:
    tests = [
        test_live_push_creates_package_then_uploads_file_resource,
        test_live_push_updates_on_name_conflict,
        test_owner_org_included_when_set,
        test_auth_header_configurable_and_token_stripped,
        test_license_id_default_and_override,
        test_create_failure_surfaces_real_error_not_masked,
        test_resource_failure_falls_back_to_dummy_node,
        test_reconstructed_time_publish_uploads_resource,
        test_doctor_unconfigured_bails_at_config,
        test_doctor_passes_when_token_can_create_in_org,
        test_doctor_flags_anonymous_token,
        test_doctor_flags_org_not_writable,
    ]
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
