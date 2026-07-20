"""
OOI conformance vectors — the golden input→output spec the OaOooa client port must reproduce.

The OaOooa app localises the VDF grounding + the witness/seal functions on-device (design:
`ooi_oaooa/DESIGN.md` §5).  For a local act to be witness-verifiable and P2P-shareable, the client's
on-device port must match the **frozen** server core **byte-exact**.  This module emits golden vectors
for the deterministic, freeze-safe readout functions a participant node localises:

  * the **VDF grounding** — `causal_alu` via `federation.present` (the localised proof-of-work);
  * the **seed-anchor fold** — the "2 locks 1" (`seed_grant` → `anchored_seed` → `anchor_*`);
  * the **CX moment-seal** — `cx_phaselock` (mint → fold → seal).

It only **reads** the frozen core — it never modifies it (the freeze invariant holds).  It is also a
**determinism regression**: `verify()` re-runs every case and asserts the output still matches the
committed `vectors.json`, so any accidental change to a readout function is caught.

CLI (from `ooi_network/`, with the package on the path):
    python -m daemon.conformance generate    # write the vectors from the frozen core
    python -m daemon.conformance verify       # re-run + compare (exit 1 on drift)
"""

import json
import os
import sys
from pathlib import Path
from typing import List, Tuple

os.environ.setdefault("OOI_VDF_MODE", "inline")   # deterministic, synchronous grounding

from . import federation as F          # noqa: E402
from . import cx_phaselock as PL        # noqa: E402

# The committed vectors live with the client they spec (it travels to `ooi-oaooa` at beta).
VECTORS = Path(__file__).resolve().parent.parent.parent / "ooi_oaooa" / "conformance" / "vectors.json"

# Fixed inputs — NEVER change these; the vectors are the contract.
ROOT = "OOI-CONFORMANCE-ROOT-SEED"
NODE_SEED = "oaooa-node-seed-001"
LOCAL = "participant-local-seed"
PERSONA_SEED = "participant-persona-seed"
EXP_SEED = ROOT + "::cx_code_anchor"
AREA, VERSION, COMMIT = "ooi_network/deploy", "alpha-13.0.0", "c" * 64
MOMENT = "5dfe17e292a2#cx1"


def _norm(obj):
    """JSON-normalise (coerce non-serialisable values, e.g. gmpy2 ints, to str) so generate + verify
    compare on identical ground."""
    return json.loads(json.dumps(obj, default=str))


