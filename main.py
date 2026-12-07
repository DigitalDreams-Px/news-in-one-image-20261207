#!/usr/bin/env python3
"""Today's News in One Image: Monday 7 December 2026.

Pure-stdlib program. Draws a newspaper front page (1024x1024 PNG) summing
up the world news of Monday 7 December 2026 and writes it to
/output/entry.png.

No third-party libraries, no network access at runtime, no fonts on disk:
a hand-rolled 5x7 bitmap font and a hand-rolled PNG encoder (zlib + struct).
"""

import struct
import zlib

# ---------------------------------------------------------------- canvas ---
W, H = 1024, 1024

CREAM = (246, 241, 229)   # newsprint
INK = (22, 21, 18)        # near-black
RED = (158, 27, 27)       # masthead / kicker red
GREY = (96, 90, 80)       # secondary text
RULE = (40, 38, 34)
SKY = (168, 205, 225)
SKY2 = (120, 170, 205)
SEA = (46, 110, 150)
SAND = (232, 205, 150)
GREEN = (46, 130, 70)
GOLD = (232, 180, 60)

PIX = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIX[i], PIX[i + 1], PIX[i + 2] = c


def fill_rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            PIX[i], PIX[i + 1], PIX[i + 2] = c


def hline(x, y, w, c, t=1):
    fill_rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    fill_rect(x, y, t, h, c)


def line(x0, y0, x1, y1, c):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def filled_circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) ** 2) ** 0.5)
        fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)


def triangle(x0, y0, x1, y1, x2, y2, c):
    # scanline fill
    xs = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = xs
    for y in range(ay, cy + 1):
        if y < by:
            xa = ax + (bx - ax) * (y - ay) / max(1, by - ay)
        else:
            xa = bx + (cx - bx) * (y - by) / max(1, cy - by)
        xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
        x0i, x1i = int(min(xa, xb)), int(max(xa, xb))
        fill_rect(x0i, y, x1i - x0i + 1, 1, c)


# ------------------------------------------------------------- bitmap font --
# 5x7 glyphs, '#' = on, '.' = off. Hand-drawn.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01100"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "01111", "10001", "10001", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00010", "01100"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}


def char_w(scale):
    return 6 * scale


def text_w(s, scale):
    return len(s) * char_w(scale) - scale


def draw_char(x, y, ch, scale, c):
    g = FONT.get(ch)
    if g is None:
        g = FONT['?']
    for r in range(7):
        row = g[r]
        for col in range(5):
            if row[col] == '1':
                fill_rect(x + col * scale, y + r * scale, scale, scale, c)


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s:
        draw_char(cx, y, ch, scale, c)
        cx += char_w(scale)
    return cx


