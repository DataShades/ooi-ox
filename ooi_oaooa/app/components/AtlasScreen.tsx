// Atlas -- pure information & context: the co-constructive opportunities for optimism. During this early stage
// the Atlas lives on the web (the same page served at <root>/atlas), so we open it in the browser.

import { Linking, StyleSheet, Text, TouchableOpacity } from 'react-native';
import { C } from '../lib/theme';
import { OOI_BASE } from '../lib/config';
import { Intro, SectionScroll } from './ui';

const ATLAS_URL = `${OOI_BASE}/atlas`;

export default function AtlasScreen() {
  return (
    <SectionScroll>
      <Intro
        title="Atlas"
        sub="Pure information & context — the co-constructive opportunities for optimism: how the OOI fits together, and where your participation lands."
      />
      <Text style={styles.body}>
        During this early stage the Atlas lives on the web. It opens in your browser; close it to return here.
      </Text>
      <TouchableOpacity style={styles.btn} onPress={() => void Linking.openURL(ATLAS_URL)}>
        <Text style={styles.btnText}>open the Atlas ↗</Text>
      </TouchableOpacity>
      <Text style={styles.url}>{ATLAS_URL}</Text>
    </SectionScroll>
  );
}

const styles = StyleSheet.create({
  body: { color: C.dim, fontSize: 13, lineHeight: 19 },
  btn: { backgroundColor: C.amber, borderRadius: 10, paddingVertical: 13, alignItems: 'center', marginTop: 4 },
  btnText: { color: C.bg, fontSize: 15, fontWeight: '700' },
  url: { color: C.dim, fontSize: 11.5, fontFamily: 'monospace', marginTop: 8 },
});
