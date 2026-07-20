"""
ooi-code-anchor -- the Alpha 13 CX code-accountability anchor (engine).
=======================================================================
Design: docs/cx-code-history-design.md.

``seal_tree(tree)`` -> the **signal**: a deterministic commitment over the release tree, sealed
(Ed25519) to a persona's **statement of intent** + the **licence it opts into**, recorded as the genesis
of the code-causal-history.  Publish **only** the signal to ``mldata`` (the durable CKAN record -- see
``ckan_publish.publish_code_anchor``); the code stays **confined**.  ``verify_signal(signal, root=tree)``
re-derives the commitment and checks the seal -- the recipient-side proof.

The persona <-> handle is a **projection the signal records, not a binding to engineer** (design 1b):
the seal carries the statement of intent; *fidelity resolves over the trajectory*.  The seal is an
**Ed25519 signature** so the public accountability signal is verifiable by anyone with the persona's
public key -- no private key, no ``dev`` server, no ``[ENDO]`` interior required.

Freeze-safe: a ``hashlib`` digest ([EXO]) + a standard signature (``cryptography``, already a
``crypto_core`` dependency).  ``crypto_core`` / the ``[ENDO]`` physics are untouched.  Pure-local +
deterministic (no network, no VDF) -- so it is trivially testable and the anchor never depends on the
thing that is allowed to break (the permanent-externality principle: anchor on the record, not the
compute).
"""

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import (
    Encoding, NoEncryption, PrivateFormat, PublicFormat,
)

# The deterministic-commitment recipe id.  It is folded INTO the commitment, so any change to the recipe
# (ordering / exclusions / hash) yields a *different* commitment -- no silent drift.  Bump to -v2 if the
# recipe ever changes.
RECIPE = "ooi-code-anchor-commit-v1"
GEOMETRY_SLOT = 13                      # the CX origin slot (design 6) -- a note, not load-bearing
DEFAULT_LICENCE = "OOI-RESTRICTED-ALPHA13"   # the RACI-shaped wholly-restricted licence (cx 4)

# Never part of a codebase's identity: VCS, build artefacts, caches, virtualenvs, editor/OS cruft,
# local OOI runtime/state, and secrets.  context_files/ is gitignored and never committed; identity.json
# is the actor's PRIVATE signing key.  (Excluded paths are documented in the design's open-question note.)
_EXCLUDE_DIRS = frozenset({
    ".git", ".hg", ".svn", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".tox",
    ".venv", "venv", "env", "node_modules", ".idea", ".vscode", "dist", "build",
    "ckan_dummy", "captures", "context_files",
})
_EXCLUDE_SUFFIXES = frozenset({".pyc", ".pyo", ".pyd"})
_EXCLUDE_NAMES = frozenset({".DS_Store", "Thumbs.db", "identity.json", ".coverage"})


class AnchorError(Exception):
    """A commit / seal / verify failure surfaced with an operator-friendly message."""


# ---------------------------------------------------------------------------
# 1. The deterministic commitment (the foundation -- seal and verify rest on it)
# ---------------------------------------------------------------------------

def _iter_files(root: Path):
    """Walk ``root`` skipping excluded dirs/files; yield absolute file paths.  os.walk does not follow
    symlinks -- the commitment is over real file content only.  Order is irrelevant (the manifest is
    sorted before folding), so the commitment is identical on any platform."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _EXCLUDE_DIRS and not d.endswith(".egg-info")]
        for fn in filenames:
            if fn in _EXCLUDE_NAMES or Path(fn).suffix.lower() in _EXCLUDE_SUFFIXES:
                continue
            yield Path(dirpath) / fn


def _content_digest(data: bytes) -> Tuple[str, int]:
    """Hash one file's content for the commitment.  TEXT files are line-ending-normalized (CRLF/CR -> LF)
    so a checkout that converts line endings (git autocrlf, cross-platform) still re-derives the SAME
    commitment; BINARY files (a NUL byte in the first 8 KiB) are hashed raw.  The commitment represents
    the *code*, not an accident of line-ending conversion -- part of the v1 recipe + the single biggest
    brittleness this closes."""
    if b"\x00" not in data[:8192]:                       # text -> normalize newlines
        data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(data).hexdigest(), len(data)


def commit_tree(root) -> Tuple[str, List[dict]]:
    """The deterministic commitment over a release tree.

    Recipe (``RECIPE``): for every included file take its relpath as **POSIX** + a content digest (text
    line-ending-normalized, binary raw -- see ``_content_digest``), **sort bytewise by relpath**, and fold
    ``recipe`` then each ``relpath \\0 filehash \\n`` into one ``sha256``.  Returns ``(commitment_hex,
    manifest)`` where ``manifest = [{path,size,sha256}]`` is **LOCAL / confined** -- only ``commitment_hex``
    is ever published (the manifest would leak the file structure).  Same *code* -> same commitment, across
    OSes and line-ending conversions.
    """
    root = Path(root).resolve()
    if not root.is_dir():
        raise AnchorError(f"not a directory: {root}")
    manifest = []
    for f in _iter_files(root):
        digest, size = _content_digest(f.read_bytes())
        manifest.append({"path": f.relative_to(root).as_posix(), "size": size, "sha256": digest})
    manifest.sort(key=lambda r: r["path"])
    h = hashlib.sha256()
    h.update((RECIPE + "\n").encode("utf-8"))
    for r in manifest:
        h.update(r["path"].encode("utf-8"))
        h.update(b"\0")
        h.update(r["sha256"].encode("ascii"))
        h.update(b"\n")
    return h.hexdigest(), manifest


# ---------------------------------------------------------------------------
# 2. Keys -- the persona's Ed25519 signing identity (private stays local)
# ---------------------------------------------------------------------------

def generate_signing_key() -> str:
    """A fresh Ed25519 private key as hex (32 bytes).  Stored ONLY in the actor's local identity file."""
    sk = Ed25519PrivateKey.generate()
    return sk.private_bytes(Encoding.Raw, PrivateFormat.Raw, NoEncryption()).hex()


