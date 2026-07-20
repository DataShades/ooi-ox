#!/usr/bin/env python3
"""Tests for the Figure-2 coincidence generator (figure2_coincidence.py).

Pins the dynamical reading of the slip on the canonical geometry: A loops (0,0)->(5,2)->(11,1),
B on the dyadic projected loop = the bus line (0,0)->(11.5,0.5); same speed.  The yellow dot is
constructed (a perpendicular from (3.15,0) to that bus line, meeting A's first edge), and the slip
walks B's phase so the dyadic bus line -- which runs THROUGH the prime-network-mask (2,0)-(5,1) --
is caught at A's yellow-dot arrivals.

Run from the project root:
    python ooi_network/tests/test_figure2_coincidence.py
"""

import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO))

import figure2_coincidence as F                                # noqa: E402


def test_loop_geometry_5_2():
    """A's canonical loop 0,0 -> 5,2 -> 11,1 has T=22.51 -- SHORTER than the dyadic bus D=23.02."""
    T, D = F.loop_length(F.TRIADIC), F.loop_length(F.DYADIC)
    assert round(T, 2) == 22.51 and round(D, 2) == 23.02, (T, D)
    assert T < D                                                 # the triadic is the shorter loop


def test_yellow_dot_construction_lands_on_As_loop():
    """The figure recipe -- AAA from (3.15,0) perpendicular to BBB (0,0)-(11.5,0.5), continued to
    CCC (0,0)-(5,2) -- puts the yellow dot at (3.096, 1.238), ON A's first edge (0,0)->(5,2)."""
    y = F.construct_yellow_perp()
    assert (round(y[0], 3), round(y[1], 3)) == (3.096, 1.238), y
    arc, dist = F.closest_arc(F.TRIADIC, y)
    assert dist < 1e-3, dist                                     # it lands on the loop
    assert round(arc, 3) == 3.335, arc


def test_dyadic_bus_passes_through_the_mask():
    """B's dyadic bus line RUNS THROUGH the prime mask (2,0)-(5,1) -- two wide windows (outbound +
    return), each ~3 arc-units, not a graze.  With A through (5,2) and the constructed yellow dot the
    dot is resonant: caught at A's first arrival (lap 1, outbound) and 12 times over one beat."""
    arc = F.resolve_yellow("construct", F.TRIADIC)
    wins = F.mask_windows(F.DYADIC, (2, 0, 5, 1))
    assert len(wins) == 2, wins
    assert wins[0][1] - wins[0][0] > 2.5, wins                   # pass-through, not graze
    n, hits, _ = F.coincidences(F.TRIADIC, F.DYADIC, (2, 0, 5, 1), arc)   # one beat (~45 laps)
    assert n == 12, (n, hits)
    assert hits[0][0] == 1 and hits[0][1] == "out", hits
    assert F.coincidences(F.TRIADIC, F.DYADIC, (2, 0, 5, 1), arc, 10)[0] == 2   # laps 1, 2


def _main() -> int:
    tests = [test_loop_geometry_5_2,
             test_yellow_dot_construction_lands_on_As_loop,
             test_dyadic_bus_passes_through_the_mask]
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
