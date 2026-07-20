#!/usr/bin/env python3
"""Tests for daemon/cx_phaselock -- the CX phase-lock / moment-key engine (Alpha 13).

Pure-local, freeze-safe (HMAC). Covers the three [EXO] steps (mint -> fold -> seal), the "2 locks 1" (the
key needs both the experiment grant AND the persona seed), the reveal-time verify, the verifiable-time
grant binding, per-folder distinctness, and tamper rejection.

Run from the project root:
    python ooi_network/tests/test_cx_phaselock.py
"""

import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon import cx_phaselock as PL                       # noqa: E402


def _run() -> int:
    checks = []
    exp_seed, persona_seed = "CX_EXPERIMENT_SEED", "STARL3N_LOCAL_SEED"
    persona = PL.persona_id(persona_seed)
    moment, area, commitment, version = "ratchet#4211", "ooi_network/daemon", "a" * 64, "alpha-13.0.0"

    # 1. MINT -- deterministic + bound to each input
    grant = PL.moment_grant(exp_seed, persona=persona, moment=moment, area=area, commitment=commitment)
    checks.append(("moment_grant is deterministic",
                   grant == PL.moment_grant(exp_seed, persona=persona, moment=moment, area=area, commitment=commitment)))
    grant_t = PL.moment_grant(exp_seed, persona=persona, moment="ratchet#4212", area=area, commitment=commitment)
    checks.append(("a different moment -> a different grant (time-bound)", grant_t != grant))
    checks.append(("a different area -> a different grant (per-folder)",
                   PL.moment_grant(exp_seed, persona=persona, moment=moment, area="ooi_network/soa", commitment=commitment) != grant))

    # 2. FOLD -- "2 locks 1": needs the experiment grant AND the persona seed
    mkey = PL.moment_key(grant, persona_seed)
    checks.append(("moment_key needs the persona seed (different seed -> different key)",
                   PL.moment_key(grant, "OTHER_SEED") != mkey))
    checks.append(("moment_key needs the right grant (different grant -> different key)",
                   PL.moment_key(grant_t, persona_seed) != mkey))

    # 3. SEAL + reveal-time VERIFY
    checksum = PL.seal_moment(mkey, commitment=commitment, area=area, version=version, persona=persona)
    checks.append(("verify_moment: revealed (commitment + moment_key) reproduce the checksum",
                   PL.verify_moment(checksum, mkey, commitment=commitment, area=area, version=version, persona=persona)))
    checks.append(("verify_moment: a tampered commitment fails",
                   not PL.verify_moment(checksum, mkey, commitment="b" * 64, area=area, version=version, persona=persona)))
    checks.append(("verify_moment: the wrong moment_key fails",
                   not PL.verify_moment(checksum, PL.moment_key(grant_t, persona_seed), commitment=commitment, area=area, version=version, persona=persona)))

    # 4. verifiable-TIME grant binding (experiment side)
    checks.append(("verify_grant: the experiment confirms the grant's moment binding",
                   PL.verify_grant(exp_seed, grant, persona=persona, moment=moment, area=area, commitment=commitment)))
    checks.append(("verify_grant: a forged moment is rejected",
                   not PL.verify_grant(exp_seed, grant, persona=persona, moment="ratchet#9999", area=area, commitment=commitment)))

    # 5. per-folder phase-locks -> distinct checksums (each its own verifiable time)
    cs = {}
    for a, m in [("ooi_network/daemon", "r#1"), ("ooi_network/soa", "r#2")]:
        g = PL.moment_grant(exp_seed, persona=persona, moment=m, area=a, commitment=commitment)
        cs[a] = PL.seal_moment(PL.moment_key(g, persona_seed), commitment=commitment, area=a, version=version, persona=persona)
    checks.append(("per-folder phase-locks yield distinct checksums", cs["ooi_network/daemon"] != cs["ooi_network/soa"]))

    failures = 0
    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
