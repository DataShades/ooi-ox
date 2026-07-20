//! OaOooa shared conformance core.
//!
//! Pure-Rust ports of the deterministic, freeze-safe OOI readout functions a participant node localises:
//! the **seed-anchor fold** (the "2 locks 1") and the **CX moment-seal** -- byte-exact with the FROZEN Python
//! core (`daemon/federation.py`, `daemon/cx_phaselock.py`). One source compiles to WASM (web + tests) and to
//! native libs (iOS/Android); see `ooi_oaooa/TOOLCHAIN.md`.
//!
//! **Conformance is the contract:** every function here must reproduce its vector in
//! `../conformance/vectors.json` (run `cargo test`) -- including the VDF grounding (`federation.present` /
//! `causal_alu.resolve_admitted`), a byte-exact port of the FROZEN holographic substrate (below).

use hmac::{Hmac, Mac};
use sha2::{Digest, Sha256};

type HmacSha256 = Hmac<Sha256>;

/// WASM bindings (`--features wasm`) -- thin `#[wasm_bindgen]` wrappers so the same source runs in JS.
#[cfg(feature = "wasm")]
mod wasm;

// Native bindings (`--features uniffi`) -- `#[uniffi::export]` wrappers (src/ffi.rs) for Swift/Kotlin.
#[cfg(feature = "uniffi")]
uniffi::setup_scaffolding!("ooi_core");
#[cfg(feature = "uniffi")]
mod ffi;

fn sha256_hex(input: &str) -> String {
    hex::encode(Sha256::digest(input.as_bytes()))
}

/// SHA-256 of raw bytes -> the 32 raw digest bytes (the substrate ratchet works on bytes, not hex).
fn sha256_bytes(input: &[u8]) -> [u8; 32] {
    let mut out = [0u8; 32];
    out.copy_from_slice(&Sha256::digest(input));
    out
}

/// `HMAC-SHA256(key, msg)` as lowercase hex -- matches `cx_phaselock._hmac` (the key is used raw).
fn hmac_hex(key: &str, msg: &str) -> String {
    let mut mac = HmacSha256::new_from_slice(key.as_bytes()).expect("HMAC takes a key of any length");
    mac.update(msg.as_bytes());
    hex::encode(mac.finalize().into_bytes())
}

/// String equality -- the boolean value a constant-time compare yields. A timing-safe compare is a security
/// hardening follow-up; the *conformance value* is the equality.
fn eq(a: &str, b: &str) -> bool {
    a == b
}

// ── federation: identity + the seed-anchor fold ──────────────────────────────

/// `federation.node_id_of` -- `sha256("ooi-node|"+seed)[:16]`.
pub fn node_id_of(seed: &str) -> String {
    sha256_hex(&format!("ooi-node|{seed}"))[..16].to_string()
}

/// `federation.seed_grant` -- `HMAC("ooi-root|"+root_seed, "{node_id}|seed-anchor|{epoch}")[:32]`.
pub fn seed_grant(root_seed: &str, node_id: &str, epoch: i64) -> String {
    hmac_hex(&format!("ooi-root|{root_seed}"), &format!("{node_id}|seed-anchor|{epoch}"))[..32].to_string()
}

/// `federation.anchored_seed` -- `sha256("{grant}|{local_seed}")` (full 64 hex). The node folds the root's
/// grant into its local seed; the root never sees the local seed.
pub fn anchored_seed(grant: &str, local_seed: &str) -> String {
    sha256_hex(&format!("{grant}|{local_seed}"))
}

/// `federation.anchor_commitment` -- `sha256("ooi-anchor|"+anchored)[:24]`.
pub fn anchor_commitment(anchored: &str) -> String {
    sha256_hex(&format!("ooi-anchor|{anchored}"))[..24].to_string()
}

/// `federation.anchor_proof` -- `sha256("{grant}|{commitment}")[:24]`.
pub fn anchor_proof(grant: &str, commitment: &str) -> String {
    sha256_hex(&format!("{grant}|{commitment}"))[..24].to_string()
}

/// `federation.verify_anchor` -- re-mint the grant, recompute the proof, compare.
pub fn verify_anchor(root_seed: &str, node_id: &str, epoch: i64, commitment: &str, proof: &str) -> bool {
    let g = seed_grant(root_seed, node_id, epoch);
    eq(&anchor_proof(&g, commitment), proof)
}

