// The self face -- the private, self-referential causal-todo (OaOooa phase C / C1).
// =================================================================================================
// Three projections, made operable:
//   ideal  -- the mission + the confining classes (chosen per agreement); the ideal "confines" what counts.
//   aught  -- per open agreement: log progress, take an alt-path (an allowed alternative -- no penalty),
//             defer (a slip -- small cost), or settle.
//   actual -- the graded coherence (fitness) of each settled agreement, aggregated into the story of fitness.
// Everything here is local + private (lib/self-store -> AsyncStorage). No network, no native core.

import { useEffect, useState } from 'react';
import { ScrollView, StyleSheet, Text, TextInput, TouchableOpacity, View } from 'react-native';
import { C } from '../lib/theme';
import {
  aggregate, fitness, isOpen, logAught, makeAtom, settle,
  type Atom, type AughtKind, type Grade, type IdealClass,
} from '../lib/self';
import { loadSelf, saveSelf, type SelfState } from '../lib/self-store';
import {
  FIRST_PARTY, idealClassTemplates, isActive, moduleWrite, validateManifest,
  type Activation, type IdealClassTemplate,
} from '../lib/modules';
import { asyncKV, loadActivations } from '../lib/jurisdiction-store';
import LocalDynamicsPanel from './LocalDynamicsPanel';

const gradeColor = (g: Grade): string =>
  g === 'aligned' ? C.green : g === 'partial' ? C.pending : g === 'pending' ? C.amber : C.red;

const gradeOfValue = (v: number): Grade => (v >= 0.75 ? 'aligned' : v >= 0.4 ? 'partial' : 'adrift');
const pct = (v: number): `${number}%` => `${Math.round(v * 100)}%`;

const confLabel = (c: IdealClass): string => {
  const k = c.confinement;
  return k.kind === 'deadline' ? `within ${k.hours}h`
    : k.kind === 'cadence' ? `${k.perDay}×/day · ${k.horizonDays}d`
    : `avg ${k.target.toLocaleString()}/day · ${k.windowDays}d`;
};

const fmtDue = (ms: number): string => {
  const d = new Date(ms);
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
};

// The domicile-surface module seam: the active, validated ideal-class packs (LM-1 R2).
function activePacks(activations: Activation[]) {
  return FIRST_PARTY.flatMap((raw) => {
    const v = validateManifest(raw);
    if (!v.ok) return []; // fail-closed
    const m = v.manifest;
    return m.surfaces.includes('domicile') && isActive(activations, m.module_id)
        && idealClassTemplates(m).length ? [m] : [];
  });
}

