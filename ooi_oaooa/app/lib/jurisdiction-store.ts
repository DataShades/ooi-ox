// Persistence + live wiring for the jurisdiction (roster · sync cache · module activations).
// =================================================================================================
// The one impure seam: AsyncStorage-backed KV + the device's fetch/clock injected into the pure
// engines (roster.ts / sync.ts / modules.ts stay tsx-testable with fakes). Everything here is
// local state about WHO the persona connects to -- the connect act itself is taken in the UI and
// recorded on the roster; no network happens in this file except through runSync().

import AsyncStorage from '@react-native-async-storage/async-storage';
import { defaultRoster, parseRoster, type Roster } from './roster';
import { syncAll, type KV, type SyncReport } from './sync';
import type { Activation } from './modules';

const ROSTER_KEY = 'ooi_roster_v1';
const ACTIVATIONS_KEY = 'ooi_modules_active_v1';

// The device KV -- the sync cache and the module scoped stores both live under it.
export const asyncKV: KV = {
  get: (key) => AsyncStorage.getItem(key),
  set: (key, value) => AsyncStorage.setItem(key, value),
};

export async function loadRoster(): Promise<Roster> {
  try {
    const raw = await AsyncStorage.getItem(ROSTER_KEY);
    if (raw) {
      const r = parseRoster(raw);
      if (r) return r;
    }
  } catch { /* corrupt -> fresh (and CLOSED) */ }
  return defaultRoster(Date.now());
}

export async function saveRoster(r: Roster): Promise<void> {
  await AsyncStorage.setItem(ROSTER_KEY, JSON.stringify(r));
}

export async function loadActivations(): Promise<Activation[]> {
  try {
    const raw = await AsyncStorage.getItem(ACTIVATIONS_KEY);
    if (raw) {
      const list = JSON.parse(raw);
      if (Array.isArray(list)) {
        return list.filter((a) => typeof a?.module_id === 'string'
                                  && typeof a?.activatedAt === 'number');
      }
    }
  } catch { /* corrupt -> nothing chosen (fail-closed) */ }
  return [];
}

export async function saveActivations(list: Activation[]): Promise<void> {
  await AsyncStorage.setItem(ACTIVATIONS_KEY, JSON.stringify(list));
}

// One jurisdiction sync with the device's real dependencies. Only connected nodes are
// approached (the diode lives in the engine, not here).
export function runSync(roster: Roster): Promise<SyncReport> {
  return syncAll(roster, { kv: asyncKV, fetchFn: fetch, now: Date.now });
}
