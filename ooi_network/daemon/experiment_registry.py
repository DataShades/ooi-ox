"""
Experiment Runtime Registry — CR LDD-Alpha7-001
===============================================
Turns an experiment *plugin* (the rules — see `experiment_base.py`) into a live
*instance* bound to its own cryptographically isolated channel, and tracks all
active instances for the SoA's `[EXO]` genesis endpoints and the Observatory.

Concurrent isolation (CR §2.3)
------------------------------
Each genesis allocates a unique `experiment_id` and derives a dedicated
per-experiment seed:

    exp_seed = f"{root_seed}::experiment::{experiment_id}"

Both the `[EXO]` `ChannelConfinement` (content) and the dedicated `GroupCrypto`
channel (the `[ENDO]` transport matrix + Domain Wall) are derived from that seed
and the unique channel name `EXP::{slug}::{experiment_id}`.  Because the seed and
the channel identity are unique per instance, two experiments — even of the same
type on the same engine — derive incompatible keys and Domain Walls: a token
minted in one experiment cannot be read in another.  This reuses the platform's
existing per-channel domain derivation rather than inventing a new isolation
mechanism (the same property `tests/test_exo_boundary.py` asserts for groups).

Dependency note
---------------
This is the only new module that imports `crypto_core`, so it is the boundary
between the dependency-light plugin contract and the heavy crypto layer.  The SoA
already depends on `crypto_core` transitively via the gateway, so importing it
here adds nothing new to the SoA's footprint.  The dashboard never imports this
module — it learns about experiments from the causal ledger.
"""

import secrets
from typing import Dict, List, Optional, Tuple

import experiments                      # top-level plugin package (auto-discovery)
from . import engines
from .crypto_core import ChannelConfinement, GroupCrypto


class Experiment:
    """One live experiment instance bound to a dedicated isolated channel.

    Satisfies the `experiment_base.ExperimentInstance` Protocol so the plugin's
    lifecycle hooks can read/mutate it without importing this module.
    """

    def __init__(self, experiment_id: str, plugin, root_seed: str,
                 physics_engine: str, settings: Optional[dict] = None):
        self.experiment_id = experiment_id
        self.plugin = plugin
        self.slug: str = plugin.slug
        self.title: str = plugin.title
        self.physics_engine: str = physics_engine
        self.channel: str = f"EXP::{plugin.slug}::{experiment_id}"
        self.records: Dict = {}             # uniqueness-key -> accepted record
        self._cycle_complete: bool = False
        # Alpha 9: resolved genesis-time settings (Experimenter choices within the
        # server-owner envelope).  Immutable for the life of the instance (D2).
        self.settings: Dict = dict(settings or {})

        # Dedicated, isolated channel derived from a unique per-experiment seed.
        exp_seed = f"{root_seed}::experiment::{experiment_id}"
        # [EXO] content confinement for this experiment's payloads.
        self.confinement = ChannelConfinement(self.channel, exp_seed, physics_engine)
        # Dedicated [ENDO] GroupCrypto channel (its own NodeMatrix + Domain Wall).
        self.group_crypto = GroupCrypto(experiment_id, self.channel, exp_seed,
                                        physics_engine)

    # ── Records ──────────────────────────────────────────────────────────────
    def submit(self, record: dict) -> Tuple[bool, Optional[str]]:
        """Validate and accept one record into its slot.

        Returns `(ok, error)`.  Fires the plugin's `on_record` hook on success
        and `on_cycle_complete` exactly once when the cycle first closes.
        """
        ok, err = self.plugin.validate(record, self.records.keys())
        if not ok:
            return False, err
        self.records[self.plugin.record_key(record)] = record
        self.plugin.on_record(record, self)
        if not self._cycle_complete and self.plugin.is_cycle_complete(len(self.records)):
            self._cycle_complete = True
            self.plugin.on_cycle_complete(self)
        return True, None

    @property
    def cycle_complete(self) -> bool:
        return self._cycle_complete

    @property
    def filled(self) -> int:
        return len(self.records)

    # ── Slot allocation + views (CR LDD-Alpha7-002) ──────────────────────────
    def next_free_minute(self):
        """The next unfilled slot key the server hands a participant, or None."""
        return self.plugin.next_free_key(self.records.keys())

    def minutes_view(self) -> List[dict]:
        """Filled-slot array for the Observatory grid (empty slots inferred client-side)."""
        out = [
            {
                "minute_index": key,
                "state": "filled",
                "image_url": rec.get("image_url"),
                "image_hash": rec.get("image_hash"),
                "timestamp": rec.get("timestamp"),
            }
            for key, rec in self.records.items()
        ]
        out.sort(key=lambda r: (r["minute_index"] is None, r["minute_index"]))
        return out

    def remove(self, minute_index) -> bool:
        """Moderation: free a filled slot. Reopens the cycle if it had completed."""
        try:
            key = int(minute_index)
        except (TypeError, ValueError):
            key = minute_index
        if key in self.records:
            del self.records[key]
            if self._cycle_complete and not self.plugin.is_cycle_complete(len(self.records)):
                self._cycle_complete = False
            return True
        return False

    def capture_route(self) -> str:
        return self.plugin.capture_route(self.experiment_id)

    def public_settings(self) -> Dict:
        """Resolved settings flagged participant_visible — for the PUBLIC manifest (D5)."""
        visible = {s.name for s in self.plugin.settings_schema() if s.participant_visible}
        return {k: v for k, v in self.settings.items() if k in visible}

    def manifest(self, public: bool = False) -> dict:
        """Summary for the API / ledger / Observatory.

        `public=True` exposes only participant-visible settings (D5); the default
        (admin) view returns the full resolved settings.
        """
        total = self.plugin.total_slots
        return {
            "experiment_id": self.experiment_id,
            "slug": self.slug,
            "title": self.title,
            "channel": self.channel,
            "physics_engine": self.physics_engine,
            "capture_route": self.capture_route(),
            "total_slots": total,
            "filled": self.filled,
            "cycle_complete": self._cycle_complete,
            "settings": self.public_settings() if public else dict(self.settings),
            "contrib": self.plugin.contrib_manifest(),
        }


