#!/usr/bin/env python3
"""
ooi-code-anchor -- seal a codebase to a persona; publish ONLY the accountability signal (Alpha 13 CX).
======================================================================================================
Design: docs/cx-code-history-design.md.  Computes a deterministic commitment over a release tree, seals
it (Ed25519) to this persona's statement of intent + the licence it opts into, and emits the **signal**
(the public, verifiable accountability artifact).  The code stays **confined** -- only the signal is
shared/published.  A recipient proves a copy IS the sealed release with `verify` -- no private key, no
server.

    python ooi_network/bin/ooi-code-anchor.py whoami
    python ooi_network/bin/ooi-code-anchor.py seal   <tree> --intent "..." [--out signal.json] [--publish]
    python ooi_network/bin/ooi-code-anchor.py verify <tree> --signal signal.json [--persona-key HEX]
    python ooi_network/bin/ooi-code-anchor.py verify <tree> --from https://mldata.opendata.ai/.../signal.json
    python ooi_network/bin/ooi-code-anchor.py publish --signal signal.json        # -> mldata (CKAN)

Identity: $OOI_CODE_ANCHOR_HOME/identity.json (default ~/.ooi-code-anchor), perms 0600 -- the Ed25519
signing key is generated on first use and never leaves the device; only the public key is shared.
Persona/handle default to Starl3n / github.com/starl3n (override via $OOI_ANCHOR_PERSONA /
$OOI_ANCHOR_HANDLE on first init).  Exit 0 = ok / verified; 1 = error / not verified.
"""

import argparse
import json
import os
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))    # ooi_network/

from daemon import code_anchor as CA                                # noqa: E402


def _home() -> Path:
    return Path(os.environ.get("OOI_CODE_ANCHOR_HOME") or (Path.home() / ".ooi-code-anchor"))


def _identity() -> dict:
    p = _home() / "identity.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    _home().mkdir(parents=True, exist_ok=True)
    ident = {
        "persona": os.environ.get("OOI_ANCHOR_PERSONA") or "Starl3n",
        "handle": os.environ.get("OOI_ANCHOR_HANDLE") or "github.com/starl3n",
        "signing_key": CA.generate_signing_key(),
    }
    p.write_text(json.dumps(ident, indent=2), encoding="utf-8")
    try:
        p.chmod(stat.S_IRUSR | stat.S_IWUSR)        # 0600 -- the signing key is private
    except OSError:
        pass
    return ident


def _read_intent(intent: str, persona: str, handle: str, licence: str) -> str:
    if not intent:
        return (f"I, {persona} ({handle}), seal this codebase as the Alpha 13 CX anchor, "
                f"accountable under {licence}.")
    if intent.startswith("@"):
        return Path(intent[1:]).read_text(encoding="utf-8").strip()
    return intent


def _do_seal(args, persona, handle, key) -> int:
    try:
        signal, manifest = CA.seal_tree(
            args.tree, signing_key_hex=key, persona=persona, handle=handle,
            statement_of_intent=_read_intent(args.intent, persona, handle, args.licence),
            licence=args.licence)
    except CA.AnchorError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    Path(args.out).write_text(json.dumps(signal, indent=2), encoding="utf-8")
    print(f"persona     {persona} ({handle})")
    print(f"commitment  {signal['commitment']}")
    print(f"public_key  {CA.public_key_of(key)}")
    print(f"signal      {args.out}  ({len(manifest)} files committed; code CONFINED)")
    if args.manifest:
        Path(args.manifest).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"manifest    {args.manifest}  (LOCAL / confined -- do NOT publish)")
    if args.publish:
        from daemon import ckan_publish                  # lazy -- only the publish path needs CKAN
        res = ckan_publish.publish_code_anchor(signal)
        print(f"publish     {res.get('ckan')}: {res.get('dataset_url') or res.get('path') or res.get('detail') or ''}")
    return 0


