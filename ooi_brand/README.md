# ooi_brand

The **canonical, distilled brand assets** + shared contracts, consumed by every other folder
(`ooi_docs`, `ooi_network`'s web client, `ooi_oaooa`, `ooi_ckan`, `ooi_social`). No deploy
target of its own.

> **Source vs shipped.** The *source* brand material (guidelines PDF/PPTX, full logo/illustration
> packs) lives in the **gitignored** `context_files/` and is **not** committed. This folder holds
> only the **derived, shipping** assets distilled from it — kept small and versioned.

## Contents (planned)

- **Tokens** — the palette (observer ramp + earthen accents), typography, spacing. The live
  copy used by the docs site is [`../ooi_docs/docs/assets/brand.css`](../ooi_docs/docs/assets/brand.css);
  this folder is its source of truth.
- **Logos** — the per-pillar marks (OOIOX / OOICX / OOISX), `-logo` + `-sign`, web-optimised.
- **Net-new marks to draft** — favicon/app-icon, per-guide pillar banners, the **OaOooa device
  mark**, a brand-aligned **diagram palette**.

Existing consumers to reconcile against these tokens: `ooi_network/client/shared/ooi.css`
("Earthen-Night") and `assets/theme.css` (the dashboard).

## Status

Stub — first task (per the docs plan §6) is the theming foundation: ratify tokens + draft the
net-new marks. **Beta:** may stay shared or split (`ooi-brand`).
