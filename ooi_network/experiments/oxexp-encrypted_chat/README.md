# oxexp-encrypted_chat — Ephemeral Encrypted Chat

**Status: Alpha v1** · Experiment 02 on the OOI Alpha 7/8 platform.

## What it is

A **transient, physics-bound** encrypted chat tunnel mapped to a specific physical
or temporal event (a conference talk, a workshop, a room). It is deliberately
*not* a persistent messaging app — it is an ephemeral causal space:

- An **Experimenter** genesises the chat through the `[EXO]` control plane; the
  dashboard renders a context-aware **routing QR**.
- A **Participant** scans the QR, lands on the scope-locked client
  (`/chat?experiment_id=…`), and is injected *only* into that channel — no channel
  discovery, creation, or directory.
- Messages flow over the existing `[ENDO]` gateway mesh and are **ephemeral**:
  content lives only on the mesh, never persisted to the public ledger.
- The **Causal Telemetry Panel** shows each participant their Onto-Epistemic
  coordinates, Topological Drag, Confinement Cage, and Holographic Density — the
  live metabolic cost of their presence.
- On exit, the final matrix hash is sealed to `localStorage` as a lightweight
  **topological passport** (proof of attendance).
- An emoji **echo** (the `ontological_echoes` augmentation) lets a participant
  project intent as a short-lived swarm whose amplification scales with their
  earned network centrality.

When the Experimenter retires the experiment the channel closes; web clients are
left to orphan (richer state management arrives with the native app).

## Use case

Live, in-the-room ephemeral conversation where presence is the point: attendees of
a talk chat for its duration, the record is transient, and the "physics" (drag,
density, echoes) make the cost and shape of participation visible.

## Architecture (current)

No bespoke transport — this experiment registers the existing chat mesh as a
platform experiment type. Genesis allocates the dedicated
`EXP::encrypted_chat::{id}` channel and registers it as a group; the locked client
resolves the channel via `/experiment-info` and joins it with the ordinary gateway
`join_group`. See `experiment.py` (rules) + `client/chat/chat.html` (the client).

---

## Alpha 2 horizon (proposed — not yet implemented)

Settings an Experimenter would establish at genesis to shape the causal space.
Several of these are gated by the access-control hierarchy
(`ooi_network/docs/access-hierarchy-design.md`).

### 1. Bounded Catch-Up Depth — `history_depth`
Override the default 500-message ring buffer down to a strict number (e.g. 5, or 0).
**Ontological impact:** tighter **Soft Presentism** — a late-joiner gets only the
immediate context. `0` is a "True Present": if you weren't in the room when a word
was spoken, your local timeline cannot observe it, drastically lowering initial
topological drag.

### 2. Temporal Windowing & Confinement Schedules — `causal_windows`
A hard temporal window mapped to a GMT offset (e.g. Sundays 09:00–10:00 GMT+10).
**Ontological impact:** outside the window the entry QR drops its routing and
renders a shroud; at the window's close the network runs an automated `NODE_PRUNE`,
collapsing the channel and locking the local matrix state.

### 3. Metabolic Exhaust Rate — `decay_coefficient`
How rapidly messages "fossilize" / fade based on active volume. **Mechanics:**
instead of scrolling, messages decay — in a busy room older messages accrue high
Topological Drag and dissolve into unreadable matrix hashes before vanishing,
forcing focus on the immediate present.

### 4. Swarm Proximity & Resonance Thresholds — `agentic_allowance`
Caps the capacity + cryptographic footprint of the user-initiated emoji swarms
(Ontological Echoes). **Mechanics:** toggle whether intent projection may spawn
external nodes, how long they linger, and their max Decision Temperature — `0` for
a quiet, serious event; high for an energetic keynote.

### 5. Bilateral Edge Distance Constraints — `topological_radius`
A strict metric boundary on who can establish a direct `EdgeCrypto` connection.
**Mechanics:** require the phone to solve a small VDF or present a specific
Topological Passport (from a prior experiment) to join — preventing remote
observers from spoofing location, so only causally-present people link edges.

### 6. Anonymous Identity Geometric Masks — `identity_shaping`
Visual identity rules. **Mechanics:** derive a dynamic abstract geometric icon +
structural pseudonym from the participant's `pub_melody` / local coordinates —
continuity of voice through the window without exposing real-world identifiers.
