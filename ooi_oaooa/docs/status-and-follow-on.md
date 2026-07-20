# OaOooa — status + follow-on (the conformance core & the VDF-grounding port)

**Purpose.** The handoff for the next contributor (or session) on the OaOooa shared core. It records what is
built and conformance-tested, the exact remaining work (the holographic-substrate port), and how to pick it up
— **layer by layer, against golden fixtures**. Read alongside [`../DESIGN.md`](../DESIGN.md) (the plan) and
[`../TOOLCHAIN.md`](../TOOLCHAIN.md) (the Rust + WASM setup).

## 1. Where it stands (commit `bd2009e`)

- **Plan + toolchain:** `DESIGN.md` (the local-node design, the referential modes, the conformance core),
  `TOOLCHAIN.md` (Rust → WASM + native, Windows-first, iOS via EAS).
- **The server-side gate:** `ooi_network/daemon/conformance.py` emits **29 golden vectors** →
  [`../conformance/vectors.json`](../conformance/vectors.json); the determinism regression is
  `ooi_network/tests/test_conformance_vectors.py` (`python -m daemon.conformance generate|verify`).
- **The Rust core** ([`../core/`](../core/)) reproduces **29 / 29** byte-exact (`cargo test` green — the
  holographic-substrate port is complete as of 2026-06-27):
  - the **seed-anchor fold** (`node_id_of`, `seed_grant`, `anchored_seed`, `anchor_commitment`,
    `anchor_proof`, `verify_anchor`) + the **CX moment-seal** (`persona_id`, `moment_grant`, `moment_key`,
    `seal_moment`, `verify_moment`) — **13**;
  - **grounding layer 1**, the literal claim address (`literal_claim_address`) — **4**.

## 2. The holographic-substrate port (12 vectors) — DONE (2026-06-27)

> **Complete.** The substrate below is ported in [`../core/src/lib.rs`](../core/src/lib.rs) and verified
> byte-exact (`cargo test`, 29/29). This section is retained as the record of *what* was ported and *how* it
> decomposes. The key simplification found in the port: every `_Accumulator.absorb_unit` is identical
> (`_UNIT_HARMONIC`, `delta=0`, no operand), so the substrate state after K units is a pure function of K —
> the whole chain reduces to one `grow(K)` primitive (membrane_hash after K absorbs) + SHA addressing.


The VDF grounding (`federation.present` → `causal_alu.resolve_admitted`) needs a **byte-exact** Rust port of the
**frozen** substrate. It is deterministic (all SHA-256 + integer matrix ops, no randomness) — so it is
portable — but it is the most precision-critical work in the project: one mismatch fails every grounding vector.

**The dependency chain** (read these; line numbers are starting points, verify against the source):

| symbol | file | what it does |
|---|---|---|
| `NodeMatrix` | `crypto_core.py:462` | `derive_target`, `get_hash`, `ratchet(harmonic, drag)` — the 4×21 cage |
| `HolographicEnvelope` | `crypto_core.py:700` | `absorb_exhaust`, `compute_hd`, `membrane_hash` (the 5×5→6×6→8×8 exhaust tracker; `membrane_hash` = SHA-256 of the 8×8) |
| `calculate_drag_coefficient` | `crypto_core.py` | the per-tick drag (the VDF; `engine="causal_set"`) |
| `_Accumulator` | `causal_alu.py:224` | `absorb_unit` drives matrix+envelope; `mass`, rupture (`mass ≥ _MASS_CAP` or `compute_hd ≥ H_D_SATURATION`) |
| `_resolve_arith` | `causal_alu.py:255` | ADD concatenates unit streams; MUL compounds nested groups |
| `potentiate` | `causal_alu.py:511` | grow a literal by absorbing N units → settles a `membrane_hash` witness |
| `claim` / `_claim_address` / `_confine` | `causal_alu.py:483/475/466` | the SHA addressing on top (easy) |
| `resolve_admitted` / `federation.present` | `causal_alu.py:538` / `federation.py:38` | the wrap → `{operator, operands, address, state, witness, value}` |

Also note the constants in `causal_alu.py`: `_UNIT_HARMONIC`, `_MASS_DELTA`, `_MASS_CAP`, `H_D_SATURATION`.

## 3. The layered targets (verify one layer at a time)

The fixtures in `vectors.json` decompose the port so each layer is independently checkable:

| layer | vectors (in `vectors.json`) | port |
|---|---|---|
| 1 · literal address | `causal_alu.literal_claim(N).address` (4) | **DONE** (`literal_claim_address`, SHA) |
| 2 · potentiate **witness** | `causal_alu.potentiate(literal N).witness` (6) | `NodeMatrix` + `HolographicEnvelope` + drag + `_Accumulator` |
| 3 · resolve | `causal_alu.resolve(MUL/ADD,...)` (2) | `_resolve_arith` on top of layer 2 |
| 4 · present | `federation.present(MUL/ADD)` (2) + `verify_grounding` (2) | `claim`/`_claim_address`/`_confine` + the wrap |

**Recommended order — start with layer 2.** It is the whole substrate. Get `potentiate(literal 1).witness` to
match first (that is *one* `absorb_unit` → `membrane_hash`), then `3, 4, 11, 12`. Once layer 2 matches, layers
3–4 are arithmetic + SHA on top. Final targets to confirm: `present(MUL,[3,4])` → address `daa3710a27c7`,
witness `2da7f237f2d5ed77`, value `12`; `present(ADD,[5,6])` → address `7c0f19c920ec`, witness
`fc026ce8bc54154e`, value `11`.

## 4. How to pick it up

1. Read `crypto_core.py` `NodeMatrix` + `HolographicEnvelope` + `calculate_drag_coefficient` in full (+ the
   `causal_alu.py` constants above).
2. Port into `ooi_oaooa/core/src/` (suggest a `substrate.rs` module: `NodeMatrix`, `HolographicEnvelope`, the
   drag, the accumulator).
3. Add cases to `core/tests/conformance.rs` for each layer; run `cargo test` (cargo on Windows:
   `C:/Users/<you>/.cargo/bin/cargo.exe` if not on PATH).
4. If the server vectors change, regenerate: `python -m daemon.conformance generate`; the server regression is
   `python ooi_network/tests/test_conformance_vectors.py`.
5. Setup details (rustup, targets, wasm-pack, NDK, uniffi): `../TOOLCHAIN.md`.

## 5. After the core is conformant (29 / 29)

- **Build targets:** `wasm-pack` (web + tests), `cargo-ndk` (Android), `uniffi` → the Expo native module —
  `TOOLCHAIN.md`.
- **The connectivity MVP** (`DESIGN.md` §10 · A — the formal-chat onboarding) can proceed **in parallel**; it
  does not depend on the core.

## 6. The invariant (do not break this)

The server `crypto_core` stays **FROZEN**. The client port must **match** it — the vectors are the contract.
Never "fix" a mismatch by changing the server. A drift on *either* side (the Rust `cargo test` or
`python -m daemon.conformance verify`) is a conformance failure, and the freeze invariant is exactly what keeps
the two in lockstep so a participant's local act stays witness-verifiable on `dev` and shareable P2P.
