#!/usr/bin/env python3
"""Tests for CX byte confinement (Alpha 13) -- daemon/cx_confine.

`confine()` encrypts a folder's committed bytes under a moment-key; `reveal()` decrypts with
the key, extracts, and re-derives the commitment.  Verifies: a clean round-trip restores the
exact bytes + matches the commitment; a wrong key fails; a tampered bundle fails; a swapped
context header fails (the AAD binds it); a changed folder confines to a different commitment.

    python ooi_network/tests/test_cx_confine.py
"""

import json
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import cx_confine as CC      # noqa: E402
from daemon import code_anchor as CA     # noqa: E402


def _mkfolder(base, files):
    root = Path(base) / "src"
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
    return root


def _run() -> int:
    checks = []
    MK = "a1b2c3d4" * 8                                 # a stand-in moment-key (hex)
    meta = {"persona": "cxp-test", "area": "ooi_network/x", "version": "alpha-13.0.0", "moment": "abc#cx1"}
    with tempfile.TemporaryDirectory() as tmp:
        src = _mkfolder(tmp, {"a.py": "print('hi')\n", "sub/b.txt": "data\n", "bin.dat": b"\x00\x01\x02"})
        commitment, _ = CA.commit_tree(src)

        bundle = CC.confine(src, MK, meta=meta)
        checks.append(("confine -> a non-empty .ooicx bundle", isinstance(bundle, bytes) and len(bundle) > 64))
        hdr = json.loads(bundle.split(b"\n", 1)[0])
        checks.append(("the header binds commitment + context; the body is ciphertext (no plaintext leak)",
                       hdr.get("commitment") == commitment and hdr.get("persona") == "cxp-test"
                       and b"print('hi')" not in bundle))

        # clean round-trip: reveal with the right key -> commitment matches + bytes restored
        d1 = Path(tmp) / "out1"
        ok, c = CC.reveal(bundle, MK, d1)
        restored = ((d1 / "a.py").read_bytes() == b"print('hi')\n"
                    and (d1 / "bin.dat").read_bytes() == b"\x00\x01\x02")
        checks.append(("reveal with the right key -> VERIFIED (commitment matches)", ok and c == commitment))
        checks.append(("reveal restores the exact bytes (text + binary)", restored))

        # wrong key -> fails (AEAD tag)
        ok2, _ = CC.reveal(bundle, "ff" * 32, Path(tmp) / "out2")
        checks.append(("a WRONG moment-key -> reveal fails (no plaintext)", ok2 is False))

        # tampered ciphertext -> fails
        tampered = bytearray(bundle)
        tampered[-1] ^= 0x01
        ok3, _ = CC.reveal(bytes(tampered), MK, Path(tmp) / "out3")
        checks.append(("a TAMPERED bundle -> reveal fails (AEAD)", ok3 is False))

        # swapped context in the header (the AAD binds it) -> fails
        h2 = dict(hdr)
        h2["area"] = "ooi_network/evil"
        swapped = (json.dumps(h2, sort_keys=True) + "\n").encode("utf-8") + bundle.split(b"\n", 1)[1]
        ok4, _ = CC.reveal(swapped, MK, Path(tmp) / "out4")
        checks.append(("a SWAPPED-context header -> reveal fails (the AAD binds it)", ok4 is False))

        # a changed folder confines to a different commitment
        (src / "a.py").write_bytes(b"print('changed')\n")
        new_c, _ = CA.commit_tree(src)
        ok5, c5 = CC.reveal(CC.confine(src, MK, meta=meta), MK, Path(tmp) / "out5")
        checks.append(("a changed folder confines to a DIFFERENT commitment", ok5 and c5 == new_c and new_c != commitment))

    failures = sum(1 for _, ok in checks if not ok)
    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
