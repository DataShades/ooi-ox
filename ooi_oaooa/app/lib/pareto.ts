// The bounded observatory lens -- [EXO] BOUNDARY / PROSPECTIVE (ooi_network/docs/pareto-observatory-fit-design.md).
// =================================================================================================
// The Pareto PRINCIPLE admitted as a measuring instrument, never a law: the lens computes, from
// the persona's own witnessed record, where measured effect concentrates -- and reports the
// measured share as an EXACT rational, whatever it turns out to be. THE RECORD RANKS, THE
// PERSONA ACTS: this module is pure and read-only (no KV, no fetch, no write path); it proposes
// an ordering for mindful observance and nothing else.
//
// The register discipline, structural:
//   - NO theta default -- the reference share (e.g. the folk 4/5) is always the CALLER'S declared
//     rational; the engine holds no constant to believe (doc §2, the interior-splits kill);
//   - a flat record is reported flat -- the lens refuses to manufacture a vital few (PPX-P2);
//   - the fold conserves the exact total; the tail is visible, never dropped (Juran's "useful
//     many", PPX-P3);
//   - the honesty rule extended from time to order: a view's asOf is its OLDEST contributing
//     witness, and stale flags carry through un-restamped (PPX-P4).
//
// The phenotype seam (doc §6): the BOUNDS (intent scope · slot budget · honesty) belong to the
// observatory grammar -- the genotype; the ORDERING belongs to the paradigm -- the phenotype.
// `paretoParadigm` and `chronoParadigm` (the as-built newest-first ordering, named) both express
// over the same grammar. NOT WIRED into any screen -- design-carried code under the fit doc.
//
// Imports are TYPES ONLY -- the engine touches no runtime surface of the app.

import type { Atom } from './self';
import type { IngressRow, Standing } from './dynamics';

// ── exact rationals (integer arithmetic only -- a share is never a float) ────────────────────
export interface Rational { num: number; den: number }

const gcd = (a: number, b: number): number => (b === 0 ? a : gcd(b, a % b));

export function rat(num: number, den: number): Rational {
  if (!Number.isInteger(num) || !Number.isInteger(den)) throw new Error('rational: integers only');
  if (den <= 0) throw new Error('rational: denominator must be positive');
  if (num < 0) throw new Error('rational: negative share');
  const g = gcd(num, den) || 1;
  return { num: num / g, den: den / g };
}

export const ratLt = (a: Rational, b: Rational): boolean => a.num * b.den < b.num * a.den;
export const ratGe = (a: Rational, b: Rational): boolean => !ratLt(a, b);
export const ratStr = (r: Rational): string => `${r.num}/${r.den}`;

const assertTheta = (theta: Rational): Rational => {
  const t = rat(theta.num, theta.den); // validates integers / positivity / reduces
  if (t.num === 0 || ratLt(rat(1, 1), t)) throw new Error('theta must satisfy 0 < theta <= 1');
  return t;
};

// ── the observed effect: one witnessed measure the lens may range over ───────────────────────
export interface ObservedEffect {
  key: string;       // what was observed (an ideal class, an ingress persona, a module, ...)
  classId?: string;  // the ideal-class (intent) this effect falls under -- the structural bound
  measure: number;   // a non-negative INTEGER count of witnessed effect (never a graded float)
  asOf: number;      // epoch ms the measure was last witnessed
  stale?: boolean;   // carried from the record (synced reads); the lens never re-stamps
}

const assertEffects = (effects: ObservedEffect[]): void => {
  for (const e of effects) {
    if (!Number.isInteger(e.measure) || e.measure < 0) {
      throw new Error(`measure must be a non-negative integer: ${e.key}`);
    }
  }
};

