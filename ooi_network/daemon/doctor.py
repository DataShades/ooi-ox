"""
ooi-doctor -- server config preflight for the current alpha stage (the check logic).
=====================================================================================
Confirms an OOI-OX server is correctly configured + serving before it is trusted to operate (or to
register into the federation). The ``bin/ooi-doctor.py`` CLI wires the live HTTP / socket / env
inputs; this module holds the **checks** so they are testable -- a TestClient caller drives the
SoA-side rungs in ``tests/test_doctor.py``.

Each check yields a ``Row(status, name, detail)`` with status in ``{OK, WARN, FAIL}``:
``WARN`` = works but not production-shaped; ``FAIL`` = a hard misconfiguration. Stdlib-only here
(the CLI brings ``httpx`` + the sockets).
"""

import os
import socket
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

OK, WARN, FAIL = "ok", "warn", "fail"

Caller = Callable[..., Tuple[Optional[int], object]]   # call(method, path, headers=?) -> (status_code, body)


@dataclass
class Row:
    status: str
    name: str
    detail: str


# ── deployed code version ───────────────────────────────────────────────────────

def version_row() -> Row:
    here = Path(__file__).resolve()
    for parent in (here.parent.parent, here.parent.parent.parent):   # ooi_network/, repo root
        pp = parent / "pyproject.toml"
        try:
            if pp.exists():
                for line in pp.read_text(encoding="utf-8").splitlines():
                    if line.strip().startswith("version") and "=" in line:
                        v = line.split("=", 1)[1].strip().strip('"').strip("'")
                        return Row(OK, "version", f"deployed code {v} ({pp.parent.name})")
        except OSError:
            pass
    return Row(WARN, "version", "could not read pyproject version")


# ── env contract ────────────────────────────────────────────────────────────────

def check_env(env: Optional[dict] = None) -> List[Row]:
    """The env contract -- the boundary token (+ its hygiene), the durable state dir, capture/CKAN."""
    e = env if env is not None else os.environ
    rows: List[Row] = []
    tok = e.get("OOI_BOUNDARY_TOKEN")
    if not tok:
        rows.append(Row(WARN, "OOI_BOUNDARY_TOKEN", "unset -- the [EXO] boundary is DISARMED (open admin)"))
    elif tok != tok.strip() or '"' in tok or "'" in tok or "\r" in tok:
        rows.append(Row(FAIL, "OOI_BOUNDARY_TOKEN",
                        "surrounding space / quotes / CR -- will authenticate as nobody (keep it LF + unquoted)"))
    else:
        rows.append(Row(OK, "OOI_BOUNDARY_TOKEN", "set + clean"))
    sd = e.get("OOI_STATE_DIR")
    rows.append(Row(OK, "OOI_STATE_DIR", sd) if sd else
                Row(WARN, "OOI_STATE_DIR", "unset -- state defaults into the repo; set a persistent path in production"))
    cap = e.get("OOI_CAPTURE_DIR")
    rows.append(Row(OK, "OOI_CAPTURE_DIR", cap) if cap else Row(WARN, "OOI_CAPTURE_DIR", "unset"))
    ck = e.get("OOI_CKAN_URL")
    rows.append(Row(OK, "OOI_CKAN_URL", ck) if ck else
                Row(WARN, "OOI_CKAN_URL", "unset -- CKAN export uses the local dummy node"))
    return rows


def check_state_dir(env: Optional[dict] = None) -> Row:
    e = env if env is not None else os.environ
    sd = e.get("OOI_STATE_DIR")
    if not sd:
        return Row(WARN, "state_dir", "OOI_STATE_DIR unset -- durability not guaranteed")
    try:
        os.makedirs(sd, exist_ok=True)
        probe = os.path.join(sd, ".ooi-doctor-probe")
        with open(probe, "w", encoding="utf-8") as f:
            f.write("ok")
        os.remove(probe)
        return Row(OK, "state_dir", f"{sd} writable (durable control plane)")
    except OSError as exc:
        return Row(FAIL, "state_dir", f"{sd} NOT writable: {exc}")


def parse_env_file(path: str) -> dict:
    """Parse a systemd EnvironmentFile (``KEY=VALUE`` per line) into a dict -- **values as-is** (CR /
    quotes preserved) so the hygiene check can still flag them. The service's source of truth on a
    systemd box, where the secrets are NOT in an ad-hoc shell. ``{}`` if the file is absent/unreadable."""
    out: dict = {}
    try:
        with open(path, "r", encoding="utf-8", errors="replace", newline="") as f:
            text = f.read()                    # newline="" -> preserve CR so the hygiene check can flag CRLF
    except OSError:
        return out
    for line in text.split("\n"):
        if line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v
    return out


# ── port reachability ─────────────────────────────────────────────────────────

def check_port(host: str, port: int, label: str) -> Row:
    try:
        with socket.create_connection((host, port), timeout=2):
            return Row(OK, f"port:{label}", f"{host}:{port} open")
    except OSError:
        return Row(FAIL, f"port:{label}", f"{host}:{port} not reachable")


# ── SoA-side rungs (driven by an injected caller -> (code, body)) ──────────────

def check_soa(call: Caller) -> Row:
    code, _ = call("GET", "/experiments")
    return Row(OK, "soa", "up (GET /experiments 200)") if code == 200 else Row(FAIL, "soa", f"GET /experiments -> {code}")


def check_boundary(call: Caller, token: Optional[str]) -> Row:
    """`/admin/grants` is token-gated: without a token -> 401; with the (clean) token -> 200. Confirms
    the boundary is armed AND the token authorizes -- catching the CRLF/quote 'authenticates as nobody'
    footgun live."""
    without, _ = call("GET", "/admin/grants")
    if without == 200:
        return Row(WARN, "boundary", "DISARMED -- /admin/grants is open without a token")
    if not token:
        return Row(WARN, "boundary", "armed; no token available to verify authorization "
                                     "(pass --env-file, or set OOI_BOUNDARY_TOKEN in this shell)")
    with_t, _ = call("GET", "/admin/grants", headers={"Authorization": f"Bearer {token}"})
    if with_t == 200:
        return Row(OK, "boundary", "armed + the token authorizes")
    return Row(FAIL, "boundary", f"token sent but REJECTED (/admin/grants -> {with_t}) "
                                 "-- CRLF/quotes in the token? (the 'authenticates as nobody' footgun)")


def check_federation(call: Caller, label: str = "federation") -> Row:
    """Registration readiness --`GET /federation/root` must return the JSON `{root_id,…}`, not the
    dashboard HTML (the catch-all 200 you get when the API isn't exposed)."""
    code, body = call("GET", "/federation/root")
    if code != 200:
        return Row(FAIL, label, f"absent / not exposed (GET /federation/root -> {code})")
    rid = body.get("root_id") if isinstance(body, dict) else None
    return Row(OK, label, f"live (root_id {rid})") if rid else \
        Row(WARN, label, "/federation/root 200 but no root_id (dashboard HTML? -- not the API)")


def check_public(call: Caller, host: str) -> Row:
    code, _ = call("GET", "/")
    return Row(OK, "public", f"https://{host}/ reachable (200)") if code == 200 else \
        Row(FAIL, "public", f"https://{host}/ -> {code}")


def overall(rows: List[Row]) -> str:
    if any(r.status == FAIL for r in rows):
        return FAIL
    if any(r.status == WARN for r in rows):
        return WARN
    return OK
