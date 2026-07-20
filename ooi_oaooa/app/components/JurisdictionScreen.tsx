// Your jurisdiction (LM-1 R1) -- the persona's SMALL, chosen roster: this device (the domicile)
// + the OX and SX nodes they elect + the personas of interest. The Observatory is the selection
// membrane: nothing is connected by default, and THE CONNECT ACT is explicit, per-node, and
// revocable. Zero egress before the act (sealed LM1-S1); the act opens PULL-ONLY sync, whose
// every read shows its honest "as of when".

import { useEffect, useState } from 'react';
import { ActivityIndicator, StyleSheet, Text, TextInput, TouchableOpacity, View } from 'react-native';
import { C } from '../lib/theme';
import {
  addNode, addPersonaOfInterest, connectNode, connectedNodes, removeNode,
  removePersonaOfInterest, revokeNode, type NodeKind, type Roster,
} from '../lib/roster';
import { lastSyncReport, type SyncReport } from '../lib/sync';
import { asyncKV, loadRoster, runSync, saveRoster } from '../lib/jurisdiction-store';
import { SectionScroll } from './ui';

const fmtWhen = (ms: number): string => {
  const d = new Date(ms);
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
};

export default function JurisdictionScreen() {
  const [roster, setRoster] = useState<Roster | null>(null);
  const [report, setReport] = useState<SyncReport | null>(null);
  const [syncing, setSyncing] = useState(false);
  const [newUrl, setNewUrl] = useState('');
  const [newKind, setNewKind] = useState<NodeKind>('sx');
  const [newPersona, setNewPersona] = useState('');

  useEffect(() => {
    loadRoster().then(setRoster);
    lastSyncReport(asyncKV).then(setReport);
  }, []);

  if (!roster) return <View style={s.pad}><Text style={s.dim}>…</Text></View>;

  const persist = (next: Roster) => { setRoster(next); void saveRoster(next); };

  async function syncNow() {
    if (!roster || syncing) return;
    setSyncing(true);
    try { setReport(await runSync(roster)); }
    finally { setSyncing(false); }
  }

  const connected = connectedNodes(roster).length;

  return (
    <SectionScroll>
      <Text style={s.lede}>
        Your jurisdiction is a small, chosen set — few strong local links, locally verified.
        Nothing is connected by default: <Text style={s.em}>the connect act</Text> is explicit,
        per-node, and revocable, and it opens <Text style={s.em}>pull-only</Text> sync. Acts you
        commit stay on this device; the witnessed grounding act comes later, only by opt-in.
      </Text>

      {/* the domicile -- stage-less */}
      <View style={s.card}>
        <View style={s.rowHead}>
          <Text style={s.nodeTitle}>this device</Text>
          <View style={[s.badge, { borderColor: C.amber }]}>
            <Text style={[s.badgeText, { color: C.amber }]}>domicile</Text>
          </View>
        </View>
        <Text style={s.dim}>The self-referential interior — your ideal, aughts and actuals. It never crosses a wire.</Text>
      </View>

      {/* the nodes */}
      {roster.nodes.map((n) => {
        const open = n.connectedAt != null;
        return (
          <View key={n.url} style={s.card}>
            <View style={s.rowHead}>
              <Text style={s.nodeTitle}>{n.url.replace(/^https?:\/\//, '')}</Text>
              <View style={[s.badge, { borderColor: open ? C.green : C.edge }]}>
                <Text style={[s.badgeText, { color: open ? C.green : C.dim }]}>{n.kind}</Text>
              </View>
            </View>
            <Text style={open ? s.stageOpen : s.dim}>
              {open ? `connected — pull-only, since ${fmtWhen(n.connectedAt!)}` : 'closed — the diode admits nothing'}
            </Text>
            <View style={s.actions}>
              {open ? (
                <TouchableOpacity style={s.act} onPress={() => persist(revokeNode(roster, n.url))}>
                  <Text style={s.actText}>revoke</Text>
                </TouchableOpacity>
              ) : (
                <TouchableOpacity style={[s.act, s.connectAct]} onPress={() => persist(connectNode(roster, n.url, Date.now()))}>
                  <Text style={[s.actText, s.connectText]}>connect — the act</Text>
                </TouchableOpacity>
              )}
              <TouchableOpacity style={s.act} onPress={() => persist(removeNode(roster, n.url))}>
                <Text style={s.actText}>remove</Text>
              </TouchableOpacity>
            </View>
          </View>
        );
      })}

      {/* add a node */}
      <View style={s.card}>
        <Text style={s.label}>ADD A NODE</Text>
        <TextInput
          style={s.input} value={newUrl} onChangeText={setNewUrl}
          placeholder="https://node.example.org" placeholderTextColor={C.dim}
          autoCapitalize="none" autoCorrect={false}
        />
        <View style={s.actions}>
          {(['ox', 'sx'] as const).map((k) => (
            <TouchableOpacity key={k} style={[s.chip, newKind === k && s.chipOn]} onPress={() => setNewKind(k)}>
              <Text style={[s.chipText, newKind === k && s.chipTextOn]}>{k}</Text>
            </TouchableOpacity>
          ))}
          <TouchableOpacity
            style={s.act}
            onPress={() => { if (newUrl.trim()) { persist(addNode(roster, newUrl, newKind, Date.now())); setNewUrl(''); } }}
          >
            <Text style={s.actText}>add (closed)</Text>
          </TouchableOpacity>
        </View>
      </View>

      {/* personas of interest -- the chosen ingress */}
      <View style={s.card}>
        <Text style={s.label}>PERSONAS OF INTEREST — the chosen ingress</Text>
        <Text style={s.dim}>Sync pulls these personas' full SX reads; their active intents orient your acts.</Text>
        <View style={s.actions}>
          {roster.personasOfInterest.map((p) => (
            <TouchableOpacity key={p} style={s.chip} onPress={() => persist(removePersonaOfInterest(roster, p))}>
              <Text style={s.chipText}>{p} ×</Text>
            </TouchableOpacity>
          ))}
        </View>
        <View style={s.composerRow}>
          <TextInput
            style={[s.input, { flex: 1 }]} value={newPersona} onChangeText={setNewPersona}
            placeholder="persona id — e.g. starl3n" placeholderTextColor={C.dim}
            autoCapitalize="none" autoCorrect={false}
          />
          <TouchableOpacity
            style={s.act}
            onPress={() => { if (newPersona.trim()) { persist(addPersonaOfInterest(roster, newPersona)); setNewPersona(''); } }}
          >
            <Text style={s.actText}>choose</Text>
          </TouchableOpacity>
        </View>
      </View>

      {/* sync */}
      <TouchableOpacity
        style={[s.syncBtn, (connected === 0 || syncing) && s.syncBtnOff]}
        onPress={() => void syncNow()}
        disabled={connected === 0 || syncing}
      >
        {syncing ? <ActivityIndicator color={C.bg} /> : (
          <Text style={s.syncText}>
            {connected === 0 ? 'sync — no connect act standing' : `sync now — pull-only, ${connected} node${connected === 1 ? '' : 's'}`}
          </Text>
        )}
      </TouchableOpacity>

      {report && (
        <View style={s.card}>
          <Text style={s.label}>THE LAST SYNC — {fmtWhen(report.startedAt)} · {report.egress} pulls</Text>
          {report.reports.map((nr) => (
            <View key={nr.url} style={{ gap: 3 }}>
              <Text style={s.nodeSub}>{nr.url.replace(/^https?:\/\//, '')} · {nr.kind}</Text>
              {nr.pulls.map((p) => (
                <Text key={p.path || 'refused'} style={s.pullRow}>
                  <Text style={{ color: p.ok ? (p.stale ? C.pending : C.green) : C.red }}>
                    {p.ok ? (p.stale ? 'stale' : 'fresh') : 'failed'}
                  </Text>
                  <Text style={s.dim}>  {p.path || '(refused)'}{p.asOf ? ` · as of ${fmtWhen(p.asOf)}` : ''}</Text>
                </Text>
              ))}
            </View>
          ))}
          {report.skippedClosed.length > 0 && (
            <Text style={s.dim}>closed (no egress): {report.skippedClosed.map((u) => u.replace(/^https?:\/\//, '')).join(' · ')}</Text>
          )}
        </View>
      )}
    </SectionScroll>
  );
}

const s = StyleSheet.create({
  pad: { padding: 22 },
  lede: { color: C.dim, fontSize: 12.5, lineHeight: 18 },
  em: { color: C.ink, fontWeight: '600' },
  card: { backgroundColor: C.panel, borderColor: C.edge, borderWidth: 1, borderRadius: 12, padding: 14, gap: 8 },
  rowHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  nodeTitle: { color: C.ink, fontSize: 15, fontWeight: '600', flex: 1 },
  nodeSub: { color: C.ink, fontSize: 12.5, fontWeight: '600' },
  badge: { borderRadius: 10, paddingHorizontal: 8, paddingVertical: 2, borderWidth: 1 },
  badgeText: { fontSize: 10, fontWeight: '700', letterSpacing: 0.5 },
  dim: { color: C.dim, fontSize: 12, lineHeight: 17 },
  stageOpen: { color: C.green, fontSize: 12 },
  label: { color: C.dim, fontSize: 10, letterSpacing: 1.5, fontWeight: '600' },

  actions: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, alignItems: 'center' },
  act: { borderColor: C.edge, borderWidth: 1, borderRadius: 8, paddingHorizontal: 10, paddingVertical: 6 },
  actText: { color: C.ink, fontSize: 12.5 },
  connectAct: { borderColor: C.green },
  connectText: { color: C.green, fontWeight: '700' },

  input: { backgroundColor: C.bg, borderColor: C.edge, borderWidth: 1, borderRadius: 8, color: C.ink,
           paddingHorizontal: 10, paddingVertical: 8, fontSize: 13 },
  composerRow: { flexDirection: 'row', gap: 8, alignItems: 'center' },
  chip: { borderColor: C.edge, borderWidth: 1, borderRadius: 16, paddingHorizontal: 12, paddingVertical: 6 },
  chipOn: { backgroundColor: C.amber, borderColor: C.amber },
  chipText: { color: C.dim, fontSize: 12.5 },
  chipTextOn: { color: C.bg, fontWeight: '700' },

  syncBtn: { backgroundColor: C.amber, borderRadius: 10, paddingVertical: 13, alignItems: 'center' },
  syncBtnOff: { opacity: 0.45 },
  syncText: { color: C.bg, fontSize: 14.5, fontWeight: '700' },
  pullRow: { fontSize: 12 },
});
