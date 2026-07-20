#!/usr/bin/env python3
"""
ooi-fresh-slate — reset + reinitialize a clean, fully-open OOI test slate.

Run as root on the SoA host (reads the [EXO] boundary token from the EnvironmentFile):

    /opt/ooi-ox/.venv/bin/python ooi_network/bin/ooi-fresh-slate.py            # defaults
    ... ooi-fresh-slate.py --holo toy --alu-stages logic,arithmetic,differential
    ... ooi-fresh-slate.py --dry-run                                            # print the plan only

Performs an Epoch Reset (control plane only — secrets + root_seed kept), enables +
open-grants every available experiment, then genesis's one standard instance of each
in dependency order (see daemon/fresh_slate.py).
"""

import argparse
import json
import os
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from daemon import fresh_slate  # noqa: E402


def _read_token(env_file: str) -> str:
    try:
        for line in Path(env_file).read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("OOI_BOUNDARY_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip()
    except PermissionError:
        sys.exit(f"cannot read {env_file} (run as root)")
    except FileNotFoundError:
        return ""
    return ""


def _make_call(soa: str, token: str):
    def call(method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(
            soa + path, data=data, method=method,
            headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            sys.exit(f"{method} {path} -> HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
        except urllib.error.URLError as e:
            sys.exit(f"{method} {path} -> cannot reach {soa}: {e.reason}")
    return call


def _purge_blobs(args) -> None:
    cap = args.capture_dir or os.environ.get("OOI_CAPTURE_DIR") or "/var/lib/ooi-ox/captures"
    dum = args.dummy_dir or os.environ.get("OOI_CKAN_DUMMY_DIR") or "/var/lib/ooi-ox/ckan_dummy"
    for d in (cap, dum):
        p = Path(d)
        if not p.is_dir():
            print(f"  (skip {d} — not a directory)")
            continue
        for child in p.iterdir():
            if child.is_dir():
                shutil.rmtree(child, ignore_errors=True)
            else:
                try:
                    child.unlink()
                except OSError:
                    pass
        print(f"  wiped contents of {d}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Reset + reinitialize a clean, fully-open OOI test slate.")
    ap.add_argument("--soa", default="http://127.0.0.1:8000")
    ap.add_argument("--env-file", default="/etc/ooi-ox/ooi-network.env")
    ap.add_argument("--token", default=None, help="boundary token (overrides --env-file)")
    ap.add_argument("--holo", choices=["both", "toy", "substrate"], default="both")
    ap.add_argument("--alu-stages", default="differential",
                    help="comma list, e.g. logic,arithmetic,differential")
    ap.add_argument("--history-source", choices=["paired", "all"], default="paired")
    ap.add_argument("--include-stub", action="store_true")
    ap.add_argument("--no-echo", action="store_true")
    ap.add_argument("--purge", choices=["control-plane", "blobs"], default="control-plane")
    ap.add_argument("--capture-dir", default=None)
    ap.add_argument("--dummy-dir", default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    stages = tuple(s.strip() for s in args.alu_stages.split(",") if s.strip())
    print(f"plan: reset({args.purge}) + open-grant-all -> "
          f"causal_set[{','.join(stages)}], causal_history(source={args.history_source}), "
          f"encrypted_chat{'' if args.no_echo else '+echo'}, "
          f"holographic_relativity[{args.holo}], reconstructed_time"
          f"{', stub' if args.include_stub else ''}")
    if args.dry_run:
        return 0

    token = args.token or _read_token(args.env_file)
    if not token:
        sys.exit("no boundary token (pass --token, or run as root so the EnvironmentFile is readable)")

    if args.purge == "blobs":
        print("purging on-disk test blobs (captures + ckan_dummy):")
        _purge_blobs(args)

    summary = fresh_slate.build_slate(
        _make_call(args.soa, token), holo=args.holo, alu_stages=stages,
        history_source=args.history_source, include_stub=args.include_stub,
        fire_echo=not args.no_echo)

    print(f"\n{summary['reset']}")
    print(f"enabled + opened {len(summary['opened'])} experiment(s)")
    print("genesis'd:")
    for g in summary["genesis"]:
        print(f"  {g['slug']:24s} {g['experiment_id']}  {g.get('capture_route') or ''}")
    if summary["echo"]:
        e = summary["echo"]
        print(f"  echo probe -> host {e['host']}: granted={e['granted']} echoes={e['echoes']}")
    for n in summary["notes"]:
        print(f"  note: {n}")
    print("\ndone — clean, fully-open slate with one of each experiment running.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
