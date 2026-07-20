#!/usr/bin/env python3
"""Brittleness suite for the code anchor (Alpha 13) -- the test-and-verify modality.

A "matter of note" is only as trustworthy as the determinism under it.  This suite PINS the stable
expectations and probes the known failure modes, so the verifiability contract is explicit:

  * line-ending robustness  -- CRLF and LF trees MUST yield the same commitment (the #1 brittleness, closed)
  * binary integrity        -- binary files are hashed RAW (never line-normalized)
  * stray-file sensitivity  -- a stray, non-excluded file CHANGES the commitment (known: seal a clean tree)
  * lineage verification    -- verify_lineage (the rehydrate guard) accepts a valid chain and rejects a
                               forged seal / a broken chain / out-of-order seqs (mldata is not an oracle)

Run from the project root:
    python ooi_network/tests/test_code_anchor_brittleness.py
"""

import copy
import shutil
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import code_anchor as CA                       # noqa: E402


def _tree(files: dict) -> Path:
    d = Path(tempfile.mkdtemp(prefix="ooi_brit_"))
    for rel, content in files.items():
        p = d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content)
    return d


def _run() -> int:
    checks = []
    dirs = []
    try:
        key = CA.generate_signing_key()

        # 1. LINE-ENDING ROBUSTNESS -- the same code with CRLF and with LF commits identically.
        crlf = _tree({"a.py": b"x = 1\r\nif x:\r\n    pass\r\n", "README.md": b"line1\r\nline2\r\n"})
        lf = _tree({"a.py": b"x = 1\nif x:\n    pass\n", "README.md": b"line1\nline2\n"})
        dirs += [crlf, lf]
        c_crlf, _ = CA.commit_tree(crlf)
        c_lf, _ = CA.commit_tree(lf)
        checks.append(("CRLF and LF trees yield the SAME commitment (line-ending robust)", c_crlf == c_lf))

        # 2. BINARY INTEGRITY -- binary files are hashed raw; their exact bytes matter.
        b1 = _tree({"img.bin": b"\x00\x01\r\n\x02"})
        b2 = _tree({"img.bin": b"\x00\x01\n\x02"})
        dirs += [b1, b2]
        cb1, _ = CA.commit_tree(b1)
        cb2, _ = CA.commit_tree(b2)
        checks.append(("binary files are hashed RAW (byte differences preserved, NOT normalized)", cb1 != cb2))

        # 3. STRAY-FILE SENSITIVITY (known brittleness) -- seal a clean tree.
        base = _tree({"a.py": b"x = 1\n"})
        dirs.append(base)
        c_base, _ = CA.commit_tree(base)
        (base / "editor.tmp~").write_bytes(b"junk")          # a stray file NOT in the exclude set
        c_stray, _ = CA.commit_tree(base)
        checks.append(("a stray non-excluded file CHANGES the commitment (known: seal a clean tree)",
                       c_stray != c_base))

        # 4-7. verify_lineage -- the rehydrate guard (mldata is an externality, not an oracle).
        clean = _tree({"a.py": b"x = 1\n"})
        clean2 = _tree({"a.py": b"x = 2\n"})
        dirs += [clean, clean2]
        s1, _ = CA.seal_tree(clean, signing_key_hex=key, persona="Starl3n", handle="github.com/starl3n",
                             statement_of_intent="genesis", sealed_at="2026-06-24T00:00:00Z")
        s2, _ = CA.seal_tree(clean2, signing_key_hex=key, persona="Starl3n", handle="github.com/starl3n",
                             statement_of_intent="second", sealed_at="2026-06-25T00:00:00Z")
        lineage = []
        lineage, _, _ = CA.append_to_lineage(lineage, s1)
        lineage, _, _ = CA.append_to_lineage(lineage, s2)

        ok, probs = CA.verify_lineage(lineage)
        checks.append(("verify_lineage: a valid chain verifies", ok and probs == []))

        forged = copy.deepcopy(lineage)
        forged[1]["signal"]["statement_of_intent"] = "forged after sealing"
        ok2, p2 = CA.verify_lineage(forged)
        checks.append(("verify_lineage: a forged node (broken seal) is rejected",
                       not ok2 and any("seal" in p for p in p2)))

        broke = copy.deepcopy(lineage)
        broke[1]["causal_parents"] = ["deadbeef"]
        ok3, p3 = CA.verify_lineage(broke)
        checks.append(("verify_lineage: a broken chain (wrong parent) is rejected",
                       not ok3 and any("causal_parents" in p for p in p3)))

        disorder = [copy.deepcopy(lineage[1]), copy.deepcopy(lineage[0])]
        ok4, _ = CA.verify_lineage(disorder)
        checks.append(("verify_lineage: out-of-order seqs are rejected", not ok4))
    finally:
        for d in dirs:
            shutil.rmtree(d, ignore_errors=True)

    failures = 0
    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
