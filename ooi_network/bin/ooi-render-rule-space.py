#!/usr/bin/env python3
"""
ooi-render-rule-space -- the narrative gallery for Holographic Relativity III (oxexp-rule-space).
==================================================================================================
Renders the three theorem-images that lead the /rule-space page.  Every pixel is a bit of the
actual evolution -- these are READOUTS of the engine (daemon/rule_space.py), not illustrations:

  rule-space-seven-arms.png   rule 110's settled 630-tick orbit in polar (angle = the 84-ring,
                              radius = time, one hue per 90-tick layer).  The measured symmetry
                              row(t+90) = rot(row(t), 60) + the ring closure 84/gcd(60,84) = 7
                              render as seven layers closing the orbit: 630 = 90 x 7.
  rule-space-diode.png        110 (teal) | 137 (coral) | their XOR (gold) from the same single
                              seed, time flowing left->right.  complement(110) = 137; the
                              differential settles at density 4/7 = 1 - s_bar(110) = 1 - 3/7.
  rule-space-atlas-256.png    all 256 rules, row-major, first 84 ticks each; tint = the measured
                              reading at budget 4096 (teal settled / grey frozen / coral foam);
                              gold frames = the 110 family {110,124,137,193}; blue = {163,177}
                              (the only other members of the E-band [0.17, 0.25]).

    python ooi_network/bin/ooi-render-rule-space.py          # writes into docs/figures/

Deterministic end to end: stdlib PNG writer (struct + zlib, no graphics libraries) over the
frozen engine -- regenerating produces byte-identical files.  The figures are committed; the
page serves them via /atlas/asset (the whitelisted figures route).
"""
import math
import struct
import sys
import zlib
from pathlib import Path

OOI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OOI))
from daemon import rule_space as RS  # noqa: E402  (path bootstrap above)

FIGDIR = OOI / "client" / "causal" / "figures"   # runtime gallery assets live WITH the page
                                                 # (the public edition ships them; docs/figures
                                                 # keeps the doc illustrations, private origin)
N = 84


def png_bytes(w, h, rows):
    """Minimal 8-bit RGB PNG encoder (deterministic: fixed filter 0, zlib level 9)."""
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def hx(s):
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


# The Earthen-Night palette (client/shared/ooi.css) -- the page and the figures share one language.
BG = hx("#15100c"); EDGE = hx("#3a2e24")
TEAL = hx("#6ee7b7"); GOLD = hx("#d9b36a"); CORAL = hx("#f0997b")
ACC = hx("#8ab4d8"); GRAY = hx("#b4b2a9")
HUES7 = [hx(c) for c in ("#6ee7b7", "#86efac", "#e8dcc8", "#d9b36a",
                         "#f0997b", "#b3a4f0", "#8ab4d8")]


def render_seven_arms():
    """Rule 110's settled orbit, polar: the sevenfold ring closure made visible."""
    rows110 = RS._evolve(110, RS.seed_row("single"), 1128)
    orbit = rows110[498:1128]                      # tau 498 -> the 630-tick orbit
    W = H = 1400
    r0, rmax = 64.0, 688.0
    dr = (rmax - r0) / 630.0
    cx = cy = W / 2.0
    img = []
    for py in range(H):
        row = bytearray()
        dy = py + 0.5 - cy
        for px in range(W):
            dx = px + 0.5 - cx
            r = math.sqrt(dx * dx + dy * dy)
            c = BG
            if r0 <= r < rmax:
                t = int((r - r0) / dr)
                if 0 <= t < 630:
                    th = math.atan2(dy, dx)
                    cell = int(((th / (2 * math.pi)) % 1.0) * N) % N
                    if (orbit[t] >> cell) & 1:
                        base = HUES7[t // 90]      # one hue per 90-tick layer
                        f = 0.72 + 0.28 * (t / 630.0)
                        c = (int(base[0] * f), int(base[1] * f), int(base[2] * f))
            row += bytes(c)
        img.append(row)
    return png_bytes(W, H, img)


def render_diode():
    """110 | 137 | XOR from the same seed, time flowing left->right (the 4/7 gap)."""
    ticks, s = 620, 2
    a_rows = RS._evolve(110, RS.seed_row("single"), ticks)
    b_rows = RS._evolve(137, RS.seed_row("single"), ticks)
    d_rows = [x ^ y for x, y in zip(a_rows, b_rows)]
    pw, ph, gut = (ticks + 1) * s, N * s, 24
    w, h = pw, ph * 3 + gut * 2
    img = [bytearray(bytes(BG) * w) for _ in range(h)]

    def blit(panel_rows, color, y0):
        for t, rr in enumerate(panel_rows):
            for i in range(N):
                if (rr >> i) & 1:
                    for sy in range(s):
                        yy = y0 + (N - 1 - i) * s + sy
                        off = (t * s) * 3
                        for sx in range(s):
                            img[yy][off + sx * 3:off + sx * 3 + 3] = bytes(color)

    blit(a_rows, TEAL, 0)
    blit(b_rows, CORAL, ph + gut)
    blit(d_rows, GOLD, 2 * (ph + gut))
    return png_bytes(w, h, img)


def render_atlas():
    """All 256 rules, tinted by the measured reading at budget 4096."""
    sw = RS.sweep(4096)
    reading = {}
    for x in sw["table"]:
        reading[x["rule"]] = ("frozen" if (x["settled"] and x["period"] == 1)
                              else ("band" if x["settled"] else "foam"))
    fam = {110, 124, 137, 193}
    eband_extra = {163, 177}
    tile, b, gap = 84, 3, 4
    cellw = tile + 2 * b + gap
    w = h = 16 * cellw + gap
    img = [bytearray(bytes(BG) * w) for _ in range(h)]
    for rule in range(256):
        gx, gy = rule % 16, rule // 16
        x0, y0 = gap + gx * cellw, gap + gy * cellw
        onc = {"band": TEAL, "frozen": GRAY, "foam": CORAL}[reading[rule]]
        bc = GOLD if rule in fam else (ACC if rule in eband_extra else EDGE)
        for yy in range(y0, y0 + tile + 2 * b):
            for xx in (list(range(x0, x0 + b)) + list(range(x0 + tile + b, x0 + tile + 2 * b))):
                img[yy][xx * 3:xx * 3 + 3] = bytes(bc)
        for yy in (list(range(y0, y0 + b)) + list(range(y0 + tile + b, y0 + tile + 2 * b))):
            for xx in range(x0, x0 + tile + 2 * b):
                img[yy][xx * 3:xx * 3 + 3] = bytes(bc)
        row = RS.seed_row("single")
        for t in range(tile):
            for i in range(N):
                if (row >> i) & 1:
                    xx, yy = x0 + b + i, y0 + b + t
                    img[yy][xx * 3:xx * 3 + 3] = bytes(onc)
            row = RS.step(row, rule)
    return png_bytes(w, h, img)


def main():
    FIGDIR.mkdir(parents=True, exist_ok=True)
    for name, fn in (("rule-space-seven-arms.png", render_seven_arms),
                     ("rule-space-diode.png", render_diode),
                     ("rule-space-atlas-256.png", render_atlas)):
        data = fn()
        (FIGDIR / name).write_bytes(data)
        print("wrote %s (%d bytes)" % (name, len(data)))


if __name__ == "__main__":
    main()