// ── the concentration instrument (PPX-P1/P2): the minimal head reaching theta ────────────────
export interface Concentration {
  ranked: ObservedEffect[];        // measure desc, ties by key asc -- deterministic
  head: ObservedEffect[];          // the MINIMAL prefix whose share >= theta (empty when total=0)
  tail: ObservedEffect[];
  total: number;
  theta: Rational;                 // the caller's declared reference -- never an engine default
  headShare: Rational;             // EXACT: sum(head) / total (0/1 when total = 0)
  headCountFraction: Rational;     // EXACT: |head| / n (0/1 when empty)
  concentrated: boolean;           // strictly better than uniform: headCountFraction < theta
  asOfOldest: number | null;       // the OLDEST contributing witness -- the view's honest asOf
  staleCount: number;
}

const byMeasureDesc = (a: ObservedEffect, b: ObservedEffect): number =>
  b.measure - a.measure || (a.key < b.key ? -1 : a.key > b.key ? 1 : 0);

const oldest = (effects: ObservedEffect[]): number | null =>
  effects.length ? effects.reduce((m, e) => Math.min(m, e.asOf), Infinity) : null;

export function concentration(effects: ObservedEffect[], theta: Rational): Concentration {
  const t = assertTheta(theta);
  assertEffects(effects);
  const ranked = [...effects].sort(byMeasureDesc);
  const total = ranked.reduce((s, e) => s + e.measure, 0);

  const head: ObservedEffect[] = [];
  let cum = 0;
  if (total > 0) {
    for (const e of ranked) {
      if (ratGe(rat(cum, total), t)) break; // minimal: stop the moment theta is reached
      head.push(e);
      cum += e.measure;
    }
  }

  const headShare = total > 0 ? rat(cum, total) : rat(0, 1);
  const headCountFraction = ranked.length ? rat(head.length, ranked.length) : rat(0, 1);
  return {
    ranked, head, tail: ranked.slice(head.length), total, theta: t, headShare, headCountFraction,
    concentrated: total > 0 && head.length > 0 && ratLt(headCountFraction, t),
    asOfOldest: oldest(effects), staleCount: effects.filter((e) => e.stale === true).length,
  };
}

// ── the bounds: the grammar's side of the seam (ideal / aught / actual -- doc §4) ────────────
export interface Bounds {
  classIds?: string[]; // structural (the ideal): the chosen intent scope; undefined = all in scope
  slots?: number;      // time (the aught): the observance budget -- fold to N, tail aggregated
}

const inScopeOf = (effects: ObservedEffect[], bounds: Bounds) => {
  if (bounds.classIds === undefined) return { inScope: effects, excluded: [] as ObservedEffect[] };
  const chosen = new Set(bounds.classIds);
  const inScope: ObservedEffect[] = [];
  const excluded: ObservedEffect[] = [];
  for (const e of effects) {
    // fail-closed: under a chosen scope, an unclassified effect is OUT -- and counted, never silent
    (e.classId !== undefined && chosen.has(e.classId) ? inScope : excluded).push(e);
  }
  return { inScope, excluded };
};

// ── the paradigm seam (PPX-P6): ordering is the phenotype; bounds stay the grammar's ─────────
export interface ObservatoryParadigm {
  paradigm_id: string;
  order(inScope: ObservedEffect[]): ObservedEffect[]; // a NEW array; the record is never mutated
  note(inScope: ObservedEffect[]): string;            // the paradigm's honest self-description
}

export interface OrientedView {
  paradigm_id: string;
  shown: ObservedEffect[];        // the observance slots, in the paradigm's order
  folded: { keys: string[]; count: number; measure: number; asOfOldest: number | null } | null;
  excludedKeys: string[];         // structural-scope exclusions -- visible, never silent
  excludedCount: number;
  total: number;                  // over the in-scope record; shown + folded conserve it EXACTLY
  asOfOldest: number | null;      // the oldest witness across everything the view ranges over
  staleCount: number;
  note: string;
}

