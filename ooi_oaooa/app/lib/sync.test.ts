// Unit checks for the jurisdiction sync engine (lib/sync.ts).
//   Run from ooi_oaooa/app:  npx tsx lib/sync.test.ts
//
// Pure logic with injected deps (fake KV + spy fetch + fixed clock) -- no Expo, no network.
// Verifies, in order of what is sealed:
//   LM1-S1 THE DIODE   -- a default (all-CLOSED) roster produces ZERO egress: the fetch spy
//                         never fires; syncNode refuses a closed node outright.
//   LM1-S2 THE SYNC    -- a connected node pulls its kind's surfaces; the cache is written;
//                         a failed pull serves the last good read STALE with the ORIGINAL
//                         fetch time visible; no cache -> an honest failure.

import { connectNode, defaultRoster } from './roster';
import {
  cacheKey, lastSyncReport, pullPaths, readCached, readCachedJson, syncAll, syncNode,
  type KV, type SyncDeps,
} from './sync';

const T0 = 1_750_000_000_000;

let fails = 0;
function check(name: string, got: unknown, want: unknown) {
  const ok = got === want;
  if (!ok) { console.error(`FAIL ${name}\n  want: ${JSON.stringify(want)}\n  got:  ${JSON.stringify(got)}`); fails++; }
  else console.log(`ok   ${name} = ${JSON.stringify(got)}`);
}

function fakeKV(): KV & { map: Map<string, string> } {
  const map = new Map<string, string>();
  return {
    map,
    get: async (k) => map.get(k) ?? null,
    set: async (k, v) => { map.set(k, v); },
  };
}

// A spy fetch: records every URL; per-URL bodies; `failing` flips the wire off (network error).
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

const clock = (t: { now: number }) => () => t.now;

(async () => {
  // 1 · LM1-S1 THE DIODE: the default roster (both nodes CLOSED) -> zero egress, ever
  {
    const kv = fakeKV();
    const spy = spyFetch();
    const t = { now: T0 };
    const report = await syncAll(defaultRoster(T0), { kv, fetchFn: spy.fetchFn, now: clock(t) });
    check('diode: fetch spy never fired', spy.calls.length, 0);
    check('diode: report egress 0', report.egress, 0);
    check('diode: both nodes skipped', report.skippedClosed.length, 2);
    check('diode: no node reports', report.reports.length, 0);
  }

  // 2 · the diode in depth: a CLOSED node handed straight to syncNode still refuses
  {
    const kv = fakeKV();
    const spy = spyFetch();
    const node = defaultRoster(T0).nodes[1]; // sx, CLOSED
    const r = await syncNode(node, [], { kv, fetchFn: spy.fetchFn, now: () => T0 });
    check('depth: zero fetches', spy.calls.length, 0);
    check('depth: refused ok=false', r.pulls[0].ok, false);
    check('depth: the reason names the act',
          r.pulls[0].error?.includes('connect act') ?? false, true);
  }

  // 3 · the pull sets per kind (personas of interest expand the SX read)
  {
    check('sx paths base', pullPaths('sx', []).join(' '), '/sx/status /sx/registry');
    check('sx paths + persona', pullPaths('sx', ['starl3n']).join(' '),
          '/sx/status /sx/registry /sx/persona/starl3n');
    check('ox paths', pullPaths('ox', []).join(' '), '/federation/nodes /experiments');
  }

  // 4 · LM1-S2: a connected SX node pulls fresh; the cache is written with the honest asOf
  {
    const kv = fakeKV();
    const base = 'https://dev.opendata.ly';
    const spy = spyFetch({ [`${base}/sx/registry`]: '{"personas":[],"sois":[],"constructs":[]}' });
    const t = { now: T0 + 60_000 };
    const roster = connectNode(defaultRoster(T0), base, T0 + 1000);
    const report = await syncAll(roster, { kv, fetchFn: spy.fetchFn, now: clock(t) });
    check('sync: one node reported', report.reports.length, 1);
    check('sync: egress 2 (status+registry)', report.egress, 2);
    check('sync: ox still skipped', report.skippedClosed.join(' '), 'https://dev.opendata.ai');
    const reg = report.reports[0].pulls[1];
    check('sync: registry fresh', reg.stale, false);
    check('sync: registry ok', reg.ok, true);
    check('sync: asOf = the injected clock', reg.asOf, T0 + 60_000);
    const cached = await readCached(kv, base, '/sx/registry');
    check('sync: cache written', cached?.fetchedAt, T0 + 60_000);
    const json = await readCachedJson<{ personas: unknown[] }>(kv, base, '/sx/registry');
    check('sync: cache JSON reads back', json?.data.personas.length, 0);
    const last = await lastSyncReport(kv);
    check('sync: last report persisted', last?.egress, 2);
  }

  // 5 · the stale fallback: the wire drops -> the last good read serves STALE, its ORIGINAL
  //     fetch time still the visible asOf (the accord never asserts an unwitnessed present)
  {
    const kv = fakeKV();
    const base = 'https://dev.opendata.ly';
    const spy = spyFetch();
    const t = { now: T0 + 60_000 };
    const roster = connectNode(defaultRoster(T0), base, T0 + 1000);
    const deps = { kv, fetchFn: spy.fetchFn, now: clock(t) };
    await syncAll(roster, deps);              // first pull: fresh, cached at T0+60s
    t.now = T0 + 3_600_000;
    spy.state.failing = true;
    const second = await syncAll(roster, deps); // second pull: the wire is down
    const reg = second.reports[0].pulls[1];
    check('stale: still usable ok=true', reg.ok, true);
    check('stale: marked stale', reg.stale, true);
    check('stale: asOf is the ORIGINAL fetch', reg.asOf, T0 + 60_000);
    check('stale: the error is carried', reg.error?.includes('wire down') ?? false, true);
    check('stale: egress still counted', second.egress, 2);
  }

  // 6 · no cache + no wire -> an honest failure (nothing is invented)
  {
    const kv = fakeKV();
    const base = 'https://dev.opendata.ly';
    const spy = spyFetch();
    spy.state.failing = true;
    const roster = connectNode(defaultRoster(T0), base, T0 + 1000);
    const report = await syncAll(roster, { kv, fetchFn: spy.fetchFn, now: () => T0 + 60_000 });
    const reg = report.reports[0].pulls[1];
    check('empty: ok=false', reg.ok, false);
    check('empty: not stale (there is nothing to be stale OF)', reg.stale, false);
    check('empty: asOf null', reg.asOf, null);
  }

  // 7 · an HTTP error is a failure too (non-2xx never caches) -- and falls back if cached
  {
    const kv = fakeKV();
    const base = 'https://dev.opendata.ai';
    const calls: string[] = [];
    const fetch500: SyncDeps['fetchFn'] = async (url) => {
      calls.push(url);
      return { ok: false, status: 500, text: async () => 'boom' };
    };
    const roster = connectNode(defaultRoster(T0), base, T0 + 1000);
    const report = await syncAll(roster, { kv, fetchFn: fetch500, now: () => T0 + 60_000 });
    const nodes = report.reports[0].pulls[0];
    check('http500: ok=false', nodes.ok, false);
    check('http500: error names the status', nodes.error?.includes('HTTP 500') ?? false, true);
    check('http500: nothing cached', await kv.get(cacheKey(base, '/federation/nodes')), null);
  }

  console.log(fails ? `\n${fails} FAILED` : '\nall sync checks passed');
  if (fails) process.exit(1);
})();
