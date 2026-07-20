# ooi_docs — the OOI documentation site

The MkDocs (Material) site published at **`docs.opendata.ai`**. Four persona guides
(SysAdmin · End User · Maintainer · Contributor), a shared concepts primer + glossary, and
the theming guide.

- Plan + scope: [`documentation-plan.md`](documentation-plan.md)
- Engineering / design ADRs stay code-adjacent in [`../ooi_network/docs/`](../ooi_network/docs/);
  these guides **link into** them rather than copying.
- Brand tokens come from [`../ooi_brand/`](../ooi_brand/); the site override is `docs/assets/brand.css`.

## Build / serve

```bash
pip install mkdocs-material
mkdocs serve     # http://127.0.0.1:8000 (live reload)
mkdocs build     # -> site/
```

## Status

Skeleton + per-guide outlines (stubs). Build order (see the plan §6): theming foundation →
SysAdmin → End User → Maintainer/Contributor.

**Beta:** splits to its own repo (`ooi-docs`).
