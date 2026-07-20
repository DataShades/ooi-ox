"""
CKAN server profile + role credentials — Alpha 10 (CKAN integration, Phase 1)
=============================================================================
The single ``[EXO]`` source of CKAN configuration, used by the publish connector
(``ckan_publish``) and the operator console.  It resolves, from the process
environment (the systemd EnvironmentFile):

  * the portal **URL** (``OOI_CKAN_URL``), owning **org** (``OOI_CKAN_ORG``), the
    header CKAN reads the token from (``OOI_CKAN_AUTH_HEADER``, default
    ``Authorization``; some instances use ``X-CKAN-API-Key``), and the dataset
    **license** (``OOI_CKAN_LICENSE``, default ``cc-by``);
  * three **role credentials** -- ``admin``, ``editor``, ``member`` -- each a
    ``(user, token)`` pair from ``OOI_CKAN_<ROLE>_USER`` / ``OOI_CKAN_<ROLE>_TOKEN``.

Capability is **cumulative**: ``admin >= editor >= member`` (this becomes the grant
ceiling in Phase 2).  **Back-compat:** the legacy single ``OOI_CKAN_API_KEY`` is
treated as the ``editor`` token when ``OOI_CKAN_EDITOR_TOKEN`` is absent, so existing
deployments keep working unchanged.

SECRET DISCIPLINE (``[EXO]``): tokens are returned ONLY by ``role_credentials`` /
``token_for`` for the connector's own use.  They are NEVER logged, NEVER appear in
``public_profile()`` (what the console + manifests see), and NEVER enter the durable
state snapshot.  Tokens are cleaned (``strip`` of whitespace + accidental quotes) to
tolerate a CRLF / quoted value from a hand-edited EnvironmentFile.

Stdlib-only (like ``experiment_base`` / ``grants``): no ``crypto_core`` import.
"""

import os
from typing import Dict, Optional, Tuple

# Cumulative capability ladder: admin >= editor >= member.
ROLES: Tuple[str, ...] = ("admin", "editor", "member")
PUBLISH_ROLE = "editor"          # the role the connector publishes with by default (Phase 2 = per-experiment grant)

ENV_URL = "OOI_CKAN_URL"
ENV_ORG = "OOI_CKAN_ORG"
ENV_AUTH_HEADER = "OOI_CKAN_AUTH_HEADER"
ENV_LICENSE = "OOI_CKAN_LICENSE"
ENV_LEGACY_TOKEN = "OOI_CKAN_API_KEY"        # back-compat -> editor token

_DEFAULT_AUTH_HEADER = "Authorization"
_DEFAULT_LICENSE = "cc-by"


def _clean(v: Optional[str]) -> str:
    """Tolerate CRLF / surrounding whitespace / accidental quotes from the env file."""
    return (v or "").strip().strip('"').strip()


# --- non-secret settings ----------------------------------------------------

def url() -> str:
    return _clean(os.environ.get(ENV_URL)).rstrip("/")


def org() -> Optional[str]:
    return _clean(os.environ.get(ENV_ORG)) or None


def auth_header() -> str:
    return _clean(os.environ.get(ENV_AUTH_HEADER)) or _DEFAULT_AUTH_HEADER


def license_id() -> str:
    return _clean(os.environ.get(ENV_LICENSE)) or _DEFAULT_LICENSE


# --- role credentials ([EXO] secrets) ---------------------------------------

def _role_env(role: str) -> Tuple[str, str]:
    r = role.upper()
    return f"OOI_CKAN_{r}_USER", f"OOI_CKAN_{r}_TOKEN"


def role_credentials(role: str) -> Tuple[Optional[str], Optional[str]]:
    """``(user, token)`` for a role, or ``(None, None)`` if unconfigured.  The token
    is cleaned (CRLF/quote tolerant).  ``editor`` falls back to the legacy
    ``OOI_CKAN_API_KEY``.  ``[EXO]`` ONLY -- never log or expose the token."""
    if role not in ROLES:
        raise ValueError(f"unknown CKAN role '{role}'")
    user_env, tok_env = _role_env(role)
    token = _clean(os.environ.get(tok_env))
    user = _clean(os.environ.get(user_env))
    if not token and role == "editor":
        token = _clean(os.environ.get(ENV_LEGACY_TOKEN))      # back-compat
    return (user or None), (token or None)


def token_for(role: str = PUBLISH_ROLE) -> Optional[str]:
    return role_credentials(role)[1]


def is_role_configured(role: str) -> bool:
    return bool(token_for(role))


def is_configured() -> bool:
    """Live publish is possible once the portal URL and at least the publish-role
    token (or the legacy ``OOI_CKAN_API_KEY``) are present."""
    return bool(url() and token_for(PUBLISH_ROLE))


# --- public view (NO tokens) ------------------------------------------------

def public_profile() -> Dict:
    """JSON-safe profile for the console + manifests.  Contains NO tokens -- only the
    non-secret settings, which roles have a token configured, and each role's
    (non-secret) username."""
    return {
        "configured": is_configured(),
        "url": url() or None,
        "org": org(),
        "auth_header": auth_header(),
        "license": license_id(),
        "publish_role": PUBLISH_ROLE,
        "roles": {r: is_role_configured(r) for r in ROLES},
        "users": {r: role_credentials(r)[0] for r in ROLES},
    }
