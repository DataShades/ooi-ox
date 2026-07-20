# OOI — Linked Digital Dynamics · Alpha v12

**Project:** Objective Observer Initiative (OOI)  
**Release:** Alpha v7 — CR LDD-Alpha7-001: Exo-Dynamic Inversion & Modular Experimental Platform · CR LDD-Alpha7-002: Reconstructed Time (capture, records & Observatory grid) · CR LDD-Alpha7-003: Ephemeral Encrypted Chat (Experiment 02) · CR LDD-Alpha7-004: Capture UX + OaOooa standard protocol pages · CR LDD-Alpha7-005: Ontological Echoes (Experiment 03 — agentic swarm injection)  
**Alpha v8** — CR LDD-Alpha8-001/002/003: Responsive mobile UI · Observatory launcher · unified OOI aesthetic (atop Alpha v6: Nested Spacetime Wavefronts + Spanning Tree Polarization + Holographic Boundary Limits)  
**Alpha v9** — Server governance (experiment settings + grant envelopes + operator console) · Causal ALU (Experiment 04, `oxexp-causal-set`) · durable control-plane persistence  
**Alpha v10** — Causal ALU Stage 3 (differential SUB/DIV via mass excision) · state-persistence operational baseline for sysops  
**Alpha v11** — The Causal ALU operates via **Fast Delta Verification** (the four-ring claim-resolution arc) and becomes a **knowledge-resolution apparatus** (`/alu`: compute → potentiate → measure signature) · the onto-epistemic account of number (projection of linearity; the slip as the speed of decoherence)  
**Alpha v12** (`0.14.0`, current) — **Federation root handshake** (node↔root-SoA *trust attestation*: present → attest → ping → trust-decay → re-anchor → brick, + seed-anchor derivation; the first networking iteration, peer mesh designed but unbuilt) · an `[EXO]` / governance / federation release — the `[ENDO]` core stays **frozen**  
**Alpha v13 — in progress** — the **CX (Code Experience)** informational anchor. **Built on `dev`:** the **code anchor** (commit → seal → verify → `mldata`) + the **CX experiment** (per-folder **phase-locks** minting moment-keys at verifiable time · a durable **tamper-sealed registry** · **byte confinement** `cx-seal`/`cx-open` · a whole-tree **release ceremony** `release --soa`). **Planned (design):** the **grant × verification × RACI** model + the access hierarchy + the formal release (deferred to persona key custody + the public push). See [`docs/cx-experiment-design.md`](docs/cx-experiment-design.md) + [`docs/grants-verification-raci-design.md`](docs/grants-verification-raci-design.md)  
**Classification:** the public edition (2026-07-17) — source-visible under `OOI-RESTRICTED-ALPHA13`
(all rights reserved; source-visible is **not** open-source). The design corpus (`docs/`) and the
ops runbooks (`deploy/`) are **held on the private origin** — not part of the public cut; the
public accountability record is the code-anchor signal + lineage at `mldata.opendata.ai`.  
**Prepared by:** the **Starl3n** persona · held by **Link Web Services Pty Ltd** (t/a Link Digital)  

---

## What This Is

This codebase is a working demonstration of the **Linked Digital Dynamics (LDD)** cryptographic framework applied to a real-time encrypted chat network. It proves four properties simultaneously:

1. **Secure group communication** — messages are double-encrypted: a symmetric channel key for content, a Diffie-Hellman bilateral ratchet for transport between every node pair.
2. **Perfect Forward Secrecy** — each directed edge between nodes maintains its own ratcheting matrix. Compromising one edge key reveals nothing about any other edge, past or future.
3. **Group isolation via domain subnets** — each named channel derives its own cryptographic domain. Channels cannot cross-contaminate even within the same process.
4. **Concurrent send without global coordination** — because cryptographic state is pairwise, multiple nodes can send simultaneously without conflicting. There is no global sequence counter and no central relay.

The security of the network is derived from **the irreversible physical cost of computation** — specifically, the CPU time required to calculate digits of Pi — and from the mathematical impossibility of forging a Diffie-Hellman exchange without knowing the correct matrix state. This is the **`[ENDO]`** causal-interior security model; a separate **`[EXO]`** boundary (below) protects the whole experiment from outside entities using standard cryptography.

---

## Two Cryptographic Planes — `[EXO]` Confinement & `[ENDO]` Causal Interior

The OOI network deliberately runs **two cryptographies side by side**. They solve different problems, face different adversaries, and must never be conflated. Every cryptographic surface in the codebase is tagged with one of two markers — `grep` for them:

| Tag | Plane | Adversary | Mechanism | Harden with stronger crypto? |
|---|---|---|---|---|
| `[EXO]` | **God-level external confinement** | An entity **outside** the network | Standard, audited crypto: AEAD, HKDF, TLS, bearer tokens, hash chains | **Yes** — use the strongest primitives available |
| `[ENDO]` | **Within-network causal interior** | A node **inside** the network | Emergent & causal: onto-epistemic projections unforgeable by *history* | **No** — this is the physics under study |

### `[EXO]` — the membrane around the experiment

The god-level boundary protects the *whole experiment* from an external entity gaining privileged access to the digital physics — reading the genesis seed, sniffing channel content, purging state, or tampering with the Fossil Record. It is correct and intended for this layer to be as hard as cryptography allows, because its job is to hold the boundary of the simulation, not to be part of it.

| `[EXO]` surface | Protection | Where |
|---|---|---|
| **Channel content** | `ChannelConfinement` — ChaCha20-Poly1305 AEAD; key via HKDF-SHA256 from the genesis seed; channel-bound AAD; per-message nonce. Replaces the old repeating-key XOR + `ast.literal_eval`. | `crypto_core.py` |
| **Genesis seed** | The root confinement secret. `GET /genesis` requires a bearer token when the boundary is armed. | `mock_server.py`, `exo_boundary.py` |
| **State-purge control** | `POST /admin/reset` requires the same bearer token. | `mock_server.py` |
| **Transport** | `wss://` / `https://` (TLS) when `OOI_TLS_CERT` / `OOI_TLS_KEY` are set; plaintext `ws://localhost` is dev-only. | `gateway.py`, `client/index.html` |
| **Fossil Record** | Tamper-evident hash chain (`exo_seq` / `exo_prev` / `exo_hash`) on every ledger line; `verify_chain()` detects any alteration, reorder, or excision. | `causal_ledger.py` |

The boundary is **armed** by setting `OOI_BOUNDARY_TOKEN`; every in-network component (Gateway, Swarm) then presents it automatically. Unset = disarmed for zero-config local development, and the SoA logs the posture at boot.

```bash
# Arm the boundary (one shared secret across SoA ⇄ Gateway ⇄ Swarm)
export OOI_BOUNDARY_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
# Pasting a PRE-COMPUTED token by hand? Use SINGLE quotes — a '!' inside a
# double-quoted string triggers Bash history expansion ("event not found") and
# halts the line:   export OOI_BOUNDARY_TOKEN='paste_token_with_specials_!'

# Enable wss:// / https:// transport (gateway serves wss when both are set)
export OOI_TLS_CERT=/path/to/cert.pem
export OOI_TLS_KEY=/path/to/key.pem

# Verify the Fossil Record hash chain (run from ooi_network/)
python -m daemon.causal_ledger verify logs/soa_causal_ledger_YYYYMMDD_HHMMSS.jsonl
```

> Windows PowerShell: `$env:OOI_BOUNDARY_TOKEN = python -c "import secrets;print(secrets.token_urlsafe(32))"`. When unset, the local demo runs exactly as before — the boundary is simply disarmed.

### `[ENDO]` — causal truth between nodes

The within-network interior is the **digital physics itself**: the bilateral edge ratchet, the VDF topological drag, the holographic envelope, and the DM tunnel derived from shared causal history. Its security model is **emergent, not computational**: a node cannot present edge state it did not earn by actually traversing the topological friction — the matrix-sync check (`derive_target()` must match) is the gate, and a forged history simply fails to ratchet into agreement. There is no secret a "god-level" operator holds that would let them forge a causal position from *inside* the network.

