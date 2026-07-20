package ai.opendata.oaooa.ooicore

import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition
import uniffi.ooi_core.anchorCommitment
import uniffi.ooi_core.anchorProof
import uniffi.ooi_core.anchoredSeed
import uniffi.ooi_core.literalClaimAddress
import uniffi.ooi_core.momentGrant
import uniffi.ooi_core.momentKey
import uniffi.ooi_core.nodeIdOf
import uniffi.ooi_core.personaId
import uniffi.ooi_core.potentiateWitness
import uniffi.ooi_core.presentJson
import uniffi.ooi_core.resolveJson
import uniffi.ooi_core.sealMoment
import uniffi.ooi_core.seedGrant
import uniffi.ooi_core.verifyAnchor
import uniffi.ooi_core.verifyGrounding
import uniffi.ooi_core.verifyMoment

// Thin Expo-module wrappers over the uniffi-generated Kotlin bindings (uniffi.ooi_core) for the OaOooa
// conformance core. The bindings + the per-ABI .so are produced at build time (the EAS config plugin runs
// cargo-ndk + uniffi-bindgen). uniffi maps Rust i32 -> Kotlin Int; resolve/present return JSON strings.
class OoiCoreModule : Module() {
  override fun definition() = ModuleDefinition {
    Name("OoiCore")

    // federation: identity + the seed-anchor fold
    Function("nodeIdOf") { seed: String -> nodeIdOf(seed) }
    Function("seedGrant") { rootSeed: String, nodeId: String, epoch: Int -> seedGrant(rootSeed, nodeId, epoch) }
    Function("anchoredSeed") { grant: String, localSeed: String -> anchoredSeed(grant, localSeed) }
    Function("anchorCommitment") { anchored: String -> anchorCommitment(anchored) }
    Function("anchorProof") { grant: String, commitment: String -> anchorProof(grant, commitment) }
    Function("verifyAnchor") { rootSeed: String, nodeId: String, epoch: Int, commitment: String, proof: String ->
      verifyAnchor(rootSeed, nodeId, epoch, commitment, proof)
    }

    // cx: persona + moment-seal
    Function("personaId") { seed: String -> personaId(seed) }
    Function("momentGrant") { expSeed: String, persona: String, moment: String, area: String, commitment: String ->
      momentGrant(expSeed, persona, moment, area, commitment)
    }
    Function("momentKey") { grant: String, personaSeed: String -> momentKey(grant, personaSeed) }
    Function("sealMoment") { momentKeyHex: String, commitment: String, area: String, version: String, persona: String ->
      sealMoment(momentKeyHex, commitment, area, version, persona)
    }
    Function("verifyMoment") { checksum: String, momentKeyHex: String, commitment: String, area: String, version: String, persona: String ->
      verifyMoment(checksum, momentKeyHex, commitment, area, version, persona)
    }

    // grounding: the VDF substrate
    Function("literalClaimAddress") { value: Int -> literalClaimAddress(value) }
    Function("potentiateWitness") { value: Int -> potentiateWitness(value) }
    Function("resolveJson") { op: String, a: Int, b: Int -> resolveJson(op, a, b) }
    Function("presentJson") { op: String, a: Int, b: Int -> presentJson(op, a, b) }
    Function("verifyGrounding") { op: String, a: Int, b: Int, address: String -> verifyGrounding(op, a, b, address) }
  }
}