# ---------------------------------------------------------------------------
# Module-level registry — mirrors the SoA's in-memory registries and the
# causal_ledger module-singleton pattern (single-process deployment).
# ---------------------------------------------------------------------------

_by_id: Dict[str, Experiment] = {}


def _new_experiment_id() -> str:
    """A unique `exp_` + 8 hex id (mirrors the gateway's `node_` id style)."""
    while True:
        eid = f"exp_{secrets.token_hex(4)}"
        if eid not in _by_id:
            return eid


def genesis(slug: str, root_seed: str,
            physics_engine: Optional[str] = None,
            settings: Optional[dict] = None,
            envelope=None) -> Experiment:
    """Instantiate the experiment `slug` into a new isolated channel.

    Raises KeyError if the slug is not a registered plugin.  Raises ValueError if
    `settings` violate the plugin's ceiling or the server-owner `envelope` (Alpha 9
    — the SoA maps this to 400).  `envelope is None` (the in-process default) treats
    every knob as open; the SoA passes the slug's envelope so genesis is gated by
    the server-owner's grants.  The physics engine defaults to the plugin's declared
    engine and falls back to the registry default if an unknown engine is requested.
    """
    plugin_cls = experiments.get(slug)
    if plugin_cls is None:
        raise KeyError(slug)
    plugin = plugin_cls()

    engine = physics_engine or plugin.physics_engine
    if not engines.is_valid(engine):
        engine = engines.DEFAULT_ENGINE

    # Alpha 9: resolve + validate genesis-time settings against the server-owner
    # envelope (None => open, the in-process / Phase-A path).  Enablement (409) is
    # checked by the SoA before this call.
    ok, err, resolved = plugin.validate_settings(settings, envelope)
    if not ok:
        raise ValueError(err)
    # Give the plugin instance its resolved settings so lifecycle hooks
    # (is_cycle_complete / on_cycle_complete) are settings-aware (Alpha 9).
    plugin.settings = resolved

    eid = _new_experiment_id()
    exp = Experiment(eid, plugin, root_seed, engine, settings=resolved)
    _by_id[eid] = exp
    plugin.on_genesis(exp)
    return exp


def get(experiment_id: str) -> Optional[Experiment]:
    return _by_id.get(experiment_id)


def active() -> List[Experiment]:
    """All live experiments, newest first by insertion order."""
    return list(_by_id.values())


def retire(experiment_id: str) -> Optional[Experiment]:
    """Remove an experiment from the registry; returns it, or None if unknown."""
    return _by_id.pop(experiment_id, None)


# ── Durable state (Alpha 9) ──────────────────────────────────────────────────
# The SoA snapshots the live registry to disk on every mutation and restores it
# on boot (daemon/state_store.py), so a restart no longer drops live experiments.
# Crypto is NOT persisted — it is re-derived deterministically from the seed +
# experiment_id + engine on restore (identical keys + Domain Wall to the original
# genesis), so only the config + accepted records + cycle flag need storing.

def snapshot() -> List[dict]:
    """Serialisable snapshot of every live experiment, for durable restore.

    Records are stored as a flat list of their values; `restore()` re-keys each
    via the plugin's `record_key`.  Crypto is omitted (re-derived on restore)."""
    return [{
        "experiment_id": e.experiment_id,
        "slug": e.slug,
        "physics_engine": e.physics_engine,
        "settings": e.settings,
        "records": list(e.records.values()),
        "cycle_complete": e.cycle_complete,
    } for e in _by_id.values()]


def restore(snapshots: List[dict], root_seed: str) -> List[Experiment]:
    """Re-instantiate experiments from a `snapshot()` list (durable-state boot).

    Re-derives each instance's crypto from `root_seed` (deterministic — identical
    to the original genesis), reloads its settings + records + cycle flag, and adds
    it to the registry.  A snapshot whose plugin slug is no longer installed is
    skipped.  Does NOT emit ledger events or register gateway channels — the SoA
    orchestrates those on boot.  Returns the experiments actually restored.
    """
    restored: List[Experiment] = []
    for s in snapshots or []:
        eid, slug = s.get("experiment_id"), s.get("slug")
        plugin_cls = experiments.get(slug)
        if not eid or plugin_cls is None:
            continue
        plugin = plugin_cls()
        engine = s.get("physics_engine") or plugin.physics_engine
        if not engines.is_valid(engine):
            engine = engines.DEFAULT_ENGINE
        settings = dict(s.get("settings") or {})
        plugin.settings = settings              # settings-aware lifecycle hooks (Alpha 9)
        exp = Experiment(eid, plugin, root_seed, engine, settings=settings)
        for rec in s.get("records") or []:
            exp.records[plugin.record_key(rec)] = rec
        exp._cycle_complete = bool(s.get("cycle_complete"))
        _by_id[eid] = exp
        restored.append(exp)
    return restored


def reset() -> None:
    """Drop all experiments — used by the SoA epoch reset (`POST /admin/reset`)."""
    _by_id.clear()
