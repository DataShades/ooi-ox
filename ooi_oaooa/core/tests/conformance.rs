//! Conformance test -- the client half of the gate (the server half is `python -m daemon.conformance verify`).
//! Loads the committed golden vectors and asserts this Rust core reproduces EVERY case byte-exact, including
//! the VDF grounding (the holographic-substrate port in `lib.rs`). Drift on either side is a conformance fail.

use ooi_core::*;
use serde_json::Value;
use std::collections::HashMap;
use std::fs;
use std::path::Path;

// The fixed inputs -- MUST match daemon/conformance.py exactly.
const ROOT: &str = "OOI-CONFORMANCE-ROOT-SEED";
const NODE_SEED: &str = "oaooa-node-seed-001";
const LOCAL: &str = "participant-local-seed";
const PERSONA_SEED: &str = "participant-persona-seed";
const AREA: &str = "ooi_network/deploy";
const VERSION: &str = "alpha-13.0.0";
const COMMIT: &str = "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc";
const MOMENT: &str = "5dfe17e292a2#cx1";

fn opt_value(o: &Option<String>) -> Value {
    match o {
        Some(s) => Value::String(s.clone()),
        None => Value::Null,
    }
}

/// `causal_alu.resolve(...)` -> the `{operator, operands, regime, result, remainder, witness}` the vector holds.
fn resolved_value(r: &Resolved) -> Value {
    let mut m = serde_json::Map::new();
    m.insert("operator".into(), Value::String(r.operator.clone()));
    m.insert("operands".into(), Value::from(r.operands.clone()));
    m.insert("regime".into(), Value::String(r.regime.clone()));
    m.insert("result".into(), Value::from(r.result));
    m.insert("remainder".into(), Value::from(r.remainder));
    m.insert("witness".into(), opt_value(&r.witness));
    Value::Object(m)
}

/// `federation.present(...)` -> the `{operator, operands, address, state, witness, value}` grounding.
fn grounding_value(g: &Grounding) -> Value {
    let mut m = serde_json::Map::new();
    m.insert("operator".into(), Value::String(g.operator.clone()));
    m.insert("operands".into(), Value::from(g.operands.clone()));
    m.insert("address".into(), Value::String(g.address.clone()));
    m.insert("state".into(), Value::String(g.state.clone()));
    m.insert("witness".into(), opt_value(&g.witness));
    m.insert("value".into(), Value::from(g.value));
    Value::Object(m)
}

