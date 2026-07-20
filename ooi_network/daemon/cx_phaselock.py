"""
CX phase-lock / moment-key engine (Alpha 13).
=============================================
Design: docs/cx-experiment-design.md. The OOI-native re-base of the code anchor: instead of a static
Ed25519 key, a persona **phase-locks** the running CX experiment to mint a **moment-key** bound to the
ratchet moment, and seals each signed folder under it. The **checksum** (the public signal) goes to mldata,
stamped at a verifiable causal time; a future reveal (the folder + the moment-key) must reproduce it.

Freeze-safe: HMAC mint + HMAC fold (the federation **seed-anchor** pattern); `crypto_core` / the VDF is
**never** touched. The CX experiment is the federation ROOT for a persona's phase-locks -- `present →
attest → confirm` one scale down, the attestation carrying a *moment* grant that becomes the key.

The three `[EXO]` steps mirror the seed-anchor, plus the public seal:

  1. MINT  (experiment side)  ``moment_grant(experiment_seed, persona, moment, area, commitment)``
  2. FOLD  (persona side)     ``moment_key(grant, persona_seed)``  -- needs BOTH; the seed never leaves
  3. SEAL  (persona side)     ``seal_moment(moment_key, ...)``     -- the public checksum -> mldata

``verify_moment`` re-derives the checksum from a revealed (folder commitment + moment-key) -- the proof
anyone can run; ``verify_grant`` (experiment side) confirms the grant was minted for that exact moment.
"""

import hashlib
import hmac
import json


def _hmac(key: str, msg: str) -> str:
    return hmac.new(key.encode("utf-8"), msg.encode("utf-8"), hashlib.sha256).hexdigest()


def persona_id(persona_seed: str) -> str:
    """A persona's public id -- a digest of its local seed.  The seed itself never crosses the wire (only
    this id + the fold commitment do), exactly as a node id works in the federation."""
    return "cxp-" + hashlib.sha256(("cx-persona|" + str(persona_seed)).encode("utf-8")).hexdigest()[:28]


def moment_grant(experiment_seed: str, *, persona: str, moment: str, area: str, commitment: str) -> str:
    """MINT (experiment side): the moment-grant for THIS persona, THIS ratchet moment, THIS folder. HMAC
    under the experiment's seed -- the experiment is the root that issues it. Bound to
    (persona, moment, area, commitment) so the resulting key is unique to a single phase-lock; stop
    issuing it (next moment) and the persona can no longer mint that key."""
    return _hmac(experiment_seed, f"cx-moment|{persona}|{moment}|{area}|{commitment}")


def moment_key(grant: str, persona_seed: str) -> str:
    """FOLD (persona side): fold the grant into the persona's MOMENT-KEY. HMAC under the persona's local
    seed -- so the key needs BOTH the experiment's grant AND the persona's secret ("2 locks 1"). The
    persona seed never leaves the device; only the grant crossed the wire."""
    return _hmac(persona_seed, "cx-fold|" + grant)


def seal_moment(moment_key_hex: str, *, commitment: str, area: str, version: str, persona: str) -> str:
    """SEAL (persona side): the public checksum -- the signal posted to mldata. A keyed seal of the folder
    ``commitment`` under the moment-key, bound to (persona, version, area). Reproducible ONLY with the
    moment-key, so a future reveal (folder -> commitment, plus the moment-key) must regenerate it exactly."""
    return _hmac(moment_key_hex, f"cx-seal|{persona}|{version}|{area}|{commitment}")


def verify_moment(checksum: str, moment_key_hex: str, *, commitment: str, area: str, version: str,
                  persona: str) -> bool:
    """VERIFY (anyone, at reveal): re-derive the checksum from the revealed folder ``commitment`` + the
    revealed ``moment_key`` + (persona, area, version) and constant-time compare to the mldata signal.
    True => the revealed code IS what was sealed under that moment-key."""
    return hmac.compare_digest(
        checksum, seal_moment(moment_key_hex, commitment=commitment, area=area, version=version,
                              persona=persona))


def verify_grant(experiment_seed: str, grant: str, *, persona: str, moment: str, area: str,
                 commitment: str) -> bool:
    """VERIFY (experiment side): confirm a grant is the one this experiment minted for
    (persona, moment, area, commitment) -- the verifiable-TIME binding (the moment is the ratchet
    position the experiment advanced to). Constant-time."""
    return hmac.compare_digest(
        grant, moment_grant(experiment_seed, persona=persona, moment=moment, area=area,
                            commitment=commitment))


def seal_registry(experiment_seed: str, acts: list) -> str:
    """SEAL (experiment side): an experiment-side seal over a persona's WHOLE published registry (Alpha 13)
    -- so a rehydrate from mldata can detect a TAMPERED record. HMAC under the experiment seed (the [EXO]
    secret) over the canonical, ORDERED acts; only the experiment can produce or verify it. Distinct from a
    per-act ``seal_moment`` (the persona's moment-key produces that): this binds the whole lineage."""
    canon = json.dumps(acts or [], sort_keys=True, separators=(",", ":"))
    return _hmac(experiment_seed, "cx-registry-seal|" + canon)


def verify_registry(experiment_seed: str, acts: list, seal: str) -> bool:
    """VERIFY (experiment side, at rehydrate): the published ``seal`` matches the experiment seal over
    ``acts``. False => the mldata registry was altered. Constant-time."""
    return hmac.compare_digest(seal_registry(experiment_seed, acts), str(seal or ""))
