// The node face -- the participant's "passport" + the on-device anchor handshake (present -> attest -> confirm).
// Minimal by design: it exists only to keep the node PHYSICS-VERIFIED about its own causal history. Running the
// self (the other tab) needs none of this; being physics-verified is what later UNLOCKS the opt-in social physics.

import { useEffect, useState } from 'react';
import { ActivityIndicator, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { loadOrCreateSeed } from '../lib/passport';
import { hasNativeCore, nodeIdOf } from '../lib/core';
import { OOI_BASE } from '../lib/config';
import { register, type RegisterResult } from '../lib/federation';
import { initNativeCore } from '../lib/native';
import { C } from '../lib/theme';

export default function NodeScreen() {
  const [nodeId, setNodeId] = useState('…');
  const [seed, setSeed] = useState('');
  const [result, setResult] = useState<RegisterResult | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    initNativeCore(); // route present() to the native uniffi core when available (dev/EAS build)
    loadOrCreateSeed().then((s) => { setSeed(s); setNodeId(nodeIdOf(s)); });
  }, []);

  async function anchor() {
    if (!seed) return;
    setBusy(true);
    setResult(null);
    try {
      setResult(await register(OOI_BASE, seed));
    } finally {
      setBusy(false);
    }
  }

  return (
    <ScrollView style={styles.scroll} contentContainerStyle={styles.wrap}>
      <Text style={styles.sub}>a participant-scale node — physics-verified against the root</Text>

      <View style={styles.card}>
        <Text style={styles.label}>PASSPORT</Text>
        <Text style={styles.mono}>node {nodeId}</Text>
        <Text style={styles.dim}>the private seed never leaves this device (secure storage)</Text>
      </View>

      <Text style={styles.rootline}>root · {OOI_BASE}</Text>
      <TouchableOpacity style={[styles.btn, busy && styles.btnOff]} onPress={anchor} disabled={busy || !seed}>
        {busy
          ? <ActivityIndicator color={C.bg} />
          : <Text style={styles.btnText}>anchor as a node →</Text>}
      </TouchableOpacity>

      {result && (
        <View style={styles.card}>
          <Text style={styles.label}>HANDSHAKE — present → attest → confirm</Text>
          {result.steps.map((s, i) => (
            <Text key={i} style={[styles.step, s.ok ? styles.ok : styles.pending]}>
              {s.ok ? '✓' : '⏳'}  {s.name} — {s.detail}
            </Text>
          ))}
          {result.anchored === true && <Text style={styles.anchored}>anchored on the root ✓  ("2 locks 1")</Text>}
          {result.anchored === null && <Text style={styles.note}>{result.reason}</Text>}
          {result.anchored === false && <Text style={styles.notAnchored}>not anchored — {result.reason}</Text>}
        </View>
      )}

      {!hasNativeCore() && (
        <Text style={styles.footnote}>
          VDF grounding runs on the native core (the Rust→uniffi module). In Expo Go the handshake stops at the
          grounding step; a dev client with the Android .so / iOS framework completes it.
        </Text>
      )}
      <View style={{ height: 40 }} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  scroll: { flex: 1 },
  wrap: { padding: 22, paddingTop: 12, gap: 14 },
  sub: { color: C.dim, fontSize: 13, marginBottom: 4 },
  card: { backgroundColor: C.panel, borderColor: C.edge, borderWidth: 1, borderRadius: 12, padding: 14, gap: 6 },
  label: { color: C.dim, fontSize: 10, letterSpacing: 1.5, fontWeight: '600' },
  mono: { color: C.ink, fontSize: 15, fontFamily: 'monospace' },
  dim: { color: C.dim, fontSize: 12 },
  rootline: { color: C.dim, fontSize: 12, marginTop: 4 },
  btn: { backgroundColor: C.amber, borderRadius: 10, paddingVertical: 13, alignItems: 'center', marginTop: 2 },
  btnOff: { opacity: 0.5 },
  btnText: { color: C.bg, fontSize: 15, fontWeight: '700' },
  step: { color: C.ink, fontSize: 12.5, fontFamily: 'monospace', marginTop: 2 },
  ok: { color: C.green },
  pending: { color: C.pending },
  anchored: { color: C.green, fontSize: 14, fontWeight: '700', marginTop: 8 },
  notAnchored: { color: C.red, fontSize: 13, marginTop: 8 },
  note: { color: C.pending, fontSize: 12.5, marginTop: 8 },
  footnote: { color: C.dim, fontSize: 11.5, lineHeight: 17, marginTop: 6 },
});
