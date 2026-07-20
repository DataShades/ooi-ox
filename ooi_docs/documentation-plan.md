# OOI Documentation Plan — CKAN-style persona guides

**Status: PLAN (this documentation stage).** A structure for four audience guides
(SysAdmin · End User · Maintainer · Contributor) plus a Theming & Branding guide,
modelled on CKAN's persona-structured docs and mapped onto the OOI's three pillars.

## 0. Approach & information architecture

The OOI presents as three integrated **Experience pillars** (the brand's three lockups):

| pillar | lockup | home | who |
|---|---|---|---|
| **OX** — Observer Experience | `OOIOX` | `opendata.ai` (technical root-OX; VDF generation) | participants/observers; the running servers |
| **SX** — Social Experience | `OOISX` | `opendata.ly` (human governance; statements of intent; FDV access) | the community; server owners/maintainers |
| **CX** — Code Experience | `OOICX` | the codebase | core developers; experiment builders |

The four guides map onto these pillars, with **SysAdmin** as the technical operations
layer beneath OX:

- **SysAdmin** → operating an OX node (install/config/devops/state).
- **End User** → OX (Observer Experience) — participating in experiments.
- **Maintainer** → SX (Social Experience) — owning a server that participates via `opendata.ly`.
- **Contributor** → CX (code) + SX (network/infra, coordination) + experiment builders + integration partners.

**Where the docs live.** This site is the **`ooi_docs/`** top-level folder of the `ooi-ox`
monorepo (see the root `README.md` for the full folder → subdomain map). Its `docs/` tree
holds `guides/` (one file per guide), `concepts/` (the shared primer + glossary), and
`theming/`. Format is Markdown; the **build target** is **MkDocs Material** (low ceremony,
easy theming — CKAN itself uses Sphinx; MkDocs is lighter for our size) published at
**`docs.opendata.ai`**. The **engineering/design ADRs stay code-adjacent** in
`ooi_network/docs/` (the experiment READMEs link to them by relative path); these guides
*link into* them rather than moving them.

**Monorepo context (alpha).** The four guides describe systems that, in the monorepo, are
separate concern-folders, each its own future repo + subdomain: `ooi_network/`
(`dev.opendata.ai`, OX ops), `ooi_docs/` (`docs.opendata.ai`), `ooi_ckan/`
(`mldata.opendata.ai`, OX data — installed into the separate CKAN repo), `ooi_social/`
(`opendata.ly`, SX — statements of intent + engagement monitoring), `ooi_oaooa/` (the
OaOooa mobile app), and `ooi_brand/` (the shared, distilled brand assets). The **Maintainer**
guide is the human-facing companion to `ooi_social`; the **Theming** guide is sourced from
`ooi_brand`.

**Reuse, don't duplicate.** Each guide is largely an *assembly + framing* of material that
already exists; the plan notes the source per section:

- Deploy/ops: `deploy/INSTALL-alpha10.md`, `UPGRADE-*`, `DEPLOYMENT.md` (incl. the CKAN
  `doctor` §8e, Epoch Reset §10, the `ooi-fresh-slate` tool §10.1).
- Design deep-dives: `axiom-of-ontological-coherence.md`, `federation-clustering-design.md`,
  `experiment-settings-and-grants-design.md`, `access-hierarchy-design.md`, the `oxexp-*-design.md`.
- Per-experiment usage: each `experiments/oxexp-*/README.md`.

**Shared `concepts/` (cross-cutting, written once, linked everywhere):**
- *The OOI as an idea model* — the Objective Observer Initiative; the three logical models
  (OX/SX/CX); OOI as **digital public infrastructure** that applies **Linked Digital
  Dynamics (LDD) Complex Theory**.
- *Responsibility & trust (the RACI model)* — earned + decaying **R/C**, permanent **A**, the
  dissipation toward localized autonomy; earned + revocable **privacy**; the **beta-fitness criterion**
  the release is judged against. Written once in `concepts/responsibility-and-trust.md`, applied per
  persona (the server / contributor / end-user notes). *(Drafted; the engineering source is
  `ooi_network/docs/federation-root-handshake-design.md` §4 + `trust-decay-design.md`.)*
- *Glossary* — VDF, FDV, OX/SX/CX, `[EXO]`/`[ENDO]`, endo-/exo-dynamics, statement of
  intent, ontological address, GROW/OPERATE, Synthetic Agreement ("2 locks 1"), strata (Z).

---

## 1. SysAdmin Guide  *(OX · operations)*

**Audience:** whoever installs and runs an OOI server. Everything about the install,
config, devops, and the **managed state lifecycle**.

1. **Architecture orientation** — SoA (FastAPI) + Gateway (ws) + dashboard (Dash/Flask);
   processes, ports, the `[EXO]`/`[ENDO]` planes; the VDF worker pool.
2. **Install & first boot** — from INSTALL-alpha10 (venv, systemd units, nginx, Postgres anchor).
3. **Configuration & secrets** — the EnvironmentFile (LF/unquoted, safe-read), the boundary
   token, the **CKAN profile + role tokens** and the **`ckan doctor`** (§8e).
4. **State lifecycle & managed dependencies** — the durable control plane; **Epoch Reset**;
   the **`ooi-fresh-slate`** one-command reset+reinitialize (§10.1); per-experiment
   genesis / pairing / retire; what is durable vs regenerated.
5. **DevOps** — services, logs, health/monitoring, the VDF process pool, restart semantics
   (durable state ⇒ restart restores, not refreshes).
6. **Backup & restore** — the state snapshot, captures, ckan_dummy, the ledger; and the
   *non-negotiable* `root_seed` + secrets.
7. **Patching & upgrading** — the UPGRADE flow + the **State Migration** convention.
8. **Resetting** — Epoch Reset vs a full blob wipe vs `fresh-slate`; when to use which.
9. **Troubleshooting** — the CKAN `doctor` ladder; common failure→fix tables.

*Status: ~70% drafted across the deploy docs; this guide reorganises + frames them.*

---

## 2. End User Guide  *(OX · Observer Experience)*

**Audience:** participants/observers. Navigating and using experiments — and understanding
what the OOI *is*.

1. **What is the OOI?** — the idea model; the three logical models (OX/SX/CX); OOI as
   digital public infrastructure applying LDD Complex Theory. *(From `concepts/`.)*
2. **The dashboard & Observatory** — reading the surface; finding active experiments.
3. **Using the experiments** — short quickstarts per experiment (capture, encrypted chat,
   Causal ALU `/alu`, Causal History `/history`, Holographic Relativity `/relativity`,
   Ontological Echoes). *(From each `oxexp-*/README.md`.)*
4. **How your interaction is used** — the two modes, stated plainly:
   - your activity recorded as **observable causal history** (data that surfaces publicly), and
   - your input as **experiment entropy** / an **exo-dynamic externality** (a cause that
     drives the physics forward).
5. **Privacy & the boundary** — what is public vs `[ENDO]`-confined; the `[EXO]` line.
6. **Roadmap: the OaOooa app** — a mobile companion that **localises your own VDF** and
   gives you **unique access to FDV**. *(Future; flagged as roadmap.)*
7. **Glossary (end-user subset).**

*Status: usage material exists per-experiment; the conceptual framing + the OaOooa section
are net-new prose.*

---

## 3. Maintainer Guide  *(SX · Social Experience)*

**Audience:** a server **owner** (individual or organisation) who has enabled their server
via **`opendata.ly`** to participate in the OOI. About obligations, not mechanics (mechanics
live in the SysAdmin guide).

1. **What participation means** — joining via `opendata.ly`; the OX↔SX↔CX relationship;
   `opendata.ai` (technical root-OX, VDF generation/audits) vs `opendata.ly` (human SX
   governance, statements of intent, FDV access).
2. **Your public Statement of Intent** — what it is, what it commits you to, how it is
   published on `opendata.ly` (per-server and per-experiment).
3. **Ontological addressability** — your server's address within the OOI topology; how it
   is derived and registered; why it matters for reciprocity.
4. **The VDF ⇄ FDV obligation (the theory of change)** — maintain **VDF** generation
   (first-arrival proof of work, via `opendata.ai`) and expose it for **FDV** (second-arrival
   Fast-Delta-Verification / Synthetic Agreement, via `opendata.ly`); the **endo-dynamics**
   vs **exo-dynamics** you run, under (a) the core OOI program and (b) each experiment's
   published statement of intent.
5. **Duty of care & shared cost of participation** — reciprocity principles; disclosure; the
   **VDF/FDV monitored indicators** (VDF-generated via `opendata.ai`, FDV-accessible via
   `opendata.ly`) and what they oblige.
6. **Federation posture** — clustering/sovereignty cascade. *(From `federation-clustering-design.md`.)*
7. **Obligations checklist.**

*Status: conceptual scaffolding exists in the federation + honest-topology + ontological-
coherence design notes; the maintainer-facing framing (intent, addressability, reciprocity,
indicators) is net-new and depends on the `opendata.ly` governance surface maturing.*

---

## 4. Contributor Guide  *(CX + SX)*

**Audience:** every kind of contributor. Opens with the **taxonomy**, then a path per type.

1. **Contributor types:**
   - **Core code** *(CX — Code Experience)* — the codebase, the experiment-plugin contract,
     the **freeze invariant**, tests/conventions, the State-Migration discipline.
   - **Network / infrastructure** *(SX maintainers)* — running/operating servers → links to
     the Maintainer guide.
   - **Experiment builders & forkers** — building experiments (or forks) to test novel
     socio-technical infrastructures; the plugin SDK / "Extending" content.
   - **Run coordinators** — coordinating participatory **exo-/endo-dynamic runs** over
     experiments (their own or others') as **distributed experimental infrastructures**.
   - **Integration partners** — **compute / network / storage** capabilities integrated with OOI.
2. **Contributing code** — dev setup, the custom test runner, conventions, the freeze invariant.
3. **Your first experiment (Hello World)** — a stripped-down tutorial built on `oxexp-stub`:
   subclass `ExperimentBase`, a minimal two-field `record_schema`, `record_key`, and an
   `is_cycle_complete`/`on_cycle_complete` that triggers a dummy CKAN write. The friction-free
   baseline to clone *before* the complex `oxexp-*` forks. *(Review item 2.)*
4. **Building a real experiment** — `ExperimentBase`, settings/grants, the CKAN export, the
   `augmentation` kind. *(From the settings/grants spec + the `oxexp-*` designs.)*
5. **Safety: the freeze invariant & the conformance backstop** — how to run + read
   `test_physics_conformance.py` and `test_holographic_ca.py` (they pin the `[ENDO]`
   invariants: ratchet symmetry, density ≈ 0.25, `H_D_SATURATION = 1.5`, stride coverage), so
   a contributor working the `[EXO]` surface knows a regression in the physics fails loudly.
   **Depends on CI** (below) to be an auto-vet. *(Review item 3.)*
6. **The contribution ladder & RFC process** — an **RFC for `[EXO]` surface changes**;
   `[ENDO]` core-machine changes stay **Link Digital core-review only** (the IP boundary). Ships
   as `CONTRIBUTING.md` + an RFC template. *(Review item C.)*
7. **Coordinating a run** — genesis, grants, the `fresh-slate` tooling, observation/export;
   plus a **hypothesis-test result template** (cohort · centrality gradient · impedance drift ·
   falsified?) that turns the docs site into a record of decentralised runs. *(Review item A.)*
8. **Integration-partner onboarding** — the compute/network/storage hooks.
9. **Governance & reciprocity** — how CX contributions and SX participation interlock
   (links to Maintainer/SX).

*Status: the "build an experiment" and "coordinate a run" material is well-covered by code +
design docs; the taxonomy, the Hello-World tutorial, the integration-partner path, the RFC
process, and a `CONTRIBUTING` are net-new (see §8).*

---

## 5. Theming & Branding Guide

Canonical source: **`context_files/Brand guidelines-OOI.pdf` / `.pptx`** (gitignored — see §7).
The guide *distils* these into in-repo, shippable guidance + tokens.

**Foundation**
- **The Objective Observer mark** — the observer glyph; the three **pillar lockups**
  (`OOIOX` / `OOICX` / `OOISX`), each with a **`-logo`** (full) and **`-sign`** (mark-only)
  variant in `svg` + `png`. Clearspace, min-size, misuse.
- **Palette** (pulled from the brand SVGs) — a **monochrome observer ramp**
  `#00030e → #2c2e37 → #6b6d73 → #a0a1a5 → #c9c9cc → #e6e6e8 → #f8f8f8`, over **warm earthen
  accents**: `#cc5500` (burnt orange, primary), `#fabb75` / `#f8b363` (amber), `#daa520`
  (goldenrod), `#892b0c` (rust), `#3e2723` (espresso). Mapped to semantic tokens.
- **Typography** — display + body per the brand guidelines.
- **Illustration system** — `Circle`, `Crossing orbits`, `Gradients`, `Infinity`,
  `Particles`, `Planet(s)`, `Triangles` (svg/png/pdf) — usage rules.

**Reconciliation**
- The web app already ships **`client/shared/ooi.css`** ("Earthen-Night" tokens). Ratify
  these against the brand palette above and document the canonical token set (light + dark).
- Templates: the `OOI-Document template.docx`; the social templates (`1080x1080`,
  `1080x1920`, `1200x627`).

**Assets to DRAFT this stage** (net-new, for the docs):
1. **Favicon / app-icon set** from the observer `-sign`.
2. **Per-guide cover banners** using the pillar marks — SysAdmin/User → OX, Maintainer → SX,
   Contributor → CX.
3. **An `OaOooa` device mark** — net-new, for the End-User roadmap section (the mobile app).
4. **A brand-aligned diagram palette** — so design-doc figures/diagrams match the brand
   (reconcile with the diagram palette currently used in generated visuals).
5. **A docs-site theme** (MkDocs Material override) carrying the tokens + logo + fonts.
6. *(optional)* a small glossary/iconography set.

Drafted assets are **committed** under a new `assets/brand/` (or `docs/theming/assets/`),
*distilled from* the gitignored `context_files/` source.

---

## 6. Recommended build sequence

1. **Scaffold + foundations** — the `docs/` IA, the shared `concepts/` primer + glossary, and
   the **Theming guide** (palette/logo/tokens ratified, the 6 assets drafted). Unblocks all.
2. **SysAdmin guide** — most material exists; reorganise the deploy docs behind it.
3. **End User guide** — per-experiment quickstarts + the conceptual primer + the OaOooa roadmap.
4. **Maintainer + Contributor guides** — depend on the SX/CX governance + statement-of-intent
   surfaces; align with `federation-clustering-design.md` and the CKAN integration Phase 2+.
5. **Docs site** — MkDocs Material build + publish (`docs.opendata.ai`), with the brand theme.

---

## 7. Source material handling (`context_files/`)

`context_files/` (brand guidelines PDF/PPTX, `logo/{OOIOX,OOICX,OOISX}`, `Illustrations/`,
`Social Media Templates/`, `Documents/`) is **context-only and gitignored** — anything placed
there is reference, never shipped directly. Assets needed for the docs are **drafted/distilled**
from it into a committed `assets/brand/` path (§5). This keeps large source binaries out of the
repo while versioning only the derived, shipping assets.

---

## 8. Open-source onboarding additions (external review — triaged)

A distinguished-engineer review of this material (June 2026), assessing readiness to onboard
open-source contributors. All seven recommendations **accepted**; the notes record what is
*redundant* (already exists — surface it), what is a *build* vs a *doc*, and the honest caveats
(verified against the code, not taken on faith).

| # | recommendation | verdict | lands in |
|---|---|---|---|
| 1 | a "Rosetta Stone" code ↔ philosophy table atop Concepts | **accept — content redundant**: the *Literal vs interpretive* table already exists in `ooi_network/docs/axiom-of-ontological-coherence.md`. **Distil/surface** it (generated from code — `NodeMatrix` 8:5:8, `H_D_SATURATION = 1.5`, `engines.SUBSTRATE_ENGINES` — never invented) | `concepts/` |
| 2 | a stripped-down `oxexp-hello-world` MVE tutorial | **accept**: build it on the existing parameterless `oxexp-stub` with the real hooks (`record_schema` / `record_key` / `is_cycle_complete` / `on_cycle_complete`) | Contributor §3 + an example experiment |
| 3 | document the conformance suite as the freeze backstop | **accept (+ CI caveat)**: `test_physics_conformance.py` + `test_holographic_ca.py` already pin the `[ENDO]` invariants — **but there is no CI yet**, so pair with **path-filtered CI** that auto-runs the suite on PRs, else the "auto-vet" claim is false. Framing fix: conformance guards `[ENDO]`; contributors build on `[EXO]` | Contributor §5 + CI |
| 4 | a "Local Chaos Apparatus" (WAN dirty-network sim) | **accept as a roadmap build**: a docker-compose / GroupBus jitter+drop injector. Ties to the federation Phase-0 **blocker** (ratchet skipped-key resync). **Scope caveat:** the harness is contributor-friendly, but the resync *solution* is `[ENDO]`-adjacent research → core/RFC, not an open task | SysAdmin/Contributor roadmap + a design note |
| A | a hypothesis-test **result template** | **accept**: the discipline exists (`causal-actor-hypothesis-testing.md`); the copy-paste result log (cohort · centrality gradient · impedance drift · falsified?) is a new artifact for run coordinators | Contributor §7 |
| B | explicit CKAN manifest **schemas** | **accept — high value**: the kinds exist in code (`causal_alu_proof`, `causal_history_topology`, `holographic_relativity_dataset`, `reconstructed_time`); documenting them lets third parties build tools against the public datasets — core to an open-data project | new `reference/` |
| C | a contribution ladder + **RFC** process | **accept — strong fit**: maps the freeze invariant + the IP boundary exactly — RFC for `[EXO]` surfaces; `[ENDO]` core changes stay Link Digital core-review only. Ships as `CONTRIBUTING.md` + an RFC template | Contributor §6 |

**Net IA changes from the review:**

- **Add a `reference/` section** (dataset schemas + the SoA API) — item B revives the "API guide"
  from the original CKAN persona list, at least as a reference appendix.
- **CI — done** (item 3's dependency): `bitbucket-pipelines.yml` (path-filtered) +
  `ooi_network/tests/run_all_tests.py` run the conformance + full suite on every push to
  master and every PR; a separate step builds the MkDocs site on `ooi_docs/**` changes.
- **Queue two builds:** the **`oxexp-hello-world`** teaching example (item 2) and the **Local
  Chaos Apparatus** (item 4), the latter paired with — and scoped behind — the federation
  skipped-key-resync work.
