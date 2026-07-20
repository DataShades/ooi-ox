"""
daemon/contrib_base.py — the contributed-experiment subclass (docs/contrib-experiments-design.md).
====================================================================================================
A CONTRIB experiment is a normal experiment — the same plugin contract, causal gating, grants, and
records discipline as every `oxexp-*` — **plus provenance, plus a visible register**:

  * it lives in an `experiments/contrib-<slug>/` folder and subclasses `ContribExperimentBase`;
  * it is **self-contained**: its engine module lives INSIDE its folder (never in `daemon/`), and it
    reads core daemons only as frozen readouts — it never writes core state;
  * its manifest carries a `contrib` block (contributor · provenance · canon statement · optional
    code-anchor reference), so every listing surface (Observatory, console, ledger) shows the
    status with no per-surface work;
  * its pages render the shared `.contrib-banner` (magenta — the contrib accent), and its routes
    live under `/contrib/<slug>`.

THE FIREWALL: the contrib *mechanism* (this module) is core; contrib *content* is not canon —
canon documents may reference a contribution's file paths and mechanism, never its theory.
Accountability is RACI: the contributor is **A** for the content; the server operator is **R**
(enablement via the console grants flow); superadmin **C**; participants **I**.

Registration is FAIL-CLOSED: `experiments/__init__.py` refuses a plugin from a `contrib-` folder
unless it subclasses this class and sets a non-empty `contributor` (and refuses a contrib subclass
found in a core folder), so contrib status can be neither forgotten nor faked by placement.
"""

from __future__ import annotations

from typing import Optional

from daemon.experiment_base import ExperimentBase


class ContribExperimentBase(ExperimentBase):
    """Abstract base for contributed experiments — ExperimentBase + provenance.

    Subclasses set the standard ExperimentBase metadata (slug, title, …) plus the
    contrib block below, and implement `record_schema()` / `record_key()` exactly
    like a core experiment.
    """

    # ── Contrib provenance (override on the subclass; contributor is REQUIRED) ─
    contrib: bool = True
    contributor: str = ""            # the persona/handle ACCOUNTABLE for the content (RACI A)
    provenance: str = ""             # one line: what this is + where its design doc lives
    canon_statement: str = "contributed experiment — not part of OOI canon"
    code_anchor: str = ""            # optional: an ooi-code-anchor signal reference (persona seal)

    def contrib_manifest(self) -> Optional[dict]:
        """The provenance block surfaced by every manifest (plugin + runtime)."""
        return {
            "contributor": self.contributor,
            "provenance": self.provenance,
            "canon_statement": self.canon_statement,
            "code_anchor": self.code_anchor or None,
        }
