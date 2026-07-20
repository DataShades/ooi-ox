#!/usr/bin/env python3
"""Tests for the per-folder release orchestration (Alpha 13) -- daemon/code_anchor section 6.

Offline (no git): resolve_release classifies a tree into public/signed and flags unclassified areas (the
area-level stray guard); seal_areas produces one self-describing signal per signed folder; release_manifest
assembles the result. Also pins backward-compatibility: a single-codebase seal carries no area/version.

Run from the project root:
    python ooi_network/tests/test_code_anchor_release.py
"""

import shutil
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import code_anchor as CA                       # noqa: E402


def _write(base: Path, files: dict):
    for rel, content in files.items():
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")


def _run() -> int:
    checks = []
    tree = Path(tempfile.mkdtemp(prefix="ooi_rel_"))
    try:
        key = CA.generate_signing_key()
        _write(tree, {
            "README.md": "root readme\n", "LICENSE": "lic\n",
            "assets/logo.svg": "<svg/>\n",
            "ooi_brand/brand.md": "brand\n",                 # a root dir NOT in public_tree -> unclassified
            "ooi_network/README.md": "net readme\n",
            "ooi_network/run_soa.py": "soa\n",
            "ooi_network/daemon/x.py": "x = 1\n",
            "ooi_network/soa/y.py": "y = 2\n",               # an ooi_network subdir NOT in signed -> unclassified
        })
        spec = {"publish": {
            "public_files_at": [".", "ooi_network"],
            "public_tree": ["assets"],
            "signed": ["ooi_network/daemon"],
        }}

        plan = CA.resolve_release(spec, tree)
        checks.append(("public_files = root files + ooi_network root files",
                       set(plan["public_files"]) == {"README.md", "LICENSE",
                                                     "ooi_network/README.md", "ooi_network/run_soa.py"}))
        checks.append(("public_trees = [assets]", plan["public_trees"] == ["assets"]))
        checks.append(("signed_areas = [ooi_network/daemon]", plan["signed_areas"] == ["ooi_network/daemon"]))
        checks.append(("unclassified flags the undesignated root dir + ooi_network subdir",
                       "ooi_brand/" in plan["unclassified"] and "ooi_network/soa/" in plan["unclassified"]))

        # the release-public guard (Alpha 12): an ooi_network subdir designated public_tree
        # (the clear cut) is NOT flagged unclassified; an undesignated one still is
        spec2 = {"publish": {
            "public_files_at": [".", "ooi_network"],
            "public_tree": ["assets", "ooi_network/daemon"],
            "signed": [],
        }}
        plan2 = CA.resolve_release(spec2, tree)
        checks.append(("a public_tree ooi_network subdir is not flagged unclassified (the "
                       "release-public guard)",
                       "ooi_network/daemon/" not in plan2["unclassified"]
                       and "ooi_network/soa/" in plan2["unclassified"]))

        signed = CA.seal_areas(tree, plan["signed_areas"], signing_key_hex=key, persona="starl3n",
                               handle="github.com/starl3n", statement_of_intent="seal",
                               version="alpha-13.0.0")
        checks.append(("one signal per signed folder",
                       len(signed) == 1 and signed[0][0] == "ooi_network/daemon"))
        area, sig = signed[0]
        checks.append(("the per-folder signal seals (Ed25519 valid)", CA.verify_signal(sig)["seal_valid"]))
        checks.append(("the signal is self-describing (area + version)",
                       sig.get("area") == "ooi_network/daemon" and sig.get("version") == "alpha-13.0.0"))

        man = CA.release_manifest(persona="starl3n", handle="github.com/starl3n", version="alpha-13.0.0",
                                  public_key=CA.public_key_of(key), statement_of_intent="seal",
                                  licence=CA.DEFAULT_LICENCE, public_files=plan["public_files"],
                                  public_trees=plan["public_trees"], signed_signals=signed)
        checks.append(("manifest identity = persona@version",
                       man["release"]["identity"] == "starl3n@alpha-13.0.0"))
        checks.append(("manifest signed entry carries commitment + signal ref",
                       man["signed"][0]["commitment"] == sig["commitment"]
                       and man["signed"][0]["signal"] == "signals/ooi_network__daemon.signal.json"))

        plain, _ = CA.seal_tree(tree / "ooi_network/daemon", signing_key_hex=key, persona="starl3n",
                                handle="h", statement_of_intent="s", sealed_at="2026-06-25T00:00:00Z")
        checks.append(("a single-codebase seal carries NO area/version (backward compatible)",
                       "area" not in plain and "version" not in plain))
    finally:
        shutil.rmtree(tree, ignore_errors=True)

    failures = 0
    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
