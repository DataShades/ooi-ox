# The OOI Network -- Alpha 13: the Code-Experience Informational Anchor

> **REVISION — 2026-07-17 (Alpha 12, the public edition).** The posture below is the sealed
> Alpha-13 prior: *the code confined, only the signal published*. The 2026-07-17 revision opens
> it: **the code now goes CLEAR** to `github.com/starl3n/ooi-ox` as the **Alpha 12 public
> edition** (`alpha-12.1.0`) — the restricted design corpus and the ops runbooks stay on the
> private origin. Everything else below **stands**: the seal is still computed over the exact
> released tree and anchored at `mldata` **before** any push (the seal precedes the push); the
> licence (`OOI-RESTRICTED-ALPHA13`) is unchanged — **source-visible is not open-source**, all
> rights remain reserved; and participation still runs on **recorded statements of intent** —
> now with a live path: the **matters of note** at `/sx/matters` on an SX node, where a
> statement of intent to *work on delivery* is the way across the ingress diode. The original
> anchor statement follows, standing as history.

> **This is an informational anchor, not a code release.**
> The source code is **confined**. What is published is the **accountability signal**, this statement,
> and the [LICENCE](LICENSE). The signal proves that this exact codebase exists and is accountable to a
> named persona -- *without revealing the code*.

---

## What this is

Alpha 13 is a fixed, sealed point in the **causal history of the OOI code**. The release tool
(`ooi-code-anchor`) takes the whole codebase, computes a deterministic commitment over it, and seals that
commitment -- with an Ed25519 signature -- to the **Starl3n** persona's statement of intent, under the
licence that persona opts into. The result is a small, public **signal**.

The code is *not* published. The signal is. Possession of the signal conveys no rights and reveals no
source; it is the unforgeable, verifiable record that **a specific codebase is accountable to a specific
persona at a specific point in time.**

## What is published, and what is not

| Published (the anchor) | Confined |
|---|---|
| the **signal** (`signal.json`) -- commitment + persona projection + Ed25519 seal | the **source code** itself |
| this **payload** (`ANCHOR.md`) | the file manifest (paths/hashes behind the commitment) |
| the **[LICENCE](LICENSE)** (`OOI-RESTRICTED-ALPHA13`) | the persona's private signing key |

The durable home of the signal is the public record at **`mldata.opendata.ai`**, *not* the development
server (`dev.opendata.ai`). The development server is allowed to break, reset, and rebuild on the way to
Beta; the anchor is not. A claim is anchored to the record that outlives the compute.

## The persona projection

The signal is sealed to, and accountable through, a projection:

- **persona** -- `Starl3n` (`github.com/starl3n`): the causal actor and origin.
- **held by** -- **Link Web Services Pty Ltd** (Link Digital; public handle `datashades`): the holder of
  all rights and the boundary of accountability (the "domain wall").
- **statement of intent** -- carried verbatim in the signal.
- **public key** -- the Ed25519 key that signs the seal, **published at `github.com/starl3n`** (and echoed
  in `signal.json`). Pin the published key; do not trust a key found only inside an untrusted signal.

A persona is not authenticated by a one-time binding; it is authenticated *over time*, by the coherence of
its stated intent with its subsequent causal acts. This anchor is the first such act -- the projection
recorded.

## How to verify

There are two distinct, honest levels of proof:

1. **Anyone -- the accountability seal (no code needed).**
   The Ed25519 signature over the signal can be checked by anyone holding the persona's public key. It
   proves: *Starl3n sealed a codebase whose commitment is `C`, under this licence, at this time.* It
   reveals nothing about the code. This is the zero-knowledge accountability signal.

2. **A holder of a copy -- the commitment match (the release proof).**
   If you have been given a copy of the code "locked for review under the OOI model," you can prove the
   copy *is* exactly the sealed release:

   ```
   ooi-code-anchor verify <your-copy> --signal signal.json --persona-key <Starl3n public key>
   ```

   `VERIFIED` means the seal is authentic, the copy re-derives the commitment `C` byte-for-byte, and the
   key is the pinned Starl3n key. Any tampering or substitution shows as `MISMATCH`.

## The two freezes

This release sits inside two distinct freezes:

- the **`[ENDO]` physics freeze** -- the core cryptographic substrate (`crypto_core`) is fixed and is not
  modified; and
- the **Alpha 13 release freeze** -- this sealed snapshot is a fixed informational anchor. Private
  development continues elsewhere; it does not change what this anchor attests.

## Wait, and be ready

Alpha 13 is pre-Beta. It is **not open for contribution**, and there is no standing invitation to
participate. Participation is managed by the **dynamics of the network itself** -- trust standing,
attestation, and recorded statements of intent -- not by an open contribution process. The licence is
**wholly restricted** now and is designed to **dissipate** as responsibility is earned toward Beta:

> **accountability held** -- *responsibility earned* -- *reciprocity verifiable*

See the [LICENCE](LICENSE) for the binding terms. (Its binding legal form is being finalised with counsel;
a signed instrument governs over the articulation.)

## Where this sits -- the trajectory

The releases sit on irreducible (prime) positions in the OOI's geometry:

- **13 -- this anchor.** Starl3n releases the *possibility*: the `0` (the confined code -- the potential)
  and the `1` (this public seal -- the first instance) in a single sealed event. The origin is, at once,
  the egg and the chicken.
- **17 -- Beta.** The first **verified connection** with the Starl3n persona and the **first formal fork**
  (to `datashades`) -- the first time accountability is earned from a genuine *other* (the first follower),
  not asserted from within.
- **19 -- the domain wall.** **Link Digital** as the externality that holds the confinement under which the
  origin is accountable -- giving formal, legal, physical shape to the informational dynamics.

The chicken, the egg, and the farmhouse are not sequenced; they co-emerge from a single causal certainty --
the seal itself. Alpha 13 is where that certainty is released.

## Contact

For any permission not expressly granted, contact **Link Digital** (Link Web Services Pty Ltd). Permission,
where given, is in writing and names the grantee, the scope, and the term.

---

*The OOI Network -- Open Observatory of Information. Alpha 13 (Code Experience). Sealed with
`ooi-code-anchor`; design in `ooi_network/docs/cx-code-history-design.md`.*
