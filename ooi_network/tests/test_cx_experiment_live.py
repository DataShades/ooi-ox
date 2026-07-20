#!/usr/bin/env python3
"""Tests for the CX experiment SoA endpoints (Alpha 13) -- the phase-lock registry, via TestClient.

Drives the full per-folder flow against the real SoA: a persona presents a PoW grounding to
/cx/phase-lock (the experiment mints a moment-grant), folds it into a moment-key locally, seals the
folder checksum, registers it at /cx/register (the experiment confirms the moment binding + records),
reads it back at /cx/registry, and proves the reveal-time verify. Also: idempotency + a forged grant.

Run from the project root:
    python ooi_network/tests/test_cx_experiment_live.py
"""

import os
import sys
import tempfile
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

os.environ.pop("OOI_BOUNDARY_TOKEN", None)          # the /cx/* endpoints are public (persona-presented PoW)
os.environ.pop("OOI_CKAN_URL", None)                # unconfigured CKAN -> stub publish (no live portal)
os.environ["OOI_VDF_MODE"] = "inline"
_TMP = tempfile.mkdtemp(prefix="ooi_cx_")
os.environ["OOI_STATE_DIR"] = os.path.join(_TMP, "state")
os.environ["OOI_CKAN_DUMMY_DIR"] = os.path.join(_TMP, "ckan_dummy")

from fastapi.testclient import TestClient            # noqa: E402
from soa import mock_server as ms                    # noqa: E402
from daemon import cx_phaselock as PL                 # noqa: E402
from daemon import federation as F                    # noqa: E402


