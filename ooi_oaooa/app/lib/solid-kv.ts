// SolidPodKV -- [EXO] BOUNDARY / PROSPECTIVE (ooi_network/docs/solid-domicile-fit-design.md).
// =================================================================================================
// A pure TS adapter proving the KV seam (sync.ts) is satisfiable over Solid/LDP GET/PUT
// semantics: the domicile's persisted state can live in a persona's Solid pod -- CUSTODY, not
// integrity (the pod holds; the OOI witnesses). NOT wired into the app: no roster kind exists
// for a pod, and constructing this adapter IS downstream of the store act -- never construct it
// from defaults (pod writes are egress; the diode governs the store plane too, doc §6).
// Zero dependencies; no Expo APIs. The node seed is NEVER pod-resident.

import type { KV } from './sync';

// The minimal HTTP shape the adapter needs -- call-compatible with SyncDeps.fetchFn (the init
// parameter is optional), structurally satisfied by the global fetch. ONE injected function can
// serve both the sync engine's pulls and the adapter's writes, so all traffic is enumerable in
// a single log.
export interface HttpResponse { ok: boolean; status: number; text(): Promise<string> }
export type HttpFn = (url: string, init?: {
  method?: 'GET' | 'PUT';
  headers?: Record<string, string>;
  body?: string;
}) => Promise<HttpResponse>;

// ── the key encoding: tilde-hex, unreserved-only ────────────────────────────────────────────
// KV keys contain ':', '/', full URLs and (via encodeURIComponent upstream) literal '%'.
// Percent-encoding is rejected deliberately -- '%2F' inside path segments is the classic
// proxy-normalization hazard on real servers. Instead: [A-Za-z0-9._-] pass through literally;
// every other character emits '~' + two lowercase hex digits PER UTF-8 BYTE. Total, injective
// (literal chars are never '~' -- a prefix-free code), reversible, and the output stays inside
// RFC-3986 unreserved characters, never ends in '/', never contains '%'.

const LITERAL = /^[A-Za-z0-9._-]$/;

export function encodeKey(key: string): string {
  if (!key) throw new Error('empty key -- an empty leaf name would collide with the container');
  let out = '';
  for (const ch of key) {
    if (LITERAL.test(ch)) { out += ch; continue; }
    for (const byte of utf8Bytes(ch)) out += '~' + byte.toString(16).padStart(2, '0');
  }
  return out;
}

export function decodeKey(name: string): string {
  const bytes: number[] = [];
  const flush = (): string => {
    const s = utf8Decode(bytes);
    bytes.length = 0;
    return s;
  };
  let out = '';
  for (let i = 0; i < name.length; i++) {
    if (name[i] === '~') {
      const hex = name.slice(i + 1, i + 3);
      if (!/^[0-9a-f]{2}$/.test(hex)) throw new Error(`malformed escape at ${i}: ~${hex}`);
      bytes.push(parseInt(hex, 16));
      i += 2;
      continue;
    }
    if (bytes.length) out += flush();
    out += name[i];
  }
  if (bytes.length) out += flush();
  return out;
}

function utf8Bytes(ch: string): number[] {
  const cp = ch.codePointAt(0)!;
  if (cp < 0x80) return [cp];
  if (cp < 0x800) return [0xc0 | (cp >> 6), 0x80 | (cp & 0x3f)];
  if (cp < 0x10000) return [0xe0 | (cp >> 12), 0x80 | ((cp >> 6) & 0x3f), 0x80 | (cp & 0x3f)];
  return [0xf0 | (cp >> 18), 0x80 | ((cp >> 12) & 0x3f), 0x80 | ((cp >> 6) & 0x3f),
          0x80 | (cp & 0x3f)];
}

function utf8Decode(bytes: number[]): string {
  let out = '';
  for (let i = 0; i < bytes.length;) {
    const b = bytes[i];
    let cp: number;
    let n: number;
    if (b < 0x80) { cp = b; n = 1; }
    else if (b >= 0xc0 && b < 0xe0) { cp = b & 0x1f; n = 2; }
    else if (b >= 0xe0 && b < 0xf0) { cp = b & 0x0f; n = 3; }
    else { cp = b & 0x07; n = 4; }
    for (let j = 1; j < n; j++) cp = (cp << 6) | (bytes[i + j] & 0x3f);
    out += String.fromCodePoint(cp);
    i += n;
  }
  return out;
}

// ── the adapter ─────────────────────────────────────────────────────────────────────────────
// Layout is FLAT under one base container (default /ooi/kv/): the KV contract is opaque-key;
// a family-aware hierarchy would smuggle engine knowledge into the store. Values are opaque
// strings -- no RDF-ization (that would be rebuilding-ON, refused by doc §2). Semantics mirror
// AsyncStorage: missing = null, storage failure = rejection; corrupt-tolerance stays the
// ENGINE's property (readCached already reads garbage as absent).

export interface SolidKVConfig {
  podBase: string;      // e.g. https://pod.example -- the persona's pod origin
  container?: string;   // default '/ooi/kv/'
}

export function solidPodKV(http: HttpFn, cfg: SolidKVConfig): KV {
  const base = cfg.podBase.replace(/\/+$/, '');
  const container = cfg.container ?? '/ooi/kv/';
  const urlFor = (key: string): string => base + container + encodeKey(key);

  return {
    async get(key: string): Promise<string | null> {
      const res = await http(urlFor(key));
      if (res.status === 404) return null;
      if (!res.ok) throw new Error(`pod GET ${key} -> HTTP ${res.status}`);
      return res.text();
    },
    async set(key: string, value: string): Promise<void> {
      const res = await http(urlFor(key), {
        method: 'PUT',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: value,
      });
      if (!res.ok) throw new Error(`pod PUT ${key} -> HTTP ${res.status}`);
    },
  };
}

// ── the layered posture (doc §4.1, probe SPX-P5) ────────────────────────────────────────────
// A pod-ONLY store couples the stale-fallback to pod availability -- a found limit. Layered:
// the local KV stays the hot cache and the truth of the moment (awaited); the pod is the
// durable, portable custody mirror (best-effort -- a down pod never fails the pull; failures
// counted, never thrown).

export function layeredKV(local: KV, pod: KV): KV & { readonly mirrorFailures: number } {
  let failures = 0;
  return {
    get mirrorFailures(): number { return failures; },
    async get(key: string): Promise<string | null> {
      const hot = await local.get(key);
      if (hot != null) return hot;
      try {
        const held = await pod.get(key);
        if (held != null) await local.set(key, held); // backfill the hot cache
        return held;
      } catch {
        failures += 1;
        return null;
      }
    },
    async set(key: string, value: string): Promise<void> {
      await local.set(key, value); // the truth of the moment
      try { await pod.set(key, value); } // the custody mirror, best-effort
      catch { failures += 1; }
    },
  };
}
