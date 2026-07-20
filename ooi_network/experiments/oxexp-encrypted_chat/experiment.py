"""
Ephemeral Encrypted Chat — "Experiment 02" (CR LDD-Alpha7-003)
==============================================================
Registers the platform's existing real-time encrypted group chat (the `[ENDO]`
gateway mesh + the `client/` chat UI) as a drop-in **experiment type**.

This plugin adds no transport of its own: an `encrypted_chat` genesis allocates a
dedicated channel `EXP::encrypted_chat::{experiment_id}` (see
`experiment_registry`), the SoA registers that channel as a group, and
participants join it through the **unchanged** gateway `join_group` path from a
scope-locked web client served at `/chat`. The chat is *transient and
physics-bound* — content lives only on the mesh (never persisted to the public
ledger); joins/ratchets surface through the existing `NODE_GRAFT` /
`CHRONOVERTICAL_TICK` events.

The only thing that distinguishes this experiment is **where the QR routes**: its
`capture_route()` points at the chat client, not the capture flow. Everything
else (genesis via the `[EXO]` control plane, the Observatory listing, the
context-aware routing QR) is inherited from the platform.
"""

from typing import Any, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec, SettingSpec


class EncryptedChatExperiment(ExperimentBase):
    slug = "encrypted_chat"
    title = "Ephemeral Encrypted Chat"
    description = "Transient, physics-bound encrypted chat tunnel for a live event."
    version = "1.0"
    physics_engine = "pi_spigot"
    total_slots = None   # open-ended — a chat has no fixed slot count / cycle

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        # The mesh is the transport; this schema documents the message shape an
        # observer/relay would validate, not a persistence contract.
        return (
            FieldSpec("text", "str", required=True,
                      description="message body (confined on the [ENDO] mesh)"),
            FieldSpec("timestamp", "str", required=True,
                      description="ISO-8601 send time"),
            FieldSpec("matrix_hash", "str", required=False,
                      description="sender's edge matrix digest at send time"),
        )

    def record_key(self, record: dict) -> Any:
        # Messages are ephemeral; key on (timestamp, text) only to keep the base
        # uniqueness check well-defined if a record is ever passed in.
        return (record.get("timestamp"), record.get("text"))

    def capture_route(self, experiment_id: str) -> str:
        """Route a scanned QR to the scope-locked chat client (not /capture)."""
        return f"/chat?experiment_id={experiment_id}"

    def settings_schema(self) -> Tuple[SettingSpec, ...]:
        """The six Experimenter-configurable knobs (Alpha 9 — the conformance
        example for the access/settings server capability).  Structured knobs are
        decomposed to scalars (D3) so each is independently envelope-boundable.
        Genesis validates + stores all six; the runtime mechanics for the deeper
        ones (causal_windows, decay_coefficient, topological_radius) land in
        follow-up CRs (spec §11)."""
        return (
            # 1. Bounded Catch-Up Depth — wire-now mechanic (truncate join history).
            SettingSpec(
                "history_depth", "int", default=500, bounds={"min": 0, "max": 500},
                description="catch-up messages a late-joiner receives",
                ontological_impact="0 = True Present; lower = tighter Soft Presentism "
                                   "and lower initial topological drag"),
            # 2. Temporal Windowing — genesis-enforced; runtime prune is a follow-up CR.
            SettingSpec(
                "causal_windows", "schedule", default=None,
                description="temporal open/close window (cron expression + GMT offset)",
                ontological_impact="outside the window the QR shrouds; at close an "
                                   "automated NODE_PRUNE collapses the channel",
                participant_visible=True),
            # 3. Metabolic Exhaust Rate — genesis-enforced; decay loop is a follow-up CR.
            SettingSpec(
                "decay_coefficient", "float", default=0.0, bounds={"min": 0.0, "max": 1.0},
                description="rate at which messages fossilize / fade with volume",
                ontological_impact="busy rooms accrue drag on aged messages until they "
                                   "dissolve into unreadable matrix hashes"),
            # 4. Swarm Allowance (agentic_allowance, decomposed) — wire-now clamp on echoes.
            SettingSpec(
                "echo_enabled", "bool", default=True,
                description="agentic_allowance: may a participant project an echo swarm?",
                ontological_impact="the exo-energy of Ontological Echoes; off for a "
                                   "quiet, serious event"),
            SettingSpec(
                "echo_max", "int", default=8, bounds={"min": 0, "max": 8},
                description="agentic_allowance: cap on echo-swarm size",
                ontological_impact="bounds the cryptographic footprint of a summoned swarm"),
            SettingSpec(
                "echo_max_temp", "float", default=1.0, bounds={"min": 0.0, "max": 1.0},
                description="agentic_allowance: max Decision Temperature of echo agents"),
            # 5. Edge Distance Constraints (topological_radius, decomposed) — follow-up CR.
            SettingSpec(
                "require_vdf", "bool", default=False,
                description="topological_radius: require a small VDF solve to join an edge",
                ontological_impact="raises the metabolic cost of presence; deters remote "
                                   "spoofing of causal location"),
            SettingSpec(
                "require_passport", "str", default=None,
                description="topological_radius: slug of a prior experiment whose "
                            "topological passport a joiner must present"),
            # 6. Identity Geometric Masks — wire-now client presentation.
            SettingSpec(
                "identity_shaping", "enum", default="off",
                bounds={"choices": ["off", "geometric", "structural"]},
                description="derive an abstract geometric icon + structural pseudonym "
                            "from the participant's pub_melody / local coordinates",
                ontological_impact="continuity of voice through the window without "
                                   "exposing real-world identifiers",
                participant_visible=True),
        )
