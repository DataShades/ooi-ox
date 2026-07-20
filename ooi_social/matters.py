"""
ooi_social.matters — THE MATTERS OF NOTE: the ingress diode's inventory (v0, Alpha 12).

The SX reading of the GIVEN (2026-07-17): OX shows what IS; SX offers what IS NOT YET.  The
planned/designed-but-unfinished business of the OOI is presented here 'good for contribution',
so a participant can generate a STATEMENT OF INTENT to work on delivery — the only way across
the diode.  Design: docs/alpha-12-13-public-edition-design.md §6 (held on the private origin);
probes PUB-P4 THE MATTERS DIODE + PUB-P5 THE RECOGNITION PATH HOLDS.

The register (honest by construction):
- statuses are OPERATOR-DECLARED and dated (``MATTERS_AS_OF``) — never auto-asserted from a
  scan; a wrong status is a discovery, corrected on the record;
- the vocabulary is the roadmap's own: DESIGN (designed, unbuilt) · PARTIAL (partly built) ·
  OPEN (identified, not yet designed);
- v0 adds NO statement-of-intent write surface: the founding sheet remains the only SoI write
  path (recognition over replacement); the [EXO] inbox is where an intent is LODGED for the
  operator's recognition, never written into the registry;
- at Alpha 13 a recognized intent becomes witnessed-at-publish (H_intent + the FDV ``when``),
  and delivered work binds to it as constructs — the E-attribution edge.

Zero-script by consumption: the /sx/matters page is server-rendered from this module (one
source of truth — no client fetch), and /sx/matters.json is the machine-communicable read.
"""

import html
from dataclasses import asdict, dataclass

MATTERS_AS_OF = "2026-07-17"        # the operator's declaration date — restamp on every revision

STATUSES = ("DESIGN", "PARTIAL", "OPEN")


@dataclass(frozen=True)
class Matter:
    """One matter of note: a planned/designed-but-unfinished capability, offered for delivery."""
    matter_id: str          # kebab-case, stable — the SoI inbox title cites it (SoI: <matter-id>)
    title: str
    area: str               # the pillar/campaign seat (OX · SX · CX · OaOooa · federation …)
    status: str             # DESIGN | PARTIAL | OPEN (operator-declared, dated)
    summary: str            # what it is, honestly — including what already exists
    covering_doc: str       # the design/plan document of record (may live on the private origin)
    delivery: str           # what 'delivered' would mean, concretely
    source: str             # where the matter is inventoried (roadmap tier / review section)

    def __post_init__(self):
        if self.status not in STATUSES:
            raise ValueError(f"unknown matter status {self.status!r} (matter {self.matter_id})")