export default function SelfScreen() {
  const [state, setState] = useState<SelfState | null>(null);
  const [text, setText] = useState('');
  const [classId, setClassId] = useState('');
  const [target, setTarget] = useState('');
  const [activations, setActivations] = useState<Activation[]>([]);

  useEffect(() => {
    loadSelf().then((s) => { setState(s); setClassId(s.ideal.classes[0]?.id ?? ''); });
    loadActivations().then(setActivations);
  }, []);

  if (!state) {
    return <View style={styles.scroll}><Text style={styles.loading}>…</Text></View>;
  }

  const persist = (next: SelfState) => { setState(next); void saveSelf(next); };
  const classOf = (id: string): IdealClass =>
    state.ideal.classes.find((c) => c.id === id) ?? state.ideal.classes[0];

  function commit() {
    const conjecture = text.trim();
    const cls = state!.ideal.classes.find((c) => c.id === classId);
    if (!conjecture || !cls) return;
    const n = Number(target.trim());
    const t = target.trim() && Number.isFinite(n) ? n : undefined;
    const atom = makeAtom(cls, conjecture, { target: t });
    persist({ ...state!, atoms: [atom, ...state!.atoms] });
    setText('');
    setTarget('');
  }

  const update = (id: string, fn: (a: Atom) => Atom) =>
    persist({ ...state, atoms: state.atoms.map((a) => (a.id === id ? fn(a) : a)) });

  const agg = aggregate(state.atoms, state.ideal);
  const open = state.atoms.filter(isOpen);
  const done = state.atoms.filter((a) => !isOpen(a));

  // Adopt a module template class into the ideal, and record the adoption in the module's own
  // scoped namespace (declared + granted + chosen -- the store refuses anything less).
  function adopt(pack: (typeof FIRST_PARTY)[number], t: IdealClassTemplate) {
    if (state!.ideal.classes.some((c) => c.id === t.id)) return;
    const next = { ...state!, ideal: { ...state!.ideal, classes: [...state!.ideal.classes, t] } };
    persist(next);
    const adoptedIds = idealClassTemplates(pack)
      .filter((x) => next.ideal.classes.some((c) => c.id === x.id)).map((x) => x.id);
    void moduleWrite(asyncKV, pack, activations, 'adopted', JSON.stringify(adoptedIds));
  }

  return (
    <ScrollView style={styles.scroll} contentContainerStyle={styles.wrap} keyboardShouldPersistTaps="handled">
      <Text style={styles.label}>THE MISSION — the effectual self</Text>
      <TextInput
        style={styles.mission}
        value={state.ideal.mission}
        onChangeText={(m) => setState({ ...state, ideal: { ...state.ideal, mission: m } })}
        onEndEditing={() => void saveSelf(state)}
        placeholder="the vision you're keeping faith with"
        placeholderTextColor={C.dim}
        multiline
      />

      <View style={styles.card}>
        <Text style={styles.label}>THE ACTUAL SELF — the story of fitness</Text>
        <View style={styles.fitHead}>
          <Text style={[styles.fitBig, { color: gradeColor(gradeOfValue(agg.overall)) }]}>{pct(agg.overall)}</Text>
          <Text style={styles.dim}>across {agg.measured} settled agreement{agg.measured === 1 ? '' : 's'}</Text>
        </View>
        {state.ideal.classes.map((c) => (
          <View key={c.id} style={styles.barRow}>
            <Text style={styles.barLabel}>{c.label}</Text>
            <View style={styles.barTrack}>
              <View style={[styles.barFill, { width: pct(agg.byClass[c.id] ?? 0) }]} />
            </View>
            <Text style={styles.barPct}>{c.id in agg.byClass ? pct(agg.byClass[c.id]) : '—'}</Text>
          </View>
        ))}
      </View>

      <LocalDynamicsPanel />

      <View style={styles.card}>
        <Text style={styles.label}>A NEW AGREEMENT — the ideal-is</Text>
        <TextInput
          style={styles.input}
          value={text}
          onChangeText={setText}
          placeholder="e.g. walk 10,000 steps today"
          placeholderTextColor={C.dim}
        />
        <View style={styles.chips}>
          {state.ideal.classes.map((c) => (
            <TouchableOpacity
              key={c.id}
              style={[styles.chip, classId === c.id && styles.chipOn]}
              onPress={() => setClassId(c.id)}
            >
              <Text style={[styles.chipText, classId === c.id && styles.chipTextOn]}>{c.label}</Text>
            </TouchableOpacity>
          ))}
        </View>
        <Text style={styles.confine}>confined: {confLabel(classOf(classId))}</Text>
        <View style={styles.composerRow}>
          <TextInput
            style={[styles.input, styles.targetInput]}
            value={target}
            onChangeText={setTarget}
            placeholder="target (optional)"
            placeholderTextColor={C.dim}
            keyboardType="numeric"
          />
          <TouchableOpacity style={styles.commit} onPress={commit}>
            <Text style={styles.commitText}>commit →</Text>
          </TouchableOpacity>
        </View>
      </View>

      {/* the module seam (domicile surface): adoptable ideal-class templates */}
      {activePacks(activations).map((pack) => {
        const fresh = idealClassTemplates(pack)
          .filter((t) => !state.ideal.classes.some((c) => c.id === t.id));
        if (!fresh.length) return null;
        return (
          <View key={pack.module_id} style={styles.card}>
            <Text style={styles.label}>FROM THE MODULE — {pack.title}</Text>
            <Text style={styles.dim}>Further shapes of confinement; adopt what fits your ideal.</Text>
            <View style={styles.chips}>
              {fresh.map((t) => (
                <TouchableOpacity key={t.id} style={styles.chip} onPress={() => adopt(pack, t)}>
                  <Text style={styles.chipText}>+ {t.label}</Text>
                </TouchableOpacity>
              ))}
            </View>
          </View>
        );
      })}

      {open.length > 0 && <Text style={styles.section}>OPEN — the aught-to</Text>}
      {open.map((a) => (
        <AtomCard
          key={a.id}
          atom={a}
          cls={classOf(a.classId)}
          onLog={(kind, value) => update(a.id, (x) => logAught(x, { kind, value }))}
          onSettle={() => update(a.id, (x) => settle(x))}
        />
      ))}

      {done.length > 0 && <Text style={styles.section}>SETTLED — the actual-is</Text>}
      {done.map((a) => {
        const f = fitness(a, classOf(a.classId));
        return (
          <View key={a.id} style={[styles.card, styles.doneCard]}>
            <View style={styles.atomHead}>
              <Text style={styles.atomTitle}>{a.idealIs}</Text>
              <View style={[styles.gradeChip, { borderColor: gradeColor(f.grade) }]}>
                <Text style={[styles.gradeText, { color: gradeColor(f.grade) }]}>{pct(f.value)}</Text>
              </View>
            </View>
            <Text style={styles.dim}>{classOf(a.classId).label} · {f.grade}</Text>
          </View>
        );
      })}

      {state.atoms.length === 0 && (
        <Text style={styles.empty}>
          No agreements yet. The ideal you choose confines what's possible — a tighter ideal is easier to keep
          faith with. Commit your first one above; it stays entirely on this device.
        </Text>
      )}

      <View style={{ height: 48 }} />
    </ScrollView>
  );
}

