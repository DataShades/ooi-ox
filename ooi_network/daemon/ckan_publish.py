"""
CKAN Dataset Export — CR LDD-Alpha7-002 (Reconstructed Time) · Alpha 9 (Causal ALU)
===================================================================================
On cycle completion an experiment's state record is exported as an open dataset:
Reconstructed Time → the day's 1440 minute observations; the Causal ALU → the
proof set (each `[EXO]` operation paired with its `sheared_membrane_hash` witness).

Three publish postures, selected by config:

  * **Live CKAN push** — when `OOI_CKAN_URL` + `OOI_CKAN_API_KEY` are set, the
    dataset is upserted (`package_create`, falling back to `package_update`) and the
    manifest JSON is uploaded as a **file resource** (`resource_create`, multipart)
    so the data actually persists and is downloadable.  `OOI_CKAN_ORG` (optional)
    sets the owning organization — most CKAN instances require a dataset to belong
    to one, and most also require a `license` (set via `OOI_CKAN_LICENSE`, default
    `cc-by`).  The API token is sent in the header named by `OOI_CKAN_AUTH_HEADER`
    (default `Authorization`); some instances read it from `X-CKAN-API-Key` instead
    (see `ckan.apikey_header_name`), in which case set that env to `X-CKAN-API-Key`.
  * **Simulated push** (Causal ALU) — absent live config, the proof set is written
    to a dummy CKAN node dir (`OOI_CKAN_DUMMY_DIR`) so the cycle→publish flow is
    observable offline.
  * **Stub** (Reconstructed Time) — the manifest is written to
    `captures/{experiment_id}/dataset.json` and the push skipped.

Never raises — a publish failure must not break cycle completion (the local copy /
dummy-node fallback preserves the data).

Live validation (run on the box once the env is set):
    python -m daemon.ckan_publish --selftest
"""

import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Iterable, Optional, Tuple

from . import capture_store, ckan_config

log = logging.getLogger("ckan_publish")

# Portal URL / org / auth-header / license / role tokens now resolve via ckan_config
# (the single [EXO] config source).  Only the simulated-node dir lives here.
ENV_CKAN_DUMMY_DIR = "OOI_CKAN_DUMMY_DIR"   # simulated CKAN node datastore (offline)
_DEFAULT_DUMMY_DIR = Path(__file__).resolve().parent.parent / "ckan_dummy"


def is_configured() -> bool:
    return ckan_config.is_configured()


# ---------------------------------------------------------------------------
# Manifest assembly
# ---------------------------------------------------------------------------

def build_manifest(experiment_id: str, slug: str,
                   records: Iterable[dict], title: Optional[str] = None) -> dict:
    """Assemble the Reconstructed Time dataset manifest from accepted records."""
    rows = sorted(
        (
            {
                "minute_index": r.get("minute_index"),
                "image_hash": r.get("image_hash"),
                "image_url": r.get("image_url"),
                "timestamp": r.get("timestamp"),
            }
            for r in records
        ),
        key=lambda r: (r["minute_index"] is None, r["minute_index"]),
    )
    return {
        "experiment_id": experiment_id, "slug": slug, "title": title or slug,
        "kind": "reconstructed_time", "generated_at": time.time(),
        "count": len(rows), "records": rows,
    }


def build_proof_manifest(experiment_id: str, slug: str,
                         records: Iterable[dict], title: Optional[str] = None) -> dict:
    """Assemble the Causal ALU proof set: one row per resolved operation."""
    rows = sorted(
        (
            {
                "seq": r.get("seq"),
                "operator": r.get("operator"),
                "operands": r.get("operands"),
                "result": r.get("result"),
                "regime": r.get("regime"),
                "sheared_membrane_hash": r.get("sheared_membrane_hash"),
            }
            for r in records
        ),
        key=lambda r: (r["seq"] is None, r["seq"]),
    )
    return {
        "experiment_id": experiment_id, "slug": slug, "title": title or slug,
        "kind": "causal_alu_proof", "generated_at": time.time(),
        "count": len(rows), "records": rows,
    }


# ---------------------------------------------------------------------------
# Live CKAN push — upsert package + upload the manifest as a file resource
# ---------------------------------------------------------------------------

def _action(client, base: str, headers: dict, action: str,
            json_body=None, data=None, files=None) -> Tuple[bool, dict]:
    """POST one CKAN action; return (success, result_or_error).  CKAN replies 200
    with {success, result|error}."""
    r = client.post(f"{base}/api/3/action/{action}", headers=headers,
                    json=json_body, data=data, files=files)
    try:
        body = r.json()
    except Exception:                                          # noqa: BLE001
        return False, {"http_status": getattr(r, "status_code", None),
                       "text": (getattr(r, "text", "") or "")[:200]}
    if body.get("success"):
        return True, body.get("result") or {}
    return False, body.get("error") or {"http_status": getattr(r, "status_code", None)}


def _is_name_conflict(err) -> bool:
    """True only when `package_create` failed because the dataset name already exists
    (a `name` ValidationError, 'That URL is already in use') — the one case where an
    upsert should retry via `package_update`.  Any OTHER failure (auth, license,
    owner_org, network) must surface, NOT be masked behind a spurious update 'not
    found' (the Alpha-10 unmask fix)."""
    if not isinstance(err, dict):
        return False
    return any("already in use" in str(m).lower() for m in (err.get("name") or []))


