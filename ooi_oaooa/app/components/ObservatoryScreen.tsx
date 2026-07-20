// Observatory -- where the self becomes communicable & observable to other nodes. The actor
// chooses what crosses the boundary: the node handshake (physics-verification), THE CONNECT ACT
// over the jurisdiction roster (LM-1 R1 -- the selection membrane), and the modular inclusions
// (LM-1 R2 -- a module is a construct; activation is the persona's choice). Active content
// modules that declare this surface render here as one more card -- the loader's seam.

import { useEffect, useState } from 'react';
import { Linking, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { C } from '../lib/theme';
import { FIRST_PARTY, isActive, orientationCard, validateManifest, type Activation } from '../lib/modules';
import { loadActivations } from '../lib/jurisdiction-store';
import NodeScreen from './NodeScreen';
import JurisdictionScreen from './JurisdictionScreen';
import ModulesScreen from './ModulesScreen';
import { BackBar, FeatureCard, Intro, SectionScroll } from './ui';

type Feature = 'hub' | 'node' | 'jurisdiction' | 'modules' | `mod:${string}`;

export default function ObservatoryScreen() {
  const [feature, setFeature] = useState<Feature>('hub');
  const [activations, setActivations] = useState<Activation[]>([]);

  useEffect(() => { loadActivations().then(setActivations); }, []);

  if (feature === 'node') {
    return (
      <View style={{ flex: 1 }}>
        <BackBar title="node · physics-verification" onBack={() => setFeature('hub')} />
        <NodeScreen />
      </View>
    );
  }
  if (feature === 'jurisdiction') {
    return (
      <View style={{ flex: 1 }}>
        <BackBar title="your jurisdiction" onBack={() => setFeature('hub')} />
        <JurisdictionScreen />
      </View>
    );
  }
  if (feature === 'modules') {
    return (
      <View style={{ flex: 1 }}>
        <BackBar title="modular inclusions" onBack={() => setFeature('hub')} />
        <ModulesScreen activations={activations} onActivations={setActivations} />
      </View>
    );
  }
  if (feature.startsWith('mod:')) {
    const m = surfaceModules(activations).find((x) => `mod:${x.module_id}` === feature);
    const card = m ? orientationCard(m) : null;
    return (
      <View style={{ flex: 1 }}>
        <BackBar title={m?.title ?? 'module'} onBack={() => setFeature('hub')} />
        <SectionScroll>
          {card ? (
            <>
              <Text style={s.cardHeading}>{card.heading}</Text>
              {card.body.map((para, i) => <Text key={i} style={s.cardBody}>{para}</Text>)}
              <TouchableOpacity style={s.linkBtn} onPress={() => void Linking.openURL(card.link.url)}>
                <Text style={s.linkText}>{card.link.label} ↗</Text>
              </TouchableOpacity>
              <Text style={s.linkUrl}>{card.link.url}</Text>
            </>
          ) : <Text style={s.cardBody}>this module has nothing to render here.</Text>}
        </SectionScroll>
      </View>
    );
  }

  return (
    <SectionScroll>
      <Intro
        title="Observatory"
        sub="Where your self becomes communicable & observable to other nodes. You decide what crosses the boundary — nothing is connected by default."
      />
      <FeatureCard
        title="node · physics-verification"
        status="live"
        onPress={() => setFeature('node')}
        desc="Anchor this device on the root (present → attest → confirm). The minimal handshake that makes you a verifiable causal node."
      />
      <FeatureCard
        title="your jurisdiction"
        status="live"
        onPress={() => setFeature('jurisdiction')}
        desc="The small-world roster: the OX & SX nodes you elect and the personas of interest you choose. The connect act opens pull-only sync — your acts then orient to the local dynamics."
      />
      <FeatureCard
        title="modular inclusions"
        status="live"
        onPress={() => setFeature('modules')}
        desc="Content & experiment modules from the open-source community — each a construct under a covering intent. The module declares, your nodes grant, you choose."
      />
      {surfaceModules(activations).map((m) => (
        <FeatureCard
          key={m.module_id}
          title={m.title}
          status="live"
          onPress={() => setFeature(`mod:${m.module_id}`)}
          desc={m.description}
        />
      ))}
    </SectionScroll>
  );
}

// The loader's seam for THIS surface: active, validated content modules declaring 'observatory'.
function surfaceModules(activations: Activation[]) {
  return FIRST_PARTY.flatMap((raw) => {
    const v = validateManifest(raw);
    if (!v.ok) return []; // fail-closed: an invalid manifest renders nothing
    const m = v.manifest;
    return m.surfaces.includes('observatory') && isActive(activations, m.module_id) ? [m] : [];
  });
}

const s = StyleSheet.create({
  cardHeading: { color: C.amber, fontSize: 17, fontWeight: '700', lineHeight: 23 },
  cardBody: { color: C.ink, fontSize: 13.5, lineHeight: 20 },
  linkBtn: { backgroundColor: C.amber, borderRadius: 10, paddingVertical: 13, alignItems: 'center', marginTop: 4 },
  linkText: { color: C.bg, fontSize: 15, fontWeight: '700' },
  linkUrl: { color: C.dim, fontSize: 11.5, fontFamily: 'monospace' },
});