def public_key_of(signing_key_hex: str) -> str:
    """The public key (hex) for a signing key -- this is what is published / pinned (the persona's
    verifiable identity).  The private key never leaves the device."""
    sk = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(signing_key_hex))
    return sk.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()


# ---------------------------------------------------------------------------
# 3. The seal -- bind the commitment to the persona's projection (Ed25519)
# ---------------------------------------------------------------------------

def _canonical(payload: dict) -> bytes:
    """Deterministic JSON bytes for sign/verify (sorted keys, no whitespace)."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_payload(commitment: str, *, persona: str, handle: str, statement_of_intent: str,
                  licence: str, public_key: str, geometry_slot: int = GEOMETRY_SLOT,
                  sealed_at: Optional[str] = None, area: Optional[str] = None,
                  version: Optional[str] = None) -> dict:
    """The signed body: the codebase ``commitment`` + the persona **projection** (``persona`` + ``handle``
    + ``statement_of_intent``) + the **confinement opted into** (``licence``) + the ``public_key``.  This
    is the 0+1 in one node (design 2): the confined code is the 0, this signed note is the 1.  ``area`` +
    ``version`` (when given, for a per-folder release signal) make the signal self-describing -- they are
    added only when provided, so a single-codebase signal is unchanged."""
    payload = {
        "recipe": RECIPE,
        "commitment": commitment,
        "persona": persona,
        "handle": handle,
        "statement_of_intent": statement_of_intent,
        "licence": licence,
        "geometry_slot": geometry_slot,
        "sealed_at": sealed_at or _now_iso(),
        "public_key": public_key,
    }
    if area is not None:
        payload["area"] = area
    if version is not None:
        payload["version"] = version
    return payload


def seal(commitment: str, *, signing_key_hex: str, persona: str, handle: str,
         statement_of_intent: str, licence: str = DEFAULT_LICENCE,
         geometry_slot: int = GEOMETRY_SLOT, sealed_at: Optional[str] = None,
         area: Optional[str] = None, version: Optional[str] = None) -> dict:
    """Sign the projection over ``commitment`` -> the **signal** (the public accountability artifact):
    the payload plus an Ed25519 ``signature``.  Publish this; keep the code confined."""
    sk = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(signing_key_hex))
    public_key = sk.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
    payload = build_payload(commitment, persona=persona, handle=handle,
                            statement_of_intent=statement_of_intent, licence=licence,
                            public_key=public_key, geometry_slot=geometry_slot, sealed_at=sealed_at,
                            area=area, version=version)
    signature = sk.sign(_canonical(payload)).hex()
    return {**payload, "signature": signature}


def seal_tree(root, *, signing_key_hex: str, persona: str, handle: str, statement_of_intent: str,
              licence: str = DEFAULT_LICENCE, sealed_at: Optional[str] = None) -> Tuple[dict, List[dict]]:
    """Commit a tree and seal it in one step.  Returns ``(signal, manifest)`` -- publish the signal,
    keep the manifest local (it is the confined detail behind the commitment)."""
    commitment, manifest = commit_tree(root)
    signal = seal(commitment, signing_key_hex=signing_key_hex, persona=persona, handle=handle,
                  statement_of_intent=statement_of_intent, licence=licence, sealed_at=sealed_at)
    return signal, manifest


# ---------------------------------------------------------------------------
# 4. Verify -- the recipient-side proof (re-derive the commitment + check the seal)
# ---------------------------------------------------------------------------

def verify_signal(signal: dict, *, root=None, expect_public_key: Optional[str] = None) -> dict:
    """Verify a signal.

    * **seal_valid** -- the Ed25519 signature over the payload checks against ``signal['public_key']``.
    * **commitment_matches** -- (only if ``root`` given) the local tree re-derives ``signal['commitment']``.
    * **persona_pinned** -- (only if ``expect_public_key`` given) the signal's key IS the known persona's
      key.  Pinning is what ties the signal to the *known* Starl3n; without it the key is self-asserted
      (a projection -- design 1b).

    ``verified`` is true when every check that was *requested* passed.  For the real recipient proof,
    pass ``root`` (you hold the code) and, ideally, ``expect_public_key`` (you know the persona).
    """
    out = {
        "persona": signal.get("persona"), "handle": signal.get("handle"),
        "public_key": signal.get("public_key"), "commitment": signal.get("commitment"),
        "licence": signal.get("licence"), "sealed_at": signal.get("sealed_at"),
        "seal_valid": False, "commitment_matches": None, "persona_pinned": None,
    }
    payload = {k: v for k, v in signal.items() if k != "signature"}
    try:
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(signal.get("public_key") or ""))
        pub.verify(bytes.fromhex(signal.get("signature") or ""), _canonical(payload))
        out["seal_valid"] = True
    except (InvalidSignature, ValueError):
        out["seal_valid"] = False

    if expect_public_key is not None:
        out["persona_pinned"] = (signal.get("public_key") == expect_public_key)

    if root is not None:
        local, _ = commit_tree(root)
        out["local_commitment"] = local
        out["commitment_matches"] = (local == signal.get("commitment"))

    out["verified"] = bool(out["seal_valid"]
                           and out["commitment_matches"] is not False
                           and out["persona_pinned"] is not False)
    return out


# ---------------------------------------------------------------------------
# 5. The code-causal-history (the lineage -- genesis + extension)
# ---------------------------------------------------------------------------
# A signal becomes a NODE in the code-causal-history.  The genesis node (seq 0) has no parents; each
# later seal (a subsequent commit / a fork) extends the lineage, its causal_parents pointing at the prior
# anchor's commitment.  The node's WITNESS is the Ed25519 seal itself -- FDV-verifiable via the public
# key -- so this lineage needs NO VDF / PoW: the seal IS the proof of work (design 1b, cx 2).  The
# durable home of the lineage is mldata (the externality); a SoA's copy is a working mirror that can be
# rebuilt from the record.

def address_of(commitment: str) -> str:
    """A node's address in the code-causal-history -- deterministically derived from the commitment (the
    unforgeable id), so the address is itself re-derivable from the signal."""
    return "cx-" + hashlib.sha256(("cx-address|" + commitment).encode("utf-8")).hexdigest()[:24]


def make_node(signal: dict, *, seq: int, parents: Optional[List[str]] = None) -> dict:
    """A code-causal-history node: the lineage fields (seq / address / causal_parents / witness /
    fdv_status) plus the full embedded ``signal`` (kept intact so the node stays independently
    verifiable).  ``commitment`` is surfaced at top level as the node's queryable id."""
    commitment = signal.get("commitment") or ""
    return {
        "seq": seq, "kind": "code_anchor",
        "address": address_of(commitment), "commitment": commitment,
        "causal_parents": list(parents or []),
        "witness": signal.get("signature"), "fdv_status": "verifiable",
        "signal": signal,
    }


