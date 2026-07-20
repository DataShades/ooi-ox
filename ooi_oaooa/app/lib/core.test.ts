// Client-side conformance check (the seed-anchor + identity half).
// =================================================================================================
// The TS core reproduces the SAME golden vectors as the Rust core / the frozen Python
// (../../conformance/vectors.json). This is the client mirror for the pure SHA-256 / HMAC functions; the VDF
// grounding (present/resolve) is native-only and is covered by `cargo test` + the WASM/Node test, not here.
//
//   Run from ooi_oaooa/app:  npx tsx lib/core.test.ts

import { readFileSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import * as core from './core';

const here = dirname(fileURLToPath(import.meta.url));
const doc = JSON.parse(readFileSync(join(here, '../../conformance/vectors.json'), 'utf8'));
const want: Record<string, unknown> = Object.fromEntries(doc.cases.map((c: any) => [c.name, c.out]));

// Fixed inputs -- MUST match daemon/conformance.py exactly.
const ROOT = 'OOI-CONFORMANCE-ROOT-SEED';
const NODE_SEED = 'oaooa-node-seed-001';
const LOCAL = 'participant-local-seed';

const nodeId = core.nodeIdOf(NODE_SEED);
const grant = core.seedGrant(ROOT, nodeId, 0);
const anchored = core.anchoredSeed(grant, LOCAL);
const commitment = core.anchorCommitment(anchored);
const proof = core.anchorProof(grant, commitment);

const got: [string, unknown][] = [
  ['federation.node_id_of(NODE_SEED)', nodeId],
  ['federation.seed_grant(ROOT,node_id,0)', grant],
  ['federation.anchored_seed(grant,LOCAL)', anchored],
  ['federation.anchor_commitment(anchored)', commitment],
  ['federation.anchor_proof(grant,commitment)', proof],
  ['federation.verify_anchor(...) is True', core.verifyAnchor(ROOT, nodeId, 0, commitment, proof)],
  ['federation.verify_anchor(bad proof) is False', core.verifyAnchor(ROOT, nodeId, 0, commitment, '00'.repeat(12))],
  ['causal_alu.literal_claim(3).address', core.literalClaimAddress(3)],
  ['causal_alu.literal_claim(4).address', core.literalClaimAddress(4)],
  ['causal_alu.literal_claim(5).address', core.literalClaimAddress(5)],
  ['causal_alu.literal_claim(6).address', core.literalClaimAddress(6)],
];

let fails = 0;
for (const [name, value] of got) {
  if (!(name in want)) { console.error(`MISSING vector: ${name}`); fails++; }
  else if (JSON.stringify(want[name]) !== JSON.stringify(value)) {
    console.error(`DRIFT ${name}\n  want: ${JSON.stringify(want[name])}\n  got:  ${JSON.stringify(value)}`);
    fails++;
  }
}

console.log(`TS core: reproduced ${got.length - fails}/${got.length} identity + seed-anchor vectors`);
if (fails) { console.error(`${fails} vector(s) drifted from the frozen core`); process.exit(1); }
console.log('TS core conformance: PASS (the VDF grounding is native-only — see cargo test / the WASM test)');
