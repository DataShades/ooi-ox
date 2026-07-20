# OaOooa — toolchain setup: the Rust + WASM conformance core

**Decision ([`DESIGN.md`](DESIGN.md) §5):** the on-device endo-dynamics core is a **shared Rust core**,
compiled to **WASM** (the web client + the conformance test) and to **native libraries** (iOS + Android,
exposed to the Expo app via a native module). One Rust source; the build targets differ. This is the
followable setup — what to install, from where, the config, the commands — for contributors and the maintainer,
developing on **Windows** (Android + WASM build locally; the iOS native build runs in the **EAS cloud** — no
Mac).

The core's job is narrow and pure: **reproduce [`conformance/vectors.json`](conformance/vectors.json)
byte-exact** — the VDF grounding, the seed-anchor fold, and the CX moment-seal (the functions a participant
node localises). It matches the **frozen** Python core; it never replaces it.

## 0. Prerequisites (you likely have these)

- **Node.js LTS** — <https://nodejs.org> (the Expo app + the WASM test runner).
- **Git**.
- **Android Studio** — <https://developer.android.com/studio> (the emulator + the Android SDK/NDK).

## 1. Rust (rustup)

- Install **rustup**: <https://rustup.rs> → run `rustup-init.exe` (Windows). It installs `rustc`, `cargo`,
  `rustup`. Use the **stable** channel.
- Pin the toolchain for the repo — `ooi_oaooa/core/rust-toolchain.toml`:
  ```toml
  [toolchain]
  channel = "stable"          # pin a specific version (e.g. "1.84.0") for reproducible builds
  targets  = ["wasm32-unknown-unknown"]
  ```
- Verify: `rustc --version` && `cargo --version`.

## 2. The WASM target + wasm-pack (web + the conformance test) — WORKING (29/29)

