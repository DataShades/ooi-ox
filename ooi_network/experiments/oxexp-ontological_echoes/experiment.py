"""
Ontological Echoes — "Experiment 03" (CR LDD-Alpha7-005)
========================================================
An **augmentation** experiment: it does not run standalone, it acts *inside* a
host experiment's channel. A participant's emoji becomes an *Agentic Initiation* —
a short-lived swarm of echo nodes that join the host channel and inject themed
"pleasantries." The echoes are geometric extensions of the author (their identity
+ content derive from the author's node signature), not random bots.

Physics framing:
  * EXO — the injected swarm is energy/chaos pushed into the channel.
  * ENDO — a metabolic "voice" function (read from the author's verified causal
    history; see `daemon/swarm_inject.metabolic_voice`) decides *how much* a node
    may inject. Effectual voice rises with earned network centrality — the reality
    of node centrality becomes the effectual capability of nodes.

This plugin is pure/stdlib: it declares the cross-reference (`kind="augmentation"`,
`augments=("encrypted_chat",)`) and the emoji → theme table. The transport +
metabolic pump live in `daemon/swarm_inject.py`.
"""

from typing import Any, List, Tuple

from daemon.experiment_base import ExperimentBase, FieldSpec

# Emoji → themed pleasantry pool the echo swarm injects (v1: a small palette).
EMOJI_THEMES: dict = {
    "smile": [
        "good to see you here", "warmth to the channel", "a steady, kind signal",
        "glad we're sharing this moment", "be well, fellow observer",
    ],
    "spark": [
        "a bright idea ripples out", "energy to the lattice", "let's build something",
        "the signal quickens", "momentum, gently",
    ],
    "calm": [
        "settle, breathe, observe", "low drag, clear water", "a quiet, even tone",
        "stillness shared", "no urgency here",
    ],
}
DEFAULT_THEME = EMOJI_THEMES["smile"]


class OntologicalEchoesExperiment(ExperimentBase):
    slug = "ontological_echoes"
    title = "Ontological Echoes"
    description = "Agentic emoji swarm: project an author's intent into a host channel."
    version = "1.0"
    physics_engine = "pi_spigot"
    total_slots = None                  # open-ended capability, no cycle
    kind = "augmentation"               # acts inside a host experiment, never standalone
    augments = ("encrypted_chat",)      # host slugs this capability may augment

    def record_schema(self) -> Tuple[FieldSpec, ...]:
        # An echo "reaction" record (used for validation contract only — the echo
        # transport is the mesh, not stored records).
        return (
            FieldSpec("emoji", "str", required=True, description="the agentic emoji"),
            FieldSpec("author_node_id", "str", required=True,
                      description="the node whose intent is projected"),
        )

    def record_key(self, record: dict) -> Any:
        return (record.get("author_node_id"), record.get("emoji"))

    # ── Emoji → theme ─────────────────────────────────────────────────────────
    def themes(self) -> List[str]:
        return sorted(EMOJI_THEMES)

    def theme_for(self, emoji: str) -> List[str]:
        return EMOJI_THEMES.get((emoji or "").lower(), DEFAULT_THEME)
