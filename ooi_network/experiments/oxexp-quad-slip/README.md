# oxexp-quad-slip — The Quad Slip

Four **independent** figure-2 slips in 3D — the double-slip x-pair plus a z-pair (rotated 90° about the y-axis) —
observed through **two gaps** at a shared centre.

- **Slip 1** `(0,0,0)` → +x, **Slip 2** `(25,0,0)` → −x — the double-slip pair (x-y plane).
- **Slip 3** `(12.5,0,12.5)` → −z, **Slip 4** `(12.5,0,−12.5)` → +z — Slip 1/2 **rotated 90° about the y-axis**
  (y-z plane). All share the centre `(12.5,0,0)` and the vertical y-axis.

The observable is the **x-gap** (Slip 1/2) and the **z-gap** (Slip 3/4), each lifted onto the central gauge as a
height in **y**. Congruent placement → `x-gap = z-gap`, the catches on the diagonal, the **y-differential** `x−z = 0`.
The hypothesis: x and z confine y into a **projected differential** — flat now, emergent as the placements diverge.
*Seen in the data, not asserted.*

## Shape

- **Plugin** `experiment.py` — slug `quad-slip`; `laps_max`; `capture_route → /quad-slip`.
- **Engine** `daemon/quad_slip.py` — four 3D placements; reuses `figure2_coincidence`; `run()` / `record_for()`.
- **SoA** — `_ensure_singleton("quad-slip")`; `POST /quad-slip/run`, `GET /quad-slip/data`.
- **Dashboard** — `/quad-slip` page; `/quad-slip/run`, `/quad-slip/data` proxies.
- **Page** `client/causal/quad-slip.html` — the **drag-to-orbit** isometric 3D scene (four slips + the central
  y-gauge with x-gap/z-gap catch dots) + the flat `(x-gap, z-gap)` gauge + the y-differential readout + run → record.
- **Local-first**; a readout over the frozen geometry. Test-pinned (`tests/test_quad_slip.py`, 4/4).

## The symmetry-breaking diff & the y-projection

The symmetric quad is the **coherent ground state**: `x-gap = z-gap`, the y-differential `0`. The page's
**z-detune** control (`z_detune`) lengthens the z-pair's bus, detuning its slip so the z-gap **drifts** while the
x-pair is untouched — the **y-projection** (`diff_abs_max = max |x−z|`) **lifts off 0** as the symmetry breaks
(`z_detune = 0.5` → the z-pair's catches move and `diff_abs_max ≈ 21`). At larger detune the z-gap **flips sign
repeatedly** (the z-confinement inverting lap after lap) — the **tennis-racket / intermediate-axis** signature, with
**y** the unstable axis the broken x/z symmetry resolves into (design doc §7).

Two more knobs, **x-sep** (`x_sep`) and **z-sep** (`z_sep`, default `25` each), set the Slip 1↔2 and Slip 3↔4
separations — *placement* breaks: the y-projection becomes the **constant** offset `x_sep − z_sep` (a flat, lifted
trace; `z_sep = 30` → every `diff = −5`, the other pair untouched), distinct from z-detune's oscillation. The three
**compose** — placement (`x_sep`, `z_sep`) + dynamics (`z_detune`). The cross re-centres at `x_sep/2`; the z-pair
widens about `z = 0`. The dataset table carries `x-sep`, `z-sep`, `z-detune`, the four catches as one comma-separated
column, and the `y-proj` (`diff_abs_max`); decimal masks keep full precision.

The page's **z-detune sweep** card (`POST /quad-slip/sweep`, derived / not recorded) maps the winding ratio `z/x`
and the y-amplitude vs detune — the **mode-locking test**. Result: **no lock** — because the pairs are
*independent* (no coupling), the ratio descends smoothly with no wide plateau; the conjectured golden-mean
(`13:8 ≈ φ`) lock is absent (it was adjacent-integer aliasing at 21 laps). The y-projection is a linear beat
between two uncoupled clocks; true mode-locking would require coupling the pairs (design doc §8).

*Precision caution:* an apparent x-gap *crossing* of `21` at lap `735 = 35×21` was a 4-dp-`D` rounding artifact
(the gap drifts ~`0.04` over ~700 laps); at full precision the gap approaches but never crosses its `21`-ceiling —
a live instance of the determinism floor. The engine reads the gap at full precision. See the design doc §6.

## The instrument baseline — the sub-spacetime calibration (the series result)

The **result** of the slip → double-slip → quad-slip series. At one **pinned** calibration (`quad_slip.BASELINE`: mask
`2,0,3,1`, `x_sep = z_sep = 1.575`, `z_detune = 1.1e-7`, readout `4 dp`, `laps = 1024`) the y-projection becomes an
**ontologically pure 'is'** — a featureless coherence ramp read through the floor as a **pre-spacetime ground**: an a-priori origin
+ 5 zeros (`1 + 5 = 6` nodes on `y = 0`), after which the onto-epistemic **bit** resolves (~10 segments per epoch).
`run()` reports it as the `frame` field; `quad_slip.baseline()` / `POST /quad-slip/baseline` run the **pinned**
reference (always the identical row), which the page's **pre-spacetime baseline** card calls. *Hypothesis:*
this is the OOI's functional sub-spacetime calibration — the 'is' onto which time/space epistemics anchor
(`1 = 1 hour`, in the ideal / aught / actual modes), addressable over a multiway path selection (design doc §9).

**Pi (`readout_dp`)** is the resolution control — the precision-over-time at which the continuous y-projection
resolves to a discrete bit, setting the pre-spacetime depth (dp 4 → 6 nodes; finer dp ingresses the measure sooner).
It's the quartic→quintic threshold (Abel–Ruffini): the continuous 'is' has no closed form, so it resolves
computationally / discretely at rate Pi.

Design: [`docs/oxexp-quad-slip-design.md`](../../docs/oxexp-quad-slip-design.md).
