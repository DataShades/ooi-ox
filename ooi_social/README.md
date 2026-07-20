# ooi_social

The **Social Experience (SX)** surface — the codebase served at **`dev.opendata.ly`**
(and, at beta, `opendata.ly`). Pillar: **SX**.

`ooi_social` supports the way **individuals and institutions formally engage** with the OOI:
they publish a **statement of intent**, take on an **ontological address**, and are
**monitored** against those commitments. It is the human/governance counterpart to the
technical root-OX at `opendata.ai`, and it is where **FDV** (Fast-Delta-Verification) of the
VDF-generated indicators is made accessible.

Structurally the SX is the **2-bit bus** (`1 = O + C + E` — two pro-causal, one anti-causal) that keeps the
**technical substrate** (compute / network / storage) and the **organic substrate** (people / organisations)
*locked as observers of each other* — the publicly verifiable **accord**, the social-scale lift of the OaOooa
self-agreement dynamics. **Design:**
[`ooi_network/docs/ooi-social-sx-design.md`](../ooi_network/docs/ooi-social-sx-design.md) and, for the
build, [`ooi_network/docs/sx-prior-art-and-port-design.md`](../ooi_network/docs/sx-prior-art-and-port-design.md)
(the recognized opendata.ly prior art + the dev.opendata.ly port — LM-2).

## What is BUILT (LM-2 BUILD 1 — the scaffold)

- **`registry.py`** — the accord registry, schema v0: `Persona` / `SoI` (branch · version ·
  date-range · status · Google-Doc content ref, plus the witness fields `h_intent` ·
  `witness ∈ {recognized, witnessed-at-publish}` · `fdv_ref` · `when`) / `Construct` (**a
  non-categorised embodiment of a persona**, bound to its covering `SoI_ID`, with `fitness ∈
  {unconsidered, under-agreement, graded}`). The **honesty rule enforced**: a genesis import
  can never present as witnessed-at-publish. The **embodiment handle**:
  `[persona handle]—[construct handle]` (the em-dash = *embody*).
- **`ingest.py`** — the ingest worker over the SAME published-CSV endpoints the recognized
  PHP site reads (the sheet remains the operator's editing surface in v0), with the PHP's
  cache + stale-fallback semantics; offline-first via the vendored **`genesis/`** snapshot
  (2 personas · 7 SoIs · 36 constructs, as fetched 2026-07-12).
- **`client/`** — the three orientation pages (served by the dashboard):
  **`/sx`** the landing · **`/sx/atlas`** (Atlas — *being*: the map of personas and
  statements of intent) · **`/sx/observatory`** (Observatory — *knowing*: the persona
  oriented to their interests; the ingress of others') · **`/sx/domicile`** (Domicile — *the
  projection*: the persona—construct embodiments; the twin / 4×4 pre-projection / 0–1 diode
  design-carried) — plus the two understanding instruments: **`/sx/explainer`** (Experiment
  #1 — the OOI without the vocabulary) · **`/sx/outline`** (the figurative outline, seven
  figures) — plus **`/sx/matters`** (the matters of note — good for contribution; the ingress
  diode) · **`/sx/matters.json`**.
- **`matters.py`** — the matters-of-note inventory (Alpha 12, the ingress diode): the
  planned/designed-but-unfinished business, operator-declared statuses
  (`DESIGN`/`PARTIAL`/`OPEN`, dated), each matter naming its covering doc + what *delivered*
  would mean + the statement-of-intent path (v0: lodge at the GitHub-Issues inbox
  `SoI: <matter-id>` → the operator recognizes it on the sheet — **the sheet remains the only
  SoI write surface**; witnessed at Alpha 13). Server-rendered zero-script; E-only.

## The node mode

The entire ooi-ox codebase deploys unchanged; **`OOI_NODE_MODE=sx`** on the node's service
makes the SX surface the granted experience (the root serves `/sx`; the OX landing moves to
`/ox`) — **an SX node is a controlled web property** under the RACI posture. Default: `ox`,
and **the modes are exclusive**: an OX node cannot represent as an SX surface — every `/sx`
path returns 404 on an OX node.
Sysadmin notes: [`ooi_network/deploy/sx-node-mode.md`](../ooi_network/deploy/sx-node-mode.md).

## The understanding experiments (`sxexp-`)

SX nodes double as **social experiment systems**: the OX complex-theory grammar — propose →
seal → build → run, kills are discoveries — reused as *method* (never as code-in-common) to
test whether an **explanation** brings a visitor into understanding. **THE KEY READING: the
subject of an SX understanding experiment is the explanation — never the visitor.** The
firewall is **E-only, forever**: only a deliberate visitor act is ever experiment data — no
page views, no dwell, no scroll, no identity, no passive measurement of any kind. BUILD 1
ships Experiment #1 (`sxexp-curious-skeptic`) as two static zero-script instruments — the
understanding ladder's first rungs; the deliberate-act witness store (`POST /sx/act`,
anonymous by construction) is **BUILD 2, specified-deferred**. Design:
[`ooi_network/docs/sx-understanding-experiments-design.md`](../ooi_network/docs/sx-understanding-experiments-design.md).

## Next increments (the LM-2 campaign, per the port design §4)

S1 PARITY (read against this scaffold) → S3 INTENT (`H_intent` + the FDV `when` at publish)
→ S4 NODE-JOIN (dev.opendata.ly attests to dev.opendata.ai — the first non-root
trust-network node) → S5 ACCORD (1 locks 2; the founding instance: starl3n × Link Digital).

## Status

**Alpha scaffold — BUILT.** `[EXO]`/resolver-layer throughout; no `crypto_core` import.
**Beta:** splits to its own repo (`ooi-social`).