def append_to_lineage(lineage: List[dict], signal: dict) -> Tuple[List[dict], dict, bool]:
    """Append ``signal`` to a code-causal-history ``lineage``.  Genesis when the lineage is empty; else
    the new node chains to the head (``causal_parents = [head commitment]``).  **Idempotent**: if this
    commitment is already present, returns the existing node and does not append.  Returns
    ``(new_lineage, node, appended)`` -- ``new_lineage`` is a NEW list (the input is not mutated)."""
    commitment = signal.get("commitment") or ""
    for n in lineage:
        if n.get("commitment") == commitment:
            return lineage, n, False
    seq = len(lineage)
    parents = [lineage[-1]["commitment"]] if lineage else []
    node = make_node(signal, seq=seq, parents=parents)
    return lineage + [node], node, True


def verify_node(node: dict) -> bool:
    """A node is authentic iff its embedded signal's seal verifies (the witness is the seal)."""
    return bool(verify_signal(node.get("signal") or {})["seal_valid"])


def verify_lineage(nodes: List[dict]) -> Tuple[bool, List[str]]:
    """Verify a whole code-causal-history **before trusting it** -- the rehydrate guard.  mldata (or any
    external store) is an *externality, not a trusted oracle*: a lineage read back from it is accepted only
    if EVERY node's Ed25519 seal verifies, the seqs run 0..n-1 in order, each node's surfaced commitment
    matches its embedded signal, and the chain is intact (genesis has no parents; each later node's
    ``causal_parents`` is exactly the prior node's commitment).  Returns ``(ok, problems)`` -- a list of
    human-readable problems, empty when ok."""
    problems: List[str] = []
    prev = None
    for i, node in enumerate(nodes):
        sig = node.get("signal") or {}
        if node.get("seq") != i:
            problems.append(f"node {i}: seq is {node.get('seq')} (out of order)")
        if not verify_signal(sig)["seal_valid"]:
            problems.append(f"node {i}: seal did not verify")
        if sig.get("commitment") != node.get("commitment"):
            problems.append(f"node {i}: surfaced commitment != embedded signal commitment")
        expected = [] if i == 0 else [prev]
        if list(node.get("causal_parents") or []) != expected:
            problems.append(f"node {i}: causal_parents {node.get('causal_parents')} != {expected}")
        prev = node.get("commitment")
    return (not problems, problems)


