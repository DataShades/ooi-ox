#!/usr/bin/env python3
"""
Figure-2 coincidence generator — the dyadic projection vs the prime network mask.

Two points leave the origin together at the same speed: A on the TRIADIC loop
``(0,0) -> (5,2) -> (11,1) -> (0,0)``, B on the DYADIC projected loop = the bus line
``(0,0) -> (11.5,0.5) -> (0,0)``.  A arrives at the yellow dot once per FULL lap (period T); B's bus
line runs THROUGH the prime-network-mask enclosure (2,0)-(5,1) -- two windows per lap (outbound +
return), each ~3 arc-units wide.  Same speed, so each lap the SLIP ``T - D`` walks B's phase forward --
the question is: at A's once-per-lap arrival, how many times is B found inside the mask?

The yellow dot is CONSTRUCTED (construct_yellow_perp): a line AAA from (3.15, 0), perpendicular to
the bus line BBB (0,0)-(11.5,0.5), continued until it meets CCC (0,0)-(5,2) -- which is A's first
edge, so the dot lands ON A's loop at (3.096, 1.238), arc 3.335.

This generator answers it for ANY loops / mask / yellow-dot:
  * solves B's mask windows (the arcs where the dyadic path is inside the box),
  * steps A's yellow-dot phase by the slip across the beat,
  * counts the coincidences and reports the laps + whether outbound or return.

Read-only geometry; deterministic.  Run from the project root:
    python figure2_coincidence.py [--mask X0 Y0 X1 Y1] [--yellow construct|origin|apex|node|ARC] [--laps N]

Defaults reproduce Figure 2: A loop (0,0)-(5,2)-(11,1), mask (2,0)-(5,1), the constructed yellow dot
-> 12 catches over one beat (resonant), first catch lap 1 (outbound) (T=22.51, D=23.02, beat ~45 laps).
"""

import argparse
import math

TRIADIC = [(0.0, 0.0), (5.0, 2.0), (11.0, 1.0)]      # A's loop (closed): 0,0 -> 5,2 -> 11,1
DYADIC = [(0.0, 0.0), (11.5, 0.5)]                    # B's projected loop = the bus line (out-and-back)


def loop_length(v):
    return sum(math.dist(a, b) for a, b in zip(v, v[1:] + v[:1]))


def pos_on(v, arc):
    """Position at arc-length `arc` along the closed loop through v (returns to v[0])."""
    segs = list(zip(v, v[1:] + v[:1]))
    L = sum(math.dist(a, b) for a, b in segs)
    arc %= L
    for a, b in segs:
        d = math.dist(a, b)
        if arc <= d:
            t = arc / d if d else 0.0
            return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        arc -= d
    return v[0]


def construct_yellow_perp(x0=3.15, bus=((0.0, 0.0), (11.5, 0.5)),
                          target=((0.0, 0.0), (5.0, 2.0))):
    """The yellow dot by the perpendicular construction (the precise figure recipe): line AAA from
    (x0, 0), PERPENDICULAR to `bus` (BBB), continued until it meets `target` (CCC).  Returns the
    meeting point (or None if AAA is parallel to CCC).  Defaults: x0=3.15, BBB=(0,0)-(11.5,0.5),
    CCC=(0,0)-(5,2) -- which is A's first edge, so the dot lands on A's loop at (3.096, 1.238)."""
    (bx0, by0), (bx1, by1) = bus
    d = (-(by1 - by0), (bx1 - bx0))                    # AAA direction = perpendicular to BBB
    p = (x0, 0.0)
    (cx0, cy0), (cx1, cy1) = target
    cd = (cx1 - cx0, cy1 - cy0)
    den = d[0] * (-cd[1]) - d[1] * (-cd[0])
    if abs(den) < 1e-12:
        return None
    rx, ry = cx0 - p[0], cy0 - p[1]
    t = (rx * (-cd[1]) - ry * (-cd[0])) / den
    return (p[0] + d[0] * t, p[1] + d[1] * t)


