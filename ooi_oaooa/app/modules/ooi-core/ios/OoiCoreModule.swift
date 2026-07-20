import ExpoModulesCore

// Thin Expo-module wrappers over the uniffi-generated Swift bindings (ooi_core.swift) for the OaOooa
// conformance core. The bindings + the Rust static lib are produced at build time (the EAS config plugin runs
// the Rust compile + uniffi-bindgen and drops the sources/lib into this module before the pod compiles).
// JS numbers arrive as Int and are narrowed to the bindings' Int32; resolve/present return JSON strings.
public class OoiCoreModule: Module {
  public func definition() -> ModuleDefinition {
    Name("OoiCore")

    // federation: identity + the seed-anchor fold
    Function("nodeIdOf") { (seed: String) -> String in nodeIdOf(seed: seed) }
    Function("seedGrant") { (rootSeed: String, nodeId: String, epoch: Int) -> String in
      seedGrant(rootSeed: rootSeed, nodeId: nodeId, epoch: Int32(epoch))
    }
    Function("anchoredSeed") { (grant: String, localSeed: String) -> String in
      anchoredSeed(grant: grant, localSeed: localSeed)
    }
    Function("anchorCommitment") { (anchored: String) -> String in anchorCommitment(anchored: anchored) }
    Function("anchorProof") { (grant: String, commitment: String) -> String in
      anchorProof(grant: grant, commitment: commitment)
    }
    Function("verifyAnchor") { (rootSeed: String, nodeId: String, epoch: Int, commitment: String, proof: String) -> Bool in
      verifyAnchor(rootSeed: rootSeed, nodeId: nodeId, epoch: Int32(epoch), commitment: commitment, proof: proof)
    }

    // cx: persona + moment-seal
    Function("personaId") { (seed: String) -> String in personaId(seed: seed) }
    Function("momentGrant") { (expSeed: String, persona: String, moment: String, area: String, commitment: String) -> String in
      momentGrant(expSeed: expSeed, persona: persona, moment: moment, area: area, commitment: commitment)
    }
    Function("momentKey") { (grant: String, personaSeed: String) -> String in
      momentKey(grant: grant, personaSeed: personaSeed)
    }
    Function("sealMoment") { (momentKeyHex: String, commitment: String, area: String, version: String, persona: String) -> String in
      sealMoment(momentKeyHex: momentKeyHex, commitment: commitment, area: area, version: version, persona: persona)
    }
    Function("verifyMoment") { (checksum: String, momentKeyHex: String, commitment: String, area: String, version: String, persona: String) -> Bool in
      verifyMoment(checksum: checksum, momentKeyHex: momentKeyHex, commitment: commitment, area: area, version: version, persona: persona)
    }

    // grounding: the VDF substrate
    Function("literalClaimAddress") { (value: Int) -> String in literalClaimAddress(value: Int32(value)) }
    Function("potentiateWitness") { (value: Int) -> String? in potentiateWitness(value: Int32(value)) }
    Function("resolveJson") { (op: String, a: Int, b: Int) -> String in
      resolveJson(op: op, a: Int32(a), b: Int32(b))
    }
    Function("presentJson") { (op: String, a: Int, b: Int) -> String in
      presentJson(op: op, a: Int32(a), b: Int32(b))
    }
    Function("verifyGrounding") { (op: String, a: Int, b: Int, address: String) -> Bool in
      verifyGrounding(op: op, a: Int32(a), b: Int32(b), address: address)
    }
  }
}
