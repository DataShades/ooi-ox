# oxexp-xor — The XOR Gate (the v2 sponge witness)

The XOR read **from the a-priori**: an **open/closed gate** (the shared prior as reference) plus the
**sponge** that absorbs an open difference. The v2 of the [quad-hinge](../oxexp-quad-hinge/) witness (v1 was
the XOR *match*); built on the [double hinge](../oxexp-double-hinge/). Design:
[`docs/oxexp-xor-design.md`](../../docs/oxexp-xor-design.md).

## The gate + the sponge

- **GATE** — `XOR(claim, prior)`: **CLOSED** = identity with the prior (`claim_rate 0`); **OPEN** = a
  difference. This is the LDD **O/C** (open/closed).
- **SPONGE** — the folded witness **absorbs** an open claim by **re-grounding** it on the prior (relocating it
  on the witness's fold — *attest*). **Grounded** (folded) claim → **absorbed**, the gate re-closes (the
  difference metabolised). **Un-groundable** (bare, or not-yet-folded) → a **residual E** (the anti-causal
  bit; the trust-decay signal).

**Absorption is re-grounding on the prior, never a tolerance** — a grounded difference of *any* size absorbs;
an ungrounded one leaves the residual E regardless of size. Verified: `claim_rate 1.0` *and* `8.0` both
absorb (no tolerance); a **bare** claim → `E = 1`; an **under-observed** claim → `E = 1` now, then **absorbs
the moment it folds** (grounding at `claim_laps ≈ 2·being`, its own witness horizon).

## Metabolic indifference

The sponge is *indifferent* to the difference — it absorbs regardless — but **metabolically** (re-grounds it
into the prior). A **non-metabolic** sponge (soak without re-grounding → a persistent residual) is the SX
accord's *pathological* indifference. The E is where that line is read.

## Routes

- `POST /xor/run` — present a claim to the gate + sponge; returns the gate (open/closed), absorbed, the
  residual E, and the state.
- `GET /xor/data` — the recorded dataset.
- `POST /xor/grounding-sweep` — derived: sweep the claim's window and watch E → 0 the moment it grounds.

Engine `daemon/xor.py`; page `client/causal/xor.html`. A readout over the frozen substrate —
`figure2_coincidence` and `crypto_core` untouched.
