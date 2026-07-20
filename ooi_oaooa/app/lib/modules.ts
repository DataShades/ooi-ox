// The modular inclusions, manifest v0 (LM-1 R2, sealed LM1-S4 -- design doc §2).
// =================================================================================================
// A MODULE IS A CONSTRUCT: authored by a persona, aligned to a covering statement of intent
// (soi_id), its fitness up for synthetic agreement -- the community distribution channel is the
// accord itself. v0 payloads are DATA, not code (content packs + experiment bindings);
// code-carrying modules are deferred until signing lands on the native CX moment-seal surface.
//
// THE GOVERNANCE GRAMMAR = the grants triple at persona scale:
//   the module DECLARES what is possible   (the manifest's state_scopes = the ceiling)
//   the jurisdictional node GRANTS what is permitted (the envelope -- v0: this device grants
//     `memory` only; `compute` waits for C2 the grounding, `sx` for the twin (LM-1 x LM-2))
//   the persona CHOOSES what is active     (the activation record)
//
// FAIL-CLOSED (the contrib-experiment precedent): unknown kinds, surfaces, jurisdictions,
// content kinds, or top-level fields REFUSE -- the loader loads nothing it does not fully
// understand. Pure module -- no react-native imports; the scoped store takes an injected KV.

import type { Confinement } from './self';
import type { KV } from './sync';

export const MODULE_KINDS = ['content', 'experiment-binding'] as const;
export const SURFACES = ['domicile', 'observatory', 'atlas'] as const;
export const JURISDICTIONS = ['memory', 'compute', 'sx'] as const;
export const CONTENT_KINDS = ['ideal-class-pack', 'orientation-card'] as const;

export type ModuleKind = (typeof MODULE_KINDS)[number];
export type Surface = (typeof SURFACES)[number];
export type StateJurisdiction = (typeof JURISDICTIONS)[number];

export interface StateScope {
  scope: string;                    // the namespace segment the module writes under
  jurisdiction: StateJurisdiction;  // WHERE the persona's state lives (memory | compute | sx)
}

export interface ModuleManifest {
  module_id: string;
  kind: ModuleKind;
  version: string;
  title: string;
  description: string;
  author_persona: string;   // the authoring persona -- the module's embodiment reads
  soi_id: string;           //   `${author_persona}—${module_id}` under this covering intent
  surfaces: Surface[];
  state_scopes: StateScope[];
  payload: Record<string, unknown>;
}

const MANIFEST_FIELDS = new Set(['module_id', 'kind', 'version', 'title', 'description',
                                 'author_persona', 'soi_id', 'surfaces', 'state_scopes',
                                 'payload']);

export type Validated =
  | { ok: true; manifest: ModuleManifest }
  | { ok: false; reason: string };

export function validateManifest(m: unknown): Validated {
  const refuse = (reason: string): Validated => ({ ok: false, reason });
  if (!m || typeof m !== 'object' || Array.isArray(m)) return refuse('manifest is not an object');
  const o = m as Record<string, unknown>;

  for (const k of Object.keys(o)) {
    if (!MANIFEST_FIELDS.has(k)) return refuse(`unknown field: ${k}`);
  }
  for (const k of ['module_id', 'kind', 'version', 'title', 'description',
                   'author_persona', 'soi_id'] as const) {
    if (typeof o[k] !== 'string' || !(o[k] as string).trim()) return refuse(`missing/empty ${k}`);
  }
  if (!/^[a-z0-9][a-z0-9-]*$/.test(o.module_id as string)) {
    return refuse('module_id must be a lowercase slug');
  }
  if (!MODULE_KINDS.includes(o.kind as ModuleKind)) return refuse(`unknown kind: ${o.kind}`);

  if (!Array.isArray(o.surfaces) || o.surfaces.length === 0) return refuse('surfaces required');
  for (const s of o.surfaces) {
    if (!SURFACES.includes(s as Surface)) return refuse(`unknown surface: ${s}`);
  }

  if (!Array.isArray(o.state_scopes)) return refuse('state_scopes must be an array');
  for (const sc of o.state_scopes as unknown[]) {
    const scope = (sc as Record<string, unknown>) ?? {};
    if (typeof scope.scope !== 'string' || !scope.scope.trim()) return refuse('scope name required');
    if (!JURISDICTIONS.includes(scope.jurisdiction as StateJurisdiction)) {
      return refuse(`unknown jurisdiction: ${scope.jurisdiction}`);
    }
    for (const k of Object.keys(scope)) {
      if (k !== 'scope' && k !== 'jurisdiction') return refuse(`unknown scope field: ${k}`);
    }
  }

  if (!o.payload || typeof o.payload !== 'object' || Array.isArray(o.payload)) {
    return refuse('payload must be an object');
  }
  const payload = o.payload as Record<string, unknown>;
  if (o.kind === 'content') {
    if (!CONTENT_KINDS.includes(payload.content_kind as any)) {
      return refuse(`unknown content_kind: ${payload.content_kind}`);
    }
  } else if (typeof payload.experiment_url !== 'string' || !payload.experiment_url) {
    return refuse('experiment-binding payload needs experiment_url');
  }

  return { ok: true, manifest: o as unknown as ModuleManifest };
}

