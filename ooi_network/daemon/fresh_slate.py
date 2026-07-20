"""
Fresh test slate — sysadmin reset + reinitialize (Alpha 10)
===========================================================
One operation a server administrator runs to get a **100% clean, 100% open**
testing slate: Epoch Reset the control plane, enable + open-grant every available
experiment, then genesis a standard instance of each (in dependency order).

The orchestration is pure and transport-agnostic: it drives the SoA through an
injected ``call(method, path, body=None) -> parsed-json`` (raising on non-2xx).
The CLI (``bin/ooi-fresh-slate.py``) injects an ``httpx``/``urllib`` caller; the
tests inject a FastAPI ``TestClient`` caller.  Stdlib-only.

The slate, and why the order matters:

  1. ``causal_set``           — one instance per requested ALU stage (default
                                differential); ``max_operand`` scales with the stage.
  2. ``causal_history``       — paired to the most-advanced ``causal_set`` id (a clean
                                1:1 GROW->OPERATE lineage), or ``source="all"``; ``fdv`` on +
                                ``decay_coefficient 0.25`` so the Alpha-12 trust layer is live.
  3. ``encrypted_chat``       — defaults.
     ``ontological_echoes``   — an AUGMENTATION (cannot be genesis'd); we fire one
                                emoji echo at the chat host to prove it is wired.  In a
                                fresh mesh the author has no causal signature, so the
                                swarm is correctly gated (granted=False) — a live swarm
                                needs a real participant.
  4. ``holographic_relativity`` — toy and/or substrate edition(s).
  5. ``reconstructed_time``   — defaults.
  6. ``stub``                 — a dev fixture; excluded by default.
"""

from typing import Callable, Dict, Sequence

# max_operand by ALU stage: 1 for binary logic, higher for quantitative mass (Stage 2+).
_ALU_MAX_OPERAND = {"logic": 1, "arithmetic": 8, "differential": 8,
                    "indifferential": 8, "max_surprise": 8}

_HOLO_MODES = {"both": ["toy", "substrate"], "toy": ["toy"], "substrate": ["substrate"]}

Call = Callable[..., object]   # call(method, path, body=None) -> parsed json (raises on non-2xx)


def build_slate(call: Call, *, reset: bool = True, holo: str = "both",
                alu_stages: Sequence[str] = ("differential",),
                history_source: str = "paired", include_stub: bool = False,
                fire_echo: bool = True) -> Dict:
    """Reset (optional) + enable/open-grant all + genesis the standard slate.  Returns
    a JSON-able summary (reset note, opened slugs, genesis'd instances, echo probe)."""
    summary: Dict = {"reset": None, "opened": [], "genesis": [], "echo": None, "notes": []}

    # 1. Epoch Reset — control plane only (secrets + root_seed preserved).
    if reset:
        call("POST", "/admin/reset")
        summary["reset"] = "epoch reset (experiments + grants + snapshot cleared; secrets/root_seed kept)"

    # 2. Enable + grant every knob "open" for each available experiment.
    for m in call("GET", "/experiments/available"):
        slug = m["slug"]
        call("POST", f"/admin/experiments/{slug}/enable")
        grants = {s["name"]: {"mode": "open"} for s in (m.get("settings") or [])}
        call("PUT", f"/admin/experiments/{slug}/grants", {"grants": grants})
        summary["opened"].append({"slug": slug, "knobs": len(grants)})

    def genesis(slug: str, settings: Dict) -> str:
        r = call("POST", "/admin/experiment/genesis", {"slug": slug, "settings": settings})
        summary["genesis"].append({"slug": slug, "experiment_id": r["experiment_id"],
                                   "capture_route": r.get("capture_route"), "settings": settings})
        return r["experiment_id"]

    # 3. Causal ALU — one instance per requested stage (the last = pairing target).
    alu_ids = [genesis("causal_set",
                       {"stage": st, "max_operand": _ALU_MAX_OPERAND.get(st, 8)})
               for st in alu_stages]

    # 4. Causal History — paired to the most-advanced ALU, or accrete all.  fdv on +
    #    decay_coefficient 0.25 (budget 3) so the Alpha-12 trust layer is live on the slate
    #    (the lineage carries verified->degrading->expired + an `accepted` gate; re-ground resets).
    source = alu_ids[-1] if (history_source == "paired" and alu_ids) else "all"
    genesis("causal_history", {"source": source, "fdv": True, "decay_coefficient": 0.25})

    # 5. Encrypted chat (host for the echo augmentation).
    chat_id = genesis("encrypted_chat", {})

    # 6. Ontological Echoes — augmentation: probe the wiring (non-fatal; gated in a fresh mesh).
    if fire_echo:
        try:
            res = call("POST", f"/experiments/{chat_id}/echo",
                       {"emoji": "sparkles", "author_node_id": "slate-probe"})
            summary["echo"] = {"host": chat_id, "granted": res.get("granted"),
                               "echoes": res.get("echoes"), "voice": res.get("voice")}
            if not res.get("granted"):
                summary["notes"].append(
                    "ontological_echoes is wired + correctly gated on the chat host; a live "
                    "swarm needs a real participant (a node with a causal signature)")
        except Exception as exc:  # noqa: BLE001 — the probe must never abort the slate
            summary["notes"].append(f"echo probe skipped: {type(exc).__name__}: {exc}")

    # 7. Holographic Relativity — toy and/or substrate edition(s).
    for mode in _HOLO_MODES.get(holo, _HOLO_MODES["both"]):
        genesis("holographic_relativity", {"mode": mode})

    # 8. Reconstructed Time.
    genesis("reconstructed_time", {})

    # 9. Stub (dev fixture) — excluded unless asked.
    if include_stub:
        genesis("stub", {})

    return summary