# ---------------------------------------------------------------------------
# 6. Release orchestration -- per-folder (public-readable vs signed-only)
# ---------------------------------------------------------------------------
# A persona's release (-> their public ooi-ox repo) is NOT all-or-nothing: each area is published in clear
# OR sealed per-folder (source confined). Spec: ooi_network/release.toml (base designation) +
# release_<persona>.toml (the public persona). See deploy/code-anchor-release-staging.md.

def area_slug(area: str) -> str:
    """A filesystem-safe slug for a signed area's signal file: path -> '__'-joined."""
    return area.strip("/").replace("/", "__")


def resolve_release(spec: dict, export_dir) -> dict:
    """Classify a clean export per the merged spec into public files / public trees / signed areas, and
    report any UNCLASSIFIED top-level dir (so a new, undesignated folder is never silently dropped -- the
    area-level stray guard). Returns {public_files, public_trees, signed_areas, unclassified}."""
    export_dir = Path(export_dir)
    pub = spec.get("publish", {}) or {}
    files_at = pub.get("public_files_at", []) or []
    trees = pub.get("public_tree", []) or []
    signed = pub.get("signed", []) or []

    public_files = []
    for d in files_at:
        base = export_dir if d == "." else export_dir / d
        if base.is_dir():
            public_files += [f.relative_to(export_dir).as_posix() for f in base.iterdir() if f.is_file()]
    public_trees = [d for d in trees if (export_dir / d).is_dir()]
    signed_areas = [d for d in signed if (export_dir / d).is_dir()]

    excluded = set(spec.get("exclude", {}).get("dirs", []) or [])   # tracked-but-runtime areas to drop
    unclassified, tree_set, signed_set = [], set(trees), set(signed)
    for entry in (p for p in export_dir.iterdir() if p.is_dir()):
        if entry.name in tree_set or entry.name == "ooi_network" or entry.name in excluded:
            continue
        unclassified.append(entry.name + "/")
    onet = export_dir / "ooi_network"
    if onet.is_dir():
        for entry in (p for p in onet.iterdir() if p.is_dir()):
            rel = "ooi_network/" + entry.name
            # a subdir may be designated signed OR public_tree (the Alpha-12 clear cut) OR excluded
            if rel not in signed_set and rel not in excluded and rel not in tree_set:
                unclassified.append(rel + "/")
    return {"public_files": sorted(public_files), "public_trees": sorted(public_trees),
            "signed_areas": sorted(signed_areas), "unclassified": sorted(unclassified)}


def seal_areas(export_dir, signed_areas: List[str], *, signing_key_hex: str, persona: str, handle: str,
               statement_of_intent: str, version: str, licence: str = DEFAULT_LICENCE,
               sealed_at: Optional[str] = None) -> List[Tuple[str, dict]]:
    """Seal each signed area (a subtree) -> [(area, signal)]. ONE signal per folder; the source stays
    confined. Each signal records its ``area`` + ``version`` so it is self-describing."""
    export_dir = Path(export_dir)
    sealed_at = sealed_at or _now_iso()
    out = []
    for area in signed_areas:
        commitment, _ = commit_tree(export_dir / area)
        sig = seal(commitment, signing_key_hex=signing_key_hex, persona=persona, handle=handle,
                   statement_of_intent=statement_of_intent, licence=licence, sealed_at=sealed_at,
                   area=area, version=version)
        out.append((area, sig))
    return out


