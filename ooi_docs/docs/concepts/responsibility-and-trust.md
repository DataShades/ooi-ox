# Responsibility & trust — the RACI model

The OOI governs itself with **one model applied at every level** — server, contributor, end user,
maintainer, sysadmin. It is **RACI** (*Responsible · Accountable · Consulted · Informed*), and it is not
a static org chart: it is **earned, decaying, and — for one role — permanent**. This page is the
canonical primer; each guide applies it to its persona.

This is the human-facing face of the engineering mechanics: the same
[federation root handshake](https://bitbucket.org/link-digital-development/ooi-ox/src/master/ooi_network/docs/federation-root-handshake-design.md)
and [trust-decay engine](https://bitbucket.org/link-digital-development/ooi-ox/src/master/ooi_network/docs/trust-decay-design.md)
that anchor a server to the root also decide **who holds which responsibilities, and for how long**.

## The model in one paragraph

A party's standing on any control is a **RACI** designation. **Responsible** (does the work) and
**Consulted** (asked before it acts) are *earned, and they decay* — kept alive only by **consultation**:
communicating, handshaking, staying in the conversation. Stop participating and they lapse.
**Accountable** does **not** decay: you remain answerable for what your node, your experiment, or your
words *caused*, because the record is unforgeable. **Informed** is the entry state — you are told; you
have not yet earned a say.

!!! quote "The moral spine"
    **Localized autonomy = localized responsibility + permanent accountability.** You may earn the right
    to govern your own corner; you never earn the right to be unaccountable for it.

## Why decay, why permanence

- **R and C decay** because trust that is never re-confirmed is not trust — it is assumption. The OOI
  makes you *re-earn* a say by staying in the conversation. Mechanically this is the trust-decay window
  (`verified → degrading → expired`), where **consultation = re-grounding**.
- **A is permanent** because accountability is written into the **causal history** — the unforgeable,
  Fast-Delta-Verifiable lineage. You can lose your seat through silence; you cannot erase what you did.
  You **cannot `reset` your way out of accountability** — the record outlives your node.

## At every level

| level | Responsible / Consulted *(earned, decaying)* | Accountable *(permanent)* | Informed |
|---|---|---|---|
| **Server** (sysadmin / maintainer) | which experiments load and how they're configured; **consults** other nodes when an experiment's distributed operation draws on them | answers for everything the server admits + runs | **informs** other nodes of what it runs |
| **Contributor** | the experiments / code they add — *under the server manager's RACI ceiling* | answers for what their experiment causes once it runs | informs the network of new capability |
| **End user** (OaOooa client) | **what they say** and **what they cause** through the client | answers for it — recorded as observable causal history | told what is public vs `[ENDO]`-confined |

## Earned trust, revocable privacy

The same model governs **privacy**. On the OaOooa client, **privacy is earned, not assumed** — extended
as trust accrues, and **revocable** under *continued breach of policy*, especially:

- **illegal activity under the user's localized law**, and
- **breach of an experiment's own published policy** (the dynamics the participant agreed to).

Revocation here is the same freeze-safe lever as the federation **brick**: it withdraws *acceptance*
(participation, the privacy allowance), **never the user's device**, and it follows **due cause** — it is
auditable, policy-bound, and **never a geographic firewall**. The knowledge domain stays globally
readable; *participation* is what is policy-bound.

## The dissipation — why the root starts strong

Authority is designed to **dissipate**. `dev.opendata.ai` (the root) starts **R · A · C**; every node
starts **I**. As nodes participate and earn local standing, the root **recedes** toward **I** — one of
many, *informed* of what autonomous, accountable nodes do. The OOI **decentralizes by design**: the
root's initial authority exists *to be handed down*, and a node that fails to consult loses standing by
natural decay while remaining fully accountable.

## Why this is a beta-fitness criterion

A network is **fit for widespread release** only when this model holds end-to-end — responsibility local,
accountability permanent and inescapable, trust and privacy earned and revocable under due cause. The
OOI's **beta target is measured against it**: a server, a contributor, and an end user must each be able
to *hold* their RACI standing, and the platform must be able to *enforce* accountability and *revoke*
acceptance for cause — **without building a firewall**. Until that is true at every level, the network is
not safe to open.

See also: the persona guides' **Responsibility & trust** notes — [SysAdmin](../guides/sysadmin.md),
[End User](../guides/user.md), [Maintainer](../guides/maintainer.md), [Contributor](../guides/contributor.md).
