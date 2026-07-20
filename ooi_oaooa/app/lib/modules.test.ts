// Unit checks for the module grammar v0 (lib/modules.ts).
//   Run from ooi_oaooa/app:  npx tsx lib/modules.test.ts
//
// Pure logic -- no Expo, no network. Verifies, in order of the grammar (sealed LM1-S4):
//   fail-closed   -- unknown kinds / surfaces / jurisdictions / content kinds / top-level
//                    fields all REFUSE; the two first-party manifests validate;
//   the grants triple -- DECLARES (the manifest) -> GRANTS (memory yes; compute + sx refused
//                    at v0 with the reason naming what unlocks them) -> CHOOSES (activation);
//   the scoped store -- writes land only inside a declared + granted + chosen namespace, under
//                    the ooi_module_<id>_v1:<scope> key.

import {
  FIRST_PARTY, activate, deactivate, grantsFor, idealClassTemplates, isActive,
  moduleEmbodiment, moduleRead, moduleWrite, orientationCard, storageKeyFor, validateManifest,
  type ModuleManifest,
} from './modules';
import type { KV } from './sync';

const T0 = 1_750_000_000_000;

let fails = 0;
function check(name: string, got: unknown, want: unknown) {
  const ok = got === want;
  if (!ok) { console.error(`FAIL ${name}\n  want: ${JSON.stringify(want)}\n  got:  ${JSON.stringify(got)}`); fails++; }
  else console.log(`ok   ${name} = ${JSON.stringify(got)}`);
}

function fakeKV(): KV & { map: Map<string, string> } {
  const map = new Map<string, string>();
  return { map, get: async (k) => map.get(k) ?? null, set: async (k, v) => { map.set(k, v); } };
}

const base = (): Record<string, unknown> => ({
  module_id: 'test-mod', kind: 'content', version: '0.1.0', title: 't', description: 'd',
  author_persona: 'starl3n', soi_id: 'starl3n-Main-v3.0', surfaces: ['domicile'],
  state_scopes: [{ scope: 'notes', jurisdiction: 'memory' }],
  payload: { content_kind: 'orientation-card',
             card: { heading: 'h', body: ['b'], link: { label: 'l', url: 'https://x' } } },
});

const reason = (m: unknown): string => {
  const v = validateManifest(m);
  return v.ok ? '' : v.reason;
};