// ── cx: the persona id + the moment-seal ─────────────────────────────────────

/// `cx_phaselock.persona_id` -- `"cxp-" + sha256("cx-persona|"+seed)[:28]`.
pub fn persona_id(seed: &str) -> String {
    format!("cxp-{}", &sha256_hex(&format!("cx-persona|{seed}"))[..28])
}

/// `cx_phaselock.moment_grant` (MINT) -- `HMAC(exp_seed, "cx-moment|{persona}|{moment}|{area}|{commitment}")`.
pub fn moment_grant(exp_seed: &str, persona: &str, moment: &str, area: &str, commitment: &str) -> String {
    hmac_hex(exp_seed, &format!("cx-moment|{persona}|{moment}|{area}|{commitment}"))
}

/// `cx_phaselock.moment_key` (FOLD) -- `HMAC(persona_seed, "cx-fold|"+grant)`. Needs BOTH the grant and the
/// persona's local seed -- the "2 locks 1"; the seed never leaves the device.
pub fn moment_key(grant: &str, persona_seed: &str) -> String {
    hmac_hex(persona_seed, &format!("cx-fold|{grant}"))
}

/// `cx_phaselock.seal_moment` (SEAL) -- `HMAC(moment_key, "cx-seal|{persona}|{version}|{area}|{commitment}")`.
/// The public checksum (the signal posted to mldata).
pub fn seal_moment(moment_key_hex: &str, commitment: &str, area: &str, version: &str, persona: &str) -> String {
    hmac_hex(moment_key_hex, &format!("cx-seal|{persona}|{version}|{area}|{commitment}"))
}

/// `cx_phaselock.verify_moment` -- re-seal from a revealed (commitment + moment-key) and compare.
pub fn verify_moment(checksum: &str, moment_key_hex: &str, commitment: &str, area: &str, version: &str,
                     persona: &str) -> bool {
    eq(&seal_moment(moment_key_hex, commitment, area, version, persona), checksum)
}

// ── grounding, layer 1: the literal claim address (pure SHA) ─────────────────

/// `causal_alu.literal_claim(value).address` -- `sha256("literal::{value}")[:12]`. The address a bare value
/// enters the claim layer with, before the VDF grows it.
pub fn literal_claim_address(value: i64) -> String {
    sha256_hex(&format!("literal::{value}"))[..12].to_string()
}

// ── grounding -- the holographic substrate (NodeMatrix + HolographicEnvelope + drag) ─────────
// Byte-exact port of the FROZEN `crypto_core` substrate that drives `causal_alu`'s VDF grounding
// (`engine="causal_set"`, `OOI_VDF_MODE=inline`). KEY INSIGHT: every `_Accumulator.absorb_unit` is
// identical -- it always ratchets `_UNIT_HARMONIC` with `delta=0` and feeds NO operand -- so the substrate
// state after K units is a pure function of K. The whole grounding chain therefore reduces to one
// primitive, `grow_witness(K)` (the 8x8 membrane_hash after K absorbs), plus SHA addressing on top.
// All deterministic: integer matrix ops + one f64 division (the H_d rupture check). The freeze holds --
// this only mirrors the frozen readout; it never changes it.

const GENESIS_FIRMWARE: [[i64; 21]; 4] = [
    [ 1, 41, 42, 13, 56, 23, 73,  9, 50, 48, 80, 16, 88, 72, 42,  9, 69, 80, 78, 56, 96],
    [11, 41, 59, 26, 53, 58, 97, 93, 23, 84, 62, 64, 33, 83, 27, 95,  2, 88, 41, 97, 16],
    [99, 13, 76, 63, 60, 51, 28, 84, 54, 65, 11, 52, 89, 44, 51, 36, 97, 71, 72, 96, 86],
    [69, 65, 87,  8, 96, 90, 24, 27, 88, 61,  8, 84,  5, 90, 37, 32, 65, 31, 24, 14, 10],
];

const GENESIS_PRESENT: [[i64; 6]; 6] = [
    [82, 74, 65, 71, 78, 69],
    [55, 48, 73, 66, 52, 81],
    [44, 67, 59, 88, 43, 76],
    [91, 62, 85, 57, 93, 49],
    [38, 74, 61, 77, 84, 56],
    [71, 83, 47, 92, 63, 88],
];