MATTERS = (
    Matter("a1-ratchet-resync", "Federation ratchet skipped-key resync window", "federation",
           "DESIGN", "The single largest federation blocker — nothing federates without it: "
           "the resync window for skipped ratchet keys between real peers.",
           "federation-clustering-design.md", "two peers survive dropped/reordered frames and "
           "re-converge without re-genesis", "roadmap T1-A1"),
    Matter("a2-node-transport", "Real node-to-node transport + federation daemon", "federation",
           "DESIGN", "A QUIC- or WS-stream-per-edge transport and the daemon that runs it; "
           "today the mesh is designed but in-process only.",
           "federation-clustering-design.md", "a channel between two hosts over a real network",
           "roadmap T1-A2"),
    Matter("b1-two-ox-bridge", "The two-OX [ENDO] bridge", "OX", "DESIGN",
           "A channel over the union graph with correct Triadic Closure and bridged gossip — "
           "the first true peer link (the root handshake A0 is built; this is the next rung).",
           "federation-clustering-design.md", "two OX nodes exchange witnessed state end-to-end",
           "roadmap T1-B1"),
    Matter("c1-access-hierarchy", "The access-control hierarchy", "OX", "DESIGN",
           "Prime-seed bootstrap; Superadmin/Experimenter/Participant genesis replacing the "
           "static boundary token (the grant envelopes are built; the hierarchy is not).",
           "access-hierarchy-design.md", "the static token retired; roles genesis-derived",
           "roadmap T1-C1"),
    Matter("c1a-causal-actor-iam", "Causal-actor IAM — person ingress", "OaOooa", "DESIGN",
           "A person as a causal actor: the OaOooa device as ingress (the A0 handshake at "
           "person scale); identity verified by FDV over immutable CKAN datasets.",
           "causal-actor-iam-design.md", "a person's acts carry verifiable standing",
           "roadmap T1-C1a"),
    Matter("d1-causal-alu-stages-4-5", "Causal ALU stages 4–5", "OX", "PARTIAL",
           "The 5-stage ladder's last two rungs (indifferential · max_surprise); stages 1–3 "
           "are built and live at /alu.",
           "oxexp-causal-set-design.md", "the full ladder resolves on the live instrument",
           "roadmap T2-D1"),
    Matter("d2-ckan-phases-2-5", "CKAN integration phases 2–5", "OX", "PARTIAL",
           "Per-experiment ckan grants, experimenter visibility, participant preflight, member "
           "read; phase 1 (the granted server resource) is built.",
           "the CKAN integration plan", "role-aware portal access end-to-end",
           "roadmap T2-D2"),
    Matter("d5-metabolic-alignment", "Metabolic-alignment loop at WAN scale", "OX", "OPEN",
           "Cross-stratum bond tuning over a real network — identified, not yet designed.",
           "federation-clustering-design.md §8.1/§12", "a designed loop with sealed probes",
           "roadmap T2-D5"),
    Matter("d6-ci-coverage", "CI + coverage as a merge gate", "CX", "PARTIAL",
           "An automated pipeline running the physics-conformance suite as a merge gate; the "
           "per-file suites pass by hand today.",
           "the tests/ suite + run_all_tests.py", "a pipeline that refuses a regressing change",
           "roadmap T2-D6"),
    Matter("d8-persona-docs", "The persona documentation set", "SX", "DESIGN",
           "User / Sysadmin / Maintainer / API / Extending / Theming / Contributing / "
           "Changelog — the CKAN-style docs ladder for every persona.",
           "the sysadmin lifecycle note + ooi_docs/", "a reader per persona finds their path",
           "roadmap T2-D8"),
    Matter("lm1-build2-grounding", "OaOooa BUILD 2 — the grounding act", "OaOooa", "DESIGN",
           "present() on-device via the EAS dev-client: the participant's grounding act "
           "(present → attest → confirm) in the shipped app; BUILD 1 (the jurisdiction + "
           "modules) is live.",
           "oaooa-jurisdiction-sync-and-modules-design.md", "a device earns standing by its "
           "own act (seal LM1-S5)", "review §5 LM-1"),
    Matter("lm2-s3-intent", "LM2-S3 INTENT — the witnessed statement of intent", "SX", "DESIGN",
           "Publish → export → H_intent → the FDV binding → the verifiable when. CLAIMED BY "
           "THE ALPHA-13 CAMPAIGN (the public-edition design §7a) — listed here so the claim "
           "is on the record.",
           "sx-prior-art-and-port-design.md §3 + alpha-12-13-public-edition-design.md §7",
           "a new SoI version witnessed end-to-end; re-verification re-derives",
           "review §5 LM-2 · roadmap T2-D3"),
    Matter("lm2-s4-node-join", "LM2-S4 NODE-JOIN — the first non-root node", "SX", "DESIGN",
           "dev.opendata.ly attests to dev.opendata.ai via the built A0 handshake and appears "
           "with standing on /federation/nodes; standing starts at I under trust-decay.",
           "sx-prior-art-and-port-design.md §4", "the SX node visible in the trust network",
           "review §5 LM-2"),
    Matter("lm2-s5-accord", "LM2-S5 ACCORD — 1 locks 2", "SX", "DESIGN",
           "Two personas' intents resolve within ONE accord record; the founding instance: "
           "starl3n × Link Digital; the accord's fitness consideration IS the "
           "synthetic-agreement instance.",
           "sx-prior-art-and-port-design.md §4", "the founding accord recorded and readable",
           "review §5 LM-2"),
    Matter("sxexp-build2-act-store", "The deliberate-act witness store (sxexp BUILD 2)", "SX",
           "DESIGN", "POST /sx/act — the anonymous deliberate-act ledger for the understanding "
           "experiments (fail-closed 422; NO identity seat; the run windows seal before they "
           "open); BUILD 1 (the instrument pages) is live.",
           "sx-understanding-experiments-design.md §7", "Experiment #1 runs measured, E-only",
           "the sxexp design §7"),
)