def _hint(err) -> str:
    """A short operator hint appended to a surfaced `package_create` failure, pointing
    at the env knob most likely responsible."""
    low = json.dumps(err).lower() if isinstance(err, (dict, list)) else str(err).lower()
    if any(s in low for s in ("not authorized", "access denied", "authorization")):
        return (f"  [hint: token not accepted — many CKANs read the token from "
                f"X-CKAN-API-Key, not Authorization; set {ckan_config.ENV_AUTH_HEADER}, and "
                f"check the role token]")
    if "owner_org" in low or "organization" in low:
        return f"  [hint: check {ckan_config.ENV_ORG} and the token user's org membership]"
    if "license" in low:
        return f"  [hint: set {ckan_config.ENV_LICENSE} to a valid license id (e.g. cc-by)]"
    return ""


def _live_push(name: str, title: str, notes: str, extras: list, payload: dict,
               role: str = ckan_config.PUBLISH_ROLE, replace: bool = False) -> dict:
    """Upsert a CKAN dataset `name` and upload `payload` (a manifest dict) as a JSON
    file resource, authenticating as the given CKAN `role`.  Returns a posted-summary
    dict; raises on hard failure (the caller preserves a local copy).  ``replace=True``
    keeps ONE canonical resource (resource_update the existing one) instead of appending
    a new resource each call (a version trail)."""
    import httpx   # lazy: the stub / simulated / test paths never need it

    base = ckan_config.url()
    if not base:
        raise RuntimeError(f"{ckan_config.ENV_URL} not set")
    _user, token = ckan_config.role_credentials(role)
    if not token:
        raise RuntimeError(f"CKAN role '{role}' has no token configured")
    headers = {ckan_config.auth_header(): token}
    # Send the license under BOTH keys: standard CKAN uses `license_id`, but some
    # custom schemas (e.g. mldata's ckanext-mlcommons) require a field named `license`.
    license_id = ckan_config.license_id()
    pkg = {"name": name, "title": title, "notes": notes,
           "license_id": license_id, "license": license_id, "extras": extras}
    org = ckan_config.org()
    if org:
        pkg["owner_org"] = org

    with httpx.Client(timeout=30.0) as c:
        # 1. Upsert the package.  Create; only on a genuine name-conflict, update.
        #    Every other create failure surfaces with its real CKAN error (+ a hint).
        ok, res = _action(c, base, headers, "package_create", json_body=pkg)
        if not ok:
            if _is_name_conflict(res):
                ok, res = _action(c, base, headers, "package_update", json_body={"id": name, **pkg})
                if not ok:
                    raise RuntimeError(f"package_update failed: {res}")
            else:
                raise RuntimeError(f"package_create failed: {res}{_hint(res)}")
        pkg_id = (res or {}).get("id") or name

        # 2. Upload the manifest JSON as a real file resource (the actual data).  `replace` keeps ONE
        #    canonical resource (resource_update); otherwise append a new resource (a version trail).
        blob = json.dumps(payload, indent=2).encode("utf-8")
        fname = f"{name}.json"
        existing_id = None
        if replace:
            ok_s, shown = _action(c, base, headers, "package_show", json_body={"id": pkg_id})
            if ok_s:
                existing_id = next((r.get("id") for r in (shown.get("resources") or [])
                                    if r.get("name") == fname), None)
        if existing_id:
            ok, res = _action(c, base, headers, "resource_update",
                              data={"id": existing_id, "name": fname,
                                    "format": "JSON", "mimetype": "application/json"},
                              files={"upload": (fname, blob, "application/json")})
        else:
            ok, res = _action(c, base, headers, "resource_create",
                              data={"package_id": pkg_id, "name": fname,
                                    "format": "JSON", "mimetype": "application/json"},
                              files={"upload": (fname, blob, "application/json")})
        if not ok:
            raise RuntimeError(f"resource upsert failed: {res}")

    return {"ckan": "posted", "dataset": name, "dataset_url": f"{base}/dataset/{name}",
            "resource_id": (res or {}).get("id"), "count": payload.get("count")}


# ---------------------------------------------------------------------------
# Simulated push (Causal ALU dummy node)
# ---------------------------------------------------------------------------

def _dummy_node_dir() -> Path:
    # `or` (not a default arg) so an empty-string env var falls back to the default.
    return Path(os.environ.get(ENV_CKAN_DUMMY_DIR) or str(_DEFAULT_DUMMY_DIR))


def _write_dummy(slug: str, experiment_id: str, manifest: dict) -> dict:
    node = _dummy_node_dir()
    pkg_path = node / f"{slug}-{experiment_id}.json"
    try:
        node.mkdir(parents=True, exist_ok=True)
        pkg_path.write_text(json.dumps({"manifest": manifest}, indent=2), encoding="utf-8")
        log.info("[ckan] SIMULATED push -> dummy node %s (%d records)", pkg_path, manifest["count"])
    except OSError as exc:  # noqa: BLE001
        log.error("[ckan] dummy-node write failed %s: %s", pkg_path, exc)
        return {"ckan": "error", "node": str(node), "count": manifest["count"]}
    return {"ckan": "simulated", "node": str(node),
            "package_path": str(pkg_path), "count": manifest["count"]}


# ---------------------------------------------------------------------------
# Public entry points (called from soa/mock_server.py on cycle completion)
# ---------------------------------------------------------------------------

