# OaOooa — mobile app development plan (design / planning)

**Status: DESIGN / planning.** The development plan for **OaOooa** — the OOI's Observer‑Experience companion,
a **participant‑scale local node**. It runs the OOI **endo‑dynamics on‑device** (local VDF + a
conformance‑matched crypto core), so a participant can **self‑verify their own causal acts**, with
`dev.opendata.ai` acting as **witness** and `mldata.opendata.ai` as **memory**. Built around **Expo (React
Native) + EAS**, developed on **Windows**, emulated locally, and published to the App Store + Google Play.

Pillar: **OX (Observer Experience)**. Beta: splits to its own repo (`ooi-oaooa`). The app changes **no core
code** — the server `crypto_core` stays frozen; the client carries a *port that provably matches it* (§5).

## 1. What OaOooa is — a participant‑scale node (not a terminal)

The phone does its own work. OaOooa runs **local VDF** and the **crypto‑core endo‑dynamics** locally, so the
participant is a real causal node, not a viewer. It operates in three **referential modes** — the actor's mode
sets how much metabolism they keep vs **offload**, while staying sovereign (the externalities remain *subject*
to the persona's reflective *objective*):

- **self‑referential** — the loop runs entirely on the device; **no offload** (self‑verification).
- **dyadic** — self ↔ **a node**: `dev.opendata.ai`, *or a federated local **domicile/tribe** node* (a family's
  or tribe's own OX); **compute** offloaded to that node's run cycle. Peers connect via the **same
  spanning‑tree dynamics** the dev experiments use (phase‑lock, decay).
- **triadic** — self ↔ node ↔ **memory** (`mldata.opendata.ai`, or another CKAN memory node): **compute *and*
  storage** offloaded, the offloaded state kept verifiable as the actor's own via the **two‑key (code ×
  installation) ratchet** ([grants‑verification‑raci §6](../ooi_network/docs/grants-verification-raci-design.md)).

`dev` is the **witness** (the second‑arrival attestation), `mldata` is the **memory** (the durable record).
Only the **orient** (§2) ever faces the externality; everything else can be self/dyadic/triadic.

**The dyadic dynamic is a phase‑locked diode.** Two nodes enter a **coherent (synthetic) agreement**; each
establishes its ENDO dynamics as a **diode oriented toward the other, open for ingress** — the platform's
existing **DM‑tunnel** pattern (the two bilateral directed edges oriented from a shared seed — the
Spanning‑Tree Polarization). A **witness holds that agreement phase‑locked** (the second‑arrival, "2 locks 1").
What the two then **offload is the *effectual* between them** (their `O + C + E` resolved to 1) by **XOR'ing
state via mutual reciprocity** — the edge‑crypto bilateral ratchet. Because two *triadic* nodes made
*communicable* exchange only the boundary, the **metabolic cost scales at the ¼ power law** (the holographic
`H_d ≈ ¼` / Bekenstein `S = A/4` the core already carries), so the offload is sub‑linear — cheap and sovereign.
The **two‑key ratchet** (above) verifies the *storage* offload (triadic / memory); this phase‑locked diode is
the *effectual / compute* offload (dyadic). Onto‑epistemic grounding: the codebase complement
[`oaooa-loop-and-scale-invariance.md`](../ooi_network/docs/oaooa-loop-and-scale-invariance.md).

Experiments establish **downloadable client plugins** (§7) — the client runs experiment plugins locally,
mirroring the server's `oxexp` pattern, so a participant self‑verifies their causal acts on their own device.

## 2. The OaOooa loop — local/P2P, with one external orient

The OaOooa 6‑bus loop runs **5 ENDO‑EXO steps locally or P2P**; only the **orient** (BUS 3 — "the projected
'4', orientation to externalities") stays **differential and faces the externality** — `dev` (witness) and
`mldata` (memory), bounded by the experiment's terms. This is the **permanent‑externality principle at
participant scale**: the loop never self‑grounds; only the orient reaches out. Everything else — the
phase‑lock, the decay, the radiation — can be local or peer‑to‑peer.

## 3. The framework — Expo (React Native) + EAS

| need | how Expo + EAS meets it |
|---|---|
| **publish to iOS from a Windows laptop (no Mac)** | EAS Build + Submit run on Expo's cloud macOS — needs an Apple Developer account, **not a Mac** |
| **develop + emulate on Windows** | the Android emulator + **Expo Go** (instant reload); a real iPhone via Expo Go |
| **the endo‑dynamics core on device** | an Expo **native module** (Rust/C++ via JSI) for VDF + crypto; JS for the loop logic (§5) |
| **connect to dev as a participant** | native `fetch` / `WebSocket` — raw HTTP **bypasses browser CORS** |
| **one codebase, iOS + Android** | React Native |

The Expo project lives at `ooi_oaooa/app/` during alpha; it splits to `ooi-oaooa` at beta.

## 4. Architecture — witness + memory

A client of the **public boundary**: `https://dev.opendata.ai` (the dashboard) + `wss://dev.opendata.ai/ws`
(the gateway). The SoA stays localhost. A native app makes raw HTTP/WS, so browser CORS does not apply. The
API base is env‑configurable (`10.0.2.2:8050` local‑emulator / dev / prod).

The **orient** uses the existing **witness pattern** (the federation / CX `present → attest → confirm`, one
scale down): the participant presents a local grounding; `dev` witnesses it; `mldata` remembers the sealed
record. The endpoint subset (discovery, capture, chat, `/o`, and the participant‑grounding/witness route) is
the same public surface the web client uses — confirm the exact set when building.

## 5. The endo‑dynamics core on device — a conformance‑matched port (the spine)

**The server `crypto_core` is frozen and is never modified.** For the client to run the endo‑dynamics locally
*and* interoperate (P2P + be witnessed), it needs a **matching** implementation. So the on‑device core is a
**conformance‑tested port**, validated **byte‑exact against the frozen Python core via golden vectors** (the
server emits known‑input → known‑output fixtures; the client must reproduce them). This:

- **honors the freeze** — the server never changes; the client provably *tracks* it;
- **makes a local act verifiable** — `dev` (witness) and peers re‑derive the same result;
- is the gate every later phase depends on.

**Decision — RESOLVED (Steven): a native shared core in Rust → WASM** (the web client + the conformance test)
**+ native** (iOS/Android via an Expo native module). One Rust source, two build targets. The followable
toolchain — install, config, build commands, Windows-first with the iOS native build in the EAS cloud (no Mac)
— is **[`TOOLCHAIN.md`](TOOLCHAIN.md)**. The VDF (BBP‑Pi / `causal_alu` grounding) is the perf-sensitive part;
the loop logic can ride JS, but the core is Rust so the same source feeds native + WASM.

**BUILT — the server‑side half (the conformance‑vector harness).** `ooi_network/daemon/conformance.py` emits
golden input→output vectors for the deterministic, freeze‑safe functions the client localises — the **VDF
grounding** (`federation.present` / `causal_alu`), the **seed‑anchor fold**, and the **CX moment‑seal** — to
[`conformance/vectors.json`](conformance/vectors.json) (17 cases). Run `python -m daemon.conformance
generate|verify`; `tests/test_conformance_vectors.py` re‑runs them as a **determinism regression** (it only
*reads* the frozen core). The client port is *conformant* exactly when it reproduces every vector — the gate
the local‑node phases (B → E) ride on.

## 6. Client‑side experiment plugins

Experiments ship **downloadable plugins** to the client (mirroring `ExperimentBase` / `oxexp`): a plugin
declares the local loop, the record schema, and the **orient terms** (what is witnessed by `dev` / remembered
by `mldata`, and the RACI grant, §9). The participant runs the plugin locally and self‑verifies their causal
acts; the orient publishes the witnessed result. Plugin distribution + signing (so a client trusts a plugin)
is an open item (§13).

## 7. The participant lifecycle — onboarding, addressability, the causal todo

**Onboarding is a chat.** The OaOooa client **starts as a chat** connected to `dev.opendata.ai`. Over that
formal channel the **dev node negotiates** with the user: first to accept the **OOI user agreement**, then to
**assign `todo` items** tied to the **experiments, grants, and genesis parameters** of those experiments.
Acting on a todo **ratchets the participant** within the experiment *and* at the dev node — it makes them
**ontologically addressable**.

**The agreement sets an O/C/E triad** — the participant scale of the core's triadic closure (`E = 1 − O − C`,
the effectual address):

| | the participant agrees… | externality |
|---|---|---|
| **O — observable** | what becomes visible / recorded | `mldata` (memory) |
| **C — communicable** | what flows between the experiments and the client | `dev ↔ client` (the channel) |
| **E — effectual** | the orientation that emerges, *each way* | the participant's **address** (`E = 1 − O − C`) |

Resolving O + C (by acting on todos) yields the **effectual orientation E** between `dev` and the client — the
participant becomes an addressable causal actor, exactly as a node does via triadic closure.

**The causal todo** (the first client plugin, `oaooa-causal-todo`) is the act: a participant **conjectures**
completing a task by a **time measure set via synthetic agreement** with `dev` (not an asserted clock — like
the trust‑decay window). The client **tracks the local conditions** of completion; their **effectual coherence
against their plan becomes causal history on `dev`** (witnessed) and is remembered on `mldata`. A phase‑lock at
participant scale for a *self‑claim*; coherence (did the local outcome match the conjecture, within the agreed
time?) is the measured, witnessed signal.

**Formal chat → emergent gossip.** The negotiated, agreement‑bound **formal chat** sets the channel and the
conditions for **emergent gossip** (the looser peer dynamics, §E). The transition is governed (RACI, §8) by
three maintainer roles: the **`dev` maintainer** (root operator), the **experiment maintainer** — which could
be *democratically representative* personas, an *`opendata.ly`* persona, a *jurisdictional / regulator*
persona, or a *bot* agentic policy enforcer — and the **device owner's causally‑active persona**.

## 8. Participant RACI

Like federation/CX, experiments **grant participants responsibilities (R)**; the participant remains
**accountable (A)** via their onto‑epistemic **effect in public data** that becomes part of the experiment
dynamics, **calibrated against `mldata`**. The Consulted/Informed standings + the decay/brick semantics follow
[`grants-verification-raci-design.md`](../ooi_network/docs/grants-verification-raci-design.md) and
[`causal-actor-iam-design.md`](../ooi_network/docs/causal-actor-iam-design.md), extended to the participant
scale through OaOooa. A participant's coherence (§7) is the public‑data effect their accountability rides on.

The **maintainer council** that grants + governs (the Consulted/Accountable roles, §7) is the **`dev`
maintainer**, the **experiment maintainer** (democratic / `opendata.ly` / regulator / bot), and the
**device‑owner persona** — responsibilities are granted within it; the participant's accountability (A)
persists as their public‑data lineage (it cannot be reset away, per the RACI dissipation model).

## 9. Screens / flows

1. **Passport** — the local node identity + the VDF seed in secure storage (`expo-secure-store`).
2. **Discover / join** — QR scan (`expo-camera`) or browse active experiments; download the client plugin.
3. **Participate** — chat (WS), capture (camera), and **local causal acts** (the causal todo).
4. **Loop status** — local / P2P / witnessed; the orient state (presented → witnessed → remembered).
5. **Terminal states** — the `/o` screens, native.
6. **Telemetry** — the causal "metabolic cost of presence" (N/E, drag, the cage).

## 10. Phased build

- **0 · Validate on web (now, no code):** the existing responsive client against dev in the laptop browser's
  mobile emulation — confirm the participant flows.
- **A · Formal‑chat onboarding (§7):** the Expo shell + passport + a **chat** to dev that runs onboarding — the
  **user agreement**, then **dev‑assigned todos** (tied to experiments / grants / genesis), setting the
  participant's O/C/E; the Windows emulator + Expo Go. *(The stated milestone: emulate + connect + be onboarded
  as a participant.)*
