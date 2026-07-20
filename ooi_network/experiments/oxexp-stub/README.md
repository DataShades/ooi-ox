# oxexp-stub — Experiment Builder's Template

This folder is the **copy-me reference** for building an OOI experiment. Clone it
to `oxexp-<your-slug>/`, edit `experiment.py`, and the platform discovers it
automatically — no core code changes.

## What an experiment is

An experiment is a small **rules** object (a subclass of `ExperimentBase`, in
`daemon/experiment_base.py`). It declares its data schema, validation, cycle
semantics, and where its QR routes participants. The **platform** owns everything
else — the isolated `GroupCrypto` channel, the `[EXO]` confinement, the causal
ledger, the dashboard/Observatory, and the participant transport. Your plugin
stays pure: import only the standard library + `daemon.experiment_base`.

## Folder layout

```
oxexp-<your-slug>/
  experiment.py     # exactly one ExperimentBase subclass with a unique `slug`
  README.md         # what your experiment is + how to run it
  …                 # (future) any assets/notes your experiment needs
```

Folders are **path-loaded** (the `oxexp-` hyphen is not a valid Python module
name), so you can keep your experiment in its own external git repo and drop the
folder in here. Discovery lives in `experiments/__init__.py`.

## The contract (`ExperimentBase`)

| Member | Required | Purpose |
|---|---|---|
| `slug` | ✅ | canonical id (URLs, ledger, channel seed). Must be unique. |
| `title` / `description` / `version` | — | shown in the Observatory + API |
| `physics_engine` | — | default `[ENDO]` engine (`pi_spigot` \| `game_of_life` \| `chaos_map` \| `prime_sieve`) |
| `total_slots` | — | `None` = open-ended; an int = a fixed cycle (e.g. 1440) |
| `record_schema()` | ✅ | the fields one submitted record carries (`FieldSpec`) |
| `record_key(record)` | ✅ | the slot identity used for uniqueness |
| `validate(record, existing_keys)` | — | add domain rules (call `super().validate(...)` first) |
| `is_cycle_complete(count)` | — | fixed-size cycles complete at `total_slots` by default |
| `next_free_key(existing_keys)` | — | server-assigned slots (default: lowest free int) |
| `on_genesis` / `on_record` / `on_cycle_complete` | — | lifecycle hooks |
| `capture_route(experiment_id)` | — | where a scanned QR routes (default `/capture?experiment_id=…`) |

### Cross-experiment augmentations

Set `kind = "augmentation"` + `augments = ("<host-slug>",)` to build a capability
that acts **inside** another experiment's channel instead of running standalone
(it is never genesis'd alone — it is invoked against a host). See
`oxexp-ontological_echoes/` for a worked example (emoji → echo swarm in a chat).

## Run it

```bash
python ooi_network/run_all.py        # SoA + gateway
# Experimenter genesis (localhost [EXO] control plane):
curl -X POST http://127.0.0.1:8000/admin/experiment/genesis \
     -H 'Content-Type: application/json' -d '{"slug":"stub"}'
curl http://127.0.0.1:8000/experiments            # your experiment is listed
```

The dashboard's Observatory lists it as a tappable launcher and the QR diode flips
to its `capture_route`.

## Conventions

- **Pure rules only** — no network/DB/crypto in the plugin; the platform provides
  those. Keep imports to stdlib + `daemon.experiment_base`.
- **Fail closed** in `validate()` — return `(False, "reason")` rather than raising.
- One `ExperimentBase` subclass per `experiment.py`; the `slug` must be unique
  across all installed experiments.