def publish(experiment_id: str, slug: str, records: Iterable[dict],
            title: Optional[str] = None) -> dict:
    """Reconstructed Time: persist dataset.json, then live-push when configured."""
    manifest = build_manifest(experiment_id, slug, records, title)
    path = capture_store.manifest_path(experiment_id)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    except OSError as exc:  # noqa: BLE001
        log.error("[ckan] failed to write manifest %s: %s", path, exc)

    if not is_configured():
        log.info("[ckan] not configured — dataset.json written, push skipped (%d records)",
                 manifest["count"])
        return {"ckan": "stub", "manifest_path": str(path), "count": manifest["count"]}

    try:
        summary = _live_push(
            name=f"reconstructed-time-{experiment_id}".lower(),
            title=manifest["title"],
            notes=f"OOI Reconstructed Time — {manifest['count']} minute observations.",
            extras=[{"key": "experiment_id", "value": experiment_id},
                    {"key": "kind", "value": "reconstructed_time"}],
            payload=manifest)
        log.info("[ckan] published dataset for %s (%d records) -> %s",
                 experiment_id, manifest["count"], summary["dataset_url"])
        return {**summary, "manifest_path": str(path)}
    except Exception as exc:  # noqa: BLE001 — a portal hiccup must not break completion
        log.error("[ckan] publish failed for %s: %s", experiment_id, exc)
        return {"ckan": "error", "manifest_path": str(path),
                "count": manifest["count"], "detail": str(exc)}


def publish_proof(experiment_id: str, slug: str, records: Iterable[dict],
                  title: Optional[str] = None) -> dict:
    """Causal ALU: live-push the proof set when configured (preserving a dummy-node
    copy on failure); otherwise a simulated push to the dummy node.  Never raises."""
    manifest = build_proof_manifest(experiment_id, slug, records, title)

    if is_configured():
        try:
            summary = _live_push(
                name=f"{slug}-{experiment_id}".lower(),
                title=manifest["title"],
                notes=(f"OOI Causal ALU proof set — {manifest['count']} operations; "
                       f"each [EXO] input paired with its sheared_membrane_hash witness."),
                extras=[{"key": "experiment_id", "value": experiment_id},
                        {"key": "kind", "value": "causal_alu_proof"}],
                payload=manifest)
            log.info("[ckan] published ALU proof for %s (%d ops) -> %s",
                     experiment_id, manifest["count"], summary["dataset_url"])
            return summary
        except Exception as exc:  # noqa: BLE001
            log.error("[ckan] live ALU proof push failed for %s: %s — preserving locally",
                      experiment_id, exc)
            fallback = _write_dummy(slug, experiment_id, manifest)
            return {"ckan": "error", "detail": str(exc), "count": manifest["count"],
                    "fallback": fallback}

    return _write_dummy(slug, experiment_id, manifest)


# ---------------------------------------------------------------------------
# Causal History — the honest-topology artifact (oxexp-causal-history, Alpha 10)
# ---------------------------------------------------------------------------

def build_topology_manifest(experiment_id: str, slug: str,
                            records: Iterable[dict], title: Optional[str] = None) -> dict:
    """Assemble the Causal History honest topology: one row per addressed node."""
    rows = sorted(
        (
            {
                "seq": r.get("seq"), "address": r.get("address"),
                "op_ref": r.get("op_ref"), "kind": r.get("kind"),
                "result": r.get("result"), "regime": r.get("regime"),
                "remainder": r.get("remainder"), "prime": r.get("prime"),
                "causal_parents": r.get("causal_parents"),
                "impedance": r.get("impedance"), "witness": r.get("witness"),
                "fdv_status": r.get("fdv_status"),
            }
            for r in records
        ),
        key=lambda r: (r["seq"] is None, r["seq"]),
    )
    return {
        "experiment_id": experiment_id, "slug": slug, "title": title or slug,
        "kind": "causal_history_topology", "generated_at": time.time(),
        "count": len(rows), "records": rows,
    }


def publish_topology(experiment_id: str, slug: str, records: Iterable[dict],
                     title: Optional[str] = None) -> dict:
    """Causal History: publish the addressed honest topology (the externalised,
    verifiable memory) — live-push when configured, else a simulated push to the dummy
    node.  Never raises (a portal hiccup must not break confinement)."""
    manifest = build_topology_manifest(experiment_id, slug, records, title)
    if is_configured():
        try:
            summary = _live_push(
                name=f"{slug}-{experiment_id}".lower(),
                title=manifest["title"],
                notes=(f"OOI Causal History honest topology — {manifest['count']} "
                       f"addressed nodes; each address binds its causal lineage to a "
                       f"proof-of-work witness (Fast-Delta-Verifiable)."),
                extras=[{"key": "experiment_id", "value": experiment_id},
                        {"key": "kind", "value": "causal_history_topology"}],
                payload=manifest)
            log.info("[ckan] published honest topology for %s (%d nodes) -> %s",
                     experiment_id, manifest["count"], summary["dataset_url"])
            return summary
        except Exception as exc:  # noqa: BLE001
            log.error("[ckan] live topology push failed for %s: %s — preserving locally",
                      experiment_id, exc)
            fallback = _write_dummy(slug, experiment_id, manifest)
            return {"ckan": "error", "detail": str(exc), "count": manifest["count"],
                    "fallback": fallback}
    return _write_dummy(slug, experiment_id, manifest)


# ---------------------------------------------------------------------------
# Holographic Relativity III — the rule-space E-band/impedance dataset (oxexp-rule-space)
# ---------------------------------------------------------------------------

def build_contrib_manifest(experiment_id: str, slug: str, rows: Iterable[dict],
                           contributor: str, title: Optional[str] = None,
                           meta: Optional[dict] = None) -> dict:
    """Assemble a CONTRIBUTED experiment's dataset (docs/contrib-experiments-design.md): kind
    `contrib_dataset`, contributor attributed, the canon statement carried on the manifest itself —
    the external record shows the provenance wherever the data lands."""
    rows = list(rows)
    manifest = {
        "experiment_id": experiment_id, "slug": slug, "title": title or slug,
        "kind": "contrib_dataset", "contributor": contributor,
        "canon_statement": "contributed experiment — not part of OOI canon",
        "generated_at": time.time(), "count": len(rows), "rows": rows,
    }
    if meta:
        manifest["parameters"] = meta
    return manifest