For this reason the `[ENDO]` plane is **intentionally not hardened with standard cryptography**. The XOR on the edge layer is a *causal commitment* — it binds a packet to the ratcheted harmonic key of one directed edge — **not** a content lock against outsiders (that is the `[EXO]` AEAD's job). The DH framing, the 4×21 ratchet, and the holographic exhaust are the objects of study; replacing them with a MAC would erase the very phenomenon the engine is built to evolve.

**The rule:** if a surface keeps an *outsider* out, it is `[EXO]` and should be as hard as cryptography allows. If it proves *where a node has been* in the causal graph, it is `[ENDO]` and stays pure.

---

## Performance — VDF Offload (`[ENDO-perf]`)

The drag engines are deliberately CPU-bound (costly signalling is the point). To stop one node's heavy ratchet from freezing the whole gossip mesh, the drag computation is awaited **off the asyncio event loop** via a worker pool. This relocates *where* the physics runs — the result is byte-identical, so the `[ENDO]` causal ratchet is unchanged (this is scheduling, not crypto). Per-edge ratchet ordering is preserved because the send-lock / single-listener spans the await.

| Env var | Default | Effect |
|---|---|---|
| `OOI_VDF_MODE` | `thread` | `thread` — frees the loop each interpreter switch interval; the gmpy2 prime path runs truly in parallel. `process` — genuine multi-core for heavy swarms (per-call pickling + Windows spawn cost). `inline` — no offload. |
| `OOI_VDF_WORKERS` | thread `min(8, cpu*2)`, process `min(4, cpu)` | worker count; `0` forces inline. |

A broken process pool degrades to inline automatically, so the mesh never stops on a pool failure.

---

## Holographic Ingress Surface — QR diode (`[EXO]`)

The public, **outbound-only** optical edge-surface: the physical manifestation of the `[EXO]`/`[ENDO]` boundary. It reads the live substrate and broadcasts its confinement state as a dynamic QR matrix, **without any inbound pathway** into the `[ENDO]` core — a communication diode that conducts outward only. It renders in a dedicated cell of the dashboard (`dashboard.py`), refreshed by the existing `dcc.Interval`.

**Resolution ladder** — the count of phase-synchronised VDF strata (a stratum is *converged* when its active nodes' avg `topological_drag ≈ 0`):

| Resolution | Condition |
|---|---|
| `inert` | ≤ 1 stratum converged |
| `dyadic` | exactly 2 converged |
| `triadic` | exactly 3 converged |
| `quadratic` | all 4 converged → **5th Wall**, internal consensus `0` |
| `quintic` | quadratic sustained ≥ `QUINTIC_WINDOW` → **6th Wall** projects super-positional `1` |

**Payload** (self-contained State-Space Domain Column, encoded in the QR — not a URL):
```json
{"epoch_timestamp": 1781293853, "domain_column": "0x4F7A83E29B32",
 "resolution_space": "quadratic", "vdf_vector": [100, 200, 300, 400]}
```
The `domain_column` hash re-derives on every tick / drag shift / epoch, so the matrix changes with the substrate. The `assets/OOIOX.png` logo is embedded at the QR's center (error-correction **H**).

**Metabolic lifecycle** — an open domain column imposes an internal cost, so it decays:
- **Expiration** — the active chronovertical tick sequence concluded (no new activity within `TTL`) → matrix dropped (stale).
- **Pruning** — systemic drag ≥ `PRUNE_DRAG` or a recent `HORIZON_RUPTURE` → emergency cull (circuit cut), insulating internal consensus.
- (Both render a shrouded, non-scannable placeholder; the live state renders the real QR.)

**Ontological anchor (Postgres)** — `ingress_store.py` records the substrate's *physics history only* (`ledger_epochs`, `domain_columns`, `topological_drag`, `graft_prune_events`) — never users/sessions/identities. Connected via `DATABASE_URL`; **gracefully optional** (disabled, no-op, when unset). All thresholds are tunable constants in `daemon/ingress.py`.

```bash
pip install -e .[ingress,fast]       # qrcode[pil] + psycopg + gunicorn (+ gmpy2)
export DATABASE_URL='postgresql://…' # optional anchor — SINGLE-quote (passwords may contain !)
python dashboard.py                  # dev server; production: gunicorn -w 1 dashboard:server
```

---

## Experimental Platform (CR LDD-Alpha7-001)

Alpha v7 turns the closed-loop simulation into an **extensible platform** that
hosts isolated, structured experiments (the "First Follower" direction). The
physics core is untouched; experiments ride on top of the existing channel
isolation.

### The plugin contract — `ExperimentBase`

An experiment is a drop-in module under `experiments/` that subclasses
`ExperimentBase` (`daemon/experiment_base.py`). The base class is **stdlib-only**
(like `daemon/engines.py`) so plugins and the dashboard never pull in
`cryptography`/`gmpy2`. It declares:

| Member | Purpose |
|---|---|
| `slug`, `title`, `description`, `version`, `physics_engine`, `total_slots` | metadata |
| `record_schema()` | the submitted-record fields (`FieldSpec` list) |
| `record_key(record)` | the slot identity used for uniqueness |
| `validate(record, existing_keys)` | per-record rules (override to add domain checks) |
| `is_cycle_complete(count)` | cycle semantics (fixed-size → completes at `total_slots`) |
| `on_genesis` / `on_record` / `on_cycle_complete` | lifecycle hooks |
| `capture_route(experiment_id)` | the public path a scanned QR routes to |

Discovery is automatic (`experiments/__init__.py`). As of **CR LDD-Alpha8-005**
each experiment lives in its own **`oxexp-<slug>/`** folder (`experiment.py` +
`README.md`), path-loaded so the `oxexp-` hyphen is fine and an external
contributor can keep an experiment in its own git repo and drop the folder in;
loose single-`.py` modules still work too. `oxexp-stub/` is the documented
copy-me template (slug `stub`). Shipped experiments: `stub` (reference template),
`reconstructed_time` (Experiment 01 — 1440 minute slots; **CR LDD-Alpha7-002**),
`encrypted_chat` (Experiment 02 — transient chat; **CR LDD-Alpha7-003**), and
`ontological_echoes` (Experiment 03 — augmentation; **CR LDD-Alpha7-005**). A
plugin can override `capture_route()` to route its QR anywhere — `encrypted_chat`
→ `/chat`, the capture experiments → `/capture`.

> **Why experiments resolve the way they do (read first if you're building one):**
> [`docs/axiom-of-ontological-coherence.md`](docs/axiom-of-ontological-coherence.md)
> — the digital-physics primer (the "42" Resolution): the boundaries + grids by which
> a bit becomes a verified *when*, grounded in the 4×21 / HolographicEnvelope /
> `N=(N−1)+1` constants, and what that means for what you can build.
>
> **Roadmap (overview):** the consolidated, tiered Alpha → Beta gap assessment —
> *required* / *highly desirable* / *nice to have*, with a per-item status — is in
> [`docs/roadmap-alpha-to-beta.md`](docs/roadmap-alpha-to-beta.md); the design notes
> below are its sources.
>
> **Roadmap:** the superadmin/experimenter access-control hierarchy (prime-seed
> first scanner → experimenter grants) is designed in
> [`docs/access-hierarchy-design.md`](docs/access-hierarchy-design.md) — essential
> for the open-source community release; the `[ENDO]` core + SoA stay Link Digital's.
>
> **Roadmap (experiment settings & grants):** the server capability for a
> server-owner to enable experiments and bound what an Experimenter may configure
> (with the six encrypted-chat settings as the worked example) is specified in
> [`docs/experiment-settings-and-grants-design.md`](docs/experiment-settings-and-grants-design.md)
> — a normative design specification, ready to implement.
>
> **Roadmap (federation):** clustering independent OX nodes into one decentralized
> network — the SX/OX/CX topology, inter-OX `[ENDO]` transport, and the path to a
> public beta — is designed in
> [`docs/federation-clustering-design.md`](docs/federation-clustering-design.md).

**Cross-experiment augmentations (CR LDD-Alpha7-005).** A plugin may declare
`kind="augmentation"` + `augments=(host_slug,…)` — a capability that acts *inside*
another experiment's channel rather than running standalone. `ontological_echoes`
(Experiment 03) augments `encrypted_chat`: a participant's emoji projects intent
into the channel as a short-lived **echo swarm** whose identities derive from the
author. How large a swarm a node may summon is the **endo-dynamic** — a metabolic
"voice" (`daemon/swarm_inject.metabolic_voice`) read from the author's verified
causal history; effectual voice rises with earned network centrality
(proximity-to-origin · seniority · informational volume), peripheral newcomers get
none. Invoked via `POST /experiments/{host_id}/echo` (dashboard `/echo` proxy);
the injected swarm is the **exo-dynamic**. The 1527-line `swarm_simulator.py` test
harness is untouched — `daemon/swarm_inject.py` distils its agent core into the
productised capability.

### Experimenter genesis & concurrent isolation

Experimenter registration is an authenticated **`[EXO]` control-plane** operation
on the SoA — *not* an optical input to the diode:

```bash
# Disarmed dev boundary (no token); add `-H "Authorization: Bearer $OOI_BOUNDARY_TOKEN"` when armed
# Alpha 9: experiments are deny-by-default — the server-owner enables a slug first.
curl -X POST http://localhost:8000/admin/experiments/reconstructed_time/enable
curl -X POST http://localhost:8000/admin/experiment/genesis \
     -H 'Content-Type: application/json' -d '{"slug":"reconstructed_time"}'
curl http://localhost:8000/experiments            # live Observatory feed
```

`daemon/experiment_registry.py` maps each genesis to its **own dedicated
`GroupCrypto` channel + `[EXO]` `ChannelConfinement`**, both derived from a unique
per-experiment seed (`{root_seed}::experiment::{experiment_id}`) and channel name
(`EXP::{slug}::{experiment_id}`). Two experiments — even of the same type on the
same engine — therefore get incompatible Domain Walls and confinement keys, so
they run concurrently with **zero cross-contamination** (CR §2.3; proved in
`tests/test_experiments.py`).

### Exo-Dynamic Inversion & the Observatory

The diode stays physically **outbound-only**. "Inversion" is a presentation
change driven by the active-experiment registry the dashboard tails from the
ledger (`EXPERIMENT_GENESIS` / `_CYCLE_COMPLETE` / `_RETIRED`):

| Surface mode | When | Renders |
|---|---|---|
| `intake` | no experiments + substrate `inert` | the **Intake Gateway** — an inviting aperture awaiting Experimenter genesis |
| `experiment` | ≥1 active experiment | a context-aware **routing QR** for `…/capture?experiment_id=…` (base via `OOI_PUBLIC_BASE_URL`, default `https://dev.opendata.ai`) |
| substrate `live`/`expired`/`pruned` | no experiments | the Alpha v6 domain-column QR / shroud (unchanged) |

The dashboard adds an **Observatory Index** panel (active experiments + capture
URLs) and serves the participant capture flow (CR LDD-Alpha7-002, below).

---

## Reconstructed Time — Capture, Records & Observatory Grid (CR LDD-Alpha7-002)

Phase 3 makes `reconstructed_time` a live experiment: participants collectively
reconstruct a single day by claiming one of the **1440 minutes** and binding a
captured photo to it.

### Trust planes — capture is public, not `[EXO]`
A participant uploading a photo is a **lower trust class** than Experimenter
control, so capture is a **public** plane, never the `[EXO]` god boundary and
never carrying `OOI_BOUNDARY_TOKEN`. Topology: the SoA stays localhost-only; the
**dashboard is the public boundary** and proxies to it.

```
phone ──HTTPS──▶ dashboard (:8050, public)            ──localhost──▶ SoA (:8000)
  /capture (app) · /status · /submit · /grid · /api/cycle/{id}/minutes · /captures/…
```

### Flow
1. The context-aware QR routes the phone to `…/capture?experiment_id=…`; the
   dashboard serves the capture app (`client/capture/`).
2. `GET /status` hands out the **next free minute** (server-assigned;
   `experiment_registry.Experiment.next_free_minute()`).
3. The browser camera (`camera.js`) captures a JPEG; `POST /submit` (multipart)
   → the dashboard hashes it, records `{minute_index, image_hash, image_url}` to
   the SoA, and **writes the file only on `201`** (no orphans). A taken slot
   returns `409` (the "already observed" screen) — the atomic minute lock.
4. Each accept emits `EXPERIMENT_RECORD`; the 1440th completes the cycle
   (`EXPERIMENT_CYCLE_COMPLETE`) and triggers the dataset export.
5. `GET /grid?experiment_id=…` is a read-only Observatory grid of the day.
   (Image removal is an `[EXO]` moderation endpoint, never exposed publicly.)

### Storage & export
- Images live on the **filesystem** (`daemon/capture_store.py`,
  `OOI_CAPTURE_DIR`, default `ooi_network/captures/`) — deliberately **not** the
  physics-only ingress anchor (which holds no user data). Served at
  `/captures/{experiment_id}/{minute:04d}.jpg`.
- On cycle completion `daemon/ckan_publish.py` assembles `dataset.json` and, when
  `OOI_CKAN_URL` + `OOI_CKAN_API_KEY` are set, publishes to CKAN; otherwise it is
  a graceful **stub** (manifest written, push skipped).

> nginx (`deploy/`): the capture flow needs `img-src … blob:` (preview),
> `Permissions-Policy: camera=(self)`, and `client_max_body_size 8m` (uploads).

---

## Release History

> The detailed per-CR table below runs through **Alpha v8**. **Alpha v9–v12** are summarized in the release
> header at the top of this file (granular upgrade notes live in [`deploy/`](deploy/) — the `UPGRADE-*` /
> `INSTALL-*` docs), and **Alpha v13 (in progress)** is in
> [`docs/cx-experiment-design.md`](docs/cx-experiment-design.md) +
> [`docs/grants-verification-raci-design.md`](docs/grants-verification-raci-design.md).

| Version | Key Milestone |
|---|---|
| Alpha v1 | Single-process mock: SoA relay + manual per-node daemon + port-selection UI |
| Alpha v2 | Gateway: one process, any number of browser tabs auto-spawned as nodes. SoA fossil record enables late joining. |
| **Alpha v3** | **Epic 1: SoA relay removed. Bilateral directed edges replace global group matrix. Gossip protocol. No global send-lock.** |
| **Alpha v3 CR LDD-Alpha3-003** | **Ontological Routing replaces random peer discovery. GroupBus gate system enforces Triadic Closure via E = 1 − O − C bifurcation. Effectual Address (E) encodes each node's generation depth.** |
| **Alpha v3 CR LDD-Alpha3-004** | **Chronovertical Phase-Lock ratchet replaces the flat sequential scan. NodeMatrix.ratchet() now compresses a volatile 6×6 sub-spacetime buffer into the 4×21 cage via orthogonal cross-reads rotated by the VDF pi_digit. PFS is now guaranteed by mathematical data destruction.** |
| **Alpha v3 CR LDD-Alpha3-005** | **Dual-axis node identity. GroupBus assigns sequential Ontological Arrival Index N = (N-1) + 1 (Time axis). E = 1 − O − C remains the Effectual Address (Space axis). N and E are orthogonal: N records when a node arrived; E governs where it sits in the bifurcation tree. The "+1" Epistemic Anchor is the literal integer 1 in E = 1 − O − C — embedded in the cryptographic derivation, not a physical edge. Binary tree topology and Chronovertical ratchet from -003/-004 confirmed correct and retained.** |
| **Alpha v3 CR LDD-Alpha3-006** | **Selectable Onto-Epistemic Physics Engines. Channel creators now select the Physics Engine that governs Topological Drag derivation: `pi_spigot` (default BBP VDF), `game_of_life` (Conway 8×8 automata, 50 generations), `chaos_map` (Logistic Map, 10 000 iterations), `prime_sieve` (100th prime after matrix_hash, mod 16). `pi_digit` renamed to `drag_coefficient` throughout. The engine is cryptographically bound to the channel domain via seed derivation — channels with the same name but different engines are fully isolated.** |
| **Alpha v3 CR LDD-Alpha3-007** | **Emergent Ontological Identity & Causal Telemetry. Live telemetry (drag_coefficient, matrix hash, N/E/Depth coordinates) pushed to the UI after every packet via `telemetry_tick` events. DM tunnels introduced: private bilateral channels derived from the intersection of two nodes' synchronised edge matrices across ≥2 shared groups — proof of joint topological history required, no central key server. Causal beacon: nodes periodically push their full ontological footprint (engines, N/E coordinates, matrix digests) to the SoA for network-wide visibility.** |
| **Alpha v3 CR LDD-Alpha3-008** | **Causal Telemetry UI & Ontological Identity Visualisation (Epic 1 Finalisation). Gateway emits `telemetry_update` snapshots on every state change (join, leave, matrix ratchet) carrying all five physics fields. Frontend overhauled: right-hand Causal Telemetry Panel (N/E coordinates, Synthetic Agreement badge, Confinement Cage with ratchet pulse animation); 400 ms Message Ratchet Sequence (Topological Drag flash → Cage lock animation → plaintext reveal); Ontological Signatures replace display names in the chat stream (`Node N:X`); Phase-Lock modal for triangulated DM establishment by clicking any peer signature.** |
| **Alpha v3 CR LDD-Alpha3-009** | **Dashboard & Telemetry Enabler. Append-only, asynchronous JSON Lines causal ledger implemented in `daemon/causal_ledger.py`. SoA lifespan creates `logs/soa_causal_ledger_YYYYMMDD_HHMMSS.jsonl` on boot. Writes offloaded to a `ThreadPoolExecutor` via `run_in_executor` — the asyncio event loop and VDF physics engines are never blocked. Four event schemas recorded: `NODE_GRAFT` (join with N/E/slot/parent), `CHRONOVERTICAL_TICK` (per-packet matrix ratchet with before/after hashes), `PHASE_LOCK_ESTABLISHED` (DM tunnel triangulation), `NODE_PRUNE` (disconnect per group). File is parseable line-by-line with `tail -f … | jq .`** |
| **Alpha v4** | **Real-Time Causal Ledger Telemetry Dashboard (`dashboard.py`). Python/Dash client that tails the active `soa_causal_ledger_*` log file and renders a live holographic UI without any manual refresh. Component A — Macro-Lattice: Plotly network graph where nodes are clustered by group, coloured by group identity, and visually weighted by `topological_drag` (size + opacity scale 0=ghostly/frictionless → F=solid/max gravity). `NODE_GRAFT` instantiates markers; `CHRONOVERTICAL_TICK` updates drag weight in place; `PHASE_LOCK_ESTABLISHED` draws a persisting golden edge between phase-locked nodes; `NODE_PRUNE` removes nodes and their edges. Zoom and pan are preserved across live updates via `uirevision`. Component B — Entropy & Population Metrics: dual-axis Plotly time-series tracking active node population (left, cyan) and rolling average systemic drag (right, orange, 0–F hex scale). File-position cursor ensures only new bytes are read on each 2-second poll tick; the entire Fossil Record is replayed on first launch to reconstruct full initial state. Hover tooltip surfaces physics engine, drag value, matrix hash, and N/E/Slot coordinates per node. Status bar shows active log filename, total events processed, live node count, and phase-lock count.** |
| **Alpha v5 — CR LDD-Alpha5-001** | **3D Stratified Cellular Automata — dashboard upgrade. The 2D flat-plane Macro-Lattice is upgraded to a full Plotly `Scatter3d` / `Mesh3d` visualization that treats the four VDF Physics Engines as distinct thermodynamic strata stacked on the Z-axis. Z=100 `pi_spigot`, Z=200 `game_of_life`, Z=300 `chaos_map`, Z=400 `prime_sieve`. Each stratum is rendered as a semi-transparent `Mesh3d` substrate slab with a colour-coded grid overlay and an edge label. Nodes are placed on their engine's Z-plane using N/E onto-epistemic coordinates for XY; group clusters spread horizontally within each plane. Drag-weighted marker size retained (5–23 px; drag=0=ghostly, drag=F=massive). Agency Threads: when the same `node_signature` is grafted into groups running different VDFs (multi-strata agent), a dashed lavender `Scatter3d` line threads through all its Z-plane intersections, visualising intent piercing different thermodynamic environments. Phase-Lock Pillars: `PHASE_LOCK_ESTABLISHED` events render as thick golden `Scatter3d` lines with a wide ambient glow trace beneath, making cooperative trust anchors structurally prominent across strata. 3D camera orbit/zoom preserved across 2-second live updates via `uirevision`. Cross-strata agent count displayed in title bar.** |
| **Alpha v5 — CR LDD-Alpha5-002** | **Synthetic Swarm Simulator (`swarm_simulator.py`). Headless asyncio test harness that connects concurrent synthetic node sessions to the Gateway, each governed by a Decision Temperature T ∈ [0,1]. Cold agents (T→0): join existing `pi_spigot` / `game_of_life` channels, send stable single-message bursts every 5–10 seconds to keep topological drag low, and periodically call `get_dm_peers` → `init_dm` to establish DM phase-lock pillars. Warm agents (T→1): spawn unique new channels on `chaos_map` / `prime_sieve` strata, spam 8-message rapid bursts every 0.4–1.5 seconds to drive topological drag to maximum (0xF), and randomly self-terminate (12% chance per burst cycle, triggering `NODE_PRUNE`). Four built-in playbooks: `cooling_universe` (Big Bang → Mass Introduction → Metabolic Digestion), `big_bang` (pure entropy flood), `cold_front` (crystallisation wave), `pulse` (four alternating warm/cold cycles). Fully scriptable via `--warm N --cold N --hold SECS` quick mode or a JSON config file. Preflight checks confirm SoA and Gateway are reachable before any agents spawn. Per-phase live stats reported every 10 seconds.** |
| **Alpha v5 — CR LDD-Alpha5-003** | **Indifference Drive Algorithm — Autonomous Friction Minimisation.  Upgrades the Swarm Simulator with a self-regulating behavioral engine that models Linear Indifference as an emergent property. `LedgerMonitor`: shared background asyncio task that tails the active causal ledger JSONL, parsing `CHRONOVERTICAL_TICK` events and maintaining a rolling `(timestamp, drag_int)` sample window per node UID. Each `AgentSession` registers its UIDs (`{group}:N:{n}`) after joining groups and queries the monitor every burst cycle. If `topological_drag` exceeds `0x8` sustained for ≥5 seconds, the agent enters "High Heat" state and fires its assigned strategy. `CLOCK_ESCALATION`: closes WebSocket (emitting `NODE_PRUNE`), then reconnects and re-grafts onto the next higher-Z VDF engine stratum (`pi_spigot → game_of_life → chaos_map → prime_sieve → pi_spigot`), escaping local friction by migrating to a faster clock. `SPATIAL_SHUFFLE`: closes WebSocket (emitting `NODE_PRUNE`), blacklists current high-drag channels, then reconnects and re-grafts onto alternative channels within the same engine stratum. Two new profiles (`COLD_ESCALATION`, `COLD_SHUFFLE`) and two new playbooks (`indifference_test`, `crystallization`). `--strategy` CLI flag applies Indifference Drive to cold agents in quick mode. Maximum 6 migrations per agent prevents infinite escalation. Dashboard upgraded: per-node RGBA opacity encoding (opacity scales with drag: 0.45→0.95); orange `⚡ High Heat` halo ring overlaid on all nodes with drag > `0x8`; high-heat count added to the 3D figure title bar.** |
| **Alpha v5 — CR LDD-Alpha5-004** | **Stochastic Evolution Chamber & Automated Epoch Supervisor — Replaces all hardcoded deterministic playbooks with an open-ended, non-deterministic evolution engine that runs continuously without developer intervention. `StochasticMutationEngine`: dispatches GRAFT / PRUNE / CHANNEL mutations uniformly at random; GRAFT suppressed when live agents ≥ `max_live_agents`; GRAFT assigns a random T ∈ [0.05, 0.95] via `_build_dynamic_profile()`, which linearly interpolates all behavioural parameters between cold (T=0) and warm (T=1) extremes. `Dynamic Temperature Volatility`: agents with T ∈ (0,1) drift their Decision Temperature by ±Gauss(0, 0.04) each burst cycle, clamped to [0,1], forcing fluid transitions between exploitative and exploratory behaviour without requiring external configuration. `EpochSupervisor`: each epoch is assigned a random lifespan drawn from [min_duration, max_duration] (default 3 min – 2 hrs). Two deadlock conditions terminate an epoch early: `ABSOLUTE_ZERO` (population plateau at ≥2 nodes + avg drag ≤ 0x1 sustained for 60 s — network has entered a Still Life); `HEAT_DEATH` (population → 0 + avg drag ≥ 0xE.5 — universe collapsed into un-metabolised Algorithmic Exhaust). `reset_epoch()` four-step atomic purge: (1) cancel all agent sessions; (2) bilateral state purge confirmed by WS disconnects; (3) `POST /admin/reset` on SoA rotates the ledger JSONL file and clears node/group/signature registries; (4) `LedgerMonitor.reset()` + restart. `run_evolution_chamber()` coroutine: infinite epoch loop; executes mutation ticks every `mutation_interval` seconds, checks deadlock after each tick, calls `reset_epoch()` on termination. Dashboard CR-004 upgrade: on detecting a new ledger file (epoch boundary), `update_state()` clears all topology state (`nodes`, `edges`, `history`) so stale prior-epoch markers do not persist; `uirevision` is intentionally unchanged so the user's 3D camera orientation survives the reset. New SoA endpoint: `POST /admin/reset`. New CLI flags: `--evolve`, `--min-epoch`, `--max-epoch`, `--mutation-interval`, `--max-agents`. New stats tracked: `epochs_completed`, `mutations_total`, `deadlock_absolute_zero`, `deadlock_heat_death`.** |
| **Alpha v6 — CR LDD-Alpha6-001** | **Nested Spacetime Wavefronts, Spanning Tree Polarization, and Holographic Boundary Limits — Replaces the flat 4×21 (84-cell) `NodeMatrix` with a unified nested three-tier architecture: `NestedNodeMatrix` comprising a 5×5 Invariant Core (25 cells), a 6×6 Pro-Causal Superposition Channel (36 cells), and an 8×8 Harmonic Membrane (64 cells) — 125 total cells. The ratchet now executes four phases: Phase A (volatile 6×6 sub-spacetime buffer, unchanged), Phase B (Zero Five Pivot, unchanged), Phase C (Chronovertical Tick on the 6×6 channel instead of the 4×21 cage), Phase D (blueshift-modulated stride-7 projection from the 6×6 channel onto the 8×8 membrane — new). `Spanning Tree Polarization`: at phase-lock establishment, the DM tunnel's **own two directed edges** have their Protected Core force-aligned via `orient_toward()` toward a target derived from the shared `dm_seed` (the envelope's 5×5 Invariant Anchor is then synced via `anchor_to_core()`), wiring the DM tunnel geometry into the nested state. Both endpoints construct the tunnel through the shared `_build_dm_state()` path — eager (`_init_dm`) and lazy (`_dm_listener`) — deriving the identical target from `dm_seed` and orienting at genesis before any ratchet, so the two copies of each directed edge stay in lockstep. Shared group/anchor edges are deliberately left untouched: orienting them one-sidedly would desync them from every other peer. `Holographic Density Coefficient H_d`: computed as `(membrane_sum × 36) / (channel_sum × 64) × blueshift_amplifier`; at genesis H_d ≈ 0.25 (membrane sparse, channel dense). `Clock Delta Δ`: derived from the Z-strata spread of the two DM anchor groups — canonical alphabetical ordering ensures both ends compute the same Δ. Negative Δ (lower-Z anchoring higher-Z group) → blueshift → `_hd_accumulator` rises → H_d amplified up to 3×. `Event Horizon Rupture`: when H_d ≥ 1.5 (`H_D_SATURATION`) on a DM edge, `_handle_horizon_rupture()` executes a three-step atomic rupture: (1) emit `HORIZON_RUPTURE` to the causal ledger with `hd_coefficient` and `sheared_membrane_hash` (SHA-256 of the 8×8 membrane at rupture — the "algorithmic exhaust" witness); (2) send `horizon_rupture` WS event to the local UI; (3) remove the DM tunnel from `_dms`. Dashboard CR-006 upgrade: `HORIZON_RUPTURE` events parsed and stored; phase-lock pillars bucketed by avg endpoint H_d into nominal (golden), elevated (orange, ≥0.5), and critical (red, ≥1.0) colour tiers; rupture flash markers (large red hollow ring) rendered for events within the last 30 seconds; H_d displayed in node hover tooltip; rupture count shown in title bar and status bar. New ledger fields on `CHRONOVERTICAL_TICK`: `hd_coefficient`, `clock_delta`. New telemetry_tick fields: `hd`, `delta`. New ledger event type: `HORIZON_RUPTURE`. New constants: `Z_STRATUM`, `H_D_SATURATION`. `EdgeCrypto` gains `last_delta` and `holographic_density` attributes updated on every ratchet call.** |
| **Alpha v7 — CR LDD-Alpha7-001** | **Exo-Dynamic Inversion & Modular Experimental Platform — Evolves the closed-loop simulation into an extensible platform that hosts isolated, structured experiments. `ExperimentBase` (`daemon/experiment_base.py`, stdlib-only): the drop-in plugin contract — metadata, `record_schema()`, `validate()`, `total_slots`/`is_cycle_complete()`, and `on_genesis`/`on_record`/`on_cycle_complete` lifecycle hooks. Plugins live in a new top-level `experiments/` package with filesystem auto-discovery (`experiments.PLUGINS`); ships `echo_chamber` (reference/dummy) and `reconstructed_time` (Experiment 01 skeleton: 1440 unique minute slots, `minute_index`/`image_hash` schema, cycle completion — camera capture & CKAN publish are explicit Phase-3 stubs). `daemon/experiment_registry.py`: the runtime that maps each genesis to its own dedicated `GroupCrypto` channel + `[EXO]` `ChannelConfinement`, both derived from a unique per-experiment seed (`{root_seed}::experiment::{experiment_id}`) and channel name (`EXP::{slug}::{experiment_id}`) — so concurrent experiments are cryptographically isolated (distinct Domain Walls; a token minted in one cannot be read in another). New `[EXO]` SoA endpoints (`soa/mock_server.py`): `POST /admin/experiment/genesis` (bearer-token authenticated like `/admin/reset`), `GET /experiments`, `GET /experiments/available`, `POST /admin/experiment/{id}/retire`; `POST /admin/reset` also clears the experiment registry. New causal-ledger events: `EXPERIMENT_GENESIS`, `EXPERIMENT_CYCLE_COMPLETE`, `EXPERIMENT_RETIRED` (the dashboard tails these, staying a pure ledger reader). Exo-Dynamic Inversion in the diode (`daemon/ingress.py`): `compute(state, experiments=None, …)` is back-compatible; a dormant `inert` surface re-presents as an "Intake Gateway" invitation (`mode="intake"`), and an active experiment brings the diode back to life projecting a context-aware routing QR (`…/capture?experiment_id=…`, base via `OOI_PUBLIC_BASE_URL`) instead of the raw domain column. Dashboard (`dashboard.py`): an Observatory Index panel lists active experiments, and a `/capture` Flask landing route resolves scanned QRs (Phase-3 camera flow stubbed). The optical surface stays physically outbound-only — inbound *authority* is exercised through the `[EXO]` control plane, never the diode.** |
| **Alpha v7 — CR LDD-Alpha7-002** | **Reconstructed Time (capture, records & Observatory grid) — Activates `reconstructed_time` as a live experiment: participants collectively reconstruct one day across 1440 minute slots. Trust-plane correction: participant capture is a **public** plane (not `[EXO]`, no boundary token); the SoA stays localhost-only and the **dashboard is the public boundary** that proxies to it. New public SoA endpoints (`soa/mock_server.py`): `GET /experiments/{id}/status` (server-assigned next free minute), `POST /experiments/{id}/record` (`201`/`409` atomic minute lock/`400`/`404`; emits `EXPERIMENT_RECORD`, and on the completing record `EXPERIMENT_CYCLE_COMPLETE` + CKAN export), `GET /experiments/{id}/minutes` (grid feed); plus `[EXO]` moderation `POST /admin/experiment/{id}/minute/{minute}/remove` (`EXPERIMENT_RECORD_REMOVED`). `daemon/capture_store.py`: filesystem image store (`OOI_CAPTURE_DIR`) — deliberately **not** the physics-only ingress anchor; served at `/captures/{exp}/{minute:04d}.jpg`. `daemon/ckan_publish.py`: assembles `dataset.json` on cycle completion and publishes to CKAN only when `OOI_CKAN_URL`+`OOI_CKAN_API_KEY` are set (graceful stub otherwise). `experiment_registry` gains `next_free_minute()`, `minutes_view()`, `remove()`; `ExperimentBase.next_free_key()` is the default slot allocator. Frontend transplanted into `client/capture/` (the supplied `capture.html`/`camera.js`/`app.js`/`grid.js`/`capture.css`, retargeted from integer `cycle_id` to the platform's string `experiment_id`; authored `grid.html`+`grid.css` for the read-only public grid). Dashboard (`dashboard.py`) serves `/capture`, `/grid`, `/capture-assets/*`, `/captures/*` and proxies `/status`, `/submit` (writes the file only on `201` — no orphans), `/api/cycle/{id}/minutes`; Observatory progress advances on `EXPERIMENT_RECORD`. nginx (`deploy/`): `img-src … blob:`, `Permissions-Policy: camera=(self)`, `client_max_body_size 8m`. `PROTOCOL_VERSION` unchanged (WS wire untouched).** |
| **Alpha v7 — CR LDD-Alpha7-003** | **Ephemeral Encrypted Chat (Experiment 02 — OaOooa scaffold) — Registers the existing `[ENDO]` encrypted group-chat mesh as a drop-in experiment *type*, with no new transport or wire format. New `experiments/encrypted_chat.py` (open-ended; overrides `capture_route()` → `/chat?experiment_id=…`). An Experimenter genesises a transient, physics-bound chat via the existing `[EXO]` `POST /admin/experiment/genesis`; the Observatory + context-aware QR route participants to a scope-locked client. Genesis now also registers the experiment's `EXP::encrypted_chat::{id}` channel as a SoA **group** (so the gateway's existing `join_group` + engine-policy lookup resolve it unchanged); retire deregisters it (live sockets orphan). New public `GET /experiments/{id}` (manifest; declared after `/available`). New scope-locked client `client/chat/chat.html` — a single-tunnel derivative of `index.html` (the full multi-channel client is retained): no channel discovery/create/DM, reads `experiment_id` from the URL, resolves the channel via the dashboard's new `GET /experiment-info` proxy, joins only that channel, and **retains the Causal Telemetry Panel** (N/E, Topological Drag, Confinement Cage, H_d/Δ) so participants watch the metabolic cost of presence. On exit it seals the final matrix hash to `localStorage` (`ooi_passport_{id}` — a lightweight proof-of-attendance). Dashboard serves `/chat` + the `/experiment-info` proxy (still crypto-free). nginx exposes the gateway WebSocket at `/ws` (`wss://<host>/ws` → `127.0.0.1:8765`) so chat runs end-to-end on `dev.opendata.ai`; the `[EXO]` genesis gate still controls who can open a chat. `PROTOCOL_VERSION` unchanged.** |
| **Alpha v7 — CR LDD-Alpha7-004** | **Capture UX fix + OaOooa standard protocol pages — Two participant-facing fixes for Experiment 01 plus a new platform surface. (1) Camera: the live preview is constrained to a **square** frame (`aspect-ratio:1/1`, capped at `64vh`, `object-fit:cover`) so the Capture button always sits in the negative space below it (no longer below the fold); `camera.js` centre-crops the captured JPEG to match (WYSIWYG). (2) **OaOooa standard protocol page** — new `client/o/oaooa.html` served at `GET /o`: the platform's canonical terminal/fallback screen, selected by `?state=` ∈ `complete | duplicate | closed | dilated | terminated | deprecated | notfound`, pulling session detail from `/experiment-info` and (on `complete`) showing the sealed image. Wired across the platform: Reconstructed Time auto-redirects after a capture (`201` → `complete`, `409` → `duplicate`), the chat client routes a closed/unknown tunnel to `closed`/`notfound`, and the no-`experiment_id` dead-ends on `/capture` & `/chat` `302 → /o?state=notfound`. New `tests/test_oaooa.py` (Flask test-client routing). `PROTOCOL_VERSION` unchanged.** |
| **Alpha v7 — CR LDD-Alpha7-005** | **Ontological Echoes (Experiment 03 — agentic swarm injection) — The first **cross-experiment** capability. NEW cross-reference primitive: `ExperimentBase` gains `kind` (`standalone`\|`augmentation`) + `augments` (host slugs), surfaced in `manifest()`; an augmentation is never genesis'd standalone (`POST /admin/experiment/genesis` of one → `400`) — it acts inside a host. NEW `experiments/ontological_echoes.py` (`kind=augmentation`, `augments=encrypted_chat`, emoji→theme palette). A chat participant's emoji becomes an *Agentic Initiation*: a short-lived **echo swarm** joins the host channel and injects themed pleasantries whose display names + content derive deterministically from the author's node signature (geometric extensions, not random bots). **EXO/ENDO split:** the swarm is the injected exo-energy; a pure **endo** `metabolic_voice()` (`daemon/swarm_inject.py`) reads the author's verified causal signature and gates the amplification — `voice = ECHO_BASE · volume^0.75 · proximity(depth) · seniority(N)`, floored (sub-unit ⇒ 0 = the gate), clamped to `ECHO_MAX`. Effectual voice **rises with earned centrality** (proximity to the genesis origin · arrival seniority · channels spanned); peripheral newcomers get none — node centrality becomes the effectual capability of nodes. `daemon/swarm_inject.py` distils `swarm_simulator.py`'s agent core (connect→join→post→leave) into the reusable injector (`OOI_GATEWAY_URL`); the harness is untouched. NEW public `POST /experiments/{host_id}/echo` (dashboard `/echo` proxy) + `EXPERIMENT_ECHO` ledger event (records the cross-reference + amplification). Chat client gains an emoji bar + toast. `tests/test_ontological_echoes.py` (voice gradient + cross-ref). `PROTOCOL_VERSION` unchanged.** |
| **Alpha v8 — CR LDD-Alpha8-001/002/003** | **Mobile UX + Observatory navigation + unified aesthetic — The public surfaces were desktop-first (no viewport meta, no media queries, fixed-overlay panels, two-pane chat) and there was no way to choose between active experiments. (001) **Responsive UI:** the Dash app now sets a `width=device-width` viewport meta; the ingress + Observatory panels move from inline `position:fixed` into `assets/theme.css` classes inside a `#surface` container, so desktop keeps the right-rail overlay while mobile (`≤768px`) reflows to an **Observatory-first** stack with the 3D/metrics telemetry compact below; the chat client gets a `⬡` **telemetry drawer** (off-canvas on mobile) so the message stream + input go full-width. (002) **Observatory navigation:** each `_observatory_children` row is now a tappable `html.A` launcher into the experiment's own `/chat` or `/capture` route. (003) **Unified OOI aesthetic:** a single source of truth — NEW `client/shared/ooi.css` (Earthen Night design tokens), served at `GET /shared/<path>` and `<link>`-ed by capture/grid/chat/OaOooa; the **capture** flow (rainbow gradient + iOS blue + system font) and the **chat** client (blue/purple + Segoe UI) are re-skinned to the tokens so every experience reads as one OOI product. `tests/test_mobile_ui.py` (viewport meta, /shared, Observatory links). No protocol/nginx/physics change; `pyproject` 0.10.0.** |
| **Alpha v9** | **Server governance + the Causal ALU — A server-owner now decides *which* experiments are available (enable/disable) and *what* an Experimenter may configure (per-knob **grant envelopes**, validated at genesis; deny-by-default), driven from a browser **operator `/console`**; durable control-plane persistence (`OOI_STATE_DIR`) survives restart. The **Causal ALU** (`oxexp-causal-set`, Experiment 04) lands: logic + arithmetic resolved through the network's `[ENDO]` topology — the physical *regime* the substate settles into (unit/dyadic/triadic/quadratic), never a boolean/arithmetic of the operands — on a `causal_set` engine at Z-stratum 500, with a participant compute UI at `/alu`. `pyproject` 0.11.x.** |
| **Alpha v10** | **Stateful platform + ALU differential stage + Causal History — The Alpha 9 control plane (enablement + grants + live experiments) is made **durable** (filesystem snapshot, restored on boot — a new sysops expectation). The ALU gains **Stage 3 (differential SUB/DIV** via unit-interval mass excision; over-excision and div-by-zero fire a bounded `HORIZON_RUPTURE` → 0). New paired experiment **Causal History** (`oxexp-causal-history`, Experiment 05 — the OPERATE half) accretes the ALU's work (and live actor entropy via echoes) into an addressed, drag-weighted topology with **Fast Delta Verification** (`POST /verify`) + a `/history` viewer, publishing the honest topology to CKAN on confinement. No new deps / nginx / DB / protocol change; `pyproject` 0.12.0.** |
| **Alpha v11** | **Fast Delta Verification + the Causal ALU as a knowledge-resolution apparatus — The ALU stops being a calculator and becomes a **claim-resolution apparatus** that operates via **FDV**, via a four-ring arc: **Ring 0/1** — every coherent *agreement* (not only a rupture) seals an FDV settle witness, so an agreement is addressable and re-arrival-verifiable; **Ring 2** — operands become **claims** and the result is path-dependent **by lineage** (the confined claim-address makes knowledge uniquely addressable where the bare witness equivocates — measured 74% → 0%); **Ring 3** — **potentiation + the VDF-grounding admission**: a hypothesis is *grown* into knowledge by real computation, and FDV admits only grown states; **Ring 4** — **knowledge-typing**: a result is *knowledge* (a grown state within the determinism horizon), *hypothesis* (un-grown), or *conjecture* (beyond it). The **`/alu`** surface now shows a result as a claim (type · address · witness · per-op **decoherence slip**), offers **Potentiate** (grow a hypothesis to knowledge), and **Measure signature** (the substrate's live signature: regime census · the `110+22` determinism horizon · addressability). New surfaces `POST /potentiate` + `GET /signature` ride the existing dashboard proxy; new `daemon/signature.py` (the pluggable slip metric). The onto-epistemic foundation is set down in `docs/onto-epistemic-number.md` + `docs/oaooa-loop-and-scale-invariance.md`: number as an onto-epistemic **projection of linearity** (the `110+22` determinism horizon), and the **slip as the speed of decoherence** — observable iff the a-priori conjecture of linearity. No new deps / nginx / DB / protocol change; `pyproject` 0.13.0.** |

> **Alpha 8+ direction — "My Involvement" (planned, not built).** A
> per-device cross-experiment agency view assembled from the `localStorage`
> topological passports (`ooi_passport_{experiment_id}`, written on chat/capture
> exit) + the live `/experiments` registry: a list of experiments a device has
> touched, with quick re-entry, and — where an experimenter's design permits —
> *merged* participation across experiments via the `augments` cross-reference
> primitive (CR LDD-Alpha7-005). Data model (passports + augments graph) is in
> place; the view is a later CR.

---

## Architecture Overview

```
┌──────────────────────────────────────┐
│         Start of Authority (SoA)     │
│           mock_server.py             │
│                                      │
│  GET /genesis   — root seed          │
│  POST/GET /nodes — peer registry     │
│  POST/GET /groups — channel registry │
│  POST /nodes/{id}/causal_signature   │
│        — ontological beacon          │
│                                      │
│  ✗ No WebSocket relay                │
│  ✗ No sequence counter               │
│  ✗ No fossil record                  │
└──────────────┬───────────────────────┘
               │ HTTP only (bootstrap + beacon)
┌──────────────▼───────────────────────┐
│           Gateway (port 8765)        │
│             gateway.py               │
│                                      │
│  NodeSession A ◄──────────────────►  │
│  NodeSession B   GroupBus (per       │
│  NodeSession C   channel)            │
│  NodeSession N…                      │
│                                      │
│  Each session pair shares two        │
│  directed EdgeCrypto objects:        │
│    A→B edge  (A writes, B reads)     │
│    B→A edge  (B writes, A reads)     │
│                                      │
│  DM tunnels: per-peer private edges  │
│  derived from ≥2 shared group        │
│  matrix states. No central routing.  │
└──────────────┬───────────────────────┘
               │ ws://localhost:8765
    ┌──────────┼──────────┐
  Tab 1      Tab 2      Tab N
```

**The SoA** is a pure bootstrap registry. It serves the genesis seed, peer lists, group metadata, and accepts periodic causal beacon pushes from nodes. It has no visibility into any message traffic.

**The Gateway** hosts all NodeSessions in one process. The `GroupBus` routes packets between sessions via asyncio queues — simulating the direct peer-to-peer WebSocket connections that the production mesh would use.

**Directed edges** replace the global group matrix. Each pair of connected nodes shares two independent `EdgeCrypto` objects — one per direction. Only the designated sender ever writes a given edge; only the designated receiver ever reads it. This eliminates the global ordering constraint entirely.

**DM tunnels** are private bilateral channels derived at the intersection of two nodes' synchronised matrix states across ≥2 shared groups. The tunnel seed is computed from the canonical edge hashes of those shared groups, proving that both parties have survived identical topological friction. No central key server is consulted.

---

## The 4×21 Transport Core + HolographicEnvelope (CR LDD-Alpha6-001)

Each directed `EdgeCrypto` edge contains **two components**:

**Component 1 — `NodeMatrix` (4×21, 84 cells) — the bilateral transport core**

The 4×21 firmware is the primary cryptographic state machine and is *retained* as the definitive bilateral transport. It is now structurally partitioned into three functional zones (the **8:5:8 partition**):

```
Columns:  0 1 2 3 4 5 6 7 | 8 9 10 11 12 | 13 14 15 16 17 18 19 20
          ←— Left Sponge ——→ ←— Protected —→ ←——— Right Sponge ———→
               (8 cols)        Core (5 cols)        (8 cols)
            4 × 8 = 32 cells  4 × 5 = 20 cells  4 × 8 = 32 cells
```

The **Protected Core** (columns 8–12, 20 cells) holds the phase-locked identity of the node. At DM phase-lock, `orient_toward()` force-aligns these 20 cells **on the DM tunnel's own edges** toward a target derived from the shared `dm_seed`; the sponges absorb the rotational friction. Shared group edges are not oriented, so they remain in sync with every other peer.

**Component 2 — `HolographicEnvelope` (5×5→6×6→8×8, 125 cells) — the exhaust tracker**

After each Chronovertical Tick, the volatile 6×6 sub-spacetime buffer (previously discarded) is **returned** by `ratchet()` and passed to the envelope as algorithmic exhaust. The envelope maps it across three tiers:

```
Tier 1 — 5×5 Invariant Anchor (25 cells):
[91, 87, 79, 83, 97]    ← Synced to the Protected Core state at phase-lock
[61, 73, 89, 67, 71]      via anchor_to_core(); never touched by ratchet exhaust
[53, 59, 47, 43, 37]
[11, 13, 17, 19, 23]
[83, 79, 61, 67, 89]   ← Row 4 SHA-256 derived from Protected Core content

Tier 2 — 6×6 Present Resolved Reality (36 cells):
[82, 74, 65, 71, 78, 69]   ← Dense at genesis; absorbs each ratchet's exhaust
[55, 48, 73, 66, 52, 81]     via Phase-C equivalent (stride-5 orthogonal mapping)
...

Tier 3 — 8×8 Future Horizon (64 cells):
[12,  7, 22,  3, 18, 31,  9, 14]   ← Sparse at genesis → H_d ≈ 0.25 (safe)
[ 5, 28, 11, 19,  8, 25, 16,  4]   Blueshift-projected from 6×6 via Phase-D
...                                   (stride-7, coprime to 6; full coverage)
```

| Property | Explanation |
|---|---|
| 4×21 as primary | NodeMatrix (84 cells) remains the transport core — all PoW, DH, and ratchet sequencing runs on it |
| 8:5:8 partition | Left Sponge (32) absorbs drag; Protected Core (20) holds phase-lock identity; Right Sponge (32) absorbs friction |
| Spanning-tree polarization | `orient_toward()` aligns the Protected Core of the **DM tunnel's own edges** toward a target derived from the shared `dm_seed`; sponges absorb; Invariant Anchor synced. Both ends orient identically, so edges stay in sync; shared group edges untouched |
| Exhaust-fed envelope | 6×6 volatile buffer returned by `ratchet()` feeds the HolographicEnvelope's 6×6 and 8×8 tiers each packet |
| Holographic Density tracking | H_d = (membrane_sum × 36) / (present_sum × 64) × blueshift_amplifier; rises under negative-Δ traffic |
| Event Horizon Rupture | H_d ≥ 1.5 → DM tunnel terminated + HORIZON_RUPTURE emitted; sheared 8×8 Future Horizon recorded |

**Saturation rate (measured — `tests/test_physics_conformance.py`):** genesis H_d ≈ 0.25, but the build to rupture is strongly Δ-dependent and fast. Same-stratum DMs (Δ = 0) plateau at ≈ 1.0 and **never** rupture; adjacent strata (Δ = −5, e.g. Z=100 anchoring Z=200) cross the 1.5 threshold in **~4 packets**; far strata (Δ = −10) in **~2**. The 8×8 membrane mixes to near-uniform density within a few packets, so a cross-stratum DM ruptures after only a handful of messages. The H_d dynamics are tunable in one place via the `_HD_*` constants in `crypto_core.py`.

`GroupCrypto` still uses `NodeMatrix` directly (no envelope — group channels do not carry DM blueshift pressure).

---

## The Two-Layer Cryptographic Protocol

Epic 1 introduces a **double-envelope** model: every channel message passes through two independent encryption layers.

### Layer 1 — Channel Confinement `[EXO]` (inner envelope, AEAD)

```
channel_key        = HKDF-SHA256(root_seed, info="exo::channel::<group>::<engine>::v1")
channel_ciphertext = base64( nonce ‖ ChaCha20Poly1305(channel_key)
                               .encrypt(nonce, JSON(payload), aad=info) )
```

This is the **god-level confinement** of message content (`ChannelConfinement`, formerly `ChannelCrypto`). Any node that possesses the genesis seed and the channel identity derives the same key — no key exchange. The payload is sealed once at the source into `channel_ciphertext`, which does not change as it propagates across hops: every relay node forwards the same authenticated token without decrypting and re-encrypting the content (the per-message random nonce keeps it unique across the gossip fan-out). The AEAD adds **integrity** — an external entity that tampers with content is detected and the message fails closed, rather than silently decrypting — and the channel-bound **AAD** prevents a token from being replayed into another channel. This replaces the original repeating-key XOR and the `ast.literal_eval` parse of decrypted bytes.

### Layer 2 — Edge Key (outer envelope, per hop)

Each hop wraps the `channel_ciphertext` in a fresh bilateral transport packet using the `EdgeCrypto` for that specific directed connection:

```
# Sender (node A, sending to node B on the A→B edge):
matrix_hash      = A→B matrix current hash
target_index     = (matrix_hash % 8999) + 1000
drag_coefficient = PhysicsEngine(target_index, matrix_hash)  ← PoW stamp
drag             = int(drag_coefficient, 16) × 100
pub_melody       = G^drag mod P               ← ephemeral public key (in packet)
harmonic_key     = SHA256(G^(matrix_hash × drag) mod P)   ← shared secret

outer_ciphertext = XOR(channel_ciphertext, harmonic_key)

# A ratchets the A→B matrix immediately on send.

# Receiver (node B, receiving on the A→B edge):
harmonic_key = SHA256(pub_melody^B's_matrix_hash mod P)
             = SHA256(G^(drag × matrix_hash) mod P)   ← identical ✓

channel_ciphertext = XOR(outer_ciphertext, harmonic_key)
# B ratchets the A→B matrix.
```

Both sides derive the same `harmonic_key` because both sides of the A→B edge start at the same genesis matrix and have ratcheted in lockstep — the sender always advances the matrix on send, the receiver always advances it on receive, and only one party ever sends on a given directed edge.

### The Chronovertical Ratchet (CR LDD-Alpha3-004)

The `ratchet(harmonic_bytes, drag_coefficient)` call that advances the matrix after each packet executes in three explicit physical phases:

**Phase A — Volatile 6×6 Sub-Spacetime Instantiation**

Two domain-separated SHA-256 passes over the 32-byte harmonic key and the drag_coefficient produce exactly 36 bytes, reshaped into a 6×6 integer buffer:

```
h1    = SHA256(harmonic_key ‖ drag_coefficient)       → 32 bytes
h2    = SHA256(0x01 ‖ harmonic_key ‖ drag_coefficient) →  4 bytes (first 4)
raw36 = h1 ‖ h2                                       → 6×6 buffer
```

The 6×6 geometry is deliberate. Euler's 36-officers theorem proves no 6×6 orthogonal Latin square exists — the buffer is mathematically unresolvable into a perfectly ordered structure, making its entropy irreducible.

**Phase B — Causal Tension Threshold (Zero Five Pivot)**

The drag_coefficient hex character is cast to an integer `drag` (0–15) — the Topological Drag angle. A stride-5 coprime mapping addresses the buffer:

```
row_addr = (r × 5 + drag) mod 6
col_addr = (c × 5 + drag) mod 6
```

Stride 5 is coprime to 6, so across the full 4×21 scan, every row and every column of the 6×6 buffer is addressed at least once. The drag rotates the entry point, making each packet's extraction pattern unique.

**Phase C — Chronovertical Tick (Phase-Lock Extraction)**

Each of the 84 firmware cells is updated using two orthogonal samples drawn from the buffer at a transposed pair of coordinates:

```
v_h = buf[row_addr][col_addr]    ← horizontal vector sample
v_v = buf[col_addr][row_addr]    ← vertical vector sample (transposed)

firmware[r][c] = (firmware[r][c] × (v_h | 1) + v_v) mod 100
```

`v_h | 1` forces an odd multiplier (never zero). Every cell receives a unique `(v_h, v_v)` pair from different buffer coordinates.

**Irreversible Entropy Drop**

After the tick, `buf = None`. The 288 bits of the 6×6 buffer cannot be reconstructed from the 84-cell firmware state — the mapping is irreversibly many-to-one. An attacker attempting to reverse the ratchet must first reconstruct the discarded buffer, which requires solving the exact classical constraints (Euler's 36 officers, the Abel-Ruffini quintic) that are proven to be algebraically impossible. Perfect Forward Secrecy is therefore guaranteed by mathematical data destruction, not merely by obfuscation.

### The Directed Edge Guarantee

Because only one party ever sends on a given edge:

- Only Alice writes the A→B matrix → no simultaneous-send conflict on that edge
- Alice writing A→B has zero effect on the B→A matrix
- Alice can simultaneously send to Bob and Charlie — the A→B and A→C edges ratchet independently
- No global sequence counter is needed

### Gossip Protocol

When a relay node receives a channel message it forwards the `channel_ciphertext` to all its other peers, wrapped in a fresh outer envelope per destination edge. Each message carries a `msg_id`; nodes keep a `seen_msg_ids` set and discard duplicates. This creates a self-terminating gossip flood that covers the tree in O(log N) hops.

### Dual-Axis Node Identity: N (Time) and E (Space) (CR LDD-Alpha3-005)

Every node in the network carries two orthogonal addresses:

| Address | Formula | Axis | Assigned by | Meaning |
|---|---|---|---|---|
| **N** | `N = (N-1) + 1` | Time | `GroupBus.assign_n()` | Causal arrival order — *when* the node entered the group |
| **E** | `E = 1 − O − C` | Space | Bifurcation Handshake | Tree position — *where* the node sits in the topology |

N is a strict monotonic integer (1, 2, 3 …). E is calculated from the parent's Effectual Address and varies by depth. Nodes at the same tree depth share the same E value but always have unique N values.

The **"+1 root" (Zero Six / Epistemic Anchor)** referenced in CR -005 is the literal integer `1` in `E = 1 − O − C` — not a physical peer connection. The anchor is embedded in the cryptographic derivation itself, which is why it carries no EdgeCrypto tunnel and imposes no load on any specific node.

The `node_id` UUID is retained as the transport key because it is baked into the EdgeCrypto edge seed (`f"{root_seed}::{group}::edge::{sender}→{receiver}"`). Replacing it with N would corrupt all bilateral state derivation.

### Ontological Routing and Triadic Closure (CR LDD-Alpha3-003)

Peer discovery is deterministic, not random. The `GroupBus` maintains an **open-gate registry** — a list of nodes that still have room for children. When a node joins a group it asks the GroupBus for the shallowest available gate and grafts onto it using the **Bifurcation Handshake**:

```
parent.E = 3  (the parent's Effectual Address)

O = parent.E  →  3
C = parent.E  →  3
E = 1 − O − C  =  1 − 3 − 3  =  −5
```

Each gate has exactly two slots — **O (Observable)** and **C (Communicable)**. Once both slots are claimed the node is removed from the registry. This produces a complete binary tree that fills breadth-first (BFS), so the network always grows as a wide, shallow crystal rather than a deep chain.

The **Effectual Address sequence** by depth is: 1, −1, 3, −5, 11, −21, 43 … following `E(n) = 1 − 2·E(n−1)`. All nodes at the same depth share the same E value; E encodes generation, not unique identity (the transport node_id remains the unique key).

**Triadic Closure** emerges automatically from the gate system. Every fully-saturated node has exactly three edges:

| Edge | Direction |
|---|---|
| Parent edge | Inbound — carries the O and C values used to calculate this node's E |
| O-child edge | Outbound — this node's E is passed as Observable to its first child |
| C-child edge | Outbound — this node's E is passed as Communicable to its second child |

`MAX_PEERS_PER_GROUP = 3` is enforced by the gate mathematics, not by an arbitrary length check. A node that has filled both child slots is simply not offered as a candidate to new joiners.

### DM Tunnels (CR LDD-Alpha3-007)

Private Direct Messages are established without a central key server. Two nodes may open a DM tunnel if and only if they share **at least two groups in which they hold direct bilateral edges** — proving a joint topological history.

The tunnel seed is derived symmetrically by both parties:

```
# Canonical rule: always use the edge where the lower-N node is sender
dm_seed = SHA256(hash_g1 :: hash_g2 :: N_low :: N_high)
```

Both sides independently arrive at the same `dm_seed` because the canonical edge (lower-N as sender) has been ratcheted identically on both sides. The tunnel uses independent `send_edge` and `recv_edge` EdgeCrypto objects (`[ENDO]`), plus its own `[EXO]` ChannelConfinement for the payload. DM packets are routed directly to the target session's asyncio queue — they are not gossiped.

---

## Causal Ledger (CR LDD-Alpha3-009)

The SoA daemon maintains an immutable append-only Fossil Record of all network topology events in JSON Lines format. Each boot creates a new session file; no event is ever overwritten or deleted.

### File Location & Naming

```
ooi_network/
└── logs/
    └── soa_causal_ledger_YYYYMMDD_HHMMSS.jsonl   ← one file per daemon boot
```

### Non-Blocking I/O Guarantee

```
gateway coroutine
    │
    ▼
ledger.emit(event)          ← put_nowait() on asyncio.Queue — O(1), no I/O
    │
    ▼  (asyncio.Queue)
_writer_loop task           ← asyncio.wait_for(queue.get(), …) — yields to loop
    │
    ▼  (ThreadPoolExecutor)
_flush_line()               ← open/write/close runs in thread — loop never stalls
    │
    ▼
soa_causal_ledger_…jsonl
```

`emit()` only calls `put_nowait()`. The disk write happens in a dedicated thread via `loop.run_in_executor()`, so the Pi-Spigot VDF, the Chronovertical ratchet, and the gossip protocol are never blocked regardless of I/O latency.

### Event Schemas

All events are single-line compact JSON (no pretty-printing). The Dashboard client reads the file line-by-line.

**`NODE_GRAFT`** — a node successfully joins the bifurcation topology:
```json
{"timestamp":1717624379.123,"event_type":"NODE_GRAFT","group":"VANGUARD","physics_engine":"pi_spigot","node_signature":"N:5","coordinates":{"N":5,"E":-1,"Slot":"O"},"parent_N":4,"matrix_hash":"a7f9...b2c1"}
```

**`CHRONOVERTICAL_TICK`** — the 4×21 matrix ratcheted; packet physics completed:
```json
{"timestamp":1717624380.456,"event_type":"CHRONOVERTICAL_TICK","group":"VANGUARD","node_signature":"N:5","topological_drag":"F","previous_matrix":"a7f9...b2c1","new_matrix":"d4e2...88f0"}
```

**`PHASE_LOCK_ESTABLISHED`** — triangulated DM tunnel opened across shared groups:
```json
{"timestamp":1717624385.789,"event_type":"PHASE_LOCK_ESTABLISHED","intersecting_nodes":["N:5","N:12"],"shared_groups":["VANGUARD","OMEGA"]}
```

**`NODE_PRUNE`** — node disconnected or gracefully left a group:
```json
{"timestamp":1717624410.001,"event_type":"NODE_PRUNE","group":"VANGUARD","node_signature":"N:5"}
```

### Startup Behaviour

On `run_all.py` boot, the FastAPI lifespan handler fires before uvicorn begins accepting connections:

1. `init_ledger()` creates `logs/` (idempotent) and touches the session `.jsonl` file
2. `start_writer()` creates the asyncio writer task inside the shared event loop
3. `start_gateway()` waits 1 second, by which point the writer is already active
4. Every subsequent `ledger.emit()` call from the gateway enqueues a line; the writer drains it non-blockingly

Running `run_gateway.py` standalone (without the SoA) is safe — `_log_path` remains `None` and all `emit()` calls are silent no-ops.

---

## Causal Telemetry (CR LDD-Alpha3-007 / -008)

### WebSocket Event Reference

The gateway pushes the following telemetry events to the browser:

| Event | When emitted | Key fields |
|---|---|---|
| `telemetry_tick` | After every edge packet (send or receive) | `drag`, `matrix_hash`, `engine`, `direction`, `peer`, `local_N_index`, `local_E_address`, `hd`, `delta` |
| `telemetry_update` | On join, on peer-graft, on peer-leave | `local_N_index`, `local_E_address`, `active_physics_engine`, `current_matrix_hash`, `last_topological_drag` |
| `dm_telemetry` | After every DM tunnel packet (send or receive) | `peer_id`, `direction`, `drag`, `matrix_hash`, `hd`, `delta` — surfaces the DM tunnel's live Holographic Density so the UI can watch it climb toward saturation |
| `horizon_rupture` | When a DM edge's H_d ≥ 1.5 (`H_D_SATURATION`) | `peer_id`, `hd_coefficient`, `cause` — the client marks the DM **ruptured**, posts a system message in the thread, and flashes the telemetry panel |

`telemetry_tick` is emitted **before** the corresponding `message` event on the receive path, allowing the frontend to prime the visual ratchet sequence before the plaintext arrives.

Every channel message payload also carries the sender's `n` (Ontological Arrival Index), forwarded to the UI as `sender_n` so the chat stream can display Ontological Signatures without a separate lookup.

### The Causal Telemetry Panel

The right-hand panel in the browser UI surfaces the node's live physics state for the active channel:

| Panel element | Data source | Updates on |
|---|---|---|
| **N = [value]** | `local_N_index` | Join, `telemetry_update`, `telemetry_tick` |
| **E = [value]** | `local_E_address` | Join, `telemetry_update`, `telemetry_tick` |
| **Synthetic Agreement badge** | `active_physics_engine` | Join, `telemetry_update` |
| **Confinement Cage** (matrix hash) | `current_matrix_hash` | Every `telemetry_tick` → blue pulse animation |
| **Topological Drag digit** | `drag` | Every `telemetry_tick` |
| **Holographic Density** (H_d bar + Δ) | `hd`, `delta` | Every `telemetry_tick` / `dm_telemetry`; bar fills 0 → 1.5 (saturation); green < 0.5, orange ≥ 0.5, red ≥ 1.0 |
| **Topology** | Peer count vs MAX_PEERS | Peer join / leave |

### The Message Ratchet Sequence (CR LDD-Alpha3-008 Directive C)

Incoming peer messages are not rendered instantaneously. The UI visualises the physical computation required to unlock each packet:

1. **Topological Drag Flash** — `[ Applying Topological Drag: 0xF ]` banner fades in above the chat stream using the last cached drag digit for the active group.
2. **Confinement Cage Lock** — the matrix hash in the Causal Telemetry Panel fires a blue pulse animation confirming the Chronovertical Tick has executed.
3. **Plaintext Reveal** — after a 400 ms hold, the decrypted message text is injected into the DOM.

Own messages and history catch-up messages bypass this sequence and appear immediately.

---

## Late Joining: Trailing Path Catch-Up

In v3, the GroupBus (rather than the SoA) maintains a plaintext history of channel messages. When a late joiner connects:

1. The GroupBus delivers the recent history (a bounded ring of the most recent `HISTORY_MAXLEN` = 500 messages) immediately via the `group_joined` response.
2. The new node displays history messages in the UI (dimmed, tagged `history`).
3. The new node then establishes fresh directed edges with each current peer — bilateral states are always initialised from genesis at connection time, not replayed from history.
4. A `"Caught up at epoch N."` system message confirms the join point.

**Key difference from v2:** In v2, the late joiner had to cryptographically replay the fossil record to reconstruct the group matrix. In v3, there is no shared group matrix — each new bilateral edge simply starts from genesis. The history is delivered as already-decrypted content (using the channel symmetric key), so catch-up is instant. The GroupBus retains only a bounded ring of recent messages (the most recent 500), so its memory stays flat regardless of channel age — older scrollback is not replayed. Likewise the per-edge / per-DM gossip de-dup caches (`seen_msg_ids`) are bounded (`SeenCache`, most recent 8192 ids), keeping the long-running gateway's memory O(1) under sustained traffic.

In production, history would be served by the parent node directly over its P2P WebSocket connection rather than by the GroupBus, preserving the decentralised architecture.

---

## Group / Channel Isolation

Each channel derives independent keys at both layers:

```
# Layer 1 (channel symmetric key):
channel_key = SHA256(root_seed :: group_name :: physics_engine :: channel_key_v1)

# Layer 2 (edge DomainWall per directed pair):
edge_seed = root_seed :: group_name :: physics_engine :: edge :: sender_id → receiver_id
DomainWall(edge_seed) → unique P, unique G per directed connection
```

A node in `VANGUARD` and `ALPHA` simultaneously maintains completely separate channel keys and separate edge matrices for each. A `VANGUARD` message cannot be read by a node that only knows the `ALPHA` channel key. Isolation is enforced by the key derivation mathematics, not by access control.

---

## File Reference

```
(project root)/
├── swarm_simulator.py        Alpha v5 (CR LDD-Alpha5-002): Synthetic Swarm Simulator.
│                               Run from the project root: python swarm_simulator.py
│                               Requires run_all.py to be running first.
│
│                               Agent profiles:
│                                 COLD (T=0.0) — joins pi_spigot/game_of_life groups,
│                                   sends 1 msg every 5–10s, attempts DM phase-locks
│                                   every 4 burst cycles via get_dm_peers → init_dm
│                                 WARM (T=1.0) — creates chaos_map/prime_sieve groups,
│                                   sends 8-msg rapid bursts every 0.4–1.5s,
│                                   12% voluntary disconnect per cycle (NODE_PRUNE)
│
│                               Built-in playbooks:
│                                 cooling_universe     Big Bang (20W 60s) →
│                                                      Mass Intro (40C @1/s 5min) →
│                                                      Metabolic Digestion (5min hold)
│                                 big_bang             30W @2/s + decay hold
│                                 cold_front           20C @1/s + crystallisation hold
│                                 pulse                4× alternating W/C injection cycles
│                                 indifference_test    CR-003: 15W thermal flood + 20
│                                                      CLOCK_ESCALATION agents (stratum
│                                                      segregation playbook)
│                                 crystallization      CR-003: 20W entropy flood + 25
│                                                      SPATIAL_SHUFFLE agents (crystal-
│                                                      lisation focus playbook)
│
│                               Quick mode:
│                                 --warm 10 --cold 5 --hold 120
│
│                               Custom JSON (--config file.json):
│                                 {"phases": [
│                                   {"type":"warm","count":10,"rate":2,"duration":60},
│                                   {"type":"cold","count":20,"rate":1,"duration":120}
│                                 ]}
│
├── dashboard.py              Alpha v5 (CR LDD-Alpha5-001): 3D Stratified CA Dashboard.
│                               Run from the project root: python dashboard.py
│                               Opens at http://127.0.0.1:8050
│                               Auto-detects and tails the newest soa_causal_ledger_*
│                               file in ooi_network/logs/ every 2 seconds.
│
│                               Component A — 3D Stratified Macro-Lattice:
│                                 4 semi-transparent VDF substrate planes (Mesh3d):
│                                   Z=100  pi_spigot    (cyan)
│                                   Z=200  game_of_life (green)
│                                   Z=300  chaos_map    (orange)
│                                   Z=400  prime_sieve  (violet)
│                                 NODE_GRAFT     → Scatter3d marker on correct Z-plane
│                                                  (XY from N/E onto-epistemic coords,
│                                                   group clusters spread horizontally)
│                                 CHRONOVERTICAL_TICK → drag updates marker size
│                                                  (5–23 px; drag=0=ghostly,
│                                                   drag=F=massive)
│                                 PHASE_LOCK_ESTABLISHED → glowing golden Scatter3d
│                                                  pillar + wide ambient glow trace
│                                 NODE_PRUNE     → removes node + connected pillars
│                                 Agency Thread  → dashed lavender Scatter3d line
│                                                  connecting same node_signature
│                                                  across multiple Z strata (fires
│                                                  when one agent joins groups on
│                                                  different VDF engines)
│                                 3D camera orbit/zoom preserved via uirevision
│
│                               Component B — Entropy & Population Metrics:
│                                 Dual-axis time-series: active node count (cyan,
│                                 left) + avg systemic drag (orange, right 0–F)
│
ooi_network/
├── requirements.txt          Python dependencies (includes dash>=2.18, plotly>=5.24)
├── PROTOCOL.md               Wire protocol spec — SoA HTTP API + Gateway WebSocket
│                               commands/events + bilateral edge-packet format +
│                               delivery/ordering + cross-language notes (protocol v1)
├── run_all.py                Launch SoA + Gateway in one command
├── run_soa.py                Launch SoA only
├── run_gateway.py            Launch Gateway only (requires SoA running)
├── run_daemon.py             Legacy v1: single named-node daemon
│
├── soa/
│   └── mock_server.py        FastAPI bootstrap registry:
│                               GET /genesis, POST+GET /nodes, POST+GET /groups
│                               POST /nodes/{id}/causal_signature (beacon receiver)
│                               No WebSocket relay. No sequence counter.
│                               No fossil record.
│
├── logs/                     Created automatically on first boot (CR LDD-Alpha3-009)
│   └── soa_causal_ledger_   Append-only JSONL Fossil Record — one file per session
│       YYYYMMDD_HHMMSS.jsonl  (NODE_GRAFT, CHRONOVERTICAL_TICK,
│                               PHASE_LOCK_ESTABLISHED, NODE_PRUNE)
│
├── daemon/
│   ├── causal_ledger.py      Async JSONL logger (CR LDD-Alpha3-009):
│   │                           init_ledger()  — creates logs/ dir + session file
│   │                           start_writer() — launches asyncio writer task
│   │                           stop_writer()  — drains queue on clean shutdown
│   │                           emit()         — O(1) put_nowait; never touches disk
│   │                           _writer_loop() — drains queue via run_in_executor
│   │                           node_graft(), chronovertical_tick(),
│   │                           phase_lock_established(), node_prune()
│   ├── crypto_core.py        All cryptographic primitives + CR LDD-Alpha3-004/006:
│   │                           DomainWall, NodeMatrix, GroupCrypto (v2, retained),
│   │                           ChannelConfinement (v3 [EXO] AEAD content layer),
│   │                           EdgeCrypto (v3 directed bilateral edge),
│   │                           BBP Pi spigot VDF, XOR cipher,
│   │                           Chronovertical Phase-Lock ratchet (6×6 sub-spacetime
│   │                           buffer → orthogonal cross-read → 4×21 cage),
│   │                           Zero Five Pivot (drag_coefficient, stride-5 coprime map),
│   │                           Physics Engine dispatch (_DRAG_FUNCS) + async
│   │                             [ENDO-perf] VDF offload (compute_drag_coefficient_async),
│   │                           4 engines: pi_spigot, game_of_life, chaos_map, prime_sieve
│   ├── engines.py            Physics-engine registry — SINGLE SOURCE OF TRUTH for
│   │                           engine names, Z-strata, colours, labels, cold/warm
│   │                           pools and the escalation ladder.  Dependency-free;
│   │                           imported by crypto_core, dashboard and swarm.
│   │                           Add a new engine/automaton here (+ its drag fn in
│   │                           crypto_core._DRAG_FUNCS) — just two files.
│   ├── exo_boundary.py       [EXO] god-level boundary helpers — bearer-token auth
│   │                           (OOI_BOUNDARY_TOKEN) + TLS context (OOI_TLS_CERT/KEY).
│   │                           Shared by SoA + Gateway + Swarm.
│   ├── ingress.py            [EXO] Holographic Ingress Surface — outbound QR
│   │                           diode: resolution ladder (dyadic→quintic), domain
│   │                           column, metabolic lifecycle, logo-embedded QR.
│   ├── ingress_store.py      [EXO] ontological anchor — Postgres physics history
│   │                           (epochs/domain_columns/drag/graft-prune); optional
│   │                           (DATABASE_URL), graceful no-op when unset.
│   ├── gateway.py            Epic 1 gateway + CR LDD-Alpha3-003/005/007/008/009:
│   │                           GroupBus (in-process P2P router + gate registry),
│   │                           GroupState (per-group edge crypto + ontological state),
│   │                           NodeSession (one per browser tab),
│   │                           DMState (private bilateral tunnel per peer pair),
│   │                           Gossip protocol with msg_id deduplication,
│   │                           Ontological Routing: N (arrival index) + E = 1 − O − C,
│   │                           Dual-axis identity: N = Time, E = Space (orthogonal),
│   │                           Triadic Closure enforced by gate system (MAX_PEERS = 3),
│   │                           DM tunnels: bilateral private channels from shared matrix state,
│   │                           telemetry_tick: per-packet drag/hash/N/E push to UI,
│   │                           telemetry_update: full state snapshot on topology change,
│   │                           Causal beacon: periodic footprint push to SoA,
│   │                           P2P trailing path catch-up via GroupBus history,
│                           Causal ledger emit calls at all four event points
│   └── daemon.py             Legacy v1: single named-node daemon
│
└── client/
    └── index.html            Single-file web UI (CR LDD-Alpha3-008):
                                Auto-connects to ws://localhost:8765
                                Right-hand Causal Telemetry Panel:
                                  N/E Onto-Epistemic Coordinates (live)
                                  Synthetic Agreement badge (Physics Engine)
                                  Confinement Cage (matrix hash + ratchet pulse)
                                  Topological Drag digit (per packet)
                                  Topology degree indicator
                                400 ms Message Ratchet Sequence:
                                  Drag flash banner → Cage lock animation → plaintext reveal
                                Ontological Signatures: Node N:X replaces display names
                                Phase-Lock modal: click any Node N:X to view shared
                                  causal presence and initiate triangulated DM
                                Legacy sidebar footer: channel, engine, N/E/D coords,
                                  drag pulse, Edge State Digest, topology
```

---

## Prerequisites

- Python 3.11+
- `cryptography` — `[EXO]` AEAD + HKDF (required)
- `dash>=2.18` + `plotly>=5.24` — live telemetry dashboard (Alpha v4)
- `gmpy2` — *optional* large-integer acceleration for the `prime_sieve` VDF engine; `crypto_core` falls back to a deterministic Miller-Rabin if absent

### Install

Quick (from `ooi_network/`):

```bash
pip install -r requirements.txt
```

Or, from the **project root** via `pyproject.toml` (declares metadata, optional extras and dev tooling):

```bash
pip install -e .          # core
pip install -e .[fast]    # + gmpy2 acceleration
pip install -e .[dev]     # + pytest, ruff
```

### Tests

The suite lives in `ooi_network/tests/`. Run it all at once with pytest:

```bash
pytest                    # from the project root (33 tests)
```

Each test file is also a standalone runner (no pytest needed):

```bash
python ooi_network/tests/test_physics_conformance.py
```

---

## Running the Demonstration

### Step 1 — Start the network (SoA + Gateway)

```bash
cd "ooi_network"
python run_all.py
```

Starts the SoA on `http://localhost:8000` and the Gateway on `ws://localhost:8765`.  
A new `logs/soa_causal_ledger_YYYYMMDD_HHMMSS.jsonl` file is created immediately on boot.

### Step 2 — Open the telemetry dashboard (Alpha v5)

In a **separate terminal**, from the **project root** (one level above `ooi_network/`):

```bash
python dashboard.py
```

Opens at `http://127.0.0.1:8050`. The dashboard auto-detects the newest ledger file and
begins tailing it in real time. No manual refresh is ever needed — the 3D Macro-Lattice
and Entropy & Population panels update every 2 seconds via `dcc.Interval`.

**To see cross-strata agency threads:** create channels with different physics engines
(e.g., one `VANGUARD` channel with `pi_spigot` and one `OMEGA` channel with `chaos_map`),
then join both from the same browser tab. The node's signature will appear on two Z-planes
and a dashed Agency Thread will connect them on the next poll tick.

**3D navigation:** left-click drag to orbit, scroll to zoom, right-click drag to pan.
Camera orientation is preserved across live data updates.

### Step 3 — Optionally run the swarm simulator (CR LDD-Alpha5-002)

In a **third terminal**, from the **project root**:

```bash
# Default Cooling Universe playbook (20 warm → 40 cold → 5 min hold)
python swarm_simulator.py

# Pure entropy stress test
python swarm_simulator.py --playbook big_bang

# CR LDD-Alpha5-003: CLOCK_ESCALATION — nodes flee congested strata up the Z ladder
python swarm_simulator.py --playbook indifference_test

# CR LDD-Alpha5-003: SPATIAL_SHUFFLE — nodes crystallise onto low-drag connections
python swarm_simulator.py --playbook crystallization

# Quick mode with Indifference Drive attached to cold agents
python swarm_simulator.py --warm 10 --cold 20 --strategy CLOCK_ESCALATION --hold 180

# Quick mode: 5 warm + 10 cold, 2 minute hold (no drive)
python swarm_simulator.py --warm 5 --cold 10 --hold 120

# CR LDD-Alpha5-004: Infinite Stochastic Evolution Chamber (default 3 min – 2 hr epochs)
python swarm_simulator.py --evolve

# CR LDD-Alpha5-004: Evolution chamber with shorter epoch bounds and agent cap
python swarm_simulator.py --evolve --min-epoch 300 --max-epoch 1800 --max-agents 30

# CR LDD-Alpha5-004: Fast mutation rate, large population ceiling
python swarm_simulator.py --evolve --mutation-interval 2 --max-agents 75
```

Watch the 3D dashboard as agents populate the Z-planes, drive drag to max, and
phase-lock pillars crystallise between cold agents.

**Evolution Chamber (CR-004):** the 3D dashboard will periodically clear and repopulate
as the `EpochSupervisor` fires and `reset_epoch()` rotates the causal ledger. The camera
angle and zoom level are preserved across epoch boundaries because `uirevision` is not
changed during the topology state clear.

### Step 4 — Open the chat client (optional, alongside the swarm)

```
file:///D:/Steven/Link Digital/Innovation/OOI/OOICX/OpenData SoA/ooi_network/client/index.html
```

Open in as many browser tabs as needed. Each tab auto-registers as a new node with a unique `node_xxxxxx` identity. Every join, packet, phase-lock, and disconnect appears on the dashboard within 2 seconds.

> **Note:** Any tool or preview pane that renders `index.html` (e.g. a live-preview IDE feature) will also establish a WebSocket connection and register as a node. These connections are architecturally inert — they idle at "No channel selected" and consume no cryptographic state — but they will appear in the gateway log.

### Using the chat

1. **Set a display name** in the top bar and click **Set**
2. **Create or join a channel** with the **+** button (e.g. `VANGUARD`)
3. **Chat** — observe the 400 ms ratchet sequence on each incoming message, and the live updates in the Causal Telemetry Panel on the right
4. **Click a peer's Ontological Signature** (`Node N:X`) to open the Phase-Lock modal and inspect shared channel presence
5. **Initiate DM** from the Phase-Lock modal (requires ≥2 shared channels with direct bilateral edges) or via the Direct Messages list in the sidebar
6. **Open more tabs** and join the same channel — each new node establishes fresh bilateral edges and receives instant history catch-up from the GroupBus
7. **Tail the ledger** in a separate terminal to watch the Fossil Record grow in real time:
   ```powershell
   # Windows PowerShell
   Get-Content (Get-ChildItem logs\soa_causal_ledger_*.jsonl | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName -Wait
   ```

---

## What to Observe During the Demo

| Observation | What It Proves |
|---|---|
| Messages appear in all tabs — after a brief 400 ms pause | Gossip propagation is working; the ratchet animation confirms each packet's physical computation cost before reveal |
| **Drag flash banner** shows `[ Applying Topological Drag: 0xF ]` above the chat | The `telemetry_tick` arrived before the `message` event; the UI intercepted and visualised the friction |
| **Confinement Cage** pulses blue on every incoming packet | The matrix hash updated — the Chronovertical Tick executed and the 6×6 buffer was destroyed |
| **N** and **E** coordinates in the Causal Telemetry Panel are stable between messages | N and E are assigned once at join time; they change only if this node joins a new group |
| **Edge State Digest** changes after every sent message | Each outgoing edge matrix is ratcheting independently |
| Two nodes sending at the same time both succeed | Concurrent sends on different edges have no conflict — no global send-lock |
| Topology shows `N/3 edges` updating as tabs join | Triadic Closure enforced by gate system; each node grafts onto the shallowest open gate via the Bifurcation Handshake |
| System message reads `"node grafted via O-pathway (E=−1)"` | Confirms the slot claimed and the child's computed Effectual Address |
| Peer messages show `Node N:X` instead of a display name | Ontological Signatures: identity is expressed as causal arrival order, not a profile |
| Clicking `Node N:X` opens the Phase-Lock modal with shared channels listed | The frontend is reading live peer-group membership — shared presence is detected from direct bilateral edge state, not from a directory |
| **Initiate DM** is greyed out until 2+ shared channels are confirmed | DM triangulation gate is enforcing the bilateral-history requirement |
| A new tab joining an active channel sees dimmed `history` messages instantly | GroupBus history catch-up: no cryptographic replay required in v3 |
| `"Caught up at epoch N."` system message appears | Late joiner's edge states initialised from genesis, history delivered from GroupBus |
| Creating a second channel (`ALPHA`) shows a completely different Edge State Digest | Channel isolation: separate channel keys, separate edge Domain Walls |
| Gateway log shows `telemetry_update` after every join and peer event | Full state snapshots emitted on topology change, not just per-packet ticks |
| `logs/soa_causal_ledger_*.jsonl` is created immediately on boot | `init_ledger()` fired from the SoA lifespan before uvicorn accepts its first connection |
| Every `NODE_GRAFT` entry in the ledger shows correct N, E, Slot, parent_N | The gateway looks up the parent's live GroupState to resolve parent_N at join time |
| `CHRONOVERTICAL_TICK` entries show `previous_matrix` ≠ `new_matrix` on every packet | Proves the ratchet executed; the two hashes are captured atomically around `create_packet()` / `process_packet()` |
| `PHASE_LOCK_ESTABLISHED` appears in the ledger only after two DM-eligible nodes connect | Confirms the bilateral-history gate is enforcing the ≥2 shared groups requirement |
| Tailing the ledger with `Get-Content -Wait` shows lines appearing without delay | Writes are flushed to disk immediately (open/write/close per line); `tail -f` compatible |
| Chat traffic does not slow down under heavy message volume | The emit() hot path is `put_nowait()` only — the ThreadPoolExecutor write never touches the event loop |
| Dashboard 3D Macro-Lattice shows new nodes appearing on the correct Z-plane as tabs open | `NODE_GRAFT` events carry `physics_engine`; the Z-stratum mapping `pi_spigot=100`, `game_of_life=200`, `chaos_map=300`, `prime_sieve=400` places each marker on its thermodynamic substrate |
| Four semi-transparent substrate planes are always present even when empty | The `Mesh3d` slabs and grid overlays render regardless of node population — the strata exist as permanent environmental structure |
| Node markers grow larger as drag increases | `topological_drag` maps to `Scatter3d` marker size 5–23 px; drag=0 is a 5 px ghost, drag=F is a 23 px solid mass |
| A dashed lavender line appears threading through multiple planes | Agency Thread fires when the same `node_signature` is active in groups running different VDF engines — one agent, multiple thermodynamic environments |
| A thick golden line with a wide glow appears between two phase-locked nodes | `PHASE_LOCK_ESTABLISHED` renders as a Phase-Lock Pillar: a 5 px solid core trace layered over a 22 px ambient glow trace — a load-bearing trust anchor spanning the strata |
| Phase-lock pillars are removed when a node is pruned | `NODE_PRUNE` sets the node inactive and purges any edges involving that uid — the pillar disappears on the next tick |
| Entropy chart shows a vertical cliff drop when nodes are pruned en masse | The population Y-axis captures the cascade in real time; systemic drag average collapses simultaneously |
| 3D camera angle is preserved after a data refresh | `uirevision="macro-lattice-3d"` in `scene` tells Dash not to reset camera state when the figure data changes |
| Title bar reports cross-strata agent count | Confirms the agency-thread detection ran; count is 0 in single-engine sessions and increments as multi-engine agents join |
| Dashboard status bar shows `PILLARS: N` instead of `EDGES: N` | Reflects the upgraded terminology — edges are now structural pillars in the 3D spatial model |
| Swarm simulator prints `╔══ Phase: Big Bang` then a series of `connected T=1.0` lines | Confirms warm agents are spawning and connecting to the Gateway correctly |
| New `WARM_*` groups appear on `chaos_map` (Z=300) and `prime_sieve` (Z=400) planes | Warm agents create unique channels on high-friction strata via `create_group` + `join_group` |
| Node markers on warm-agent planes grow rapidly to maximum size (23 px) | Rapid message bursts are driving `topological_drag` to 0xF (15/15) — the physics engine is computing max-friction drag coefficients |
| Warm-agent nodes vanish suddenly, leaving gaps on Z=300/400 | The `disconnect_chance=0.12` voluntary prune is firing, emitting `NODE_PRUNE` events — visible as node disappearance on the next dashboard tick |
| After Phase 2 begins, markers appear on `pi_spigot` (Z=100) and `game_of_life` (Z=200) | Cold agents joined existing low-friction channels via SoA group discovery |
| Simulator log shows `⇄ attempting DM → node_XXXXX anchors=[…]` | Cold agent called `get_dm_peers` and found an eligible peer with bilateral edges in ≥2 shared groups |
| Simulator log shows `✦ PHASE-LOCK established → node_XXXXX` | `init_dm` succeeded — the gateway confirmed shared topological history and emitted `PHASE_LOCK_ESTABLISHED` to the causal ledger |
| A golden pillar appears on the 3D dashboard connecting two cold agents | The `PHASE_LOCK_ESTABLISHED` event was parsed by the dashboard and rendered as a Phase-Lock Pillar on the next tick |
| During Phase 3 (Metabolic Digestion), pillar count grows while warm-agent markers gradually disappear | The network is resolving entropy: warm agents continue pruning while cold agents stabilise and deepen their phase-lock network |
| After playbook ends, simulator prints final `connected=… gone=… msgs=… dm_ok=…` | Full simulation accounting — confirms no agent goroutines leaked |
| Running `--playbook indifference_test` shows 15 warm agents flooding Z=300/400, then escalation agents joining Z=100/200 | Warm thermal injection saturates low-frequency strata; CLOCK_ESCALATION agents begin life on `pi_spigot` before any High Heat fires |
| Simulator logs `⚡ HIGH HEAT uid=BBB:N:3 drag=0xC strategy=CLOCK_ESCALATION` | LedgerMonitor confirmed drag > 0x8 sustained for ≥5 s; agent is about to disconnect and migrate |
| Immediately after the HIGH HEAT log, the node's marker disappears from Z=100 | The `break` exited the behaviour loop; the WebSocket closed cleanly; `NODE_PRUNE` was recorded |
| Seconds later a new marker appears on Z=200 (`game_of_life`) or higher | The agent reconnected, joined a group on the next Z stratum, and `NODE_GRAFT` populated the new plane |
| Watching over time, escalation agents visibly evaporate off congested lower planes and condense onto higher strata | Stratum Segregation: the Indifference Drive is self-optimising each agent's clock speed based on live network load |
| Running `--playbook crystallization` shows shuffle agents continuously blinking in and out | Each SPATIAL_SHUFFLE firing disconnects (prune) and reconnects on a different channel (graft) — the node's XY position shifts |
| After ~120 s of crystallization, the surviving shuffle nodes cluster into tight vertical columns | Crystallisation Focus: repeated blacklisting eliminates high-drag channels; the agent converges toward the lowest-friction connection set |
| An orange `⚡ High Heat` ring appears around nodes with large markers | Dashboard halo trace fires when drag > 0x8; the ring shares the same Z-position as the node marker beneath it |
| Node markers visibly brighten and grow together as drag climbs | Per-node RGBA opacity scales 0.45 → 0.95 with drag; size scales 5 → 23 px — both dimensions encode friction simultaneously |
| After migration, the orange halo vanishes from the evacuated stratum | NODE_PRUNE deactivates the old node; the next dashboard tick drops it and its halo from all traces |
| Simulator `report()` output shows `escalations=N shuffles=M` | Each Indifference Drive firing bumps the corresponding counter; confirms the strategies are executing |
| Running `--evolve` prints `Epoch N  lifespan=Xs (Y.Z min)  terminates ~HH:MM:SS` | `EpochSupervisor.begin()` has drawn a random duration and logged the wall-clock termination time; each epoch is a unique, unrepeatable experiment |
| During `--evolve`, agents with intermediate T values appear on mixed strata | `_build_dynamic_profile(T)` assigns `COLD_ENGINES` for T<0.5 and `WARM_ENGINES` for T≥0.5; the transition is continuous, not binary — T=0.48 and T=0.52 behave noticeably differently |
| Watching the metrics chart over several epochs, the population trace oscillates unpredictably | The StochasticMutationEngine dispatches GRAFT/PRUNE uniformly; there is no external forcing — the oscillation is intrinsic to the open system |
| A node's drag-weighted marker changes size continuously without any human interaction | Dynamic T drift is executing every burst cycle — as T rises the agent accelerates, producing higher drag coefficients on its occupied stratum |
| Evolution chamber log shows `DEADLOCK ABSOLUTE_ZERO after 287s epoch=3` | The EpochSupervisor confirmed population stable ≥2, avg drag ≤ 0x1 sustained for 60 s — the network reached a Still Life equilibrium; epoch reset fired |
| Evolution chamber log shows `DEADLOCK HEAT_DEATH after 94s epoch=7` | Population collapsed to zero with drag near 0xF — all nodes disconnected under maximum entropy; epoch reset fired |
| Dashboard 3D view clears completely then gradually repopulates | `reset_epoch()` rotated the ledger; `update_state()` detected the new file and purged nodes/edges/history; fresh NODE_GRAFT events for the new epoch are now being replayed |
| 3D camera orientation did NOT reset when the dashboard cleared | `uirevision="macro-lattice-3d"` is unchanged by the state clear — Dash preserves the Plotly scene camera; the user's viewpoint survives epoch boundaries |
| `--evolve` report shows `epochs=N mut=M dl(AZ=P HD=Q)` | Full accounting: epochs completed, total mutation ticks dispatched, and breakdown of deadlock types that terminated those epochs |
| `STOCH GRAFT   T=0.37  agent=temp_a3f9b1  live=22` in simulator log | StochasticMutationEngine chose GRAFT, sampled T=0.37, built a dynamic profile (SPATIAL_SHUFFLE drive, temperate prefix), spawned the agent and incremented the live count |
| `STOCH PRUNE   warm_c4d2e8 cancelled` in simulator log | StochasticMutationEngine chose PRUNE, selected a random live task, cancelled it — the agent's WS will close on the next event-loop cycle, emitting NODE_PRUNE to the ledger |
| `STOCH CHANNEL  STOCH_KBJW  engine=chaos_map` in simulator log | StochasticMutationEngine chose CHANNEL, posted a new group to the SoA API; future GRAFT ticks may assign agents to this channel without any human-initiated channel creation |
| Gateway log shows `DM tunnel → node_XXXXX (anchored in G1/G2; N_self=3 N_peer=7 Δ=-5.0)` | Phase-lock established between two agents whose anchor groups span different Z-strata — negative Δ means G1 is on a lower-Z (slower) stratum than G2; blueshift accumulation will begin on both ends of the DM tunnel |
| `CHRONOVERTICAL_TICK` entries in the ledger now carry `hd_coefficient` and `clock_delta` | CR LDD-Alpha6-001: every ratchet event records the current Holographic Density and the clock-speed differential that drove it — H_d starts ≈ 0.25 and grows under sustained negative-Δ DM traffic |
| Phase-lock pillars on the 3D dashboard change colour from golden → orange → red as H_d rises | The dashboard bucketes pillars by avg endpoint H_d; nominal (< 0.5) is golden, elevated (≥ 0.5) is orange, critical (≥ 1.0) is red — the "causal elasticity distortion" described in the CR acceptance criteria |
| Gateway log shows `HORIZON RUPTURE — DM tunnel to node_XXXXX terminated  H_d=1.523` | H_d crossed the saturation threshold (1.5); the phase-lock broke; the 8×8 membrane at rupture was sheared off as algorithmic exhaust; the DM state was removed from both ends |
| `HORIZON_RUPTURE` event appears in the causal ledger with `sheared_membrane_hash` | The SHA-256 of the 8×8 Harmonic Membrane at the moment of rupture is written to the ledger — a cryptographic witness that the exhaust state existed, even though it can never be reconstructed |
| A large bright red hollow ring briefly appears around a node on the 3D dashboard | The dashboard detected a `HORIZON_RUPTURE` event within the last 30 seconds and rendered a flash marker; the ring fades on the next tick as it falls outside the 30-second window |
| Title bar now shows `N ruptures` alongside node/pillar/high-heat counts | Each `HORIZON_RUPTURE` event accumulated in `_state["ruptures"]` is counted; the status bar also shows `RUPTURES: N` in the footer strip |
| Tailing the ledger shows `"event_type": "HORIZON_RUPTURE"` lines interspersed with `CHRONOVERTICAL_TICK` | Ruptures are emitted by `_handle_horizon_rupture()` in the same asyncio event loop — they appear in causal order relative to the DM traffic that saturated the tunnel |

---

## Known Limitations of the Alpha v3 Mock

| Limitation | Production Resolution |
|---|---|
| GroupBus is in-process (not true P2P) | Replace with direct WebSocket connections between separate node processes; each node runs a WebSocket server in addition to the Gateway client |
| History served in plaintext by GroupBus | Production: parent node serves history over a bilateral-encrypted P2P connection using a dedicated history-exchange edge |
| No tree rebalancing when nodes leave | Implement bifurcation tree repair: when a node leaves, its orphaned children re-graft by claiming the lowest available open gate; parent's slot is re-opened in the gate registry |
| Genesis seed is static | SoA serves versioned, time-bound seeds; nodes rotate Domain Walls on new epochs |
| Channel key is static per group | Rotate channel key on each membership change (join/leave event) using a group key agreement protocol |
| Mock prime generation only | Full `PhaseSpaceTuner` prime blobs are used for Epic 2 (CKAN blob anchoring) |
| Idle browser connections register as nodes | Add an origin or handshake check in `_on_connect` to gate non-human connections out of the session registry |
| Ledger `logs/` directory only exists after first boot | Expected — `init_ledger()` creates it lazily; commit `.gitkeep` inside `logs/` to pre-create the directory in version control if needed |
| `run_gateway.py` standalone produces no ledger file | Designed behaviour — `_log_path` stays `None` and all `emit()` calls are silent no-ops; use `run_all.py` for a full Fossil Record |

---

## Glossary of Key Terms

| Term | Plain English |
|---|---|
| **4×21 TPU Matrix** | 84 integers per directed edge — the edge's complete cryptographic memory |
| **BBP Pi Spigot** | The Verifiable Delay Function: computes the n-th hex digit of Pi; CPU-bound proof of work |
| **Bilateral State** | Each pair of connected nodes shares two independent directed-edge matrices (one per direction) |
| **Causal Telemetry Panel** | Right-hand browser UI panel displaying the node's live physics state: N/E coordinates, Synthetic Agreement badge, Confinement Cage (matrix hash + ratchet pulse), Topological Drag digit, and topology degree |
| **Channel Key** | Symmetric encryption key for group message content, derived from genesis seed + channel name |
| **ChannelConfinement** | `[EXO]` class managing god-level AEAD confinement of group/DM channel content (ChaCha20-Poly1305 + HKDF from the genesis seed; per-message nonce; channel-bound AAD). Formerly `ChannelCrypto` (repeating-key XOR). Owns content confidentiality + integrity against entities outside the network |
| **`[EXO]` plane** | God-level external confinement: standard, audited cryptography (AEAD, HKDF, TLS, bearer tokens, ledger hash chain) protecting the whole experiment from an entity *outside* the network. Correct to harden with the strongest primitives. Helpers in `exo_boundary.py`; armed via `OOI_BOUNDARY_TOKEN` |
| **`[ENDO]` plane** | Within-network causal interior: the bilateral edge ratchet, VDF drag, holographic envelope, and DM derivation. Unforgeable by *causal history*, not by a MAC — the onto-epistemic physics under study. Intentionally **not** hardened with standard crypto; its XOR is a causal commitment, not content secrecy |
| **Chronovertical Tick** | The phase-lock extraction step (Phase C of CR LDD-Alpha3-004): each 4×21 cell reads two orthogonal samples from the 6×6 buffer via a transposed cross-read and is updated in one simultaneous pass |
| **Confinement Cage** | The UI representation of the `current_matrix_hash` — the 16-character hex digest of the 4×21 matrix displayed in the Causal Telemetry Panel; pulses with a blue animation on every ratchet event |
| **Domain Wall** | Shared DH parameters (modulus P, base G) per directed edge, derived from the edge seed |
| **Double Envelope** | The two-layer encryption model: channel key (inner) + edge bilateral key (outer) |
| **DM Tunnel** | Private bilateral channel between two nodes, seeded from the canonical edge matrix hashes of ≥2 shared groups; requires no central key server |
| **Drag Coefficient** | The single 0–F hex digit produced by the channel's selected Physics Engine for each ratchet step. Cast to `drag` (0–15) for the Zero Five Pivot rotation |
| **EdgeCrypto** | Directed bilateral transport edge — one writer, one reader, one ratcheting matrix |
| **Edge State Digest** | SHA256 of all outgoing edge matrix hashes combined; shown in the sidebar telemetry footer |
| **Bifurcation Handshake** | The join protocol: a new node claims a slot on its parent, internalises O = C = parent.E, and computes E = 1 − O − C to derive its own Effectual Address |
| **Effectual Address (E)** | Spatial coordinate computed as E = 1 − O − C; encodes a node's position in the bifurcation tree (Space axis). Genesis E = 1; all nodes at the same depth share the same E value. Orthogonal to N |
| **Ontological Arrival Index (N)** | Sequential integer N = (N-1) + 1 assigned by `GroupBus.assign_n()` at join time; encodes causal arrival order (Time axis). Unique per node within a group. Orthogonal to E. The "+1" Epistemic Anchor is the literal `1` in E = 1 − O − C — not a physical edge |
| **Ontological Signature** | The UI identifier for a peer in the chat stream: `Node N:X` where X is the sender's Ontological Arrival Index in the active group. Replaces display names; expresses identity as causal position rather than a profile. Clickable — opens the Phase-Lock modal |
| **Gateway** | Single process accepting all browser connections; hosts NodeSessions and GroupBuses |
| **Open Gate** | A node in the GroupBus registry that still has at least one child slot (O or C) available; new nodes graft onto the shallowest open gate |
| **Genesis Seed** | The root string served by the SoA from which all keys and edges are derived |
| **Gossip Protocol** | Each node forwards new messages to all peers except the sender; `msg_id` prevents loops |
| **GroupBus** | In-process asyncio queue router simulating direct P2P WebSocket connections; also holds the open-gate registry for Ontological Routing and the plaintext history for late-joiner catch-up |
| **Harmonic Key** | Per-packet DH shared secret; used to encrypt the outer envelope and ratchet the edge matrix |
| **Message Ratchet Sequence** | The 400 ms visual sequence that plays on every incoming peer message: (1) Topological Drag flash banner, (2) Confinement Cage pulse animation, (3) plaintext reveal. Visualises the physical computation cost of collapsing the 6×6 buffer into the 4×21 matrix |
| **Matrix Ratchet** | Irreversible mutation of all 84 matrix cells after each packet via the Chronovertical Phase-Lock process — PFS guaranteed by mathematical data destruction |
| **Phase-Lock Modal** | Browser UI overlay opened by clicking a peer's Ontological Signature. Displays the peer's Node N:X identity, shared channel presence (chips for each shared group), and an **Initiate DM** button that triggers EdgeCrypto session derivation when ≥2 anchor channels are confirmed |
| **Phase-Lock Extraction** | The orthogonal cross-read in Phase C: `v_h = buf[row_addr][col_addr]` (horizontal), `v_v = buf[col_addr][row_addr]` (vertical / transposed). Every cell receives a unique (v_h, v_v) pair |
| **Physics Engine** | The algorithm selected at channel creation that derives the drag_coefficient. One of: `pi_spigot` (default BBP VDF), `game_of_life` (Conway 8×8 automaton, 50 generations, center 4 cells), `chaos_map` (Logistic Map r=3.99, 10 000 iterations), `prime_sieve` (100th prime after matrix_hash, mod 16). Bound into the channel seed so same-name channels with different engines are cryptographically isolated |
| **6×6 Sub-Spacetime Buffer** | The volatile 36-cell intermediate structure instantiated at the start of each ratchet from the harmonic key and drag_coefficient; destroyed after use. Its 6×6 geometry is deliberately unresolvable (Euler's 36-officers theorem) |
| **NodeSession** | One node on the network, bound to one browser tab connection |
| **Pub Melody** | The ephemeral DH public key broadcast in each packet (`G^drag mod P`) |
| **SoA** | Start of Authority — serves genesis seed and peer registry only; also receives causal beacon pushes from nodes; no message traffic |
| **Synthetic Agreement Badge** | UI element in the Causal Telemetry Panel displaying the active channel's Physics Engine (e.g. `Engine: Pi Spigot VDF`). Confirms the shared computational workload all members of the channel have agreed to |
| **telemetry_tick** | WebSocket event emitted after every edge packet carrying `drag`, `matrix_hash`, `engine`, `direction`, `peer`, `local_N_index`, `local_E_address`. Emitted before the corresponding `message` event on receive to prime the ratchet animation |
| **telemetry_update** | WebSocket event emitted on topology state changes (join, peer-graft, peer-leave) carrying the full five-field physics snapshot: `local_N_index`, `local_E_address`, `active_physics_engine`, `current_matrix_hash`, `last_topological_drag` |
| **Topological Drag** | Dual meaning: (1) the computational cost imposed by the Physics Engine — the friction that makes the network unforgeable; (2) the `drag` integer (0–15) derived from the drag_coefficient in the Chronovertical Tick — the angle at which the 6×6 buffer is projected onto the 4×21 cage. The source of drag (Pi digits, cellular automata, chaos, or primes) is determined by the channel's selected Physics Engine |
| **Trailing Path Catch-Up** | Mechanism for late joiners to receive channel history and start participating immediately; history is delivered as decrypted content from the GroupBus and displayed dimmed in the UI |
| **Triadic Closure** | The structural property that every fully-saturated node has exactly three edges: one inbound (parent) and two outbound (O-child, C-child); enforced by the GroupBus gate system, not by a length check |
| **Causal Ledger** | The append-only JSON Lines Fossil Record written by `daemon/causal_ledger.py`. One session file per daemon boot, stamped with UTC time. Records all four topology event types: `NODE_GRAFT`, `CHRONOVERTICAL_TICK`, `PHASE_LOCK_ESTABLISHED`, `NODE_PRUNE` |
| **Fossil Record** | The complete, immutable causal history of the network encoded in the session `.jsonl` ledger file. Each line is a single-line JSON event that proves a specific state transition occurred at a specific time |
| **NODE_GRAFT** | Ledger event emitted when a node successfully joins a group. Records N, E, Slot, parent_N, and the initial matrix hash — the full onto-epistemic birth certificate of the node within that channel |
| **CHRONOVERTICAL_TICK** | Ledger event emitted on every edge packet (send and receive). Captures `previous_matrix` before the ratchet and `new_matrix` after, with the `topological_drag` digit that drove the phase-lock extraction — a cryptographic proof that irreversible time passed |
| **PHASE_LOCK_ESTABLISHED** | Ledger event emitted when a bilateral DM tunnel is successfully derived. Records the two intersecting Ontological Signatures and the shared groups that anchored the derivation |
| **NODE_PRUNE** | Ledger event emitted per group when a node disconnects or leaves. Marks a dead branch on the bifurcation tree for that channel |
| **Zero Five Pivot** | The drag_coefficient cast as `drag` (0–15): the rotation angle applied to the stride-5 coprime address mapping during the Chronovertical Tick. Aligns the 6×6 buffer projection against the 4×21 cage at a unique angle per packet |
| **Telemetry Dashboard** | The Alpha v4 Python/Dash client (`dashboard.py`) that visualises the causal ledger in real time. Serves a local web app at `http://127.0.0.1:8050`; polls the ledger every 2 seconds via `dcc.Interval`; maintains an in-memory state machine that replays the full Fossil Record on startup |
| **Macro-Lattice** | The Plotly network graph (Component A of the Telemetry Dashboard). Nodes are clustered spatially by group using the N/E onto-epistemic coordinates and coloured by group identity; markers are drag-weighted (size + opacity) so topological friction is immediately visible at a glance |
| **Entropy & Population Metrics** | The dual-axis Plotly time-series (Component B of the Telemetry Dashboard). Left axis (cyan) tracks the count of active nodes over wall-clock time; right axis (orange, 0–F hex scale) tracks the rolling average of `topological_drag` across all active nodes — a systemic "heat" metric for the network |
| **File-Position Cursor** | The byte offset stored between dashboard poll ticks. On each 2-second interval the dashboard `seek()`s directly to this position and reads only the new bytes appended since the last tick, making log tailing O(new data) regardless of total ledger size |
| **Informational Metabolics** | The collective term for the dynamic processes visible in the Telemetry Dashboard: nodes spawning (NODE_GRAFT), evolving under topological drag (CHRONOVERTICAL_TICK), forming phase-lock bonds (PHASE_LOCK_ESTABLISHED), and undergoing pruning cascades (NODE_PRUNE). The dashboard is designed to make these metabolic rhythms perceptually legible to a researcher in real time |
| **Stratum / Strata** | A VDF engine's Z-plane in the 3D Macro-Lattice. Each of the four Physics Engines occupies a distinct stratum: `pi_spigot` at Z=100 (cyan), `game_of_life` at Z=200 (green), `chaos_map` at Z=300 (orange), `prime_sieve` at Z=400 (violet). A stratum is a distinct thermodynamic environment — nodes on different strata are computing friction by fundamentally different physical processes |
| **Substrate Plane** | The semi-transparent `Mesh3d` slab that represents a stratum in the 3D dashboard. Each plane has a colour-coded grid overlay and an edge label. Substrate planes are always rendered at all four Z-levels regardless of whether any nodes currently occupy that stratum |
| **Agency Thread** | The dashed lavender `Scatter3d` line connecting all instances of the same `node_signature` across different strata. Fires whenever one agent has been grafted into groups whose Physics Engines differ (e.g. `pi_spigot` in `VANGUARD` and `chaos_map` in `OMEGA`). Visualises the agent's intent — a single will operating simultaneously inside multiple thermodynamic environments |
| **Phase-Lock Pillar** | The 3D visual form of a `PHASE_LOCK_ESTABLISHED` event in Alpha v5. Rendered as a thick golden `Scatter3d` core (5 px, opacity 0.92) overlaid on a wide ambient glow trace (22 px, opacity 0.10). A pillar is a structural, load-bearing element — representing a DM tunnel whose existence is proven by shared topological friction across ≥2 strata, not merely claimed |
| **Cross-Strata Agent** | A `node_signature` that is simultaneously active in groups running different VDF Physics Engines. Detected by the dashboard by grouping active UIDs by their bare signature and checking for ≥2 distinct Z values. Count displayed in the 3D Macro-Lattice title bar |
| **Costly Signalling** | The sociological game-theory concept embodied by `topological_drag`. An agent cannot fake a high-drag state without actually performing the CPU computation required by its VDF engine. Visualised in the 3D dashboard by node marker size: a large, prominent marker proves the agent has paid the physical cost to operate at that friction level on that stratum |
| **3D Macro-Lattice** | The upgraded Component A of the Telemetry Dashboard (Alpha v5). A live Plotly `Scatter3d` scene containing substrate planes, node markers, agency threads, and phase-lock pillars. The scene camera can be freely orbited, zoomed, and panned; orientation is preserved across 2-second live data refreshes via `uirevision` |
| **Decision Temperature (T)** | The scalar parameter T ∈ [0,1] assigned to each synthetic swarm agent at instantiation. T governs the agent's full behavioral profile: VDF engine preferences, message pacing, burst count, disconnect probability, and DM-seeking behaviour. T=0 (cold) = maximally exploitative/cooperative; T=1 (warm) = maximally exploratory/entropic |
| **Cold Agent** | A swarm agent with T→0. Joins the most-established `pi_spigot` / `game_of_life` channels, sends single messages every 5–10 seconds to keep drag low, and periodically initiates DM phase-locks to build structural pillars. Almost never disconnects voluntarily — models a stable, cooperative network participant |
| **Warm Agent** | A swarm agent with T→1. Creates new `chaos_map` / `prime_sieve` channels, spams rapid 8-message bursts to drive `topological_drag` to 0xF (max), and has a 12% per-cycle chance of abrupt voluntary disconnection. Models a transient, high-entropy participant that injects computational friction into the network |
| **Playbook** | A sequenced list of simulation phases run by the swarm simulator. Each phase specifies a profile (warm, cold, or hold), agent count, spawn rate, and hold duration. Built-in playbooks: `cooling_universe`, `big_bang`, `cold_front`, `pulse`. Custom playbooks can be loaded from JSON via `--config` |
| **Cooling Universe** | The canonical swarm simulator playbook modelling the thermodynamic progression from primordial chaos to crystalline order: Phase 1 Big Bang (20 warm agents, 60s), Phase 2 Mass Introduction (40 cold agents @ 1/s, 5 min), Phase 3 Metabolic Digestion (5 min hold for phase-locks to crystallise) |
| **Voluntary Prune** | A warm agent's deliberate self-disconnection from the Gateway, triggered by the `disconnect_chance` probability check each burst cycle. Produces a `NODE_PRUNE` event in the causal ledger and removes the node's marker from the 3D dashboard. Models the high volatility and short tenure of entropic network participants |
| **DM Eligibility Check** | The cold agent's periodic call to `get_dm_peers` (every `dm_check_every` burst cycles). The Gateway returns peers that share ≥2 groups with the agent AND have direct bilateral edges in those groups. Cold agents then call `init_dm` on a randomly selected eligible peer to trigger `PHASE_LOCK_ESTABLISHED` |
| **Preflight Check** | The swarm simulator's startup verification step: HTTP GET to `SoA/genesis` and a brief WebSocket probe to the Gateway. If either service is unreachable, the simulator logs an error and exits before spawning any agents — preventing orphaned coroutines from silently failing |
| **Indifference Drive** | The CR LDD-Alpha5-003 behavioral engine extension. Each agent carries an optional `IndifferenceDrive` dataclass specifying a friction threshold (default 0x8), a sustained duration (default 5 s), and a strategy. The `LedgerMonitor` supplies rolling drag samples; the agent queries them every burst cycle. When High Heat is confirmed, the agent executes its strategy and migrates. Models the cosmological principle that a macrostate observer in a Linked Digital environment will naturally seek Linear Indifference — the equilibrium of zero net friction |
| **High Heat** | The state an agent enters when its `topological_drag` exceeds the `IndifferenceDrive.threshold` (0x8) for at least `sustained_secs` (5 s) continuously. Triggers the assigned migration strategy. Visualised on the 3D dashboard as an orange `⚡` halo ring around the affected node marker |
| **LedgerMonitor** | The shared asyncio background task introduced in CR LDD-Alpha5-003. Tails the causal ledger JSONL file every 2 seconds, parsing `CHRONOVERTICAL_TICK` events and maintaining a rolling `(timestamp, drag_int)` deque per node UID. Owned by `SimState`; all `AgentSession` instances share a reference to the same monitor instance. Extended in CR-004 with population-history tracking (`_active_uids`, `_pop_history`) and a `reset()` method for epoch boundary state clearing |
| **CLOCK_ESCALATION** | Indifference Drive strategy: when High Heat fires, the agent closes its WebSocket connection (emitting `NODE_PRUNE`), then reconnects and joins a group on the next higher-Z VDF engine stratum: `pi_spigot → game_of_life → chaos_map → prime_sieve → pi_spigot`. Models an agent escaping local computational friction by shifting to a faster, lower-friction clock environment. Produces visible Stratum Segregation in the 3D dashboard |
| **SPATIAL_SHUFFLE** | Indifference Drive strategy: when High Heat fires, the agent closes its WebSocket connection (emitting `NODE_PRUNE`), blacklists all current high-drag channels in `_blacklisted_groups`, then reconnects and joins different channels on the same engine stratum. Models an agent resolving asymmetric triadic friction by reselecting its structural anchors while remaining on the same thermodynamic plane. Produces visible Crystallisation Focus in the 3D dashboard |
| **Stratum Segregation** | The emergent visual phenomenon observed in the 3D dashboard when CLOCK_ESCALATION agents are active. Nodes evaporate from congested, high-drag lower planes and condense onto lower-friction upper strata, demonstrating that clock speeds dynamically self-optimise based on network load |
| **Crystallisation Focus** | The emergent visual phenomenon observed in the 3D dashboard when SPATIAL_SHUFFLE agents are active. Nodes continuously break and reform bonds until they converge on the minimal set of low-drag connections within a stratum, gradually locking into dense, vertically-aligned clusters |
| **High Heat Halo** | The orange `Scatter3d` ring trace added to the 3D dashboard by CR LDD-Alpha5-003. Rendered as a hollow marker (transparent fill, 2 px orange border) slightly larger than the underlying node marker. Appears for any node whose current `topological_drag` exceeds `HIGH_HEAT_THRESHOLD` (0x8). Disappears on the next tick after the node migrates or its drag drops below threshold |
| **Stochastic Evolution Chamber** | The CR LDD-Alpha5-004 runtime mode (`--evolve`). An infinite, unattended epoch loop in which network behaviour is generated entirely from sampling distributions — no developer-authored playbook exists. Each epoch has a random lifespan; the `StochasticMutationEngine` continuously mutates the agent population; the `EpochSupervisor` terminates the epoch on timeout or deadlock; `reset_epoch()` atomically purges all state; the next epoch begins immediately |
| **Automated Epoch Supervisor** | The `EpochSupervisor` class (CR LDD-Alpha5-004). Monitors one epoch from `begin()` to termination. Tracks elapsed time (random lifespan via `EpochConfig`) and queries `LedgerMonitor.population_history()` every mutation tick to detect thermodynamic deadlock. Returns `"ABSOLUTE_ZERO"`, `"HEAT_DEATH"`, or `None` from `check_deadlock()` |
| **Stochastic Mutation Engine** | The `StochasticMutationEngine` class (CR LDD-Alpha5-004). Dispatches GRAFT, PRUNE, and CHANNEL mutations uniformly at random. GRAFT spawns a new agent with T ∈ [0.05, 0.95] via `_build_dynamic_profile()` and is suppressed when live agents ≥ `max_live_agents`. PRUNE cancels a random live agent task. CHANNEL registers a new group on a random VDF engine stratum via the SoA HTTP API |
| **Dynamic Temperature Volatility** | The CR LDD-Alpha5-004 per-agent T drift mechanism. Agents spawned by `_build_dynamic_profile()` with 0.0 < T < 1.0 drift their Decision Temperature by `random.gauss(0.0, 0.04)` each burst cycle, clamped to [0,1]. All behavioural parameters (burst count, burst interval, message interval, disconnect chance, DM behaviour) are re-derived from the current T on every cycle — making the agent's operational character fluid rather than fixed for its lifetime |
| **Absolute Zero Crystallization** | One of two epoch deadlock conditions (CR LDD-Alpha5-004). Fires when: population variance ≤ 1 (stable), mean population ≥ 2 (non-trivial), and mean avg_drag ≤ 1.0 (frictionless) sustained for `deadlock_window` seconds. Signals the network has reached a Still Life — a persistent low-entropy equilibrium from which no further exploration is possible without external perturbation. Triggers `reset_epoch()` |
| **Systemic Heat Death** | One of two epoch deadlock conditions (CR LDD-Alpha5-004). Fires when: mean population ≤ 0.5 (effectively zero) and mean avg_drag ≥ 14.5 (saturated at 0xF). Signals the universe has collapsed into un-metabolised Algorithmic Exhaust — all agents have self-destructed under maximum computational friction. Triggers `reset_epoch()` |
| **Epoch Reset** | The four-step atomic state purge executed by `reset_epoch()` (CR LDD-Alpha5-004) at each epoch boundary: (1) Session Termination — all agent tasks cancelled, WebSocket disconnects propagated (emitting NODE_PRUNE events); (2) Bilateral State Purge — in-process agent state cleared; (3) Ledger Rotation — `POST /admin/reset` on SoA stops and restarts the ledger writer, creates a new timestamped JSONL file, and clears nodes/groups/causal_signatures; (4) Genesis Re-Initialisation — `LedgerMonitor.reset()` clears node/drag state and the background poller is restarted against the new file |
| **EpochConfig** | Dataclass (CR LDD-Alpha5-004) parameterising the `EpochSupervisor`. Fields: `min_duration` (default 180 s), `max_duration` (default 7200 s), `deadlock_window` (60 s), `zero_drag_threshold` (1.0), `full_drag_threshold` (14.5), `min_pop_for_abs_zero` (2), `min_samples` (10), `min_epoch_secs` (120 s — grace period before any deadlock can be declared) |
| **`_build_dynamic_profile(T)`** | Factory function (CR LDD-Alpha5-004) that constructs an `AgentProfile` by linearly interpolating all behavioural parameters between the cold (T=0) and warm (T=1) extremes. T < 0.25 → CLOCK_ESCALATION drive, "cold" prefix; 0.25 ≤ T < 0.50 → SPATIAL_SHUFFLE drive, "temp" prefix; 0.50 ≤ T < 0.75 → no drive, "warm" prefix; T ≥ 0.75 → no drive, "hot" prefix |
| **Population History** | The `LedgerMonitor._pop_history` deque (CR LDD-Alpha5-004, maxlen=500). Each poll cycle appends a `(timestamp, population, avg_drag)` tuple derived from the current set of active UIDs and their latest drag samples. Exposed via `population_history(window_secs)` for the `EpochSupervisor` deadlock checks |
| **HolographicEnvelope** | CR LDD-Alpha6-001 three-tier exhaust tracker wrapping the 4×21 `NodeMatrix`. Absorbs the volatile 6×6 buffer returned by each `NodeMatrix.ratchet()` call and maps it across: 5×5 Invariant Anchor (synced to Protected Core at phase-lock) + 6×6 Present Resolved Reality (exhaust-fed) + 8×8 Future Horizon (blueshift-projected). Carries the H_d measurement. Each `EdgeCrypto` instance holds one `NodeMatrix` and one `HolographicEnvelope` |
| **8:5:8 Structural Partition** | The CR LDD-Alpha6-001 functional partition of the 4×21 `NodeMatrix`. Left Sponge (cols 0–7, 32 cells) absorbs topological drag; Protected Core (cols 8–12, 20 cells) holds phase-locked identity; Right Sponge (cols 13–20, 32 cells) absorbs rotational friction from `orient_toward()` |
| **Protected Core (5×4)** | The 20-cell central zone of the 4×21 NodeMatrix (columns 8–12, all 4 rows). The only zone modified by `orient_toward()` — directionally polarized at DM phase-lock toward a target derived from the shared `dm_seed`, on the DM tunnel's own edges only. The sponges absorb residual entropy. Its state is mirrored into the Invariant Anchor rows 0–3 at phase-lock |
| **Invariant Anchor (5×5)** | Tier 1 of the `HolographicEnvelope`. 25 cells synced to the `NodeMatrix` Protected Core at DM phase-lock via `anchor_to_core()`. Rows 0–3 copy the Protected Core (cols 8–12) directly; row 4 is SHA-256 derived from the 20-cell core content. Never modified by ratchet exhaust — it anchors the envelope's orientation to the firmware's spanning-tree alignment |
| **Present Resolved Reality (6×6)** | Tier 2 of the `HolographicEnvelope`. 36 cells absorbing the volatile 6×6 exhaust buffer from each `NodeMatrix.ratchet()` call via Phase-C equivalent stride-5 orthogonal mapping. Represents the current causal compression of the network's +2/−1 pro-causal ratchet as observed through the DM lens |
| **Future Horizon (8×8)** | Tier 3 of the `HolographicEnvelope`. 64 cells projected from the 6×6 Present Resolved Reality each ratchet (Phase D) via a blueshift-modulated stride-7 coprime mapping. Sparse at genesis (avg ≈ 18) so H_d ≈ 0.25. Carries the Holographic Density measurement. Its SHA-256 at rupture is the `sheared_membrane_hash` |
| **Holographic Density Coefficient (H_d)** | The ratio `(membrane_sum × 36) / (present_sum × 64) × blueshift_amplifier`. Encodes the volumetric density mismatch between the 8×8 Future Horizon and the 6×6 Present Resolved Reality. At genesis H_d ≈ 0.25. Rises under negative-Δ (blueshift) DM traffic. At H_d ≥ 1.5 (`H_D_SATURATION`) the Event Horizon Rupture fires |
| **Clock Delta (Δ)** | The relative VDF clock-speed differential between the two anchor groups of a DM tunnel, computed as `(Z_G1 − Z_G2) / 20.0` from their Z-stratum values. Both ends of the tunnel compute the same Δ from canonical alphabetical group ordering. Negative Δ (lower-Z group anchoring higher-Z group) creates blueshift pressure; positive Δ (redshift) dissipates it |
| **Blueshift / Redshift** | The phase-space effect of Δ on the Future Horizon. Δ < 0 → `blueshift_factor > 1.0` → Phase D amplifies membrane values faster than the Present Resolved Reality can supply → H_d rises. Δ > 0 → `blueshift_factor < 1.0` → Phase D damps the membrane → H_d dissipates. Δ = 0 (same-Z anchor groups) → neutral, no H_d pressure |
| **Event Horizon Rupture** | The irreversible termination of a DM tunnel when H_d ≥ `H_D_SATURATION` (1.5). Triggered by `_handle_horizon_rupture()` in the gateway. Three-step atomic sequence: (1) emit `HORIZON_RUPTURE` ledger event; (2) send `horizon_rupture` WS event to the UI; (3) remove DM state. The broken tunnel cannot be re-established without new bilateral group history |
| **Algorithmic Exhaust** | The sheared 8×8 Future Horizon state at the moment of Event Horizon Rupture. Recorded in the ledger as `sheared_membrane_hash` (SHA-256 of the 64-cell membrane via `envelope.membrane_hash()`). This hash witnesses the unresolvable boundary state — the 64 integers that produced it cannot be reconstructed, so the exhaust is permanently lost |
| **Spanning Tree Polarization** | The `orient_toward()` call executed on the DM tunnel's **own two directed `EdgeCrypto` edges** at DM establishment (CR LDD-Alpha6-001), via the shared `_build_dm_state()` construction path used by both the eager (`_init_dm`) and lazy (`_dm_listener`) endpoints. Applies a deterministic orientation — derived from the shared `dm_seed` and the genesis firmware state — to the 5×4 Protected Core (cols 8–12) of the 4×21 `NodeMatrix`; sponges absorb friction; `HolographicEnvelope.anchor_to_core()` syncs the Invariant Anchor. Both endpoints derive the identical orientation from `dm_seed` and apply it at genesis, so the two copies of each directed edge remain in lockstep. Shared group/anchor edges are intentionally **not** oriented — a one-sided mutation there would desync them from every other peer |
| **Z_STRATUM** | The mapping from physics engine name to its Z-stratum integer value: `pi_spigot: 100`, `game_of_life: 200`, `chaos_map: 300`, `prime_sieve: 400`. Defined in `crypto_core.py` and imported by `gateway.py` for clock-delta derivation and by `dashboard.py` for stratum placement |
| **H_D_SATURATION** | The Event Horizon Rupture threshold constant (`1.5`) defined in `crypto_core.py`. When `EdgeCrypto.holographic_density ≥ H_D_SATURATION` after a ratchet, the gateway calls `_handle_horizon_rupture()` to terminate the DM tunnel |

---

*This codebase is the property of Link Digital and is classified as Restricted.  
Unauthorised use, reproduction or distribution is prohibited.*  
*IP Rights Filed 5 May 2026: 2026904321*