def release_manifest(*, persona: str, handle: str, version: str, public_key: str,
                     statement_of_intent: str, licence: str, public_files: List[str],
                     public_trees: List[str], signed_signals: List[Tuple[str, dict]],
                     sealed_at: Optional[str] = None) -> dict:
    """The resolved release manifest (the staging's ``release_<persona>.manifest.json``): the release
    identity + what was published in clear + the signed areas with their commitments + signal refs."""
    return {
        "release": {
            "identity": f"{persona}@{version}", "persona": persona, "handle": handle,
            "version": version, "public_key": public_key, "licence": licence,
            "statement_of_intent": statement_of_intent, "sealed_at": sealed_at or _now_iso(),
        },
        "public": {"files": sorted(public_files), "trees": sorted(public_trees)},
        "signed": [{"area": area, "commitment": sig["commitment"],
                    "signal": f"signals/{area_slug(area)}.signal.json"}
                   for area, sig in signed_signals],
    }


# ---------------------------------------------------------------------------
# 7. The public cut (Alpha 12) -- stage the CLEAR release + the firewall scan
# ---------------------------------------------------------------------------
# The 2026-07-17 posture revision (docs/alpha-12-13-public-edition-design.md sections 4-5, held on
# the private origin): the code goes CLEAR to the persona's public repo; the restricted corpus
# (ooi_network/docs) + the ops runbooks (ooi_network/deploy) stay on the private origin.  The
# staged tree is REFUSED (probe PUB-P1 THE CLEAN CUT) if any restricted/identity byte survives the
# cut.  The needles are assembled at runtime so this file -- which itself ships in the clear
# tree -- never carries the forbidden byte sequences.

PUBLIC_FIREWALL_NAMES = frozenset({"identity.json"})    # the actor's PRIVATE signing identity


def public_firewall_strings() -> List[Tuple[str, bytes]]:
    """The refusal needles: the restricted-classification marker (both byte forms) + the operator
    email (the @-forms ONLY -- the persona's PUBLIC ``medium.com/@...`` construct URLs in the
    recognized genesis record and the company's public website URL are intentional attribution /
    the rights-holder pointer, and must NOT trip) + the private-remote account handle."""
    return [
        ("the restricted-classification marker", ("Classification: " + "Restricted").encode()),
        ("the restricted-classification marker", ("Link Digital" + " IP").encode()),
        ("the operator email", ("steven" + ".decosta@").encode()),
        ("a corporate-domain email", ("@linkdigital" + ".com.au").encode()),
        ("the private-remote account handle", ("stevendecosta" + "jira").encode()),
    ]


def stage_public_cut(export_dir, spec: dict, out_tree) -> dict:
    """Copy the public set (per ``resolve_release``) from a clean export into ``out_tree`` -- the
    push-ready working tree of the public edition.  Returns the resolved plan.  Nothing outside
    the plan is ever copied: the excluded dirs (the corpus) are absent by construction AND
    re-checked by ``public_firewall_scan``."""
    import shutil
    export_dir, out_tree = Path(export_dir), Path(out_tree)
    plan = resolve_release(spec, export_dir)
    out_tree.mkdir(parents=True, exist_ok=True)
    for rel in plan["public_files"]:
        (out_tree / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(export_dir / rel, out_tree / rel)
    for d in plan["public_trees"]:
        shutil.copytree(export_dir / d, out_tree / d)
    return plan


def public_firewall_scan(tree, excluded_dirs) -> List[str]:
    """PUB-P1 THE CLEAN CUT: scan a staged public tree; return the problems (empty = clean).
    Flags: an excluded path present; a forbidden filename (the private signing identity); any
    needle from ``public_firewall_strings`` in any staged file's bytes.  The caller REFUSES to
    release on a non-empty result."""
    tree = Path(tree)
    problems: List[str] = []
    for d in sorted(set(excluded_dirs or [])):
        if (tree / d).exists():
            problems.append(f"excluded path present in the staged tree: {d}/")
    needles = public_firewall_strings()
    for f in sorted(tree.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(tree).as_posix()
        if f.name in PUBLIC_FIREWALL_NAMES:
            problems.append(f"forbidden file staged: {rel}")
            continue
        data = f.read_bytes()
        for label, needle in needles:
            if needle in data:
                problems.append(f"{label} found in: {rel}")
                break
    return problems
