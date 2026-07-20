import { useState } from 'react';
import { StatusBar } from 'expo-status-bar';
import { StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { C } from './lib/theme';
import DomicileScreen from './components/DomicileScreen';
import ObservatoryScreen from './components/ObservatoryScreen';
import AtlasScreen from './components/AtlasScreen';

type Section = 'domicile' | 'observatory' | 'atlas';

const TABS: { key: Section; label: string; glyph: string }[] = [
  { key: 'domicile', label: 'Domicile', glyph: '⌂' },
  { key: 'observatory', label: 'Observatory', glyph: '◎' },
  { key: 'atlas', label: 'Atlas', glyph: '✦' },
];

// Three depths of participation: Domicile (the self-referential interior), Observatory (the communicable /
// observable exterior), Atlas (the co-constructive context). Domicile leads -- the private entry path.
export default function App() {
  const [section, setSection] = useState<Section>('domicile');

  return (
    <View style={styles.screen}>
      <View style={styles.header}>
        <Text style={styles.brand}>OaOooa</Text>
        <Text style={styles.tagline}>a participant-scale node</Text>
      </View>

      <View style={styles.body}>
        {section === 'domicile' && <DomicileScreen />}
        {section === 'observatory' && <ObservatoryScreen />}
        {section === 'atlas' && <AtlasScreen />}
      </View>

      <View style={styles.tabbar}>
        {TABS.map((t) => {
          const on = section === t.key;
          return (
            <TouchableOpacity key={t.key} style={styles.tab} onPress={() => setSection(t.key)} activeOpacity={0.7}>
              <Text style={[styles.tabGlyph, on && styles.tabOn]}>{t.glyph}</Text>
              <Text style={[styles.tabLabel, on && styles.tabOn]}>{t.label}</Text>
            </TouchableOpacity>
          );
        })}
      </View>

      <StatusBar style="light" />
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: C.bg },
  header: {
    flexDirection: 'row', alignItems: 'baseline', gap: 10,
    paddingHorizontal: 22, paddingTop: 60, paddingBottom: 12,
    borderBottomColor: C.edge, borderBottomWidth: 1,
  },
  brand: { color: C.amber, fontSize: 22, fontWeight: '700', letterSpacing: 1 },
  tagline: { color: C.dim, fontSize: 12 },
  body: { flex: 1 },

  tabbar: {
    flexDirection: 'row', backgroundColor: C.panel,
    borderTopColor: C.edge, borderTopWidth: 1, paddingTop: 8, paddingBottom: 28,
  },
  tab: { flex: 1, alignItems: 'center', gap: 2 },
  tabGlyph: { color: C.dim, fontSize: 18, lineHeight: 22 },
  tabLabel: { color: C.dim, fontSize: 11, fontWeight: '600' },
  tabOn: { color: C.amber },
});
