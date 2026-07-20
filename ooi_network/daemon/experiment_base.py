"""
Experiment Plugin Contract — CR LDD-Alpha7-001
==============================================
`ExperimentBase` is the abstract contract that every drop-in experiment module
(in `ooi_network/experiments/`) implements.  An experiment defines *the rules of
one structured, socio-technical experiment* — its data schema, its validation
rules, its cycle semantics, and its lifecycle hooks — while the platform owns the
transport, isolation, and confinement around it.

Separation of concerns
-----------------------
  ExperimentBase (this file)   — the *rules*: schema, validation, cycle, hooks.
                                 Pure, stateless w.r.t. any one running instance.
  Experiment     (experiment_registry.py) — the *runtime*: a live instance bound
                                 to a dedicated GroupCrypto channel, holding the
                                 accepted records and progress for one genesis.

The base class operates on a running instance passed to its lifecycle hooks
(duck-typed as `ExperimentInstance` below) so it never has to import the
registry — keeping the dependency graph acyclic.

Dependency discipline
---------------------
This module imports **only the standard library** — exactly like
`daemon/engines.py`.  That lets the dashboard, the plugin modules, and the tests
pull the experiment contract without dragging in `cryptography` / `gmpy2`.  The
crypto-bound channel mapping lives in `experiment_registry.py`, which is the only
new module that imports `crypto_core`.

The `[EXO]`/`[ENDO]` planes are untouched by this layer: an experiment is a
participant-facing *application* that rides on top of the platform's existing
channel isolation; it is neither a confinement primitive nor part of the causal
interior.  See the README's *Two Cryptographic Planes* section.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Protocol, Tuple


@dataclass(frozen=True)
class FieldSpec:
    """One field in an experiment's record schema."""
    name: str                 # field key in a submitted record
    kind: str                 # "int" | "str" — the lightweight type tag
    required: bool = True      # must be present for a record to validate
    description: str = ""      # human-friendly note for the manifest / docs


@dataclass(frozen=True)
class SettingSpec:
    """One Experimenter-configurable attribute, declared by a plugin (Alpha 9).

    Parallels `FieldSpec`, but describes a *genesis-time configuration* knob rather
    than a per-record field.  `bounds` is the PLUGIN CEILING — the widest the knob
    can ever be; a server-owner grant envelope may only *narrow* it (Phase B).  See
    docs/experiment-settings-and-grants-design.md.  Stdlib-only, like FieldSpec.
    """
    name: str                                     # genesis-payload key, e.g. "history_depth"
    kind: str                                     # "int"|"float"|"bool"|"str"|"enum"|"schedule"
    default: Any = None                           # value applied when unset / denied
    bounds: dict = field(default_factory=dict)    # ceiling: int/float {min,max}; enum {choices}
    description: str = ""
    ontological_impact: str = ""                  # human note on how it shapes the causal space
    participant_visible: bool = False             # surfaced in the PUBLIC GET /experiments/{id}?


@dataclass
class GrantBound:
    """One knob's server-owner permission, per slug (Alpha 9 Phase B, spec §4).

    mode: "open" (full ceiling) | "bounded" (narrowed `bounds`, MUST be ⊆ ceiling) |
    "locked" (forced to `value`) | "denied" (plugin default applies; not settable).
    Mutable — a server-owner edits it via PUT /admin/experiments/{slug}/grants.
    """
    mode: str = "denied"
    bounds: dict = field(default_factory=dict)
    value: Any = None


@dataclass
class Envelope:
    """A server-owner's enablement + per-knob grants for one experiment slug.

    Deny-by-default (D1): a fresh Envelope is disabled with no grants, so genesis
    is refused and every knob falls back to its plugin default until the
    server-owner enables + grants.  Held in `daemon/grants.py` (the in-SoA registry).
    """
    slug: str
    enabled: bool = False
    grants: Dict[str, "GrantBound"] = field(default_factory=dict)


def _check_setting_value(value: Any, kind: str,
                         bounds: dict) -> Tuple[bool, Optional[str]]:
    """Validate one setting value against its kind and (effective) bounds.

    Returns `(ok, error)`.  `None` is always accepted as the "unset" state (an
    optional knob simply not in effect).  Stdlib-only — no crypto, no registry.
    """
    if value is None:
        return True, None
    if kind == "int":
        try:
            iv = int(value)
        except (TypeError, ValueError):
            return False, "must be an integer"
        lo, hi = bounds.get("min"), bounds.get("max")
        if lo is not None and iv < lo:
            return False, f"below minimum {lo}"
        if hi is not None and iv > hi:
            return False, f"above maximum {hi}"
    elif kind == "float":
        try:
            fv = float(value)
        except (TypeError, ValueError):
            return False, "must be a number"
        lo, hi = bounds.get("min"), bounds.get("max")
        if lo is not None and fv < lo:
            return False, f"below minimum {lo}"
        if hi is not None and fv > hi:
            return False, f"above maximum {hi}"
    elif kind == "bool":
        if not isinstance(value, bool):
            return False, "must be a boolean"
    elif kind == "enum":
        choices = bounds.get("choices", [])
        if value not in choices:
            return False, f"must be one of {choices}"
    elif kind in ("str", "schedule"):
        if not isinstance(value, str):
            return False, "must be a string"
    else:
        return False, f"unknown setting kind '{kind}'"
    return True, None


