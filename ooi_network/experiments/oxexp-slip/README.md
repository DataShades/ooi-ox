# oxexp-slip — The Slip

The figure-2 dynamical reading of **the slip** as a first-class OOI experiment: it runs the slip
geometry (A's triadic loop vs B's `(11.5, 0.5)` dyadic bus line through the prime mask) and emits the
**dataset it generates** — one record per run.

- **Plugin contract:** `experiment.py` (slug `slip`; `physics_engine = causal_set`, Z=500).
- **Engine:** [`daemon/slip.py`](../../daemon/slip.py) — reuses the authoritative
  [`figure2_coincidence.py`](../../../figure2_coincidence.py) (passes parameters in; never modifies it).
- **Page:** `client/causal/slip.html`, served at **`/slip`** (a singleton; no `experiment_id` in the URL).
- **Dataset:** one row per run — `(mask, yellow, laps)` + the outputs (`T`, `D`, slip, beat, windows,
  coincidences, first-catch lap). Local-first (records + SoA state); CKAN publish is a follow-on.

A **readout over the frozen geometry** — no core physics; `crypto_core` untouched. The page also carries
an **illustrative** succession-vs-spanning view that changes nothing in the dynamics.

Design: [`docs/oxexp-slip-design.md`](../../docs/oxexp-slip-design.md),
[`docs/onto-epistemic-number.md`](../../docs/onto-epistemic-number.md) §5–6.
