#!/usr/bin/env python3
"""Sum up 26 November's world news in one image.

Draws a one-page newspaper front page -- "THE WORLD TODAY", Thursday
26 November 2026 -- and writes it to /output/entry.png (or to
$MAKEFUN_OUTPUT_DIR/entry.png outside the grader).

Pure Python standard library: the grader's container installs nothing,
so the renderer brings its own tiny RGB framebuffer, its own PNG
encoder (zlib), and its own embedded bitmap type (fontdata.py, made by
tools/make_font.py from the Liberation fonts). No network, no clock,
no randomness: every run writes byte-identical bytes.

All of the day's stories are baked in below as data, compiled from the
day's reporting (sources in README.md).
"""

import os
import struct
import sys
import zlib

# fontdata.py ships next to this script, but it is not guaranteed to be
# importable: when the interpreter is started with -P (or -I), the
# script's own directory is kept off sys.path, so a plain
# "import fontdata" dies with ModuleNotFoundError before anything is
# drawn. Put this file's directory back on the path ourselves first --
# appending is enough and never shadows an installed module of the
# same name that was already importable.
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.append(_SCRIPT_DIR)

import fontdata

W = H = 1024

PAPER = (247, 243, 233)
INK = (24, 20, 15)
RED = (156, 26, 26)
GRAY = (105, 97, 84)
FAINT = (186, 178, 162)

_buf = bytearray(W * H * 3)


# ---------------------------------------------------------------- fonts

def _load_fonts():
    data = fontdata.FONT_DATA
    pos = 0

    def take(fmt):
        nonlocal pos
        values = struct.unpack_from(fmt, data, pos)
        pos += struct.calcsize(fmt)
        return values

    fonts = {}
    (count,) = take("<B")
    for _ in range(count):
        (nlen,) = take("<B")
        name = data[pos:pos + nlen].decode("ascii")
        pos += nlen
        ascent, line_h, glyph_count = take("<HHH")
        glyphs = {}
        for _ in range(glyph_count):
            cp, adv, xoff, yoff, w, h, dlen = take("<IHbbBBI")
            glyphs[cp] = (adv, xoff, yoff, w, h, data[pos:pos + dlen])
            pos += dlen
        fonts[name] = (ascent, line_h, glyphs)
    return fonts


FONTS = _load_fonts()


def text_width(text, font, tracking=0):
    glyphs = FONTS[font][2]
    width = sum(glyphs[ord(ch)][0] for ch in text)
    if tracking and len(text) > 1:
        width += tracking * (len(text) - 1)
    return width


def line_height(font, scale=1.0):
    return int(FONTS[font][1] * scale)


# ---------------------------------------------------------------- canvas

def fill_rect(x, y, w, h, color):
    if w <= 0 or h <= 0:
        return
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    stride = W * 3
    start = (y0 * W + x0) * 3
    for _ in range(y1 - y0):
        _buf[start:start + len(row)] = row
        start += stride


def draw_text(x, y, text, font, color, tracking=0):
    """Draw text with its ascender top at y; return the pen's end x."""
    glyphs = FONTS[font][2]
    red, green, blue = color
    pen = x
    for ch in text:
        adv, xoff, yoff, w, h, data = glyphs[ord(ch)]
        if w and h:
            gx, gy = pen + xoff, y + yoff
            pixel = 0
            for row in range(h):
                yy = gy + row
                if 0 <= yy < H:
                    base = (yy * W + gx) * 3
                    for col in range(w):
                        packed = data[pixel >> 1]
                        alpha = (packed >> 4) if pixel % 2 == 0 else (packed & 15)
                        pixel += 1
                        if alpha:
                            xx = gx + col
                            if 0 <= xx < W:
                                off = base + col * 3
                                if alpha == 15:
                                    _buf[off] = red
                                    _buf[off + 1] = green
                                    _buf[off + 2] = blue
                                else:
                                    rest = 15 - alpha
                                    _buf[off] = (red * alpha + _buf[off] * rest) // 15
                                    _buf[off + 1] = (green * alpha + _buf[off + 1] * rest) // 15
                                    _buf[off + 2] = (blue * alpha + _buf[off + 2] * rest) // 15
                else:
                    pixel += w
        pen += adv + tracking
    return pen - (tracking if text else 0)


