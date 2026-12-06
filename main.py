#!/usr/bin/env python3
"""news-image-20261206 — one image summing up 6 December 2026 world news.

Renders a 1024x1024 newspaper front page with nothing but the Python
standard library: a hand-built 5x7 bitmap font, a plain RGB raster
with small drawing primitives, and a minimal PNG encoder. No network,
no clock, no randomness — every run writes the same bytes to
$MAKEFUN_OUTPUT_DIR/entry.png (fallback ./out/entry.png).

Stories (6 Dec 2026 reporting roundups; sources in NEWS-FILL-6DEC.md):
lead — first US military firing-squad execution since 1961 (Fort
Hood); cards — Fujian tunnel fire (26 dead), Reko Diq mine attack
(8 dead), Saudi-Houthi escalation, MI6 estimate of 600,000 Russian
troops killed; strip — Bitcoin testing $41,000.
"""

import binascii
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- font
# 5x7 glyphs, seven rows of five pixels each ('#' = ink). Caps only;
# text is upper-cased before drawing.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..#..", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", "..#.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
}

# ------------------------------------------------------------- palette
PAPER = (247, 242, 231)
NAVY = (18, 30, 66)
INK = (32, 32, 38)
RED = (158, 34, 34)
TEAL = (0, 105, 110)
GOLD = (186, 138, 28)
CARD = (255, 252, 244)
GRAY = (96, 96, 104)
WHITE = (255, 255, 255)