def cases() -> List[dict]:
    """Run every conformance case against the frozen core; return `[{name, out}]` (JSON-normalised)."""
    out: List[dict] = []

    def case(name, value):
        out.append({"name": name, "out": _norm(value)})

    # 1. identity
    node_id = F.node_id_of(NODE_SEED)
    persona = PL.persona_id(PERSONA_SEED)
    case("federation.node_id_of(NODE_SEED)", node_id)
    case("cx.persona_id(PERSONA_SEED)", persona)

    # 2. the VDF grounding (the localised VDF)
    g = F.present("MUL", [3, 4])
    case("federation.present(MUL,[3,4])", g)
    case("federation.verify_grounding(present) is True", F.verify_grounding(g))
    case("federation.verify_grounding(tampered) is False",
         F.verify_grounding({**g, "address": "0" * len(g["address"])}))
    case("federation.present(ADD,[5,6])", F.present("ADD", [5, 6]))

    # 3. the seed-anchor fold ("2 locks 1")
    grant = F.seed_grant(ROOT, node_id, 0)
    anchored = F.anchored_seed(grant, LOCAL)
    commitment = F.anchor_commitment(anchored)
    proof = F.anchor_proof(grant, commitment)
    case("federation.seed_grant(ROOT,node_id,0)", grant)
    case("federation.anchored_seed(grant,LOCAL)", anchored)
    case("federation.anchor_commitment(anchored)", commitment)
    case("federation.anchor_proof(grant,commitment)", proof)
    case("federation.verify_anchor(...) is True", F.verify_anchor(ROOT, node_id, 0, commitment, proof))
    case("federation.verify_anchor(bad proof) is False",
         F.verify_anchor(ROOT, node_id, 0, commitment, "00" * 12))

    # 4. the CX moment-seal (mint → fold → seal)
    mgrant = PL.moment_grant(EXP_SEED, persona=persona, moment=MOMENT, area=AREA, commitment=COMMIT)
    mkey = PL.moment_key(mgrant, PERSONA_SEED)
    checksum = PL.seal_moment(mkey, commitment=COMMIT, area=AREA, version=VERSION, persona=persona)
    case("cx.moment_grant(...)", mgrant)
    case("cx.moment_key(grant,PERSONA_SEED)", mkey)
    case("cx.seal_moment(...)", checksum)
    case("cx.verify_moment(...) is True",
         PL.verify_moment(checksum, mkey, commitment=COMMIT, area=AREA, version=VERSION, persona=persona))
    case("cx.verify_moment(tampered) is False",
         PL.verify_moment(checksum, mkey, commitment="d" * 64, area=AREA, version=VERSION, persona=persona))

    # 5. GROUNDING DECOMPOSITION -- the VDF substrate the client port must still reproduce (DESIGN.md §5 TODO).
    #    Layered so a port failure localises: the literal address (SHA, easy) -> the potentiate WITNESS (the
    #    holographic membrane_hash after growing N units -- the hard NodeMatrix/HolographicEnvelope substrate)
    #    -> the resolve primitive (the accumulator-driven regime/result/witness) -> present (the full claim).
    from . import causal_alu as CA          # the frozen substrate (reads only; the freeze holds)
    for n in (3, 4, 5, 6):
        case(f"causal_alu.literal_claim({n}).address", CA.literal_claim(n).address)
    for n in (0, 1, 3, 4, 11, 12):
        case(f"causal_alu.potentiate(literal {n}).witness", CA.potentiate(CA.literal_claim(n)).witness)
    for op, ops in (("MUL", [3, 4]), ("ADD", [5, 6])):
        r = CA.resolve(op, ops)
        case(f"causal_alu.resolve({op},{ops})",
             {k: r.get(k) for k in ("operator", "operands", "regime", "result", "remainder", "witness")})

    return out


def count() -> int:
    return len(cases())


def generate() -> int:
    cs = cases()
    VECTORS.parent.mkdir(parents=True, exist_ok=True)
    doc = {
        "schema": "ooi-conformance/1",
        "note": ("Golden vectors the OaOooa client port MUST reproduce byte-exact (ooi_oaooa/DESIGN.md "
                 "§5). Generated from the FROZEN server core by daemon/conformance.py -- do not hand-edit."),
        "inputs": {"ROOT": ROOT, "NODE_SEED": NODE_SEED, "LOCAL": LOCAL, "PERSONA_SEED": PERSONA_SEED,
                   "EXP_SEED": EXP_SEED, "AREA": AREA, "VERSION": VERSION, "COMMIT": COMMIT, "MOMENT": MOMENT},
        "cases": cs,
    }
    VECTORS.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(cs)} vectors -> {VECTORS}")
    return 0


def verify() -> Tuple[bool, List[str]]:
    """Re-run every case and compare to the committed vectors.  Returns `(ok, drift_names)`."""
    if not VECTORS.exists():
        return False, ["<vectors.json missing -- run `generate`>"]
    saved = {c["name"]: c["out"] for c in json.loads(VECTORS.read_text(encoding="utf-8"))["cases"]}
    drift = []
    for c in cases():
        if saved.get(c["name"], "<<missing>>") != c["out"]:
            drift.append(c["name"])
    return (not drift), drift


def _main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if cmd == "generate":
        return generate()
    if cmd == "verify":
        ok, drift = verify()
        for d in drift:
            print(f"DRIFT: {d}", file=sys.stderr)
        print(f"OK -- {count()} vectors match the frozen core" if ok
              else f"{len(drift)} vector(s) DRIFTED -- the frozen core (or a readout fn) changed",
              file=sys.stderr if not ok else sys.stdout)
        return 0 if ok else 1
    print("usage: python -m daemon.conformance [generate|verify]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(_main())
