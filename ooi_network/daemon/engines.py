"""
Physics Engine Registry — single source of truth for the [ENDO] VDF engines
============================================================================
Every part of the system that needs to know about a physics engine (its
Z-stratum, colour, label, temperature class, or escalation target) reads it
from here.  Previously this metadata was hand-duplicated across crypto_core,
the dashboard, the swarm simulator, and the client — six places that drifted
out of sync.  Now there is one.

Adding a new engine / cellular automaton
----------------------------------------
  1. Write its drag function in `crypto_core.py`
     (e.g. `calculate_my_automaton_drag(matrix_hash) -> "0".."F"`).
  2. Register that function in `crypto_core._DRAG_FUNCS`.
  3. Append ONE `EngineSpec(...)` line to `_SPECS` below.

That is the whole change.  Dispatch, validation, the dashboard strata /
colours / labels, the swarm cold/warm pools, and the CLOCK_ESCALATION ladder
all derive automatically.  (`tests/test_engines.py` fails closed if step 2 and
step 3 ever disagree.)

Dependency discipline
---------------------
This module imports only the standard library, so the Dash dashboard and the
headless swarm can pull the metadata without dragging in `cryptography` or
`gmpy2`.  The heavy drag *functions* stay in `crypto_core` (which owns those
deps); this registry holds only their metadata and ordering.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class EngineSpec:
    """All non-cryptographic metadata for one physics engine."""
    name: str            # canonical id used in seeds, packets, the ledger
    z_stratum: int       # Z-plane in the 3D dashboard + clock-delta derivation
    color: str           # "#rrggbb" stratum colour in the dashboard
    label: str           # substrate-plane edge label in the dashboard
    short: str           # single-glyph badge for the chat client
    temperature: str     # "cold" | "warm" — the swarm behavioural pool
    display: str         # human-friendly name for the client / badges
    substrate: bool = True   # one of the core VDF strata? experiment engines = False


# The order of this list is meaningful: it defines the CLOCK_ESCALATION ladder
# (each engine escalates to the next, wrapping past the end back to the first).
_SPECS: List[EngineSpec] = [
    EngineSpec("pi_spigot",    100, "#00d4ff", "Z=100  ·  pi_spigot  (BBP VDF)",       "π", "cold", "Pi Spigot"),
    EngineSpec("game_of_life", 200, "#22c55e", "Z=200  ·  game_of_life  (Conway CA)",  "⊞", "cold", "Game of Life"),
    EngineSpec("chaos_map",    300, "#ff6b35", "Z=300  ·  chaos_map  (Logistic Map)",  "≈", "warm", "Chaos Map"),
    EngineSpec("prime_sieve",  400, "#a855f7", "Z=400  ·  prime_sieve  (100th Prime)", "℗", "warm", "Prime Sieve"),
    EngineSpec("causal_set",   500, "#e11d48", "Z=500  ·  causal_set  (Causal ALU)",   "⊕", "warm", "Causal ALU", substrate=False),
]

ENGINES: Dict[str, EngineSpec] = {s.name: s for s in _SPECS}
ENGINE_NAMES: Tuple[str, ...] = tuple(s.name for s in _SPECS)
DEFAULT_ENGINE: str = "pi_spigot"   # unknown engine names fall back to this

# ── Derived views — consumers read these instead of maintaining parallel maps ──
Z_STRATUM: Dict[str, int] = {s.name: s.z_stratum for s in _SPECS}
COLORS: Dict[str, str] = {s.name: s.color for s in _SPECS}
LABELS_BY_Z: Dict[int, str] = {s.z_stratum: s.label for s in _SPECS}

# Substrate = the core VDF strata that define the holographic resolution ladder
# (the ingress diode) and the swarm ecosystem.  Experiment engines (e.g. the
# causal_set Causal ALU) are valid dispatch targets and get a dashboard Z-plane,
# but are NOT substrate: they must not redefine the ingress ladder
# (dyadic/triadic/quadratic/quintic is counted over the substrate strata) nor
# become swarm-pool / CLOCK_ESCALATION targets.  test_engines.py pins this set.
SUBSTRATE_ENGINES: Tuple[str, ...] = tuple(s.name for s in _SPECS if s.substrate)

COLD_ENGINES: List[str] = [s.name for s in _SPECS if s.temperature == "cold" and s.substrate]
WARM_ENGINES: List[str] = [s.name for s in _SPECS if s.temperature == "warm" and s.substrate]

# CLOCK_ESCALATION ladder: each substrate engine → the next, wrapping.  Experiment
# engines are excluded — a hot node escalates within the core strata only.
ESCALATION: Dict[str, str] = {
    SUBSTRATE_ENGINES[i]: SUBSTRATE_ENGINES[(i + 1) % len(SUBSTRATE_ENGINES)]
    for i in range(len(SUBSTRATE_ENGINES))
}


def is_valid(name: str) -> bool:
    """True if `name` is a registered engine."""
    return name in ENGINES


def z_of(name: str) -> int:
    """Z-stratum for `name`, falling back to the default engine's stratum."""
    spec = ENGINES.get(name)
    return spec.z_stratum if spec else Z_STRATUM[DEFAULT_ENGINE]
