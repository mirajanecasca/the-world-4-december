#!/usr/bin/env python3
"""THE WORLD - Friday, 4 December 2026.

A single-image editorial poster summing up the day's world news.
Draws a 1024x1024 PNG at run time using only the Python 3 standard
library (os, struct, zlib, math). No network, no font files, no
dependencies: every letter is set with an embedded 5x7 bitmap font.

Layout, top to bottom:
  masthead  - THE WORLD, with the date underneath
  hero      - STRONGEST EL NINO: a blazing sun over a warming ocean,
              a thermometer standing in the water, and a badge with
              the forecast temperature anomaly
  stories   - three stories in large type: USA, India, Sudan
  ticker    - four short items from the rest of the day
  credit    - source line

Deterministic: the same input always produces byte-identical PNG
bytes (fixed zlib level, no timestamps, no randomness).

Usage:
    MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes entry.png into the output directory.
"""

import math
import os
import struct
import zlib

# -------------------------------------------------------------- 5x7 font ----
# Classic 5x7 pixel capitals, digits and punctuation. One string per row,
# "1" = filled cell. All-caps copy only, so no lowercase glyphs are needed.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "00000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "00000", "00000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "00000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "00000", "00000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}

# ------------------------------------------------------------------ canvas --
W, H = 1024, 1024

PAPER = (247, 243, 232)      # newsprint cream
INK = (22, 22, 26)           # near-black
FAINT = (112, 106, 94)       # muted grey for the credit line
KICKER = (196, 38, 28)       # story kicker red
WHITE = (255, 255, 255)
HERO_TOP = (222, 74, 30)     # hero sky, deep orange-red at the top
HERO_BOTTOM = (238, 122, 40)  # hero sky, brighter orange at the sea
SUN = (255, 198, 64)         # blazing sun, gold
SUN_CORE = (255, 226, 138)   # sun centre, pale gold
RAY = (255, 186, 58)         # sun rays
OCEAN = (16, 92, 152)        # warming ocean
OCEAN_DEEP = (12, 70, 122)   # ocean top edge, darker
WAVE = (120, 190, 225)       # wave crests
FOAM = (226, 242, 248)       # foam white
GLASS = (228, 240, 244)      # thermometer glass
MERCURY = (222, 44, 32)      # thermometer mercury, running high
BADGE_BG = (32, 22, 18)      # temperature badge, dark pill
BADGE_GOLD = (255, 205, 90)  # badge text and border
TICKER_BG = (18, 24, 38)     # ticker band, dark navy
TICKER_TEXT = (245, 244, 238)


def fill_rect(buf, x, y, w, h, color):
    """Fill an axis-aligned rectangle, clipped to the canvas."""
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        s = (yy * W + x0) * 3
        buf[s:s + len(row)] = row


def fill_circle(buf, cx, cy, r, color):
    """Fill a disc centred on (cx, cy) with radius r."""
    for yy in range(cy - r, cy + r + 1):
        dy = yy - cy
        dx = int(math.sqrt(r * r - dy * dy))
        fill_rect(buf, cx - dx, yy, 2 * dx + 1, 1, color)


def fill_polygon(buf, points, color):
    """Fill a polygon with a scanline fill (even-odd rule)."""
    ys = [p[1] for p in points]
    y0 = max(0, min(ys))
    y1 = min(H - 1, max(ys))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            xa, xb = int(xs[j]), int(xs[j + 1])
            fill_rect(buf, xa, y, xb - xa + 1, 1, color)


def text_width(text, scale):
    """Pixel width of a string at a given scale (6 units per glyph)."""
    return len(text) * 6 * scale


