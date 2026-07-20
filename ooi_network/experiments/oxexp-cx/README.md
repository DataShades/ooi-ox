# oxexp-cx — CX: Code Experience (Alpha 13)

The **19th-position confinement**. An active, *singleton* experiment that admits *personas*
and registers their **phase-locked, moment-keyed code commitments** — the OOI-native re-base
of the static code anchor onto verifiable TIME.

- **Engine logic:** `daemon/cx_phaselock.py` (mint / fold / seal / verify) + the SoA's
  `/cx/*` endpoints (phase-lock → register → the durable per-persona registry → mldata).
- **This plugin:** the *declaration* only — slug, title, the shape of one act, and the
  Observatory `capture_route` (`/cx`). The SoA genesis-es it once on boot as a singleton
  (`_ensure_cx_singleton`), so it is live + Observatory-visible without a participant genesis.
- **Design:** `docs/cx-experiment-design.md`. **Freeze-safe:** the moment-key is folded at
  the resolver (the federation seed-anchor pattern), never inside `crypto_core`.

A persona presents a PoW grounding; the experiment mints a MOMENT-KEY bound to the ratchet
moment ("2 locks 1"); the persona folds + seals a folder checksum locally and registers it.
The public checksum is the accountability signal; the bytes are confined separately. Verify
later with `bin/ooi-code-anchor.py cx-verify`.