// The em-dash embodiment of the module-as-construct (the LM-2 convention).
export const moduleEmbodiment = (m: ModuleManifest): string => `${m.author_persona}—${m.module_id}`;

// ── the GRANTS leg: what this device (the jurisdictional node at hand) permits ──────────────
export interface ScopeGrant extends StateScope {
  granted: boolean;
  reason?: string;
}

export function grantsFor(m: ModuleManifest): ScopeGrant[] {
  return m.state_scopes.map((sc) => {
    if (sc.jurisdiction === 'memory') return { ...sc, granted: true };
    if (sc.jurisdiction === 'compute') {
      return { ...sc, granted: false,
               reason: 'compute grants land at C2 the grounding (the witnessed opt-in)' };
    }
    return { ...sc, granted: false,
             reason: 'sx grants land at the twin (the LM-1 × LM-2 integration)' };
  });
}

// ── the CHOOSES leg: the persona's activation record ────────────────────────────────────────
export interface Activation { module_id: string; activatedAt: number }

export const isActive = (list: Activation[], moduleId: string): boolean =>
  list.some((a) => a.module_id === moduleId);

export const activate = (list: Activation[], moduleId: string, now: number): Activation[] =>
  isActive(list, moduleId) ? list : [...list, { module_id: moduleId, activatedAt: now }];

export const deactivate = (list: Activation[], moduleId: string): Activation[] =>
  list.filter((a) => a.module_id !== moduleId);

// ── the scoped store: writes land ONLY inside a declared + granted + chosen namespace ───────
export const storageKeyFor = (moduleId: string, scope: string): string =>
  `ooi_module_${moduleId}_v1:${scope}`;

type StoreAccess = { ok: true } | { ok: false; reason: string };

function accessFor(m: ModuleManifest, activations: Activation[], scope: string): StoreAccess {
  const declared = m.state_scopes.find((sc) => sc.scope === scope);
  if (!declared) return { ok: false, reason: `scope not declared: ${scope}` };
  const grant = grantsFor(m).find((g) => g.scope === scope);
  if (!grant?.granted) return { ok: false, reason: grant?.reason ?? 'scope not granted' };
  if (!isActive(activations, m.module_id)) {
    return { ok: false, reason: 'module not chosen -- activation is the persona’s act' };
  }
  return { ok: true };
}

export async function moduleWrite(kv: KV, m: ModuleManifest, activations: Activation[],
                                  scope: string, value: string): Promise<StoreAccess> {
  const access = accessFor(m, activations, scope);
  if (!access.ok) return access;
  await kv.set(storageKeyFor(m.module_id, scope), value);
  return { ok: true };
}

