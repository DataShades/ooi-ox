# OOI Network — Wire Protocol Specification

**Protocol version:** 1 &nbsp;·&nbsp; **Status:** Alpha v6 (CR LDD-Alpha6-001)

This document is the authoritative description of every byte that crosses a
process boundary in the OOI network, so that a node could be re-implemented in
another language. It covers three surfaces:

1. **SoA HTTP API** — the bootstrap registry (genesis seed, peers, groups).
2. **Gateway WebSocket protocol** — the live client ⇄ node session.
3. **Bilateral edge-packet format** — the `[ENDO]` transport packet exchanged
   between nodes (in-process via `GroupBus` today; a per-edge ordered stream in
   the production mesh).

Cryptographic plane conventions (`[EXO]` god-level confinement vs `[ENDO]`
within-network causal interior) are defined in the README's *Two Cryptographic
Planes* section and referenced here where relevant.

---

## 1. Conventions

- **Encoding:** every frame and body is **UTF-8 JSON**, one JSON object per
  WebSocket message / HTTP body.
- **Versioning:** the Gateway announces `protocol_version` in its `init` event
  (see §3.2). Bump it on any breaking wire change. A client compares it against
  its own `PROTOCOL_VERSION` and warns on mismatch.
- **Identifiers:** `node_id` is `node_` + 6 hex chars (e.g. `node_a1b2c3`).
  `group` names are upper-cased channel names. `msg_id` is 16 hex chars.
- **Hashes:** SHA-256 throughout. A *matrix hash* is the first 16 hex chars of
  SHA-256 over the firmware cells joined as decimal strings.

### ⚠ Cross-language integer hazard

The edge packet's `pub_melody` is a Diffie-Hellman value up to ~512 bits. The
current demo sends it as a **JSON number** because both ends use Python
arbitrary-precision integers. **Any non-Python implementation must treat it as a
string** — JSON numbers above 2⁵³ lose precision in JavaScript and most other
runtimes. A cross-language deployment should bump `PROTOCOL_VERSION` and encode
`pub_melody` (and any other big integer) as a decimal string. All other numeric
fields (`target_index` 1000–9999, `n`, `e_value`, `depth`, `sender_n`) are small
and safe.

---

## 2. SoA HTTP API (bootstrap)

Base URL: `http://localhost:8000` (dev) — production: `https://…`. The SoA is a
pure bootstrap registry; it never sees message traffic.

`[EXO]` endpoints require a bearer token when the boundary is armed
(`OOI_BOUNDARY_TOKEN` set): send `Authorization: Bearer <token>`; otherwise they
return `401`. See `daemon/exo_boundary.py`.