- **B · The local node:** the **conformance‑matched core** (§5) — local VDF + endo‑dynamics, golden‑vector
  tested against the frozen server core. The gate for everything below.
- **C · Local causal acts:** client‑side plugins (§6) + the **causal‑todo** (§7) — local tracking, the orient
  to `dev` (witness) / `mldata` (memory), coherence → causal history.
- **D · Participant RACI (§8):** experiments grant participant responsibilities; accountability via public‑data
  effect, calibrated vs `mldata`.
- **E · P2P:** the spanning‑tree peer mesh (phase‑lock / decay between participant nodes).
- **F · Store publishing:** `eas build` (iOS cloud + Android) + `eas submit`; the Apple/Google accounts; the
  split to `ooi-oaooa`.

## 11. Windows dev environment (concrete)

1. **Node.js LTS** + Git (present). 2. `npx create-expo-app ooi_oaooa/app`. 3. **Android Studio** emulator —
or **Expo Go** on a phone (the only way to test iOS without a Mac). 4. `npx expo start`. 5. Point at
`https://dev.opendata.ai` (or the local dashboard via `10.0.2.2:8050`). 6. Builds/publish: an Expo account →
`eas build -p android` / `-p ios` (cloud) → `eas submit`. **No Mac required** at any step (Expo Go covers iOS
testing; EAS covers iOS building/publishing). The native core (§5) builds via an Expo dev build / EAS.