def _do_verify(args) -> int:
    if args.from_url:
        import httpx
        try:
            r = httpx.get(args.from_url, timeout=30.0)
            r.raise_for_status()
            signal = r.json()
        except Exception as exc:                          # noqa: BLE001
            print(f"error: cannot fetch signal from {args.from_url} ({type(exc).__name__})", file=sys.stderr)
            return 1
    else:
        signal = json.loads(Path(args.signal).read_text(encoding="utf-8"))
    try:
        v = CA.verify_signal(signal, root=args.tree, expect_public_key=(args.persona_key or None))
    except CA.AnchorError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    pin = ("  [PINNED OK]" if v["persona_pinned"]
           else "  [NOT the pinned key]" if v["persona_pinned"] is False else "")
    commit = ("MATCHES this tree" if v["commitment_matches"]
              else "MISMATCH" if v["commitment_matches"] is False else "(tree not checked)")
    print(f"persona     {v['persona']} ({v['handle']})")
    print(f"public_key  {v['public_key']}{pin}")
    print(f"licence     {v['licence']}")
    print(f"seal        {'VALID' if v['seal_valid'] else 'INVALID'}")
    print(f"commitment  {commit}")
    print(f"=> {'VERIFIED -- this IS the sealed release' if v['verified'] else 'NOT verified'}")
    return 0 if v["verified"] else 1


def _do_publish(args) -> int:
    signal = json.loads(Path(args.signal).read_text(encoding="utf-8"))
    from daemon import ckan_publish
    res = ckan_publish.publish_code_anchor(signal)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ckan") in ("posted", "stub", "simulated") else 1


def _do_record(args) -> int:
    import httpx
    signal = json.loads(Path(args.signal).read_text(encoding="utf-8"))
    token = args.token or os.environ.get("OOI_BOUNDARY_TOKEN", "")
    headers = {"Authorization": f"Bearer {token}"} if token else {}   # [EXO] boundary (disarmed -> no header)
    try:
        r = httpx.post(f"{args.soa.rstrip('/')}/admin/code-anchor",
                       json={"signal": signal}, headers=headers, timeout=60.0)
    except Exception as exc:                          # noqa: BLE001
        print(f"error: cannot reach {args.soa} ({type(exc).__name__})", file=sys.stderr)
        return 1
    if r.status_code != 200:
        print(f"error: record -> HTTP {r.status_code}: {r.text[:200]}", file=sys.stderr)
        return 1
    res = r.json()
    md = res.get("mldata") or {}
    print(f"recorded    {res.get('recorded')}  (seq {res['node']['seq']}, lineage count {res['count']})")
    print(f"mldata      {md.get('ckan')}: {md.get('dataset_url') or md.get('path') or ''}")
    return 0


def _do_rehydrate(args) -> int:
    import httpx
    token = args.token or os.environ.get("OOI_BOUNDARY_TOKEN", "")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        r = httpx.post(f"{args.soa.rstrip('/')}/admin/code-anchor/rehydrate", headers=headers, timeout=30.0)
    except Exception as exc:                          # noqa: BLE001
        print(f"error: cannot reach {args.soa} ({type(exc).__name__})", file=sys.stderr)
        return 1
    if r.status_code != 200:
        print(f"error: rehydrate -> HTTP {r.status_code}: {r.text[:200]}", file=sys.stderr)
        return 1
    res = r.json()
    print(f"rehydrated  {res.get('rehydrated')}  (lineage count {res.get('count')})")
    if not res.get("rehydrated"):
        print(f"  {res.get('reason')}")
        for p in (res.get("problems") or [])[:5]:
            print(f"    - {p}")
    return 0 if res.get("rehydrated") else 1


