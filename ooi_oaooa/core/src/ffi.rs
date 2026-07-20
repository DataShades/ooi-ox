//! Native bindings -- the `uniffi` feature.
//!
//! `#[uniffi::export]` wrappers over the pure conformance core, so the SAME Rust source that backs the web
//! (wasm-pack) also generates **Swift + Kotlin** bindings for the Expo native module (../TOOLCHAIN.md §5).
//! Like the wasm bridge, `resolve`/`present` are returned as JSON strings so the bindings need no uniffi
//! record types -- the Expo module parses them. Integer params are `i32` (the core uses `i64`).
//!
//! Generate the bindings (library mode, from a native build) -- no NDK needed for codegen:
//!   cargo build --features uniffi
//!   cargo run --features uniffi --bin uniffi-bindgen -- generate \
//!       --library target/debug/ooi_core.dll --language kotlin --out-dir bindings/kotlin --no-format
//!   (and --language swift for iOS)

// ── federation: identity + the seed-anchor fold ──────────────────────────────
#[uniffi::export]
pub fn node_id_of(seed: String) -> String {
    crate::node_id_of(&seed)
}

#[uniffi::export]
pub fn seed_grant(root_seed: String, node_id: String, epoch: i32) -> String {
    crate::seed_grant(&root_seed, &node_id, epoch as i64)
}

#[uniffi::export]
pub fn anchored_seed(grant: String, local_seed: String) -> String {
    crate::anchored_seed(&grant, &local_seed)
}

#[uniffi::export]
pub fn anchor_commitment(anchored: String) -> String {
    crate::anchor_commitment(&anchored)
}

#[uniffi::export]
pub fn anchor_proof(grant: String, commitment: String) -> String {
    crate::anchor_proof(&grant, &commitment)
}

#[uniffi::export]
pub fn verify_anchor(root_seed: String, node_id: String, epoch: i32, commitment: String, proof: String) -> bool {
    crate::verify_anchor(&root_seed, &node_id, epoch as i64, &commitment, &proof)
}

// ── cx: the persona id + the moment-seal ─────────────────────────────────────
#[uniffi::export]
pub fn persona_id(seed: String) -> String {
    crate::persona_id(&seed)
}

#[uniffi::export]
pub fn moment_grant(exp_seed: String, persona: String, moment: String, area: String, commitment: String) -> String {
    crate::moment_grant(&exp_seed, &persona, &moment, &area, &commitment)
}

#[uniffi::export]
pub fn moment_key(grant: String, persona_seed: String) -> String {
    crate::moment_key(&grant, &persona_seed)
}

#[uniffi::export]
pub fn seal_moment(moment_key_hex: String, commitment: String, area: String, version: String, persona: String) -> String {
    crate::seal_moment(&moment_key_hex, &commitment, &area, &version, &persona)
}

#[uniffi::export]
pub fn verify_moment(checksum: String, moment_key_hex: String, commitment: String, area: String, version: String,
                     persona: String) -> bool {
    crate::verify_moment(&checksum, &moment_key_hex, &commitment, &area, &version, &persona)
}

// ── grounding: the VDF substrate ─────────────────────────────────────────────
#[uniffi::export]
pub fn literal_claim_address(value: i32) -> String {
    crate::literal_claim_address(value as i64)
}

#[uniffi::export]
pub fn potentiate_witness(value: i32) -> Option<String> {
    crate::potentiate_witness(value as i64)
}

/// `causal_alu.resolve(op, [a, b])` as a JSON string `{op, operands, regime, result, remainder, witness}`.
#[uniffi::export]
pub fn resolve_json(op: String, a: i32, b: i32) -> String {
    serde_json::to_string(&crate::resolve_arith(&op, &[a as i64, b as i64])).unwrap()
}

/// `federation.present(op, [a, b])` as a JSON string `{op, operands, address, state, witness, value}`.
#[uniffi::export]
pub fn present_json(op: String, a: i32, b: i32) -> String {
    serde_json::to_string(&crate::present(&op, &[a as i64, b as i64])).unwrap()
}

#[uniffi::export]
pub fn verify_grounding(op: String, a: i32, b: i32, address: String) -> bool {
    crate::verify_grounding(&op, &[a as i64, b as i64], &address)
}