const GENESIS_MEMBRANE: [[i64; 8]; 8] = [
    [12,  7, 22,  3, 18, 31,  9, 14],
    [ 5, 28, 11, 19,  8, 25, 16,  4],
    [33,  2, 17, 27,  6, 13, 21, 37],
    [ 8, 15, 29,  4, 35, 10, 26, 11],
    [19,  9, 24, 14,  7, 32, 18,  3],
    [23, 36,  6, 20, 12, 27,  5, 16],
    [41,  8, 15, 30,  9, 22, 13, 28],
    [ 6, 11, 31, 18, 24,  4, 39, 10],
];

const H_D_SATURATION: f64 = 1.5;
const MASS_CAP: i64 = 4096;

/// `crypto_core.calculate_causal_set_drag` -- the length of the longest strictly-increasing run of the
/// 16 nibbles of the 64-bit matrix hash, mod 16, as a single UPPERCASE hex char ("0".."F").
fn causal_set_drag(matrix_hash: u64) -> String {
    let mut longest = 0i64;
    let mut run = 0i64;
    let mut prev: i64 = -1;
    for i in 0..16 {
        let v = ((matrix_hash >> (4 * i)) & 0xF) as i64;
        run = if v > prev { run + 1 } else { 1 };
        if run > longest {
            longest = run;
        }
        prev = v;
    }
    format!("{:X}", longest % 16)
}

/// The 4x21 TPU firmware cage (`crypto_core.NodeMatrix`).
struct NodeMatrix {
    firmware: [[i64; 21]; 4],
}

impl NodeMatrix {
    fn new() -> Self {
        NodeMatrix { firmware: GENESIS_FIRMWARE }
    }

    /// `int(sha256(concat decimal cells)[:16], 16)` -- the 64-bit matrix hash.
    fn get_hash(&self) -> u64 {
        let mut s = String::new();
        for row in &self.firmware {
            for c in row {
                s.push_str(&c.to_string());
            }
        }
        u64::from_str_radix(&sha256_hex(&s)[..16], 16).unwrap()
    }

    /// Chronovertical ratchet: instantiate the volatile 6x6 buffer from `harmonic`+`drag`, mutate the
    /// 4x21 cage through the stride-5 cross-read, and return `(buf, drag_int)` for the envelope to absorb.
    fn ratchet(&mut self, harmonic: &[u8], drag_coefficient: &str) -> ([[i64; 6]; 6], i64) {
        let mut in1 = harmonic.to_vec();
        in1.extend_from_slice(drag_coefficient.as_bytes());
        let h1 = sha256_bytes(&in1);
        let mut in2 = vec![0x01u8];
        in2.extend_from_slice(harmonic);
        in2.extend_from_slice(drag_coefficient.as_bytes());
        let h2 = sha256_bytes(&in2);
        let mut raw36 = [0u8; 36];
        raw36[..32].copy_from_slice(&h1);
        raw36[32..].copy_from_slice(&h2[..4]);

        let mut buf = [[0i64; 6]; 6];
        for r in 0..6 {
            for c in 0..6 {
                buf[r][c] = raw36[r * 6 + c] as i64;
            }
        }
        let drag = i64::from_str_radix(drag_coefficient, 16).unwrap();
        for r in 0..4 {
            for c in 0..21 {
                let row_addr = ((r as i64 * 5 + drag) % 6) as usize;
                let col_addr = ((c as i64 * 5 + drag) % 6) as usize;
                let v_h = buf[row_addr][col_addr];
                let v_v = buf[col_addr][row_addr];
                self.firmware[r][c] = (self.firmware[r][c] * (v_h | 1) + v_v) % 100;
            }
        }
        (buf, drag)
    }
}

/// The 6x6->8x8 holographic exhaust tracker (`crypto_core.HolographicEnvelope`). The 5x5 anchor tier is
/// omitted: the grounding path never touches it (it only `absorb_exhaust` / `compute_hd` / `membrane_hash`).
struct HolographicEnvelope {
    present: [[i64; 6]; 6],
    membrane: [[i64; 8]; 8],
    hd_accumulator: f64,
}

