// Unit checks for the local dynamics at act time (lib/dynamics.ts).
//   Run from ooi_oaooa/app:  npx tsx lib/dynamics.test.ts
//
// Pure logic over a fixture of the /sx/registry JSON (ooi_social schema v0, shaped like the
// genesis snapshot). Verifies (sealed LM1-S3): the covering candidates honour the chosen
// personas of interest (all active intents when none are chosen; archived never surfaces);
// the ingress rows count each persona's ACTIVE intents with the newest first; and the standing
// (as-of / stale) passes through untouched -- the act orients to an honestly-dated read.

import { localDynamics, type SxRegistry } from './dynamics';

const T0 = 1_750_000_000_000;

let fails = 0;
function check(name: string, got: unknown, want: unknown) {
  const ok = got === want;
  if (!ok) { console.error(`FAIL ${name}\n  want: ${JSON.stringify(want)}\n  got:  ${JSON.stringify(got)}`); fails++; }
  else console.log(`ok   ${name} = ${JSON.stringify(got)}`);
}

const soi = (soi_id: string, persona_id: string, status: string, date_published: string,
             branch = 'Main') => ({
  soi_id, persona_id, branch, version: soi_id.split('-').pop() ?? '', title: `SoI ${soi_id}`,
  status, date_published, witness: 'recognized',
});

// Shaped like the genesis snapshot: two personas; starl3n's Main chain v1->v3 with only v3
// active; LinkDigital's single active v1.0; an archived side branch.
const REG: SxRegistry = {
  summary: { personas: 2, sois: 5, constructs: 0 },
  personas: [
    { persona_id: 'starl3n', display_name: 'starl3n', description: '', date_created: '2025-01-20', status: 'active' },
    { persona_id: 'LinkDigital', display_name: 'Link Digital', description: '', date_created: '2025-09-01', status: 'active' },
  ],
  sois: [
    soi('starl3n-Main-v1.0', 'starl3n', 'archived', '2025-02-06'),
    soi('starl3n-Main-v2.0', 'starl3n', 'archived', '2025-06-22'),
    soi('starl3n-Main-v3.0', 'starl3n', 'active', '2025-11-02'),
    soi('starl3n-GDB-v2.0', 'starl3n', 'archived', '2025-07-16', 'GDB'),
    soi('LinkDigital-Main-v1.0', 'LinkDigital', 'active', '2025-09-01'),
  ],
  constructs: [],
};

const STANDING = { url: 'https://dev.opendata.ly', asOf: T0, stale: false };

// 1 · no personas chosen -> ALL active intents are covering candidates, newest first
{
  const d = localDynamics(REG, [], STANDING);
  check('covering count (all active)', d.covering.length, 2);
  check('newest active first', d.covering[0].soi_id, 'starl3n-Main-v3.0');
  check('second active', d.covering[1].soi_id, 'LinkDigital-Main-v1.0');
  check('archived never surfaces', d.covering.some((c) => c.soi_id.includes('v1.0') && c.persona_id === 'starl3n'), false);
  check('witness carried', d.covering[0].witness, 'recognized');
}

// 2 · chosen personas of interest narrow the covering set
{
  const d = localDynamics(REG, ['LinkDigital'], STANDING);
  check('chosen: one candidate', d.covering.length, 1);
  check('chosen: the right one', d.covering[0].soi_id, 'LinkDigital-Main-v1.0');
}

// 3 · a chosen persona with no active intent yields an empty covering set (never a stale one)
{
  const d = localDynamics(REG, ['nobody'], STANDING);
  check('unknown persona: empty covering', d.covering.length, 0);
}

// 4 · the ingress: every persona rowed, ACTIVE counts only, the newest active as `latest`
{
  const d = localDynamics(REG, [], STANDING);
  check('ingress rows', d.ingress.length, 2);
  const s = d.ingress.find((r) => r.persona_id === 'starl3n');
  check('starl3n active count', s?.activeSois, 1);
  check('starl3n latest', s?.latest, 'starl3n-Main-v3.0');
  const l = d.ingress.find((r) => r.persona_id === 'LinkDigital');
  check('LinkDigital display name', l?.display_name, 'Link Digital');
  check('LinkDigital active count', l?.activeSois, 1);
}

// 5 · the standing passes through -- the honest "as of when"
{
  const stale = { url: 'https://dev.opendata.ly', asOf: T0 - 3_600_000, stale: true };
  const d = localDynamics(REG, [], stale);
  check('standing url', d.standing.url, 'https://dev.opendata.ly');
  check('standing asOf', d.standing.asOf, T0 - 3_600_000);
  check('standing stale visible', d.standing.stale, true);
}

// 6 · an empty registry (a node before genesis) degrades to empty sets, never a crash
{
  const d = localDynamics({ personas: [], sois: [], constructs: [] }, [], STANDING);
  check('empty registry: no covering', d.covering.length, 0);
  check('empty registry: no ingress', d.ingress.length, 0);
}

console.log(fails ? `\n${fails} FAILED` : '\nall dynamics checks passed');
if (fails) process.exit(1);
