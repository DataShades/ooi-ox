// The self-agreement kernel (OaOooa phase C, increment C1) -- the participant's three projections of self.
// =================================================================================================
// Grounds ooi_network/docs/oaooa-self-agreement-design.md. A "self" is three projections:
//
//   ideal self  -- the a-priori EXTERNALITIES that CONFINE: agreement terms (a class -> a confining time
//                  measure) + the long-term mission. A tighter ideal => a smaller, more measurable synthetic
//                  set (cf. causal_alu._confine; "fit & healthy" is a huge set, "10k steps daily" a confined one).
//   aught self  -- the lived membrane between ideal and actual: progress, deferments, reschedulings,
//                  interventions, and alt-paths (an allowed alternative within the confinement -- NOT a slip).
//   actual self -- the record of truth: each settled atom yields a GRADED coherence (fitness) that, aggregated,
//                  tells the story of fitness in pursuit of the ideal, and over time characterizes that ideal.
//
// One causal-todo = one atom: ideal-is --(aught-to)--> actual-is ("two `is` connected by a `to`"). This module
// is PURE, LOCAL, and PRIVATE -- no network, no native core. It is the entry path: useful and private from the
// first minute. (C2 will, on opt-in, ground a settled atom's coherence on the node via present->attest->confirm.)

export const HOUR = 3_600_000;
export const DAY = 86_400_000;

const clamp01 = (x: number): number => Math.max(0, Math.min(1, x));

// ── the ideal self: a-priori externalities that confine ──────────────────────
// A confinement bounds the set of aught-to possibilities (and so the reachable actual-is states).
export type Confinement =
  | { kind: 'deadline'; hours: number }                      // urgent: settle within N hours of commit
  | { kind: 'cadence'; perDay: number; horizonDays: number } // important: >= N acts/day across the horizon
  | { kind: 'rolling'; target: number; windowDays: number }; // 10k-steps: hold an average over a window

export interface IdealClass {
  id: string;
  label: string;          // "fitness" · "work" · "family"
  confinement: Confinement;
  rank: number;           // ordering rule -- lower rank takes precedence (family < work => family first)
}

export interface Ideal {
  mission: string;        // the vision-setting long-term agreement -- the effectual `E` of O/C/E
  classes: IdealClass[];
}

// ── the aught self: the lived slip + the confined alternatives ───────────────
export type AughtKind = 'progress' | 'defer' | 'reschedule' | 'intervene' | 'alt-path';

export interface AughtEvent {
  at: number;             // epoch ms
  kind: AughtKind;
  note?: string;
  value?: number;         // quantity for 'progress' / 'alt-path' (e.g. steps), if the ideal is quantitative
}

// ── the atom: ideal-is --(aught-to)--> actual-is ─────────────────────────────
export interface Atom {
  id: string;
  classId: string;        // which ideal class confines this atom
  idealIs: string;        // the conjecture ("walk 10,000 steps today")
  committedAt: number;    // first arrival
  dueAt: number;          // the synthetic-agreement window close
  target?: number;        // the quantity the conjecture targets, if quantitative
  aught: AughtEvent[];    // the lived membrane
  settledAt?: number;     // second arrival -- undefined while the atom is open
}

// ── the actual self: graded coherence (fitness) ──────────────────────────────
export type Grade = 'aligned' | 'partial' | 'adrift' | 'pending';
export interface Fitness {
  value: number;          // [0,1] -- the graded coherence (a slip magnitude, not a yes/no)
  grade: Grade;
}

const gradeOf = (v: number): Grade => (v >= 0.75 ? 'aligned' : v >= 0.4 ? 'partial' : 'adrift');

