# oxexp-holographic-relativity — Holographic Relativity I & II

**Status: Alpha 10 · I (the faithful port) + II (the substrate lens), both built.** Experiment 06
on the OOI platform — a port of Steven's **LDD Holographic Relativistic CA Engine** onto the Z=500
stratum; the first two experiments of the Holographic Relativity series under one plugin (the
`mode` setting: toy = **I**, substrate = **II**). Full schematic + the Planck-geometry figures:
[`docs/oxexp-holographic-relativity-design.md`](../../docs/oxexp-holographic-relativity-design.md).
The series continues as **III — the Rule Space**:
[`docs/oxexp-holographic-relativity-3-design.md`](../../docs/oxexp-holographic-relativity-3-design.md).

## What it is

Two 6×6 **observer frames** are evolved for *different proper times* — Observer A for
`local_vdf` ticks, Observer B for `local_vdf + delta` (floored at 0) — by an additive
mod-2 Moore CA on a torus. Each frame is serialised to 42 bits (36 grid + 6 of
`ticks mod 64`); the two concatenate into an **84-bit phase space**, which is **stride-5
permuted into a 4×21 cage** (the NodeMatrix, 8:5:8) and **isolation-filtered** (the
*anvil*: a `1` with no Moore neighbour is sheared to `0`). The survivors are the
**Phase-Locked Microstate**, the sheared bits are the **Algorithmic Exhaust**, and their
count is the **Entropy**.

`delta_vdf` is **informational relativity**: as Observer B's frame approaches A's
(δ → −local_vdf drives B toward 0 proper-time), the entropy *cadences* — the holographic
signature (the bulk frames go periodic while the boundary confinement keeps ratcheting).

## Two modes (`mode` setting)

- **`toy`** (Phase A, default) — the additive mod-2 Moore CA engine above.
- **`substrate`** (Phase B) — the **lens** (`daemon/holographic_substrate.py`): the same
  serialise / stride-5 cage / anvil readout driven from **real `crypto_core` NodeMatrix
  frames** (two observers seeded distinctly from the channel, advanced by real ratchet
  ticks), so **δ is the genuine cross-stratum Clock-Delta**. The Two-Layer Rule — the real
  ratchet is the dynamics, the cage/anvil is the lens. Reads `crypto_core` read-only (the
  freeze invariant); the `causal_set` drag is a cheap hash read, so it's fast + deterministic.

## Causally-gated execution

The physics here **only runs forward when an `[EXO]` cause makes it** — a UI input, a
script, or an algorithmic ratchet. There is **no free-running loop**. Each forward step is
one caused, deterministic, stateless evaluation `evaluate(seeds, local_vdf, delta_vdf)`
via `POST /experiments/{id}/tick`. A "play" sweep is a client-side sequence of caused
ticks. This is the controlled running of exo-dynamic spacetime.

## Grounding (the two figures)

- **Figure 1** — the 4×21 cage *is* the NodeMatrix: 8-col High-Latency VDF Buffer · 5-col
  Hardware Extraction Aperture (col 11 = the sync centre) · 8-col Effectual Exhaust; rows
  L1 √2 / L2 π / L3 Δ-impedance / L4 normalisation (forward L1-L2, reverse-cache-shift
  L3-L4).
- **Figure 2** — the Planck-level geometry: 6×6 → 21-cycle phase-lock compression, VDF
  runway 1→11, Receiving Node Sync at (11.5, 0.5), aperture 5, domain wall, drag boundary.
  Grounds **110 = 84 + 26** (84 = the two-node temporal volume = the 4×21; 26 = the
  crossing vector = 13 past + 13 emerging; the 13th disambiguated at 11.5).

## Dataset export (CKAN)

