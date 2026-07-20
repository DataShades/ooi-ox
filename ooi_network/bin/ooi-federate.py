#!/usr/bin/env python3
"""
ooi-federate -- register a node with a root OOI-OX server (the federation handshake, node side).
=================================================================================================
Design: docs/federation-root-handshake-design.md. Establishes + maintains this node's trust anchor
with a root (e.g. dev.opendata.ai): mint a seed grant, fold it into the node's local seed, present a
PoW grounding, attest, and "ping" to confirm. The node's private seed stays on this device; only its
digest (node_id) + the seed-anchor commitment cross the wire.

    python ooi_network/bin/ooi-federate.py register --root https://dev.opendata.ai
    python ooi_network/bin/ooi-federate.py status   --root https://dev.opendata.ai
    python ooi_network/bin/ooi-federate.py status   --root https://dev.opendata.ai --results 36,49  # see decay
    python ooi_network/bin/ooi-federate.py whoami

Identity: $OOI_FEDERATE_HOME/identity.json (default ~/.ooi-federate), perms 0600 -- generated on first
register. Exit 0 = anchored; 1 = not anchored / error.
"""

import argparse
import json
import os
import secrets
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))    # ooi_network/
os.environ.setdefault("OOI_VDF_MODE", "inline")                    # local PoW -- no worker pool

import httpx                                                        # noqa: E402
from daemon import federate_client as FC                           # noqa: E402
from daemon import federation as F                                 # noqa: E402


def _home() -> Path:
    return Path(os.environ.get("OOI_FEDERATE_HOME") or (Path.home() / ".ooi-federate"))


def _identity() -> dict:
    p = _home() / "identity.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    _home().mkdir(parents=True, exist_ok=True)
    ident = {"node_seed": secrets.token_hex(32)}
    p.write_text(json.dumps(ident), encoding="utf-8")
    try:
        p.chmod(stat.S_IRUSR | stat.S_IWUSR)        # 0600 -- the seed is private
    except OSError:
        pass
    return ident


def _caller(root: str):
    base = root.rstrip("/")

    def call(method, path, body=None):
        try:
            r = httpx.request(method, base + path, json=body, timeout=30.0)
        except Exception as exc:                                   # noqa: BLE001
            raise FC.FederateError(f"cannot reach {base} ({type(exc).__name__})")
        if r.status_code != 200:
            raise FC.FederateError(f"{method} {path} -> HTTP {r.status_code} "
                                   "(is the root on Alpha 12 with /federation/* exposed?)")
        try:
            return r.json()
        except ValueError:
            raise FC.FederateError(f"{method} {path} -> non-JSON (got the dashboard HTML? "
                                   f"/federation/* is not exposed on {base})")
    return call


def _save_registration(root: str, r: dict) -> None:
    p = _home() / "registrations.json"
    data = {}
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            data = {}
    data[root.rstrip("/")] = {"node_id": r.get("node_id"), "root_id": r.get("root_id"),
                              "anchored": r.get("anchored"), "seed_anchored": r.get("seed_anchored")}
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Register a node with a root OOI-OX server (federation).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    reg = sub.add_parser("register", help="run / re-run the handshake (anchor or re-anchor)")
    reg.add_argument("--root", required=True, help="root server URL, e.g. https://dev.opendata.ai")
    reg.add_argument("--decay", type=float, default=0.25, help="requested trust budget (0.0-0.3)")
    st = sub.add_parser("status", help="ping the root -- confirm this node's standing")
    st.add_argument("--root", required=True)
    st.add_argument("--results", default="", help="comma ints -- node ops since anchor (decay the window)")
    sub.add_parser("whoami", help="print this node's id + identity path")
    args = ap.parse_args()

    seed = _identity()["node_seed"]
    node_id = F.node_id_of(seed)

    if args.cmd == "whoami":
        print(f"node_id   {node_id}")
        print(f"identity  {_home() / 'identity.json'}")
        return 0

    try:
        call = _caller(args.root)
        if args.cmd == "register":
            r = FC.register(call, seed, decay_coefficient=args.decay)
            _save_registration(args.root, r)
            ok = bool(r.get("anchored"))
            print(f"node {r['node_id']} -> root {r.get('root_id')} ({r.get('network')})")
            print(f"  anchored={ok}  seed_anchored={r.get('seed_anchored')}  "
                  f"trust={(r.get('trust') or {}).get('state')}")
            print("  registered." if ok else f"  NOT anchored: {r.get('reason')}")
            return 0 if ok else 1
        # status
        results = [int(x) for x in args.results.split(",") if x.strip()]
        r = FC.status(call, seed, node_results=results)
        ok = bool(r.get("anchored"))
        t = r.get("trust") or {}
        print(f"node {node_id} @ {args.root}: anchored={ok} "
              f"trust={t.get('state')} ({t.get('strikes')}/{t.get('budget')} strikes) "
              f"seed_anchored={r.get('seed_anchored')}")
        if not ok:
            print(f"  {r.get('reason')}  -> re-run `register` to re-anchor")
        return 0 if ok else 1
    except FC.FederateError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