def closest_arc(loop, point, ds=1e-3):
    """The arc-length on `loop` of the closest approach to `point` (+ that distance).  For a dot ON
    the loop the distance is ~0; for one off the loop this is the once-per-lap nearest moment."""
    L = loop_length(loop)
    best = (1e18, 0.0)
    n = int(L / ds)
    for i in range(n + 1):
        a = i * ds
        dist = math.dist(pos_on(loop, a), point)
        if dist < best[0]:
            best = (dist, a)
    return best[1], best[0]


def mask_windows(loop, mask, ds=2e-4):
    """The arc intervals where `loop` is inside `mask`=(x0,y0,x1,y1) — B's clip windows, in arc
    order (so the first is the outbound pass, the second the return)."""
    x0, y0, x1, y1 = mask
    L = loop_length(loop)
    def inside(p):
        return x0 <= p[0] <= x1 and y0 <= p[1] <= y1
    wins, start, n = [], None, int(L / ds)
    for i in range(n + 1):
        a = i * ds
        m = inside(pos_on(loop, a))
        if m and start is None:
            start = a
        if (not m) and start is not None:
            wins.append((start, (i - 1) * ds))
            start = None
    if start is not None:
        wins.append((start, n * ds))
    return wins


def coincidences(triadic, dyadic, mask, yellow_arc, laps=None):
    """How many of A's once-per-lap yellow-dot arrivals find B inside the mask, over `laps`
    (default: one beat = D/|T-D|).  Returns (count, [(lap, 'out'|'return', phase)], context)."""
    T, D = loop_length(triadic), loop_length(dyadic)
    wins = mask_windows(dyadic, mask)
    beat = D / abs(T - D) if T != D else float("inf")
    if laps is None:
        laps = round(beat)
    hits = []
    for k in range(1, laps + 1):
        phase = (k * T + yellow_arc) % D           # B's phase at A's k-th yellow-dot arrival
        for j, (a, b) in enumerate(wins):
            if a <= phase <= b:
                hits.append((k, "out" if j == 0 else "return", round(phase, 3)))
    return len(hits), hits, {"T": T, "D": D, "slip": T - D, "beat": beat,
                             "windows": wins, "laps": laps}


def resolve_yellow(spec, triadic):
    """A yellow-dot arc on A's loop: 'construct' (the figure recipe -> the dot on A's first edge),
    'origin' (loop-close), 'apex' (the (5,2) vertex), 'node' (11,1), or a raw arc-length."""
    if spec == "construct":
        return closest_arc(triadic, construct_yellow_perp())[0]
    presets = {
        "origin": 0.0,
        "apex": math.dist(triadic[0], triadic[1]),
        "node": math.dist(triadic[0], triadic[1]) + math.dist(triadic[1], triadic[2]),
    }
    return presets[spec] if spec in presets else float(spec)


def main():
    ap = argparse.ArgumentParser(description="Figure-2 dyadic-vs-prime-mask coincidence count.")
    ap.add_argument("--mask", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"),
                    default=[2, 0, 5, 1], help="mask box corners (default: 2 0 5 1)")
    ap.add_argument("--yellow", default="construct",
                    help="yellow-dot: construct|origin|apex|node or a raw arc (default: construct)")
    ap.add_argument("--laps", type=int, default=None, help="laps to scan (default: one beat)")
    a = ap.parse_args()
    mask = (a.mask[0], a.mask[1], a.mask[2], a.mask[3])
    yellow = resolve_yellow(a.yellow, TRIADIC)
    n, hits, ctx = coincidences(TRIADIC, DYADIC, mask, yellow, a.laps)
    if a.yellow == "construct":
        yd = construct_yellow_perp()
        print(f"yellow dot (constructed) = ({yd[0]:.4f}, {yd[1]:.4f})  on A's loop at arc {yellow:.4f}")
    print(f"triadic T = {ctx['T']:.4f}   dyadic D = {ctx['D']:.4f}   slip T-D = {ctx['slip']:.4f}   "
          f"beat = {ctx['beat']:.2f} laps")
    print(f"mask {mask}  yellow-arc {yellow:.3f}  ->  B mask windows "
          f"{[(round(x, 3), round(y, 3)) for x, y in ctx['windows']]}")
    print(f"\nB found in the mask at A's yellow-dot arrival: {n} time(s) over {ctx['laps']} laps")
    for k, leg, ph in hits:
        print(f"   lap {k:3d}  ({leg}, phase {ph})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
