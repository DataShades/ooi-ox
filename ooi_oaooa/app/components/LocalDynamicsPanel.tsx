// THE LOCAL DYNAMICS AT ACT TIME (LM-1 R1, sealed LM1-S3) -- shown in the Domicile where
// agreements are committed & settled. Assembled from the SYNC CACHE only (never a live call --
// act time stays on-device): the covering-intent candidates, the ingress of the jurisdiction's
// active personas, and the standing of the read ("as of when", stale or fresh -- the accord
// never asserts an unwitnessed present).

import { useEffect, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { C } from '../lib/theme';
import { localDynamics, type LocalDynamics, type SxRegistry } from '../lib/dynamics';
import { connectedNodes } from '../lib/roster';
import { lastSyncReport, readCachedJson } from '../lib/sync';
import { asyncKV, loadRoster } from '../lib/jurisdiction-store';

type PanelState =
  | { kind: 'loading' }
  | { kind: 'no-node' }     // no SX node has a standing connect act
  | { kind: 'no-cache'; url: string } // connected, but never synced
  | { kind: 'ready'; dynamics: LocalDynamics; chosen: number };

const fmtWhen = (ms: number): string => {
  const d = new Date(ms);
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
};

export default function LocalDynamicsPanel() {
  const [state, setState] = useState<PanelState>({ kind: 'loading' });

  useEffect(() => {
    (async () => {
      const roster = await loadRoster();
      const sx = connectedNodes(roster).find((n) => n.kind === 'sx');
      if (!sx) { setState({ kind: 'no-node' }); return; }
      const cached = await readCachedJson<SxRegistry>(asyncKV, sx.url, '/sx/registry');
      if (!cached) { setState({ kind: 'no-cache', url: sx.url }); return; }
      const report = await lastSyncReport(asyncKV);
      const pull = report?.reports.find((r) => r.url === sx.url)
        ?.pulls.find((p) => p.path === '/sx/registry');
      const dynamics = localDynamics(cached.data, roster.personasOfInterest, {
        url: sx.url, asOf: cached.asOf, stale: pull?.stale ?? false,
      });
      setState({ kind: 'ready', dynamics, chosen: roster.personasOfInterest.length });
    })();
  }, []);

  if (state.kind === 'loading') return null;

  if (state.kind === 'no-node') {
    return (
      <View style={s.card}>
        <Text style={s.label}>THE LOCAL DYNAMICS — at act time</Text>
        <Text style={s.dim}>
          No SX node is connected. Take the connect act in the Observatory ("your jurisdiction")
          and your commits & settlements will orient to the jurisdiction's active intents —
          without anything about them leaving this device.
        </Text>
      </View>
    );
  }

  if (state.kind === 'no-cache') {
    return (
      <View style={s.card}>
        <Text style={s.label}>THE LOCAL DYNAMICS — at act time</Text>
        <Text style={s.dim}>
          {state.url.replace(/^https?:\/\//, '')} is connected but not yet pulled — run "sync
          now" in the Observatory to bring the jurisdiction's intents into the cache.
        </Text>
      </View>
    );
  }

  const { covering, ingress, standing } = state.dynamics;
  return (
    <View style={s.card}>
      <Text style={s.label}>THE LOCAL DYNAMICS — at act time</Text>

      <Text style={s.subhead}>
        covering-intent candidates{state.chosen ? ' (your chosen personas)' : ' (all active in the jurisdiction)'}
      </Text>
      {covering.length === 0 && <Text style={s.dim}>none active in this read.</Text>}
      {covering.slice(0, 4).map((c) => (
        <Text key={c.soi_id} style={s.row}>
          <Text style={s.soiId}>{c.soi_id}</Text>
          <Text style={s.dim}> · {c.title}</Text>
        </Text>
      ))}
      {covering.length > 4 && <Text style={s.dim}>… and {covering.length - 4} more</Text>}

      <Text style={s.subhead}>the ingress</Text>
      {ingress.map((r) => (
        <Text key={r.persona_id} style={s.row}>
          <Text style={{ color: C.ink }}>{r.display_name}</Text>
          <Text style={s.dim}>
            {' '}· {r.activeSois} active intent{r.activeSois === 1 ? '' : 's'}
            {r.latest ? ` · latest ${r.latest}` : ''}
          </Text>
        </Text>
      ))}

      <Text style={s.standing}>
        as of {fmtWhen(standing.asOf)} ·{' '}
        <Text style={{ color: standing.stale ? C.pending : C.green }}>
          {standing.stale ? 'stale (the last pull failed)' : 'fresh'}
        </Text>
        {' '}· {standing.url.replace(/^https?:\/\//, '')}
      </Text>
    </View>
  );
}

const s = StyleSheet.create({
  card: { backgroundColor: C.panel, borderColor: C.edge, borderWidth: 1, borderRadius: 12, padding: 14, gap: 6 },
  label: { color: C.dim, fontSize: 10, letterSpacing: 1.5, fontWeight: '600' },
  subhead: { color: C.amber, fontSize: 11.5, fontWeight: '600', marginTop: 4 },
  row: { fontSize: 12, lineHeight: 17 },
  soiId: { color: C.ink, fontFamily: 'monospace', fontSize: 11.5 },
  dim: { color: C.dim, fontSize: 12, lineHeight: 17 },
  standing: { color: C.dim, fontSize: 11, marginTop: 6 },
});
