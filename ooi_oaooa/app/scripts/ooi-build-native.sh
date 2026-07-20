#!/usr/bin/env bash
# Compile the OaOooa Rust core + generate the uniffi bindings, placing them into modules/ooi-core for the
# native build. Runs both locally (Android, via cargo-ndk on Windows/Git-Bash) and in the EAS cloud as the
# `eas-build-pre-install` hook (iOS on the macOS worker, Android on Linux). Idempotent; outputs are git-ignored
# (they are rebuilt here, never committed -- the iOS .a in particular can only be built on macOS).
#
#   Usage: scripts/ooi-build-native.sh [ios|android]   (defaults to $EAS_BUILD_PLATFORM)
set -euo pipefail

PLATFORM="${1:-${EAS_BUILD_PLATFORM:-}}"
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CORE_DIR="$(cd "$APP_DIR/../core" && pwd)"
MOD="$APP_DIR/modules/ooi-core"
echo "[ooi-build-native] platform=$PLATFORM  core=$CORE_DIR"

# Rust toolchain (EAS workers don't ship it; locally it's already present).
if ! command -v cargo >/dev/null 2>&1; then
  echo "[ooi-build-native] installing rustup..."
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal
  # shellcheck disable=SC1091
  source "$HOME/.cargo/env"
fi
export PATH="$HOME/.cargo/bin:$PATH"

# uniffi bindings via library mode -- needs a host build with the embedded metadata.
gen_bindings() { # $1=language  $2=out-dir
  ( cd "$CORE_DIR" && cargo build --features uniffi )
  local lib
  lib="$(ls "$CORE_DIR"/target/debug/ 2>/dev/null | grep -E '^(lib)?ooi_core\.(dll|so|dylib)$' | head -1)"
  ( cd "$CORE_DIR" && cargo run --features uniffi --bin uniffi-bindgen -- \
      generate --library "target/debug/$lib" --language "$1" --out-dir "$2" --no-format )
}

case "$PLATFORM" in
  android)
    rustup target add aarch64-linux-android armv7-linux-androideabi x86_64-linux-android
    command -v cargo-ndk >/dev/null 2>&1 || cargo install cargo-ndk
    rm -rf "$MOD/android/src/main/jniLibs" "$MOD/android/src/main/java/uniffi"
    ( cd "$CORE_DIR" && cargo ndk -t arm64-v8a -t armeabi-v7a -t x86_64 \
        -o "$MOD/android/src/main/jniLibs" build --release --features uniffi )
    gen_bindings kotlin "$MOD/android/src/main/java"
    echo "[ooi-build-native] android done -> jniLibs + uniffi/ooi_core/ooi_core.kt"
    ;;
  ios)
    rm -rf "$MOD/ios/generated"; rm -f "$MOD"/ios/*.a; rm -rf "$MOD"/ios/*.xcframework
    if [ "${EAS_BUILD_PROFILE:-}" = "simulator" ]; then
      # The simulator slice can be x86_64 (Intel worker) or arm64 -- build a UNIVERSAL sim lib so either links.
      echo "[ooi-build-native] ios simulator: universal libooi_core.a (arm64-sim + x86_64-sim)"
      rustup target add aarch64-apple-ios-sim x86_64-apple-ios
      ( cd "$CORE_DIR" && cargo build --release --target aarch64-apple-ios-sim --features uniffi )
      ( cd "$CORE_DIR" && cargo build --release --target x86_64-apple-ios --features uniffi )
      lipo -create \
        "$CORE_DIR/target/aarch64-apple-ios-sim/release/libooi_core.a" \
        "$CORE_DIR/target/x86_64-apple-ios/release/libooi_core.a" \
        -output "$MOD/ios/libooi_core.a"
    else
      echo "[ooi-build-native] ios device: libooi_core.a (arm64)"
      rustup target add aarch64-apple-ios
      ( cd "$CORE_DIR" && cargo build --release --target aarch64-apple-ios --features uniffi )
      cp "$CORE_DIR/target/aarch64-apple-ios/release/libooi_core.a" "$MOD/ios/libooi_core.a"
    fi
    gen_bindings swift "$MOD/ios/generated"
    # SWIFT_INCLUDE_PATHS (podspec) finds the FFI Clang module from module.modulemap so `import ooi_coreFFI`
    # resolves; vendored_libraries (podspec) links libooi_core.a.
    mv "$MOD/ios/generated/ooi_coreFFI.modulemap" "$MOD/ios/generated/module.modulemap"
    echo "[ooi-build-native] ios done -> libooi_core.a + generated/{ooi_core.swift,ooi_coreFFI.h,module.modulemap}"
    ;;
  *)
    echo "[ooi-build-native] ERROR: unknown platform '$PLATFORM' (pass ios|android or set EAS_BUILD_PLATFORM)" >&2
    exit 1
    ;;
esac
