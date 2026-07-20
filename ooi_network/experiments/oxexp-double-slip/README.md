# oxexp-double-slip — The Double Slip

Two **independent** figure-2 slips observed through the gap between them.

- **Slip 1** = the base slip ([`oxexp-slip`](../oxexp-slip/README.md)), origin `(0,0)`, opening right.
- **Slip 2** = Slip 1 **inverted over the y-axis** (`x → −x`), origin translated to `(25,0)` — opening
  **left**, facing Slip 1, so `B2 = (25 − x_B1)` (a mirror about the midpoint `x = 12.5`).

Each slip computes its **own** catches (its own `figure2_coincidence` pass), so the two are dynamically
independent even where — being congruent — they catch on the same laps. The **observable** is the projected
gap `x_B2 − x_B1` sampled at each catch, plotted as a height on the gauge at the midpoint and coloured by
direction: **approaching** while the gap closes (B1 outbound), **receding** while it opens (B1 return).

`origin2` is a parameter — the kernel for **slip-differential relativity over loops**: Slip 2's origin moving
away from Slip 1 under a variety of conditions.

## Shape

- **Plugin** `experiment.py` — slug `double-slip`; `laps_max` setting; `capture_route → /double-slip`.
- **Engine** `daemon/double_slip.py` — reuses `figure2_coincidence.py` **unmodified**;
  `run(origin2, mask, yellow, laps)` → both slips' geometry + catches and the gap-plot points.
- **SoA** — `_ensure_singleton("double-slip")`; `POST /double-slip/run`, `GET /double-slip/data`.
- **Dashboard** — `/double-slip` page; `/double-slip/run`, `/double-slip/data` proxies.
- **Page** `client/causal/double-slip.html` — both slips animating + the midpoint gap gauge + the dataset.
- **Local-first**; a readout over the frozen geometry (`physics_engine = causal_set`, Z=500). No core physics.

## The differential & the wide-mask confinement

`origin2` is a parameter, so the **differential** is read by **sweeping origin₂** (`/double-slip/sweep` — no
recording; one run, projected, since the catches are origin-invariant). The page's *origin₂ sweep* card shows the
gap band crossing zero (the linear relativity), the `4×21` NodeMatrix gridlines (the gap **locks** onto them), and a
**fine-probe staircase** (the readout / determinism floor).

Open the mask **wide** (`(2,0,11,1)`) and it becomes the **coherence of two cellular automata, restricted to a
linear attenuation, entirely confined within the x/y plane**: each slip catches **13** times (Fibonacci `5 → 8 → 13`),
`2` approaching (the tip) + `11` receding forming a **linear ladder** anchored at the NodeMatrix **`21`**, attenuating
at `2·|slip|` per rung — the two mirror-systems *entirely attenuated to each other*. The bracketing origins
`25.5111` / `25.5001` straddle the `21` landing, tied to **`110`** — Rule 110 (the Turing-complete elementary CA)
and the LDD determinism-`110`. See the design doc §6–7.

Design: [`docs/oxexp-double-slip-design.md`](../../docs/oxexp-double-slip-design.md).