| Method & path | Body | Response | Notes |
|---|---|---|---|
| `GET /genesis` | — | `{version, seed, issued_at, network}` | **`[EXO]`** root confinement secret |
| `POST /nodes/register` | `{node_id, display_name?, host?, port?, groups?}` | `{status, node_id}` | |
| `GET /nodes?group=NAME` | — | `[node, …]` | `group` filter optional |
| `POST /groups` | `{name, description?, physics_engine?}` | group object | idempotent on `name` |
| `GET /groups/{name}` | — | group object | `404` if unknown |
| `GET /groups` | — | `[group, …]` | |
| `POST /nodes/{id}/causal_signature` | footprint object | `{status, node_id}` | ontological beacon |
| `GET /nodes/{id}/causal_signature` | — | signature object | `404` if none |
| `GET /causal_signatures` | — | `[signature, …]` | |
| `POST /admin/reset` | — | `{status, ledger_file, reset_at}` | **`[EXO]`** purges state + rotates ledger (also clears the experiment registry) |
| `POST /admin/experiment/genesis` | `{slug, physics_engine?}` | experiment object | **`[EXO]`** instantiate an experiment on its own isolated channel (CR LDD-Alpha7-001) |
| `GET /experiments` | — | `[experiment, …]` | live registry of active experiments (Observatory feed) |
| `GET /experiments/available` | — | `[manifest, …]` | installed experiment plugin *types* (not yet instantiated) |
| `GET /experiments/{id}` | — | experiment object | **public** — one experiment's manifest (channel + slug + engine); `404` if unknown/retired. Declared after `/available` so it can't capture that literal (CR LDD-Alpha7-003) |
| `POST /admin/experiment/{id}/retire` | — | `{status, experiment_id, slug}` | **`[EXO]`** tear down a live experiment; `404` if unknown |
| `GET /experiments/{id}/status` | — | `{experiment_id, slug, minute_index, filled, total_slots, cycle_complete}` | **public** — next free slot a participant is handed (CR LDD-Alpha7-002) |
| `POST /experiments/{id}/record` | `{minute_index, image_hash, image_url, timestamp?}` | `{status, minute_index, filled, cycle_complete}` | **public** — bind a capture to a slot; `201` accept / `409` slot filled / `400` invalid / `404` unknown. On the completing record, emits `EXPERIMENT_CYCLE_COMPLETE` + runs CKAN export |
| `GET /experiments/{id}/minutes` | — | `{experiment_id, minutes: [{minute_index, state, image_url, image_hash, timestamp}]}` | **public** — filled-slot feed for the Observatory grid |
| `POST /admin/experiment/{id}/minute/{minute}/remove` | — | `{status, experiment_id, minute_index, filled}` | **`[EXO]`** moderation — clear a filled slot + its image |
| `POST /experiments/{host_id}/echo` | `{author_node_id, emoji}` | `{granted, echoes, voice, …}` | **public** — Ontological Echoes: project an author's intent into the host channel as a metabolic-gated echo swarm; `granted:false` when the author has no effectual voice (CR LDD-Alpha7-005) |

The capture endpoints are **public** (a lower trust class than Experimenter
control) and the SoA is localhost-only, so they are reached only via the
dashboard's public proxy (`/capture`, `/status`, `/submit`,
`/api/cycle/{id}/minutes`); the `[EXO]` boundary token is never used on them.
Images are stored on the filesystem (`daemon/capture_store.py`,
`OOI_CAPTURE_DIR`) — **never** the physics-only ingress anchor — and served at
`/captures/{experiment_id}/{minute:04d}.jpg`. CR LDD-Alpha7-002.

**Encrypted-chat experiment (CR LDD-Alpha7-003).** The `encrypted_chat` type
reuses the existing gateway mesh — no new wire format. A scanned QR routes to the
dashboard-served `/chat?experiment_id=…`; that scope-locked client calls
`GET /experiment-info?experiment_id=…` (dashboard → SoA `GET /experiments/{id}`)
to resolve the experiment's `channel`, then opens the **gateway WebSocket**
(§3) and joins that one channel with the ordinary `join_group` command. In
production the WS is reached at `wss://<host>/ws` (nginx → `127.0.0.1:8765`); in
dev it is `ws://localhost:8765`. Genesis registers the experiment's channel as a
**group** so the gateway's existing engine-policy lookup resolves it. Retirement
deregisters the group; already-connected sockets are left to orphan (web-client
state management is a future native-app concern).

**OaOooa standard protocol page (CR LDD-Alpha7-004).** `GET /o` (dashboard-served)
is the platform's canonical terminal/fallback screen — a tailorable page selected
by `?state=` ∈ `complete | duplicate | closed | dilated | terminated | deprecated
| notfound` (default `notfound`), with optional `experiment_id` (+ `minute`). It
pulls session detail from `GET /experiment-info` and, on `complete`, shows the
sealed image. Experiments route a participant here at the end of a path or when
they leave the causal space: Reconstructed Time redirects on capture
(`complete` / `duplicate`), the chat client on a closed/unknown tunnel
(`closed` / `notfound`), and `/capture` & `/chat` with no `experiment_id`
`302 → /o?state=notfound`.

**group object:** `{name, seed, description, physics_engine, created_at}`
**`physics_engine`** ∈ `pi_spigot | game_of_life | chaos_map | prime_sieve`
(see `daemon/engines.py` — the engine registry is the source of truth).

