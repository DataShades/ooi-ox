// The jurisdiction roster (LM-1 R1 -- docs/oaooa-jurisdiction-sync-and-modules-design.md §1).
// =================================================================================================
// The persona's jurisdiction is a SMALL, chosen set: the domicile (this device) + the OX and SX
// nodes they elect + the personas of interest. The Observatory is the selection membrane -- the
// ingress is CHOSEN, never broadcast. Small-world, not scale-free: few strong local links,
// locally verified.
//
// THE TWO-STAGE DIODE (sealed LM1-S1 -- zero egress before the connect act):
//   stage 0  CLOSED        -- a node on the roster is known, nothing crosses (connectedAt: null)
//   stage 1  THE CONNECT ACT -- explicit, per-node, revocable; opens PULL-ONLY sync (a pull is
//                             still egress -- it stays behind the act)
//   stage 2  THE GROUNDING ACT -- the witnessed opt-in (C2; present -> attest -> confirm)
//
// Pure module -- no react-native imports (tsx-testable); persistence lives in jurisdiction-store.

export type NodeKind = 'ox' | 'sx';

export interface NodeEntry {
  url: string;               // normalized: no trailing slash
  kind: NodeKind;
  addedAt: number;           // epoch ms -- when the persona put it on the roster
  connectedAt: number | null; // epoch ms of THE CONNECT ACT; null = CLOSED (stage 0)
}

export interface Roster {
  domicile: 'this-device';   // stage-less: the self-referential interior never crosses a wire
  nodes: NodeEntry[];
  personasOfInterest: string[]; // persona_ids whose SX reads the sync pulls (chosen ingress)
}

export const normalizeUrl = (url: string): string => url.trim().replace(/\/+$/, '');

// The v0 defaults: the two live nodes, BOTH CLOSED -- the diode opens only by the act.
export function defaultRoster(now: number): Roster {
  return {
    domicile: 'this-device',
    nodes: [
      { url: 'https://dev.opendata.ai', kind: 'ox', addedAt: now, connectedAt: null },
      { url: 'https://dev.opendata.ly', kind: 'sx', addedAt: now, connectedAt: null },
    ],
    personasOfInterest: [],
  };
}

export function addNode(r: Roster, url: string, kind: NodeKind, now: number): Roster {
  const u = normalizeUrl(url);
  if (!u || r.nodes.some((n) => n.url === u)) return r;
  return { ...r, nodes: [...r.nodes, { url: u, kind, addedAt: now, connectedAt: null }] };
}

export function removeNode(r: Roster, url: string): Roster {
  const u = normalizeUrl(url);
  return { ...r, nodes: r.nodes.filter((n) => n.url !== u) };
}

// THE CONNECT ACT -- explicit and per-node; nothing is connected by default.
export function connectNode(r: Roster, url: string, now: number): Roster {
  const u = normalizeUrl(url);
  return { ...r, nodes: r.nodes.map((n) => (n.url === u ? { ...n, connectedAt: now } : n)) };
}

// Revocation closes the diode again -- the act is never a standing rule.
export function revokeNode(r: Roster, url: string): Roster {
  const u = normalizeUrl(url);
  return { ...r, nodes: r.nodes.map((n) => (n.url === u ? { ...n, connectedAt: null } : n)) };
}

// THE DIODE predicate: may anything at all cross toward this node?
export const canEgress = (r: Roster, url: string): boolean =>
  r.nodes.some((n) => n.url === normalizeUrl(url) && n.connectedAt != null);

export const connectedNodes = (r: Roster): NodeEntry[] =>
  r.nodes.filter((n) => n.connectedAt != null);

export function addPersonaOfInterest(r: Roster, personaId: string): Roster {
  const id = personaId.trim();
  if (!id || r.personasOfInterest.includes(id)) return r;
  return { ...r, personasOfInterest: [...r.personasOfInterest, id] };
}

export function removePersonaOfInterest(r: Roster, personaId: string): Roster {
  return { ...r, personasOfInterest: r.personasOfInterest.filter((p) => p !== personaId) };
}

// Fail-safe parse for the store: anything malformed yields null (the caller falls back to the
// default roster -- corrupt state must not silently open a connection).
export function parseRoster(raw: string): Roster | null {
  try {
    const r = JSON.parse(raw);
    if (!r || r.domicile !== 'this-device' || !Array.isArray(r.nodes)
        || !Array.isArray(r.personasOfInterest)) return null;
    for (const n of r.nodes) {
      if (typeof n?.url !== 'string' || (n.kind !== 'ox' && n.kind !== 'sx')) return null;
      if (typeof n.addedAt !== 'number') return null;
      if (n.connectedAt !== null && typeof n.connectedAt !== 'number') return null;
    }
    if (r.personasOfInterest.some((p: unknown) => typeof p !== 'string')) return null;
    return r as Roster;
  } catch {
    return null;
  }
}