- Add the target: `rustup target add wasm32-unknown-unknown`.
- Install **wasm-pack** — the prebuilt binary is fastest (the
  [releases](https://github.com/rustwasm/wasm-pack/releases): `wasm-pack-vX-x86_64-pc-windows-msvc.tar.gz` →
  drop `wasm-pack.exe` on the cargo PATH, e.g. `~/.cargo/bin`); or `cargo install wasm-pack`. It wraps
  `wasm-bindgen` and **auto-downloads the matching `wasm-bindgen` CLI** at build time.
- The wasm bindings live behind the **`wasm` feature** (`src/wasm.rs` — `#[wasm_bindgen]` wrappers over the
  pure core; struct results returned as JSON strings). The native / `cargo test` build stays lean (no
  wasm-bindgen, no serde).
- Build the core to a JS/WASM package:
  ```bash
  cd ooi_oaooa/core
  wasm-pack build --dev --target nodejs --out-dir pkg-node --features wasm        # the Node conformance test
  # or, for the Expo/web bundler:
  wasm-pack build --target bundler --out-dir ../app/native/ooi_core_wasm --features wasm
  ```
- The **client conformance test** (Node): `node wasm-test/conformance.cjs` loads the WASM package +
  `conformance/vectors.json` and asserts all **29** cases reproduce — **PASS**. This is the **client half** of
  the gate; the server half is `python -m daemon.conformance verify`.

## 3. The Android native build (on Windows) — WORKING (3 ABIs · uniffi exports)

- Add the Android targets:
  ```bash
  rustup target add aarch64-linux-android armv7-linux-androideabi x86_64-linux-android i686-linux-android
  ```
- Install the **Android NDK** — Android Studio → SDK Manager → SDK Tools → **NDK (Side by side)** (or
  <https://developer.android.com/ndk>). Set `ANDROID_NDK_HOME`.
- Install **cargo-ndk**: `cargo install cargo-ndk`.
- Point cargo-ndk at the NDK — Android Studio installs it under `…/Android/Sdk/ndk/<version>` but does **not**
  export the env var, and **no JDK** is needed just to cross-compile the `.so` (that's for the app's Gradle
  build):
  ```bash
  export ANDROID_NDK_HOME="$HOME/AppData/Local/Android/Sdk/ndk/<version>"   # Git Bash on Windows
  ```
- Build the shared lib for the device ABIs **with `--features uniffi`** (so the `.so` carries the uniffi
  exports the Expo module calls — omit the feature and you get an empty `.so`):
  ```bash
  cd ooi_oaooa/core
  cargo ndk -t arm64-v8a -t armeabi-v7a -t x86_64 -o jniLibs build --release --features uniffi
  ```
  Verified (cargo-ndk 4.1.2, NDK r30): three ELF `.so` at `jniLibs/{arm64-v8a,armeabi-v7a,x86_64}/libooi_core.so`
  (Android 21), each exporting all 16 `uniffi_ooi_core_fn_func_*` functions (`llvm-nm -D`). `jniLibs/` is
  git-ignored; at assembly time it goes into the Expo Android project's `src/main/jniLibs` (§5).

## 4. The iOS native build (EAS cloud — no Mac)

- Add the iOS targets (for reproducibility): `rustup target add aarch64-apple-ios aarch64-apple-ios-sim x86_64-apple-ios`.
- The iOS native compile needs **Xcode (macOS)** — it **cannot** run on Windows. It runs in the **EAS cloud
  build** (Expo's macOS workers): configure it as an **Expo prebuild / config-plugin step** that runs the Rust
  iOS build *before* Xcode compiles the app, so `eas build -p ios` produces the iOS lib in the cloud. You need
  an Apple Developer account to *publish*, but **no local Mac**.

## 5. The Expo native module bridge (uniffi) — interface DONE; bindings generate

- The core's surface is simple (strings/ints in → hex strings/bools out), so **uniffi-rs** is the lightest
  bridge: it generates **Swift + Kotlin** bindings from the Rust crate, which an **Expo native module**
  (`expo-modules-core`) exposes to JS.
- **In place (`--features uniffi`):** `src/ffi.rs` carries `#[uniffi::export]` wrappers over the pure core
  (proc-macro mode, `setup_scaffolding!`); `src/bin/uniffi-bindgen.rs` is the version-pinned bindgen. Generate
  the bindings in **library mode** — runs on Windows, **no NDK needed** for codegen:
  ```bash
  cd ooi_oaooa/core
  cargo build --features uniffi
  cargo run --features uniffi --bin uniffi-bindgen -- generate --library target/debug/ooi_core.dll --language kotlin --out-dir bindings/kotlin --no-format
  cargo run --features uniffi --bin uniffi-bindgen -- generate --library target/debug/ooi_core.dll --language swift  --out-dir bindings/swift  --no-format
  ```
  This emits `bindings/{kotlin,swift}/` with all **16** exported functions (`nodeIdOf`, `presentJson`, … —
  uniffi camelCases the names). `bindings/` is git-ignored (regenerated from source).
- **Remaining:** the Android `.so` (§3, `cargo-ndk` — needs the NDK/JDK) and the **iOS** lib (§4, EAS cloud);
  then scaffold the module with `npx create-expo-module` and drop in the generated Swift/Kotlin + the
  `jniLibs`/iOS framework.
- The **same Rust source** feeds both paths: **uniffi → native** (the app) and **wasm-pack → WASM** (web +
  tests).

## 6. The crate layout

```
ooi_oaooa/
  core/                     # the Rust shared core (the conformance crate)
    Cargo.toml
    rust-toolchain.toml
    src/lib.rs              # grounding + seed-anchor + CX seal -- matches the frozen Python
    src/wasm.rs             # the `wasm` feature -- #[wasm_bindgen] wrappers (web + Node test)
    tests/conformance.rs    # the native cases, checked against ../conformance/vectors.json
    wasm-test/              # conformance.cjs -- the WASM client gate (Node)
  conformance/
    vectors.json            # the golden spec (generated server-side; the gate)
  app/                      # the Expo (RN) app -- its native module consumes core/
```
`Cargo.toml` essentials:
```toml
[package]
name = "ooi-core"
edition = "2021"

[lib]
crate-type = ["cdylib", "staticlib", "rlib"]   # cdylib/staticlib for native; rlib path covers WASM

[dependencies]
sha2 = "0.10"        # the SHA-256 digests the core reproduces (node_id, addresses, commitments)
hmac = "0.12"        # the seed-anchor + CX HMAC folds
# + a pure-Rust VDF/BBP-Pi grounding that matches daemon/causal_alu's resolve_admitted
```

## 7. The build commands (summary)

| target | command | output |
|---|---|---|
| WASM (web / test) | `wasm-pack build --target bundler` | a JS/WASM npm package |
| Android native | `cargo ndk -t arm64-v8a -t armeabi-v7a -t x86_64 -o jniLibs build --release --features uniffi` | a `.so` per ABI (uniffi exports) |
| iOS native | (EAS cloud) the config-plugin Rust step + `eas build -p ios` | the iOS framework |
| conformance | `cargo test` + `node wasm-test/conformance.cjs` — all 29 cases | pass / fail |

## 8. The conformance loop (the gate)

The core is *conformant for a phase* only when it reproduces **every** vector in
[`conformance/vectors.json`](conformance/vectors.json). Regenerate the vectors from the frozen server core with
`python -m daemon.conformance generate`; the server's own regression is `ooi_network/tests/test_conformance_vectors.py`.
The client's WASM/native test is the mirror — same inputs, same outputs. Drift on **either** side is a
conformance failure (the freeze invariant is what keeps the two in lockstep).

## 9. Version pinning + reproducibility

- Pin Rust via `rust-toolchain.toml` (§1); pin `wasm-bindgen` to the wasm-pack-compatible version; commit
  `Cargo.lock`.
- The NDK + Xcode versions are pinned by the EAS build image and the local Android Studio NDK selection.

## 10. Next

The shared core is **complete and conformant** — `core/` reproduces all **29** vectors under **native**
(`cargo test`) **and WASM** (`wasm-pack` + `node wasm-test/conformance.cjs`), and the server regression
(`python -m daemon.conformance verify`) agrees. The **uniffi** Swift/Kotlin bindings now generate (§5 —
`--features uniffi`, library mode, no NDK). The **Android native** lib now builds (§3 — `cargo-ndk`, 3 ABIs
with uniffi exports, verified). Remaining: the **iOS** lib (§4, EAS cloud), then the **Expo native module**
assembly (drop the `jniLibs` + bindings/framework into `npx create-expo-module`). Then the **node handshake client** (`federate_client`
ported: seed-grant → anchor → present → attest → confirm) so the phone anchors on `dev.opendata.ai`. The
connectivity MVP (DESIGN.md §10·A) can proceed in parallel.
