#!/usr/bin/env python3
"""Tests for the Alpha-12 PUBLIC EDITION cut (daemon/code_anchor section 7) — offline, no git.

Discharges PUB-P1 THE CLEAN CUT and the mechanism half of PUB-P2 THE SEAL PRECEDES THE PUSH
(docs/alpha-12-13-public-edition-design.md §9, private origin): stage_public_cut copies exactly
the public set (the excluded corpus absent by construction); public_firewall_scan REFUSES
restricted/identity bytes yet passes the recognized record's @-forms; the whole-tree seal
verifies against the staged tree and re-derives (a fresh clone re-arrives at the commitment).

Every forbidden needle in this file is obtained FROM the engine's own
``public_firewall_strings()`` — never written as a literal — so this test (which itself ships
in the clear tree) can never trip the very firewall it proves.

Run from the project root:
    python ooi_network/tests/test_release_public.py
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
        if isinstance(content, bytes):
            p.write_bytes(content)
        else:
            p.write_text(content, encoding="utf-8")


def _needle(label_part: str) -> bytes:
    """Fetch a forbidden needle from the engine by (part of) its label — the single source."""
    for label, needle in CA.public_firewall_strings():
        if label_part in label:
            return needle
    raise AssertionError(f"no firewall needle labelled like {label_part!r}")


def _run() -> int:
    checks = []
    export = Path(tempfile.mkdtemp(prefix="ooi_pub_export_"))
    out = Path(tempfile.mkdtemp(prefix="ooi_pub_out_"))
    try:
        key = CA.generate_signing_key()
        classification = _needle("classification")
        email = _needle("operator email")
        # The synthetic clean export: public scaffolding + code trees + the corpus that must
        # NOT cross.  The genesis CSV carries the persona's PUBLIC medium URL (the recognized
        # record) — the @-form needles must pass it.
        _write(export, {
            "README.md": "root readme\n", "LICENSE": "lic\n", "pyproject.toml": "[project]\n",
            "assets/logo.svg": "<svg/>\n",
            "ooi_brand/README.md": "brand\n",
            "ooi_ckan/README.md": "ckan\n",
            "ooi_docs/index.md": "docs site\n",
            "ooi_oaooa/README.md": "app\n",
            "ooi_social/genesis/constructs.csv":
                "c001,https://medium.com/@steven.decosta/a-public-construct-1234abcd,"
                "https://www.linkdigital.com.au\n",
            "ooi_network/README.md": "net readme (the public edition)\n",
            "ooi_network/release.toml": "version = 'x'\n",
            "ooi_network/bin/tool.py": "t = 1\n",
            "ooi_network/client/page.html": "<h1>page</h1>\n",
            "ooi_network/daemon/x.py": "x = 1\n",
            "ooi_network/experiments/e.py": "e = 1\n",
            "ooi_network/soa/y.py": "y = 2\n",
            "ooi_network/tests/t.py": "t = 2\n",
        })
        # the corpus (must never cross): a restricted doc + an ops runbook + a logs placeholder
        _write(export, {
            "ooi_network/docs/secret-design.md": b"**Classification:** " + classification[len(b"Classification: "):] + b" -- corpus\n",
            "ooi_network/deploy/runbook.md": b"ops topology; " + email + b"example\n",
            "ooi_network/logs/.gitkeep": "",
        })
        spec = {
            "exclude": {"dirs": ["ooi_network/logs", "ooi_network/docs", "ooi_network/deploy"]},
            "publish": {
                "public_files_at": [".", "ooi_network"],
                "public_tree": ["assets", "ooi_brand", "ooi_ckan", "ooi_docs", "ooi_oaooa",
                                "ooi_social",
                                "ooi_network/bin", "ooi_network/client", "ooi_network/daemon",
                                "ooi_network/experiments", "ooi_network/soa",
                                "ooi_network/tests"],
                "signed": [],
            },
        }
        excluded = spec["exclude"]["dirs"]

        tree = out / "tree"
        plan = CA.stage_public_cut(export, spec, tree)
        checks.append(("the cut stages the public files + trees",
                       (tree / "README.md").exists() and (tree / "assets/logo.svg").exists()
                       and (tree / "ooi_network/daemon/x.py").exists()
                       and (tree / "ooi_network/tests/t.py").exists()))
        checks.append(("the excluded corpus is ABSENT from the staged tree",
                       not (tree / "ooi_network/docs").exists()
                       and not (tree / "ooi_network/deploy").exists()
                       and not (tree / "ooi_network/logs").exists()))
        checks.append(("no unclassified areas under the revised designation",
                       plan["unclassified"] == []))

        problems = CA.public_firewall_scan(tree, excluded)
        checks.append(("the firewall is CLEAN on the honest cut (the recognized record's "
                       "@-forms pass)", problems == []))

        # plant a restricted-classification byte in a staged file -> refused
        (tree / "ooi_network/daemon/leak1.py").write_bytes(b"# " + classification + b"\n")
        p1 = CA.public_firewall_scan(tree, excluded)
        checks.append(("the firewall trips on a planted classification marker",
                       any("classification" in p for p in p1)))
        (tree / "ooi_network/daemon/leak1.py").unlink()

        # plant the operator email -> refused
        (tree / "ooi_docs/leak2.md").write_bytes(b"contact " + email + b"corp\n")
        p2 = CA.public_firewall_scan(tree, excluded)
        checks.append(("the firewall trips on a planted operator email",
                       any("operator email" in p for p in p2)))
        (tree / "ooi_docs/leak2.md").unlink()

        # plant the private signing identity -> refused
        _write(tree, {"ooi_network/bin/identity.json": "{}"})
        p3 = CA.public_firewall_scan(tree, excluded)
        checks.append(("the firewall trips on a staged identity.json",
                       any("identity.json" in p for p in p3)))
        (tree / "ooi_network/bin/identity.json").unlink()

        # an excluded path present in the tree -> refused
        _write(tree, {"ooi_network/docs/strayed.md": "should not be here\n"})
        p4 = CA.public_firewall_scan(tree, excluded)
        checks.append(("the firewall trips on an excluded path present in the tree",
                       any("excluded path present" in p for p in p4)))
        shutil.rmtree(tree / "ooi_network/docs")

        # the seal over the EXACT public tree: whole-codebase shape (version, NO area), verified
        commitment, manifest = CA.commit_tree(tree)
        signal = CA.seal(commitment, signing_key_hex=key, persona="starl3n",
                         handle="github.com/starl3n", statement_of_intent="the public edition",
                         version="alpha-12.1.0")
        v = CA.verify_signal(signal, root=tree)
        checks.append(("the signal seals + the staged tree re-derives the commitment",
                       v["seal_valid"] and v["commitment_matches"] and v["verified"]))
        checks.append(("the public-edition signal is whole-codebase (version, no area)",
                       signal.get("version") == "alpha-12.1.0" and "area" not in signal))
        re_commit, _ = CA.commit_tree(tree)
        checks.append(("re-derivation is stable (the PUBLIC_MANIFEST property)",
                       re_commit == commitment and len(manifest) > 0))
    finally:
        shutil.rmtree(export, ignore_errors=True)
        shutil.rmtree(out, ignore_errors=True)

    failures = 0
    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
