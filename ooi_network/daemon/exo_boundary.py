"""
[EXO] Boundary — god-level external confinement helpers
========================================================
This module is the OUTER membrane of the OOI network.  Its sole concern is
keeping an entity that is *entirely outside the network* from gaining
privileged access to the digital physics of the experiment — reading the
genesis seed off the wire, purging live state, tampering with the Fossil
Record, or sniffing channel content in transit.

It deals ONLY in standard, audited, computational-hardness mechanisms:
bearer-token authority, TLS transport, and (in crypto_core) AEAD + HKDF.

It must NEVER touch the [ENDO] causal interior — the bilateral edge ratchet,
the VDF drag, the holographic envelope, or the onto-epistemic projections.
Those derive their unforgeability from causal history, not from a secret a
"god-level" operator holds.  The two planes are deliberately separate:

    [EXO]  — protects the experiment FROM the outside world   (this module)
    [ENDO] — protects causal truth BETWEEN nodes inside it    (crypto_core)

Threat model handled here
-------------------------
  * Genesis-seed capture      → bearer token on GET /genesis
  * Unauthorised state purge   → bearer token on POST /admin/reset
  * On-the-wire eavesdropping   → TLS (wss / https) transport
  (Channel-content confidentiality + integrity is the AEAD layer in
   crypto_core.ChannelConfinement, also [EXO].)

Operational model
-----------------
The boundary is *armed* when the OOI_BOUNDARY_TOKEN environment variable is
set.  When armed, the SoA enforces the bearer token and every in-network
component (Gateway, Swarm) attaches it automatically.  When unset, the
boundary is disarmed for zero-config local development and the SoA logs a
clear warning — the [ENDO] physics is unaffected either way.

This module imports only the standard library so it can be shared by the SoA
(server-side enforcement) and the Gateway / Swarm (client-side attachment)
without dragging in heavy dependencies.
"""

import hmac
import os
from typing import Dict, Optional

# Environment variables that arm the boundary.  All [EXO]-only.
ENV_TOKEN: str = "OOI_BOUNDARY_TOKEN"     # shared bearer secret (SoA ⇄ Gateway/Swarm)
ENV_TLS_CERT: str = "OOI_TLS_CERT"        # PEM cert path → enables wss/https
ENV_TLS_KEY: str = "OOI_TLS_KEY"          # PEM private-key path

_BEARER_PREFIX = "Bearer "


def token() -> Optional[str]:
    """The active boundary token, or None when the boundary is disarmed (dev)."""
    return os.environ.get(ENV_TOKEN) or None


def is_armed() -> bool:
    """True when a boundary token is configured and therefore enforced."""
    return token() is not None


def auth_headers() -> Dict[str, str]:
    """Client side: HTTP headers carrying the boundary credential.

    Returns an empty dict when the boundary is disarmed, so existing
    zero-config local flows keep working unchanged.
    """
    t = token()
    return {"Authorization": f"{_BEARER_PREFIX}{t}"} if t else {}


def authorize(authorization: Optional[str]) -> bool:
    """Server side: constant-time validation of an incoming Authorization header.

    When the boundary is disarmed (no token configured) every request is
    allowed — this is the documented dev-mode behaviour.  When armed, the
    header must be `Bearer <token>` matching the configured secret.
    """
    expected = token()
    if expected is None:
        return True   # boundary disarmed — dev mode
    if not authorization or not authorization.startswith(_BEARER_PREFIX):
        return False
    presented = authorization[len(_BEARER_PREFIX):]
    # hmac.compare_digest is constant-time — no early-exit timing leak.
    return hmac.compare_digest(presented, expected)


def server_ssl_context():
    """Build a TLS server context from OOI_TLS_CERT / OOI_TLS_KEY, or None.

    Returning None means "serve plaintext" — acceptable only for localhost
    development.  Any non-local deployment should set both env vars so the
    Gateway serves wss:// and the boundary is encrypted on the wire.
    """
    cert = os.environ.get(ENV_TLS_CERT)
    key = os.environ.get(ENV_TLS_KEY)
    if not (cert and key):
        return None
    import ssl   # imported lazily: dev/local paths never pay for it
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=cert, keyfile=key)
    return ctx


def status_line() -> str:
    """Human-readable one-liner for boot logs."""
    armed = "ARMED" if is_armed() else "DISARMED (dev — open /genesis, /admin/reset)"
    tls = "on (wss/https)" if (os.environ.get(ENV_TLS_CERT)
                               and os.environ.get(ENV_TLS_KEY)) else "off (plaintext)"
    return f"[EXO] boundary: {armed}  ·  TLS: {tls}"