`POST /experiments/{id}/sweep` (the viewer's **Export Dataset** button, default δ −110→+366)
evaluates the entropy cadence across the δ range and **publishes it to CKAN** —
`ckan_publish.publish_relativity`, kind `holographic_relativity_dataset`. It live-pushes when
`OOI_CKAN_*` are configured, else simulates to the dummy node, so it's also the way to
**exercise the CKAN connector's export**. The sweep evolves Observer B incrementally and
caches it, so the whole −110→+366 run costs ~one B-evolution, not 477 re-evolutions; rows
are compact (`{delta, ticks_b, entropy}`) and the frames re-derive from the seeds + params
(reproducible).

## Bit-exact validation

The port reproduces Steven's corrected reference exports **exactly** — entropy `5/4/7/6` at
`local_vdf=110`, δ −110/−109/−108/−107, with Observer A a still life and Observer B
annihilating to all-zero by `ticks_b=2`. Locked by
`tests/test_holographic_ca.py::test_reproduces_reference_exports_bit_exact`.

## Deploy & operation (operator quickstart)

**What to start.** This experiment ships with the platform — **no new infrastructure and no
new env var** (it rides the Z=500 stratum; the CKAN export reuses the existing `OOI_CKAN_*` /
`OOI_CKAN_DUMMY_DIR`, and the genesis persists via the Alpha-10 `OOI_STATE_DIR`). After a
`git pull`, **restart both services** — `ooi-network` (the engine + `/tick` / `/sweep` /
`/cadence`) and `ooi-dashboard` (the `/relativity` viewer + its proxies):
```bash
sudo systemctl restart ooi-network ooi-dashboard
```

**What to grant, and genesis** (deny-by-default, like every experiment). On the box —
localhost + boundary token (or the `/console`):
```bash
TOKEN=$(grep '^OOI_BOUNDARY_TOKEN=' /etc/ooi-ox/ooi-network.env | cut -d= -f2-)
H=(-H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json'); SOA=http://127.0.0.1:8000

curl -X POST "$SOA/admin/experiments/holographic_relativity/enable" "${H[@]}"
# grant the knobs you intend to set at genesis (an ungranted knob stays at its plugin default)
curl -X PUT  "$SOA/admin/experiments/holographic_relativity/grants" "${H[@]}" \
  -d '{"grants":{"mode":{"mode":"open"},"seed_a":{"mode":"open"},"seed_b":{"mode":"open"},
       "local_vdf_max":{"mode":"open"},"delta_range":{"mode":"open"}}}'
curl -X POST "$SOA/admin/experiment/genesis" "${H[@]}" \
  -d '{"slug":"holographic_relativity","settings":{"mode":"toy","seed_a":"checkerboard","seed_b":"stripes","local_vdf_max":512,"delta_range":512}}'
# -> returns experiment_id ; for the substrate lens set "mode":"substrate"
```

| knob | values | meaning |
|---|---|---|
| `mode` | `toy` \| `substrate` | `toy` = the mod-2 CA engine; `substrate` = the lens over real `crypto_core` frames |
| `seed_a` / `seed_b` | `checkerboard` \| `stripes` \| `vacuum` | the two observer seed frames (toy mode) |
| `local_vdf_max` | 1–4096 | ceiling on the Observer-A baseline a tick may request |
| `delta_range` | 1–4096 | ceiling on \|δ\| a tick/sweep may request |

(All `participant_visible`; the live ceilings are discoverable via `GET /experiments/available`.
To pin the substrate lens for a run, grant `mode` as `{"mode":"locked","value":"substrate"}`.)

**Run it.** Open `https://dev.opendata.ai/relativity?experiment_id=<id>` — move the sliders
(each is a *caused* tick; no free-run) and use **Export Dataset** to sweep δ −110→+366 and
publish the cadence to CKAN. In **toy** mode the viewer also offers **Generate Random Vacuum**
/ **Genesis Seeds**: the former reseeds *both* observers from a fresh random false-vacuum (a
per-click nonce sent as `vacuum_seed` on the next caused tick — still deterministic and
reproducible *given that nonce*, and it leaves the immutable genesis `seed_a`/`seed_b`
untouched), the latter returns to the genesis seeds. (The control is hidden in `substrate`
mode, where the frames come from `crypto_core`, not a seed.) Operator walkthrough:
INSTALL-alpha10 §8d.

**Linking to other experiments — not required.** Holographic Relativity is **standalone**: it
generates its own observer frames (the toy CA, or — in `substrate` mode — its *own* channel's
`crypto_core` NodeMatrix), so it needs **no `source` pairing** to run. (Contrast
`causal_history`, which *must* be paired to a `causal_set`/chat via its `source` setting.) The
only cross-experiment link is a **roadmap** option — feeding this experiment's *exhaust* into a
`causal_history` topology as a deterministic entropy source — and that is **not yet built**.

## Layout

- `experiment.py` — this plugin (stdlib-only): schema, settings (`seed_a` / `seed_b` /
  `local_vdf_max` / `delta_range`), hooks.
- `daemon/holographic_ca.py` — the deterministic engine (CA tick · serialise · stride-5
  cage · anvil · `sweep`).
- The SoA wires the caused `POST /experiments/{id}/tick` (+ `GET …/cadence`,
  `POST …/sweep`); the dashboard serves the 3-panel viewer at `/relativity`.

## Freeze invariant

Observation + `[EXO]` only. Rides the Z=500 stratum (`physics_engine = "causal_set"`); it
never touches `crypto_core`, the engines, or the walls. Adding it changes no core physics.

## Roadmap

- **Phase A ✅:** the faithful port — engine, caused `/tick`, the `/relativity` viewer, the
  bit-exact reference validation, and the **δ-sweep dataset export to CKAN** (`/sweep`).
- **Phase B ✅:** the **substrate lens** (`mode: substrate`) — real `crypto_core` NodeMatrix
  frames at differing ratchet-tick counts through the same readout; δ = the real Clock-Delta.
- **Later:** Figure-1 register directionality + aperture-localised extraction; optionally
  feed the exhaust into `causal_history`.
