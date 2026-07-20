"""
CX client-side phase-lock orchestration (Alpha 13).
===================================================
The persona/operator side of a phase-lock, factored out so the single-folder (`cx-lock`) and whole-tree
(`release`) flows share ONE implementation: commit a folder, present a PoW grounding to the running CX
experiment, fold the minted grant into a moment-key, seal the folder checksum, and register it.

Transport-agnostic: takes an httpx-style client (with `base_url` set), so a live CLI run passes a real
`httpx.Client` and a test drives it against the ASGI app (e.g. Starlette's TestClient) with no live server.

Freeze-safe: only the HMAC fold/seal (`cx_phaselock`) + a PoW present (`federation`); no `crypto_core`.
The caller is responsible for `OOI_VDF_MODE` (the PoW grounding needs it inline off the worker pool).
"""

from . import code_anchor as CA
from . import cx_phaselock as PL
from . import federate_client as FC
from . import federation as F


def lock_folder(client, *, persona_seed: str, folder, area: str, version: str,
                relock: bool = False) -> dict:
    """Phase-lock + register ONE folder via the running CX experiment (`client` has `base_url` set).

    Returns a result dict:
      * registered / relocked -> ``{"status", "persona", "area", "commitment", "moment", "checksum",
        "moment_key", "version", "mldata", "count", "seq"}``
      * already registered     -> ``{"status": "already", "persona", "area", "commitment", "moment", "act"}``
    Raises ``code_anchor.AnchorError`` on a bad folder, ``RuntimeError`` on an HTTP error.
    """
    persona = PL.persona_id(persona_seed)
    commitment, _ = CA.commit_tree(folder)
    grounding = F.present("MUL", FC.operands_for(persona_seed))      # a PoW first-arrival
    r = client.post("/cx/phase-lock",
                    json={"persona": persona, "area": area, "commitment": commitment,
                          "grounding": grounding, "relock": relock}, timeout=30.0)
    if r.status_code != 200:
        raise RuntimeError(f"phase-lock -> HTTP {r.status_code}: {r.text[:200]}")
    pl = r.json()
    if pl.get("already_registered"):                                # idempotent: unchanged folder
        ex = pl.get("act", {})
        return {"status": "already", "persona": persona, "area": area,
                "commitment": commitment, "moment": ex.get("moment"), "act": ex}

    grant, moment = pl["grant"], pl["moment"]
    mkey = PL.moment_key(grant, persona_seed)                        # FOLD -- the moment-key (stays local)
    checksum = PL.seal_moment(mkey, commitment=commitment, area=area, version=version, persona=persona)
    r = client.post("/cx/register",
                    json={"persona": persona, "area": area, "version": version, "commitment": commitment,
                          "checksum": checksum, "grant": grant, "moment": moment, "relock": relock},
                    timeout=30.0)
    if r.status_code != 200:
        raise RuntimeError(f"register -> HTTP {r.status_code}: {r.text[:200]}")
    rr = r.json()
    if not rr.get("registered"):                                    # backstop idempotent no-op
        ex = rr.get("act", {})
        return {"status": "already", "persona": persona, "area": area,
                "commitment": commitment, "moment": ex.get("moment"), "act": ex}
    return {"status": "relocked" if rr.get("relocked") else "registered", "persona": persona, "area": area,
            "commitment": commitment, "moment": moment, "checksum": checksum, "moment_key": mkey,
            "version": version, "mldata": rr.get("mldata"), "count": rr.get("count"),
            "seq": rr.get("act", {}).get("seq")}