def _run() -> int:
    checks = []
    persona_seed = "STARL3N_LOCAL_SEED"
    persona = PL.persona_id(persona_seed)
    area, version, commitment = "ooi_network/daemon", "alpha-13.0.0", "c" * 64

    with TestClient(ms.app) as c:
        # 0. the CX plugin is installed (catalog) + the SINGLETON is genesis'd on boot (Observatory)
        avail = c.get("/experiments/available").json()
        checks.append(("the 'cx' plugin is in the catalog (/experiments/available)",
                       any(m.get("slug") == "cx" for m in avail)))
        active = c.get("/experiments").json()
        cxinst = next((e for e in active if e.get("slug") == "cx"), None)
        checks.append(("the CX singleton is genesis'd + Observatory-visible (capture_route /cx)",
                       cxinst is not None and cxinst.get("capture_route") == "/cx"))

        # 1. PHASE-LOCK -- present a PoW grounding; the experiment mints a moment-grant
        grounding = F.present("MUL", [3, 4])
        r = c.post("/cx/phase-lock", json={"persona": persona, "area": area,
                                           "commitment": commitment, "grounding": grounding})
        pl = r.json() if r.status_code == 200 else {}
        checks.append(("phase-lock -> 200 + grant + moment + root",
                       r.status_code == 200 and pl.get("grant") and pl.get("moment") and pl.get("root")))
        grant, moment = pl.get("grant"), pl.get("moment")

        # a bad PoW grounding is rejected
        bad_pl = c.post("/cx/phase-lock", json={"persona": persona, "area": area,
                                                "commitment": commitment, "grounding": {"address": "nope"}})
        checks.append(("a bad PoW grounding -> 400", bad_pl.status_code == 400))

        # 2. FOLD (local) -> moment-key -> SEAL -> checksum
        mkey = PL.moment_key(grant, persona_seed)
        checksum = PL.seal_moment(mkey, commitment=commitment, area=area, version=version, persona=persona)

        # 3. REGISTER
        body = {"persona": persona, "area": area, "version": version, "commitment": commitment,
                "checksum": checksum, "grant": grant, "moment": moment}
        rr = c.post("/cx/register", json=body)
        checks.append(("register -> 200 + recorded act (seq 0) + mldata stub",
                       rr.status_code == 200 and rr.json().get("registered") and rr.json()["act"]["seq"] == 0
                       and (rr.json().get("mldata") or {}).get("ckan") == "stub"))

        # idempotent on (area, commitment)
        rr2 = c.post("/cx/register", json=body)
        checks.append(("re-register the same act -> idempotent (not recorded again)",
                       rr2.status_code == 200 and not rr2.json().get("registered") and rr2.json()["count"] == 1))

        # 4. READ the registry
        reg = c.get("/cx/registry", params={"persona": persona})
        checks.append(("registry read -> the persona's act",
                       reg.status_code == 200 and reg.json()["count"] == 1
                       and reg.json()["acts"][0]["checksum"] == checksum
                       and reg.json()["acts"][0]["moment"] == moment))

        # 5. REVEAL-time verify: anyone with (commitment + moment_key) reproduces the checksum
        checks.append(("reveal verify: revealed (commitment + moment_key) reproduce the registered checksum",
                       PL.verify_moment(checksum, mkey, commitment=commitment, area=area, version=version, persona=persona)))
        checks.append(("reveal verify: a tampered commitment fails",
                       not PL.verify_moment(checksum, mkey, commitment="d" * 64, area=area, version=version, persona=persona)))

        # 6. a forged grant cannot register
        forged = {**body, "area": "ooi_network/soa", "checksum": "x" * 64, "grant": "deadbeef" * 8}
        bad = c.post("/cx/register", json=forged)
        checks.append(("a forged grant -> 400 rejected (no valid phase-lock moment)", bad.status_code == 400))

        # 7. MONOTONIC ratchet -- a 2nd phase-lock yields a DISTINCT moment (no repeat after the 1st)
        pl2 = c.post("/cx/phase-lock", json={"persona": persona, "area": "ooi_network/soa",
                                             "commitment": "d" * 64, "grounding": F.present("MUL", [3, 4])}).json()
        checks.append(("a 2nd phase-lock advances the ratchet -> a distinct, monotonic moment",
                       pl2.get("moment") and pl2["moment"] != moment))
        mk2 = PL.moment_key(pl2["grant"], persona_seed)
        cs2 = PL.seal_moment(mk2, commitment="d" * 64, area="ooi_network/soa", version=version, persona=persona)
        rr3 = c.post("/cx/register", json={"persona": persona, "area": "ooi_network/soa", "version": version,
                                           "commitment": "d" * 64, "checksum": cs2,
                                           "grant": pl2["grant"], "moment": pl2["moment"]}).json()
        checks.append(("the 2nd act APPENDS (count 2 -- the registry is append-only)", rr3.get("count") == 2))

        # 8. DURABLE -- the registry + ratchet are PERSISTED (survive a restart; the fix Steven's run needed)
        from daemon import state_store as SS                  # noqa: E402
        cx = SS.load_cx()
        checks.append(("registry + ratchet are persisted across a restart",
                       len(cx.get("registry", {}).get(persona, [])) == 2 and cx.get("ratchet", 0) >= 2))

        # 9. rehydrate-from-mldata: unconfigured -> mirror unchanged (the honest fallback)
        rh = c.post("/admin/cx/rehydrate", json={"persona": persona})
        checks.append(("rehydrate (mldata unconfigured) -> mirror unchanged, no wipe",
                       rh.status_code == 200 and rh.json().get("rehydrated") is False))

        # 10. re-phase-lock an ALREADY-registered (area, commitment) -> idempotent no-op, NO ratchet advance
        before = SS.load_cx().get("ratchet", 0)
        idem = c.post("/cx/phase-lock", json={"persona": persona, "area": area, "commitment": commitment,
                                              "grounding": F.present("MUL", [3, 4])}).json()
        checks.append(("re-phase-lock an existing act -> already_registered (no new moment minted)",
                       idem.get("already_registered") is True and "grant" not in idem))
        checks.append(("an idempotent re-phase-lock does NOT advance the ratchet (no wasted moment, no key churn)",
                       SS.load_cx().get("ratchet", 0) == before))

        # 11. --relock SUPERSEDES the prior moment for the same (area, commitment) at a FRESH moment
        rl = c.post("/cx/phase-lock", json={"persona": persona, "area": area, "commitment": commitment,
                                            "grounding": F.present("MUL", [3, 4]), "relock": True}).json()
        checks.append(("--relock mints a fresh moment for the existing act", rl.get("moment") and rl["moment"] != moment))
        rlk = PL.moment_key(rl["grant"], persona_seed)
        rlc = PL.seal_moment(rlk, commitment=commitment, area=area, version=version, persona=persona)
        rlr = c.post("/cx/register", json={"persona": persona, "area": area, "version": version,
                                           "commitment": commitment, "checksum": rlc,
                                           "grant": rl["grant"], "moment": rl["moment"], "relock": True}).json()
        checks.append(("--relock register SUPERSEDES in place (count unchanged, moment updated)",
                       rlr.get("registered") and rlr.get("relocked") and rlr["count"] == 2
                       and rlr["act"]["moment"] == rl["moment"]))

        # 11b. the SHARED client helper (cx_client.lock_folder -- used by cx-lock AND release) locks a folder
        from daemon import cx_client                          # noqa: E402
        import tempfile as _tf
        _seed = "RELEASE_HELPER_SEED"
        _fold = Path(_tf.mkdtemp(prefix="ooi_cxc_")) / "area"
        _fold.mkdir(parents=True)
        (_fold / "x.py").write_text("print('release')\n", encoding="utf-8")
        lr = cx_client.lock_folder(c, persona_seed=_seed, folder=str(_fold),
                                   area="ooi_network/release_test", version=version)
        checks.append(("cx_client.lock_folder registers a folder (the shared cx-lock/release flow)",
                       lr.get("status") == "registered" and lr.get("moment") and lr.get("checksum")
                       and lr.get("moment_key") and lr.get("persona") == ms.cx_phaselock.persona_id(_seed)))
        lr2 = cx_client.lock_folder(c, persona_seed=_seed, folder=str(_fold),
                                    area="ooi_network/release_test", version=version)
        checks.append(("cx_client.lock_folder is idempotent on an unchanged folder (status 'already')",
                       lr2.get("status") == "already"))

        # 12. rehydrate VERIFIES the experiment-side registry seal (tamper-detection); legacy records flagged
        rp = "cxp-rehydrate-test"
        racts = [{"seq": 0, "persona": rp, "area": "ooi_network/x", "version": "v",
                  "commitment": "c" * 64, "checksum": "k" * 64, "moment": "m#cx1"}]
        good = ms.cx_phaselock.seal_registry(ms._cx_seed(), racts)
        _orig_fetch = ms.ckan_publish.fetch_cx_registry
        ms.ckan_publish.fetch_cx_registry = lambda persona, **kw: {"acts": racts, "registry_seal": good}
        rg = c.post("/admin/cx/rehydrate", json={"persona": rp}).json()
        checks.append(("rehydrate ACCEPTS a registry with a valid experiment seal (sealed=True)",
                       rg.get("rehydrated") is True and rg.get("count") == 1 and rg.get("sealed") is True))
        ms.ckan_publish.fetch_cx_registry = lambda persona, **kw: {"acts": racts, "registry_seal": "deadbeef" * 8}
        rb = c.post("/admin/cx/rehydrate", json={"persona": rp + "-2"}).json()
        checks.append(("rehydrate REJECTS a TAMPERED registry (seal mismatch -> not restored)",
                       rb.get("rehydrated") is False and "seal" in rb.get("reason", "").lower()))
        ms.ckan_publish.fetch_cx_registry = lambda persona, **kw: {"acts": racts}    # legacy: no seal
        rlg = c.post("/admin/cx/rehydrate", json={"persona": rp + "-legacy"}).json()
        checks.append(("rehydrate restores an UNSEALED legacy record but flags sealed=False",
                       rlg.get("rehydrated") is True and rlg.get("sealed") is False))
        ms.ckan_publish.fetch_cx_registry = _orig_fetch                            # restore

    failures = 0
    for name, ok in checks:
        print(f"{'PASS ' if ok else 'FAIL '} {name}")
        failures += 0 if ok else 1
    print(f"\n{len(checks) - failures}/{len(checks)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run())
