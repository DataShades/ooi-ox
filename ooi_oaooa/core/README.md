# ooi-core — the OaOooa shared conformance core (Rust)

The on-device endo-dynamics core (DESIGN.md §5): byte-exact Rust ports of the frozen OOI readout functions a
participant node localises. One source → **WASM** (web + tests) and **native** (iOS/Android). Setup +
build commands: [`../TOOLCHAIN.md`](../TOOLCHAIN.md).

## Status — 29 of 29 vectors (complete)

The core reproduces **every** committed golden vector byte-exact (`cargo test` green):

- **Seed-anchor fold + CX moment-seal** (`node_id_of`, `seed_grant`, `anchored_seed`, `anchor_commitment`,
  `anchor_proof`, `verify_anchor`; `persona_id`, `moment_grant`, `moment_key`, `seal_moment`,
  `verify_moment`) — 13, pure SHA-256 / HMAC.
- **The VDF grounding** — a byte-exact port of the FROZEN holographic substrate (`crypto_core` NodeMatrix +
  HolographicEnvelope + `calculate_drag_coefficient`, `engine="causal_set"`) driving `causal_alu`: the literal
  claim address, the potentiate **witness** (`membrane_hash` after growing N units), the **resolve** primitive,
  and **present** + `verify_grounding` — 16. The whole chain reduces to one primitive, `grow(K)` (the substrate
  state after K identical unit-interval absorbs), plus SHA addressing.

So a participant node can now compute its `federation.present()` grounding **on-device**, byte-exact with the
root — the gate the node handshake (present → attest → confirm) rides on.

**Follow-on handoff** — the dependency chain (`NodeMatrix`/`HolographicEnvelope`/drag), the layered targets,
and how to pick it up: [`../docs/status-and-follow-on.md`](../docs/status-and-follow-on.md).

## Test (the gate)

Two build targets, one source — both reproduce **every** vector in `../conformance/vectors.json`:

```bash
cd ooi_oaooa/core

# native (the rlib) — the fastest inner loop
cargo test                                                          # 29/29

# WASM (the web + Expo target), via wasm-pack (the `wasm` feature gates the bindings)
wasm-pack build --dev --target nodejs --out-dir pkg-node --features wasm
node wasm-test/conformance.cjs                                      # 29/29
```

The vectors are generated from the frozen server core by `python -m daemon.conformance generate`; the server's
own regression is `python -m daemon.conformance verify`. Native, WASM, and server are three realizations of the
same frozen contract — drift on any one is a conformance failure. (`pkg-node/` is build output, git-ignored.)

## Native bindings (uniffi)

The same source also generates **Swift + Kotlin** bindings for the Expo native module (`--features uniffi`):

```bash
cargo build --features uniffi
cargo run --features uniffi --bin uniffi-bindgen -- generate --library target/debug/ooi_core.dll --language kotlin --out-dir bindings/kotlin --no-format
# and --language swift for iOS
```

All 16 functions are exported (uniffi camelCases the names). Library-mode codegen needs no Android NDK; see
[`../TOOLCHAIN.md`](../TOOLCHAIN.md) §5. (`bindings/` is generated, git-ignored.)

The **Android `.so`** per ABI builds via `cargo ndk -t arm64-v8a -t armeabi-v7a -t x86_64 -o jniLibs build
--release --features uniffi` (needs the NDK; TOOLCHAIN §3) — verified to export all 16 functions across
arm64-v8a / armeabi-v7a / x86_64. (`jniLibs/` is git-ignored.)
