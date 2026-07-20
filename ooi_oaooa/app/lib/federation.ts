// The node <-> root-SoA handshake (client side) -- ports daemon/federate_client.py.
//
//   identity -> GET /federation/root -> POST /federation/seed-grant -> fold the grant (anchor)
//   -> present() a local VDF PoW grounding -> POST /federation/attest -> POST /federation/confirm (the "ping").
//
// "2 locks 1": the node cannot certify itself; the root is the second arrival that locks it. The private seed
// never leaves the device -- only node_id + the seed-anchor commitment cross the wire. Returns a step-by-step
// trace so the UI shows real progress even when present() needs the (native-only) VDF core.

import * as core from './core';

export type Step = { name: string; ok: boolean; detail: string };
export type RegisterResult = {
  nodeId: string;
  steps: Step[];
  anchored: boolean | null; // true/false once confirmed; null if it stopped before grounding
  reason: string;
};

type Json = Record<string, any>;

async function call(base: string, method: string, path: string, body?: Json): Promise<Json> {
  const res = await fetch(base.replace(/\/+$/, '') + path, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let data: Json = {};
  if (text) {
    try { data = JSON.parse(text); }
    catch { throw new Error(`${method} ${path} -> non-JSON (HTTP ${res.status}); is /federation/* exposed?`); }
  }
  if (!res.ok) throw new Error(`${method} ${path} -> HTTP ${res.status}`);
  return data;
}

export async function register(base: string, nodeSeed: string, decay = 0.25): Promise<RegisterResult> {
  const steps: Step[] = [];
  const nodeId = core.nodeIdOf(nodeSeed);
  steps.push({ name: 'identity', ok: true, detail: `node ${nodeId}` });

  let anchored: boolean | null = null;
  let reason = '';
  try {
    const root = await call(base, 'GET', '/federation/root');
    if (!root.root_id) throw new Error('root returned no identity (is it on Alpha 12 with /federation/* exposed?)');
    steps.push({ name: 'root', ok: true, detail: `${root.root_id} · ${root.network ?? 'OOI'}` });

    const grant = (await call(base, 'POST', '/federation/seed-grant', { node_id: nodeId })).seed_grant;
    if (!grant) throw new Error('root did not issue a seed grant');
    steps.push({ name: 'seed-grant', ok: true, detail: 'minted by root' });

    const commitment = core.anchorCommitment(core.anchoredSeed(grant, nodeSeed));
    const proof = core.anchorProof(grant, commitment);
    steps.push({ name: 'anchor (2 locks 1)', ok: true, detail: `commitment ${commitment.slice(0, 12)}…` });

    if (!core.hasNativeCore()) {
      steps.push({
        name: 'present (VDF)',
        ok: false,
        detail: 'native core required — build a dev client (Android .so / iOS framework)',
      });
      return { nodeId, steps, anchored: null, reason: 'grounding pending the native VDF core' };
    }

    const grounding = core.present('MUL', core.operandsFor(nodeSeed));
    steps.push({ name: 'present (VDF)', ok: true, detail: `address ${grounding.address} · value ${grounding.value}` });

    const att = await call(base, 'POST', '/federation/attest', {
      node_id: nodeId,
      grounding,
      decay_coefficient: decay,
      seed_anchor: { commitment, proof },
    });
    if (!att.root_witness) throw new Error(`attest rejected (PoW or seed-anchor did not verify): ${JSON.stringify(att)}`);
    steps.push({ name: 'attest', ok: true, detail: 'witnessed + sealed by root' });

    const confirmed = await call(base, 'POST', '/federation/confirm', { node_id: nodeId, node_results: [] });
    anchored = !!confirmed.anchored;
    reason = confirmed.reason ?? '';
    steps.push({
      name: 'confirm (ping)',
      ok: anchored,
      detail: `anchored=${anchored} · trust=${confirmed.trust?.state ?? '?'} · seed_anchored=${confirmed.seed_anchored ?? '?'}`,
    });
  } catch (e: any) {
    steps.push({ name: 'error', ok: false, detail: String(e?.message ?? e) });
    reason = String(e?.message ?? e);
  }
  return { nodeId, steps, anchored, reason };
}
