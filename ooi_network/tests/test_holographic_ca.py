#!/usr/bin/env python3
"""
Tests for oxexp-holographic-relativity — Phase A (Alpha 10).

Design: docs/oxexp-holographic-relativity-design.md.  A faithful port of the LDD
Holographic Relativistic CA Engine.  All pure / in-process.

Covers:
  * FIDELITY — bit-exact to Steven's corrected exports (entropy 5/4/7/6 at local_vdf=110,
    SeedFrameA/B, delta=-110/-109/-108/-107; Observer A a still life; Observer B -> 0),
  * the engine — determinism, shapes, the toroidal CA, ticks_b floor, the anvil filter,
  * the plugin — discovery, Z=500 engine, the settings schema.

Run from the project root:
    python ooi_network/tests/test_holographic_ca.py
Exit code 0 = all pass, 1 = failure.
"""

import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

import experiments                                          # noqa: E402
from daemon import holographic_ca as hca                    # noqa: E402


def _A():
    return hca.seed_grid("checkerboard")


def _B():
    return hca.seed_grid("stripes")


# ── Fidelity to the Mathematica reference (algorithmic invariants) ───────────

def test_designed_seeds_are_still_lifes():
    """The designed seeds are fixed points of the CA — checkerboard = "perfect dyadic
    still life", stripes = "ordered stable lattice" (Steven's labels). So with these
    seeds the observer frames hold across delta, and any cadence lives only in the
    cage/exhaust (the holographic signature)."""
    assert hca._tick(_A()) == _A(), "checkerboard must be a still life"
    assert hca._tick(_B()) == _B(), "stripes must be a still life"
    a, b = _A(), _B()
    assert all(hca.evaluate(a, b, 110, d)["frame_a"] == a for d in (-110, 0, 110))


def test_evolving_frames_shear_and_cadence():
    """Under evolving (vacuum) frames the anvil shears isolated bits and the entropy
    carries a cadence over delta — the engine reproduces the reference's *dynamics*."""
    a, b = hca.seed_grid("vacuum", "A"), hca.seed_grid("vacuum", "B")
    ent = [hca.evaluate(a, b, 110, d)["entropy"] for d in range(-110, -100)]
    assert any(e > 0 for e in ent), "the anvil must shear under evolving frames"
    assert len(set(ent)) > 1, "entropy must carry a cadence (vary over delta)"


# Steven's corrected reference exports — the exact seed grids + observed values.
_REF_A = [[1, 0, 1, 0, 1, 0], [0, 0, 0, 0, 0, 0], [1, 0, 1, 0, 1, 0],
          [0, 0, 0, 0, 0, 0], [1, 0, 1, 0, 1, 0], [0, 0, 0, 0, 0, 0]]
_REF_B = [[0, 1, 0, 0, 1, 1], [0, 0, 1, 1, 1, 0], [0, 0, 1, 0, 1, 1],
          [0, 0, 0, 1, 1, 0], [1, 0, 0, 1, 0, 0], [0, 0, 1, 0, 0, 0]]


def test_reproduces_reference_exports_bit_exact():
    """BIT-EXACT to Steven's corrected exports: SeedFrameA/B at local_vdf=110, delta
    -110/-109/-108/-107 -> entropy 5/4/7/6, with Observer A a still life and Observer B
    annihilating to all-zero by ticks_b=2 (delta=-108) and staying there."""
    a, b = [r[:] for r in _REF_A], [r[:] for r in _REF_B]
    assert [hca.evaluate(a, b, 110, d)["entropy"] for d in (-110, -109, -108, -107)] == [5, 4, 7, 6]
    assert hca.evaluate(a, b, 110, -110)["frame_a"] == _REF_A      # Observer A holds (still life)
    z = [[0] * 6 for _ in range(6)]
    assert hca.evaluate(a, b, 110, -108)["frame_b"] == z           # Observer B -> all-zero (M^2 B = 0)
    assert hca.evaluate(a, b, 110, -107)["frame_b"] == z           # …and stays there


# ── The engine ───────────────────────────────────────────────────────────────