def publish_contrib(experiment_id: str, slug: str, rows: Iterable[dict], contributor: str,
                    title: Optional[str] = None, meta: Optional[dict] = None) -> dict:
    """Publish a contributed experiment's dataset — live-push when configured (preserving a
    dummy-node copy on failure); otherwise a simulated push to the dummy node. Never raises."""
    manifest = build_contrib_manifest(experiment_id, slug, rows, contributor, title, meta)
    if is_configured():
        try:
            summary = _live_push(
                name=f"{slug}-{experiment_id}".lower(),
                title=manifest["title"],
                notes=(f"CONTRIBUTED experiment dataset ({contributor}) — not part of OOI canon: "
                       f"{manifest['count']} rows from '{slug}'."),
                extras=[{"key": "experiment_id", "value": experiment_id},
                        {"key": "kind", "value": "contrib_dataset"},
                        {"key": "contributor", "value": contributor}],
                payload=manifest)
            log.info("[ckan] published contrib dataset for %s (%d rows) -> %s",
                     experiment_id, manifest["count"], summary["dataset_url"])
            return summary
        except Exception as exc:  # noqa: BLE001
            log.error("[ckan] live contrib push failed for %s: %s — preserving locally",
                      experiment_id, exc)
            fallback = _write_dummy(slug, experiment_id, manifest)
            return {"ckan": "error", "detail": str(exc), "count": manifest["count"],
                    "fallback": fallback}
    return _write_dummy(slug, experiment_id, manifest)


def build_rule_space_manifest(experiment_id: str, slug: str, rows: Iterable[dict],
                              title: Optional[str] = None,
                              meta: Optional[dict] = None) -> dict:
    """Assemble the Rule Space dataset: one row per elementary rule (the reading, the marginal window,
    the marginal residual E*, the capacity, the impedance Z, the period). Every row re-derives from the
    seed + the budget ladder — compact + reproducible."""
    rows = list(rows)
    manifest = {
        "experiment_id": experiment_id, "slug": slug, "title": title or slug,
        "kind": "rule_space_dataset", "generated_at": time.time(),
        "count": len(rows), "rows": rows,
    }
    if meta:
        manifest["parameters"] = meta
    return manifest


def publish_rule_space(experiment_id: str, slug: str, rows: Iterable[dict],
                       title: Optional[str] = None, meta: Optional[dict] = None) -> dict:
    """Holographic Relativity III: publish the 256-rule E-band/impedance dataset — live-push when
    configured (preserving a dummy-node copy on failure); otherwise a simulated push to the dummy node.
    Never raises."""
    manifest = build_rule_space_manifest(experiment_id, slug, rows, title, meta)
    if is_configured():
        try:
            summary = _live_push(
                name=f"{slug}-{experiment_id}".lower(),
                title=manifest["title"],
                notes=(f"OOI Holographic Relativity III — the Rule Space: {manifest['count']} elementary "
                       f"rules; per rule the reading (frozen/band/foam), the marginal window, the "
                       f"marginal residual E*, the capacity, and the GROW/OPERATE impedance."),
                extras=[{"key": "experiment_id", "value": experiment_id},
                        {"key": "kind", "value": "rule_space_dataset"}],
                payload=manifest)
            log.info("[ckan] published rule-space dataset for %s (%d rows) -> %s",
                     experiment_id, manifest["count"], summary["dataset_url"])
            return summary
        except Exception as exc:  # noqa: BLE001
            log.error("[ckan] live rule-space push failed for %s: %s — preserving locally",
                      experiment_id, exc)
            fallback = _write_dummy(slug, experiment_id, manifest)
            return {"ckan": "error", "detail": str(exc), "count": manifest["count"],
                    "fallback": fallback}
    return _write_dummy(slug, experiment_id, manifest)


# ---------------------------------------------------------------------------
# The Wall Ladder — the walls/triads/officers/control dataset (oxexp-walls, W-D)
# ---------------------------------------------------------------------------

def build_walls_manifest(experiment_id: str, slug: str, rows: Iterable[dict],
                         title: Optional[str] = None,
                         meta: Optional[dict] = None) -> dict:
    """Assemble the Wall Ladder dataset: the twelve walls (the relaxation map), the measured rungs
    0..18 (the pro-causal span + the two triads beyond the bus), the interference record ι + its
    laws, the sealed triad verdicts, the account stack, the officers' square (Euler's 36 within the
    stack), and the conjecture-perturbation control — the experiment's external anchor
    ('2 locks 1': the second lock is the immutable external record)."""
    rows = list(rows)
    manifest = {
        "experiment_id": experiment_id, "slug": slug, "title": title or slug,
        "kind": "walls_dataset", "generated_at": time.time(),
        "count": len(rows), "rows": rows,
    }
    if meta:
        manifest["parameters"] = meta
    return manifest


