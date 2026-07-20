// A node-side smoke test of the TS handshake client -- the analog of bin/ooi-federate.py.
//
// Runs register() against a root and prints the step trace. present() (the VDF) is native-only, so from Node
// the trace runs up to the grounding step -- which still exercises identity + the seed-anchor fold + live
// /federation/* connectivity against the real root. NOT a device identity (uses a fixed demo seed).
//
//   npx tsx tools/handshake.ts [rootBaseUrl]

import { register } from '../lib/federation';
import { nodeIdOf } from '../lib/core';

const base = process.argv[2] ?? process.env.EXPO_PUBLIC_OOI_BASE ?? 'https://dev.opendata.ai';
const seed = 'oaooa-demo-node-seed';

(async () => {
  console.log(`node ${nodeIdOf(seed)}  ->  root ${base}`);
  const r = await register(base, seed);
  for (const s of r.steps) console.log(`  ${s.ok ? '✓' : '⏳'} ${s.name} -- ${s.detail}`);
  console.log(`anchored=${r.anchored}  ${r.reason}`);
})();