def _grant_for(envelope: Any, name: str) -> Optional["GrantBound"]:
    """The GrantBound governing `name`.  `None` means *no envelope in force* — the
    caller treats that as fully open (the Phase-A / in-process path).  When an
    envelope IS present, a knob with no explicit grant is denied (D1)."""
    if envelope is None:
        return None
    grants = getattr(envelope, "grants", {}) or {}
    return grants.get(name) or GrantBound(mode="denied")


def _intersect_bounds(ceiling: dict, narrowed: dict) -> dict:
    """Effective bounds = the tighter of the ceiling and a 'bounded' grant.

    `narrowed` is validated ⊆ ceiling when the grant is set (`grants.set_grants`),
    so this is mostly defensive; it still clamps to keep the genesis check honest."""
    eff = dict(ceiling)
    nmin, nmax = narrowed.get("min"), narrowed.get("max")
    if nmin is not None:
        eff["min"] = nmin if ceiling.get("min") is None else max(ceiling["min"], nmin)
    if nmax is not None:
        eff["max"] = nmax if ceiling.get("max") is None else min(ceiling["max"], nmax)
    if "choices" in narrowed:
        eff["choices"] = narrowed["choices"]
    return eff


class ExperimentInstance(Protocol):
    """Structural type of the live runtime object handed to lifecycle hooks.

    The concrete implementation is `experiment_registry.Experiment`.  Declaring
    it as a Protocol here lets `ExperimentBase` reference instance attributes
    without importing the registry (which would create a cycle).
    """
    experiment_id: str
    slug: str
    channel: str
    physics_engine: str
    records: dict             # uniqueness-key -> accepted record