def draw_text_centered(cx, y, s, scale, c):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines."""
    words = s.split(' ')
    lines, cur = [], ''
    for w_ in words:
        trial = (cur + ' ' + w_).strip()
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_para(x, y, s, scale, c, max_w, leading=None):
    lh = leading or (7 * scale + 4)
    for i, ln in enumerate(wrap_text(s, scale, max_w)):
        draw_text(x, y + i * lh, ln, scale, c)
    return y + len(wrap_text(s, scale, max_w)) * lh


# --------------------------------------------------------------- illustrations
def scene_rome(x, y, w, h):
    """Rome: sky, sun, Colosseum arches, French + Italian flags."""
    fill_rect(x, y, w, h, SKY)
    filled_circle(x + w - 52, y + 30, 20, GOLD)
    # ground
    fill_rect(x, y + h - 46, w, 46, (206, 178, 132))
    # Colosseum block
    bx, by, bw, bh = x + 16, y + h - 46 - 78, w - 32, 78
    fill_rect(bx, by, bw, bh, (196, 158, 110))
    fill_rect(bx, by, bw, 10, (170, 130, 84))
    # arches: two rows of arch cut-outs
    for row in range(2):
        ay = by + 16 + row * 30
        for i in range(7):
            ax = bx + 10 + i * ((bw - 20) // 7)
            aw = (bw - 20) // 7 - 8
            fill_rect(ax, ay, aw, 22, (90, 66, 44))
            filled_circle(ax + aw // 2, ay, aw // 2, (90, 66, 44))
    # flag poles
    for fx, cols in ((x + 40, ((0, 85, 164), (255, 255, 255), (239, 65, 53))),
                     (x + w - 70, ((0, 146, 70), (255, 255, 255), (205, 33, 42)))):
        vline(fx, y + 18, 62, INK, 3)
        for i, col in enumerate(cols):
            fill_rect(fx + 3 + i * 12, y + 18, 12, 22, col)


def scene_london(x, y, w, h):
    """London: sky, Big Ben tower, Ukrainian blue/yellow ribbon."""
    fill_rect(x, y, w, h, SKY)
    filled_circle(x + 34, y + 26, 16, GOLD)
    fill_rect(x, y + h - 30, w, 30, (120, 140, 120))
    # Big Ben
    tx = x + w // 2 - 16
    fill_rect(tx, y + 18, 32, h - 48, (176, 150, 96))
    triangle(tx - 6, y + 18, tx + 16, y - 2, tx + 38, y + 18, (120, 96, 60))
    filled_circle(tx + 16, y + 40, 11, CREAM)
    filled_circle(tx + 16, y + 40, 11, INK)
    filled_circle(tx + 16, y + 40, 9, CREAM)
    vline(tx + 16, y + 33, 14, INK, 2)
    hline(tx + 10, y + 40, 12, INK, 2)
    # parliament blocks
    fill_rect(x + 12, y + h - 62, 70, 32, (150, 128, 84))
    fill_rect(x + w - 82, y + h - 62, 70, 32, (150, 128, 84))
    # Ukrainian ribbon
    fill_rect(x, y + h - 14, w, 7, (0, 91, 187))
    fill_rect(x, y + h - 7, w, 7, (255, 213, 0))


def scene_jet(x, y, w, h):
    """Strait of Hormuz: sky, sea, jet silhouette, rescue boat."""
    fill_rect(x, y, w, h, SKY2)
    filled_circle(x + w - 40, y + 24, 15, GOLD)
    fill_rect(x, y + h - 34, w, 34, SEA)
    for i in range(4):
        wx = x + 8 + i * (w // 4)
        hline(wx, y + h - 26 + (i % 2) * 6, 46, (220, 235, 245), 2)
    # jet: fuselage + wings + tail, dark silhouette
    jx, jy = x + w // 2 - 60, y + 26
    triangle(jx, jy + 10, jx + 120, jy + 10, jx + 132, jy + 16, (40, 40, 44))
    triangle(jx, jy + 10, jx + 120, jy + 10, jx + 132, jy + 4, (40, 40, 44))
    triangle(jx + 52, jy + 10, jx + 78, jy + 10, jx + 66, jy + 30, (40, 40, 44))
    triangle(jx + 96, jy + 10, jx + 112, jy + 10, jx + 106, jy - 12, (40, 40, 44))
    filled_circle(jx + 118, jy + 10, 4, (200, 220, 235))
    # rescue boat
    bx, by = x + 24, y + h - 22
    fill_rect(bx, by, 66, 10, (205, 60, 40))
    triangle(bx, by, bx + 66, by, bx + 56, by + 12, (205, 60, 40))
    fill_rect(bx + 26, by - 12, 14, 12, CREAM)
    vline(bx + 33, by - 20, 8, INK, 2)


def scene_tunnel(x, y, w, h):
    """Fujian tunnel: hillside, dark dome-topped mouth, road, truck, flames."""
    fill_rect(x, y, w, h, (128, 124, 116))
    # tunnel mouth: dome on top of a short rect
    tw, r = 110, 55
    tx = x + w // 2 - tw // 2
    base = y + 8 + r  # dome base
    fill_rect(tx, base, tw, h - 8 - r, (52, 48, 44))
    filled_circle(tx + r, base, r, (52, 48, 44))
    # erase hillside-coloured regions above the dome base, outside the dome
    fill_rect(x, y, tx - x, base - y, (128, 124, 116))
    fill_rect(tx + tw, y, x + w - (tx + tw), base - y, (128, 124, 116))
    # road
    fill_rect(x, y + h - 22, w, 22, (70, 68, 64))
    for i in range(5):
        fill_rect(x + 12 + i * (w // 5), y + h - 12, 26, 3, (240, 220, 120))
    # truck on the road, left
    fill_rect(x + 12, y + h - 36, 56, 20, (200, 60, 40))
    fill_rect(x + 68, y + h - 30, 22, 14, (40, 90, 140))
    filled_circle(x + 26, y + h - 16, 6, INK)
    filled_circle(x + 54, y + h - 16, 6, INK)
    filled_circle(x + 80, y + h - 16, 6, INK)
    # flames rising from the tunnel mouth
    fx = tx + r
    triangle(fx - 14, y + h - 22, fx + 8, y + h - 22, fx - 3, y + h - 54,
             (255, 120, 20))
    triangle(fx - 5, y + h - 22, fx + 15, y + h - 22, fx + 5, y + h - 42,
             GOLD)


def scene_ballot(x, y, w, h):
    """Wellington: ballot box with tick, NZ red stars."""
    fill_rect(x, y, w, h, (210, 224, 238))
    # stars
    for sx, sy in ((x + 22, y + 16), (x + w - 30, y + 14), (x + w - 52, y + 40)):
        filled_circle(sx, sy, 4, (200, 40, 40))
    # ballot box
    bx, by = x + w // 2 - 52, y + 22
    fill_rect(bx, by + 26, 104, 52, (90, 112, 165))
    triangle(bx - 6, by + 26, bx + 52, by + 8, bx + 110, by + 26,
             (70, 90, 140))
    fill_rect(bx + 34, by + 14, 36, 6, INK)
    # ballot paper + tick
    fill_rect(bx + 18, by - 8, 30, 26, CREAM)
    line(bx + 22, by + 5, bx + 28, by + 12, RED)
    line(bx + 28, by + 12, bx + 44, by - 4, RED)


def scene_beach(x, y, w, h):
    """Bondi: sun, sea, sand, memorial candle."""
    fill_rect(x, y, w, h, SKY)
    filled_circle(x + w - 36, y + 22, 14, GOLD)
    fill_rect(x, y + h - 52, w, 24, SEA)
    fill_rect(x, y + h - 28, w, 28, SAND)
    for i in range(3):
        wx = x + 10 + i * (w // 3)
        hline(wx, y + h - 44 + (i % 2) * 5, 52, CREAM, 2)
    # candle
    cx = x + w // 2 - 6
    fill_rect(cx, y + h - 26, 12, 20, CREAM)
    triangle(cx + 2, y + h - 40, cx + 10, y + h - 40, cx + 6, y + h - 52, GOLD)
    # flowers
    for fx, col in ((x + 26, (200, 60, 90)), (x + w - 34, (200, 60, 90)),
                    (x + 44, (255, 255, 255))):
        filled_circle(fx, y + h - 14, 5, col)
        filled_circle(fx, y + h - 14, 2, GOLD)


# ------------------------------------------------------------------- layout --
def card(x, y, w, scene, kicker, headline, body, source, scene_h,
         head_scale=3, head_leading=None):
    if scene is not None:
        scene(x, y, w, scene_h)
        y += scene_h + 8
    draw_text(x, y, kicker, 2, RED)
    y += 20
    y = draw_para(x, y, headline, head_scale, INK, w,
                  leading=head_leading or (7 * head_scale + 5))
    y += 4
    y = draw_para(x, y, body, 2, INK, w, leading=18)
    y += 4
    draw_text(x, y, source, 2, GREY)
    return y


def main():
    fill_rect(0, 0, W, H, CREAM)
    M = 28
    CW = W - 2 * M  # 968

    # masthead
    hline(M, 14, CW, RULE, 3)
    draw_text_centered(W // 2, 26, "THE WORLD TODAY", 7, INK)
    draw_text_centered(W // 2, 82, "MONDAY 7 DECEMBER 2026", 2, RED)
    hline(M, 104, CW, RULE, 4)
    hline(M, 112, CW, RULE, 1)

    # ---- lead story ----
    ly = 126
    lx, lw = M, 600
    draw_text(lx, ly, "EUROPE  |  LEAD STORY", 2, RED)
    draw_para(lx, ly + 26, "LE PEN MEETS MELONI IN ROME", 4, INK, lw,
              leading=33)
    by = ly + 26 + 2 * 33 + 8
    draw_para(lx, by,
              "French far-right leader Marine Le Pen met Italian PM "
              "Giorgia Meloni in Rome on Sunday, their first "
              "face-to-face meeting in about a decade. Le Pen also "
              "addressed Meloni's Brothers of Italy festival at the "
              "Circus Maximus as both leaders look to elections in "
              "2027.", 2, INK, lw, leading=18)
    draw_text(lx, by + 6 * 18 + 8, "Source: Reuters / Al Jazeera  -  7 Dec 2026",
              2, GREY)

    # lead illustration
    ix, iw = M + 624, 344
    scene_rome(ix, ly + 4, iw, 210)
    draw_para(ix, ly + 222, "The leaders meet at the Circus Maximus. "
              "(Illustration)", 2, GREY, iw, leading=18)

    # ---- middle row: two cards ----
    hline(M, 398, CW, RULE, 2)
    mid_y = 412
    mid_w = (CW - 24) // 2  # 472
    card(M, mid_y, mid_w, scene_london, "UKRAINE  |  LONDON",
         "ZELENSKY IN UK FOR SURPRISE VISIT",
         "President Volodymyr Zelensky arrived in Britain for a "
         "surprise visit, due to meet PM Andy Burnham at Downing "
         "Street on Monday.",
         "Source: Reuters  -  7 Dec 2026", 84)
    card(M + mid_w + 24, mid_y, mid_w, scene_jet, "DEFENCE  |  GULF",
         "US F-16 DOWN NEAR STRAIT OF HORMUZ",
         "A US F-16 went down near the Strait of Hormuz; the pilot "
         "was rescued by a US drone boat in good condition. "
         "Friendly fire is being probed.",
         "Source: WSJ  -  7 Dec 2026", 84)

    # ---- bottom row: three cards ----
    hline(M, 684, CW, RULE, 2)
    bot_y = 698
    bot_w = (CW - 32) // 3  # 312
    card(M, bot_y, bot_w, scene_tunnel, "CHINA  |  FUJIAN",
         "TUNNEL TRUCK FIRE KILLS 22",
         "A truck fire in the Jikeng tunnel in Fujian killed at "
         "least 22 people, state media said.",
         "SCMP  -  7 Dec 2026", 72, head_leading=24)
    card(M + bot_w + 16, bot_y, bot_w, scene_ballot, "NEW ZEALAND",
         "LABOUR WINS SECOND RECOUNT",
         "Labour won a second recount, complicating National's bid "
         "to form a government.",
         "Reuters  -  7 Dec 2026", 72, head_leading=24)
    card(M + 2 * (bot_w + 16), bot_y, bot_w, scene_beach, "AUSTRALIA",
         "AUSTRALIA REMEMBERS BONDI",
         "Australians honoured the Bondi shooting victims almost "
         "one year on, with memorials across Sydney.",
         "The Age  -  7 Dec 2026", 72, head_leading=24)

    # ---- footer strip ----
    hline(M, 950, CW, RULE, 2)
    draw_text(M, 960, "ALSO TODAY:", 2, RED)
    draw_para(M + 140, 960,
              "Schumer to step down, won't seek re-election in 2028 "
              "(CNN)  |  RBI lifts repo rate to 6%  |  India U-19 "
              "women sweep England 5-0",
              2, INK, CW - 140, leading=18)
    draw_text_centered(W // 2, 1004,
                       "All stories dated Monday 7 December 2026.",
                       2, GREY)

    write_png("/output/entry.png")


# -------------------------------------------------------------- PNG encoder --
def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    row_bytes = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += PIX[y * row_bytes:(y + 1) * row_bytes]
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    print("wrote", path, len(png), "bytes")


if __name__ == "__main__":
    main()
