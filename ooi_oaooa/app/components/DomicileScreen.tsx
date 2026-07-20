// Domicile -- the causal actor's self-referential home. Everything here is private & anonymous by default;
// nothing leaves the device unless the actor chooses to share it from the Observatory. The causal-todo is the
// first feature; noting, mindfulness and chat follow.

import { useState } from 'react';
import { View } from 'react-native';
import SelfScreen from './SelfScreen';
import { BackBar, FeatureCard, Intro, SectionScroll } from './ui';

type Feature = 'hub' | 'todo';

export default function DomicileScreen() {
  const [feature, setFeature] = useState<Feature>('hub');

  if (feature === 'todo') {
    return (
      <View style={{ flex: 1 }}>
        <BackBar title="causal-todo" onBack={() => setFeature('hub')} />
        <SelfScreen />
      </View>
    );
  }

  return (
    <SectionScroll>
      <Intro
        title="Domicile"
        sub="Your self-referential home — private & anonymous by default. Nothing here leaves the device unless you choose to share it from the Observatory."
      />
      <FeatureCard
        title="causal-todo"
        status="live"
        onPress={() => setFeature('todo')}
        desc="Self-agreement dynamics: commit an ideal-is, live the aught-to, settle an actual-is. Graded coherence becomes your story of fitness."
      />
      <FeatureCard
        title="noting"
        status="soon"
        desc="Quick notes & observations to self — lightweight captures that can later become agreements."
      />
      <FeatureCard
        title="mindfulness"
        status="soon"
        desc="Mindful check-ins — attend to the present before committing the next intent."
      />
      <FeatureCard
        title="chat"
        status="soon"
        desc="A private, end-to-end channel, opened from your domicile."
      />
    </SectionScroll>
  );
}
