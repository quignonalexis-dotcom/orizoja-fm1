#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""The ORIZOJA-FM1 boot splash: a four-bar waveform (the four tracks: blue, green, yellow,
orange) over a monoline ORIZOJA wordmark whose letters cycle the track colours.

Same output format as tools/gen_logo.py (16-colour palette, RGB565, RLE runs of
(run - 1) << 4 | colour), so firmware/src/splash.c reads it unchanged:

  tools/gen_orizoja_logo.py OUT.h
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

BLUE, GREEN, YELLOW, ORANGE = (40, 124, 255), (30, 204, 112), (255, 198, 24), (255, 98, 26)
WHITE, BLACK = (242, 242, 242), (0, 0, 0)
TRACKS = [BLUE, GREEN, YELLOW, ORANGE]

SPLASH_W, SPLASH_H = 240, 188

# ---- the wordmark: monoline capitals in a 72-unit x-height, stroke 12 -----------------------
XH, SW = 72, 12
# each letter draws in unit coords (x from its left edge, y 0 at the x-height's top) into a mask;
# (advance, draw). The mask is tinted with the letter's colour, the track colours cycling.
def l_o(d, K):
    d.ellipse([3 * K, 3 * K, 48 * K, (XH - 3) * K], outline=255, width=int(SW * K))

def l_r(d, K):
    w = int(SW * K)
    d.line([w // 2, 0, w // 2, XH * K - w // 2], fill=255, width=w)
    d.arc([0, 0, 40 * K, 40 * K], start=270, end=90, fill=255, width=w)
    d.line([22 * K, 40 * K, 40 * K, XH * K], fill=255, width=w)

def l_i(d, K):
    w = int(SW * K)
    d.line([w // 2, 0, w // 2, XH * K], fill=255, width=w)

def l_z(d, K):
    w = int(SW * K)
    d.line([0, w // 2, 40 * K, w // 2], fill=255, width=w)
    d.line([40 * K, w // 2, 0, (XH - 1) * K - w // 2], fill=255, width=w)
    d.line([0, (XH - 1) * K - w // 2, 40 * K, (XH - 1) * K - w // 2], fill=255, width=w)

def l_j(d, K):
    w = int(SW * K)
    d.line([30 * K + w // 2, 0, 30 * K + w // 2, 44 * K], fill=255, width=w)
    d.arc([0, 24 * K, 30 * K + w, 72 * K], start=0, end=180, fill=255, width=w)

def l_a(d, K):
    w = int(SW * K)
    d.line([0, XH * K, 22 * K, 0], fill=255, width=w)
    d.line([22 * K, 0, 44 * K, XH * K], fill=255, width=w)
    d.line([8 * K, 48 * K, 36 * K, 48 * K], fill=255, width=w)

LETTERS = [(54, l_o), (52, l_r), (26, l_i), (46, l_z), (54, l_o), (54, l_j), (54, l_a)]
GAP = 12
WORD_W = sum(a for a, _ in LETTERS) + GAP * (len(LETTERS) - 1)
WORD_X0 = (SPLASH_W - WORD_W * 0.5) / 2          # final-scale px of the wordmark's left edge
WORD_Y0 = 116                                     # final-scale px of the x-height's top


def draw_word(im, K, ss):
    x = WORD_X0                                    # final-scale px, advanced by the letters
    for i, (adv, fn) in enumerate(LETTERS):
        mask = Image.new("L", im.size, 0)
        md = ImageDraw.Draw(mask)
        # the letter draws at (x * ss, WORD_Y0 * ss) supersampled, K = units -> supersampled px
        off = x * ss
        top = WORD_Y0 * ss
        md_translate = _Shifted(md, off, top)
        fn(md_translate, K)
        solid = Image.new("RGB", im.size, TRACKS[i % 4])
        im.paste(solid, (0, 0), mask)
        x += (adv + GAP) * 0.5


class _Shifted:
    """an ImageDraw-like view of `d` shifted by (dx, dy) supersampled px"""
    def __init__(self, d, dx, dy):
        self._d, self._dx, self._dy = d, dx, dy
    def line(self, pts, **kw):
        self._d.line([(pts[0] + self._dx, pts[1] + self._dy), (pts[2] + self._dx, pts[3] + self._dy)], **kw)
    def ellipse(self, box, **kw):
        self._d.ellipse([box[0] + self._dx, box[1] + self._dy, box[2] + self._dx, box[3] + self._dy], **kw)
    def arc(self, box, **kw):
        self._d.arc([box[0] + self._dx, box[1] + self._dy, box[2] + self._dx, box[3] + self._dy], **kw)


def draw_bars(d, ss):
    # four rounded bars, the tracks' colours, heights like a beat's levels, centred
    heights = [44, 76, 58, 88]                     # px at final scale
    w, gap = 18, 14
    total = 4 * w + 3 * gap
    x = (SPLASH_W - total) / 2
    base = 96                                      # the bars grow up from y 96
    for i, h in enumerate(heights):
        d.rounded_rectangle([x * ss, (base - h) * ss, (x + w) * ss, base * ss], radius=w / 2 * ss, fill=TRACKS[i])
        x += w + gap


def rgb565(c):
    r, g, b = c
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)


def splash_header(path):
    ss = 4
    K = 0.5 * ss                                   # the splash draws at half the unit scale
    im = Image.new("RGB", (SPLASH_W * ss, SPLASH_H * ss), BLACK)
    d = ImageDraw.Draw(im)
    draw_bars(d, ss)
    draw_word(im, K, ss)
    im = im.resize((SPLASH_W, SPLASH_H), Image.LANCZOS)
    # a fixed palette: black, white, and each track colour at 1/3, 2/3 and full (the anti-aliased edges)
    cols = [BLACK, WHITE]
    for c in TRACKS:
        cols += [tuple(round(v * f) for v in c) for f in (1 / 3, 2 / 3, 1.0)]
    src = im.tobytes()
    px = []
    cache = {}
    for i in range(0, len(src), 3):
        p = (src[i], src[i + 1], src[i + 2])
        if p not in cache:
            cache[p] = min(range(len(cols)), key=lambda k: sum((p[j] - cols[k][j]) ** 2 for j in range(3)))
        px.append(cache[p])
    rle = bytearray()                              # (run - 1) << 4 | index, runs of 1..16
    i = 0
    while i < len(px):
        j = i
        while j < len(px) and px[j] == px[i] and j - i < 16:
            j += 1
        rle.append(((j - i - 1) << 4) | px[i])
        i = j
    L = ["/* generated by tools/gen_orizoja_logo.py: the ORIZOJA-FM1 boot splash */", "#pragma once",
         "#include <stdint.h>",
         f"#define SLOOP_SPLASH_W {SPLASH_W}", f"#define SLOOP_SPLASH_H {SPLASH_H}",
         "static const uint16_t SLOOP_SPLASH_PAL[16] = {" + ", ".join(f"0x{rgb565(c):04X}" for c in cols) + "};",
         f"static const uint8_t SLOOP_SPLASH_RLE[{len(rle)}] = {{"]
    for k in range(0, len(rle), 24):
        L.append("    " + ", ".join(str(b) for b in rle[k:k + 24]) + ",")
    L.append("};")
    Path(path).write_text("\n".join(L) + "\n")
    # a preview beside it, to see what the boot screen shows
    Path(path).with_suffix(".png").write_bytes(b"")
    im.save(Path(path).with_suffix(".png"))
    print(f"logo: splash {SPLASH_W}x{SPLASH_H}, {len(rle)} B RLE -> {path}")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        splash_header(sys.argv[1])
    else:
        sys.exit(__doc__)
