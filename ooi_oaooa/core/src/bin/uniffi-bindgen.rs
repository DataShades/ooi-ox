//! The uniffi-bindgen CLI, pinned to this crate's uniffi version (the recommended "library mode" setup).
//! Build/run only with `--features uniffi`:
//!   cargo run --features uniffi --bin uniffi-bindgen -- generate --library <cdylib> --language kotlin ...
fn main() {
    uniffi::uniffi_bindgen_main()
}
