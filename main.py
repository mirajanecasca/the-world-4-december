# the-world-4-december — make.fun news-image-20261204
#
# Sums up Friday 4 December 2026's world news in one 1024x1024 image.
# Pure Python 3 standard library only (zlib, struct, os): no network, no
# fonts, no third-party packages. The poster is drawn at run time from the
# NEWS data embedded below and a 5x7 bitmap font embedded in this file, so
# the program is fully self-contained and deterministic: two runs write
# byte-identical PNGs.
#
# Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# The grader runs it with /output as the output directory.

import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- palette ---
PAPER = (246, 241, 231)     # warm newsprint
INK = (20, 20, 20)          # near-black headline ink
NAVY = (22, 35, 61)         # tag chips / dark band
RED = (179, 18, 42)         # masthead rule, accents
SKY_TOP = (186, 58, 16)     # hero sky, top (scorched orange-red)
SKY_BOT = (238, 158, 48)    # hero sky, bottom (heat gold)
SUN = (255, 196, 66)        # blazing sun
SUN_CORE = (255, 222, 120)  # sun centre
SEA_TOP = (0, 96, 118)      # ocean, top
SEA_BOT = (0, 58, 84)       # ocean, bottom
MERCURY = (200, 24, 40)     # thermometer mercury
THERM = (250, 246, 238)     # thermometer tube
GOLD = (217, 164, 65)       # badge
GOLD_LT = (232, 185, 90)
WHITE = (255, 255, 255)
GREY = (110, 104, 92)       # footer credit
RULE = (201, 191, 169)      # hairline rules
BLACK = (17, 17, 17)        # ticker band

# ------------------------------------------------------------- news data ----
# Researched 4 Dec 2026 (WIB) from WMO/UN, Reuters, AP, CNN, BBC, The Hindu
# and Indian press. See README.md for the source list. Wording is kept to
# what was reported. Events of 3 Dec in the Americas and Europe are 4 Dec
# in Asia-Pacific time zones, which the rules allow ("on 4 December 2026
# in any time zone"): the US Senate hearing ran 10:00 ET on 3 Dec, which
# is 4 Dec 00:00 WIB; the WMO briefing was published 19:22 UTC on 3 Dec,
# which is 4 Dec 02:22 WIB.
MASTHEAD = "THE WORLD"
DATELINE = "FRIDAY - 4 DECEMBER 2026"

HERO_HEADLINE = "STRONGEST EL NINO"
HERO_DECK = [
    "STRONGEST ON RECORD SINCE 1950",
    "PACIFIC 3.7C ABOVE NORMAL",
]
HERO_SUB = "WMO: PEAK DUE DEC - JAN"

STORIES = [
    # (tag, line 1, line 2)
    ("USA - WASHINGTON",
     "SENATE GRILLS NVIDIA CHIEF HUANG",
     "OVER CHIPS DIVERTED TO CHINA"),
    ("INDIA - NEW DELHI",
     "PARLIAMENT PASSES WOMEN'S QUOTA",
     "RAJYA SABHA VOTES 177-65 FOR BILLS"),
    ("SUDAN - AFRICA",
     "UAE QUITS SUDAN PEACE QUAD AS",
     "UN WARNS FAMINE IS FLASHING RED"),
]

TICKER = [
    "TURKEY 5.5 QUAKE FELT IN ANKARA - NEPAL: 5,366 DEAD",
    "GUKESH DRAWS GAME 7 IN GENEVA - KIM IN BEIJING",
]

FOOTER = "ALSO: RIEMANN PRIZE UNDECIDED - SOURCES: WMO, REUTERS, CNN, AP, BBC"

# -------------------------------------------------------------- 5x7 font ----
# Classic 5x7 pixel capitals, digits and punctuation. One string per row,
# "1" = filled cell. All-caps copy only, so no lowercase glyphs are needed.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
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


def text_width(text, scale):
    """Pixel width of text at the given scale (1 blank cell between glyphs)."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


class Canvas:
    """An RGB canvas backed by a bytearray; all drawing is deterministic."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.buf[off:off + len(row)] = row

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def draw_text(self, x, y, text, scale, color):
        """Draw text with its top-left corner at (x, y). Unknown glyphs are skipped."""
        cx = x
        for ch in text:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row_i, row in enumerate(glyph):
                yy = y + row_i * scale
                for col_i, bit in enumerate(row):
                    if bit == "1":
                        self.fill_rect(cx + col_i * scale, yy, scale, scale, color)
            cx += 6 * scale

    def draw_text_centered(self, cx, y, text, scale, color):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)


def write_png(canvas, path):
    """Write a deterministic RGB PNG (filter 0 on every row, fixed level)."""
    w, h = canvas.w, canvas.h
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)
    return len(png)