def publish_walls(experiment_id: str, slug: str, rows: Iterable[dict],
                  title: Optional[str] = None, meta: Optional[dict] = None) -> dict:
    """The Wall Ladder (W-D): publish the walls/triads/officers/control dataset — live-push when
    configured (preserving a dummy-node copy on failure); otherwise a simulated push to the dummy
    node. Never raises."""
    manifest = build_walls_manifest(experiment_id, slug, rows, title, meta)
    if is_configured():
        try:
            summary = _live_push(
                name=f"{slug}-{experiment_id}".lower(),
                title=manifest["title"],
                notes=(f"OOI oxexp-walls — the Wall Ladder: {manifest['count']} rows — the twelve "
                       f"walls of the 1 = O + C + E cascade (the relaxation map), the measured "
                       f"rungs 0..18 (the pro-causal span + the two triads beyond the bus), the "
                       f"interference record and its laws, the sealed triad verdicts, the account "
                       f"stack, the officers (Euler's 36 within the stack), and the "
                       f"conjecture-perturbation specificity control."),
                extras=[{"key": "experiment_id", "value": experiment_id},
                        {"key": "kind", "value": "walls_dataset"}],
                payload=manifest)
            log.info("[ckan] published walls dataset for %s (%d rows) -> %s",
                     experiment_id, manifest["count"], summary["dataset_url"])
            return summary
        except Exception as exc:  # noqa: BLE001
            log.error("[ckan] live walls push failed for %s: %s — preserving locally",
                      experiment_id, exc)
            fallback = _write_dummy(slug, experiment_id, manifest)
            return {"ckan": "error", "detail": str(exc), "count": manifest["count"],
                    "fallback": fallback}
    return _write_dummy(slug, experiment_id, manifest)


# ---------------------------------------------------------------------------
# The Horizon Hypothesis — the campaign-1 dataset (oxexp-horizon, HZ-EXT)
# ---------------------------------------------------------------------------

def build_horizon_manifest(experiment_id: str, slug: str, rows: Iterable[dict],
                           title: Optional[str] = None,
                           meta: Optional[dict] = None) -> dict:
    """Assemble the Horizon Hypothesis dataset: the six sealed edges (probe · seal · verdict ·
    stands), the exact gate census (16/20/5/225), the assembly verdict (OPEN-EDGE over the HZ-0
    grammar), and the key measured values — the relativistic engine's first instrument, anchored
    externally ('2 locks 1': the second lock is the immutable external record)."""
    rows = list(rows)
    manifest = {
        "experiment_id": experiment_id, "slug": slug, "title": title or slug,
        "kind": "horizon_dataset", "generated_at": time.time(),
        "count": len(rows), "rows": rows,
    }
    if meta:
        manifest["parameters"] = meta
    return manifest


def publish_horizon(experiment_id: str, slug: str, rows: Iterable[dict],
                    title: Optional[str] = None, meta: Optional[dict] = None) -> dict:
    """The Horizon Hypothesis (HZ-EXT): publish the campaign-1 dataset — live-push when
    configured (preserving a dummy-node copy on failure); otherwise a simulated push to the dummy
    node. Never raises."""
    manifest = build_horizon_manifest(experiment_id, slug, rows, title, meta)
    if is_configured():
        try:
            summary = _live_push(
                name=f"{slug}-{experiment_id}".lower(),
                title=manifest["title"],
                notes=(f"OOI oxexp-horizon — The Horizon Hypothesis (the relativistic engine's "
                       f"first dedicated instrument): {manifest['count']} rows — the six sealed "
                       f"edges of campaign 1 (the impedance table · the double NOT · the carrier "
                       f"· the eight zeros · the ledger · gates → memory), the exact gate census "
                       f"(16 affine / 20 monotone / 5 both / 225 both-class), and the assembly "
                       f"verdict (OPEN-EDGE: five edges stand, one honestly down and named). "
                       f"Every read sealed BEFORE it ran; verdicts landed as-is; no clock map "
                       f"anywhere."),
                extras=[{"key": "experiment_id", "value": experiment_id},
                        {"key": "kind", "value": "horizon_dataset"}],
                payload=manifest)
            log.info("[ckan] published horizon dataset for %s (%d rows) -> %s",
                     experiment_id, manifest["count"], summary["dataset_url"])
            return summary
        except Exception as exc:  # noqa: BLE001
            log.error("[ckan] live horizon push failed for %s: %s — preserving locally",
                      experiment_id, exc)
            fallback = _write_dummy(slug, experiment_id, manifest)
            return {"ckan": "error", "detail": str(exc), "count": manifest["count"],
                    "fallback": fallback}
    return _write_dummy(slug, experiment_id, manifest)


# ---------------------------------------------------------------------------
# Holographic Relativity — the delta-sweep cadence dataset (oxexp-holographic-relativity)
# ---------------------------------------------------------------------------

def build_relativity_manifest(experiment_id: str, slug: str, rows: Iterable[dict],
                              title: Optional[str] = None,
                              meta: Optional[dict] = None) -> dict:
    """Assemble the Holographic Relativity cadence dataset: one row per delta (the entropy
    cadence).  Frames/microstate re-derive from the seeds + (local_vdf, delta), so the
    dataset stays compact + reproducible.  `meta` carries the run parameters (seeds, range)."""
    rows = list(rows)
    manifest = {
        "experiment_id": experiment_id, "slug": slug, "title": title or slug,
        "kind": "holographic_relativity_dataset", "generated_at": time.time(),
        "count": len(rows), "rows": rows,
    }
    if meta:
        manifest["parameters"] = meta
    return manifest


def publish_relativity(experiment_id: str, slug: str, rows: Iterable[dict],
                       title: Optional[str] = None, meta: Optional[dict] = None) -> dict:
    """Holographic Relativity: publish the delta-sweep cadence dataset — live-push when
    configured (preserving a dummy-node copy on failure); otherwise a simulated push to the
    dummy node.  Never raises.  This is the path that exercises the CKAN connector's export."""
    manifest = build_relativity_manifest(experiment_id, slug, rows, title, meta)
    if is_configured():
        try:
            summary = _live_push(
                name=f"{slug}-{experiment_id}".lower(),
                title=manifest["title"],
                notes=(f"OOI Holographic Relativity cadence — {manifest['count']} delta "
                       f"steps; entropy (algorithmic exhaust) per informational-relativity offset."),
                extras=[{"key": "experiment_id", "value": experiment_id},
                        {"key": "kind", "value": "holographic_relativity_dataset"}],
                payload=manifest)
            log.info("[ckan] published relativity cadence for %s (%d rows) -> %s",
                     experiment_id, manifest["count"], summary["dataset_url"])
            return summary
        except Exception as exc:  # noqa: BLE001
            log.error("[ckan] live relativity push failed for %s: %s — preserving locally",
                      experiment_id, exc)
            fallback = _write_dummy(slug, experiment_id, manifest)
            return {"ckan": "error", "detail": str(exc), "count": manifest["count"],
                    "fallback": fallback}
    return _write_dummy(slug, experiment_id, manifest)


