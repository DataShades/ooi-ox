// WASM conformance test -- the client half of the gate, running through the wasm-pack build.
// Loads the generated WASM package (../pkg-node) + the golden vectors and asserts the SAME Rust core,
// compiled to WebAssembly, reproduces every case byte-exact. The server half is `python -m daemon.conformance
// verify`; the native (cargo test) half is `cargo test`. Drift on any side is a conformance failure.
//
//   Build then run (from ooi_oaooa/core):
//     wasm-pack build --target nodejs --out-dir pkg-node --features wasm
//     node wasm-test/conformance.cjs

const fs = require("fs");
const path = require("path");

const ooi = require("../pkg-node/ooi_core.js");
const vectorsPath = path.join(__dirname, "../../conformance/vectors.json");
const doc = JSON.parse(fs.readFileSync(vectorsPath, "utf8"));
const want = Object.fromEntries(doc.cases.map((c) => [c.name, c.out]));

// The fixed inputs -- MUST match daemon/conformance.py exactly.
const ROOT = "OOI-CONFORMANCE-ROOT-SEED";
const NODE_SEED = "oaooa-node-seed-001";
const LOCAL = "participant-local-seed";
const PERSONA_SEED = "participant-persona-seed";
const AREA = "ooi_network/deploy";
const VERSION = "alpha-13.0.0";
const COMMIT = "c".repeat(64);
const MOMENT = "5dfe17e292a2#cx1";
const EXP_SEED = ROOT + "::cx_code_anchor";

// wasm-bindgen returns `undefined` for a Rust `None`; the vectors use JSON null.
const norm = (v) => (v === undefined ? null : v);

const nodeId = ooi.node_id_of(NODE_SEED);
const persona = ooi.persona_id(PERSONA_SEED);
const grant = ooi.seed_grant(ROOT, nodeId, 0);
const anchored = ooi.anchored_seed(grant, LOCAL);
const commitment = ooi.anchor_commitment(anchored);
const proof = ooi.anchor_proof(grant, commitment);
const mgrant = ooi.moment_grant(EXP_SEED, persona, MOMENT, AREA, COMMIT);
const mkey = ooi.moment_key(mgrant, PERSONA_SEED);
const checksum = ooi.seal_moment(mkey, COMMIT, AREA, VERSION, persona);
const presMul = JSON.parse(ooi.present_json("MUL", 3, 4));
const presAdd = JSON.parse(ooi.present_json("ADD", 5, 6));

const got = [
  ["federation.node_id_of(NODE_SEED)", nodeId],
  ["cx.persona_id(PERSONA_SEED)", persona],
  ["federation.seed_grant(ROOT,node_id,0)", grant],
  ["federation.anchored_seed(grant,LOCAL)", anchored],
  ["federation.anchor_commitment(anchored)", commitment],
  ["federation.anchor_proof(grant,commitment)", proof],
  ["federation.verify_anchor(...) is True", ooi.verify_anchor(ROOT, nodeId, 0, commitment, proof)],
  ["federation.verify_anchor(bad proof) is False", ooi.verify_anchor(ROOT, nodeId, 0, commitment, "00".repeat(12))],
  ["cx.moment_grant(...)", mgrant],
  ["cx.moment_key(grant,PERSONA_SEED)", mkey],
  ["cx.seal_moment(...)", checksum],
  ["cx.verify_moment(...) is True", ooi.verify_moment(checksum, mkey, COMMIT, AREA, VERSION, persona)],
  ["cx.verify_moment(tampered) is False", ooi.verify_moment(checksum, mkey, "d".repeat(64), AREA, VERSION, persona)],
  // grounding, layer 1 -- the literal claim address
  ["causal_alu.literal_claim(3).address", ooi.literal_claim_address(3)],
  ["causal_alu.literal_claim(4).address", ooi.literal_claim_address(4)],
  ["causal_alu.literal_claim(5).address", ooi.literal_claim_address(5)],
  ["causal_alu.literal_claim(6).address", ooi.literal_claim_address(6)],
  // grounding, layer 2 -- the potentiate witness
  ["causal_alu.potentiate(literal 0).witness", norm(ooi.potentiate_witness(0))],
  ["causal_alu.potentiate(literal 1).witness", norm(ooi.potentiate_witness(1))],
  ["causal_alu.potentiate(literal 3).witness", norm(ooi.potentiate_witness(3))],
  ["causal_alu.potentiate(literal 4).witness", norm(ooi.potentiate_witness(4))],
  ["causal_alu.potentiate(literal 11).witness", norm(ooi.potentiate_witness(11))],
  ["causal_alu.potentiate(literal 12).witness", norm(ooi.potentiate_witness(12))],
  // grounding, layer 3 -- resolve
  ["causal_alu.resolve(MUL,[3, 4])", JSON.parse(ooi.resolve_json("MUL", 3, 4))],
  ["causal_alu.resolve(ADD,[5, 6])", JSON.parse(ooi.resolve_json("ADD", 5, 6))],
  // grounding, layer 4 -- present + verify_grounding
  ["federation.present(MUL,[3,4])", presMul],
  ["federation.present(ADD,[5,6])", presAdd],
  ["federation.verify_grounding(present) is True", ooi.verify_grounding("MUL", 3, 4, presMul.address)],
  ["federation.verify_grounding(tampered) is False", ooi.verify_grounding("MUL", 3, 4, "0".repeat(presMul.address.length))],
];

// Order-independent deep equality (objects compared by key set + values, not serialization order).
function deepEqual(a, b) {
  if (a === b) return true;
  if (Array.isArray(a) && Array.isArray(b)) {
    return a.length === b.length && a.every((x, i) => deepEqual(x, b[i]));
  }
  if (a && b && typeof a === "object" && typeof b === "object") {
    const ka = Object.keys(a).sort();
    const kb = Object.keys(b).sort();
    return ka.length === kb.length && ka.every((k, i) => k === kb[i] && deepEqual(a[k], b[k]));
  }
  return false;
}

let fails = 0;
for (const [name, value] of got) {
  if (!(name in want)) {
    console.error(`MISSING vector: ${name}`);
    fails++;
  } else if (!deepEqual(want[name], value)) {
    console.error(`DRIFT ${name}\n  want: ${JSON.stringify(want[name])}\n  got:  ${JSON.stringify(value)}`);
    fails++;
  }
}

const total = doc.cases.length;
console.log(`reproduced ${got.length - fails}/${got.length} cases (${total} total vectors in the contract)`);
if (got.length !== total) {
  console.error(`coverage gap: tested ${got.length} of ${total} vectors`);
  process.exit(1);
}
if (fails) {
  console.error(`${fails} vector(s) drifted from the frozen core`);
  process.exit(1);
}
console.log("WASM conformance: PASS");
