# ooi_ckan

**OOI's CKAN extension + theme** — the *source* for the OOI-specific customizations of the
CKAN data portal at **`mldata.opendata.ai`**. Pillar: **OX (data)**.

This folder holds OOI-authored CKAN work (an extension, e.g. `ckanext-ooi`, and theme
overrides) that is **installed into the separate CKAN deployment repo** for mldata — so the
OOI's portal IP lives in this monorepo and deploys outward. It pairs with the CKAN connector
already in [`../ooi_network/daemon/ckan_publish.py`](../ooi_network/daemon/ckan_publish.py)
and [`ckan_config.py`](../ooi_network/daemon/ckan_config.py).

## Scope (planned)

- Theme overrides (the brand applied to the portal).
- Schema/validation fixes surfaced during integration (e.g. the `package/new.html`
  `pkg.id` guard; `apikey_header_name` posture; required `license`).
- Any `ckanext-ooi` glue for OOI ↔ CKAN (roles, dataset conventions).

## Status

Stub — created as the home for CKAN work during alpha. **Beta:** splits to its own repo (`ooi-ckan`).
