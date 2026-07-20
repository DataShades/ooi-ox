// The OaOooa participant-node conformance core (client side).
// =================================================================================================
// Identity + the seed-anchor fold ("2 locks 1") are pure SHA-256 / HMAC -- ported here in TS and VERIFIED
// byte-exact against the SAME golden vectors the Rust core reproduces (conformance/vectors.json; see
// lib/core.test.ts). They are simple, standard hashes, so a conformance-CHECKED TS port is safe and lets the
// seed-anchor flow run anywhere (incl. Expo Go).
//
// The VDF grounding (`present`) is the FROZEN holographic substrate -- it is deliberately NOT re-implemented in
// TS (that is exactly the drift the conformance core exists to prevent). It comes from the native uniffi core
// module (the Android .so / iOS framework -- TOOLCHAIN.md S3/S5), registered at runtime via setNativeCore().
// Until a dev client wires that module in, present() throws and the handshake stops at the grounding step.

import { sha256 } from 'js-sha256';

const sha = (s: string): string => sha256(s);
const hmac = (key: string, msg: string): string =>
  (sha256 as unknown as { hmac: (k: string, m: string) => string }).hmac(key, msg);

// ── federation: identity + the seed-anchor fold ──────────────────────────────
export const nodeIdOf = (seed: string): string => sha(`ooi-node|${seed}`).slice(0, 16);

export const seedGrant = (rootSeed: string, nodeId: string, epoch = 0): string =>
  hmac(`ooi-root|${rootSeed}`, `${nodeId}|seed-anchor|${epoch}`).slice(0, 32);

export const anchoredSeed = (grant: string, localSeed: string): string => sha(`${grant}|${localSeed}`);

export const anchorCommitment = (anchored: string): string => sha(`ooi-anchor|${anchored}`).slice(0, 24);

export const anchorProof = (grant: string, commitment: string): string =>
  sha(`${grant}|${commitment}`).slice(0, 24);

export const verifyAnchor = (
  rootSeed: string, nodeId: string, epoch: number, commitment: string, proof: string,
): boolean => anchorProof(seedGrant(rootSeed, nodeId, epoch), commitment) === proof;

// ── grounding, layer 1: the literal claim address ────────────────────────────
export const literalClaimAddress = (value: number): string => sha(`literal::${value}`).slice(0, 12);

// A node-specific PoW: two operands in [1, 8] derived from the seed -- so each node does its own work,
// reproducibly, inside the 8x8 producible space (ports daemon/federate_client.operands_for; note >>8 in Python
// is floor(/256), which we must do explicitly because JS `>>` is 32-bit).
export const operandsFor = (nodeSeed: string): [number, number] => {
  const h = parseInt(sha(`ooi-pow|${nodeSeed}`).slice(0, 12), 16);
  return [(h % 8) + 1, (Math.floor(h / 256) % 8) + 1];
};

// ── the VDF grounding: native-only ───────────────────────────────────────────
export interface Grounding {
  operator: string;
  operands: number[];
  address: string;
  state: string;
  witness: string | null;
  value: number;
}

// The native uniffi core (the holographic substrate). A dev build registers an implementation; Expo Go has none.
export interface NativeCore {
  present(operator: string, operands: number[]): Grounding;
}

let nativeCore: NativeCore | null = null;
export const setNativeCore = (c: NativeCore | null): void => { nativeCore = c; };
export const hasNativeCore = (): boolean => nativeCore !== null;

// `federation.present` -- the localised VDF PoW grounding a node presents to the root. NEVER computed in TS;
// the result must be byte-exact with the frozen core, which only the native uniffi build guarantees.
export const present = (operator: string, operands: number[]): Grounding => {
  if (!nativeCore) {
    throw new Error(
      'present() requires the native uniffi core -- the VDF substrate is native-only. Build a dev client with ' +
      'the Android .so / iOS framework (TOOLCHAIN.md S3/S5); Expo Go cannot run it.',
    );
  }
  return nativeCore.present(operator, operands);
};