class ExperimentBase(ABC):
    """Abstract contract for a drop-in experiment module.

    Subclasses set the class-level metadata attributes and implement
    `record_schema()` + `record_key()`.  Everything else has a sensible default
    that the 1440-slot "Reconstructed Time" experiment (and simpler experiments)
    can use unchanged or override.
    """

    # ── Metadata (override on the subclass) ──────────────────────────────────
    slug: str = ""                       # canonical id used in URLs, the ledger, seeds
    title: str = ""                      # human-friendly name shown in the Observatory
    description: str = ""                # one-line summary
    version: str = "1.0"
    physics_engine: str = "pi_spigot"    # default engine for the dedicated channel
    # Fixed-size experiments declare their slot count (e.g. 1440 minutes/day);
    # open-ended experiments leave this None (no automatic cycle completion).
    total_slots: Optional[int] = None

    # ── Cross-experiment reference (CR LDD-Alpha7-005) ────────────────────────
    # kind="standalone"  — the normal case: genesis'd into its own channel.
    # kind="augmentation" — a capability that acts *inside* another experiment's
    #   channel rather than running standalone (it is never genesis'd alone; it is
    #   invoked against a host instance).  `augments` lists the host slugs it may
    #   act upon.  Surfaced in manifest() so the platform/Observatory can resolve
    #   which augmentations apply to which hosts.
    kind: str = "standalone"
    augments: Tuple[str, ...] = ()

    # ── Contrib status (docs/contrib-experiments-design.md) ──────────────────
    # Core experiments are contrib=False.  Contributed experiments subclass
    # `daemon.contrib_base.ContribExperimentBase`, which flips this flag and
    # carries the provenance block; `contrib_manifest()` is the uniform hook the
    # manifests call so every listing (Observatory / console / ledger) inherits
    # the status with no per-surface work.
    contrib: bool = False

    def contrib_manifest(self) -> Optional[dict]:
        """Provenance block for contributed experiments; None for core."""
        return None

    # ── Schema ───────────────────────────────────────────────────────────────
    @abstractmethod
    def record_schema(self) -> Tuple[FieldSpec, ...]:
        """Return the ordered field specs for one submitted record."""

    @abstractmethod
    def record_key(self, record: dict) -> Any:
        """Return the uniqueness key (slot identity) for a record.

        Two records with the same key occupy the same slot; the second is a
        duplicate.  For Reconstructed Time this is the `minute_index`.
        """

    # ── Validation (override to add range / domain checks) ───────────────────
    def validate(self, record: dict,
                 existing_keys: Iterable[Any]) -> Tuple[bool, Optional[str]]:
        """Validate one record against the schema and the slots already filled.

        Default rule set:
          * every required field is present,
          * `int` fields parse as integers,
          * the record's slot key is not already taken.
        Returns `(ok, error)` — `error` is None on success.  Subclasses should
        call `super().validate(...)` and then add their own domain rules.
        """
        for spec in self.record_schema():
            if spec.required and record.get(spec.name) is None:
                return False, f"missing required field '{spec.name}'"
            if spec.name in record and spec.kind == "int":
                try:
                    int(record[spec.name])
                except (TypeError, ValueError):
                    return False, f"field '{spec.name}' must be an integer"
        key = self.record_key(record)
        if key in set(existing_keys):
            return False, f"slot {key!r} already filled"
        return True, None

    # ── Settings — genesis-time configuration (Alpha 9) ──────────────────────
    def settings_schema(self) -> Tuple["SettingSpec", ...]:
        """Ordered SettingSpecs an Experimenter may configure at genesis.

        Default: none — an experiment is unconfigurable until it overrides this.
        See docs/experiment-settings-and-grants-design.md.
        """
        return ()

    def default_settings(self) -> dict:
        """Name -> default value for every declared setting."""
        return {s.name: s.default for s in self.settings_schema()}

    def validate_settings(self, provided: Optional[dict],
                          envelope: Any = None) -> Tuple[bool, Optional[str], dict]:
        """Resolve `provided` genesis settings against the ceiling and (when given)
        a server-owner Envelope; return `(ok, error, resolved)` (spec §5).

        `envelope is None` — the in-process / Phase-A path: every knob is *open*
        (validated against the plugin ceiling only).  With an Envelope present, each
        knob is resolved by its GrantBound — open (ceiling), bounded (narrowed),
        locked (forced value), or denied (plugin default; not settable, D1).
        Unknown keys, out-of-bounds values, and overriding a locked/denied knob all
        fail closed (D7).  The enablement check (409) is the caller's (the SoA), not
        here.
        """
        provided = provided or {}
        schema = self.settings_schema()
        names = {s.name for s in schema}
        for key in provided:
            if key not in names:
                return False, f"unknown setting '{key}'", {}
        resolved: dict = {}
        for spec in schema:
            grant = _grant_for(envelope, spec.name)
            if grant is None or grant.mode == "open":
                value = provided.get(spec.name, spec.default)
                ok, err = _check_setting_value(value, spec.kind, spec.bounds)
                if not ok:
                    return False, f"setting '{spec.name}': {err}", {}
                resolved[spec.name] = value
            elif grant.mode == "denied":
                if spec.name in provided:
                    return False, f"setting '{spec.name}' not permitted", {}
                resolved[spec.name] = spec.default
            elif grant.mode == "locked":
                if spec.name in provided and provided[spec.name] != grant.value:
                    return False, f"setting '{spec.name}' is locked", {}
                resolved[spec.name] = grant.value
            else:  # bounded
                value = provided.get(spec.name, spec.default)
                eff = _intersect_bounds(spec.bounds, grant.bounds)
                ok, err = _check_setting_value(value, spec.kind, eff)
                if not ok:
                    return False, f"setting '{spec.name}': {err}", {}
                resolved[spec.name] = value
        return True, None, resolved

    # ── Cycle semantics ──────────────────────────────────────────────────────
    def is_cycle_complete(self, accepted_count: int) -> bool:
        """True once enough unique slots are filled to close the cycle."""
        return self.total_slots is not None and accepted_count >= self.total_slots

    def next_free_key(self, existing_keys: Iterable[Any]) -> Optional[Any]:
        """Default slot allocator for fixed-size, integer-slot experiments.

        Returns the smallest slot index in `[0, total_slots)` not yet filled, or
        None when the experiment is open-ended (`total_slots is None`) or full.
        Reconstructed Time uses this unchanged to hand out the next free minute.
        """
        if self.total_slots is None:
            return None
        used = set(existing_keys)
        for i in range(self.total_slots):
            if i not in used:
                return i
        return None

    # ── Lifecycle hooks (no-ops by default; override as needed) ───────────────
    def on_genesis(self, instance: ExperimentInstance) -> None:
        """Called once when the experiment is instantiated by the Experimenter."""

    def on_record(self, record: dict, instance: ExperimentInstance) -> None:
        """Called after a record has been accepted into a slot."""

    def on_cycle_complete(self, instance: ExperimentInstance) -> None:
        """Called once when `is_cycle_complete` first becomes true."""

    # ── Public routing ───────────────────────────────────────────────────────
    def capture_route(self, experiment_id: str) -> str:
        """Public path a scanned QR routes the participant's smartphone to."""
        return f"/capture?experiment_id={experiment_id}"

    # ── Introspection ────────────────────────────────────────────────────────
    def required_fields(self) -> List[str]:
        return [s.name for s in self.record_schema() if s.required]

    def manifest(self) -> dict:
        """Dependency-light metadata dict for the ledger / API / Observatory."""
        return {
            "slug": self.slug,
            "title": self.title,
            "description": self.description,
            "version": self.version,
            "physics_engine": self.physics_engine,
            "total_slots": self.total_slots,
            "kind": self.kind,
            "augments": list(self.augments),
            "schema": [
                {"name": s.name, "kind": s.kind,
                 "required": s.required, "description": s.description}
                for s in self.record_schema()
            ],
            "settings": [
                {"name": s.name, "kind": s.kind, "default": s.default,
                 "bounds": s.bounds, "description": s.description,
                 "ontological_impact": s.ontological_impact,
                 "participant_visible": s.participant_visible}
                for s in self.settings_schema()
            ],
            "contrib": self.contrib_manifest(),
        }
