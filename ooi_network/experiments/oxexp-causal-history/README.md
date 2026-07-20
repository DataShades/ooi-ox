# oxexp-causal-history — Causal History

**Status: Alpha 10 · Phases 1–3 (grow + address + Fast Delta Verification + actor entropy).**
Experiment 05 on the OOI platform. The **OPERATE** half of the Honest Topology
pairing; **GROW** is the Causal ALU (`oxexp-causal-set`). Full schematic:
[`docs/oxexp-causal-history-design.md`](../../docs/oxexp-causal-history-design.md).

## What it is

`causal_set` runs arithmetic and pays the irreducible **proof-of-work** to resolve
each operation through the `[ENDO]` topology. `causal_history` **remembers** that
work: it consumes the ALU's resolved-operation stream and accretes it into an
**addressed, drag-weighted causal poset** — the externalised VDF memory.

- **address** — deterministic, bound to the causal lineage (the parent address) + the
  PoW witness (`sheared_membrane_hash` + result/remainder). Unforgeable: you cannot
  mint it without the lineage and the work.
- **impedance** — cumulative topological drag along the lineage = the **ontological
  distance from genesis** (drag remembered as impedance).
- **prime** — the op left a non-zero differential **remainder**: a *moment where simple
  reduction failed* — the generative residue (the prime/composite seed).

The two experiments are a natural pairing: the network **grows via PoW/VDF** and will
**operate via Fast Delta Verification** (Phase 2 — relational re-arrival against this
memory, the platform's native "2 locks 1").

## The pairing

| `causal_set` (GROW) | `causal_history` (OPERATE) |
|---|---|
| runs arithmetic → PoW + `sheared_membrane_hash` witnesses | accretes the stream → addressed, drag-weighted poset |
| ontology (the work that was done) | epistemology (what can be cheaply verified) |

Genesis a `causal_history` with `source` = a `causal_set` experiment id (or `all`); the
SoA feeds it each resolved op.

## Hypothesis under test (Phase 1)

We lead with a **single** hypothesis and test it first; the candidates below are queued
for follow-up should the lead fail to deliver the expected structure.

**LEAD — the ¼ is the Bekenstein capacity bound `S = A/4`.** The 8×8 = 64 Future-Horizon
membrane confines at **64 / 4 = 16** addressable units (= the drag alphabet, 0–F); at the
bound the cycle closes (the 5th-Wall equivocation at 0) and the honest topology is
published as the proof artifact. Tested via the `bound` setting (default 16).

**Candidate alternatives (documented for additional testing):**
1. **¼ as a growth *exponent*** — some observable (addressable-node count vs. accrued
   drag, or the degree distribution of the poset) scales as `x^(±1/4)` rather than
   confining at a fixed capacity.
2. **¼ from the 4×21 geometry** — the matrix has 4 rows; the bound is one row's worth
   (a quarter of the transport core), not the horizon area.
3. **¼ from the 4 substrate strata** — the residue distributes one-quarter per stratum
   (Z=100–400), i.e. the bound is per-stratum, not per-membrane.
4. **φ-branching null** — the structure is governed by the golden ratio (Fibonacci/
   Zeckendorf branching off the 1-or-2-of-3 residues), with no ¼ law at all; "¼"
   would then be an artifact, not a law.

Switching hypotheses is a settings/measurement change (`bound`, `addressing`), not a
physics change — the substrate stays frozen.

## Layout

- `experiment.py` — this plugin (stdlib-only): schema, settings (`source` /
  `addressing` / `bound` / `fdv`), cycle, hooks.
- `daemon/causal_history.py` — the accretion core (addressing + impedance + the
  prime/residue marker).
- The SoA feeds each resolved `causal_set` op to paired instances; the dashboard
  serves the read-only viewer at `/history`.

## Freeze invariant

Observation + `[EXO]` only. This experiment reads the ALU's *output* — it never touches
`crypto_core` (ratchet / envelope / walls / `derive_target`), the engines, the walls, or
`causal_set`. Adding it changes no core digital-physics concept.

## Fast Delta Verification (Phase 2)

The OPERATE primitive: verify a claimed node by **relational re-arrival** against the
agreed memory — re-derive its address from the agreed parent + the claimed content and
check it matches. `O(one hash)`; it **never recomputes the PoW** (the witness in the
agreed memory bears that — the GROW cost, paid once). This is the platform's native
**"2 locks 1"**: the second, independent arrival *locks* the claim. Soundness is
relative to the agreed memory — it catches any tamper with the lineage, result,
remainder, or witness binding; network-wide agreement on the memory is the federation
layer. `POST /experiments/{id}/verify` (and the `/verify` dashboard proxy) is the cheap
verify path; the `/history` viewer's **Verify latest** button exercises it.

So the network **grows by PoW** (slow, irreducible) and **operates by FDV** (fast,
relational) — the construct/verify asymmetry made concrete.

## Actor entropy (Phase 3)

The topology grows not only from synthetic arithmetic (ALU work) but from **live causal
actors**. When a participant projects intent into a host channel (an **echo** — an emoji
gated by their metabolic voice), that `[EXO]` entropy crosses the diode bridge and
accretes an **`actor`-kind** node: `impedance += voice` (their `[ENDO]` causal weight),
with a witness bound to their identity, intent, and voice — unforgeable in the same sense
the echo is (you cannot present a voice without the causal standing that earned it). An
actor node is FDV-verifiable exactly like a work node. Pair a `causal_history` to a chat
host via `source = <chat experiment id>`; each granted echo deposits a node.

(Chat-message entropy would need a gateway-side observation hook — `[ENDO]` — so it is a
later extension; echoes are the `[EXO]`-observable, already-voice-gated actor surface.)

## Roadmap

- **Phase 1 ✅:** grow + address the poset; persist; the `/history` viewer.
- **Phase 2 ✅:** Fast Delta Verification (relational re-arrival + ontological-distance
  readout); publish the honest topology to CKAN on confinement.
- **Phase 3 ✅:** feed `[EXO]` entropy from causal actors (echoes) through the topology
  as `actor`-kind nodes (impedance = metabolic voice).
- **Later:** membrane reset/rupture for a fresh confinement after the bound; FDV under
  federation (network-wide agreement on the memory); chat-message entropy (gateway hook).