# ---------------------------------------------------------------------------
# CX Code Anchor -- publish ONLY the accountability signal (oxexp code anchor, Alpha 13)
# ---------------------------------------------------------------------------

def _write_dummy_signal(slug: str, signal: dict) -> dict:
    """Offline fallback: write a code-anchor signal to the simulated CKAN node so the seal->publish flow
    is observable without live config.  (The signal is already public; only its durable HOME differs.)"""
    node = _dummy_node_dir()
    path = node / f"{slug}.json"
    try:
        node.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(signal, indent=2), encoding="utf-8")
    except OSError as exc:  # noqa: BLE001
        return {"node": str(node), "error": str(exc)}
    return {"node": str(node), "path": str(path)}


def publish_code_anchor(signal: dict, *, role: str = ckan_config.PUBLISH_ROLE) -> dict:
    """Alpha 13 CX code anchor: publish ONLY the accountability *signal* (the commitment + the persona
    projection + the Ed25519 seal) to the durable CKAN record (mldata) -- the code stays CONFINED.  The
    signal becomes a downloadable JSON resource; the queryable fields go in `extras`.  Reuses the proven
    `_live_push`.  When CKAN is not configured, writes the signal to the dummy node so the flow is
    observable offline.  Never raises (a portal hiccup must not destroy the local signal)."""
    commitment = signal.get("commitment") or ""
    persona = signal.get("persona") or "persona"
    slug = f"cx-code-anchor-{commitment[:16]}".lower()
    title = f"OOI CX Code Anchor -- {persona} (Alpha {signal.get('geometry_slot', 13)})"
    notes = (f"Zero-knowledge accountability signal: the codebase committing to {commitment} is "
             f"accountable to {persona} ({signal.get('handle')}), under {signal.get('licence')}.  The "
             f"code is CONFINED; this signal is Ed25519-verifiable with `ooi-code-anchor verify`.  "
             f"Statement of intent: {signal.get('statement_of_intent')}")
    extras = [{"key": k, "value": str(signal.get(k))}
              for k in ("commitment", "persona", "handle", "licence", "recipe",
                        "geometry_slot", "sealed_at", "public_key")]
    if is_configured():
        try:
            summary = _live_push(name=slug, title=title, notes=notes, extras=extras,
                                 payload=signal, role=role)
            log.info("[ckan] published CX code anchor %s -> %s", slug, summary["dataset_url"])
            return {**summary, "commitment": commitment}
        except Exception as exc:  # noqa: BLE001 -- preserve the signal locally on any portal failure
            log.error("[ckan] code-anchor publish failed for %s: %s -- preserving locally", slug, exc)
            return {"ckan": "error", "detail": str(exc), "fallback": _write_dummy_signal(slug, signal)}
    return {"ckan": "stub", "commitment": commitment, **_write_dummy_signal(slug, signal)}


def publish_code_history(lineage: list, *, role: str = ckan_config.PUBLISH_ROLE) -> dict:
    """Publish the CX code-causal-history LINEAGE to mldata (the durable public record) -- the closed
    loop: each recorded anchor re-publishes the growing lineage as one dataset (stable slug
    `ooi-cx-code-history`). Each node embeds its signal (commitment + persona projection + Ed25519 seal,
    the witness); the code stays CONFINED. Reuses _live_push; stub/dummy fallback when unconfigured.
    Never raises (a portal hiccup must not break the loop -- the SoA mirror + the next publish recover)."""
    nodes = list(lineage)
    head = nodes[-1] if nodes else {}
    persona = (head.get("signal") or {}).get("persona") or "persona"
    manifest = {"kind": "cx_code_causal_history", "title": f"OOI CX Code-Causal-History -- {persona}",
                "generated_at": time.time(), "count": len(nodes), "nodes": nodes}
    slug = "ooi-cx-code-history"
    notes = (f"The OOI CX code-causal-history: {len(nodes)} sealed code anchor(s), genesis-first. Each node "
             f"binds a deterministic codebase commitment to a persona via an Ed25519 seal (the witness); the "
             f"code is CONFINED. Independently verifiable with `ooi-code-anchor verify`.")
    extras = [{"key": "kind", "value": "cx_code_causal_history"},
              {"key": "count", "value": str(len(nodes))},
              {"key": "head_commitment", "value": str(head.get("commitment"))},
              {"key": "persona", "value": persona}]
    if is_configured():
        try:
            summary = _live_push(name=slug, title=manifest["title"], notes=notes, extras=extras,
                                 payload=manifest, role=role)
            log.info("[ckan] published CX code-causal-history (%d nodes) -> %s",
                     len(nodes), summary["dataset_url"])
            return {**summary, "count": len(nodes)}
        except Exception as exc:  # noqa: BLE001 -- preserve locally; the SoA mirror is the source for retry
            log.error("[ckan] code-history publish failed: %s -- preserving locally", exc)
            return {"ckan": "error", "detail": str(exc), "fallback": _write_dummy_signal(slug, manifest)}
    return {"ckan": "stub", "count": len(nodes), **_write_dummy_signal(slug, manifest)}


