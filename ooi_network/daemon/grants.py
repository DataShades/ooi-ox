"""
Experiment Grant Registry — Alpha 9, Phase B
============================================
Holds the server-owner's per-slug **enablement** flag and **grant envelope** — the
bounds within which an Experimenter may configure a setting at genesis.  This is
the `[EXO]` control-plane policy store; it sits beside the experiment registry and
mirrors its module-singleton, in-memory, single-process design (durability is the
same deferred decision as the experiment registry — spec §15).

Deny-by-default (D1): a slug is **disabled** with **no grants** until the
server-owner acts, so genesis is refused and every knob falls back to its plugin
default.  Spec: docs/experiment-settings-and-grants-design.md §4.

Dependency discipline
---------------------
Stdlib-only, like `experiment_base` / `engines`.  It manipulates `Envelope` /
`GrantBound` (stdlib dataclasses in `experiment_base`) and reads a plugin's
`settings_schema()` for ceiling validation — it never imports `crypto_core` or
`experiment_registry`, so there is no import cycle.
"""

from typing import Dict, List, Optional, Tuple

import experiments
from .experiment_base import Envelope, GrantBound, SettingSpec, _check_setting_value

# slug -> Envelope.  Populated lazily by the server-owner; absent => deny-by-default.
_envelopes: Dict[str, Envelope] = {}

_MODES = ("open", "bounded", "locked", "denied")


def _ensure(slug: str) -> Envelope:
    env = _envelopes.get(slug)
    if env is None:
        env = Envelope(slug=slug)        # enabled=False, grants={}
        _envelopes[slug] = env
    return env


def envelope_for(slug: str) -> Envelope:
    """The current Envelope for `slug`, or a fresh deny-by-default one if never set."""
    return _envelopes.get(slug) or Envelope(slug=slug)


def is_enabled(slug: str) -> bool:
    return envelope_for(slug).enabled


def set_enabled(slug: str, enabled: bool) -> Envelope:
    """Enable/disable a slug for genesis (E1/E2).  Disabling does NOT retire running
    instances (D6); it only refuses new genesis."""
    env = _ensure(slug)
    env.enabled = enabled
    return env


def _ceiling(slug: str) -> Dict[str, SettingSpec]:
    cls = experiments.get(slug)
    if cls is None:
        raise KeyError(slug)             # SoA maps to 404
    return {s.name: s for s in cls().settings_schema()}


def _bounds_within_ceiling(bounds: dict, spec: SettingSpec) -> Tuple[bool, Optional[str]]:
    """A 'bounded' grant MUST stay inside the plugin ceiling (spec §6, E3)."""
    if spec.kind in ("int", "float"):
        cmin, cmax = spec.bounds.get("min"), spec.bounds.get("max")
        nmin, nmax = bounds.get("min"), bounds.get("max")
        if cmin is not None and nmin is not None and nmin < cmin:
            return False, f"min {nmin} below ceiling {cmin}"
        if cmax is not None and nmax is not None and nmax > cmax:
            return False, f"max {nmax} above ceiling {cmax}"
    elif spec.kind == "enum":
        cchoices = set(spec.bounds.get("choices", []))
        extra = set(bounds.get("choices", [])) - cchoices
        if extra:
            return False, f"choices {sorted(extra)} not in ceiling"
    return True, None


def set_grants(slug: str, grants: dict) -> Tuple[bool, Optional[str], Optional[Envelope]]:
    """Validate + apply a `{name: {mode, bounds?, value?}}` grant map (E3).

    Each GrantBound MUST name a real setting and stay within the plugin ceiling:
    a 'bounded' `bounds` MUST be ⊆ ceiling; a 'locked' `value` MUST satisfy the
    ceiling.  Returns `(ok, error, envelope)`; raises KeyError for an unknown slug
    (the SoA maps that to 404).
    """
    ceiling = _ceiling(slug)
    parsed: Dict[str, GrantBound] = {}
    for name, raw in (grants or {}).items():
        if name not in ceiling:
            return False, f"unknown setting '{name}'", None
        if raw is None:
            raw = {}
        if not isinstance(raw, dict):           # defensive: never AttributeError on a non-object
            return False, f"setting '{name}': grant must be an object {{mode, bounds?, value?}}", None
        mode = raw.get("mode", "denied")
        if mode not in _MODES:
            return False, f"setting '{name}': bad mode '{mode}'", None
        gb = GrantBound(mode=mode, bounds=raw.get("bounds") or {}, value=raw.get("value"))
        spec = ceiling[name]
        if mode == "bounded":
            ok, err = _bounds_within_ceiling(gb.bounds, spec)
            if not ok:
                return False, f"setting '{name}': {err}", None
        elif mode == "locked":
            ok, err = _check_setting_value(gb.value, spec.kind, spec.bounds)
            if not ok:
                return False, f"setting '{name}' locked value {err}", None
        parsed[name] = gb
    env = _ensure(slug)
    env.grants = parsed
    return True, None, env


def envelope_dict(env: Envelope) -> dict:
    """JSON-serialisable view of one envelope (for the API + ledger)."""
    return {
        "slug": env.slug,
        "enabled": env.enabled,
        "grants": {n: {"mode": g.mode, "bounds": g.bounds, "value": g.value}
                   for n, g in env.grants.items()},
    }


def manifest() -> List[dict]:
    """All envelopes (drives GET /admin/grants and both consoles)."""
    return [envelope_dict(e) for e in _envelopes.values()]


# ── Durable state (Alpha 9) ──────────────────────────────────────────────────
# The SoA snapshots this registry to disk on every mutation and restores it on
# boot (daemon/state_store.py), so a restart no longer wipes the server-owner's
# enablement + grants.  This closes the durability open-question (spec §15).

def snapshot() -> Dict[str, dict]:
    """Serialisable view of every envelope (slug -> {enabled, grants}) for durable state."""
    return {slug: envelope_dict(env) for slug, env in _envelopes.items()}


def restore(data: dict) -> None:
    """Rebuild the envelope registry from a `snapshot()` dict (replaces current state)."""
    _envelopes.clear()
    for slug, e in (data or {}).items():
        e = e or {}
        env = Envelope(slug=slug, enabled=bool(e.get("enabled")))
        for name, g in (e.get("grants") or {}).items():
            g = g or {}
            env.grants[name] = GrantBound(mode=g.get("mode", "denied"),
                                          bounds=g.get("bounds") or {}, value=g.get("value"))
        _envelopes[slug] = env


def reset() -> None:
    """Drop all envelopes — used by the SoA epoch reset (`POST /admin/reset`)."""
    _envelopes.clear()
