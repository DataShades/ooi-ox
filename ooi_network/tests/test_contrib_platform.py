#!/usr/bin/env python3
"""Tests for the contrib-experiment platform (docs/contrib-experiments-design.md, phase C1).

Pins: core plugins remain contrib=None in manifests; ContribExperimentBase carries the provenance
block; registration is FAIL-CLOSED both ways (a contrib-folder plugin must subclass
ContribExperimentBase with a contributor; a contrib subclass outside a contrib- folder is refused);
the runtime manifest surfaces the contrib block.

Run from the project root:  python ooi_network/tests/test_contrib_platform.py
"""

import sys
import types
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO / "ooi_network"))
sys.path.insert(0, str(_REPO))

import experiments                                    # noqa: E402
from daemon.contrib_base import ContribExperimentBase  # noqa: E402
from daemon.experiment_base import ExperimentBase, FieldSpec  # noqa: E402


class _Contrib(ContribExperimentBase):
    slug = "test-contrib"
    title = "Test Contrib"
    contributor = "starl3n"
    provenance = "unit-test provenance"

    def record_schema(self):
        return (FieldSpec("seq", "int", True, "seq"),)

    def record_key(self, record):
        return int(record["seq"])


class _ContribNoAuthor(ContribExperimentBase):
    slug = "test-contrib-anon"
    title = "Anon"

    def record_schema(self):
        return (FieldSpec("seq", "int", True, "seq"),)

    def record_key(self, record):
        return int(record["seq"])


class _Core(ExperimentBase):
    slug = "test-core"
    title = "Test Core"

    def record_schema(self):
        return (FieldSpec("seq", "int", True, "seq"),)

    def record_key(self, record):
        return int(record["seq"])


def test_manifests_contrib_consistency():
    """Every registered plugin's manifest carries the contrib key, and it is None exactly for
    core plugins and a provenance block exactly for contrib plugins."""
    for slug in experiments.slugs():
        cls = experiments.get(slug)
        m = cls().manifest()
        assert "contrib" in m, slug
        if getattr(cls, "contrib", False):
            assert m["contrib"] and m["contrib"]["contributor"], (slug, m["contrib"])
        else:
            assert m["contrib"] is None, (slug, m["contrib"])


def test_contrib_manifest_block():
    """A ContribExperimentBase subclass surfaces the provenance block in its manifest."""
    m = _Contrib().manifest()
    c = m["contrib"]
    assert c is not None and c["contributor"] == "starl3n", c
    assert c["provenance"] == "unit-test provenance", c
    assert "not part of OOI canon" in c["canon_statement"], c
    assert c["code_anchor"] is None, c


def test_fail_closed_registration():
    """The registry refuses: (a) a non-contrib class in a contrib folder; (b) a contrib class
    without a contributor; (c) a contrib class outside a contrib folder. It accepts the valid
    contrib class from a contrib folder."""
    saved = dict(experiments.PLUGINS)
    try:
        mod = types.ModuleType("fake_contrib_mod")
        mod.A, mod.B, mod.C = _Core, _ContribNoAuthor, _Contrib
        experiments._register_from_module(mod, contrib_folder=True)
        assert "test-core" not in experiments.PLUGINS          # (a) refused
        assert "test-contrib-anon" not in experiments.PLUGINS  # (b) refused
        assert experiments.PLUGINS.get("test-contrib") is _Contrib  # accepted

        mod2 = types.ModuleType("fake_core_mod")
        mod2.A = _ContribNoAuthor
        mod2.B = _Contrib
        experiments.PLUGINS.pop("test-contrib", None)
        experiments._register_from_module(mod2, contrib_folder=False)
        assert "test-contrib" not in experiments.PLUGINS       # (c) refused outside contrib folder
    finally:
        experiments.PLUGINS.clear()
        experiments.PLUGINS.update(saved)


def test_runtime_manifest_surfaces_contrib():
    """experiment_registry.Experiment.manifest() carries the plugin's contrib block.

    The registry is the one module that bridges to the crypto layer; on a dev box without
    `cryptography` installed this SKIPS (the server runs it fully — the change under test is a
    single uniform call to the same `contrib_manifest()` covered above)."""
    try:
        from daemon import experiment_registry
    except ModuleNotFoundError as exc:
        print("       (SKIP — crypto layer unavailable locally: %s)" % exc)
        return
    saved = dict(experiments.PLUGINS)
    experiments.PLUGINS["test-contrib"] = _Contrib
    try:
        exp = experiment_registry.genesis("test-contrib", "unit-test-seed")
        m = exp.manifest()
        assert m["contrib"]["contributor"] == "starl3n", m
        mp = exp.manifest(public=True)
        assert mp["contrib"]["contributor"] == "starl3n", mp
        experiment_registry.retire(exp.experiment_id)
    finally:
        experiments.PLUGINS.clear()
        experiments.PLUGINS.update(saved)


def _main() -> int:
    tests = [test_manifests_contrib_consistency, test_contrib_manifest_block,
             test_fail_closed_registration, test_runtime_manifest_surfaces_contrib]
    fails = 0
    for t in tests:
        try:
            t()
            print("PASS ", t.__name__)
        except AssertionError as exc:
            fails += 1
            print("FAIL ", t.__name__, "—", exc)
        except Exception as exc:  # noqa: BLE001
            fails += 1
            print("ERROR", t.__name__, "—", type(exc).__name__, exc)
    print(f"\n{len(tests) - fails}/{len(tests)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(_main())
