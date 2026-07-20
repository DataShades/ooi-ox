// Unit checks for the bounded observatory lens (lib/pareto.ts) -- the proof-of-fit for
// docs/pareto-observatory-fit-design.md.
//   Run from ooi_oaooa/app:  npx tsx lib/pareto.test.ts
//
// Pure logic -- no Expo, no network, no KV: the lens is read-only by construction. Discharges
// probes PPX-P1..P6:
//   P1 THE MEASURED HEAD -- the minimal head reaching theta, deterministic, EXACT rational shares;
//   P2 THE FLAT KILL     -- uniform / empty / all-zero records report NO concentration: the lens
//                           refuses to manufacture a vital few (80/20 is measured, never asserted);
//   P3 THE BOUNDS        -- structural scope fail-closed (excluded AND counted); the time fold
//                           conserves the exact total; the tail visible, never dropped;
//   P4 THE HONESTY CARRY -- a view's asOf = its OLDEST contributing witness; stale un-restamped;
//   P5 THE LENS NEVER ACTS -- inputs unmutated; no write path exists;
//   P6 THE PHENOTYPE SEAM  -- pareto vs chrono (the as-built ordering, named) over one bounded
//                           record: same membership, different order, identical grammar behaviour.

import { makeAtom, settle, type IdealClass } from './self';
import type { IngressRow, Standing } from './dynamics';
import {
  chronoParadigm, concentration, effectsFromAtoms, effectsFromIngress, orient, paretoParadigm,
  rat, ratStr, type ObservedEffect, type Rational,
} from './pareto';

const T0 = 1_750_000_000_000;
const THETA: Rational = { num: 4, den: 5 }; // the caller's declared reference -- never an engine default

let fails = 0;
function check(name: string, got: unknown, want: unknown) {
  const ok = got === want;
  if (!ok) { console.error(`FAIL ${name}\n  want: ${JSON.stringify(want)}\n  got:  ${JSON.stringify(got)}`); fails++; }
  else console.log(`ok   ${name} = ${JSON.stringify(got)}`);
}

function throws(fn: () => unknown): boolean {
  try { fn(); return false; } catch { return true; }
}

const eff = (key: string, measure: number, asOf: number, extra: Partial<ObservedEffect> = {}):
    ObservedEffect => ({ key, measure, asOf, ...extra });

// fixture A -- hand-computable: measures 8,5,3,2,1,1; total 20; theta 4/5 head = {a,b,c} at 16/20
const fixtureA = (): ObservedEffect[] => [
  eff('a', 8, T0 + 1000),
  eff('b', 5, T0 + 2000),
  eff('c', 3, T0 + 3000),
  eff('d', 2, T0 + 4000),
  eff('e', 1, T0 + 5000, { stale: true }),
  eff('f', 1, T0 + 600),
];

// 1 · rationals + fail-closed guards
{
  const r = rat(16, 20);
  check('rat: 16/20 reduces to 4/5', ratStr(r), '4/5');
  check('rat: negative numerator throws', throws(() => rat(-1, 5)), true);
  check('rat: zero denominator throws', throws(() => rat(1, 0)), true);
  check('theta: 0/5 throws (no concentration to ask for)',
        throws(() => concentration([], { num: 0, den: 5 })), true);
  check('theta: 6/5 throws (a share beyond the whole)',
        throws(() => concentration([], { num: 6, den: 5 })), true);
  check('measure: negative throws', throws(() => concentration([eff('x', -1, T0)], THETA)), true);
  check('measure: non-integer throws (EXACT counts only)',
        throws(() => concentration([eff('x', 1.5, T0)], THETA)), true);
  check('slots: zero throws', throws(() => orient(chronoParadigm(), [], { slots: 0 })), true);
  check('slots: fractional throws', throws(() => orient(chronoParadigm(), [], { slots: 1.5 })), true);
}

// 2 · PPX-P1 THE MEASURED HEAD -- exact fractions, minimality, determinism
{
  const c = concentration(fixtureA(), THETA);
  check('head: ranked leads with the largest measure', c.ranked[0].key, 'a');
  check('head: total is the exact sum', c.total, 20);
  check('head: minimal head has 3 members', c.head.length, 3);
  check('head: headShare exact = 4/5 (16/20 reduced)', ratStr(c.headShare), '4/5');
  check('head: headCountFraction exact = 1/2 (3/6)', ratStr(c.headCountFraction), '1/2');
  check('head: concentrated (1/2 < theta 4/5)', c.concentrated, true);
  const shareWithoutLast = c.head.slice(0, -1).reduce((s, e) => s + e.measure, 0);
  check('head: MINIMAL -- dropping the last member falls below theta (13/20 < 16/20)',
        shareWithoutLast * THETA.den < THETA.num * c.total, true);
  check('head: tail carries the rest', c.tail.length, 3);
  check('head: theta echoed back is the caller\'s', ratStr(c.theta), '4/5');
}