export async function moduleRead(kv: KV, m: ModuleManifest, activations: Activation[],
                                 scope: string):
    Promise<{ ok: true; value: string | null } | { ok: false; reason: string }> {
  const access = accessFor(m, activations, scope);
  if (!access.ok) return access;
  return { ok: true, value: await kv.get(storageKeyFor(m.module_id, scope)) };
}

// ── the payload readers (typed, fail-safe) ──────────────────────────────────────────────────
export interface IdealClassTemplate {
  id: string;
  label: string;
  confinement: Confinement;
  rank: number;
}

export function idealClassTemplates(m: ModuleManifest): IdealClassTemplate[] {
  if (m.kind !== 'content' || m.payload.content_kind !== 'ideal-class-pack') return [];
  const classes = m.payload.classes;
  return Array.isArray(classes) ? (classes as IdealClassTemplate[]) : [];
}

export interface OrientationCard {
  heading: string;
  body: string[];
  link: { label: string; url: string };
}

export function orientationCard(m: ModuleManifest): OrientationCard | null {
  if (m.kind !== 'content' || m.payload.content_kind !== 'orientation-card') return null;
  const c = m.payload.card as OrientationCard | undefined;
  return c && typeof c.heading === 'string' && Array.isArray(c.body)
      && typeof c.link?.url === 'string' ? c : null;
}

// ── the first-party modules (v0 ships in-repo; SX-registry discovery is read-only later) ────
// Both are constructs of the founding personas, covered by ACTIVE genesis intents
// (starl3n-Main-v3.0 · LinkDigital-Main-v1.0 -- ooi_social/genesis/sois.csv).
export const FIRST_PARTY: ModuleManifest[] = [
  {
    module_id: 'ideal-class-pack-craft',
    kind: 'content',
    version: '0.1.0',
    title: 'ideal classes · the craft pack',
    description: 'Three further shapes of confinement for the causal-todo — craft (a daily cadence), '
      + 'stewardship (a deadline), observation (a rolling average). Adopt the ones that fit your ideal.',
    author_persona: 'LinkDigital',
    soi_id: 'LinkDigital-Main-v1.0',
    surfaces: ['domicile'],
    state_scopes: [{ scope: 'adopted', jurisdiction: 'memory' }],
    payload: {
      content_kind: 'ideal-class-pack',
      classes: [
        { id: 'craft', label: 'craft',
          confinement: { kind: 'cadence', perDay: 1, horizonDays: 7 }, rank: 5 },
        { id: 'stewardship', label: 'stewardship',
          confinement: { kind: 'deadline', hours: 72 }, rank: 6 },
        { id: 'observation', label: 'observation',
          confinement: { kind: 'rolling', target: 1, windowDays: 14 }, rank: 7 },
      ] satisfies IdealClassTemplate[],
    },
  },
  {
    module_id: 'sx-orientation',
    kind: 'content',
    version: '0.1.0',
    title: 'the SX accord · an orientation',
    description: 'What the social experience is: personas, statements of intent over time, and '
      + 'the constructs that embody them — read from your jurisdiction’s SX node.',
    author_persona: 'starl3n',
    soi_id: 'starl3n-Main-v3.0',
    surfaces: ['observatory'],
    state_scopes: [],
    payload: {
      content_kind: 'orientation-card',
      card: {
        heading: 'the accord, in three orientations',
        body: [
          'An SX node keeps the accord: each persona’s statement of intent over time (the '
            + 'version tree), and the constructs — non-categorised embodiments — each bound to '
            + 'the intent that covers it, written [persona]—[construct].',
          'Atlas is being: the map of personas and intents by areas of work. Observatory is '
            + 'knowing: your interests, with the chosen ingress of others’. Domicile is the '
            + 'projection: your twin, from this device toward the 0–1 diode.',
          'Your acts here stay on-device. The connect act opens pull-only sync; the grounding '
            + 'act (witnessed) comes later, and only ever by your explicit opt-in.',
        ],
        link: { label: 'open the SX surface', url: 'https://dev.opendata.ly/sx' },
      } satisfies OrientationCard,
    },
  },
];
