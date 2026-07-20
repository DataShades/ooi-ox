// Unit checks for the self-agreement kernel's graded coherence (lib/self.ts).
//   Run from ooi_oaooa/app:  npx tsx lib/self.test.ts
//
// Pure logic -- no Expo, no network. Verifies: graded (not binary) fitness; the timeliness slip; attainment
// under each confinement (deadline / cadence / rolling); deferments cost a little while alt-paths are free;
// pending while a deadline atom is open & on time; and the rank-weighted aggregate.

import {
  HOUR, DAY, fitness, aggregate, makeAtom, logAught, settle, defaultIdeal,
  type IdealClass, type Atom,
} from './self';

const ideal = defaultIdeal();
const K = Object.fromEntries(ideal.classes.map((c) => [c.id, c])) as Record<string, IdealClass>;
const T0 = 1_750_000_000_000; // a fixed epoch for determinism

let fails = 0;
const approx = (a: number, b: number) => Math.abs(a - b) < 1e-9;
function check(name: string, got: unknown, want: unknown) {
  const ok = typeof got === 'number' && typeof want === 'number' ? approx(got, want) : got === want;
  if (!ok) { console.error(`FAIL ${name}\n  want: ${JSON.stringify(want)}\n  got:  ${JSON.stringify(got)}`); fails++; }
  else console.log(`ok   ${name} = ${JSON.stringify(got)}`);
}

// helper: build an atom at T0 with explicit progress/alt-path/defer events
function atom(classId: string, target: number | undefined, evs: Partial<Atom>['aught'] = []): Atom {
  let a = makeAtom(K[classId], 'conjecture', { target, now: T0 });
  for (const e of evs ?? []) a = logAught(a, e);
  return a;
}

// 1 · deadline, on time, target met -> aligned (1.0)
{
  let a = atom('urgent', 1, [{ kind: 'progress', value: 1, at: T0 + HOUR }]);
  a = settle(a, T0 + HOUR); // dueAt = T0 + 3h, settled at +1h
  const f = fitness(a, K.urgent, T0 + HOUR);
  check('deadline on-time+met .value', f.value, 1);
  check('deadline on-time+met .grade', f.grade, 'aligned');
}

// 2 · deadline, late by a full span -> timeliness collapses, attainment holds -> 0.5 (partial)
{
  let a = atom('urgent', 1, [{ kind: 'progress', value: 1, at: T0 + HOUR }]);
  a = settle(a, T0 + 6 * HOUR); // dueAt T0+3h, span 3h, lateness 3h -> timeliness 0
  const f = fitness(a, K.urgent, T0 + 6 * HOUR);
  check('deadline late .value', f.value, 0.5);
  check('deadline late .grade', f.grade, 'partial');
}

// 3 · deadline, still open & within window -> pending, with provisional attainment
{
  const a = atom('urgent', 2, [{ kind: 'progress', value: 1, at: T0 + HOUR }]);
  const f = fitness(a, K.urgent, T0 + HOUR); // now < dueAt, unsettled
  check('deadline open .grade', f.grade, 'pending');
  check('deadline open provisional .value', f.value, 0.5);
}

// 4 · cadence (1/day), 2 acts over 2 days -> aligned (1.0); 1 act over 2 days -> partial (0.5)
{
  let a = atom('family', undefined, [
    { kind: 'progress', at: T0 + 1 * HOUR },
    { kind: 'progress', at: T0 + 1 * DAY + HOUR },
  ]);
  a = settle(a, T0 + 2 * DAY);
  check('cadence met .value', fitness(a, K.family, T0 + 2 * DAY).value, 1);

  let b = atom('family', undefined, [{ kind: 'progress', at: T0 + HOUR }]);
  b = settle(b, T0 + 2 * DAY);
  check('cadence half .value', fitness(b, K.family, T0 + 2 * DAY).value, 0.5);
}

// 5 · rolling (avg 10k over 30d): 300k over 30d -> avg 10k -> aligned; 150k -> 0.5
{
  let a = atom('fitness', undefined, [{ kind: 'progress', value: 300000, at: T0 + HOUR }]);
  a = settle(a, T0 + 30 * DAY);
  check('rolling at-target .value', fitness(a, K.fitness, T0 + 30 * DAY).value, 1);

  let b = atom('fitness', undefined, [{ kind: 'progress', value: 150000, at: T0 + HOUR }]);
  b = settle(b, T0 + 30 * DAY);
  check('rolling half .value', fitness(b, K.fitness, T0 + 30 * DAY).value, 0.5);
}

// 6 · the aught: deferments cost a little (slip); an alt-path advances WITHOUT penalty
{
  let d = atom('urgent', 1, [
    { kind: 'progress', value: 1, at: T0 + HOUR },
    { kind: 'defer', at: T0 + HOUR },
    { kind: 'defer', at: T0 + 2 * HOUR },
  ]);
  d = settle(d, T0 + HOUR); // would be 1.0; two defers -> *0.9
  check('two deferments slip .value', fitness(d, K.urgent, T0 + HOUR).value, 0.9);

  let p = atom('fitness', undefined, [{ kind: 'alt-path', value: 300000, note: 'ran 2km', at: T0 + HOUR }]);
  p = settle(p, T0 + 30 * DAY); // alt-path counts as advancement, no penalty
  check('alt-path no penalty .value', fitness(p, K.fitness, T0 + 30 * DAY).value, 1);
}

// 7 · aggregate: rank-weighted overall; pending excluded
{
  let u = atom('urgent', 1, [{ kind: 'progress', value: 1, at: T0 + HOUR }]);
  u = settle(u, T0 + HOUR); // urgent (rank 1) -> 1.0
  let g = atom('fitness', undefined, [{ kind: 'progress', value: 150000, at: T0 + HOUR }]);
  g = settle(g, T0 + 30 * DAY); // fitness (rank 4) -> 0.5
  const open = atom('urgent', 1, []); // still within its 3h window at T0+HOUR -> pending -> excluded
  const agg = aggregate([u, g, open], ideal, T0 + HOUR);
  // weights: maxRank 4 -> urgent 4, fitness 1 -> (1*4 + 0.5*1)/5 = 0.9
  check('aggregate overall', agg.overall, 0.9);
  check('aggregate measured', agg.measured, 2);
  check('aggregate byClass.urgent', agg.byClass.urgent, 1);
  check('aggregate byClass.fitness', agg.byClass.fitness, 0.5);
}

console.log(`\nself kernel: ${fails === 0 ? 'PASS' : fails + ' FAILED'}`);
if (fails) process.exit(1);