(async () => {
  // 1 · the first-party manifests validate, and read as constructs (the em-dash embodiment)
  {
    check('first-party count', FIRST_PARTY.length, 2);
    for (const m of FIRST_PARTY) check(`first-party valid: ${m.module_id}`, validateManifest(m).ok, true);
    check('pack embodiment', moduleEmbodiment(FIRST_PARTY[0]), 'LinkDigital—ideal-class-pack-craft');
    check('card embodiment', moduleEmbodiment(FIRST_PARTY[1]), 'starl3n—sx-orientation');
    check('pack covered by an active intent', FIRST_PARTY[0].soi_id, 'LinkDigital-Main-v1.0');
    check('card covered by an active intent', FIRST_PARTY[1].soi_id, 'starl3n-Main-v3.0');
    check('pack has 3 classes', idealClassTemplates(FIRST_PARTY[0]).length, 3);
    check('card payload reads', orientationCard(FIRST_PARTY[1])?.heading,
          'the accord, in three orientations');
    check('card reader refuses the pack', orientationCard(FIRST_PARTY[0]), null);
    check('pack reader refuses the card', idealClassTemplates(FIRST_PARTY[1]).length, 0);
  }

  // 2 · fail-closed: everything the loader does not fully understand REFUSES
  {
    check('valid base passes', validateManifest(base()).ok, true);
    check('refuse unknown kind', reason({ ...base(), kind: 'plugin' }).includes('unknown kind'), true);
    check('refuse unknown surface', reason({ ...base(), surfaces: ['domicile', 'cockpit'] })
          .includes('unknown surface'), true);
    check('refuse empty surfaces', reason({ ...base(), surfaces: [] }).includes('surfaces'), true);
    check('refuse unknown jurisdiction',
          reason({ ...base(), state_scopes: [{ scope: 's', jurisdiction: 'cloud' }] })
          .includes('unknown jurisdiction'), true);
    check('refuse unknown top-level field',
          reason({ ...base(), autorun: true }).includes('unknown field'), true);
    check('refuse unknown scope field',
          reason({ ...base(), state_scopes: [{ scope: 's', jurisdiction: 'memory', ttl: 9 }] })
          .includes('unknown scope field'), true);
    check('refuse unknown content_kind',
          reason({ ...base(), payload: { content_kind: 'widget' } }).includes('content_kind'), true);
    check('refuse missing module_id', reason({ ...base(), module_id: '' }).includes('module_id'), true);
    check('refuse non-slug module_id',
          reason({ ...base(), module_id: 'Bad Name' }).includes('slug'), true);
    check('refuse array payload', reason({ ...base(), payload: [] }).includes('payload'), true);
    check('refuse non-object', validateManifest('nope').ok, false);
    check('experiment-binding needs a url',
          reason({ ...base(), kind: 'experiment-binding', payload: {} })
          .includes('experiment_url'), true);
    const eb = validateManifest({ ...base(), kind: 'experiment-binding',
                                  payload: { experiment_url: 'https://dev.opendata.ai/horizon' } });
    check('experiment-binding valid', eb.ok, true);
  }

  // 3 · the GRANTS leg: memory granted; compute + sx refused at v0, each reason naming the
  //     unlock (C2 the grounding; the twin)
  {
    const m = validateManifest({
      ...base(),
      state_scopes: [
        { scope: 'a', jurisdiction: 'memory' },
        { scope: 'b', jurisdiction: 'compute' },
        { scope: 'c', jurisdiction: 'sx' },
      ],
    });
    if (!m.ok) throw new Error('fixture failed to validate');
    const g = grantsFor(m.manifest);
    check('memory granted', g[0].granted, true);
    check('compute refused', g[1].granted, false);
    check('compute reason names C2', g[1].reason?.includes('C2') ?? false, true);
    check('sx refused', g[2].granted, false);
    check('sx reason names the twin', g[2].reason?.includes('twin') ?? false, true);
  }

  // 4 · the CHOOSES leg: activation is the persona's act, idempotent and revocable
  {
    let list = activate([], 'test-mod', T0);
    list = activate(list, 'test-mod', T0 + 5); // idempotent
    check('activated once', list.length, 1);
    check('activatedAt kept', list[0].activatedAt, T0);
    check('isActive true', isActive(list, 'test-mod'), true);
    list = deactivate(list, 'test-mod');
    check('deactivated', isActive(list, 'test-mod'), false);
  }

  // 5 · the scoped store: declared + granted + chosen, or nothing
  {
    const kv = fakeKV();
    const v = validateManifest(base());
    if (!v.ok) throw new Error('fixture failed to validate');
    const m = v.manifest;

    const before = await moduleWrite(kv, m, [], 'notes', 'x');
    check('write before choosing refused', before.ok, false);
    check('refusal names the choice', !before.ok && before.reason.includes('not chosen'), true);

    const active = activate([], m.module_id, T0);
    const undeclared = await moduleWrite(kv, m, active, 'other', 'x');
    check('undeclared scope refused', undeclared.ok, false);

    const okWrite = await moduleWrite(kv, m, active, 'notes', 'hello');
    check('declared+granted+chosen writes', okWrite.ok, true);
    check('the namespace is scoped', await kv.get('ooi_module_test-mod_v1:notes'), 'hello');
    check('storageKeyFor matches', storageKeyFor('test-mod', 'notes'), 'ooi_module_test-mod_v1:notes');

    const rd = await moduleRead(kv, m, active, 'notes');
    check('read back', rd.ok ? rd.value : null, 'hello');

    const revoked = await moduleRead(kv, m, deactivate(active, m.module_id), 'notes');
    check('read after deactivation refused', revoked.ok, false);

    // an ungranted jurisdiction refuses the write even when declared + chosen
    const mv = validateManifest({ ...base(), state_scopes: [{ scope: 'up', jurisdiction: 'sx' }] });
    if (!mv.ok) throw new Error('fixture failed to validate');
    const sxWrite = await moduleWrite(kv, mv.manifest, activate([], 'test-mod', T0), 'up', 'x');
    check('ungranted jurisdiction refused', sxWrite.ok, false);
    check('ungranted reason surfaces', !sxWrite.ok && sxWrite.reason.includes('twin'), true);
  }

  console.log(fails ? `\n${fails} FAILED` : '\nall module checks passed');
  if (fails) process.exit(1);
})();
