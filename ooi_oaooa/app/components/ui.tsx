// Shared, dependency-free UI primitives for the three-section layout (Domicile / Observatory / Atlas).
// A section is a "hub" of feature cards; a live card opens its feature behind a back bar. Adding a feature is
// just one more <FeatureCard> + a screen -- the layout is built to be extended.

import { type ReactNode } from 'react';
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { C } from '../lib/theme';

export function SectionScroll({ children }: { children: ReactNode }) {
  return (
    <ScrollView style={s.scroll} contentContainerStyle={s.wrap} keyboardShouldPersistTaps="handled">
      {children}
    </ScrollView>
  );
}

export function Intro({ title, sub }: { title: string; sub: string }) {
  return (
    <View style={s.intro}>
      <Text style={s.introTitle}>{title}</Text>
      <Text style={s.introSub}>{sub}</Text>
    </View>
  );
}

export type Status = 'live' | 'soon';

export function FeatureCard({ title, desc, status, onPress }: {
  title: string;
  desc: string;
  status: Status;
  onPress?: () => void;
}) {
  const live = status === 'live';
  return (
    <TouchableOpacity
      style={[s.card, !live && s.cardSoon]}
      onPress={live ? onPress : undefined}
      activeOpacity={live ? 0.7 : 1}
      disabled={!live}
    >
      <View style={s.cardHead}>
        <Text style={s.cardTitle}>{title}</Text>
        <View style={[s.badge, live ? s.badgeLive : s.badgeSoon]}>
          <Text style={[s.badgeText, { color: live ? C.green : C.dim }]}>{live ? 'live' : 'soon'}</Text>
        </View>
      </View>
      <Text style={s.cardDesc}>{desc}</Text>
      {live && <Text style={s.cardOpen}>open →</Text>}
    </TouchableOpacity>
  );
}

export function BackBar({ title, onBack }: { title: string; onBack: () => void }) {
  return (
    <View style={s.backBar}>
      <TouchableOpacity onPress={onBack} style={s.backBtn} hitSlop={{ top: 10, bottom: 10, left: 10, right: 10 }}>
        <Text style={s.backText}>‹ back</Text>
      </TouchableOpacity>
      <Text style={s.backTitle}>{title}</Text>
    </View>
  );
}

const s = StyleSheet.create({
  scroll: { flex: 1 },
  wrap: { padding: 22, paddingTop: 16, gap: 12 },
  intro: { gap: 6, marginBottom: 2 },
  introTitle: { color: C.amber, fontSize: 24, fontWeight: '700', letterSpacing: 0.5 },
  introSub: { color: C.dim, fontSize: 13, lineHeight: 19 },

  card: { backgroundColor: C.panel, borderColor: C.edge, borderWidth: 1, borderRadius: 12, padding: 14, gap: 6 },
  cardSoon: { opacity: 0.55 },
  cardHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  cardTitle: { color: C.ink, fontSize: 16, fontWeight: '600', flex: 1 },
  badge: { borderRadius: 10, paddingHorizontal: 8, paddingVertical: 2, borderWidth: 1 },
  badgeLive: { borderColor: C.green },
  badgeSoon: { borderColor: C.edge },
  badgeText: { fontSize: 10, fontWeight: '700', letterSpacing: 0.5 },
  cardDesc: { color: C.dim, fontSize: 12.5, lineHeight: 18 },
  cardOpen: { color: C.amber, fontSize: 12.5, fontWeight: '600', marginTop: 2 },

  backBar: { flexDirection: 'row', alignItems: 'center', gap: 12, paddingHorizontal: 22, paddingVertical: 10,
             borderBottomColor: C.edge, borderBottomWidth: 1 },
  backBtn: { paddingVertical: 2 },
  backText: { color: C.amber, fontSize: 14, fontWeight: '600' },
  backTitle: { color: C.ink, fontSize: 14, fontWeight: '600' },
});
