// The local node identity -- the participant's "passport".
//
// The node's PRIVATE seed is generated on first run and kept in the device's secure storage; it NEVER leaves
// the device. Only its digest (node_id) and the seed-anchor commitment cross the wire (ports the identity model
// of bin/ooi-federate.py: secrets.token_hex(32) -> $OOI_FEDERATE_HOME/identity.json, here -> expo-secure-store).

import * as SecureStore from 'expo-secure-store';
import * as Crypto from 'expo-crypto';
import { nodeIdOf } from './core';

const SEED_KEY = 'ooi_node_seed';

const toHex = (bytes: Uint8Array): string =>
  Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');

// Load this device's node seed, generating + persisting a fresh one on first run (32 random bytes -> 64 hex,
// matching secrets.token_hex(32)).
export async function loadOrCreateSeed(): Promise<string> {
  const existing = await SecureStore.getItemAsync(SEED_KEY);
  if (existing) return existing;
  const seed = toHex(await Crypto.getRandomBytesAsync(32));
  await SecureStore.setItemAsync(SEED_KEY, seed);
  return seed;
}

export async function nodeId(): Promise<string> {
  return nodeIdOf(await loadOrCreateSeed());
}