def publish_cx_registry(persona: str, acts: list, *, role: str = ckan_config.PUBLISH_ROLE,
                        seal: Optional[str] = None) -> dict:
    """Publish a persona's CX phase-lock REGISTRY to mldata -- the durable, public, EVIDENTIARY record, the
    per-persona dataset `ooi-cx-code-history-<persona>`. Each act = a phase-locked verified act (commitment
    + the moment-keyed checksum + the verifiable-time moment); the code stays CONFINED, the moment-key stays
    local (revealed only to verify). `seal` (the experiment-side registry seal) is embedded so a rehydrate
    can detect a tampered record. Reuses _live_push; stub/dummy fallback when unconfigured. Never raises."""
    acts = list(acts)
    slug = f"ooi-cx-code-history-{persona}".lower()[:100]
    title = f"OOI CX Code History -- {persona}"
    manifest = {"kind": "cx_phase_lock_registry", "persona": persona, "title": title,
                "generated_at": time.time(), "count": len(acts), "acts": acts}
    if seal:                                  # Alpha 13 -- experiment-side seal (rehydrate tamper-detection)
        manifest["registry_seal"] = seal
    notes = (f"The evidentiary registry of {persona}'s phase-locked verified acts: {len(acts)} per-folder "
             f"checksum(s), each stamped at a verifiable ratchet moment. The code is CONFINED; a future "
             f"reveal (the folder + the moment-key) must reproduce the checksum.")
    extras = [{"key": "kind", "value": "cx_phase_lock_registry"},
              {"key": "persona", "value": persona}, {"key": "count", "value": str(len(acts))}]
    if is_configured():
        try:
            summary = _live_push(name=slug, title=title, notes=notes, extras=extras, payload=manifest,
                                 role=role, replace=True)   # ONE canonical resource (resource_update)
            log.info("[ckan] published CX registry for %s (%d acts) -> %s", persona, len(acts),
                     summary["dataset_url"])
            return {**summary, "count": len(acts)}
        except Exception as exc:  # noqa: BLE001 -- preserve locally; the SoA mirror is the source for retry
            log.error("[ckan] CX registry publish failed for %s: %s -- preserving locally", persona, exc)
            return {"ckan": "error", "detail": str(exc), "fallback": _write_dummy_signal(slug, manifest)}
    return {"ckan": "stub", "count": len(acts), **_write_dummy_signal(slug, manifest)}


def fetch_code_history(*, role: str = ckan_config.PUBLISH_ROLE) -> Optional[dict]:
    """Read the CX code-causal-history lineage back from mldata (the durable record) -- the rehydrate
    source.  Returns the manifest dict (`{nodes: [...]}`) or None when unconfigured / unreachable / absent.
    NON-mutating.  The CALLER MUST verify the nodes (`code_anchor.verify_lineage`) before trusting them --
    mldata is an externality, NOT an oracle.  Reads the latest JSON resource of dataset
    `ooi-cx-code-history`.  Never raises."""
    if not is_configured():
        return None
    import httpx   # lazy
    base = ckan_config.url()
    if not base:
        return None
    header = ckan_config.auth_header()
    _user, token = ckan_config.role_credentials(role)
    headers = {header: token} if token else {}
    try:
        with httpx.Client(timeout=15.0) as c:
            r = c.get(f"{base}/api/3/action/package_show",
                      params={"id": "ooi-cx-code-history"}, headers=headers)
            body = r.json()
            if not body.get("success"):
                return None
            resources = body.get("result", {}).get("resources") or []
            jsons = [res for res in resources
                     if str(res.get("format", "")).upper() == "JSON"
                     or str(res.get("url", "")).lower().endswith(".json")]
            if not jsons:
                return None
            latest = sorted(jsons, key=lambda res: res.get("created") or "", reverse=True)[0]
            url = latest.get("url")
            if not url:
                return None
            data = c.get(url, headers=headers).json()
            return data if isinstance(data, dict) else None
    except Exception as exc:  # noqa: BLE001 -- a fetch hiccup -> None (the caller keeps its mirror)
        log.error("[ckan] code-history fetch failed: %s", exc)
        return None


def fetch_cx_registry(persona: str, *, role: str = ckan_config.PUBLISH_ROLE):
    """Read a persona's CX registry back from mldata (the durable record) -- the rehydrate source. Returns
    the MANIFEST dict (`{acts, registry_seal?, ...}`), or None when unconfigured / unreachable / absent.
    NON-mutating. Reads the canonical JSON resource of `ooi-cx-code-history-<persona>`. Never raises."""
    if not is_configured():
        return None
    import httpx   # lazy
    base = ckan_config.url()
    if not base:
        return None
    header = ckan_config.auth_header()
    _user, token = ckan_config.role_credentials(role)
    headers = {header: token} if token else {}
    slug = f"ooi-cx-code-history-{persona}".lower()[:100]
    try:
        with httpx.Client(timeout=15.0) as c:
            body = c.get(f"{base}/api/3/action/package_show", params={"id": slug}, headers=headers).json()
            if not body.get("success"):
                return None
            jsons = [r for r in (body.get("result", {}).get("resources") or [])
                     if str(r.get("format", "")).upper() == "JSON"
                     or str(r.get("url", "")).lower().endswith(".json")]
            if not jsons:
                return None
            latest = sorted(jsons, key=lambda r: r.get("last_modified") or r.get("created") or "",
                            reverse=True)[0]
            url = latest.get("url")
            if not url:
                return None
            data = c.get(url, headers=headers).json()
            return data if isinstance(data, dict) else None
    except Exception as exc:  # noqa: BLE001
        log.error("[ckan] CX registry fetch failed for %s: %s", persona, exc)
        return None


