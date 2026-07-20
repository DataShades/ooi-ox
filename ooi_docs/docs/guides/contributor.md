# Contributor guide

!!! note "Stub — CX + SX"
    Opens with the contributor **taxonomy**, then a path per type.

## Contributor types

- **Core code** *(CX — Code Experience)* — the codebase, the experiment-plugin contract, the **freeze invariant**, tests/conventions, the State-Migration discipline.
- **Network / infrastructure** *(SX maintainers)* — running/operating servers → see the [Maintainer guide](maintainer.md).
- **Experiment builders & forkers** — building experiments (or forks) to test novel socio-technical infrastructures; the plugin SDK.
- **Run coordinators** — coordinating participatory **exo-/endo-dynamic runs** over experiments (their own or others') as **distributed experimental infrastructures**.
- **Integration partners** — **compute / network / storage** capabilities integrated with OOI.

## Paths

1. **Contributing code** — dev setup, conventions, the freeze invariant. Run the whole suite with `python ooi_network/tests/run_all_tests.py` (one file per process); **CI runs it on every push/PR** (`bitbucket-pipelines.yml`).
2. **Your first experiment (Hello World)** — a stripped-down tutorial on `oxexp-stub`: subclass `ExperimentBase`, a two-field `record_schema`, `record_key`, an `is_cycle_complete`/`on_cycle_complete` that fires a dummy CKAN write. Clone *this* before the complex `oxexp-*` forks.
3. **Building a real experiment** — `ExperimentBase`, settings/grants, the CKAN export, the `augmentation` kind.
4. **Safety: the freeze invariant & the conformance backstop** — running + reading `test_physics_conformance.py` + `test_holographic_ca.py` (they pin the `[ENDO]` invariants: ratchet symmetry, density ≈ 0.25, `H_D_SATURATION = 1.5`, stride coverage). You build on `[EXO]`; a physics regression fails loudly. *(CI auto-vets this on every push/PR.)*
5. **The contribution ladder & RFC** — an RFC for `[EXO]` surface changes; `[ENDO]` core-machine changes stay Link Digital core-review only. See `CONTRIBUTING.md` + the RFC template.
6. **Coordinating a run** — genesis, grants, the `fresh-slate` tooling, observation/export; log results with the **hypothesis-test template** (cohort · centrality gradient · impedance drift · falsified?).
7. **Integration-partner onboarding** — the compute/network/storage hooks.
8. **Governance & reciprocity (RACI)** — how CX contributions and SX participation interlock, under the [Responsibility & trust model](../concepts/responsibility-and-trust.md). **The server manager holds RACI over the experiments you add**: they decide what loads (**R**esponsible), answer for what runs (**A**ccountable), **I**nform other nodes of what their server runs, and **C**onsult other nodes when an experiment's distributed operation draws on them. Your experiment runs *under that ceiling* — and you remain **accountable** for what it causes once it runs (written into the unforgeable causal lineage; you cannot reset out of it).

See also the [dataset schemas](../reference/index.md) (the `causal_alu_proof`,
`causal_history_topology`, `holographic_relativity_dataset` manifests) for building tools
against the public CKAN datasets.

**Sources:** `ooi_network/docs/experiment-settings-and-grants-design.md`, the `oxexp-*-design.md`, `causal-actor-hypothesis-testing.md`, the plugin examples; a future `CONTRIBUTING.md`. Triage of these additions: `documentation-plan.md` §8.