# ------------------------------------------------------------ hero drawing ---
def draw_hero(canvas, x, y, w, h):
    """A record-hot Pacific: blazing sun over a warming ocean, with a
    thermometer standing in the water. Flat shapes only, no photo trace."""
    sea_y = y + h - 150  # ocean starts here
    # Sky: six flat bands, scorched orange-red at the top to heat gold.
    bands = 6
    for i in range(bands):
        t = i / (bands - 1)
        col = tuple(
            round(SKY_TOP[c] + (SKY_BOT[c] - SKY_TOP[c]) * t) for c in range(3)
        )
        canvas.fill_rect(x, y + i * (sea_y - y) // bands,
                         w, (sea_y - y) // bands + 1, col)
    # Sun rays, then the sun itself, low on the right over the water.
    scx, scy, sr = x + w - 190, y + 250, 62
    # Ray offsets at 30-degree steps around radius sr + 12, skipping the
    # one that would point straight down into the sea.
    for dx, dy in ((74, 0), (64, 37), (37, 64), (-37, 64), (-64, 37),
                   (-74, 0), (-64, -37), (-37, -64), (0, -74), (37, -64),
                   (64, -37)):
        canvas.fill_rect(scx + dx - 5, scy + dy - 5, 10, 10, SUN_CORE)
    canvas.fill_circle(scx, scy, sr, SUN)
    canvas.fill_circle(scx, scy, sr - 18, SUN_CORE)
    # Ocean: four flat bands, teal at the surface to deep blue below.
    for i in range(4):
        t = i / 3
        col = tuple(
            round(SEA_TOP[c] + (SEA_BOT[c] - SEA_TOP[c]) * t) for c in range(3)
        )
        canvas.fill_rect(x, sea_y + i * 150 // 4, w, 150 // 4 + 1, col)
    # White wave caps: three staggered rows of dashes.
    for row, wy in enumerate((sea_y + 14, sea_y + 62, sea_y + 110)):
        start = 26 if row % 2 == 0 else 74
        for wx in range(start, w - 20, 96):
            canvas.fill_rect(x + wx - 22, wy, 44, 8, WHITE)
    # Sun's reflection: a broken gold column under the sun.
    for i, rw in enumerate((84, 62, 96, 54, 78)):
        canvas.fill_rect(scx - rw // 2, sea_y + 18 + i * 24, rw, 8, GOLD_LT)
    # --- Thermometer standing in the water, left -------------------------
    tx = x + 82
    top = y + 236
    bulb_y = y + h - 52
    canvas.fill_rect(tx - 11, top, 22, bulb_y - top, THERM)       # tube
    canvas.fill_rect(tx - 5, top + 8, 10, bulb_y - top - 8, MERCURY)
    canvas.fill_circle(tx, bulb_y, 26, THERM)                     # bulb
    canvas.fill_circle(tx, bulb_y, 19, MERCURY)
    for ty in range(top + 24, bulb_y - 30, 22):                   # ticks
        canvas.fill_rect(tx + 11, ty, 12, 3, THERM)


def draw_badge(canvas, cx, cy, r):
    """Gold callout disc: '3.7' over 'DEG C' — the Pacific anomaly."""
    canvas.fill_circle(cx, cy, r, GOLD)
    canvas.fill_circle(cx, cy, r - 6, (232, 185, 90))
    canvas.draw_text_centered(cx, cy - 30, "3.7", 6, (126, 12, 28))
    canvas.draw_text_centered(cx, cy + 16, "DEG C", 2, (126, 12, 28))


# ------------------------------------------------------------------ layout ---
def render():
    c = Canvas(WIDTH, HEIGHT, PAPER)

    # Masthead.
    c.draw_text_centered(WIDTH // 2, 22, MASTHEAD, 12, INK)
    c.draw_text_centered(WIDTH // 2, 118, DATELINE, 4, RED)
    c.fill_rect(36, 154, 952, 5, RED)
    c.fill_rect(36, 164, 952, 2, INK)

    # Hero panel.
    hx, hy, hw, hh = 36, 180, 952, 416
    draw_hero(c, hx, hy, hw, hh)
    c.draw_text(hx + 24, hy + 18, HERO_HEADLINE, 8, WHITE)
    c.draw_text(hx + 24, hy + 96, HERO_DECK[0], 4, GOLD_LT)
    c.draw_text(hx + 24, hy + 132, HERO_DECK[1], 4, GOLD_LT)
    c.draw_text(hx + 24, hy + 172, HERO_SUB, 4, WHITE)
    draw_badge(c, hx + hw - 68, hy + 150, 54)

    # Three story rows.
    row_y = 612
    row_h = 96
    accent = [RED, NAVY, (138, 90, 0)]
    for i, (tag, line1, line2) in enumerate(STORIES):
        y0 = row_y + i * (row_h + 8)
        c.fill_rect(36, y0, 10, row_h, accent[i])
        c.draw_text(60, y0 + 2, tag, 3, RED)
        c.draw_text(60, y0 + 30, line1, 4, INK)
        c.draw_text(60, y0 + 62, line2, 4, INK)
        if i < 2:
            c.fill_rect(36, y0 + row_h + 3, 952, 2, RULE)

    # Ticker band.
    ty = 932
    c.fill_rect(0, ty, WIDTH, 64, BLACK)
    c.draw_text(36, ty + 8, TICKER[0], 3, WHITE)
    c.draw_text(36, ty + 36, TICKER[1], 3, GOLD_LT)

    # Footer credit.
    c.draw_text_centered(WIDTH // 2, 1006, FOOTER, 2, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(render(), path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, WIDTH, HEIGHT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
