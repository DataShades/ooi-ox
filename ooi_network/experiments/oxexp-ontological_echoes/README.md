# oxexp-ontological_echoes — Ontological Echoes

**Status: Alpha (Experiment 03)** · the first cross-experiment **augmentation**.

## What it is

Not a standalone experiment — a capability that acts *inside* a host experiment's
channel (`kind = "augmentation"`, `augments = ("encrypted_chat",)`). A
participant's emoji becomes an **Agentic Initiation**: a short-lived swarm of echo
nodes joins the host channel and injects themed "pleasantries" whose identities +
content derive deterministically from the author's node signature — geometric
extensions of the author, not random bots.

## The physics (EXO / ENDO)

- **EXO** — the injected swarm is energy/chaos pushed into the channel.
- **ENDO** — a pure metabolic "voice" function (`daemon/swarm_inject.metabolic_voice`)
  reads the author's verified causal signature and gates the amplification:
  `voice = ECHO_BASE · volume^0.75 · proximity(depth) · seniority(N)`, floored
  (sub-unit ⇒ 0 = the gate), clamped to `ECHO_MAX`. **Effectual voice rises with
  earned centrality** (proximity to the genesis origin · seniority · channels
  spanned); peripheral newcomers get none — node centrality becomes the effectual
  capability of nodes.

## Flow

Emoji bar in the chat client → `POST /echo` (dashboard) → SoA
`POST /experiments/{host_id}/echo` computes the voice and, if granted, spawns the
swarm (`daemon/swarm_inject.inject_echoes`, distilled from `swarm_simulator.py`'s
agent core) into the host channel, emitting an `EXPERIMENT_ECHO` ledger event.

Genesis of this slug as a standalone experiment is rejected (`400`) — invoke it via
a host. An Experimenter cap on echoes is on the chat Alpha-2 horizon
(`agentic_allowance`).
