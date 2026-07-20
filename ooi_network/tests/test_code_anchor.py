#!/usr/bin/env python3
"""Tests for daemon/code_anchor -- the Alpha 13 CX code-accountability anchor (engine).

Pure-local: no server, no VDF.  Covers the deterministic commitment (determinism, exclusions,
sensitivity), the Ed25519 seal/verify roundtrip, tamper detection (tree vs signal), persona pinning,
and the confinement invariant (the signal carries the commitment, never the file manifest).

Run from the project root:
    python ooi_network/tests/test_code_anchor.py
"""

import shutil
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import code_anchor as CA                       # noqa: E402

_SIGNAL_KEYS = {"recipe", "commitment", "persona", "handle", "statement_of_intent", "licence",
                "geometry_slot", "sealed_at", "public_key", "signature"}


def _write(base: Path, files: dict) -> None:
    for rel, content in files.items():
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))


def _run() -> int:
    checks = []
    a = Path(tempfile.mkdtemp(prefix="ooi_anchor_a_"))
    b = Path(tempfile.mkdtemp(prefix="ooi_anchor_b_"))
    try:
        key = CA.generate_signing_key()
        pub = CA.public_key_of(key)

        _write(a, {"README.md": "hello\n", "src/app.py": "print(1)\n", "src/util/h.py": "x = 1\n"})
        c1, m1 = CA.commit_tree(a)
        c1b, _ = CA.commit_tree(a)
        checks.append(("commit is deterministic (same bytes -> same commitment)", c1 == c1b))
        checks.append(("commitment is a sha256 hex", len(c1) == 64 and all(ch in "0123456789abcdef" for ch in c1)))
        checks.append(("manifest covers the 3 files", sorted(r["path"] for r in m1) ==
                       ["README.md", "src/app.py", "src/util/h.py"]))

        # excluded paths do not change the commitment
        _write(a, {".git/config": "[core]\n", "src/__pycache__/app.cpython-311.pyc": b"\x00\x01",
                   "build/out.txt": "junk\n", "identity.json": '{"signing_key":"secret"}'})
        c_excl, _ = CA.commit_tree(a)
        checks.append(("excluded dirs/files (.git, __pycache__, build, identity.json) are ignored",
                       c_excl == c1))

        # a content change DOES change the commitment
        _write(a, {"src/app.py": "print(2)\n"})
        c2, _ = CA.commit_tree(a)
        checks.append(("a content change changes the commitment", c2 != c1))

        # seal/verify roundtrip (tree now at c2)
        signal, manifest = CA.seal_tree(
            a, signing_key_hex=key, persona="Starl3n", handle="github.com/starl3n",
            statement_of_intent="I, Starl3n, commit this codebase as the Alpha 13 anchor.",
            sealed_at="2026-06-24T00:00:00Z")
        checks.append(("seal carries the deterministic commitment", signal["commitment"] == c2))
        checks.append(("signal is exactly the public fields (no leak)", set(signal) == _SIGNAL_KEYS))
        checks.append(("CONFINEMENT: signal carries no file paths/manifest",
                       all("path" not in str(signal.get(k, "")) for k in ("commitment",))
                       and "manifest" not in signal and len(manifest) == 3))

        v = CA.verify_signal(signal, root=a, expect_public_key=pub)
        checks.append(("verify (tree + pinned key) -> verified",
                       v["verified"] and v["seal_valid"] and v["commitment_matches"] and v["persona_pinned"]))

        # seal-only verify (no tree) is valid but does not assert the commitment match
        vs = CA.verify_signal(signal)
        checks.append(("seal-only verify: seal valid, commitment unchecked (None), still verified",
                       vs["seal_valid"] and vs["commitment_matches"] is None and vs["verified"]))

        # verify a TAMPERED tree (substituted/altered code) -> commitment mismatch, not verified
        _write(a, {"src/app.py": "print(3)  # tampered\n"})
        vt = CA.verify_signal(signal, root=a)
        checks.append(("a tampered tree -> commitment mismatch, NOT verified (seal still authentic)",
                       vt["seal_valid"] and vt["commitment_matches"] is False and not vt["verified"]))

        # tamper the SIGNAL body -> seal invalid
        forged = dict(signal); forged["statement_of_intent"] = "I, Starl3n, did NOT commit this."
        vf = CA.verify_signal(forged)
        checks.append(("a tampered signal body -> seal invalid", not vf["seal_valid"] and not vf["verified"]))

        # wrong persona pin -> not the known persona
        vp = CA.verify_signal(signal, expect_public_key="00" * 32)
        checks.append(("wrong pinned key -> persona not pinned, not verified",
                       vp["seal_valid"] and vp["persona_pinned"] is False and not vp["verified"]))

        # a distinct signing key yields a distinct public key (distinct persona identity)
        key2 = CA.generate_signing_key()
        checks.append(("a distinct signing key -> a distinct public key", CA.public_key_of(key2) != pub))

        # a different tree -> a different commitment
        _write(b, {"README.md": "hello\n"})
        cb, _ = CA.commit_tree(b)
        checks.append(("a different tree -> a different commitment", cb != c1))

        # --- the code-causal-history lineage (genesis + extension) ---
        lineage = []
        lineage, gnode, app1 = CA.append_to_lineage(lineage, signal)
        checks.append(("genesis: first append -> seq 0, no parents, appended, kind=code_anchor",
                       app1 and gnode["seq"] == 0 and gnode["causal_parents"] == []
                       and gnode["kind"] == "code_anchor"))
        checks.append(("genesis node embeds the signal + surfaces commitment + witness",
                       gnode["signal"] == signal and gnode["commitment"] == signal["commitment"]
                       and gnode["witness"] == signal["signature"]))
        checks.append(("genesis node verifies (witness = the seal)", CA.verify_node(gnode)))

        signal2, _ = CA.seal_tree(b, signing_key_hex=key, persona="Starl3n",
                                  handle="github.com/starl3n", statement_of_intent="second anchor.",
                                  sealed_at="2026-06-25T00:00:00Z")
        lineage, n2, app2 = CA.append_to_lineage(lineage, signal2)
        checks.append(("extend: second append -> seq 1, parent = genesis commitment",
                       app2 and n2["seq"] == 1 and n2["causal_parents"] == [signal["commitment"]]
                       and len(lineage) == 2))

        lineage3, again, app3 = CA.append_to_lineage(lineage, signal)
        checks.append(("idempotent: re-appending an existing commitment does not duplicate",
                       not app3 and len(lineage3) == 2 and again["commitment"] == signal["commitment"]))

        checks.append(("address derives deterministically from the commitment, distinct per commitment",
                       CA.address_of(signal["commitment"]) == gnode["address"]
                       and CA.address_of(signal["commitment"]) != CA.address_of(signal2["commitment"])))
    finally:
        shutil.rmtree(a, ignore_errors=True)
        shutil.rmtree(b, ignore_errors=True)

    failures = 0
    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
