# oxexp-hinge — The Hinge

The first experiment to **use** the pinned quad-slip baseline as an instrument. The baseline — the pure 'is',
`quad_slip.baseline()` — is the **hinge** onto which epistemic claims attach as **effectual** despite relational
differences over time, space, and causal actors.

## Phase A — the time hinge (built)

Two causal **actors** each instantiate the shared baseline 'is'. A relational **time-rate difference** `rate_eps`
separates them (actor B's bus-detune = A's × (1 + `rate_eps`)). Each reads an **address** on the shared 'is' (the
y-projection at the catch, rounded to the readout precision **Pi** = `readout_dp`). A claim is **effectual** while
the two actors agree to within **one Pi-quantum** (`10⁻ᵈᵖ`); the un-agreed part is the **slip**.

- `rate_eps = 0` → identical 'is' → **effectual forever** (a pure offset is absorbed; the address is frame-independent).
- `rate_eps > 0` → effectual up to the **effectual horizon ≈ quantum / (drift × rate_eps)** — the cross-actor form
  of the coherence-horizon `1/difference` law. Verified: horizon ∝ `1/rate_eps` (0.1→2356, 0.2→1178) and ∝ `10⁻ᵈᵖ`
  (finer Pi → ~10× shorter per +1 dp).

### Further findings (design doc §4)

- **The horizon is quantised to the catch laps of the shared 'is'** — swept, it steps *down through* the baseline's
  own catch laps (237 → 137 → 92 → 47 → … → 1), never between them; the difference only picks the rung.
- **The laps octave staircase** (`laps_sweep`, summary-only to `2¹⁹⁺`). On log-residual vs octave the residual is a
  straight line: at rate_eps 1.0 / Pi 1 it **emerges** (`0.0001`) at `2⁸` and crosses the Pi-quantum (the **horizon**)
  at `2¹⁸`.
- **The true emergence = lap 137 — the ground's own `bit_onset_lap`.** At the *unit* difference (`rate_eps 1.0`, where
  the inter-actor detune-difference equals the ground's own detune) the two actors first become distinguishable exactly
  at the baseline's first bit. Robust (~`5×10¹⁰`× the float floor). Steven's reading: **the emergence of spacetime from
  sub-spacetime** — below it the actors are bit-identical (one undifferentiated 'is').
- **The Pi = 5 knife-edge** — at Pi = 5 a horizon can flip on a single floating-point bit (the determinism / resolution
  floor). The double hinge re-reads this as **over-precision**.

**Emergence and horizon are the two ends of one staircase** — the residual first *resolving* (a display half-bit) and
first *exceeding the Pi-quantum*. That staircase is what the **[double hinge](../oxexp-double-hinge/)** crosses.

## Shape

- **Plugin** `experiment.py` — slug `hinge`; `laps_max`; `capture_route → /hinge`.
- **Engine** `daemon/hinge.py` — two actors on `quad_slip.BASELINE`; reuses `figure2_coincidence`; `run()` / `record_for()`.
- **SoA** — `_ensure_singleton("hinge")`; `POST /hinge/run`, `GET /hinge/data`, `POST /hinge/laps-sweep` (the octave staircase, derived).
- **Dashboard** — `/hinge` page; `/hinge/run`, `/hinge/data` proxies.
- **Page** `client/causal/hinge.html` — the effectual trace (residual vs lap, effectual/slip coloured, the
  Pi-quantum threshold + the effectual horizon) + run → record + the dataset.
- **Local-first**; a readout over the frozen substrate. Test-pinned (`tests/test_hinge.py`, 6/6).

## Phase B — the space hinge (built)

A `space_offset` (actor B's placement non-congruence) is a pure **constant** — the 'is' is footprint-blind (the
separation cancels in `y`) — so it's a known transform, **fully absorbed**: the effectual residual and the horizon
are *independent* of it (only `raw_residual` carries the constant), and space alone (`rate_eps = 0`) is effectual
forever. **Space is free — only the time-rate costs.** Next: the multiway-path leg.

## Phase C (design)

- actors as **federation nodes** (`present/attest/confirm`); the residual drives **trust-decay** → the IAM / accord
  substrate.

Design: [`docs/oxexp-hinge-design.md`](../../docs/oxexp-hinge-design.md).