**experiment object:** `{experiment_id, slug, title, channel, physics_engine,`
`capture_route, total_slots, filled, cycle_complete, kind, augments}`.
`experiment_id` is `exp_` + 8 hex; `channel` is `EXP::{slug}::{experiment_id}`
(a dedicated, cryptographically isolated `GroupCrypto`/`ChannelConfinement`
channel — CR LDD-Alpha7-001 §2.3). `slug` ∈ the installed plugins under
`experiments/` (see `GET /experiments/available`). `genesis` of an unknown slug
returns `404`.

**Cross-experiment reference (CR LDD-Alpha7-005).** `kind` ∈ `standalone |
augmentation`; `augments` lists host slugs an augmentation may act upon. An
**augmentation** (e.g. `ontological_echoes`, which `augments` `encrypted_chat`)
is never genesis'd standalone — `genesis` of one returns `400` — it is invoked
against a host instance via `POST /experiments/{host_id}/echo`. That endpoint
computes the author's **metabolic voice** from their stored causal signature
(interval from the genesis origin = tree depth, arrival seniority = N,
informational volume = channels spanned); effectual voice rises with earned
centrality. When `granted`, a short-lived echo swarm (identities derived from
the author) is injected into the host channel and an `EXPERIMENT_ECHO` ledger
event records the cross-reference + amplification. Reached publicly via the
dashboard `POST /echo` proxy.

---

## 3. Gateway WebSocket protocol

Endpoint: `ws://localhost:8765` (dev) — production: `wss://…` (set
`OOI_TLS_CERT` / `OOI_TLS_KEY` on the gateway). One WebSocket = one node session.

### 3.1 Lifecycle

1. Client opens the socket. The gateway registers the session and sends `init`.
2. Client issues commands (§3.2); the gateway streams events (§3.3).
3. On socket close the gateway tears the session down (emits `NODE_PRUNE` to the
   ledger per group). A reconnecting client receives a **new** `node_id` and must
   re-issue `join_group` for each channel it wants to rejoin.

### 3.2 Client → Gateway commands

Every command is `{"type": "<name>", …}`.

| `type` | Fields | Effect |
|---|---|---|
| `join_group` | `group` | Join/auto-create the channel's `GroupBus`; graft into the bifurcation tree; receive `group_joined` + history. |
| `leave_group` | `group` | Leave; emits `NODE_PRUNE`. |
| `send_message` | `group`, `text` | Encrypt + gossip a channel message. |
| `create_group` | `group`, `description?`, `physics_engine?` | Register the group on the SoA, then auto-join (`group_created` → `join_group`). |
| `get_groups` | — | Request the channel list → `group_list`. |
| `set_display_name` | `name` | Update display name → `display_name_set`. |
| `get_matrix` | `group` | Request this node's send-edge matrix digests → `matrix_state`. |
| `init_dm` | `target_node_id` | Establish a DM tunnel (requires ≥2 shared channels with bilateral edges) → `dm_ready` or `error`. |
| `send_dm` | `target_node_id`, `text` | Send a direct message over the DM tunnel. |
| `get_dm_peers` | — | List DM-eligible peers → `dm_peers`. |
| `ping` | — | → `pong`. |

### 3.3 Gateway → Client events

