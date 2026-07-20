// Unit checks for the SolidPodKV custody spike (lib/solid-kv.ts) -- the proof-of-fit for
// docs/solid-domicile-fit-design.md.
//   Run from ooi_oaooa/app:  npx tsx lib/solid-kv.test.ts
//
// Pure logic -- no Expo, no network, no Solid dependency: the fake pod below encodes the
// [ASSUMED] Community Solid Server semantics (container auto-creation on PUT; 201 create / 205
// replace; Content-Type required) and is unauthenticated BY DESIGN -- auth (Solid-OIDC) is
// hackathon Track B, never this spike. Discharges probes SPX-P1..P5:
//   P1 SHAPE     -- the KV seam satisfiable by LDP GET/PUT alone;
//   P2 OPACITY   -- THE ENGINES DON'T KNOW: syncAll semantics hold over a pod-backed KV;
//   P3 THE DIODE UNDER CUSTODY -- 0 engine fetches on an all-CLOSED roster; the pod log shows
//                   exactly 1 custody PUT (the last-report write), 0 GETs -- enumerated egress;
//   P4 KEY-SPACE -- the tilde-hex encoding total / injective / reversible / unreserved-only;
//   P5 AVAILABILITY COUPLING -- pod-only + wire-down REJECTS (the found limit); layeredKV
//                   restores the stale-from-local semantics with mirror failures counted.

import { connectNode, defaultRoster } from './roster';
import { readCached, readCachedJson, lastSyncReport, syncAll, type KV, type SyncDeps } from './sync';
import { decodeKey, encodeKey, layeredKV, solidPodKV, type HttpFn } from './solid-kv';

const T0 = 1_750_000_000_000;

let fails = 0;
function check(name: string, got: unknown, want: unknown) {
  const ok = got === want;
  if (!ok) { console.error(`FAIL ${name}\n  want: ${JSON.stringify(want)}\n  got:  ${JSON.stringify(got)}`); fails++; }
  else console.log(`ok   ${name} = ${JSON.stringify(got)}`);
}

function throws(fn: () => unknown): boolean {
  try { fn(); return false; } catch { return true; }
}

// ── the fake pod: LDP-ish semantics in memory ───────────────────────────────────────────────
function fakeSolidPod(origin = 'https://pod.example') {
  const resources = new Map<string, { body: string; contentType: string }>();
  const containers = new Set<string>(['/']);
  const log: { method: string; path: string; contentType?: string }[] = [];
  const state = { failing: false };

  const http: HttpFn = async (url, init) => {
    if (!url.startsWith(origin)) throw new Error(`fake pod: foreign origin ${url}`);
    const path = url.slice(origin.length);
    const method = init?.method ?? 'GET';
    const contentType = init?.headers?.['Content-Type'];
    log.push({ method, path, ...(contentType ? { contentType } : {}) });
    if (state.failing) throw new Error('pod unreachable');

    if (method === 'GET') {
      const r = resources.get(path);
      if (!r) return { ok: false, status: 404, text: async () => 'not found' };
      return { ok: true, status: 200, text: async () => r.body };
    }
    // PUT
    if (path.endsWith('/')) return { ok: false, status: 400, text: async () => 'container PUT' };
    if (!contentType) return { ok: false, status: 400, text: async () => 'Content-Type required' };
    // auto-create every intermediate container (the documented CSS behaviour = the [ASSUMED]
    // semantics this fake encodes; hackathon Track A is the falsifier)
    const segs = path.split('/').slice(1, -1);
    let c = '/';
    for (const s of segs) { c += s + '/'; containers.add(c); }
    const existed = resources.has(path);
    resources.set(path, { body: init?.body ?? '', contentType });
    return { ok: true, status: existed ? 205 : 201, text: async () => '' };
  };

  const list = (container: string): string[] =>
    [...resources.keys()].filter((p) => p.startsWith(container))
      .map((p) => p.slice(container.length));

  return { origin, http, resources, containers, log, state, list };
}

function fakeLocalKV(): KV & { map: Map<string, string> } {
  const map = new Map<string, string>();
  return { map, get: async (k) => map.get(k) ?? null, set: async (k, v) => { map.set(k, v); } };
}

// the sync-engine spy (the PULL side -- distinct from the pod's custody log)
function spyFetch(bodies: Record<string, string> = {}) {
  const calls: string[] = [];
  const state = { failing: false };
  const fetchFn: SyncDeps['fetchFn'] = async (url: string) => {
    calls.push(url);
    if (state.failing) throw new Error('wire down');
    return { ok: true, status: 200, text: async () => bodies[url] ?? '{}' };
  };
  return { fetchFn, calls, state };
}

