"""
ooi_social/registry.py — the SX accord registry, schema v0 (LM-2 BUILD 1).
====================================================================================================
The recognized prior art typed (docs/sx-prior-art-and-port-design.md §2): the opendata.ly
sheet's model — Persona / SoI (branch · version · date-range · status · Google-Doc content
ref) / Construct (a NON-CATEGORISED EMBODIMENT of a persona, bound to its covering SoI) —
plus the witness fields the accord adds:

- ``h_intent`` — the hash of the statement's exported content;
- ``witness`` — ``recognized`` (genesis import; the doc may have drifted since publication)
  vs ``witnessed-at-publish`` (computed at the publish event, FDV-bound).  THE HONESTY RULE
  (§2, sealed at LM2-S2): a genesis record can NEVER present as witnessed-at-publish — the
  accord never asserts an unwitnessed past;
- ``fitness`` — the embodiment's alignment to its covering statement of intent, "up for the
  consideration of synthetic agreement over various forms of complex and evolving dynamics"
  (§0a) — never auto-asserted, always agreed;
- the EMBODIMENT HANDLE (§0a): ``[persona handle]—[construct handle]`` (the em-dash =
  *embody*).

[EXO] / resolver-layer throughout — no crypto_core import, ever.  JSON state, stdlib only.
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional

EMBODY = "—"                     # the em-dash — the embodiment connector (§0a)

WITNESS_RECOGNIZED = "recognized"
WITNESS_AT_PUBLISH = "witnessed-at-publish"
WITNESS_STATES = (WITNESS_RECOGNIZED, WITNESS_AT_PUBLISH)

FITNESS_UNCONSIDERED = "unconsidered"
FITNESS_UNDER_AGREEMENT = "under-agreement"
FITNESS_GRADED = "graded"
FITNESS_STATES = (FITNESS_UNCONSIDERED, FITNESS_UNDER_AGREEMENT, FITNESS_GRADED)


def construct_handle(title: str) -> str:
    """A construct's compact handle, derived from its title (v0 — personas may later declare
    handles): alphanumeric runs kept, joined by hyphens, lowered."""
    runs = re.findall(r"[A-Za-z0-9]+", title or "")
    return "-".join(r.lower() for r in runs) or "construct"


def embodiment(persona_id: str, title: str) -> str:
    """The embodiment handle: ``[persona handle]—[construct handle]`` (§0a)."""
    return f"{persona_id}{EMBODY}{construct_handle(title)}"


@dataclass
class Persona:
    persona_id: str
    display_name: str
    description: str
    date_created: str
    status: str


@dataclass
class SoI:
    """A statement of intent — one version, on one branch, of one persona's ideal."""
    soi_id: str
    persona_id: str
    branch: str
    version: str
    title: str
    doc_url: str
    edit_url: str
    date_published: str
    end_date: str
    changes: str
    status: str
    h_intent: str = ""
    witness: str = WITNESS_RECOGNIZED
    fdv_ref: str = ""
    when: str = ""

    def __post_init__(self) -> None:
        if self.witness not in WITNESS_STATES:
            raise ValueError(f"unknown witness state: {self.witness!r}")


@dataclass
class Construct:
    """A non-categorised embodiment of a persona (§0a) — type/platform are DESCRIPTIVE
    metadata, never a category constraint; what matters is the covering ``soi_id``."""
    construct_id: str
    title: str
    description: str
    observable_url: str
    type: str
    platform: str
    series: str
    series_number: str
    soi_id: str
    persona_id: str
    date_published: str
    h_effect: str = ""
    witness: str = ""
    fitness: str = FITNESS_UNCONSIDERED
    fitness_refs: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.fitness not in FITNESS_STATES:
            raise ValueError(f"unknown fitness state: {self.fitness!r}")

    @property
    def handle(self) -> str:
        return construct_handle(self.title)

    @property
    def embodiment(self) -> str:
        return embodiment(self.persona_id, self.title)


def _rows(csv_text: str) -> List[Dict[str, str]]:
    reader = csv.DictReader(io.StringIO(csv_text))
    return [{(k or "").strip(): (v or "").strip() for k, v in row.items()}
            for row in reader if any((v or "").strip() for v in row.values())]