def test_sweep_matches_per_delta_and_reference():
    """The sweep cadence equals the per-delta evaluations (the incremental optimisation is
    faithful) and includes the bit-exact reference head 5/4/7/6 at delta -110..-107."""
    a, b = [r[:] for r in _REF_A], [r[:] for r in _REF_B]
    rows = hca.sweep(a, b, 110, -110, -105)
    assert [r["delta_vdf"] for r in rows] == list(range(-110, -104))
    for r in rows:                                    # matches the (slower) per-delta path
        assert r["entropy"] == hca.evaluate(a, b, 110, r["delta_vdf"])["entropy"]
    assert [r["entropy"] for r in rows[:4]] == [5, 4, 7, 6]


def test_deterministic_and_shaped():
    out1 = hca.evaluate(_A(), _B(), 42, -7)
    out2 = hca.evaluate(_A(), _B(), 42, -7)
    assert out1 == out2, "evaluation must be deterministic"
    assert len(out1["frame_a"]) == 6 and len(out1["frame_a"][0]) == 6
    assert len(out1["microstate"]) == 4 and len(out1["microstate"][0]) == 21
    assert len(out1["exhaust"]) == 4 and len(out1["exhaust"][0]) == 21


def test_ticks_b_floors_at_zero():
    # delta below -local_vdf -> Observer B sits at its seed (proper time 0)
    out = hca.evaluate(_A(), _B(), 110, -200)
    assert out["ticks_b"] == 0 and out["ticks_a"] == 110
    assert out["frame_b"] == _B()                       # B unevolved


def test_toroidal_ca_zero_is_fixed_point():
    zero = [[0] * 6 for _ in range(6)]
    assert hca._tick(zero) == zero                      # all-0 -> all-0 (self + Σ8 = 0)


def test_anvil_shears_isolated_bits():
    cage = [[0] * 21 for _ in range(4)]
    cage[0][0] = 1                                       # isolated -> sheared
    cage[2][5] = 1; cage[2][6] = 1                       # adjacent pair -> both survive
    out = hca._anvil(cage)
    assert out[0][0] == 0, "an isolated 1 is sheared (2 locks 1)"
    assert out[2][5] == 1 and out[2][6] == 1, "a 1 with a neighbour survives"


def test_entropy_counts_sheared_bits():
    out = hca.evaluate(_A(), _B(), 110, -110)
    cage_ones = sum(map(sum, out["microstate"])) + sum(map(sum, out["exhaust"]))
    micro_ones = sum(map(sum, out["microstate"]))
    assert out["entropy"] == cage_ones - micro_ones     # entropy = removed bits


def test_seeds():
    assert hca.seed_grid("checkerboard")[0] == [1, 0, 1, 0, 1, 0]
    s = hca.seed_grid("stripes")
    assert s[0] == [1, 1, 1, 1, 1, 1] and s[1] == [0, 0, 0, 0, 0, 0]
    # vacuum is deterministic given the salt (reproducible runs)
    assert hca.seed_grid("vacuum", "exp_x") == hca.seed_grid("vacuum", "exp_x")
    assert hca.seed_grid("vacuum", "exp_x") != hca.seed_grid("vacuum", "exp_y")


# ── The plugin ───────────────────────────────────────────────────────────────

def test_plugin_discovery_and_settings():
    cls = experiments.get("holographic_relativity")
    assert cls is not None, "oxexp-holographic-relativity must be discovered"
    p = cls()
    assert p.physics_engine == "causal_set"             # rides Z=500, no new engine
    names = {s.name for s in p.settings_schema()}
    assert {"seed_a", "seed_b", "local_vdf_max", "delta_range"} <= names
    assert p.capture_route("exp_x") == "/relativity?experiment_id=exp_x"


def _main() -> int:
    tests = [
        test_designed_seeds_are_still_lifes,
        test_evolving_frames_shear_and_cadence,
        test_reproduces_reference_exports_bit_exact,
        test_sweep_matches_per_delta_and_reference,
        test_deterministic_and_shaped,
        test_ticks_b_floors_at_zero,
        test_toroidal_ca_zero_is_fixed_point,
        test_anvil_shears_isolated_bits,
        test_entropy_counts_sheared_bits,
        test_seeds,
        test_plugin_discovery_and_settings,
    ]
    failures = 0
    for t in tests:
        try:
            t()
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {t.__name__}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"ERROR {t.__name__}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS  {t.__name__}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_main())