(async () => {
  // 1 · encode: SPX-P4 -- the key space over the REAL key families
  {
    const corpus = [
      'ooi_roster_v1',
      'ooi_modules_active_v1',
      'ooi_self_v1',
      'ooi_sync_last_v1',
      'ooi_sync_cache_v1:https://dev.opendata.ly:/sx/registry',
      'ooi_sync_cache_v1:https://dev.opendata.ly:/sx/persona/starl3n%20x',
      'ooi_module_sx-orientation_v1:adoptions',
      'key with spaces & unicode — Ω',
      'tilde~in~key',
    ];
    for (const key of corpus) {
      check(`encode: round-trip ${key.slice(0, 34)}…`, decodeKey(encodeKey(key)), key);
    }
    const encoded = corpus.map(encodeKey);
    check('encode: injective over the corpus', new Set(encoded).size, corpus.length);
    check('encode: unreserved-only', encoded.every((e) => /^[A-Za-z0-9._~-]+$/.test(e)), true);
    check('encode: never ends in slash', encoded.every((e) => !e.endsWith('/')), true);
    check('encode: never contains %', encoded.every((e) => !e.includes('%')), true);
    check('encode: family prefix stays legible',
          encodeKey('ooi_roster_v1').startsWith('ooi_roster_v1'), true);
    check('encode: colon is ~3a', encodeKey(':'), '~3a');
    check('encode: tilde is ~7e', encodeKey('~'), '~7e');
    check('encode: empty key throws', throws(() => encodeKey('')), true);
    check('decode: malformed escape throws', throws(() => decodeKey('~zz')), true);
    check('decode: truncated escape throws', throws(() => decodeKey('abc~3')), true);
  }

  // 2 · adapter: SPX-P1 SHAPE -- GET/PUT alone satisfies the seam
  {
    const pod = fakeSolidPod();
    const kv = solidPodKV(pod.http, { podBase: pod.origin });
    check('adapter: missing -> null', await kv.get('ooi_roster_v1'), null);
    await kv.set('ooi_roster_v1', '{"domicile":"this-device"}');
    check('adapter: round-trip byte-exact', await kv.get('ooi_roster_v1'), '{"domicile":"this-device"}');
    await kv.set('ooi_roster_v1', 'v2\nline2 — Ω');
    check('adapter: overwrite -> latest wins', await kv.get('ooi_roster_v1'), 'v2\nline2 — Ω');
    const puts = pod.log.filter((l) => l.method === 'PUT');
    check('adapter: PUT carries content-type', puts.every((l) => !!l.contentType), true);
    check('adapter: create then replace (201/205 both ok)', puts.length, 2);
    // the engine's corrupt-tolerance holds over the pod: garbage reads as absent
    await kv.set('ooi_sync_cache_v1:https://x:/sx/registry', '{nope');
    const cached = await readCached(kv, 'https://x', '/sx/registry');
    check('adapter: readCached reads a garbage pod value as absent', cached, null);
  }

  // 3 · ldp: the container discipline + the verb budget
  {
    const pod = fakeSolidPod();
    const kv = solidPodKV(pod.http, { podBase: pod.origin });
    await kv.set('ooi_self_v1', 'x');
    await kv.set('ooi_sync_cache_v1:https://dev.opendata.ly:/sx/registry', 'y');
    check('ldp: containers auto-created', pod.containers.has('/ooi/kv/'), true);
    check('ldp: every resource under /ooi/kv/',
          [...pod.resources.keys()].every((p) => p.startsWith('/ooi/kv/')), true);
    check('ldp: verb budget is GET/PUT only',
          pod.log.every((l) => l.method === 'GET' || l.method === 'PUT'), true);
    check('ldp: leaf names legible (family prefix literal)',
          pod.list('/ooi/kv/').every((n) => n.startsWith('ooi_')), true);
  }

  // 4 · engines: SPX-P2 OPACITY -- the sync engine over a pod-backed KV, none the wiser.
  //     THE STORE ACT by construction: the adapter is built here, explicitly, as the chosen
  //     store -- never from defaults (doc §6).
  {
    const pod = fakeSolidPod();
    const kv = solidPodKV(pod.http, { podBase: pod.origin }); // <- the store choice, explicit
    const base = 'https://dev.opendata.ly';
    const spy = spyFetch({ [`${base}/sx/registry`]: '{"personas":[],"sois":[],"constructs":[]}' });
    const t = { now: T0 + 60_000 };
    const roster = connectNode(defaultRoster(T0), base, T0 + 1000);
    const deps = { kv, fetchFn: spy.fetchFn, now: () => t.now };

    const report = await syncAll(roster, deps);
    check('engines: fresh pull ok over the pod', report.reports[0].pulls[1].ok, true);
    check('engines: honest asOf over the pod', report.reports[0].pulls[1].asOf, T0 + 60_000);
    const onPod = await readCached(kv, base, '/sx/registry');
    check('engines: the cache resource EXISTS ON THE POD', onPod?.fetchedAt, T0 + 60_000);
    const json = await readCachedJson<{ personas: unknown[] }>(kv, base, '/sx/registry');
    check('engines: cache JSON round-trips through the pod', json?.data.personas.length, 0);

    t.now = T0 + 3_600_000;
    spy.state.failing = true; // the ENGINE wire drops; the pod stays up
    const second = await syncAll(roster, deps);
    const reg = second.reports[0].pulls[1];
    check('engines: stale served from the pod', reg.stale, true);
    check('engines: the ORIGINAL asOf kept (the honesty rule over a remote store)',
          reg.asOf, T0 + 60_000);
    const last = await lastSyncReport(kv);
    check('engines: lastSyncReport reads back from the pod', last?.reports.length, 1);
  }

  // 5 · diode: SPX-P3 THE DIODE UNDER CUSTODY -- an all-CLOSED roster over a pod-backed store
  {
    const pod = fakeSolidPod();
    const kv = solidPodKV(pod.http, { podBase: pod.origin }); // the store act, explicit
    const spy = spyFetch();
    await syncAll(defaultRoster(T0), { kv, fetchFn: spy.fetchFn, now: () => T0 });
    check('diode: engine fetch spy = 0 (LM1-S1 holds toward the roster)', spy.calls.length, 0);
    const puts = pod.log.filter((l) => l.method === 'PUT');
    const gets = pod.log.filter((l) => l.method === 'GET');
    check('diode: pod log = exactly 1 custody PUT (the last-report write)', puts.length, 1);
    check('diode: pod log = 0 GETs', gets.length, 0);
    check('diode: the custody write is enumerated + attributable',
          decodeKey(puts[0].path.split('/').pop()!), 'ooi_sync_last_v1');
    // counterfactual: the local KV -- zero egress everywhere
    const local = fakeLocalKV();
    const spy2 = spyFetch();
    await syncAll(defaultRoster(T0), { kv: local, fetchFn: spy2.fetchFn, now: () => T0 });
    check('diode: counterfactual local KV -> zero wire-crossings anywhere', spy2.calls.length, 0);
  }

  // 6 · coupling: SPX-P5 -- the found limit, and the layered answer
  {
    // pod-only + pod down: the engine's stale-fallback CANNOT be served -- syncAll rejects
    const pod = fakeSolidPod();
    const kv = solidPodKV(pod.http, { podBase: pod.origin });
    const base = 'https://dev.opendata.ly';
    const roster = connectNode(defaultRoster(T0), base, T0 + 1000);
    const spy = spyFetch({ [`${base}/sx/registry`]: '{"personas":[],"sois":[],"constructs":[]}' });
    await syncAll(roster, { kv, fetchFn: spy.fetchFn, now: () => T0 + 60_000 }); // warm the pod
    pod.state.failing = true;
    spy.state.failing = true;
    let rejected = false;
    try { await syncAll(roster, { kv, fetchFn: spy.fetchFn, now: () => T0 + 120_000 }); }
    catch { rejected = true; }
    check('coupling: pod-only + wire down REJECTS (the found limit)', rejected, true);

    // layered: local hot cache + pod custody mirror restores the LM1-S2 semantics
    const pod2 = fakeSolidPod();
    const local = fakeLocalKV();
    const layered = layeredKV(local, solidPodKV(pod2.http, { podBase: pod2.origin }));
    const spy2 = spyFetch({ [`${base}/sx/registry`]: '{"personas":[],"sois":[],"constructs":[]}' });
    const deps2 = { kv: layered, fetchFn: spy2.fetchFn, now: () => T0 + 60_000 };
    await syncAll(roster, deps2);
    check('coupling: layered -> the custody mirror holds the cache',
          (await readCached(solidPodKV(pod2.http, { podBase: pod2.origin }),
                            base, '/sx/registry'))?.fetchedAt, T0 + 60_000);
    pod2.state.failing = true; // the pod drops; the wire drops
    spy2.state.failing = true;
    const out = await syncAll(roster, { ...deps2, now: () => T0 + 3_600_000 });
    const reg = out.reports[0].pulls[1];
    check('coupling: layered serves STALE from local with the pod down', reg.stale, true);
    check('coupling: layered keeps the ORIGINAL asOf', reg.asOf, T0 + 60_000);
    check('coupling: mirror failures counted, never thrown', layered.mirrorFailures > 0, true);
  }

  console.log(fails ? `\n${fails} FAILED` : '\nall solid-kv checks passed');
  if (fails) process.exit(1);
})();
