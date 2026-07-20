// Wire the native uniffi core into the conformance core, if it is present.
//
// `present()` (the VDF substrate) is native-only. In a dev/EAS build the `OoiCore` native module is registered,
// so we route present() to it. In Expo Go the module is absent — requireOptionalNativeModule returns null and
// we leave present() unavailable (the handshake stops at the grounding step). The pure SHA/HMAC functions stay
// in TS (conformance-checked), so identity + seed-anchor work either way.

import { requireOptionalNativeModule } from 'expo';
import { setNativeCore, type Grounding } from './core';

type OoiCoreNative = {
  presentJson(op: string, a: number, b: number): string;
};

export function initNativeCore(): boolean {
  const native = requireOptionalNativeModule<OoiCoreNative>('OoiCore');
  if (!native) return false;
  setNativeCore({
    present: (operator: string, operands: number[]): Grounding =>
      JSON.parse(native.presentJson(operator, operands[0] ?? 0, operands[1] ?? 0)),
  });
  return true;
}