// 3 · the folk shape, measured AS SUCH when actually present ([16,1,1,1,1])
{
  const c = concentration([eff('big', 16, T0), eff('t1', 1, T0), eff('t2', 1, T0),
                           eff('t3', 1, T0), eff('t4', 1, T0)], THETA);
  check('folk: head is exactly 1 of 5', c.head.length, 1);
  check('folk: headCountFraction = 1/5', ratStr(c.headCountFraction), '1/5');
  check('folk: headShare = 4/5 exactly', ratStr(c.headShare), '4/5');
  check('folk: concentrated', c.concentrated, true);
}

// 4 · PPX-P2 THE FLAT KILL -- no vital few is ever manufactured
{
  const uniform = concentration([eff('u1', 3, T0), eff('u2', 3, T0), eff('u3', 3, T0),
                                 eff('u4', 3, T0), eff('u5', 3, T0)], THETA);
  check('flat: uniform head count-fraction equals theta (4/5)', ratStr(uniform.headCountFraction), '4/5');
  check('flat: uniform is NOT concentrated', uniform.concentrated, false);
  const empty = concentration([], THETA);
  check('flat: empty record -> empty head', empty.head.length, 0);
  check('flat: empty record -> not concentrated', empty.concentrated, false);
  check('flat: empty record -> headShare 0/1', ratStr(empty.headShare), '0/1');
  const zeros = concentration([eff('z1', 0, T0), eff('z2', 0, T0)], THETA);
  check('flat: all-zero total is 0', zeros.total, 0);
  check('flat: all-zero -> empty head, not concentrated',
        zeros.head.length === 0 && !zeros.concentrated, true);
  const flatNote = paretoParadigm(THETA).note([eff('u1', 3, T0), eff('u2', 3, T0)]);
  check('flat: the pareto note says so honestly', flatNote.includes('flat'), true);
}

// 5 · zero-measure effects can never enter the head (even at theta = 1)
{
  const c = concentration([eff('live', 4, T0), eff('z1', 0, T0), eff('z2', 0, T0)], { num: 1, den: 1 });
  check('zero: head stops at the live measure', c.head.length, 1);
  check('zero: headShare reaches 1/1 without the zeros', ratStr(c.headShare), '1/1');
}

// 6 · determinism -- ties break by key; identical runs are identical
{
  const twice = [0, 1].map(() =>
    JSON.stringify(concentration([eff('bb', 2, T0), eff('aa', 2, T0), eff('cc', 1, T0)], THETA).ranked
      .map((e) => e.key)));
  check('ties: equal measures order by key asc', twice[0], JSON.stringify(['aa', 'bb', 'cc']));
  check('ties: two runs are byte-identical', twice[0], twice[1]);
}

// 7 · PPX-P3 THE BOUNDS -- structural scope fail-closed; the time fold conserves exactly
{
  const record = [
    eff('a', 6, T0, { classId: 'cx' }), eff('b', 2, T0, { classId: 'cx' }),
    eff('c', 5, T0, { classId: 'cy' }), eff('d', 1, T0, { classId: 'cz' }),
    eff('e', 4, T0), // unclassified -- OUT under any chosen scope (fail-closed)
  ];
  const scoped = orient(paretoParadigm(THETA), record, { classIds: ['cx'] });
  check('scope: two effects in scope', scoped.shown.length, 2);
  check('scope: three excluded -- counted, never silent', scoped.excludedCount, 3);
  check('scope: the unclassified effect is among the excluded, visibly',
        scoped.excludedKeys.includes('e'), true);
  check('scope: no scope chosen -> nothing excluded',
        orient(paretoParadigm(THETA), record).excludedCount, 0);

  const folded = orient(paretoParadigm(THETA), fixtureA(), { slots: 2 });
  check('fold: two observance slots shown, in measured order',
        JSON.stringify(folded.shown.map((e) => e.key)), JSON.stringify(['a', 'b']));
  check('fold: the tail aggregates visibly (4 folded)', folded.folded?.count, 4);
  check('fold: folded keys stay visible', JSON.stringify(folded.folded?.keys),
        JSON.stringify(['c', 'd', 'e', 'f']));
  check('fold: CONSERVATION EXACT -- shown + folded = total (13 + 7 = 20)',
        folded.shown.reduce((s, e) => s + e.measure, 0) + (folded.folded?.measure ?? 0),
        folded.total);
  check('fold: slots >= n -> nothing folded',
        orient(paretoParadigm(THETA), fixtureA(), { slots: 6 }).folded, null);
}

// 8 · PPX-P4 THE HONESTY CARRY -- the oldest witness governs; stale never re-stamped
{
  const view = orient(paretoParadigm(THETA), fixtureA(), { slots: 2 });
  check('honesty: view asOf = the OLDEST contributing witness (f, T0+600)',
        view.asOfOldest, T0 + 600);
  check('honesty: staleCount counts the carried flags', view.staleCount, 1);
  check('honesty: folded asOfOldest = the oldest inside the fold', view.folded?.asOfOldest, T0 + 600);
  const record = fixtureA();
  orient(paretoParadigm(THETA), record, { slots: 3 });
  check('honesty: stale flags un-restamped on the record',
        JSON.stringify(record.map((e) => e.stale ?? null)),
        JSON.stringify([null, null, null, null, true, null]));
}

