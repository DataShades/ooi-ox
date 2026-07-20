# Theming & Branding

!!! note "Stub"
    Distilled from `ooi_brand/` (source of truth: the brand guidelines). Tokens below are
    live in `docs/assets/brand.css`.

## The mark

The **Objective Observer** glyph, with three pillar lockups — **OOIOX** / **OOICX** /
**OOISX** — each a `-logo` (full) and `-sign` (mark-only) variant in `svg` + `png`.
Clearspace, min-size, and misuse rules: TBD from the brand guidelines.

## Palette

A monochrome **observer ramp** over warm **earthen accents**:

| token | hex | role |
|---|---|---|
| `--ooi-ink` … `--ooi-paper` | `#00030e` → `#f8f8f8` | the observer ramp (text/surfaces) |
| `--ooi-burnt` | `#cc5500` | **primary** accent |
| `--ooi-amber` / `--ooi-amber-2` | `#fabb75` / `#f8b363` | amber |
| `--ooi-gold` | `#daa520` | gold |
| `--ooi-rust` | `#892b0c` | deep accent |
| `--ooi-espresso` | `#3e2723` | warm dark |

**First task:** ratify these against the web app's `client/shared/ooi.css` ("Earthen-Night")
and the dashboard `assets/theme.css`, then document the canonical token set (light + dark).

## Assets to draft (this stage)

1. Favicon / app-icon set from the observer `-sign`.
2. Per-guide cover banners using the pillar marks (SysAdmin/User → OX, Maintainer → SX, Contributor → CX).
3. An **OaOooa device mark** (for `ooi_oaooa`).
4. A brand-aligned **diagram palette** (so design-doc figures match).
5. A docs-site theme (this `brand.css`, extended).

## Illustration system

`Circle`, `Crossing orbits`, `Gradients`, `Infinity`, `Particles`, `Planet(s)`, `Triangles`
— usage rules TBD.