#[test]
fn reproduces_committed_vectors() {
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../conformance/vectors.json");
    let raw = fs::read_to_string(&path).expect("read ../conformance/vectors.json");
    let doc: Value = serde_json::from_str(&raw).expect("parse vectors.json");
    let mut want: HashMap<String, Value> = HashMap::new();
    for c in doc["cases"].as_array().expect("cases array") {
        want.insert(c["name"].as_str().unwrap().to_string(), c["out"].clone());
    }

    // Reproduce every case (same calls as daemon/conformance.py).
    let exp_seed = format!("{ROOT}::cx_code_anchor");
    let node_id = node_id_of(NODE_SEED);
    let persona = persona_id(PERSONA_SEED);
    let grant = seed_grant(ROOT, &node_id, 0);
    let anchored = anchored_seed(&grant, LOCAL);
    let commitment = anchor_commitment(&anchored);
    let proof = anchor_proof(&grant, &commitment);
    let mgrant = moment_grant(&exp_seed, &persona, MOMENT, AREA, COMMIT);
    let mkey = moment_key(&mgrant, PERSONA_SEED);
    let checksum = seal_moment(&mkey, COMMIT, AREA, VERSION, &persona);

    // The VDF grounding (the substrate port).
    let res_mul = resolve_arith("MUL", &[3, 4]);
    let res_add = resolve_arith("ADD", &[5, 6]);
    let pres_mul = present("MUL", &[3, 4]);
    let pres_add = present("ADD", &[5, 6]);
    let pres_mul_addr = pres_mul.address.clone();
    let pres_mul_tampered = "0".repeat(pres_mul.address.len());

    let got: Vec<(&str, Value)> = vec![
        ("federation.node_id_of(NODE_SEED)", node_id.clone().into()),
        ("cx.persona_id(PERSONA_SEED)", persona.clone().into()),
        ("federation.seed_grant(ROOT,node_id,0)", grant.clone().into()),
        ("federation.anchored_seed(grant,LOCAL)", anchored.into()),
        ("federation.anchor_commitment(anchored)", commitment.clone().into()),
        ("federation.anchor_proof(grant,commitment)", proof.clone().into()),
        ("federation.verify_anchor(...) is True",
            verify_anchor(ROOT, &node_id, 0, &commitment, &proof).into()),
        ("federation.verify_anchor(bad proof) is False",
            verify_anchor(ROOT, &node_id, 0, &commitment, &"00".repeat(12)).into()),
        ("cx.moment_grant(...)", mgrant.clone().into()),
        ("cx.moment_key(grant,PERSONA_SEED)", mkey.clone().into()),
        ("cx.seal_moment(...)", checksum.clone().into()),
        ("cx.verify_moment(...) is True",
            verify_moment(&checksum, &mkey, COMMIT, AREA, VERSION, &persona).into()),
        ("cx.verify_moment(tampered) is False",
            verify_moment(&checksum, &mkey, &"d".repeat(64), AREA, VERSION, &persona).into()),
        // grounding, layer 1 -- the literal claim address (SHA)
        ("causal_alu.literal_claim(3).address", literal_claim_address(3).into()),
        ("causal_alu.literal_claim(4).address", literal_claim_address(4).into()),
        ("causal_alu.literal_claim(5).address", literal_claim_address(5).into()),
        ("causal_alu.literal_claim(6).address", literal_claim_address(6).into()),
        // grounding, layer 2 -- the potentiate witness (the membrane_hash after growing N units)
        ("causal_alu.potentiate(literal 0).witness", opt_value(&potentiate_witness(0))),
        ("causal_alu.potentiate(literal 1).witness", opt_value(&potentiate_witness(1))),
        ("causal_alu.potentiate(literal 3).witness", opt_value(&potentiate_witness(3))),
        ("causal_alu.potentiate(literal 4).witness", opt_value(&potentiate_witness(4))),
        ("causal_alu.potentiate(literal 11).witness", opt_value(&potentiate_witness(11))),
        ("causal_alu.potentiate(literal 12).witness", opt_value(&potentiate_witness(12))),
        // grounding, layer 3 -- the resolve primitive
        ("causal_alu.resolve(MUL,[3, 4])", resolved_value(&res_mul)),
        ("causal_alu.resolve(ADD,[5, 6])", resolved_value(&res_add)),
        // grounding, layer 4 -- present + verify_grounding
        ("federation.present(MUL,[3,4])", grounding_value(&pres_mul)),
        ("federation.present(ADD,[5,6])", grounding_value(&pres_add)),
        ("federation.verify_grounding(present) is True",
            verify_grounding("MUL", &[3, 4], &pres_mul_addr).into()),
        ("federation.verify_grounding(tampered) is False",
            verify_grounding("MUL", &[3, 4], &pres_mul_tampered).into()),
    ];

    let mut fails = 0;
    for (name, value) in &got {
        match want.get(*name) {
            Some(exp) if exp == value => {}
            Some(exp) => { fails += 1; eprintln!("DRIFT {name}\n  want: {exp}\n  got:  {value}"); }
            None => { fails += 1; eprintln!("MISSING vector: {name}"); }
        }
    }
    let total = doc["cases"].as_array().unwrap().len();
    eprintln!("reproduced {}/{} cases ({} total vectors in the contract)", got.len() - fails, got.len(), total);
    assert_eq!(got.len(), total, "the test should cover every committed vector");
    assert_eq!(fails, 0, "{fails} vector(s) drifted from the frozen core");
}
