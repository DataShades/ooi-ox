# oxexp-channel — The Being Channel

**The being read as an information channel — capacity `C = signal − noise`, every term measured.** Input = the
rate (which sets the being = the **signal**); the confinement resolves it toward the '1'; the output is read
within an **observation budget** (laps).

- **signal** = `log₂(being)` — bits of being-resolution the channel offers.
- **reliability** = `fold / 4.23` — the coherence fraction (`4.23` = the ground's own precision). This is the
  **foam** term: the measured **fold decay** drives reliability → 0.
- **settled gate** = `horizon ≤ budget` — the **indifference** term: if the being's horizon exceeds the
  observation window it isn't reliably resolved → capacity 0.
- **`C(r) = settled · (fold/4.23) · log₂(being)`** (= signal − noise).

## The measured result

`C(r)` is a **band** — zero at **indifference** (too slow, unsettled) and at **foam** (too fast, being floors
to 1), finite between. The peak sits at the **reliable-band edge `≈ 2·fundamental / budget = 274/budget`**, so
the **optimum rate is budget-dependent** — a *relativity of the observation window*. At the pinned `2^10`
baseline the peak is `≈ 0.24`: **0.25 sits at 99 % of peak** (Steven's 0.25 band is the optimum), while
`0.5 (88 %)` and `0.75 (83 %)` sit inside the band but are **not** separate peaks — **one peak, not a triplet.**

## Endpoints

- `POST /channel/sweep` — the capacity band `C(r)` at a budget (points + peak + band + edges); records one row.
- `POST /channel/budget-sweep` — the optimum rate vs the observation budget (the window relativity). Derived.
- `GET  /channel/data` — the recorded dataset.
- Page: `/channel` (`client/causal/channel.html`) — the band panel + the budget-dependence panel.

Engine `daemon/channel.py` (reuses `double_hinge.fold_of`; the being/horizon/fold grid is cached). A readout
over the frozen substrate — nothing modified. **MODEL-INTERNAL; no physics claimed.**

## Phases (recorded, not built)

- **Phase 2 — the co-constructive channel.** Two actors A, B; the *shared* capacity = the mutual information
  `I(A_being ; B_being)` — the non-redundant surprise two actors build together. Does the co-construction also
  optimise at ~0.25, or spread the optima?
- **Subsequent — the 2× dyadic / 3× triadic of the 0.25 band.** Three **stable, orthogonal** 0.25-band
  channels would carry greater joint capacity — a true **x, y, z spatial emergence** governed by the 0.25 band
  dynamics (ties the [quad-slip](../oxexp-quad-slip/) 3-D sub-spacetime instrument). Steven's candidate for how
  spatial dimensionality itself emerges from three orthogonal max-capacity channels.
