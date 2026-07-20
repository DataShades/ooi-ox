# oxexp-double-hinge — The Double Hinge

The ontological emergence of the shared 'is' (**being**) crossed orthogonally with its onto-epistemic
reading (**knowing**), meeting at the fold `(0.5, 0.5)`. Builds on [`oxexp-hinge`](../oxexp-hinge/).
Design: [`docs/oxexp-double-hinge-design.md`](../../docs/oxexp-double-hinge-design.md).

## The two axes

- **X — being** (ontological): the *emergence* — the inter-actor residual first resolves at the ground
  scale. Driven by the relational **difference** `rate_eps`. At the unit difference this is **lap 137**
  (the baseline's own bit-onset).
- **Y — knowing** (onto-epistemic): the *horizon* — an observer at precision **`Pi`** first registers the
  difference. Driven by `Pi`.

## The measured result

- The **coherent precision is `Pi ≈ 4`** — exactly the baseline's own `readout_dp`. The ground reads
  itself coherently.
- **`Pi ≥ 5` = "knowing leads" = over-precision** (reading below the 'is' floor) — the same Pi = 5
  knife-edge, from the other direction.
- The coherent precision is **~invariant to the difference** — coherence is a property of the ground.
- The fold has a **witness horizon** — the minimum observation to *locate* it (the coherent Pi's own knowing; **237**
  at the unit difference). Below it only the leading side is visible and the reading **mislocates into over-precision**;
  the engine flags `settled` / `witness_horizon`. Self-referential: *too-short observation is indistinguishable from
  too-fine precision.*
- **Catch-step probe (tested, refuted):** the coherent knowing is *not* a fixed catch-step past being — swept over the
  difference, the real law is a **ratio**, `witness_horizon ≈ 2 × being` (the Pi-4 quantum `10⁻⁴` vs the ground
  half-bit `5×10⁻⁵`, a 2 : 1 threshold ratio on one residual ramp; catch-quantised, so it jitters around 2). And
  `coherent_pi` sits at mode **4** (genuinely wobbling to 5 at a few rates via catch-quantisation) without drifting
  with the difference — coherence is a property of the ground.
- **The fold, pinned (fractional-Pi sweep):** sweeping Pi continuously (quantum `10⁻ᴾⁱ`), the slip crosses 0 at
  **Pi ≈ 4.23 = −log₁₀(residual at being's lap)** — the precision whose quantum equals the residual where the 'is'
  first resolves. A well-resolved fold (not the Pi=5 knife-edge); the integer Pi 4 is its nearest observable readout.

The slip off the fold is measured in **half-lives** (octaves): `log₂(knowing / being)`. The **witness** is
the experimenter (the third of `Pi = 3`'s two-actors-plus-one). *Parked:* Y as a second actor-pair.

## Routes

- `POST /double-hinge/run` — record one difference (sweeps `Pi`); returns being, the per-Pi knowing, the
  coherent Pi.
- `GET /double-hinge/data` — the recorded dataset.
- `POST /double-hinge/cross` — derived: sweep `rate_eps`, read the coherent-Pi invariance.
- `POST /double-hinge/pi-sweep` — derived: sweep Pi at fractional resolution, pin the fold (slip = 0).

Engine `daemon/double_hinge.py`; page `client/causal/double-hinge.html`. A readout over the frozen
substrate — `figure2_coincidence` and `crypto_core` untouched.