| `type` | Key fields | When |
|---|---|---|
| `init` | `node_id`, `display_name`, `groups`, **`protocol_version`** | On connect |
| `group_list` | `groups` (SoA group objects) | Reply to `get_groups` |
| `group_created` | `group` (SoA group object) | Reply to `create_group` |
| `group_joined` | `group`, `peers`, `matrix`, `n`, `e_value`, `depth`, `slot`, `physics_engine` | After a join |
| `system` | `group`, `text`, `peers?` | Topology / catch-up notices |
| `message` | `group`, `sender`, `node_id`, `sender_n`, `text`, `timestamp`, `matrix`, `is_history?` | Channel message (own echo, peer, or dimmed history) |
| `telemetry_tick` | `group`, `drag`, `matrix_hash`, `engine`, `direction`, `peer`, `local_N_index`, `local_E_address`, `hd`, `delta` | After every channel edge packet |
| `telemetry_update` | `group`, `local_N_index`, `local_E_address`, `active_physics_engine`, `current_matrix_hash`, `last_topological_drag` | On topology change |
| `matrix_state` | `group`, `edges` (`{"A→B": hash}`) | Reply to `get_matrix` |
| `dm_ready` | `peer_id`, `anchored_in`, `n_self`, `n_peer`, `clock_delta` | DM tunnel established |
| `dm_message` | `peer_id`, `sender`, `text`, `timestamp` | Direct message |
| `dm_telemetry` | `peer_id`, `direction`, `drag`, `matrix_hash`, `hd`, `delta` | After every DM edge packet |
| `dm_peers` | `peers` (`[{peer_id, anchored_in, n_self, n_peer}]`) | Reply to `get_dm_peers` |
| `horizon_rupture` | `peer_id`, `hd_coefficient`, `cause` | DM H_d ≥ 1.5 → tunnel collapse |
| `display_name_set` | `name` | Reply to `set_display_name` |
| `pong` | — | Reply to `ping` |
| `error` | `text` | A command failed |

`telemetry_tick` is emitted **before** the corresponding `message` event on the
receive path, so the UI can prime the ratchet animation before the plaintext.

---

## 4. Bilateral edge-packet format (`[ENDO]`)

This is the transport packet exchanged **between nodes** (one directed edge,
one writer, one reader). In the demo it travels inside a `GroupBus` routing
envelope; in production it travels on a per-edge ordered stream.

**Routing envelopes (in-process today):**
`{"type": "edge_packet", "from": <node_id>, "packet": <edge packet>}` for channel
traffic; `{"type": "dm_packet", "from": <node_id>, "packet": <edge packet>}` for
DMs. `peer_joined` / `peer_left` are in-process topology signals.

**The edge packet:**

```json
{
  "sender":   "node_a1b2c3",
  "receiver": "node_d4e5f6",
  "msg_id":   "9f8e7d6c5b4a3210",
  "pub_melody": 84773…(big int — STRING in cross-language; see §1),
  "target_index": 4271,
  "drag_coefficient": "C",
  "ciphertext": "<base64>"
}
```

| Field | Meaning |
|---|---|
| `sender` / `receiver` | directed edge endpoints |
| `msg_id` | gossip de-dup key (16 hex) |
| `pub_melody` | DH ephemeral public key `G^drag mod P` (big int) |
| `target_index` | matrix-sync token + BBP index (1000–9999); the receiver rejects the packet unless its own `derive_target()` matches |
| `drag_coefficient` | the PoW stamp — one hex digit `0`–`F` from the channel's physics engine |
| `ciphertext` | the `[EXO]` channel token (ChaCha20-Poly1305, base64) XOR-wrapped with the per-packet edge harmonic key |

Two encryption layers are nested: the **inner** `[EXO]` `ChannelConfinement`
token (content confidentiality/integrity vs outsiders) is wrapped by the
**outer** `[ENDO]` edge ratchet (causal authenticity between nodes). See README
*The Two-Layer Cryptographic Protocol*.

---

## 5. Delivery & ordering — the critical interop constraint

The `[ENDO]` ratchet assumes **in-order, lossless, exactly-once** delivery per
directed edge. The sender ratchets on send and the receiver ratchets on receive;
they stay in lockstep **only** if every packet arrives exactly once in send order.

- **Demo:** the in-process `asyncio.Queue` in `GroupBus` provides this for free.
- **Production:** each directed edge MUST use an ordered, reliable, exactly-once
  stream — e.g. a dedicated QUIC stream or an ordered WebSocket per edge.
- **Failure handling (current):** a packet whose `target_index` or
  `drag_coefficient` does not match the receiver's current matrix state is
  **dropped** (logged, not delivered). There is **no resync / skipped-message-key
  recovery** yet, so a single lost or reordered packet permanently desyncs that
  directed edge. Adding a Double-Ratchet-style skipped-key window is the open
  interoperability item (see README *Known Limitations*).
