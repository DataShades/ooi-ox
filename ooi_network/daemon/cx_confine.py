"""
CX Byte Confinement (Alpha 13) -- [EXO]
=======================================
Confine the BYTES of a signed folder under a persona's moment-key, so a "signed-only"
subtree is actually CONFIDENTIAL, not merely checksummed.  This is the [EXO] confinement
layer (god-level, standard AEAD -- ChaCha20Poly1305) that complements the [ENDO]-free
moment-key seal: the public checksum proves WHAT was sealed (the accountability signal);
this confines the bytes so only the moment-key holder can reveal them.

Freeze-safe: standard AEAD over a key DERIVED from the moment-key (domain-separated
SHA-256).  Never touches crypto_core / the causal interior -- the moment-key itself is
still minted/folded by the seed-anchor path; this only *uses* it to gate confidentiality.

Bundle format (a `.ooicx` file):
    <one canonical-JSON header line>\n<AEAD ciphertext>
The header = {magic, commitment, <bound context: persona/area/version/moment>, nonce}.
The header MINUS the nonce is the AEAD associated data, so any tamper -- including a
swapped commitment or context -- fails the tag.  The ciphertext is a deterministic,
reproducible tar of the folder's *committed* files (the same file set + inclusion rules as
`code_anchor.commit_tree`), so the revealed tree re-derives the bound commitment.
"""

import hashlib
import io
import json
import os
import tarfile
from pathlib import Path
from typing import Dict, Tuple

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

from . import code_anchor as CA

MAGIC = "ooicx-confine-v1"


def _enc_key(moment_key_hex: str) -> bytes:
    """The 32-byte AEAD key, derived from the moment-key (domain-separated -- not the seal key raw)."""
    return hashlib.sha256(("cx-confine|" + moment_key_hex).encode("utf-8")).digest()


def _canon(d: Dict) -> bytes:
    return json.dumps(d, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _archive(root: Path) -> bytes:
    """A deterministic, reproducible tar of the committed file set (same inclusion rules as
    `commit_tree`), sorted by POSIX relpath, metadata normalized (mtime/mode/uid zeroed)."""
    files = sorted(CA._iter_files(root), key=lambda f: f.relative_to(root).as_posix())
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for f in files:
            data = f.read_bytes()
            ti = tarfile.TarInfo(name=f.relative_to(root).as_posix())
            ti.size, ti.mtime, ti.mode = len(data), 0, 0o644
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = ""
            tar.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def _safe_extract(blob: bytes, dest: Path) -> None:
    """Extract a trusted (AEAD-authenticated) tar into `dest`, defensively rejecting any entry
    with an absolute path or a parent-dir escape."""
    dest = dest.resolve()
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r") as tar:
        for m in tar.getmembers():
            if not m.isfile():
                continue
            target = (dest / m.name).resolve()
            if target != dest and dest not in target.parents:
                raise ValueError(f"unsafe path in bundle: {m.name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            src = tar.extractfile(m)
            if src is not None:
                target.write_bytes(src.read())


def confine(folder, moment_key_hex: str, *, meta: Dict = None) -> bytes:
    """Encrypt `folder`'s committed bytes under the moment-key -> a `.ooicx` bundle (bytes).

    Binds the commitment + `meta` (persona/area/version/moment) into the AAD, so `reveal`
    verifies both the KEY and the claimed CONTEXT.  Raises `code_anchor.AnchorError` if the
    folder is invalid.
    """
    root = Path(folder).resolve()
    commitment, _ = CA.commit_tree(root)
    header = {"magic": MAGIC, "commitment": commitment, **(meta or {})}
    nonce = os.urandom(12)
    ct = ChaCha20Poly1305(_enc_key(moment_key_hex)).encrypt(nonce, _archive(root), _canon(header))
    return (json.dumps({**header, "nonce": nonce.hex()}, sort_keys=True) + "\n").encode("utf-8") + ct


def _split(blob: bytes) -> Tuple[Dict, bytes]:
    nl = blob.index(b"\n")
    return json.loads(blob[:nl].decode("utf-8")), blob[nl + 1:]


def reveal(blob: bytes, moment_key_hex: str, dest) -> Tuple[bool, str]:
    """Decrypt a `.ooicx` bundle under the moment-key, extract into `dest`, and re-derive the
    commitment.

    Returns `(ok, commitment)`.  `ok` is False on a wrong key / tampered bundle (the AEAD tag
    fails) or a commitment mismatch after extraction.  `dest` should be EMPTY (a pre-existing
    file there would change the recomputed commitment).
    """
    try:
        hdr, ct = _split(blob)
    except (ValueError, json.JSONDecodeError):
        return False, ""
    if hdr.get("magic") != MAGIC or "nonce" not in hdr or "commitment" not in hdr:
        return False, ""
    aad = _canon({k: v for k, v in hdr.items() if k != "nonce"})
    try:
        plain = ChaCha20Poly1305(_enc_key(moment_key_hex)).decrypt(bytes.fromhex(hdr["nonce"]), ct, aad)
    except (InvalidTag, ValueError):
        return False, hdr.get("commitment", "")
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    _safe_extract(plain, dest)
    recomputed, _ = CA.commit_tree(dest)
    return recomputed == hdr["commitment"], hdr["commitment"]