// The graded coherence of one atom under its class -- "did the actual cohere with the ideal, within the aught's
// window?" It rides a local SLIP (timeliness + attainment), mirroring the trust-decay signal (C2 grounds it
// server-side). Deferments/reschedulings cost a little (the slip); alt-paths and progress do NOT (they live
// inside the confinement -- that is the point of an ideal that admits alternatives).
export function fitness(atom: Atom, cls: IdealClass, now: number = Date.now()): Fitness {
  const c = cls.confinement;
  const advancing = atom.aught.filter((e) => e.kind === 'progress' || e.kind === 'alt-path');
  const advanced = advancing.reduce((s, e) => s + (e.value ?? 0), 0);
  const slips = atom.aught.filter((e) => e.kind === 'defer' || e.kind === 'reschedule').length;
  const aughtFactor = clamp01(1 - 0.05 * slips); // the cost of the slip; alt-paths are free

  let base: number;

  if (c.kind === 'deadline') {
    const span = Math.max(1, atom.dueAt - atom.committedAt);
    if (atom.settledAt == null && now <= atom.dueAt) {
      // still open and on time -- show attainment-so-far as a provisional, pending grade
      const a = atom.target ? clamp01(advanced / atom.target) : 0;
      return { value: clamp01(a * aughtFactor), grade: 'pending' };
    }
    const at = atom.settledAt ?? now;
    const timeliness = clamp01(1 - Math.max(0, at - atom.dueAt) / span);
    const attainment = atom.target ? clamp01(advanced / atom.target) : atom.settledAt != null ? 1 : 0;
    base = atom.target ? 0.5 * timeliness + 0.5 * attainment : timeliness * (atom.settledAt != null ? 1 : 0);
  } else if (c.kind === 'cadence') {
    const at = atom.settledAt ?? now;
    const days = Math.max(1, Math.ceil((at - atom.committedAt) / DAY));
    base = clamp01(advancing.length / (c.perDay * days));
  } else {
    const at = atom.settledAt ?? now;
    const days = Math.max(1, Math.min(c.windowDays, Math.ceil((at - atom.committedAt) / DAY)));
    base = clamp01(advanced / days / c.target);
  }

  const value = clamp01(base * aughtFactor);
  // a still-open atom past its measurable point reports its current standing, not "pending"
  return { value, grade: gradeOf(value) };
}

// The aggregate "actual self" -- overall fitness + per-class, weighted toward higher-precedence classes
// (a lower rank => a heavier weight), so the story of fitness reflects the ideal's own ordering.
export interface SelfFitness {
  overall: number;
  byClass: Record<string, number>;
  measured: number; // how many atoms contributed (non-pending)
}

export function aggregate(atoms: Atom[], ideal: Ideal, now: number = Date.now()): SelfFitness {
  const byId = new Map(ideal.classes.map((k) => [k.id, k]));
  const maxRank = Math.max(1, ...ideal.classes.map((k) => k.rank));
  const perClass: Record<string, { sum: number; w: number }> = {};
  let wsum = 0;
  let vsum = 0;
  let measured = 0;

  for (const atom of atoms) {
    const cls = byId.get(atom.classId);
    if (!cls) continue;
    const f = fitness(atom, cls, now);
    if (f.grade === 'pending') continue;
    const weight = maxRank + 1 - cls.rank; // lower rank -> higher weight
    vsum += f.value * weight;
    wsum += weight;
    measured++;
    const pc = (perClass[cls.id] ??= { sum: 0, w: 0 });
    pc.sum += f.value;
    pc.w += 1;
  }

  const byClass: Record<string, number> = {};
  for (const [id, { sum, w }] of Object.entries(perClass)) byClass[id] = w ? sum / w : 0;
  return { overall: wsum ? vsum / wsum : 0, byClass, measured };
}

// ── factories (immutable updates -- the actual self is a record, appended to) ─
let _seq = 0;
const newId = (): string =>
  `${Date.now().toString(36)}${(_seq++).toString(36)}${Math.floor(Math.random() * 1e6).toString(36)}`;

const windowMs = (c: Confinement): number =>
  c.kind === 'deadline' ? c.hours * HOUR : c.kind === 'cadence' ? c.horizonDays * DAY : c.windowDays * DAY;

export function makeAtom(
  cls: IdealClass,
  idealIs: string,
  opts: { target?: number; now?: number } = {},
): Atom {
  const now = opts.now ?? Date.now();
  return {
    id: newId(),
    classId: cls.id,
    idealIs,
    committedAt: now,
    dueAt: now + windowMs(cls.confinement),
    target: opts.target,
    aught: [],
  };
}

export const logAught = (atom: Atom, ev: Omit<AughtEvent, 'at'> & { at?: number }): Atom => ({
  ...atom,
  aught: [...atom.aught, { at: ev.at ?? Date.now(), kind: ev.kind, note: ev.note, value: ev.value }],
});

export const settle = (atom: Atom, at: number = Date.now()): Atom => ({ ...atom, settledAt: at });

export const isOpen = (atom: Atom): boolean => atom.settledAt == null;

// A sensible starter ideal -- Steven's own examples, each a different shape of confinement.
export function defaultIdeal(): Ideal {
  return {
    mission: 'a round, well-lived balance of self',
    classes: [
      { id: 'urgent', label: 'urgent', confinement: { kind: 'deadline', hours: 3 }, rank: 1 },
      { id: 'family', label: 'family', confinement: { kind: 'cadence', perDay: 1, horizonDays: 7 }, rank: 2 },
      { id: 'important', label: 'important', confinement: { kind: 'cadence', perDay: 1, horizonDays: 14 }, rank: 3 },
      { id: 'fitness', label: 'fitness', confinement: { kind: 'rolling', target: 10000, windowDays: 30 }, rank: 4 },
    ],
  };
}