## 12. Open decisions / next steps

- **The conformance core (§5):** native shared core (Rust/C++ + WASM) vs a TS port — the spine decision.
- **The synthetic‑agreement time measure (§7):** the characteristic + how `dev` and the client agree it (the
  trust‑decay window is the model).
- **P2P transport (§E):** how participant nodes find + phase‑lock with each other off the dev spanning tree.
- **Plugin distribution + signing (§6):** how the client trusts a downloaded experiment plugin.
- **The chat wire protocol (MVP):** terminal vs porting the browser's JS (confirm when building).

**Built:** the **conformance‑vector harness** (`daemon/conformance.py` → `conformance/vectors.json`, §5) — the
server‑side spec the client port must reproduce. **Status:** the **client port is conformant** (`core/` reproduces all 29 vectors — native `cargo test` + WASM)
and the **build targets are green** (wasm-pack; cargo-ndk Android `.so`, 3 ABIs; uniffi Kotlin/Swift bindings —
TOOLCHAIN.md). The **Expo app is scaffolded** (`app/`) and the **node handshake client** runs against
`dev.opendata.ai`: identity + the seed-anchor fold (TS, conformance-checked 11/11) + `GET /federation/root` +
seed-grant + anchor all succeed; **present (the VDF) is native-only**, so in Expo Go the handshake stops at the
grounding step. **Next:** assemble the native uniffi module into a dev build so `present()` runs on-device → the
full anchor (attest → confirm); then the participation surfaces (chat / capture / the causal-todo, §6-7).

This note is planning only; no core code changes. The server stays frozen; the client carries a matched port.