impl HolographicEnvelope {
    fn new() -> Self {
        HolographicEnvelope {
            present: GENESIS_PRESENT,
            membrane: GENESIS_MEMBRANE,
            hd_accumulator: 0.0,
        }
    }

    fn absorb_exhaust(&mut self, exhaust: &[[i64; 6]; 6], drag: i64, delta: f64) {
        let blueshift_factor = (1.0 - delta / 15.0).min(2.5).max(0.5);
        // Phase C -- stride-5 update of the 6x6 Present Resolved Reality.
        for r in 0..6 {
            for c in 0..6 {
                let row_addr = ((r as i64 * 5 + drag) % 6) as usize;
                let col_addr = ((c as i64 * 5 + drag) % 6) as usize;
                let v_h = exhaust[row_addr][col_addr];
                let v_v = exhaust[col_addr][row_addr];
                self.present[r][c] = (self.present[r][c] * (v_h | 1) + v_v) % 100;
            }
        }
        // Phase D -- blueshift-modulated stride-7 projection onto the 8x8 Future Horizon.
        for r in 0..8 {
            for c in 0..8 {
                let row_addr = ((r as i64 * 7 + drag) % 6) as usize;
                let col_addr = ((c as i64 * 7 + drag) % 6) as usize;
                let v_h = exhaust[row_addr][col_addr];
                let v_v = exhaust[col_addr][row_addr];
                let scaled_v_v = (v_v as f64 * blueshift_factor) as i64; // Python int() truncates toward 0
                self.membrane[r][c] = (self.membrane[r][c] * (v_h | 1) + scaled_v_v) % 100;
            }
        }
        if delta < 0.0 {
            self.hd_accumulator = (self.hd_accumulator + delta.abs() / 75.0).min(1.0);
        } else if delta > 0.0 {
            self.hd_accumulator = (self.hd_accumulator - delta / 300.0).max(0.0);
        }
    }

    fn compute_hd(&self) -> f64 {
        let present_sum = self.present.iter().flatten().copied().sum::<i64>().max(1);
        let membrane_sum = self.membrane.iter().flatten().copied().sum::<i64>();
        let base_hd = (membrane_sum * 36) as f64 / (present_sum * 64) as f64;
        base_hd * (1.0 + 2.0 * self.hd_accumulator)
    }

    fn membrane_hash(&self) -> String {
        let mut s = String::new();
        for row in &self.membrane {
            for c in row {
                s.push_str(&c.to_string());
            }
        }
        sha256_hex(&s)[..16].to_string()
    }
}

/// The settle of a grown substate: the FDV re-arrival `witness` coordinate + whether it `ruptured`.
struct Settle {
    witness: Option<String>,
    ruptured: bool,
}

/// Grow `units` Unit-Interval Measures through a fresh substate and read its settle witness
/// (`causal_alu._Accumulator` + `_settle_witness`): the 8x8 `membrane_hash` after K identical absorbs,
/// the sheared membrane on rupture, or `None` for K=0 (a no-traversal settle is witness-light).
fn grow(units: i64) -> Settle {
    let units = units.max(0);
    let unit_harmonic = sha256_bytes(b"causal-set::unit-interval");
    let mut m = NodeMatrix::new();
    let mut env = HolographicEnvelope::new();
    let mut mass = 0i64;
    let mut ticks = 0i64;
    let mut ruptured = false;
    for _ in 0..units {
        let drag_str = causal_set_drag(m.get_hash());
        let (exhaust, drag_int) = m.ratchet(&unit_harmonic, &drag_str);
        env.absorb_exhaust(&exhaust, drag_int, 0.0);
        ticks += 1;
        mass += 1;
        if mass >= MASS_CAP || env.compute_hd() >= H_D_SATURATION {
            ruptured = true;
            break;
        }
    }
    let witness = if ruptured || ticks >= 1 {
        Some(env.membrane_hash()) // sheared (rupture) or agreement (>=1 tick) coordinate
    } else {
        None // K=0: witness-light
    };
    Settle { witness, ruptured }
}

/// `causal_alu.potentiate(literal N).witness` -- grow N units, read the settle witness (a literal has no
/// operand lineage, so the witness is the bare grown coordinate; `None` for N=0).
pub fn potentiate_witness(value: i64) -> Option<String> {
    grow(value).witness
}

