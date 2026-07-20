#!/usr/bin/env python3
"""
Tests for daemon/ckan_config — the CKAN profile + role credentials (Alpha 10, Phase 1).

Pure / in-process (no network).  Covers role resolution, the OOI_CKAN_API_KEY ->
editor back-compat, CRLF/quote cleaning, and the secret-free public_profile().

Run from the project root:
    python ooi_network/tests/test_ckan_config.py
"""

import contextlib
import json
import os
import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import ckan_config  # noqa: E402

_KEYS = ("OOI_CKAN_URL", "OOI_CKAN_ORG", "OOI_CKAN_AUTH_HEADER", "OOI_CKAN_LICENSE",
         "OOI_CKAN_API_KEY", "OOI_CKAN_ADMIN_USER", "OOI_CKAN_ADMIN_TOKEN",
         "OOI_CKAN_EDITOR_USER", "OOI_CKAN_EDITOR_TOKEN",
         "OOI_CKAN_MEMBER_USER", "OOI_CKAN_MEMBER_TOKEN")


@contextlib.contextmanager
def _env(**kw):
    saved = {k: os.environ.get(k) for k in _KEYS}
    for k in _KEYS:
        os.environ.pop(k, None)
    for k, v in kw.items():
        os.environ[k] = v
    try:
        yield
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def test_defaults_when_unset():
    with _env():
        assert ckan_config.auth_header() == "Authorization"
        assert ckan_config.license_id() == "cc-by"
        assert ckan_config.is_configured() is False
        assert ckan_config.token_for("editor") is None


def test_legacy_api_key_is_editor():
    with _env(OOI_CKAN_URL="https://x", OOI_CKAN_API_KEY="legacy"):
        assert ckan_config.token_for("editor") == "legacy"
        assert ckan_config.is_configured() is True
        assert ckan_config.is_role_configured("editor") is True
        assert ckan_config.is_role_configured("admin") is False


def test_explicit_editor_token_wins_over_legacy():
    with _env(OOI_CKAN_URL="https://x", OOI_CKAN_API_KEY="legacy", OOI_CKAN_EDITOR_TOKEN="ed"):
        assert ckan_config.token_for("editor") == "ed"


def test_role_credentials_and_clean():
    with _env(OOI_CKAN_URL="https://x", OOI_CKAN_ADMIN_USER="adminuser",
              OOI_CKAN_ADMIN_TOKEN='  "atok"\n'):
        u, t = ckan_config.role_credentials("admin")
        assert u == "adminuser" and t == "atok"          # cleaned of surrounding quotes + CRLF
        assert ckan_config.token_for("member") is None


def test_public_profile_has_no_tokens():
    with _env(OOI_CKAN_URL="https://mldata.opendata.ai/", OOI_CKAN_ORG="link-digital",
              OOI_CKAN_AUTH_HEADER="X-CKAN-API-Key", OOI_CKAN_EDITOR_TOKEN="supersecret",
              OOI_CKAN_EDITOR_USER="ed-user"):
        p = ckan_config.public_profile()
        assert p["configured"] is True
        assert p["url"] == "https://mldata.opendata.ai"  # trailing slash trimmed
        assert p["org"] == "link-digital"
        assert p["auth_header"] == "X-CKAN-API-Key"
        assert p["license"] == "cc-by"
        assert p["publish_role"] == "editor"
        assert p["roles"] == {"admin": False, "editor": True, "member": False}
        assert p["users"]["editor"] == "ed-user"
        assert "supersecret" not in json.dumps(p)        # the token NEVER leaks into the public view


def test_unknown_role_raises():
    raised = False
    try:
        ckan_config.role_credentials("superuser")
    except ValueError:
        raised = True
    assert raised, "an unknown role must raise ValueError"


def _main() -> int:
    tests = [
        test_defaults_when_unset,
        test_legacy_api_key_is_editor,
        test_explicit_editor_token_wins_over_legacy,
        test_role_credentials_and_clean,
        test_public_profile_has_no_tokens,
        test_unknown_role_raises,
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
