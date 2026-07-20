# oxexp-causal-set — Causal ALU

**Status: Alpha 11 · Stages 1-3 (Logic · Arithmetic · Differential) + FDV (the four-ring
claim-resolution arc) + the `/alu` knowledge-resolution apparatus.** Experiment 04 on the
OOI platform.

> **Cumulative stages (a physics rule).** A `stage` is *inclusive of every lower stage*:
> `differential` ⊇ `arithmetic` ⊇ `logic`. Unlocking a higher stage inherently unlocks
> the ones beneath it (each stage's operator vocabulary contains the prior — see
> `daemon/causal_alu._STAGE_OPS`); you neither need nor can grant the lower stages
> separately. The same will hold as Stages 4–5 land.

## What it is

A progressive **Arithmetic Logic Unit** whose results are **resolved by the
network's `[ENDO]` topology**, not computed by CPU logic. `[EXO]` math inputs are
hashed and injected into the physics; the answer emerges from *which physical
regime* the topology settles into — never from a boolean/arithmetic of the
operands (the **Two-Layer Rule**). Full schematic:
[`docs/oxexp-causal-set-design.md`](../../docs/oxexp-causal-set-design.md).

## The vision — operands are *claims*, not given qualia (built · Alpha 11)

Today you can feed `6 * 3` into the multiply operator — but that smuggles in a strong
assumption: that the *qualia* `6` and `3` are **entirely disambiguated**, pre-verified
literals. Under Linked Digital Dynamics they are not. Each is a **claim** — a statement that
may or may not hold — and the purpose this experiment grows toward is to **resolve claims,
not assume them**. This is what makes the ALU an experiment about **statements of intent**.

A claim is **onto-epistemically addressed by its verified state**:

- a **statement of state** — already *potentiated*: its lineage was grown (**VDF**) and it is
  now **FDV-verifiable** in one relational pass (a verified Shared Hub — *knowledge*);
- a **statement of hypothetical state** — *potentialized but yet to potentiate*: asserted and
  addressable, but not yet grown. It is confirmed only by the slower **VDF** capability of
  this (or another) experiment, after which it potentiates into a statement of state.

A result is **itself a claim**, its state inherited from its operands:

- if `6` and `3` are both **statements of state**, `6 * 3` is **FDV-verifiable** — fast,
  because the lineage already exists (the VDF-grounding rule: *a value is FDV-available only
  if previously VDF-grown*);
- if either is a **hypothetical** that has not potentiated, then `6 * 3` is a **hypothetical
  claim** — it must wait on VDF (possibly delegated to another experiment) before it can be
  FDV-verified; until then it is a *potentialized* node in the poset: addressable, unverified.

So the network can always tell a **state** from a **hypothesis-yet-to-potentiate**, and verify
each by the right means. The operators (Stages 1–5) are the *how*; the **claim with a verified
state** is the *what*.

**Built — the four-ring FDV arc (Alpha 11).** The vision above is now the resolver:

- **Ring 0/1 — the FDV agreement-witness.** Previously an op carried a verifiable witness *only
  when it ruptured* (sheared entropy); a coherent **agreement** (a dyadic/triadic Shared Hub — the
  *knowledge*) had none, so its causal-history address bound an empty witness and was forgeable.
  Now every regime that traversed work (logic, arithmetic, differential) seals a **settle
  witness** — the agreement coordinate, or the sheared membrane on rupture — so `causal_history`
  addresses, and `verify_delta` re-arrives on, an agreement *honestly*. `crypto_core` is untouched
  (a read-only membrane readout).
- **Ring 2 — the Claim, path-dependent by lineage.** Operands become **claims**; the result-claim
  is **confined by its operands' lineage**, so *which* `6` (a verified state vs a hypothetical; a
  `6` grown from `3+3` vs a primitive) yields a distinct claim. Load-bearing: the *bare* witness
  equivocates across distinct operations (measured **74%** collision), while the **confined
  claim-address** is uniquely addressable (**0%**) — knowledge is addressable only through the
  claim layer.
- **Ring 3 — potentiation + the VDF-grounding admission.** A **hypothesis** is *grown* into a
  **statement of state** by real unit-interval computation (`potentiate`); FDV (`admit`) admits
  only a grown state, routing a hypothesis to VDF first. "Grow then verify."
- **Ring 4 — knowledge-typing.** A claim types as *knowledge* (a grown state **within the
  determinism horizon**, `value ≤ 110` — a verified Shared Hub), *hypothesis* (un-grown), or
  *conjecture* (a grown state **beyond** the horizon — the free / bifurcation zone). The epistemic
  **slip** (`daemon/signature.py`, a **pluggable** metric via `set_slip_metric`) is the
  per-operation decoherence reading a claim carries.

`crypto_core` is untouched throughout (the freeze invariant holds); the rings are resolver +
observation-layer additions. The onto-epistemic account — number as a projection of linearity, the
`110+22` determinism horizon, and the slip as the *speed of decoherence* — is in
[`docs/onto-epistemic-number.md`](../../docs/onto-epistemic-number.md) and
[`docs/oaooa-loop-and-scale-invariance.md`](../../docs/oaooa-loop-and-scale-invariance.md).

