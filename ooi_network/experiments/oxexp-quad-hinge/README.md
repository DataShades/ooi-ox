# oxexp-quad-hinge — The Quad Hinge (Phase C)

Two **folded double-hinges** that mutually assure a shared '0' and co-measure any '1' — the *double-double
hinge*. Builds on [`oxexp-double-hinge`](../oxexp-double-hinge/). Design:
[`docs/oxexp-quad-hinge-design.md`](../../docs/oxexp-quad-hinge-design.md).

## The two reference points (both ground-set)

- **0** = the **fold** — `knowing = being` (the ground's coherent precision ≈ **4.23**, GROUND-INVARIANT).
- **1** = the **witness horizon** — `knowing = 2 · being` (one half-life above the 0).

A priori agreement is **grounded in the shared immutable prior** (the pinned baseline both fold on) — *not a
tolerance / capture range* (a posteriori corrective cannot found a priori acceptance). **Identity** of stance
(`rate_a = rate_b`) → an **identical** fold, *exactly*, at any value; a **relational difference** is a **real**
fold-slip, *measured*, never captured. `assured` = both **grounded** (folded) in the prior — unconditional on the
slip. (Verified: `run(1.0, 3.0)` → being 137 vs 46, both grounded → assured, a tiny relational slip; `run(r, r)` →
identical fold exactly, slip 0 at any value.)

## v1 = parallel co-measurement (XOR); the sponge is the iteration

The '1' is co-measured by **parallel co-measurement** — both folded pairs resolve it and an **XOR** tests
the match (`0` = agree, `1` = differ). **Hypothesis (v2, not built):** a witness is more a **sponge**
(absorptive — a kind of *indifference*) than a concurrent XOR match; it *absorbs* the claim onto its own
folded ground rather than comparing it. This axis is expected to iterate.

## Anti-chaos — compose only folded pairs

The **fold is a shared fixed point** (across the well-resolved regime it barely moves — ~3% spread), so
folded pairs can agree on the 0. The raw **being is a moving target** (`∝ 1/rate` — ~300% spread, scattering
~90× more than the fold), so a **bare, unfolded third hinge** has no shared 0 to offer — the **double-pendulum**
failure. `chaos()` shows this as a rate sweep: `fold_is_fixed_point` vs `being_is_moving_target`. (Push the
range extreme and the fold itself starts to drift — the regime caution: over-extending the difference is its
own instability.)

## Routes

- `POST /quad-hinge/run` — record one quad (two folded double-hinges); returns both signatures, the XOR
  co-measure, the fold slip, and whether it is assured.
- `GET /quad-hinge/data` — the recorded dataset.
- `POST /quad-hinge/chaos` — derived: the fold-fixed-point vs being-moving-target contrast (the chaos rule).

Engine `daemon/quad_hinge.py`; page `client/causal/quad-hinge.html`. A readout over the frozen substrate —
`figure2_coincidence` and `crypto_core` untouched.
