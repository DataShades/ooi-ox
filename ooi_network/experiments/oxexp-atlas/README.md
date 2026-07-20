# oxexp-atlas — The OOI Atlas (Alpha 13)

A *singleton*, self-presenting visualization (like `oxexp-cx`) — a live, Observatory-visible **map of the
OOI** at three depths: the **Idea Model** (the `[EXO]` membrane / verification machine) encapsulating the
**CX / OX / SX** logical models, built upon the LDD **Complex Theory** (the `[ENDO]` core, grounded on the
live `/onto` charts).

- **The page:** `client/atlas/atlas.html`, served by the dashboard at `/atlas`.
- **Live grounding:** reads the live registries — `/cx/registry` (code), `/experiments`, `/federation/nodes`.
- **Docs as content:** the dashboard's whitelisted `/atlas/doc?path=…` route serves the codebase's own
  README / reference / planning files; the diagram nodes open them in place.
- **This plugin:** the declaration only — slug, title, `capture_route` → `/atlas`. The SoA genesis-es it once
  on boot (`_ensure_singleton("atlas")`).
- **Design:** `docs/ooi-atlas-design.md`.