function AtomCard({ atom, cls, onLog, onSettle }: {
  atom: Atom;
  cls: IdealClass;
  onLog: (kind: AughtKind, value?: number) => void;
  onSettle: () => void;
}) {
  const [amt, setAmt] = useState('');
  const f = fitness(atom, cls);
  const quantitative = cls.confinement.kind === 'rolling' || atom.target != null;

  const amount = (): number | undefined => {
    const n = Number(amt.trim());
    return amt.trim() && Number.isFinite(n) ? n : undefined;
  };
  const log = (kind: AughtKind) => { onLog(kind, amount()); setAmt(''); };

  return (
    <View style={styles.card}>
      <View style={styles.atomHead}>
        <Text style={styles.atomTitle}>{atom.idealIs}</Text>
        <View style={[styles.gradeChip, { borderColor: gradeColor(f.grade) }]}>
          <Text style={[styles.gradeText, { color: gradeColor(f.grade) }]}>
            {f.grade === 'pending' ? '…' : pct(f.value)}
          </Text>
        </View>
      </View>
      <Text style={styles.dim}>
        {cls.label} · due {fmtDue(atom.dueAt)}{atom.aught.length ? ` · ${atom.aught.length} events` : ''}
      </Text>
      <View style={styles.actions}>
        {quantitative && (
          <TextInput
            style={[styles.input, styles.amt]}
            value={amt}
            onChangeText={setAmt}
            placeholder="amt"
            placeholderTextColor={C.dim}
            keyboardType="numeric"
          />
        )}
        <TouchableOpacity style={styles.act} onPress={() => log('progress')}>
          <Text style={styles.actText}>+ progress</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.act} onPress={() => log('alt-path')}>
          <Text style={styles.actText}>alt-path</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.act} onPress={() => onLog('defer')}>
          <Text style={styles.actText}>defer</Text>
        </TouchableOpacity>
        <TouchableOpacity style={[styles.act, styles.settleAct]} onPress={onSettle}>
          <Text style={[styles.actText, styles.settleText]}>settle</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  scroll: { flex: 1 },
  wrap: { padding: 22, paddingTop: 12, gap: 12 },
  loading: { color: C.dim, padding: 24 },
  label: { color: C.dim, fontSize: 10, letterSpacing: 1.5, fontWeight: '600' },
  mission: { color: C.amber, fontSize: 16, fontWeight: '600', lineHeight: 22, paddingVertical: 4 },
  card: { backgroundColor: C.panel, borderColor: C.edge, borderWidth: 1, borderRadius: 12, padding: 14, gap: 8 },
  dim: { color: C.dim, fontSize: 12 },

  fitHead: { flexDirection: 'row', alignItems: 'baseline', gap: 10 },
  fitBig: { fontSize: 30, fontWeight: '800' },
  barRow: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  barLabel: { color: C.ink, fontSize: 12, width: 64 },
  barTrack: { flex: 1, height: 6, backgroundColor: C.edge, borderRadius: 3, overflow: 'hidden' },
  barFill: { height: 6, backgroundColor: C.green, borderRadius: 3 },
  barPct: { color: C.dim, fontSize: 11, width: 36, textAlign: 'right' },

  input: { backgroundColor: C.bg, borderColor: C.edge, borderWidth: 1, borderRadius: 8, color: C.ink,
           paddingHorizontal: 10, paddingVertical: 8, fontSize: 14 },
  chips: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  chip: { borderColor: C.edge, borderWidth: 1, borderRadius: 16, paddingHorizontal: 12, paddingVertical: 6 },
  chipOn: { backgroundColor: C.amber, borderColor: C.amber },
  chipText: { color: C.dim, fontSize: 12.5 },
  chipTextOn: { color: C.bg, fontWeight: '700' },
  confine: { color: C.pending, fontSize: 11.5, fontStyle: 'italic' },
  composerRow: { flexDirection: 'row', gap: 8, alignItems: 'center' },
  targetInput: { flex: 1 },
  commit: { backgroundColor: C.amber, borderRadius: 8, paddingHorizontal: 16, paddingVertical: 10 },
  commitText: { color: C.bg, fontWeight: '700', fontSize: 14 },

  section: { color: C.dim, fontSize: 10, letterSpacing: 1.5, fontWeight: '600', marginTop: 6 },
  atomHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 },
  atomTitle: { color: C.ink, fontSize: 15, fontWeight: '600', flex: 1 },
  gradeChip: { borderWidth: 1, borderRadius: 12, paddingHorizontal: 8, paddingVertical: 2 },
  gradeText: { fontSize: 12, fontWeight: '700' },
  doneCard: { opacity: 0.7 },

  actions: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, alignItems: 'center', marginTop: 2 },
  amt: { width: 64, paddingVertical: 6 },
  act: { borderColor: C.edge, borderWidth: 1, borderRadius: 8, paddingHorizontal: 10, paddingVertical: 6 },
  actText: { color: C.ink, fontSize: 12.5 },
  settleAct: { borderColor: C.green },
  settleText: { color: C.green, fontWeight: '700' },

  empty: { color: C.dim, fontSize: 13, lineHeight: 19, marginTop: 4 },
});
