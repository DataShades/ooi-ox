import { NativeModule, requireNativeModule } from 'expo';

// The native OaOooa conformance core (uniffi over Rust). The implementations are the uniffi-generated
// Swift/Kotlin bindings; these signatures mirror them 1:1. resolve/present return JSON strings (parsed in JS).
declare class OoiCoreModule extends NativeModule<{}> {
  nodeIdOf(seed: string): string;
  seedGrant(rootSeed: string, nodeId: string, epoch: number): string;
  anchoredSeed(grant: string, localSeed: string): string;
  anchorCommitment(anchored: string): string;
  anchorProof(grant: string, commitment: string): string;
  verifyAnchor(rootSeed: string, nodeId: string, epoch: number, commitment: string, proof: string): boolean;
  personaId(seed: string): string;
  momentGrant(expSeed: string, persona: string, moment: string, area: string, commitment: string): string;
  momentKey(grant: string, personaSeed: string): string;
  sealMoment(momentKeyHex: string, commitment: string, area: string, version: string, persona: string): string;
  verifyMoment(checksum: string, momentKeyHex: string, commitment: string, area: string, version: string, persona: string): boolean;
  literalClaimAddress(value: number): string;
  potentiateWitness(value: number): string | null;
  resolveJson(op: string, a: number, b: number): string;
  presentJson(op: string, a: number, b: number): string;
  verifyGrounding(op: string, a: number, b: number, address: string): boolean;
}

export default requireNativeModule<OoiCoreModule>('OoiCore');