# -------------------------------------------------------------- raster
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def fill(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            buf[i:i + 3] = bytes(c)


def frame(x0, y0, x1, y1, c, t=2):
    fill(x0, y0, x1, y0 + t, c)
    fill(x0, y1 - t, x1, y1, c)
    fill(x0, y0, x0 + t, y1, c)
    fill(x1 - t, y0, x1, y1, c)


def disc(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                px(x, y, c)


def line(x0, y0, x1, y1, c, t=2):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        fill(x, y, x + t, y + t, c)


def tri(ax, ay, bx, by, cx, cy, c):
    lo_x, hi_x = min(ax, bx, cx), max(ax, bx, cx)
    lo_y, hi_y = min(ay, by, cy), max(ay, by, cy)
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if den == 0:
        return
    for y in range(lo_y, hi_y + 1):
        for x in range(lo_x, hi_x + 1):
            w1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
            w2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
            if w1 >= 0 and w2 >= 0 and w1 + w2 <= 1:
                px(x, y, c)


def star(cx, cy, r, c):
    line(cx - r, cy, cx + r, cy, c, 2)
    line(cx, cy - r, cx, cy + r, c, 2)
    line(cx - r, cy - r, cx + r, cy + r, c, 2)
    line(cx - r, cy + r, cx + r, cy - r, c, 2)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s.upper():
        glyph = GLYPHS.get(ch, GLYPHS["?"])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "#":
                    fill(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale, y + (gy + 1) * scale, c)
        cx += 6 * scale
    return cx


def draw_centered(y, s, scale, c):
    draw_text((W - text_w(s, scale)) // 2, y, s, scale, c)


def draw_centered_at(x0, x1, y, s, scale, c):
    draw_text(x0 + (x1 - x0 - text_w(s, scale)) // 2, y, s, scale, c)


def wrap(s, max_w, scale):
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, s, max_w, scale, c, leading=3):
    for ln in wrap(s, max_w, scale):
        draw_text(x, y, ln, scale, c)
        y += 7 * scale + leading * scale
    return y


# ----------------------------------------------------------- pictograms
def pic_tunnel(x, y):
    frame(x, y + 18, x + 84, y + 78, NAVY, 3)
    fill(x + 8, y + 26, x + 76, y + 78, (52, 52, 60))
    tri(x + 42, y + 30, x + 26, y + 66, x + 58, y + 66, (232, 116, 28))
    tri(x + 42, y + 42, x + 32, y + 66, x + 52, y + 66, GOLD)
    fill(x, y + 78, x + 84, y + 82, NAVY)


def pic_mine(x, y):
    tri(x + 42, y + 8, x + 2, y + 74, x + 82, y + 74, (96, 74, 52))
    tri(x + 42, y + 8, x + 30, y + 30, x + 54, y + 30, WHITE)
    fill(x + 34, y + 56, x + 50, y + 74, INK)
    line(x + 60, y + 20, x + 78, y + 38, GOLD, 3)
    line(x + 78, y + 20, x + 60, y + 38, GOLD, 3)


def pic_skyline(x, y):
    for bx, bh in ((4, 34), (24, 52), (46, 42), (64, 58)):
        fill(x + bx, y + 78 - bh, x + bx + 14, y + 78, NAVY)
    for s in range(9):
        disc(x + 8 + s * 8, y + 30 - (s * (8 - s)) // 2, 2, RED)
    tri(x + 78, y + 22, x + 84, y + 30, x + 72, y + 30, RED)


def pic_bars(x, y):
    for i, bh in enumerate((18, 30, 44, 62)):
        fill(x + 6 + i * 20, y + 78 - bh, x + 20 + i * 20, y + 78, RED)
    fill(x + 36, y + 8, x + 44, y + 30, NAVY)
    fill(x + 30, y + 15, x + 50, y + 23, NAVY)
    fill(x, y + 78, x + 84, y + 82, NAVY)


# ---------------------------------------------------------------- page
def card(x, y, pic, kicker, head, body):
    fill(x, y, x + 456, y + 168, CARD)
    frame(x, y, x + 456, y + 168, NAVY, 2)
    pic(x + 16, y + 40)
    draw_text(x + 116, y + 14, kicker, 2, RED)
    draw_wrapped(x + 116, y + 36, head, 326, 3, NAVY, leading=2)
    draw_wrapped(x + 116, y + 88, body, 326, 2, INK, leading=3)


def render():
    fill(0, 0, W, H, PAPER)
    frame(26, 26, W - 26, H - 26, NAVY, 3)
    frame(36, 36, W - 36, H - 36, NAVY, 1)

    # masthead
    draw_centered(54, "THE WORLD ON SUNDAY", 7, NAVY)
    fill(120, 116, W - 120, 119, NAVY)
    draw_centered(128, "SUNDAY 6 DECEMBER 2026", 3, INK)
    fill(120, 156, W - 120, 159, NAVY)

    # lead story
    draw_text(56, 176, "FORT HOOD, TEXAS - UNITED STATES ARMY", 2, RED)
    draw_text(56, 198, "FIRST FIRING", 6, NAVY)
    draw_text(56, 246, "SQUAD SINCE 1961", 6, NAVY)
    draw_wrapped(
        56, 300,
        "The Army executed condemned prisoner Nidal Hasan, 56, by "
        "firing squad at Fort Hood on Saturday - the first US "
        "military execution in 65 years, carried out at the base "
        "where he killed 13 people in 2009.",
        620, 2, INK, leading=4)
    # stat chip
    fill(700, 176, 968, 392, NAVY)
    draw_centered_at(700, 968, 192, "65", 9, GOLD)
    draw_centered_at(700, 968, 262, "YEARS SINCE THE LAST", 2, WHITE)
    for i in range(13):
        star(724 + (i % 7) * 36, 302 + (i // 7) * 34, 7, GOLD)
    draw_centered_at(700, 968, 356, "13 LIVES LOST IN 2009", 2, WHITE)
    fill(56, 404, W - 56, 407, NAVY)

    # cards
    card(56, 424, pic_tunnel, "FUJIAN, CHINA", "TUNNEL FIRE KILLS 26",
         "A burning truck trapped traffic in the 2.4 km Jikeng "
         "Tunnel. 22 died inside, 4 in hospital.")
    card(512, 424, pic_mine, "REKO DIQ, PAKISTAN", "MINE ATTACK KILLS 8",
         "Gunmen hit Barrick's copper-gold project: 3 foreigners, "
         "5 Pakistanis dead. 7 attackers killed.")
    card(56, 604, pic_skyline, "SAUDI-HOUTHI ESCALATION",
         "RIYADH NAMED A TARGET",
         "Coalition strikes answer Houthi attacks; Riyadh towers "
         "and Aramco HQ named targets.")
    card(512, 604, pic_bars, "MI6 CHIEF ON UKRAINE",
         "600,000 TROOPS KILLED",
         "Metreweli: 600,000+ Russian troops killed, 1.6M "
         "casualties, for 0.3% of Ukraine in 2026.")

    # bitcoin strip
    fill(56, 788, W - 56, 856, TEAL)
    draw_text(76, 800, "BITCOIN TESTS $41,000", 4, WHITE)
    draw_text(76, 832, "HALVED IN A MONTH ON AI ENCRYPTION FEARS; LOW $40,833", 2, WHITE)

    # also strip
    draw_text(56, 872, "ALSO TODAY", 2, RED)
    draw_wrapped(
        56, 894,
        "Trump picks Mike Waltz as press secretary * Henna joins "
        "the UNESCO heritage list * Indonesia pitches a $194B "
        "investment pipeline in Bali",
        912, 2, INK, leading=4)

    fill(56, 950, W - 56, 953, NAVY)
    draw_centered(962, "SOURCES: AP - REUTERS - XINHUA - BBC - CNBC - US ARMY", 2, GRAY)


# ----------------------------------------------------------------- png
def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF))


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png_bytes())
    print("wrote", path)


if __name__ == "__main__":
    main()