- **Gossip:** a channel message carries one `msg_id`; nodes keep a bounded
  recent-id cache (`SeenCache`, most recent 8192) and drop duplicates. The inner
  `channel_ciphertext` is forwarded **unchanged** across hops — only the outer
  edge wrapper is re-minted per directed edge.

---

## 6. Causal Ledger (out-of-band, read-only)

The SoA writes an append-only JSON-Lines Fossil Record
(`logs/soa_causal_ledger_*.jsonl`); see `daemon/causal_ledger.py`. Each line is a
single JSON event (`NODE_GRAFT`, `CHRONOVERTICAL_TICK`, `PHASE_LOCK_ESTABLISHED`,
`NODE_PRUNE`, `HORIZON_RUPTURE`, the CR LDD-Alpha7-001 platform events
`EXPERIMENT_GENESIS`, `EXPERIMENT_CYCLE_COMPLETE`, `EXPERIMENT_RETIRED`, and the
CR LDD-Alpha7-002 capture events `EXPERIMENT_RECORD`, `EXPERIMENT_RECORD_REMOVED`,
and the CR LDD-Alpha7-005 cross-experiment event `EXPERIMENT_ECHO`)
carrying an `[EXO]` tamper-evident hash chain (`exo_seq`, `exo_prev`, `exo_hash`);
verify with `python -m daemon.causal_ledger verify <file>`. The ledger is a
consumer-facing telemetry stream, not part of the node-to-node protocol.

The experiment events let the dashboard surface the Observatory and drive the
diode without importing the registry:

```json
{"event_type":"EXPERIMENT_GENESIS","experiment_id":"exp_9cf960cb","slug":"reconstructed_time","title":"Reconstructed Time","channel":"EXP::reconstructed_time::exp_9cf960cb","physics_engine":"pi_spigot","capture_route":"/capture?experiment_id=exp_9cf960cb","total_slots":1440}
{"event_type":"EXPERIMENT_RECORD","experiment_id":"exp_9cf960cb","slug":"reconstructed_time","minute_index":0,"image_hash":"<sha256>","image_url":"/captures/exp_9cf960cb/0000.jpg"}
{"event_type":"EXPERIMENT_CYCLE_COMPLETE","experiment_id":"exp_9cf960cb","slug":"reconstructed_time","filled":1440,"total_slots":1440}
{"event_type":"EXPERIMENT_RECORD_REMOVED","experiment_id":"exp_9cf960cb","slug":"reconstructed_time","minute_index":0}
{"event_type":"EXPERIMENT_RETIRED","experiment_id":"exp_9cf960cb","slug":"reconstructed_time"}
```

---

## 7. Holographic Ingress QR payload (`[EXO]`, out-of-band)

The outbound diode (`daemon/ingress.py`, rendered by `dashboard.py`) encodes one
of two payloads, selected by surface `mode` (CR LDD-Alpha7-001):

- **substrate `live`** — the self-contained State-Space Domain Column JSON
  (`{epoch_timestamp, domain_column, resolution_space, vdf_vector}`); not a URL.
- **`experiment`** — a plain **routing URL** string,
  `{OOI_PUBLIC_BASE_URL}/capture?experiment_id=…` (default base
  `https://dev.opendata.ai`), routing a scanned phone to the public capture flow.
- **`intake`** / `expired` / `pruned` — a non-scannable placeholder tile (the
  Intake Gateway invitation, or a shroud); no machine-readable payload.

The diode remains outbound-only — it never accepts optical input. The wire
`PROTOCOL_VERSION` is **unchanged** by this CR (the WebSocket edge-packet format
is untouched; all additions are HTTP endpoints, ledger events, and the QR
payload).

---

*Changes to any wire format above MUST bump `PROTOCOL_VERSION` in both
`daemon/gateway.py` and `client/index.html`.*