export function orient(paradigm: ObservatoryParadigm, effects: ObservedEffect[],
                       bounds: Bounds = {}): OrientedView {
  assertEffects(effects);
  if (bounds.slots !== undefined && (!Number.isInteger(bounds.slots) || bounds.slots < 1)) {
    throw new Error('slots must be a positive integer');
  }
  const { inScope, excluded } = inScopeOf(effects, bounds);
  const ordered = paradigm.order(inScope);
  const fold = bounds.slots !== undefined && ordered.length > bounds.slots;
  const shown = fold ? ordered.slice(0, bounds.slots) : ordered;
  const rest = fold ? ordered.slice(bounds.slots) : [];
  return {
    paradigm_id: paradigm.paradigm_id,
    shown,
    folded: fold ? {
      keys: rest.map((e) => e.key),
      count: rest.length,
      measure: rest.reduce((s, e) => s + e.measure, 0),
      asOfOldest: oldest(rest),
    } : null,
    excludedKeys: excluded.map((e) => e.key),
    excludedCount: excluded.length,
    total: inScope.reduce((s, e) => s + e.measure, 0),
    asOfOldest: oldest(inScope),
    staleCount: inScope.filter((e) => e.stale === true).length,
    note: paradigm.note(inScope),
  };
}

// The Pareto phenotype: rank by measured effect; the note carries the measured shares, exact.
export function paretoParadigm(theta: Rational): ObservatoryParadigm {
  const t = assertTheta(theta); // the caller declares theta -- there is no default to fall back to
  return {
    paradigm_id: 'pareto',
    order: (inScope) => concentration(inScope, t).ranked,
    note: (inScope) => {
      const c = concentration(inScope, t);
      return c.concentrated
        ? `measured head ${c.head.length}/${c.ranked.length} holds ${ratStr(c.headShare)} `
          + `of effect (theta ${ratStr(c.theta)})`
        : `no concentration measured at theta ${ratStr(c.theta)} -- the record is flat`;
    },
  };
}

// The as-built ordering, NAMED as a paradigm: newest witnessed first (SelfScreen's insertion
// order / dynamics' newestFirst) -- the status quo expressed on the same seam, proving it.
export function chronoParadigm(): ObservatoryParadigm {
  return {
    paradigm_id: 'chrono',
    order: (inScope) => [...inScope].sort((a, b) =>
      b.asOf - a.asOf || (a.key < b.key ? -1 : a.key > b.key ? 1 : 0)),
    note: () => 'newest witnessed first -- the as-built ordering, named',
  };
}

// ── the record sources the app already witnesses (doc §4 -- the 'actual' bound) ──────────────
// The self record, at ideal-class grain: measure = SETTLED atoms (the actual-is; grading stays
// the fitness engine's); asOf = the last witnessed change (latest settlement, else latest
// commit). Classes appear only through their atoms -- the lens ranges over the witnessed record.
export function effectsFromAtoms(atoms: Atom[]): ObservedEffect[] {
  const byClass = new Map<string, Atom[]>();
  for (const a of atoms) {
    const list = byClass.get(a.classId) ?? [];
    list.push(a);
    byClass.set(a.classId, list);
  }
  return [...byClass.entries()].map(([classId, list]) => {
    const settled = list.filter((a) => a.settledAt != null);
    const asOf = settled.length
      ? Math.max(...settled.map((a) => a.settledAt as number))
      : Math.max(...list.map((a) => a.committedAt));
    return { key: classId, classId, measure: settled.length, asOf };
  }).sort((a, b) => (a.key < b.key ? -1 : 1));
}

// The jurisdiction record, at ingress grain: measure = active intents per persona, read from the
// cache; the standing's asOf/stale carry onto every effect (the honesty rule, PPX-P4).
export function effectsFromIngress(rows: IngressRow[], standing: Standing): ObservedEffect[] {
  return rows.map((r) => ({
    key: r.persona_id,
    measure: r.activeSois,
    asOf: standing.asOf,
    stale: standing.stale,
  }));
}