# ---------------------------------------------------------------------------
# Doctor — a NON-mutating connectivity ladder (config -> reachable -> auth+org)
# ---------------------------------------------------------------------------

def doctor() -> dict:
    """Diagnose the live-CKAN path without creating anything.  Walks the rungs that
    this whole integration tripped over -- config present? portal reachable? token
    accepted and able to create in the org? -- and returns a structured result the
    operator console + the `--doctor` CLI render.  Each check carries a real detail."""
    prof = ckan_config.public_profile()
    checks = [{
        "step": "config",
        "ok": prof["configured"],
        "detail": (f"url={prof['url']} org={prof['org']} auth_header={prof['auth_header']} "
                   f"license={prof['license']} roles="
                   + (",".join(r for r, v in prof["roles"].items() if v) or "(none)"))
        if prof["configured"]
        else f"{ckan_config.ENV_URL} + a publish token (editor or legacy {ckan_config.ENV_LEGACY_TOKEN}) required",
    }]
    base = ckan_config.url()
    if not base:
        return {"profile": prof, "checks": checks, "ok": False}

    import httpx   # lazy
    header = ckan_config.auth_header()
    _user, token = ckan_config.role_credentials(prof["publish_role"])
    org = ckan_config.org()
    try:
        with httpx.Client(timeout=15.0) as c:
            # 2. reachable (no auth)
            try:
                r = c.get(f"{base}/api/3/action/status_show")
                reach_ok = r.status_code == 200 and bool(r.json().get("success"))
                checks.append({"step": "reachable", "ok": reach_ok,
                               "detail": f"status_show http {r.status_code}"})
            except Exception as exc:  # noqa: BLE001
                checks.append({"step": "reachable", "ok": False,
                               "detail": f"cannot reach {base}: {type(exc).__name__}: {exc}"})
                return {"profile": prof, "checks": checks, "ok": False}

            # 3. token accepted + can create in the org (decisive, non-mutating)
            if not token:
                checks.append({"step": "auth_and_org", "ok": False,
                               "detail": "no publish token configured"})
            else:
                try:
                    r = c.get(f"{base}/api/3/action/organization_list_for_user",
                              params={"permission": "create_dataset"},
                              headers={header: token})
                    body = r.json()
                    if not body.get("success"):
                        checks.append({"step": "auth_and_org", "ok": False,
                                       "detail": (f"token rejected (anonymous?) -- {body.get('error')}; "
                                                  f"check {ckan_config.ENV_AUTH_HEADER} "
                                                  f"(this instance may read X-CKAN-API-Key) + the token")})
                    else:
                        orgs = [o.get("name") for o in (body.get("result") or [])]
                        if org and org in orgs:
                            checks.append({"step": "auth_and_org", "ok": True,
                                           "detail": f"token valid; user can create datasets in '{org}'"})
                        elif orgs:
                            checks.append({"step": "auth_and_org", "ok": False,
                                           "detail": (f"token valid but '{org}' is not among the user's "
                                                      f"create-able orgs {orgs} -- add the user as Editor of '{org}'")})
                        else:
                            checks.append({"step": "auth_and_org", "ok": False,
                                           "detail": ("token resolves to no create-able org -- either anonymous "
                                                      "(wrong auth header) or the user has no Editor membership")})
                except Exception as exc:  # noqa: BLE001
                    checks.append({"step": "auth_and_org", "ok": False,
                                   "detail": f"{type(exc).__name__}: {exc}"})
    except Exception as exc:  # noqa: BLE001 — never raise from the doctor
        checks.append({"step": "client", "ok": False, "detail": f"{type(exc).__name__}: {exc}"})

    return {"profile": prof, "checks": checks, "ok": all(ch["ok"] for ch in checks)}


# ---------------------------------------------------------------------------
# Validation CLI:  python -m daemon.ckan_publish --selftest | --doctor
# ---------------------------------------------------------------------------

def _selftest() -> int:
    if not is_configured():
        print(f"[ckan] not configured — set {ckan_config.ENV_URL} + a publish token "
              f"({ckan_config.ENV_LEGACY_TOKEN} or OOI_CKAN_EDITOR_TOKEN).", file=sys.stderr)
        return 2
    prof = ckan_config.public_profile()
    print(f"[ckan] target={prof['url']} org={prof['org'] or '(none)'} "
          f"auth_header={prof['auth_header']} license={prof['license']}", file=sys.stderr)
    sample = build_proof_manifest(
        "exp_selftest", "causal_set",
        [{"seq": 0, "operator": "AND", "operands": "[1, 1]", "result": 1,
          "regime": "triadic", "sheared_membrane_hash": None}],
        title="OOI CKAN push self-test")
    try:
        summary = _live_push(name="ooi-ckan-selftest", title=sample["title"],
                             notes="OOI CKAN connectivity self-test (safe to delete).",
                             extras=[{"key": "kind", "value": "selftest"}], payload=sample)
        print(json.dumps(summary, indent=2))
        return 0
    except Exception as exc:  # noqa: BLE001 — the message already carries a targeted hint
        print(f"[ckan] self-test push FAILED: {exc}", file=sys.stderr)
        return 1


def _doctor_cli() -> int:
    d = doctor()
    print(json.dumps(d, indent=2))
    return 0 if d["ok"] else 1


if __name__ == "__main__":
    if "--doctor" in sys.argv:
        raise SystemExit(_doctor_cli())
    if "--selftest" in sys.argv:
        raise SystemExit(_selftest())
    print("usage: python -m daemon.ckan_publish [--doctor | --selftest]", file=sys.stderr)
    raise SystemExit(2)
