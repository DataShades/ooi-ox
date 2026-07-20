# ooi_oaooa

The **OaOooa** mobile app (iOS + Android). Pillar: **OX (Observer Experience)**.

> Named `ooi_oaooa` (not `ooi_client`) to keep it clearly distinct from the **web** frontend
> the dashboard serves under [`../ooi_network/client/`](../ooi_network/client/).

OaOooa is the participant's mobile companion to the OOI. Its defining capability on the
roadmap: it **localises the user's own VDF** (a Verifiable Delay Function running on their
device) and thereby gives them **unique access to FDV** (Fast-Delta-Verification) — the
second-arrival "2 locks 1" Synthetic Agreement. See the End User guide's roadmap section.

## Scope (this stage)

Planning + design — app concept, the on-device VDF/FDV model, screens, and how it talks to
the OOI. The development plan is **[`DESIGN.md`](DESIGN.md)**.

**Framework: Expo (React Native) + EAS** — develop on Windows, emulate locally (the Android
emulator + Expo Go), connect to `dev.opendata.ai` as a participant, and build/publish iOS +
Android from the cloud (no Mac needed). The Expo project will live at `app/` during alpha.

## Status

Stub — design home during alpha; the plan is [`DESIGN.md`](DESIGN.md). **Beta:** splits to its
own repo (`ooi-oaooa`).
