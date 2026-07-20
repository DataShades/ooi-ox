// The modular inclusions (LM-1 R2) -- a module IS a construct: authored by a persona, covered
// by a statement of intent, its fitness up for synthetic agreement. v0 ships the first-party
// content modules in-repo; every manifest is validated FAIL-CLOSED at render, and the grants
// triple is shown as it is: the module DECLARES -> this device GRANTS -> you CHOOSE.

import { useState } from 'react';
import { StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { C } from '../lib/theme';
import {
  FIRST_PARTY, activate, deactivate, grantsFor, isActive, moduleEmbodiment, validateManifest,
  type Activation,
} from '../lib/modules';
import { saveActivations } from '../lib/jurisdiction-store';
import { SectionScroll } from './ui';

export default function ModulesScreen({ activations, onActivations }: {
  activations: Activation[];
  onActivations: (next: Activation[]) => void;
}) {
  const [list, setList] = useState(activations);

  const persist = (next: Activation[]) => {
    setList(next);
    onActivations(next);
    void saveActivations(next);
  };

  return (
    <SectionScroll>
      <Text style={s.lede}>
        A module is a <Text style={s.em}>construct</Text> — authored by a persona, aligned to a
        covering statement of intent, its fitness up for synthetic agreement. v0 modules are
        data, not code, and the loader is fail-closed: what it does not fully understand, it
        refuses. Activation is your act; state stays in the module's own scoped namespace.
      </Text>

      {FIRST_PARTY.map((raw) => {
        const v = validateManifest(raw);
        if (!v.ok) {
          return (
            <View key={raw.module_id ?? '?'} style={[s.card, { borderColor: C.red }]}>
              <Text style={[s.title, { color: C.red }]}>refused (fail-closed)</Text>
              <Text style={s.dim}>{v.reason}</Text>
            </View>
          );
        }
        const m = v.manifest;
        const active = isActive(list, m.module_id);
        const grants = grantsFor(m);
        return (
          <View key={m.module_id} style={s.card}>
            <View style={s.head}>
              <Text style={s.title}>{m.title}</Text>
              <View style={[s.badge, { borderColor: active ? C.green : C.edge }]}>
                <Text style={[s.badgeText, { color: active ? C.green : C.dim }]}>
                  {active ? 'active' : m.kind}
                </Text>
              </View>
            </View>
            <Text style={s.embodiment}>{moduleEmbodiment(m)} · v{m.version}</Text>
            <Text style={s.dim}>{m.description}</Text>
            <Text style={s.covering}>covering intent: {m.soi_id} · surfaces: {m.surfaces.join(' · ')}</Text>

            <View style={s.triple}>
              <Text style={s.tripleLabel}>DECLARES → GRANTS → YOU CHOOSE</Text>
              {grants.length === 0 && <Text style={s.dim}>no state — a pure content module</Text>}
              {grants.map((g) => (
                <Text key={g.scope} style={s.grantRow}>
                  <Text style={s.dim}>{g.scope} · {g.jurisdiction} — </Text>
                  <Text style={{ color: g.granted ? C.green : C.pending }}>
                    {g.granted ? 'granted' : `not yet — ${g.reason}`}
                  </Text>
                </Text>
              ))}
            </View>

            <TouchableOpacity
              style={[s.chooseBtn, active && s.chooseBtnOff]}
              onPress={() => persist(active ? deactivate(list, m.module_id)
                                            : activate(list, m.module_id, Date.now()))}
            >
              <Text style={[s.chooseText, active && s.chooseTextOff]}>
                {active ? 'deactivate' : 'activate — your choice'}
              </Text>
            </TouchableOpacity>
          </View>
        );
      })}

      <Text style={s.dim}>
        Community modules arrive via the accord — the SX registry lists them as constructs —
        once module signing lands on the CX moment-seal surface. Read-only discovery first;
        nothing loads unsigned.
      </Text>
    </SectionScroll>
  );
}

const s = StyleSheet.create({
  lede: { color: C.dim, fontSize: 12.5, lineHeight: 18 },
  em: { color: C.ink, fontWeight: '600' },
  card: { backgroundColor: C.panel, borderColor: C.edge, borderWidth: 1, borderRadius: 12, padding: 14, gap: 7 },
  head: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  title: { color: C.ink, fontSize: 15, fontWeight: '600', flex: 1 },
  badge: { borderRadius: 10, paddingHorizontal: 8, paddingVertical: 2, borderWidth: 1 },
  badgeText: { fontSize: 10, fontWeight: '700', letterSpacing: 0.5 },
  embodiment: { color: C.amber, fontSize: 12, fontFamily: 'monospace' },
  dim: { color: C.dim, fontSize: 12, lineHeight: 17 },
  covering: { color: C.pending, fontSize: 11.5, fontStyle: 'italic' },

  triple: { backgroundColor: C.bg, borderColor: C.edge, borderWidth: 1, borderRadius: 8, padding: 10, gap: 4 },
  tripleLabel: { color: C.dim, fontSize: 9.5, letterSpacing: 1.2, fontWeight: '600' },
  grantRow: { fontSize: 11.5 },

  chooseBtn: { backgroundColor: C.amber, borderRadius: 8, paddingVertical: 10, alignItems: 'center' },
  chooseBtnOff: { backgroundColor: 'transparent', borderColor: C.edge, borderWidth: 1 },
  chooseText: { color: C.bg, fontSize: 13, fontWeight: '700' },
  chooseTextOff: { color: C.dim },
});