/// The ADD/MUL result the substate counts by absorbing the operands as unit-interval mass (operands are
/// clamped to >=0; MUL annihilates on any 0). The *count* of absorbs equals the result, so the witness is
/// `grow(result)` -- the result is read from the physics, never computed as a+b / a*b at the readout layer.
fn arith_result(operator: &str, operands: &[i64]) -> i64 {
    let counts: Vec<i64> = operands.iter().map(|v| (*v).max(0)).collect();
    match operator {
        "ADD" => counts.iter().sum(),
        "MUL" => {
            if counts.is_empty() {
                0
            } else {
                counts.iter().product()
            }
        }
        _ => panic!("unsupported arithmetic operator '{operator}'"),
    }
}

/// `causal_alu.resolve(ADD|MUL, operands)` -- the `{operator, operands, regime, result, remainder, witness}`
/// the conformance vector captures. (`regime`/`result` reflect rupture only past `MASS_CAP`; the grounding
/// vectors never rupture at delta=0, so the resolved regime is the coherent "unit".)
#[cfg_attr(any(feature = "wasm", feature = "uniffi"), derive(serde::Serialize))]
pub struct Resolved {
    pub operator: String,
    pub operands: Vec<i64>,
    pub regime: String,
    pub result: i64,
    pub remainder: i64,
    pub witness: Option<String>,
}

pub fn resolve_arith(operator: &str, operands: &[i64]) -> Resolved {
    let result = arith_result(operator, operands);
    let settle = grow(result);
    Resolved {
        operator: operator.to_string(),
        operands: operands.to_vec(),
        regime: if settle.ruptured { "quadratic" } else { "unit" }.to_string(),
        result,
        remainder: 0,
        witness: settle.witness,
    }
}

/// Confine a horizon witness by the operand claim-addresses (`causal_alu._confine`): `None` stays `None`.
fn confine(horizon: &Option<String>, operand_addrs: &[String]) -> Option<String> {
    horizon
        .as_ref()
        .map(|h| sha256_hex(&format!("{h}|{}", operand_addrs.join("|")))[..16].to_string())
}

/// The operation's intrinsic claim address (`causal_alu._claim_address`): binds operator, operand
/// lineage, result/remainder and the confined witness.
fn claim_address(operator: &str, operand_addrs: &[String], result: i64, remainder: i64,
                 witness: &Option<String>) -> String {
    let w = witness.as_deref().unwrap_or("");
    sha256_hex(&format!("{operator}|{}|{result}|{remainder}|{w}", operand_addrs.join("|")))[..12].to_string()
}

/// `federation.present(operator, operands)` -- the localised VDF grounding a node presents to the root:
/// `{operator, operands, address, state, witness, value}`. Mirrors `resolve_admitted` (grow each operand
/// to an admissible *state*, then `claim`): the operand witnesses are discarded, so the grounding is the
/// resolve witness confined by the literal operand addresses, then the bound claim address.
#[cfg_attr(any(feature = "wasm", feature = "uniffi"), derive(serde::Serialize))]
pub struct Grounding {
    pub operator: String,
    pub operands: Vec<i64>,
    pub address: String,
    pub state: String,
    pub witness: Option<String>,
    pub value: i64,
}

pub fn present(operator: &str, operands: &[i64]) -> Grounding {
    let result = arith_result(operator, operands);
    let bare_witness = grow(result).witness; // the resolve() horizon witness
    let operand_addrs: Vec<String> = operands.iter().map(|v| literal_claim_address(*v)).collect();
    let confined = confine(&bare_witness, &operand_addrs);
    let address = claim_address(operator, &operand_addrs, result, 0, &confined);
    Grounding {
        operator: operator.to_string(),
        operands: operands.to_vec(),
        address,
        state: "state".to_string(), // resolve_admitted grows every operand, so the result is admitted
        witness: confined,
        value: result,
    }
}

/// `federation.verify_grounding` -- the root re-resolves the declared work and checks the address
/// re-arrives (deterministic). A tampered address no longer matches.
pub fn verify_grounding(operator: &str, operands: &[i64], address: &str) -> bool {
    present(operator, operands).address == address
}