def _release_phaselock(args, export, plan, out, *, persona_seed: str, version: str):
    """The Alpha-13 ceremony: phase-lock (and, with --confine, byte-confine) EVERY signed folder against the
    running CX experiment -- one moment-key PER folder (fault-tolerant, granular, counterfactual). Writes the
    per-folder moment-keys (+ `.ooicx` bundles) into out/signals/ and a `cx-manifest.json`. A per-folder
    failure is logged, not fatal. Returns the summary dict."""
    import httpx
    os.environ.setdefault("OOI_VDF_MODE", "inline")          # the PoW grounding needs it inline
    from daemon import cx_client                              # noqa: E402 -- the shared phase-lock flow
    from daemon import cx_phaselock as PL                     # noqa: E402
    confine = bool(getattr(args, "confine", False))
    CC = None
    if confine:
        from daemon import cx_confine as CC                   # noqa: E402

    base = args.soa.rstrip("/")
    sigs = out / "signals"
    persona = PL.persona_id(persona_seed)
    entries, locked, confined = [], 0, 0
    with httpx.Client(base_url=base) as client:
        for area in plan["signed_areas"]:
            folder = export / area
            try:
                res = cx_client.lock_folder(client, persona_seed=persona_seed, folder=folder, area=area,
                                            version=version, relock=bool(getattr(args, "relock", False)))
            except Exception as exc:                          # noqa: BLE001 -- a folder failure is non-fatal
                print(f"  ! {area}: phase-lock failed ({type(exc).__name__}: {exc})", file=sys.stderr)
                entries.append({"area": area, "status": "error", "error": str(exc)})
                continue
            entry = {"area": area, "status": res["status"], "commitment": res["commitment"],
                     "moment": res.get("moment")}
            if res["status"] in ("registered", "relocked"):
                locked += 1
                slug = CA.area_slug(area)
                keyrec = {"persona": res["persona"], "area": area, "version": version,
                          "commitment": res["commitment"], "moment": res["moment"],
                          "checksum": res["checksum"], "moment_key": res["moment_key"]}
                (sigs / f"{slug}.moment-key.json").write_text(json.dumps(keyrec, indent=2), encoding="utf-8")
                entry["checksum"] = res["checksum"]
                entry["mldata"] = (res.get("mldata") or {}).get("dataset_url")
                if confine:
                    try:
                        bundle = CC.confine(folder, res["moment_key"],
                                            meta={k: keyrec[k] for k in ("persona", "area", "version", "moment")})
                        (sigs / f"{slug}.ooicx").write_bytes(bundle)
                        entry["confined"] = f"{slug}.ooicx"
                        confined += 1
                    except Exception as exc:                  # noqa: BLE001
                        print(f"  ! {area}: confine failed ({exc})", file=sys.stderr)
            entries.append(entry)
    summary = {"persona": persona, "version": version, "soa": base,
               "locked": locked, "confined": confined, "areas": entries}
    (out / f"release_{args.persona}.cx-manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def _do_release(args) -> int:
    import io
    import shutil
    import subprocess
    import tarfile
    import tempfile
    import tomllib

    repo = Path(args.repo).resolve()
    spec_dir = repo / "ooi_network"
    base_path, persona_path = spec_dir / "release.toml", spec_dir / f"release_{args.persona}.toml"
    if not base_path.exists() or not persona_path.exists():
        print(f"error: need {base_path.name} + {persona_path.name} in {spec_dir}", file=sys.stderr)
        return 1
    with open(base_path, "rb") as f:
        base = tomllib.load(f)
    with open(persona_path, "rb") as f:
        pspec = tomllib.load(f)
    spec = dict(base)
    if pspec.get("allowances"):                          # persona may override the base designation
        spec.setdefault("publish", {}).update(pspec["allowances"])
    pb = pspec.get("persona", {})
    persona = pb.get("handle", args.persona)
    handle, intent = pb.get("github", ""), pb.get("statement_of_intent", "")
    version = args.version or base.get("version", "")
    if not version:
        print("error: no version (set --version or release.toml version)", file=sys.stderr)
        return 1

    key = _identity()["signing_key"]                     # the local signing key; the SPEC names the public persona
    public_key = CA.public_key_of(key)
    cx_summary = None

    export = Path(tempfile.mkdtemp(prefix="ooi_release_"))
    try:
        proc = subprocess.run(["git", "archive", "--format=tar", args.ref],
                              cwd=str(repo), capture_output=True)
        if proc.returncode != 0:
            print(f"error: git archive {args.ref} failed: {proc.stderr.decode(errors='replace')[:200]}",
                  file=sys.stderr)
            return 1
        with tarfile.open(fileobj=io.BytesIO(proc.stdout)) as tf:
            tf.extractall(export)                        # clean export: tracked files only, no .git/.claude

        plan = CA.resolve_release(spec, export)
        if plan["unclassified"]:
            print("WARNING: unclassified areas (neither published nor signed -- designate in release.toml):",
                  file=sys.stderr)
            for u in plan["unclassified"]:
                print(f"  - {u}", file=sys.stderr)

        out = Path(args.out)
        if out.exists():
            shutil.rmtree(out)
        (out / "signals").mkdir(parents=True, exist_ok=True)
        for rel in plan["public_files"]:
            (out / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(export / rel, out / rel)
        for d in plan["public_trees"]:
            shutil.copytree(export / d, out / d)
        signed_signals = CA.seal_areas(export, plan["signed_areas"], signing_key_hex=key, persona=persona,
                                       handle=handle, statement_of_intent=intent, version=version)
        for area, sig in signed_signals:
            (out / "signals" / f"{CA.area_slug(area)}.signal.json").write_text(
                json.dumps(sig, indent=2), encoding="utf-8")
        manifest = CA.release_manifest(
            persona=persona, handle=handle, version=version, public_key=public_key,
            statement_of_intent=intent, licence=CA.DEFAULT_LICENCE, public_files=plan["public_files"],
            public_trees=plan["public_trees"], signed_signals=signed_signals)
        (out / f"release_{args.persona}.manifest.json").write_text(json.dumps(manifest, indent=2),
                                                                   encoding="utf-8")
        if getattr(args, "soa", ""):                         # Alpha-13 ceremony: phase-lock the signed tree
            cx_summary = _release_phaselock(args, export, plan, out, persona_seed=key, version=version)
        shutil.copy2(persona_path, out / persona_path.name)
        shutil.copy2(base_path, out / base_path.name)
    finally:
        shutil.rmtree(export, ignore_errors=True)

    print(f"release     {persona}@{version}")
    print(f"public_key  {public_key}")
    print(f"public      {len(plan['public_files'])} file(s) + {len(plan['public_trees'])} tree(s) in clear")
    print(f"signed      {len(signed_signals)} folder(s) -> signals/ (source CONFINED)")
    if cx_summary:
        extra = f", {cx_summary['confined']} byte-confined" if cx_summary['confined'] else ""
        print(f"phase-lock  {cx_summary['locked']}/{len(plan['signed_areas'])} signed folder(s) locked to CX{extra}")
    print(f"staging     {Path(args.out).resolve()}")
    if plan["unclassified"]:
        print(f"  NOTE: {len(plan['unclassified'])} unclassified area(s) skipped -- see the warning above")
    return 0


def _do_release_public(args) -> int:
    """Stage the Alpha-12 PUBLIC EDITION (the 2026-07-17 posture revision): the code in CLEAR,
    the restricted corpus + ops runbooks held on the private origin, THE SEAL COMPUTED OVER THE
    EXACT PUBLIC TREE.  Layout: <out>/tree/ = the push-ready working tree; <out>/anchor/ = the
    signal + the PUBLIC manifest (OUTSIDE tree/ so a fresh clone re-derives the commitment).
    THE FIREWALL SCAN refuses to stage on any restricted/identity byte (probe PUB-P1).  The push
    itself is a GATED ceremony -- deploy/github-publication.md (private origin)."""
    import io
    import shutil
    import subprocess
    import tarfile
    import tempfile
    import tomllib

    repo = Path(args.repo).resolve()
    spec_dir = repo / "ooi_network"
    base_path, persona_path = spec_dir / "release.toml", spec_dir / f"release_{args.persona}.toml"
    if not base_path.exists() or not persona_path.exists():
        print(f"error: need {base_path.name} + {persona_path.name} in {spec_dir}", file=sys.stderr)
        return 1
    with open(base_path, "rb") as f:
        base = tomllib.load(f)
    with open(persona_path, "rb") as f:
        pspec = tomllib.load(f)
    spec = dict(base)
    if pspec.get("allowances"):
        spec.setdefault("publish", {}).update(pspec["allowances"])
    pb = pspec.get("persona", {})
    persona = pb.get("handle", args.persona)
    handle, intent = pb.get("github", ""), pb.get("statement_of_intent", "")
    version = args.version or base.get("version", "")
    if not version:
        print("error: no version (set --version or release.toml version)", file=sys.stderr)
        return 1

    key = _identity()["signing_key"]
    public_key = CA.public_key_of(key)
    excluded = list(spec.get("exclude", {}).get("dirs", []) or [])

    export = Path(tempfile.mkdtemp(prefix="ooi_release_public_"))
    try:
        proc = subprocess.run(["git", "archive", "--format=tar", args.ref],
                              cwd=str(repo), capture_output=True)
        if proc.returncode != 0:
            print(f"error: git archive {args.ref} failed: {proc.stderr.decode(errors='replace')[:200]}",
                  file=sys.stderr)
            return 1
        with tarfile.open(fileobj=io.BytesIO(proc.stdout)) as tf:
            tf.extractall(export)                        # clean export: tracked files only

        out = Path(args.out)
        if out.exists():
            shutil.rmtree(out)
        tree, anchor = out / "tree", out / "anchor"
        anchor.mkdir(parents=True, exist_ok=True)
        plan = CA.stage_public_cut(export, spec, tree)
        if plan["unclassified"]:
            print("WARNING: unclassified areas (neither public nor excluded -- designate in "
                  "release.toml):", file=sys.stderr)
            for u in plan["unclassified"]:
                print(f"  - {u}", file=sys.stderr)

        problems = CA.public_firewall_scan(tree, excluded)
        if problems:
            print("REFUSED -- the firewall found restricted/identity material in the staged tree "
                  "(PUB-P1 THE CLEAN CUT):", file=sys.stderr)
            for p in problems:
                print(f"  - {p}", file=sys.stderr)
            shutil.rmtree(out, ignore_errors=True)
            return 1

        commitment, manifest = CA.commit_tree(tree)
        signal = CA.seal(commitment, signing_key_hex=key, persona=persona, handle=handle,
                         statement_of_intent=intent, version=version)
        (anchor / "signal.json").write_text(json.dumps(signal, indent=2), encoding="utf-8")
        (anchor / "PUBLIC_MANIFEST.json").write_text(json.dumps(
            {"recipe": CA.RECIPE, "commitment": commitment, "count": len(manifest),
             "files": manifest}, indent=2), encoding="utf-8")
        (anchor / f"release_{args.persona}.public-manifest.json").write_text(json.dumps(
            {"release": {"identity": f"{persona}@{version}", "persona": persona,
                         "handle": handle, "version": version, "public_key": public_key,
                         "licence": CA.DEFAULT_LICENCE, "statement_of_intent": intent},
             "cut": {"public_files": len(plan["public_files"]),
                     "public_trees": plan["public_trees"], "excluded": sorted(excluded)},
             "firewall": "clean", "commitment": commitment}, indent=2), encoding="utf-8")
        if getattr(args, "publish", False):
            from daemon import ckan_publish
            res = ckan_publish.publish_code_anchor(signal)
            print(f"publish     {res.get('ckan')}: "
                  f"{res.get('dataset_url') or res.get('path') or res.get('detail') or ''}")
    finally:
        shutil.rmtree(export, ignore_errors=True)

    print(f"release     {persona}@{version}  (the PUBLIC EDITION -- code in clear)")
    print(f"public_key  {public_key}")
    print(f"tree        {tree.resolve()}  ({len(plan['public_files'])} root file(s) + "
          f"{len(plan['public_trees'])} tree(s); {len(manifest)} files committed)")
    print(f"excluded    {', '.join(sorted(excluded)) or '(none)'}  (held on the private origin)")
    print(f"commitment  {commitment}")
    print(f"anchor      {anchor.resolve()}  (signal.json + PUBLIC_MANIFEST.json -- outside tree/)")
    print("firewall    clean (PUB-P1)")
    print("[STEP] run the staged tree's own suite:   py -3.11 "
          f"{(tree / 'ooi_network/tests/run_all_tests.py')}")
    print(f"[STEP] record the lineage genesis:        ... record --signal {anchor / 'signal.json'} "
          "--soa https://dev.opendata.ai --token ...")
    print(f"[STEP] verify before the push:            ... verify {tree} --signal "
          f"{anchor / 'signal.json'}")
    print("[STEP] THE PUSH IS GATED -- deploy/github-publication.md (Steven's explicit go)")
    return 0


def _do_cx_lock(args) -> int:
    import httpx
    os.environ.setdefault("OOI_VDF_MODE", "inline")          # local PoW grounding -- no worker pool
    from daemon import cx_client                              # noqa: E402 -- the shared phase-lock flow

    persona_seed = _identity()["signing_key"]                # the persona's local secret (the fold key)
    base = args.soa.rstrip("/")
    relock = bool(getattr(args, "relock", False))
    try:
        with httpx.Client(base_url=base) as client:
            res = cx_client.lock_folder(client, persona_seed=persona_seed, folder=args.folder,
                                        area=args.area, version=args.version, relock=relock)
    except CA.AnchorError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except RuntimeError as exc:                               # an HTTP status error from the experiment
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:                                  # noqa: BLE001 -- transport / unreachable
        print(f"error: cannot reach {base} ({type(exc).__name__})", file=sys.stderr)
        return 1

    persona, commitment = res["persona"], res["commitment"]
    # Idempotent: an already-registered (area, commitment) is a NO-OP.  Do NOT touch the local moment-key
    # file -- the one saved at the original lock is the valid key.  `--relock` re-seals at a fresh moment.
    if res["status"] == "already":
        print(f"persona     {persona}")
        print(f"area        {args.area}  (commitment {commitment[:16]}...)")
        print(f"ALREADY     registered at moment {res.get('moment')} -- unchanged; key file NOT overwritten.")
        print(f"            to re-seal with a fresh moment-key:  ... cx-lock {args.folder} --relock")
        return 0

    keypath = Path(args.keyout or f"moment-key-{CA.area_slug(args.area)}.json")
    keypath.write_text(json.dumps({"persona": persona, "area": args.area, "version": args.version,
                                   "commitment": commitment, "moment": res["moment"],
                                   "checksum": res["checksum"], "moment_key": res["moment_key"]},
                                  indent=2), encoding="utf-8")
    md = res.get("mldata") or {}
    relabel = "  (RELOCK -- superseded the prior moment)" if res["status"] == "relocked" else ""
    print(f"persona     {persona}")
    print(f"area        {args.area}  (commitment {commitment[:16]}...)")
    print(f"phase-lock  moment={res['moment']}{relabel}")
    print(f"registered  True  (act seq {res.get('seq')}, count {res.get('count')})")
    print(f"mldata      {md.get('ckan')}: {md.get('dataset_url') or md.get('path') or ''}")
    print(f"moment-key  {keypath}  (LOCAL -- keep secret; reveal it to verify the claim later)")
    return 0


def _do_cx_verify(args) -> int:
    from daemon import cx_phaselock as PL                    # noqa: E402
    try:
        key = json.loads(Path(args.key).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: cannot read moment-key file {args.key} ({exc})", file=sys.stderr)
        return 1
    try:
        commitment, _ = CA.commit_tree(args.folder)
    except CA.AnchorError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    commit_ok = (commitment == key.get("commitment"))
    checksum = key.get("checksum")
    seal_ok = PL.verify_moment(checksum, key.get("moment_key", ""), commitment=key.get("commitment", ""),
                               area=key.get("area", ""), version=key.get("version", ""),
                               persona=key.get("persona", ""))
    published_ok = None
    if args.soa:
        import httpx
        try:
            r = httpx.get(f"{args.soa.rstrip('/')}/cx/registry",
                          params={"persona": key.get("persona")}, timeout=10.0)
            acts = r.json().get("acts", []) if r.status_code == 200 else []
            pub = next((a for a in acts if a.get("area") == key.get("area")
                        and a.get("commitment") == key.get("commitment")), None)
            published_ok = bool(pub and pub.get("checksum") == checksum)
        except Exception:                                    # noqa: BLE001
            published_ok = False
    print(f"persona     {key.get('persona')}")
    print(f"area        {key.get('area')}  (moment {key.get('moment')})")
    print(f"commitment  {'MATCHES this folder' if commit_ok else 'MISMATCH -- the folder changed'}")
    print(f"seal        {'reproduces the checksum' if seal_ok else 'does NOT reproduce'} (under the moment-key)")
    if args.soa:
        print(f"mldata/SoA  {'matches the registered record' if published_ok else 'NOT found / mismatch on the SoA'}")
    verified = commit_ok and seal_ok and (published_ok is not False)
    print(f"=> {'VERIFIED -- this folder IS what was sealed at that moment' if verified else 'NOT verified'}")
    return 0 if verified else 1


def _do_cx_seal(args) -> int:
    """Confine (encrypt) a folder's bytes under a saved moment-key -> a .ooicx bundle (the
    'signed-only confined' artifact: ship this instead of the cleartext; only the moment-key opens it)."""
    from daemon import cx_confine as CC                       # noqa: E402
    try:
        key = json.loads(Path(args.key).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: cannot read moment-key file {args.key} ({exc})", file=sys.stderr)
        return 1
    mkey = key.get("moment_key")
    if not mkey:
        print("error: the moment-key file has no 'moment_key' field", file=sys.stderr)
        return 1
    try:
        commitment, _ = CA.commit_tree(args.folder)
    except CA.AnchorError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if commitment != key.get("commitment"):
        print(f"warning: this folder's commitment {commitment[:16]}... != the key's "
              f"{str(key.get('commitment'))[:16]}... -- the folder changed since the lock; the bundle "
              f"confines the CURRENT bytes (it will not match the registered moment)", file=sys.stderr)
    meta = {k: key[k] for k in ("persona", "area", "version", "moment") if key.get(k)}
    try:
        bundle = CC.confine(args.folder, mkey, meta=meta)
    except Exception as exc:                                  # noqa: BLE001
        print(f"error: confine failed ({type(exc).__name__}: {exc})", file=sys.stderr)
        return 1
    out = Path(args.out or f"{CA.area_slug(key.get('area') or 'folder')}.ooicx")
    out.write_bytes(bundle)
    print(f"persona     {key.get('persona')}")
    print(f"area        {key.get('area')}  (commitment {commitment[:16]}...)")
    print(f"confined    {out}  ({len(bundle)} bytes -- ChaCha20Poly1305 under the moment-key)")
    print(f"reveal      ... cx-open {out} --key {args.key} --dest <empty-dir>")
    return 0


def _do_cx_open(args) -> int:
    """Reveal (decrypt) a .ooicx bundle with the moment-key + verify the commitment."""
    from daemon import cx_confine as CC                       # noqa: E402
    try:
        key = json.loads(Path(args.key).read_text(encoding="utf-8"))
        blob = Path(args.bundle).read_bytes()
    except (OSError, ValueError) as exc:
        print(f"error: cannot read inputs ({exc})", file=sys.stderr)
        return 1
    mkey = key.get("moment_key")
    if not mkey:
        print("error: the moment-key file has no 'moment_key' field", file=sys.stderr)
        return 1
    ok, commitment = CC.reveal(blob, mkey, args.dest)
    if ok:
        print(f"revealed    {args.bundle} -> {args.dest}")
        print(f"commitment  {commitment[:16]}...  MATCHES (the revealed bytes ARE what was confined)")
        print("=> VERIFIED -- the moment-key opened the bundle + the tree re-derives the commitment")
        return 0
    print("=> FAILED -- wrong moment-key, a tampered bundle, or the extracted tree does not match the "
          "bound commitment", file=sys.stderr)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Seal a codebase to a persona; publish only the accountability signal (Alpha 13 CX).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    se = sub.add_parser("seal", help="commit a tree + seal it to this persona -> the signal")
    se.add_argument("tree", help="path to the codebase tree to seal")
    se.add_argument("--intent", default="", help="statement of intent (text, or @file); a default is used if omitted")
    se.add_argument("--licence", default=CA.DEFAULT_LICENCE, help="the licence the persona opts into")
    se.add_argument("--out", default="code-anchor-signal.json", help="where to write the signal JSON")
    se.add_argument("--manifest", default="", help="optionally write the LOCAL (confined) file manifest here")
    se.add_argument("--publish", action="store_true", help="also publish the signal to mldata (CKAN)")

    ve = sub.add_parser("verify", help="re-derive the commitment from a tree + check the seal")
    ve.add_argument("tree", help="path to the local codebase copy to verify")
    src = ve.add_mutually_exclusive_group(required=True)
    src.add_argument("--signal", help="path to a signal JSON file")
    src.add_argument("--from", dest="from_url", help="fetch the signal JSON from a URL (e.g. an mldata resource)")
    ve.add_argument("--persona-key", default="", help="pin the expected persona public key (hex)")

    pu = sub.add_parser("publish", help="publish an existing signal JSON to mldata (CKAN)")
    pu.add_argument("--signal", required=True, help="path to the signal JSON to publish")

    rec = sub.add_parser("record", help="record a signal as the next code-causal-history node on a SoA (+ publish to mldata)")
    rec.add_argument("--signal", required=True, help="path to the signal JSON to record")
    rec.add_argument("--soa", default="http://localhost:8000", help="SoA base URL (default: localhost on the server)")
    rec.add_argument("--token", default="", help="[EXO] boundary token (else $OOI_BOUNDARY_TOKEN)")

    reh = sub.add_parser("rehydrate", help="rebuild the SoA mirror from mldata (verifies every node before replacing)")
    reh.add_argument("--soa", default="http://localhost:8000", help="SoA base URL (default: localhost on the server)")
    reh.add_argument("--token", default="", help="[EXO] boundary token (else $OOI_BOUNDARY_TOKEN)")

    rel = sub.add_parser("release", help="stage a persona's release (public in clear + signed folders) for their ooi-ox repo")
    rel.add_argument("--persona", required=True, help="the public persona (selects release_<persona>.toml)")
    rel.add_argument("--version", default="", help="release version (default: release.toml's version)")
    rel.add_argument("--ref", default="HEAD", help="git ref to release (a CLEAN export of this ref is sealed)")
    rel.add_argument("--repo", default=".", help="repo root (holds ooi_network/release*.toml)")
    rel.add_argument("--out", default="release-staging", help="staging output dir (= the ooi-ox working tree)")
    rel.add_argument("--soa", default="", help="phase-lock EACH signed folder against the running CX experiment at this SoA URL (the Alpha-13 ceremony)")
    rel.add_argument("--confine", action="store_true", help="also byte-confine each signed folder under its moment-key (.ooicx) [needs --soa]")
    rel.add_argument("--relock", action="store_true", help="re-seal already-registered folders at a fresh moment [needs --soa]")

    rpu = sub.add_parser("release-public",
                         help="stage the Alpha-12 PUBLIC EDITION (code in clear; the corpus held back; "
                              "firewall-scanned; sealed over the exact public tree) -- the push stays a "
                              "gated ceremony")
    rpu.add_argument("--persona", required=True, help="the public persona (selects release_<persona>.toml)")
    rpu.add_argument("--version", default="", help="release version (default: release.toml's version)")
    rpu.add_argument("--ref", default="HEAD", help="git ref to release (a CLEAN export of this ref is staged)")
    rpu.add_argument("--repo", default=".", help="repo root (holds ooi_network/release*.toml)")
    rpu.add_argument("--out", default="release-public-staging",
                     help="staging output dir (tree/ = the push-ready working tree; anchor/ = the signal)")
    rpu.add_argument("--publish", action="store_true", help="also publish the signal to mldata (CKAN)")

    cxl = sub.add_parser("cx-lock", help="phase-lock ONE folder with the CX experiment + register the moment-keyed checksum")
    cxl.add_argument("folder", help="the signed folder to phase-lock (a clean export)")
    cxl.add_argument("--soa", default="http://localhost:8000", help="SoA base URL (the running CX experiment)")
    cxl.add_argument("--area", required=True, help="the area label (e.g. ooi_network/daemon)")
    cxl.add_argument("--version", default="alpha-13.0.0", help="release version")
    cxl.add_argument("--keyout", default="", help="where to save the LOCAL moment-key (for later reveal-verify)")
    cxl.add_argument("--relock", action="store_true",
                     help="re-seal an already-registered folder at a FRESH moment (supersedes the prior moment-key; use if the key was lost)")

    cxv = sub.add_parser("cx-verify", help="reveal-verify a phase-locked folder against its saved moment-key (+ the SoA record)")
    cxv.add_argument("folder", help="the folder to verify (revealed)")
    cxv.add_argument("--key", required=True, help="the saved moment-key JSON (from `cx-lock`)")
    cxv.add_argument("--soa", default="", help="optionally cross-check the SoA's registered record")

    cxs = sub.add_parser("cx-seal", help="confine (encrypt) a folder's bytes under a saved moment-key -> a .ooicx bundle")
    cxs.add_argument("folder", help="the folder to confine (the bytes)")
    cxs.add_argument("--key", required=True, help="the saved moment-key JSON (from `cx-lock`)")
    cxs.add_argument("--out", default="", help="output bundle path (default: <area>.ooicx)")

    cxo = sub.add_parser("cx-open", help="reveal (decrypt) a .ooicx bundle with the moment-key + verify the commitment")
    cxo.add_argument("bundle", help="the .ooicx bundle to open")
    cxo.add_argument("--key", required=True, help="the saved moment-key JSON (the reveal key)")
    cxo.add_argument("--dest", required=True, help="destination dir for the revealed bytes (should be EMPTY)")

    sub.add_parser("whoami", help="print this persona's identity + public key")
    args = ap.parse_args()

    ident = _identity()
    persona, handle, key = ident["persona"], ident["handle"], ident["signing_key"]

    if args.cmd == "whoami":
        print(f"persona     {persona}")
        print(f"handle      {handle}")
        print(f"public_key  {CA.public_key_of(key)}")
        print(f"identity    {_home() / 'identity.json'}")
        return 0
    if args.cmd == "seal":
        return _do_seal(args, persona, handle, key)
    if args.cmd == "verify":
        return _do_verify(args)
    if args.cmd == "publish":
        return _do_publish(args)
    if args.cmd == "record":
        return _do_record(args)
    if args.cmd == "rehydrate":
        return _do_rehydrate(args)
    if args.cmd == "release":
        return _do_release(args)
    if args.cmd == "release-public":
        return _do_release_public(args)
    if args.cmd == "cx-lock":
        return _do_cx_lock(args)
    if args.cmd == "cx-verify":
        return _do_cx_verify(args)
    if args.cmd == "cx-seal":
        return _do_cx_seal(args)
    if args.cmd == "cx-open":
        return _do_cx_open(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
