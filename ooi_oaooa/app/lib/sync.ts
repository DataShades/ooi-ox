// The jurisdiction sync engine (LM-1 R1 -- docs/oaooa-jurisdiction-sync-and-modules-design.md §1).
// =================================================================================================
// Pull-based, per-node, with the cache + stale-fallback semantics mirrored from
// ooi_social/ingest.py (the same design, client side): a successful pull refreshes the cache; a
// failed pull serves the last good read STALE -- and staleness is always VISIBLE ("as of <when>"
// -- the accord never asserts an unwitnessed present). Nothing here writes to a node: sync is
// stage-1 (pull-only), behind THE CONNECT ACT.
//
// THE DIODE, sealed LM1-S1: zero egress before the connect act. syncAll() skips CLOSED nodes and
// syncNode() refuses them outright (defense in depth) -- the `egress` counter on the report is
// the instrument: it counts every network attempt actually made.
//
// Pure module -- dependencies are INJECTED ({kv, fetchFn, now}) so the engine runs identically
// under the app (AsyncStorage + fetch) and the tsx test runner (fakes).

import type { NodeEntry, Roster } from './roster';
import { connectedNodes } from './roster';

export interface KV {
  get(key: string): Promise<string | null>;
  set(key: string, value: string): Promise<void>;
}

export interface SyncDeps {
  kv: KV;
  fetchFn: (url: string) => Promise<{ ok: boolean; status: number; text(): Promise<string> }>;
  now: () => number;
}

export interface PullResult {
  path: string;
  ok: boolean;        // a usable body exists (fresh or stale)
  stale: boolean;     // true when the body is the cached fallback, not this pull
  asOf: number | null; // epoch ms the body was actually fetched -- the honest "as of when"
  error?: string;
}

export interface NodeSyncReport {
  url: string;
  kind: NodeEntry['kind'];
  pulls: PullResult[];
}

export interface SyncReport {
  startedAt: number;
  reports: NodeSyncReport[];
  egress: number;           // network attempts actually made -- the diode's instrument
  skippedClosed: string[];  // roster nodes the diode kept closed
}

const CACHE_PREFIX = 'ooi_sync_cache_v1';
export const cacheKey = (url: string, path: string): string => `${CACHE_PREFIX}:${url}:${path}`;

interface CacheEntry { body: string; fetchedAt: number }

export async function readCached(kv: KV, url: string, path: string): Promise<CacheEntry | null> {
  const raw = await kv.get(cacheKey(url, path));
  if (!raw) return null;
  try {
    const e = JSON.parse(raw);
    if (typeof e?.body === 'string' && typeof e?.fetchedAt === 'number') return e as CacheEntry;
  } catch { /* corrupt cache reads as absent */ }
  return null;
}

export async function readCachedJson<T>(kv: KV, url: string, path: string):
    Promise<{ data: T; asOf: number } | null> {
  const e = await readCached(kv, url, path);
  if (!e) return null;
  try { return { data: JSON.parse(e.body) as T, asOf: e.fetchedAt }; }
  catch { return null; }
}

// The per-kind pull sets -- the surfaces that establish the local dynamics.
//   SX: the accord registry + the node's status; plus each chosen persona's full read.
//   OX: the trust network's nodes + the live experiments.
export function pullPaths(kind: NodeEntry['kind'], personasOfInterest: string[]): string[] {
  if (kind === 'sx') {
    return ['/sx/status', '/sx/registry',
            ...personasOfInterest.map((p) => `/sx/persona/${encodeURIComponent(p)}`)];
  }
  return ['/federation/nodes', '/experiments'];
}

async function pullOne(node: NodeEntry, path: string, deps: SyncDeps,
                       count: { egress: number }): Promise<PullResult> {
  try {
    count.egress += 1;
    const res = await deps.fetchFn(node.url + path);
    const body = await res.text();
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const fetchedAt = deps.now();
    await deps.kv.set(cacheKey(node.url, path), JSON.stringify({ body, fetchedAt }));
    return { path, ok: true, stale: false, asOf: fetchedAt };
  } catch (e: any) {
    const error = String(e?.message ?? e);
    const cached = await readCached(deps.kv, node.url, path);
    if (cached) return { path, ok: true, stale: true, asOf: cached.fetchedAt, error };
    return { path, ok: false, stale: false, asOf: null, error };
  }
}

// Sync ONE node -- refuses a CLOSED node before any network attempt (the diode, in depth).
export async function syncNode(node: NodeEntry, personasOfInterest: string[], deps: SyncDeps,
                               count: { egress: number } = { egress: 0 }):
    Promise<NodeSyncReport> {
  if (node.connectedAt == null) {
    return { url: node.url, kind: node.kind,
             pulls: [{ path: '', ok: false, stale: false, asOf: null,
                       error: 'the diode is closed -- no egress before the connect act' }] };
  }
  const pulls: PullResult[] = [];
  for (const path of pullPaths(node.kind, personasOfInterest)) {
    pulls.push(await pullOne(node, path, deps, count));
  }
  return { url: node.url, kind: node.kind, pulls };
}

// Sync the whole jurisdiction: only nodes with a standing connect act are approached.
export async function syncAll(roster: Roster, deps: SyncDeps): Promise<SyncReport> {
  const count = { egress: 0 };
  const open = connectedNodes(roster);
  const openUrls = new Set(open.map((n) => n.url));
  const reports: NodeSyncReport[] = [];
  for (const node of open) {
    reports.push(await syncNode(node, roster.personasOfInterest, deps, count));
  }
  const report: SyncReport = {
    startedAt: deps.now(),
    reports,
    egress: count.egress,
    skippedClosed: roster.nodes.filter((n) => !openUrls.has(n.url)).map((n) => n.url),
  };
  await deps.kv.set('ooi_sync_last_v1', JSON.stringify(report));
  return report;
}

export async function lastSyncReport(kv: KV): Promise<SyncReport | null> {
  const raw = await kv.get('ooi_sync_last_v1');
  if (!raw) return null;
  try { return JSON.parse(raw) as SyncReport; } catch { return null; }
}
