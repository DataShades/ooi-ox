// Local, private persistence for the self-agreement kernel.
// =================================================================================================
// The self's record of truth lives ON-DEVICE only (AsyncStorage; included in Expo Go) -- no network, no
// mldata, no other nodes. This is the C1 entry path: private and anonymous by default. (C2 will, on the
// actor's explicit opt-in, ground a settled atom's coherence on the node and remember it externally.)

import AsyncStorage from '@react-native-async-storage/async-storage';
import { defaultIdeal, type Atom, type Ideal } from './self';

const KEY = 'ooi_self_v1';

export interface SelfState {
  ideal: Ideal;
  atoms: Atom[];
}

export async function loadSelf(): Promise<SelfState> {
  try {
    const raw = await AsyncStorage.getItem(KEY);
    if (raw) {
      const s = JSON.parse(raw) as SelfState;
      if (s && s.ideal && Array.isArray(s.atoms)) return s;
    }
  } catch {
    // corrupt / unreadable -> fall back to a fresh self
  }
  return { ideal: defaultIdeal(), atoms: [] };
}

export async function saveSelf(state: SelfState): Promise<void> {
  await AsyncStorage.setItem(KEY, JSON.stringify(state));
}

export async function clearSelf(): Promise<void> {
  await AsyncStorage.removeItem(KEY);
}
