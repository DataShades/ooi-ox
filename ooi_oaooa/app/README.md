# OaOooa — the participant node app (Expo / React Native)

The OaOooa client is a **participant-scale OOI node** ([`../DESIGN.md`](../DESIGN.md)). It runs the node
handshake against the OOI root (`dev.opendata.ai` by default), one scale down from the federation root
handshake: **identity → seed-anchor ("2 locks 1") → present (VDF) → attest → confirm**.

## Architecture

- [`lib/core.ts`](lib/core.ts) — the conformance core (client). Identity + the seed-anchor fold are
  SHA-256/HMAC, ported in TS and **verified byte-exact** against the golden vectors
  ([`lib/core.test.ts`](lib/core.test.ts), 11/11). The **VDF grounding (`present`) is native-only** — it comes
  from the Rust→uniffi core (the Android `.so` / iOS framework, [`../TOOLCHAIN.md`](../TOOLCHAIN.md) §3/§5),
  never re-implemented in TS (that is the drift the conformance core exists to prevent).
- [`lib/passport.ts`](lib/passport.ts) — the device node identity (the private seed lives in
  `expo-secure-store` and never leaves the device; ports `bin/ooi-federate.py`'s identity model).
- [`lib/federation.ts`](lib/federation.ts) — the present→attest→confirm handshake (ports
  `daemon/federate_client.py`), returning a step-by-step trace.
- [`lib/config.ts`](lib/config.ts) — `OOI_BASE` (default `https://dev.opendata.ai`; override with
  `EXPO_PUBLIC_OOI_BASE`, e.g. `http://10.0.2.2:8050` for a local dashboard from the Android emulator).
- [`lib/self.ts`](lib/self.ts) + [`lib/self-store.ts`](lib/self-store.ts) — the self-agreement kernel
  (the causal-todo; C1 — local + private, no network).
- **The jurisdiction (LM-1 BUILD 1,
  [`../../ooi_network/docs/oaooa-jurisdiction-sync-and-modules-design.md`](../../ooi_network/docs/oaooa-jurisdiction-sync-and-modules-design.md)):**
  [`lib/roster.ts`](lib/roster.ts) — the persona's SMALL chosen roster (OX + SX nodes + personas of
  interest); **the two-stage diode: zero egress before the explicit, revocable CONNECT ACT** (sealed
  LM1-S1). [`lib/sync.ts`](lib/sync.ts) — pull-only sync with the ooi_social cache + stale-fallback
  semantics; every read shows its honest "as of when". [`lib/dynamics.ts`](lib/dynamics.ts) — the
  local dynamics at act time (covering-intent candidates · the ingress · the standing), assembled
  from the cache only. [`lib/modules.ts`](lib/modules.ts) — the modular inclusions, manifest v0:
  **a module IS a construct** (authored by a persona under a covering intent); FAIL-CLOSED
  validation; **the grants triple** (the module declares → the node grants → the persona chooses);
  scoped state namespaces (`ooi_module_<id>_v1:<scope>`); two first-party content modules ship
  in-repo. [`lib/jurisdiction-store.ts`](lib/jurisdiction-store.ts) — the one impure seam
  (AsyncStorage + fetch injected into the pure engines).
- [`lib/solid-kv.ts`](lib/solid-kv.ts) — **[EXO] boundary / PROSPECTIVE, not wired into the app**
  (`../../ooi_network/docs/solid-domicile-fit-design.md`): the `SolidPodKV` custody spike — the KV
  seam proven satisfiable over Solid/LDP GET/PUT (a persona's pod as the domicile's custody;
  **pod-holds × OOI-witnesses**), the tilde-hex key encoding, and `layeredKV` (local hot cache +
  pod custody mirror). Pod writes are egress — construction only ever follows an explicit store
  act; the node seed is never pod-resident.
- [`lib/pareto.ts`](lib/pareto.ts) — **[EXO] boundary / PROSPECTIVE, not wired into the app**
  (`../../ooi_network/docs/pareto-observatory-fit-design.md`): the bounded observatory lens — the
  Pareto **principle** admitted as a measuring instrument, never a law (**the record ranks × the
  persona acts**): exact-rational concentration over the persona's own witnessed record (settled
  atoms · jurisdiction ingress), the ideal/aught/actual bounds (intent scope, fail-closed · the
  slot fold with exact conservation · the honesty carry — a view's `asOf` is its oldest witness),
  and the paradigm seam (`pareto` beside `chrono`, the as-built ordering named). **No θ default**
  — the folk 80/20 is never engine-resident; a flat record is reported flat.
- [`App.tsx`](App.tsx) — the three-section layout (Domicile / Observatory / Atlas); the Observatory
  hosts the node handshake, "your jurisdiction" (the connect act + sync), and the modular inclusions.

## Run / test

```bash
npm install
npx tsx lib/core.test.ts          # client conformance: 11/11 identity + seed-anchor vs the golden vectors
npx tsx lib/self.test.ts          # the self-agreement kernel (graded fitness)
npx tsx lib/roster.test.ts        # the jurisdiction roster: defaults CLOSED; the connect act; revocation
npx tsx lib/sync.test.ts          # the diode's ZERO egress; cache + stale fallback; honest asOf
npx tsx lib/dynamics.test.ts      # the local dynamics at act time (covering · ingress · standing)
npx tsx lib/modules.test.ts       # manifest fail-closed; the grants triple; the scoped store
npx tsx lib/solid-kv.test.ts      # the SolidPodKV custody spike: the seam over LDP; the diode under custody
npx tsx lib/pareto.test.ts        # the bounded observatory lens: the measured head; the flat kill; the bounds; the phenotype seam
npx tsx tools/handshake.ts        # smoke-test the handshake against dev.opendata.ai (present is native-pending)
npx tsc --noEmit                  # typecheck
npm run android                   # emulator / Expo Go (present needs a DEV BUILD with the native core, not Expo Go)
```

## EAS cloud builds (auth)

The EAS access token lives in `.env.local` as `EXPO_TOKEN` — **git-ignored, never committed**. Load it into the
env before any `eas` command (safe-read; never `source`):

```bash
export EXPO_TOKEN=$(grep '^EXPO_TOKEN=' .env.local | cut -d= -f2-)
npx eas-cli@latest whoami                                 # confirm the token + account
npx eas-cli@latest build -p android --profile preview     # M1: an installable APK of the node client
```

`eas.json` profiles: `development` (dev-client APK — hosts the native core later), `preview` (standalone
internal APK), `production`. The first build runs `eas init` (binds the `ooi-oaooa` slug + writes the
projectId). Android needs only the Expo account; iOS additionally needs an Apple Developer account.

## Status

Identity + the seed-anchor fold + live `/federation/*` connectivity work end-to-end against `dev.opendata.ai`
(the handshake reaches the grounding step). `present()` — and thus the full anchor (attest → confirm) — needs
the **native uniffi module** assembled into a dev build (the next step). Participation surfaces (chat / capture
/ the causal-todo) follow.