def draw_text(buf, x, y, text, scale, color):
    """Draw an all-caps string with the 5x7 bitmap font, scaled up."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "1":
                    fill_rect(buf, cx + c * scale, y + r * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx


def wrap(text, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in text.split(" "):
        nxt = word if not cur else cur + " " + word
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ----------------------------------------------------------------- sections --
def draw_masthead(buf):
    title = "THE WORLD"
    draw_text(buf, (W - text_width(title, 12)) // 2, 14, title, 12, INK)
    date = "FRIDAY, 4 DECEMBER 2026"
    draw_text(buf, (W - text_width(date, 3)) // 2, 106, date, 3, INK)
    fill_rect(buf, 40, 130, W - 80, 4, INK)


def draw_thermometer(buf, cx, top):
    """A glass thermometer standing in the ocean, mercury running high."""
    # glass tube with an ink outline
    fill_rect(buf, cx - 10, top, 20, 70, GLASS)
    fill_rect(buf, cx - 10, top, 2, 70, INK)
    fill_rect(buf, cx + 8, top, 2, 70, INK)
    fill_rect(buf, cx - 10, top, 20, 2, INK)
    # mercury column, filled almost to the top of the tube
    fill_rect(buf, cx - 6, top + 18, 12, 52, MERCURY)
    # bulb at the bottom: ink ring, then the mercury bulb
    fill_circle(buf, cx, top + 72, 22, INK)
    fill_circle(buf, cx, top + 72, 19, MERCURY)
    # tick marks on the right edge of the tube
    for dy in (20, 34, 48):
        fill_rect(buf, cx + 10, top + dy, 8, 2, INK)


def draw_hero(buf):
    top, bottom = 138, 536
    ocean_top = 430
    # sky: flat bands shading from deep orange-red to bright orange
    bands = 14
    for i in range(bands):
        y0 = top + (ocean_top - top) * i // bands
        y1 = top + (ocean_top - top) * (i + 1) // bands
        t = i / max(1, bands - 1)
        col = tuple(round(HERO_TOP[k] + (HERO_BOTTOM[k] - HERO_TOP[k]) * t)
                    for k in range(3))
        fill_rect(buf, 0, y0, W, y1 - y0, col)
    # blazing sun, top right: twelve rays, then the disc and its core
    cx, cy = 790, 270
    for k in range(12):
        a = math.pi * 2 * k / 12
        spread = 0.10
        r_in, r_out = 100, 126
        p1 = (cx + r_in * math.cos(a - spread),
              cy + r_in * math.sin(a - spread))
        p2 = (cx + r_out * math.cos(a), cy + r_out * math.sin(a))
        p3 = (cx + r_in * math.cos(a + spread),
              cy + r_in * math.sin(a + spread))
        fill_polygon(buf, [(int(p1[0]), int(p1[1])),
                           (int(p2[0]), int(p2[1])),
                           (int(p3[0]), int(p3[1]))], RAY)
    fill_circle(buf, cx, cy, 92, SUN)
    fill_circle(buf, cx, cy, 60, SUN_CORE)
    # warming ocean with rolling wave crests
    fill_rect(buf, 0, ocean_top, W, bottom - ocean_top, OCEAN)
    fill_rect(buf, 0, ocean_top, W, 8, OCEAN_DEEP)
    for j, (base, amp, col) in enumerate(
            [(448, 6, WAVE), (472, 7, WAVE), (496, 6, FOAM), (518, 5, WAVE)]):
        phase = j * 1.7
        for x in range(0, W, 3):
            y = base + int(amp * math.sin(x * 2 * math.pi / 110.0 + phase))
            fill_circle(buf, x, y, 3, col)
    # hero headline, left, in white over the orange sky
    draw_text(buf, 56, 168, "STRONGEST", 9, WHITE)
    draw_text(buf, 56, 244, "EL NINO", 9, WHITE)
    draw_text(buf, 56, 330, "STRONGEST SINCE 1950", 4, WHITE)
    draw_text(buf, 56, 370, "WMO: OFF THE CHARTS", 4, WHITE)
    # thermometer standing in the water, right side
    draw_thermometer(buf, 873, 440)
    # temperature badge: dark pill with gold text, over the ocean
    badge = "3.7 DEG C ABOVE NORMAL"
    bw = text_width(badge, 4) + 48
    fill_rect(buf, 56, 462, bw, 48, BADGE_BG)
    fill_rect(buf, 56, 462, bw, 3, BADGE_GOLD)
    fill_rect(buf, 56, 507, bw, 3, BADGE_GOLD)
    fill_rect(buf, 56, 462, 3, 48, BADGE_GOLD)
    fill_rect(buf, 56 + bw - 3, 462, 3, 48, BADGE_GOLD)
    draw_text(buf, 56 + 24, 472, badge, 4, BADGE_GOLD)


STORIES = [
    ("USA", "SENATE GRILLS NVIDIA CHIEF JENSEN HUANG OVER AI CHIPS "
            "DIVERTED TO CHINA"),
    ("INDIA", "PARLIAMENT PASSES WOMEN'S-RESERVATION BILL 177-65; "
              "LOK SABHA CEILING TO 850 SEATS"),
    ("SUDAN", "UAE QUITS THE QUAD AS UN WARNS FAMINE IS FLASHING RED "
              "IN SUDAN"),
]


def draw_stories(buf):
    """Three stories in large type, kicker in red, headline in ink."""
    x = 40
    scale = 4
    max_chars = (W - 2 * x) // (6 * scale)
    y = 560
    for idx, (kicker, headline) in enumerate(STORIES):
        lines = wrap(kicker + " - " + headline, max_chars)
        prefix = kicker + " - "
        for li, line in enumerate(lines):
            if li == 0:
                draw_text(buf, x, y, prefix, scale, KICKER)
                draw_text(buf, x + text_width(prefix, scale), y,
                          line[len(prefix):], scale, INK)
            else:
                draw_text(buf, x, y, line, scale, INK)
            y += 36
        if idx < len(STORIES) - 1:
            y += 8
            fill_rect(buf, x, y, W - 2 * x, 3, INK)
            y += 15


TICKER = [
    "TURKEY 5.5 QUAKE IN CORUM - NEPAL 5,366 FLOOD DEATHS",
    "GUKESH DRAWS GAME 7 OF WORLD CHESS CHAMPIONSHIP",
    "KIM JONG UN IN BEIJING",
]


def draw_ticker(buf):
    fill_rect(buf, 0, 868, W, 116, TICKER_BG)
    fill_rect(buf, 0, 868, W, 3, BADGE_GOLD)
    y = 882
    for line in TICKER:
        draw_text(buf, (W - text_width(line, 3)) // 2, y, line, 3,
                  TICKER_TEXT)
        y += 33


def draw_credit(buf):
    line = "SOURCES: WMO / REUTERS / CNN / BBC / THE HINDU"
    draw_text(buf, (W - text_width(line, 2)) // 2, 998, line, 2, FAINT)


# --------------------------------------------------------------------- png ---
def png_chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(buf):
    """Encode the RGB canvas as a PNG (filter 0 on every scanline)."""
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + png_chunk(b"IHDR", ihdr)
            + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + png_chunk(b"IEND", b""))


def output_dir():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip() or "/output"
    try:
        os.makedirs(d, exist_ok=True)
        return d
    except OSError:
        os.makedirs("out", exist_ok=True)
        return "out"


def main():
    buf = bytearray(bytes(PAPER) * (W * H))
    draw_masthead(buf)
    draw_hero(buf)
    fill_rect(buf, 0, 540, W, 3, INK)
    draw_stories(buf)
    draw_ticker(buf)
    draw_credit(buf)
    data = encode_png(buf)
    path = os.path.join(output_dir(), "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