Binding design: [`docs/oxexp-onto-epistemic-anchor-design.md`](../../docs/oxexp-onto-epistemic-anchor-design.md)
(the commit -> bridge -> lock pipeline that addresses a claim by its verification).

## The four referentials (→ existing primitives)

| Referential | Physical regime | Output role |
|---|---|---|
| Unit-Interval Measure | one VDF ratchet tick (baseline) | the clock |
| Dyadic | one vector claimed (`O`/`C` bifurcation) | a single claim |
| Triadic | **Triadic Closure** — both gate slots claimed (`E = 1 − O − C`) | stable agreement → **1** |
| Quadratic → Equivocation@0 | saturation: `H_d ≥ H_D_SATURATION` → bounded `HORIZON_RUPTURE` | annihilation → **0** |

## Stage 1 — AND / OR / NOT / XOR

Each operation is a **DM-tunnel-style triad** (a `NodeMatrix` + `HolographicEnvelope`
— the only place `H_d`/rupture live). The *operator* decides the injection pattern;
the operand bits only decide whether a claim is injected:

- **AND** — operands claim **distinct** slots; both `1`s close the triad → `1`, else `0`.
- **OR** — operands claim a **shared** slot **coherently**; any claim → dyadic → `1`.
- **XOR** — operands claim a **shared** slot **destructively**; `1 XOR 1` collides,
  cannot close a distinct triad, over-saturates to quadratic, and the **exhaust
  valve** (a bounded rupture scoped to the operation triad) annihilates the inputs →
  `0`; a single claim → dyadic → `1`.
- **NOT** — an implicit baseline-`1` claim; the operand collides with it destructively
  (`NOT 1 → 0`) or leaves it intact (`NOT 0 → 1`).

The result is a fixed `(operator, regime) → result` **lookup** — the only place an
answer is produced, and it never touches the operands.

## Stage 2 — ADD / MUL (endothermic scaling)

"Mass" is discrete Unit-Interval Measures the substate **absorbs**. **ADD** concatenates
the operands' unit streams (succession); **MUL** compounds them (nested groups — any `0`
annihilates). The result is the substate's own accumulated tick tally at the exothermic
release; a tally beyond capacity over-fills the membrane → quadratic rupture. Never
computed as `a + b` / `a * b`.

## Stage 3 — SUB / DIV (differential / excision)

The inverse of Stage 2: the substate accumulates operand A's mass, then **excises** mass
as algorithmic exhaust (the returned 6×6 buffer).

- **SUB** — excise operand B once; the result is the stabilised remaining mass. Excising
  more than exists (`B > A`) tears past the genesis baseline → bounded `HORIZON_RUPTURE`
  → equivocation to `0` (the inputs are physically annihilated).
- **DIV** — repeated excision; the result is how many full B-sized groups the substate
  sustained (the excision-cycle tally). **Div-by-zero** forces `H_d` past saturation
  immediately → instant rupture → `0`.

Read from the substate's own remaining mass / cycle tally — never `a − b` / `a // b`.

## Layout

- `experiment.py` — this plugin (stdlib-only): schema, settings (`stage` /
  `max_operand` / `cycle_size`), cycle, hooks.
- `daemon/causal_alu.py` — the crypto-bound resolver (the regime machine).
- `daemon/crypto_core.calculate_causal_set_drag` + `engines.py` `causal_set` (Z=500)
  — the physics engine.

## The apparatus (`/alu`)

The `/alu` participant UI is the **knowledge-resolution apparatus** — the four rings made operable
end to end:

1. **Compute** — resolve an operation; the result renders with its physical **regime** *and as a
   claim*: a **type** badge (a fresh result over bare operands is a *hypothesis*), the claim
   **address**, the settle **witness**, and the per-op **decoherence slip**.
2. **Potentiate → knowledge** — grow a hypothesis into knowledge (real unit-interval VDF work on
   the operands, then re-resolve); the badge flips *hypothesis → knowledge*, or *conjecture* for a
   result beyond the `110` determinism horizon.
3. **Measure signature** — render the substrate's live signature (regime census · proof-of-linearity
   · the `110+22` determinism horizon · the `74% → 0%` bare-witness→claim-address addressability ·
   the epistemic slip).

Endpoints: `POST /compute` (→ a claim), `POST /potentiate` (→ knowledge), `GET /signature` — all via
the dashboard proxy. Analysis tools (repo root): `signature_survey.py` (the survey CLI) and
`figure2_coincidence.py` (the slip's dynamical reading).

## Capture & observation

- **Real-time:** Z=500 stratum in the dashboard's 3D Macro-Lattice.
- **Persistent:** on cycle completion, the `[EXO]` inputs paired with each
  operation's `sheared_membrane_hash` are published to CKAN for offline
  cryptographic proof (design §7).

## Roadmap (Stages 4–5)

Stages 1-3 (logic · arithmetic · differential) are implemented. Remaining:
minimised-surprise (flat `H_d` — the Indifference Drive) → maximum-surprise
(Clock-Delta stress, capture the membrane at the event horizon). See the schematic.
