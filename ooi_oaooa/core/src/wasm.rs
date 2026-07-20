//! WASM bindings -- the `wasm` feature.
//!
//! Thin `#[wasm_bindgen]` wrappers over the pure conformance core, so the SAME Rust source that backs the
//! native module (uniffi) also runs in the browser + the Node conformance test. Built with
//! `wasm-pack build --features wasm` (see ../TOOLCHAIN.md §2). Struct results (`resolve` / `present`) are
//! returned as JSON strings so the bridge needs no JS-side type marshalling -- the conformance test
//! `JSON.parse`s them and deep-compares to `conformance/vectors.json`.
//!
//! Integer params are taken as `i32` (JS numbers) for ergonomics; the pure core uses `i64`.

use wasm_bindgen::prelude::*;

// ── federation: identity + the seed-anchor fold ──────────────────────────────
#[wasm_bindgen]
pub fn node_id_of(seed: &str) -> String {
    crate::node_id_of(seed)
}

#[wasm_bindgen]
pub fn seed_grant(root_seed: &str, node_id: &str, epoch: i32) -> String {
    crate::seed_grant(root_seed, node_id, epoch as i64)
}

#[wasm_bindgen]
pub fn anchored_seed(grant: &str, local_seed: &str) -> String {
    crate::anchored_seed(grant, local_seed)
}

#[wasm_bindgen]
pub fn anchor_commitment(anchored: &str) -> String {
    crate::anchor_commitment(anchored)
}

#[wasm_bindgen]
pub fn anchor_proof(grant: &str, commitment: &str) -> String {
    crate::anchor_proof(grant, commitment)
}

#[wasm_bindgen]
pub fn verify_anchor(root_seed: &str, node_id: &str, epoch: i32, commitment: &str, proof: &str) -> bool {
    crate::verify_anchor(root_seed, node_id, epoch as i64, commitment, proof)
}

// ── cx: the persona id + the moment-seal ─────────────────────────────────────
#[wasm_bindgen]
pub fn persona_id(seed: &str) -> String {
    crate::persona_id(seed)
}

#[wasm_bindgen]
pub fn moment_grant(exp_seed: &str, persona: &str, moment: &str, area: &str, commitment: &str) -> String {
    crate::moment_grant(exp_seed, persona, moment, area, commitment)
}

#[wasm_bindgen]
pub fn moment_key(grant: &str, persona_seed: &str) -> String {
    crate::moment_key(grant, persona_seed)
}

#[wasm_bindgen]
pub fn seal_moment(moment_key_hex: &str, commitment: &str, area: &str, version: &str, persona: &str) -> String {
    crate::seal_moment(moment_key_hex, commitment, area, version, persona)
}

#[wasm_bindgen]
pub fn verify_moment(checksum: &str, moment_key_hex: &str, commitment: &str, area: &str, version: &str,
                     persona: &str) -> bool {
    crate::verify_moment(checksum, moment_key_hex, commitment, area, version, persona)
}

// ── grounding: the VDF substrate ─────────────────────────────────────────────
#[wasm_bindgen]
pub fn literal_claim_address(value: i32) -> String {
    crate::literal_claim_address(value as i64)
}

#[wasm_bindgen]
pub fn potentiate_witness(value: i32) -> Option<String> {
    crate::potentiate_witness(value as i64)
}

/// `causal_alu.resolve(operator, [a, b])` as a JSON string `{operator, operands, regime, result, remainder, witness}`.
#[wasm_bindgen]
pub fn resolve_json(operator: &str, a: i32, b: i32) -> String {
    serde_json::to_string(&crate::resolve_arith(operator, &[a as i64, b as i64])).unwrap()
}

/// `federation.present(operator, [a, b])` as a JSON string `{operator, operands, address, state, witness, value}`.
#[wasm_bindgen]
pub fn present_json(operator: &str, a: i32, b: i32) -> String {
    serde_json::to_string(&crate::present(operator, &[a as i64, b as i64])).unwrap()
}

#[wasm_bindgen]
pub fn verify_grounding(operator: &str, a: i32, b: i32, address: &str) -> bool {
    crate::verify_grounding(operator, &[a as i64, b as i64], address)
}
