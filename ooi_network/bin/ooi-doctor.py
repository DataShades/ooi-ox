#!/usr/bin/env python3
"""
ooi-doctor — server config preflight for the current alpha stage.
==================================================================
Confirms an OOI-OX server is correctly configured + serving before it is trusted to operate, or to
register into the federation: the deployed version, the env contract, the durable state dir, the
four localhost services, the [EXO] boundary token, and the federation attestation API — locally,
and (with --host) across the public perimeter.

    python ooi_network/bin/ooi-doctor.py                          # local checks
    python ooi_network/bin/ooi-doctor.py --host dev.opendata.ai   # + the public perimeter

Run it on the server, in the venv. Exit 0 = green / warnings only; 1 = a hard failure (FAIL).
"""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))    # ooi_network/

import httpx                                                        # noqa: E402
from daemon import doctor as D                                      # noqa: E402

_SOA = os.environ.get("OOI_SOA_URL", "http://127.0.0.1:8000").rstrip("/")
_GLYPH = {D.OK: " OK ", D.WARN: "WARN", D.FAIL: "FAIL"}


def _caller(base: str):
    def call(method, path, headers=None):
        try:
            r = httpx.request(method, base + path, headers=headers, timeout=15.0)
        except Exception:                                          # noqa: BLE001
            return None, None
        try:
            return r.status_code, r.json()
        except ValueError:
            return r.status_code, r.text
    return call


def main() -> int:
    ap = argparse.ArgumentParser(description="OOI-OX server config preflight (current alpha stage)")
    ap.add_argument("--host", help="public name (e.g. dev.opendata.ai) -- also check the perimeter")
    ap.add_argument("--soa", default=_SOA, help=f"SoA base URL (default {_SOA})")
    ap.add_argument("--env-file", default="/etc/ooi-ox/ooi-network.env",
                    help="systemd EnvironmentFile -- the service's env source of truth (not this shell)")
    args = ap.parse_args()
    envfile = D.parse_env_file(args.env_file)          # what systemd loads for the service (not this shell)
    effenv = {**os.environ, **envfile}                 # the EnvironmentFile wins -- it is what the service runs on
    token = effenv.get("OOI_BOUNDARY_TOKEN")

    rows = [D.version_row()]
    rows += D.check_env(effenv)
    rows.append(D.check_state_dir(effenv))
    rows.append(D.check_port("127.0.0.1", 8050, "dashboard"))
    rows.append(D.check_port("127.0.0.1", 8765, "gateway"))
    rows.append(D.check_port("127.0.0.1", 5432, "postgres"))

    soa = _caller(args.soa)
    rows.append(D.check_soa(soa))
    rows.append(D.check_boundary(soa, token))
    rows.append(D.check_federation(soa, label="federation:local"))

    if args.host:
        pub = _caller(f"https://{args.host}")
        rows.append(D.check_public(pub, args.host))
        rows.append(D.check_federation(pub, label="federation:public"))

    print(f"\nOOI-OX doctor -- SoA {args.soa}" + (f" - host {args.host}" if args.host else ""))
    print(f"env-file {args.env_file} ({len(envfile)} vars)" if envfile
          else f"env-file {args.env_file}: not found -- checking this shell's env only")
    print("-" * 72)
    for r in rows:
        print(f"  [{_GLYPH[r.status]}]  {r.name:<22} {r.detail}")
    verdict = D.overall(rows)
    print("-" * 72)
    print(f"  => {verdict.upper()}"
          + ("" if verdict == D.OK else "  (WARN = works but not production-shaped; FAIL = fix before operating)"))
    print()
    return 1 if verdict == D.FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