def validate() -> None:
    """Fail-closed inventory hygiene: unique ids; the status vocabulary; every seat filled."""
    ids = [m.matter_id for m in MATTERS]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate matter_id in MATTERS")
    for m in MATTERS:
        if m.status not in STATUSES:
            raise ValueError(f"unknown status on {m.matter_id}")
        for field in ("title", "area", "summary", "covering_doc", "delivery", "source"):
            if not getattr(m, field).strip():
                raise ValueError(f"empty {field} on {m.matter_id}")


def as_view() -> dict:
    """The machine-communicable read (served at /sx/matters.json)."""
    return {"as_of": MATTERS_AS_OF, "count": len(MATTERS),
            "statuses": list(STATUSES), "matters": [asdict(m) for m in MATTERS]}


def render_html() -> str:
    """The /sx/matters page — server-rendered, ZERO SCRIPT (the sxexp instrument register):
    the diode framing, the honesty note, the inventory, and THE SOI PATH.  One source of
    truth: this module.  E-only — no forms, no client code, nothing measured."""
    validate()
    e = html.escape
    rows = "\n".join(
        f'    <tr><td class="mid"><code>{e(m.matter_id)}</code></td>'
        f'<td><b>{e(m.title)}</b><br><span class="sum">{e(m.summary)}</span><br>'
        f'<span class="meta">covering doc: <code>{e(m.covering_doc)}</code> &middot; '
        f'source: {e(m.source)}</span></td>'
        f'<td class="area">{e(m.area)}</td>'
        f'<td class="st st-{e(m.status.lower())}">{e(m.status)}</td>'
        f'<td class="del">{e(m.delivery)}</td></tr>'
        for m in MATTERS)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>The Matters of Note | opendata.ly</title>
