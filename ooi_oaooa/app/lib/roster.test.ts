// Unit checks for the jurisdiction roster (lib/roster.ts).
//   Run from ooi_oaooa/app:  npx tsx lib/roster.test.ts
//
// Pure logic -- no Expo, no network. Verifies: the defaults ship CLOSED (both live nodes on the
// roster, neither connected); the connect act opens exactly one node and revocation closes it
// again; add/remove; the personas-of-interest membrane; and the fail-safe parse (corrupt state
// must never open a connection).

import {
  addNode, addPersonaOfInterest, canEgress, connectNode, connectedNodes, defaultRoster,
  normalizeUrl, parseRoster, removeNode, removePersonaOfInterest, revokeNode,
} from './roster';

const T0 = 1_750_000_000_000;

let fails = 0;
function check(name: string, got: unknown, want: unknown) {
  const ok = got === want;
  if (!ok) { console.error(`FAIL ${name}\n  want: ${JSON.stringify(want)}\n  got:  ${JSON.stringify(got)}`); fails++; }
  else console.log(`ok   ${name} = ${JSON.stringify(got)}`);
}

// 1 · the defaults: both live nodes present, BOTH CLOSED -- stage 0 of the diode
{
  const r = defaultRoster(T0);
  check('default node count', r.nodes.length, 2);
  check('default ox url', r.nodes[0].url, 'https://dev.opendata.ai');
  check('default sx url', r.nodes[1].url, 'https://dev.opendata.ly');
  check('default ox CLOSED', r.nodes[0].connectedAt, null);
  check('default sx CLOSED', r.nodes[1].connectedAt, null);
  check('default connected count', connectedNodes(r).length, 0);
  check('default egress refused (ox)', canEgress(r, 'https://dev.opendata.ai'), false);
  check('default egress refused (sx)', canEgress(r, 'https://dev.opendata.ly'), false);
  check('default personas empty', r.personasOfInterest.length, 0);
}

// 2 · THE CONNECT ACT -- explicit, per-node; the other node stays closed
{
  const r = connectNode(defaultRoster(T0), 'https://dev.opendata.ly', T0 + 1000);
  check('connect act opens sx', canEgress(r, 'https://dev.opendata.ly'), true);
  check('connect act recorded', r.nodes[1].connectedAt, T0 + 1000);
  check('ox remains closed', canEgress(r, 'https://dev.opendata.ai'), false);
  check('connected count 1', connectedNodes(r).length, 1);
}

// 3 · revocation closes the diode again -- the act is never a standing rule
{
  let r = connectNode(defaultRoster(T0), 'https://dev.opendata.ly', T0 + 1000);
  r = revokeNode(r, 'https://dev.opendata.ly');
  check('revoked -> CLOSED', r.nodes[1].connectedAt, null);
  check('revoked egress refused', canEgress(r, 'https://dev.opendata.ly'), false);
}

// 4 · add/remove nodes; URLs normalize (trailing slash); duplicates refused
{
  let r = addNode(defaultRoster(T0), 'https://sx.example.org/', 'sx', T0 + 5);
  check('added node count', r.nodes.length, 3);
  check('added url normalized', r.nodes[2].url, 'https://sx.example.org');
  check('added node CLOSED', r.nodes[2].connectedAt, null);
  const dup = addNode(r, 'https://sx.example.org', 'sx', T0 + 6);
  check('duplicate refused', dup.nodes.length, 3);
  r = removeNode(r, 'https://sx.example.org/');
  check('removed node count', r.nodes.length, 2);
  check('normalizeUrl strips slashes', normalizeUrl('https://a.b//'), 'https://a.b');
}

// 5 · personas of interest -- the chosen ingress
{
  let r = addPersonaOfInterest(defaultRoster(T0), 'starl3n');
  r = addPersonaOfInterest(r, 'starl3n'); // duplicate refused
  check('persona added once', r.personasOfInterest.length, 1);
  check('persona id kept', r.personasOfInterest[0], 'starl3n');
  r = removePersonaOfInterest(r, 'starl3n');
  check('persona removed', r.personasOfInterest.length, 0);
}

// 6 · the fail-safe parse: a valid round-trip survives; corruption yields null (never an
//     accidentally-open roster)
{
  const r = connectNode(defaultRoster(T0), 'https://dev.opendata.ly', T0 + 1000);
  const back = parseRoster(JSON.stringify(r));
  check('round-trip parses', back !== null, true);
  check('round-trip keeps the act', back ? canEgress(back, 'https://dev.opendata.ly') : false, true);
  check('corrupt json -> null', parseRoster('{nope'), null);
  check('wrong shape -> null', parseRoster('{"domicile":"elsewhere","nodes":[],"personasOfInterest":[]}'), null);
  check('bad node kind -> null',
        parseRoster('{"domicile":"this-device","nodes":[{"url":"x","kind":"cx","addedAt":1,"connectedAt":null}],"personasOfInterest":[]}'),
        null);
  check('bad connectedAt -> null',
        parseRoster('{"domicile":"this-device","nodes":[{"url":"x","kind":"ox","addedAt":1,"connectedAt":"yes"}],"personasOfInterest":[]}'),
        null);
}

console.log(fails ? `\n${fails} FAILED` : '\nall roster checks passed');
if (fails) process.exit(1);