// 9 · PPX-P5 THE LENS NEVER ACTS -- the record is untouched by every call
{
  const record = fixtureA();
  const before = JSON.stringify(record);
  concentration(record, THETA);
  check('read-only: concentration leaves the record byte-identical',
        JSON.stringify(record), before);
  orient(paretoParadigm(THETA), record, { classIds: [], slots: 1 });
  orient(chronoParadigm(), record, { slots: 2 });
  check('read-only: orient (both paradigms, all bounds) leaves the record byte-identical',
        JSON.stringify(record), before);
}

// 10 · the self record source -- settled atoms at ideal-class grain (the 'actual' bound)
{
  const family: IdealClass = { id: 'family', label: 'family',
    confinement: { kind: 'cadence', perDay: 1, horizonDays: 7 }, rank: 2 };
  const work: IdealClass = { id: 'work', label: 'work',
    confinement: { kind: 'deadline', hours: 3 }, rank: 1 };
  const atoms = [
    settle(makeAtom(family, 'call home', { now: T0 }), T0 + 1000),
    settle(makeAtom(family, 'sunday dinner', { now: T0 }), T0 + 5000),
    makeAtom(family, 'plan the trip', { now: T0 + 9000 }),        // open -- aught, not actual
    makeAtom(work, 'draft the memo', { now: T0 + 100 }),          // open -- measure 0, still visible
  ];
  const effects = effectsFromAtoms(atoms);
  check('atoms: one effect per witnessed class, key-sorted',
        JSON.stringify(effects.map((e) => e.key)), JSON.stringify(['family', 'work']));
  check('atoms: measure counts SETTLED atoms only (family = 2)', effects[0].measure, 2);
  check('atoms: asOf = the latest settlement', effects[0].asOf, T0 + 5000);
  check('atoms: a zero-settled class stays visible at measure 0', effects[1].measure, 0);
  check('atoms: its asOf = the latest commit (the last witnessed change)', effects[1].asOf, T0 + 100);
  check('atoms: classId carried for the structural bound', effects[0].classId, 'family');
}

// 11 · the jurisdiction record source -- ingress under the standing's honesty
{
  const rows: IngressRow[] = [
    { persona_id: 'starl3n', display_name: 's', activeSois: 3, latest: 'x' },
    { persona_id: 'LinkDigital', display_name: 'l', activeSois: 1, latest: '' },
  ];
  const standing: Standing = { url: 'https://dev.opendata.ly', asOf: T0 + 7, stale: true };
  const effects = effectsFromIngress(rows, standing);
  check('ingress: measure = active intents', effects[0].measure, 3);
  check('ingress: every effect inherits the standing\'s asOf', effects[1].asOf, T0 + 7);
  check('ingress: every effect inherits the standing\'s staleness', effects[0].stale, true);
  const view = orient(paretoParadigm(THETA), effects);
  check('ingress: the view\'s staleCount sees the whole stale read', view.staleCount, 2);
}

// 12 · PPX-P6 THE PHENOTYPE SEAM -- same grammar, different phenotype, same membership
{
  const record = [
    eff('p', 5, T0 + 100, { classId: 'cx' }),
    eff('q', 3, T0 + 900, { classId: 'cx' }),
    eff('r', 2, T0 + 500, { classId: 'cx' }),
    eff('s', 9, T0 + 50, { classId: 'cy' }), // out of scope below -- for both paradigms alike
  ];
  const bounds = { classIds: ['cx'], slots: 2 };
  const pareto = orient(paretoParadigm(THETA), record, bounds);
  const chrono = orient(chronoParadigm(), record, bounds);
  const membership = (v: typeof pareto) =>
    JSON.stringify([...v.shown.map((e) => e.key), ...(v.folded?.keys ?? [])].sort());
  check('seam: same membership under both paradigms', membership(pareto), membership(chrono));
  check('seam: different order (pareto leads with the measured head)', pareto.shown[0].key, 'p');
  check('seam: different order (chrono leads with the newest witness)', chrono.shown[0].key, 'q');
  check('seam: the structural bound behaves identically (same exclusions)',
        JSON.stringify(pareto.excludedKeys), JSON.stringify(chrono.excludedKeys));
  check('seam: the same exact total under both', pareto.total === 10 && chrono.total === 10, true);
  check('seam: conservation holds under pareto',
        pareto.shown.reduce((s, e) => s + e.measure, 0) + (pareto.folded?.measure ?? 0), 10);
  check('seam: conservation holds under chrono',
        chrono.shown.reduce((s, e) => s + e.measure, 0) + (chrono.folded?.measure ?? 0), 10);
  check('seam: the pareto note reports the measured shares',
        pareto.note.includes('measured head'), true);
  check('seam: the chrono note names the as-built ordering',
        chrono.note.includes('as-built'), true);
}

console.log(fails ? `\n${fails} FAILED` : '\nall pareto checks passed');
if (fails) process.exit(1);