@dataclass
class Registry:
    personas: List[Persona] = field(default_factory=list)
    sois: List[SoI] = field(default_factory=list)
    constructs: List[Construct] = field(default_factory=list)
    source: str = "genesis"
    ingested_at: str = ""

    # ── construction ────────────────────────────────────────────────────────────────────
    @classmethod
    def from_csv_texts(cls, personas_csv: str, sois_csv: str, constructs_csv: str, *,
                       genesis: bool = True, source: str = "genesis",
                       ingested_at: str = "") -> "Registry":
        """Build the registry from the three published-CSV texts (the sheet's tabs).

        THE HONESTY RULE: when ``genesis`` is True every SoI is marked ``recognized`` —
        an attempt to import a genesis row as witnessed-at-publish raises."""
        personas = [Persona(
            persona_id=r["PersonaID"], display_name=r["DisplayName"],
            description=r["Description"], date_created=r["DateCreated"],
            status=r["Status"]) for r in _rows(personas_csv)]

        sois = []
        for r in _rows(sois_csv):
            witness = r.get("Witness", "") or WITNESS_RECOGNIZED
            if genesis and witness != WITNESS_RECOGNIZED:
                raise ValueError(
                    f"the honesty rule (§2): a genesis import cannot claim {witness!r} "
                    f"for {r.get('SoI_ID')!r} — the accord never asserts an unwitnessed past")
            sois.append(SoI(
                soi_id=r["SoI_ID"], persona_id=r["PersonaID"], branch=r["Branch"],
                version=r["Version"], title=r["Title"], doc_url=r["GoogleDocURL"],
                edit_url=r["EditURL"], date_published=r["DatePublished"],
                end_date=r.get("EndDate", ""), changes=r.get("Changes", ""),
                status=r.get("Status", ""), witness=witness))

        constructs = [Construct(
            construct_id=r["ConstructID"], title=r["Title"], description=r["Description"],
            observable_url=r["ObservableURL"], type=r.get("Type", ""),
            platform=r.get("Platform", ""), series=r.get("Series", ""),
            series_number=r.get("SeriesNumber", ""), soi_id=r["SoI_ID"],
            persona_id=r["PersonaID"], date_published=r.get("DatePublished", ""))
            for r in _rows(constructs_csv)]

        return cls(personas=personas, sois=sois, constructs=constructs,
                   source=source, ingested_at=ingested_at)

    # ── views ───────────────────────────────────────────────────────────────────────────
    def summary(self) -> Dict[str, Any]:
        return {"personas": len(self.personas), "sois": len(self.sois),
                "constructs": len(self.constructs), "source": self.source,
                "ingested_at": self.ingested_at}

    def persona(self, persona_id: str) -> Optional[Persona]:
        return next((p for p in self.personas if p.persona_id == persona_id), None)

    def branches_for(self, persona_id: str) -> Dict[str, List[Dict[str, Any]]]:
        """The version tree (the PHP grammar kept): branch → versions, newest first."""
        out: Dict[str, List[Dict[str, Any]]] = {}
        for s in self.sois:
            if s.persona_id != persona_id:
                continue
            out.setdefault(s.branch or "Main", []).append(asdict(s))
        for versions in out.values():
            versions.sort(key=lambda v: v["date_published"], reverse=True)
        return out

    def constructs_for(self, persona_id: Optional[str] = None,
                       soi_id: Optional[str] = None) -> List[Dict[str, Any]]:
        rows = []
        for c in self.constructs:
            if persona_id and c.persona_id != persona_id:
                continue
            if soi_id and c.soi_id != soi_id:
                continue
            d = asdict(c)
            d["handle"] = c.handle
            d["embodiment"] = c.embodiment
            rows.append(d)
        return rows

    def atlas_view(self) -> Dict[str, Any]:
        """Atlas — being: the map of personas and statements of intent, organised around the
        major areas of work (v0 proxy: the SoI branches + the construct series)."""
        areas: Dict[str, Dict[str, Any]] = {}
        for s in self.sois:
            key = f"{s.persona_id}/{s.branch or 'Main'}"
            a = areas.setdefault(key, {"persona_id": s.persona_id,
                                       "branch": s.branch or "Main",
                                       "sois": [], "constructs": []})
            a["sois"].append(asdict(s))
        for c in self.constructs:
            soi = next((s for s in self.sois if s.soi_id == c.soi_id), None)
            key = f"{c.persona_id}/{soi.branch if soi else 'Main'}"
            if key in areas:
                d = asdict(c)
                d["embodiment"] = c.embodiment
                areas[key]["constructs"].append(d)
        series: Dict[str, List[str]] = {}
        for c in self.constructs:
            if c.series:
                series.setdefault(c.series, []).append(c.construct_id)
        return {"areas": areas, "series": series,
                "personas": [asdict(p) for p in self.personas]}

    def observatory_view(self, persona_id: str) -> Dict[str, Any]:
        """Observatory — knowing: the persona oriented to their own interests, with the
        ingress of the others' interests (v0: read-only orientation)."""
        own_sois = [asdict(s) for s in self.sois if s.persona_id == persona_id]
        others = [{"persona": asdict(p),
                   "active_sois": [asdict(s) for s in self.sois
                                   if s.persona_id == p.persona_id and s.status == "active"]}
                  for p in self.personas if p.persona_id != persona_id]
        return {"persona_id": persona_id, "own_sois": own_sois,
                "own_constructs": self.constructs_for(persona_id),
                "ingress": others}

    def domicile_view(self, persona_id: str) -> Dict[str, Any]:
        """Domicile — the projection: the persona's embodiments under the em-dash convention;
        the twin / 4×4 pre-projection / 0–1 diode are design-carried (§3a — realization at
        the LM-1 × LM-2 integration)."""
        return {"persona_id": persona_id,
                "embodiments": self.constructs_for(persona_id),
                "twin": {"status": "design-carried",
                         "note": ("the twin projects from the persona's LOCAL domicile "
                                  "(OaOooa · node server · node memory) — the 4×4 "
                                  "pre-projection establishing the 0–1 diode; the "
                                  "LM-1 × LM-2 integration realizes it")}}

    # ── state (JSON, house style) ───────────────────────────────────────────────────────
    def to_state(self) -> Dict[str, Any]:
        return {"personas": [asdict(p) for p in self.personas],
                "sois": [asdict(s) for s in self.sois],
                "constructs": [asdict(c) for c in self.constructs],
                "source": self.source, "ingested_at": self.ingested_at}

    @classmethod
    def from_state(cls, state: Dict[str, Any]) -> "Registry":
        return cls(personas=[Persona(**p) for p in state.get("personas", [])],
                   sois=[SoI(**s) for s in state.get("sois", [])],
                   constructs=[Construct(**c) for c in state.get("constructs", [])],
                   source=state.get("source", "state"),
                   ingested_at=state.get("ingested_at", ""))

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.to_state(), fh, indent=1, ensure_ascii=False)

    @classmethod
    def load(cls, path: str) -> "Registry":
        with open(path, encoding="utf-8") as fh:
            return cls.from_state(json.load(fh))