<meta name="description" content="Good for contribution — the OOI's planned-but-unfinished business, presented openly; a statement of intent to work on delivery is the way across the ingress diode.">
<style>
:root {{ --bg:#0f1115; --card:#171a21; --ink:#e8e8e8; --dim:#9aa3ad; --line:#2a2f3a; --acc:#5ec8b7; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
body {{ background:var(--bg); color:var(--ink); font:16px/1.65 Georgia,'Times New Roman',serif; padding:0 16px 64px; }}
header {{ display:flex; align-items:baseline; gap:12px; max-width:1080px; margin:24px auto 8px; font-family:'Courier New',monospace; }}
header .sx {{ color:var(--acc); font-weight:bold; letter-spacing:2px; }}
header nav {{ margin-left:auto; font-size:14px; }}
header nav a {{ color:var(--dim); text-decoration:none; margin-left:14px; }}
header nav a.here {{ color:var(--acc); }}
main {{ max-width:1080px; margin:0 auto; }}
h1 {{ font-size:28px; margin:16px 0 6px; }}
.tag {{ color:var(--dim); margin-bottom:16px; }}
.note {{ background:var(--card); border:1px solid var(--line); border-left:3px solid var(--acc); padding:12px 14px; margin:14px 0; font-size:14.5px; color:var(--dim); }}
.note b {{ color:var(--ink); }}
.note a, .path a {{ color:var(--acc); }}
table.matters {{ width:100%; border-collapse:collapse; margin:14px 0; font-size:14px; }}
table.matters th {{ font-family:'Courier New',monospace; font-size:12.5px; letter-spacing:1px; text-transform:uppercase; color:var(--dim); border-bottom:1px solid var(--line); padding:8px 8px; text-align:left; }}
table.matters td {{ border-bottom:1px solid var(--line); padding:10px 8px; vertical-align:top; color:#c9cfd6; }}
table.matters code {{ font-family:'Courier New',monospace; color:var(--acc); font-size:12.5px; }}
table.matters .sum {{ color:var(--dim); font-size:13.5px; }}
table.matters .meta {{ color:var(--dim); font-size:12px; font-family:'Courier New',monospace; }}
table.matters .st {{ font-family:'Courier New',monospace; font-size:12.5px; white-space:nowrap; }}
table.matters .st-design {{ color:var(--acc); }}
table.matters .st-partial {{ color:#d9b36a; }}
table.matters .st-open {{ color:#f0997b; }}
table.matters .del {{ font-size:13.5px; }}
.path {{ background:var(--card); border:1px dashed var(--acc); padding:14px 18px; margin:18px 0; }}
.path h2 {{ font-family:'Courier New',monospace; font-size:17px; color:var(--acc); margin-bottom:8px; }}
.path ol {{ margin:8px 0 8px 22px; color:#c9cfd6; }}
.path li {{ margin:7px 0; }}
.path code {{ font-family:'Courier New',monospace; color:var(--acc); }}
footer {{ max-width:1080px; margin:32px auto 0; color:var(--dim); font-size:13px; border-top:1px solid var(--line); padding-top:14px; }}
footer a {{ color:var(--acc); }}
footer code {{ font-family:'Courier New',monospace; }}
</style>
</head>
<body>
<header><span class="sx">OOI · SX</span><span>The Matters of Note</span>
<nav><a href="/sx">SX</a><a href="/sx/explainer">Explainer</a><a href="/sx/outline">Outline</a><a class="here" href="/sx/matters">Matters</a><a href="/sx/atlas">Atlas</a><a href="/sx/observatory">Observatory</a><a href="/sx/domicile">Domicile</a></nav></header>
<main>
  <h1>The matters of note</h1>
  <p class="tag">OX shows what <b>is</b>; this page offers what is <b>not yet</b> — the OOI's
  planned and designed but unfinished business, presented as <b>good for contribution</b>.
  This is the ingress diode: reading is free; <b>the way across is a statement of intent, on
  the record</b>.</p>

  <div class="note"><b>The honesty register.</b> Statuses are operator-declared as of
  <b>{e(MATTERS_AS_OF)}</b> — <code>DESIGN</code> designed but unbuilt &middot;
  <code>PARTIAL</code> partly built &middot; <code>OPEN</code> identified, not yet designed.
  Nothing here is auto-asserted from a scan; a wrong status is a discovery and gets corrected
  on the record. Some covering documents are held on the private origin — the matter stands
  either way.</div>

  <table class="matters">
    <thead><tr><th>id</th><th>the matter</th><th>area</th><th>status</th><th>delivered means</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>

  <div class="path">
    <h2>The statement-of-intent path (v0 — recognition over replacement)</h2>
    <ol>
      <li><b>Read</b> the matter above, and its covering document where available.</li>
      <li><b>Write your statement of intent</b> — who you are (a persona, however young), which
      matter, what <i>delivered</i> would mean in your hands, and over what period.</li>
      <li><b>Lodge it at the inbox:</b> open an issue on
      <code>github.com/starl3n/ooi-ox</code> titled <code>SoI: &lt;matter-id&gt;</code>
      (e.g. <code>SoI: lm2-s4-node-join</code>). The inbox is where an intent is
      <i>offered</i> — it is not a write path into the accord.</li>
      <li><b>The operator recognizes it</b> — a row on the founding sheet (the sheet remains
      the only statement-of-intent write surface in v0); it then ingests here as
      <code>recognized</code>.</li>
      <li><b>At Alpha 13 it is witnessed</b> — <code>witnessed-at-publish</code>
      (<code>H_intent</code> + the FDV <code>when</code>) — and the work you deliver binds to
      your intent as constructs: the E-attribution edge. Your standing grows from having
      genuinely shown up.</li>
    </ol>
  </div>
</main>
<footer>
  OOI — the Objective Observer Initiative &middot; good for contribution: the matters of note
  &middot; the design: <code>alpha-12-13-public-edition-design.md</code> (PUB-P4 THE MATTERS
  DIODE &middot; PUB-P5 THE RECOGNITION PATH HOLDS) &middot; machine read:
  <a href="/sx/matters.json">/sx/matters.json</a> &middot; back to <a href="/sx">the SX
  landing</a>
</footer>
</body>
</html>
"""