def draw_centered(cx, y, text, font, color, tracking=0):
    width = text_width(text, font, tracking)
    return draw_text(cx - width // 2, y, text, font, color, tracking)


def wrap(text, font, max_w, tracking=0):
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if text_width(trial, font, tracking) <= max_w or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(x, y, text, font, max_w, lh, color, tracking=0):
    for line in wrap(text, font, max_w, tracking):
        draw_text(x, y, line, font, color, tracking)
        y += lh
    return y


# ------------------------------------------------------- rich text (briefs)

def rich_tokens(pairs):
    """Split (text, font) pairs into (word, font) tokens for wrapping."""
    tokens = []
    for text, font in pairs:
        for i, word in enumerate(text.split(" ")):
            if word:
                tokens.append((word, font))
    return tokens


def rich_width(tokens):
    space = FONTS["brief"][2][32][0]
    total = 0
    for i, (word, font) in enumerate(tokens):
        total += text_width(word, font)
        if i:
            total += space
    return total


def wrap_rich(pairs, max_w):
    tokens = rich_tokens(pairs)
    lines = []
    current = []
    for token in tokens:
        if rich_width(current + [token]) <= max_w or not current:
            current.append(token)
        else:
            lines.append(current)
            current = [token]
    if current:
        lines.append(current)
    return lines


def draw_rich(x, y, pairs, max_w, lh):
    space = FONTS["brief"][2][32][0]
    for line in wrap_rich(pairs, max_w):
        pen = x
        for word, font in line:
            pen = draw_text(pen, y, word, font, INK) + space
        y += lh
    return y


# ---------------------------------------------------------------- content

LEAD = (
    "TRADE — WASHINGTON",
    "US PROPOSES NEW TARIFFS ON 14 TRADING PARTNERS",
    "The United States proposed tariffs on 14 trading partners, "
    "including China, the European Union, Japan and India. India "
    "faces 25% — 17% with a trade deal — second-highest behind "
    "Vietnam's 35%. Taiwan faces 15%, semiconductors exempt. "
    "South Korea stays at 15%. Nothing is in force yet; hearings "
    "open on 25 January.",
)

RIYADH = (
    "MIDDLE EAST — RIYADH",
    "HOUTHI MISSILES DOWNED OVER RIYADH",
    "Saudi air defences destroyed two Houthi ballistic missiles fired at "
    "Riyadh. The Houthis also claimed attacks on Saudi ports and the Ras "
    "Tanura oil refinery, as Brent crude topped $94 a barrel. On Tuesday "
    "a Houthi drone struck a Riyadh tower, injuring 11 people. Explosions "
    "were heard across the capital.",
)

ROW_ONE = [
    (
        "EGYPT — CAIRO",
        "TANKER FIRE KILLS 31 IN CAIRO",
        "A fuel tanker overturned and burst into flames on the ring road; "
        "at least 31 died and about 21 were injured.",
    ),
    (
        "EUROPE — WAR IN UKRAINE",
        "FIVE JETS DAMAGED AT RUSSIAN BASE",
        "Kyiv said the strike on Savasleyka airbase damaged three "
        "MiG-31 jets and two Su-34s. Missiles hit Kyiv.",
    ),
    (
        "EUROPE — BRUSSELS",
        "EU CLASH OVER €45BN UKRAINE LOAN",
        "Leaders struggled to bridge divisions over the loan for next "
        "year and the bloc's 2028–34 budget.",
    ),
]

ROW_TWO = [
    (
        "SPACE — TIANGONG",
        "FIRST PAKISTANI ABOARD TIANGONG",
        "Muhammad Zeeshan Ali reached the station aboard Shenzhou-24, "
        "the first foreign national to join its crew, on a five-day "
        "mission.",
    ),
    (
        "ASIA — WEST JAVA",
        "13 DEAD, 13 TRAPPED IN GOLD MINE",
        "Rescuers in Bogor regency hunted 13 miners trapped in a "
        "flooded illegal gold mine, 100 metres deep.",
    ),
    (
        "MARKETS — NEW YORK",
        "NASDAQ NEARS BEAR MARKET",
        "Nvidia fell 3.9% as AI jitters hit Wall Street, and S&P warned "
        "it may cut the chipmaker's credit rating.",
    ),
]

BRIEFS = [
    ("IN NUMBERS — ", "brief_b"),
    ("14 economies face US tariffs • €45bn loan debated • "
     "Brent crude tops $94 • Bank of Korea raises rates to 3.25% • ", "brief"),
    ("HORMUZ — ", "brief_b"),
    ("Iran says its mines hit two ships in the Strait of Hormuz • ", "brief"),
    ("IRAN — ", "brief_b"),
    ("US tells citizens to leave Iran as war fears grow • ", "brief"),
    ("NORTH KOREA — ", "brief_b"),
    ("Kim inspects nuclear sites, urges wider tactical nuclear "
     "use; Swiss envoy expelled • ", "brief"),
    ("HEALTH — ", "brief_b"),
    ("DR Congo Ebola cases pass 12,000, its worst outbreak • ", "brief"),
    ("WEATHER — ", "brief_b"),
    ("King tides and storms flood California's coast, wreck part "
     "of Pacifica pier • ", "brief"),
    ("SPAIN — ", "brief_b"),
    ("Snap election Sunday could end eight years of left-wing rule • ", "brief"),
    ("FOOTBALL — ", "brief_b"),
    ("Liverpool win 3–0 at Club Brugge; Lille stun Bayern 2–1; "
     "Roma 2–2 Paris; Barcelona win 4–1 at Sabah • ", "brief"),
    ("OPEC+ — ", "brief_b"),
    ("Ministers meet Sunday to set 2027 output • ", "brief"),
    ("CULTURE — ", "brief_b"),
    ("Jennifer Barreto wins Miss Universe 2026 for Puerto Rico, "
     "its first married winner", "brief"),
]

SOURCES = ("Compiled from reports by Reuters • BBC • Sky News • Al Jazeera "
           "• Guardian • AFP • Euronews • CNBC • UEFA • The Hindu "
           "• One Turn News")


# ---------------------------------------------------------------- layout

MARGIN = 36
CONTENT_W = W - 2 * MARGIN


def story(x, y, w, item, head_font, head_lh):
    kicker, headline, body = item
    draw_text(x, y, kicker, "kicker", RED, tracking=2)
    y += 20
    y = draw_wrapped(x, y, headline, head_font, w, head_lh, INK)
    y += 4
    y = draw_wrapped(x, y, body, "body", w, 21, INK)
    return y


def draw_page():
    fill_rect(0, 0, W, H, PAPER)
    y = 14
    fill_rect(MARGIN, y, CONTENT_W, 1, INK)
    y += 7
    draw_centered(W // 2, y, "ALL THE DAY'S NEWS — ON ONE PAGE",
                  "kicker", INK, tracking=4)
    y += line_height("kicker") + 3
    fill_rect(MARGIN, y, CONTENT_W, 4, INK)
    y += 3
    fill_rect(MARGIN, y, CONTENT_W, 1, INK)
    y += 7

    draw_centered(W // 2, y, "THE WORLD TODAY", "masthead", INK)
    y += line_height("masthead")
    fill_rect(MARGIN, y, CONTENT_W, 1, INK)
    y += 4

    band_h = 40
    fill_rect(MARGIN, y, CONTENT_W, band_h, INK)
    text_y = y + (band_h - line_height("dateline")) // 2
    draw_text(MARGIN + 16, text_y, "THURSDAY, 26 NOVEMBER 2026",
              "dateline", PAPER)
    right = "THE DAY IN ONE IMAGE"
    draw_text(MARGIN + CONTENT_W - 16 - text_width(right, "dateline"),
              text_y, right, "dateline", PAPER)
    y += band_h + 7

    # Lead story and the Riyadh story, side by side.
    lead_w = 586
    side_x = MARGIN + lead_w + 28
    side_w = W - MARGIN - side_x
    lead_bottom = story(MARGIN, y, lead_w, LEAD, "lead", 52)
    side_bottom = story(side_x, y, side_w, RIYADH, "head", 34)
    y = max(lead_bottom, side_bottom) + 7
    fill_rect(MARGIN, y, CONTENT_W, 1, INK)
    y += 6

    # Two rows of three shorter stories.
    col_w = 300
    col_x = [MARGIN, MARGIN + 326, MARGIN + 652]
    for row in (ROW_ONE, ROW_TWO):
        bottoms = [story(col_x[i], y, col_w, row[i], "head_sm", 29)
                   for i in range(3)]
        bottom = max(bottoms)
        for x in col_x[1:]:
            fill_rect(x - 13, y, 1, bottom - y, FAINT)
        y = bottom + 6
        fill_rect(MARGIN, y, CONTENT_W, 1, INK)
        y += 6

    # The day in numbers and the briefs, as one flowing rich-text block.
    y = draw_rich(MARGIN, y, BRIEFS, CONTENT_W, 20)
    y += 3
    draw_centered(W // 2, y, SOURCES, "footer", GRAY)


# ---------------------------------------------------------------- PNG out

def encode_png():
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += _buf[yy * stride:(yy + 1) * stride]
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload +
                struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", compressed) + chunk(b"IEND", b""))


def main():
    draw_page()
    png = encode_png()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as handle:
        handle.write(png)


if __name__ == "__main__":
    main()
