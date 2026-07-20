// THE LOCAL DYNAMICS AT ACT TIME (LM-1 R1, sealed LM1-S3 -- design doc §1).
// =================================================================================================
// Committing an ideal / settling an atom happens IN a jurisdiction: this module assembles, from
// the sync cache only (never a live call -- act time stays on-device), the context an act
// orients to:
//
//   covering candidates -- the active statements of intent an act could fall under (the chosen
//                          personas of interest; all active intents when none are chosen);
//   the ingress         -- who is active in the jurisdiction, and at what intent;
//   the standing        -- which node the read came from, as of when, and whether it is stale
//                          (the accord never asserts an unwitnessed present).
//
// Pure module -- takes the cached /sx/registry JSON (ooi_social schema v0) as data.

export interface SxPersona {
  persona_id: string;
  display_name: string;
  description: string;
  date_created: string;
  status: string;
}

export interface SxSoI {
  soi_id: string;
  persona_id: string;
  branch: string;
  version: string;
  title: string;
  status: string;
  date_published: string;
  witness: string;
  [extra: string]: unknown;
}

export interface SxRegistry {
  summary?: { personas: number; sois: number; constructs: number; [extra: string]: unknown };
  personas: SxPersona[];
  sois: SxSoI[];
  constructs: Array<Record<string, unknown>>;
}

export interface CoveringCandidate {
  soi_id: string;
  persona_id: string;
  title: string;
  branch: string;
  version: string;
  witness: string;
}

export interface IngressRow {
  persona_id: string;
  display_name: string;
  activeSois: number;
  latest: string; // the newest active intent's soi_id ('' when none)
}

export interface Standing {
  url: string;
  asOf: number;   // epoch ms the registry was actually fetched
  stale: boolean;
}

export interface LocalDynamics {
  covering: CoveringCandidate[];
  ingress: IngressRow[];
  standing: Standing;
}

const activeSois = (reg: SxRegistry): SxSoI[] =>
  (reg.sois ?? []).filter((s) => s.status === 'active');

const newestFirst = (a: SxSoI, b: SxSoI): number =>
  (b.date_published || '').localeCompare(a.date_published || '');

export function localDynamics(reg: SxRegistry, personasOfInterest: string[],
                              standing: Standing): LocalDynamics {
  const active = activeSois(reg).sort(newestFirst);
  const chosen = new Set(personasOfInterest);
  const coveringSois = chosen.size ? active.filter((s) => chosen.has(s.persona_id)) : active;
  const covering: CoveringCandidate[] = coveringSois.map((s) => ({
    soi_id: s.soi_id, persona_id: s.persona_id, title: s.title,
    branch: s.branch || 'Main', version: s.version, witness: s.witness,
  }));

  const ingress: IngressRow[] = (reg.personas ?? []).map((p) => {
    const own = active.filter((s) => s.persona_id === p.persona_id);
    return { persona_id: p.persona_id, display_name: p.display_name,
             activeSois: own.length, latest: own[0]?.soi_id ?? '' };
  });

  return { covering, ingress, standing };
}
