#!/usr/bin/env python3
"""Paint the Thursday 3 December 2026 front page as entry.png.

Everything is drawn with Pillow primitives at twice final size and
then reduced to 1024x1024, which keeps small type and scene linework
crisp. No photographs and no external assets are used.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2
W = H = 1024
CREAM = (247, 241, 227)
PAPER = (255, 252, 244)
NAVY = (18, 40, 75)
NAVY2 = (27, 58, 102)
RED = (193, 39, 45)
INK = (28, 28, 30)
GREY = (92, 90, 86)
LINE = (205, 196, 178)
GOLD = (201, 148, 42)
GREEN = (74, 124, 89)
TEAL = (35, 116, 128)

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_B = f"{FONT_DIR}/noto/NotoSerif-Bold.ttf"
SERIF = f"{FONT_DIR}/noto/NotoSerif-Regular.ttf"
COND_B = f"{FONT_DIR}/noto/NotoSans-CondensedBold.ttf"
COND_SB = f"{FONT_DIR}/noto/NotoSans-CondensedSemiBold.ttf"
COND = f"{FONT_DIR}/noto/NotoSans-Condensed.ttf"
SANS_B = f"{FONT_DIR}/noto/NotoSans-Bold.ttf"
DEJA_SERIF_B = f"{FONT_DIR}/dejavu/DejaVuSerif-Bold.ttf"
DEJA_SANS_B = f"{FONT_DIR}/dejavu/DejaVuSans-Bold.ttf"
SANS = f"{FONT_DIR}/noto/NotoSans-Regular.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, int(size * S))
    return _cache[key]


img = Image.new("RGB", (W * S, H * S), CREAM)
d = ImageDraw.Draw(img, "RGBA")


def xy(box):
    return [v * S for v in box]


def rect(box, fill=None, outline=None, width=1):
    d.rectangle(xy(box), fill=fill, outline=outline, width=int(width * S))


def rrect(box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(xy(box), radius=radius * S, fill=fill,
                        outline=outline, width=int(width * S))


def line(points, fill=INK, width=1):
    d.line([(x * S, y * S) for x, y in points], fill=fill,
           width=max(1, int(width * S)), joint="curve")


def ellipse(box, fill=None, outline=None, width=1):
    d.ellipse(xy(box), fill=fill, outline=outline, width=int(width * S))


def poly(points, fill=None, outline=None, width=1):
    d.polygon([(x * S, y * S) for x, y in points], fill=fill, outline=outline)
    if outline and width > 1:
        line(points + [points[0]], fill=outline, width=width)


def arc(box, start, end, fill=INK, width=1):
    d.arc(xy(box), start, end, fill=fill, width=max(1, int(width * S)))


def text(x, y, s, fnt, fill=INK, anchor="la", spacing=2):
    d.text((x * S, y * S), s, font=fnt, fill=fill, anchor=anchor,
           spacing=spacing * S)


def tw(s, fnt):
    return d.textlength(s, font=fnt) / S


def wrap(s, fnt, max_w, max_lines=3):
    words, rows, cur = s.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if tw(trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            rows.append(cur)
            cur = word
            if len(rows) == max_lines:
                break
    if cur and len(rows) < max_lines:
        rows.append(cur)
    return rows[:max_lines]


def wrapped(x, y, s, fnt, max_w, leading, fill=INK, max_lines=3):
    rows = wrap(s, fnt, max_w, max_lines)
    for i, row in enumerate(rows):
        text(x, y + i * leading, row, fnt, fill)
    return y + len(rows) * leading


def chip(x, y, label, fill=RED, fg=(255, 255, 255), size=9):
    fnt = font(COND_B, size)
    w = tw(label, fnt) + 10
    rrect((x, y, x + w, y + size + 5), 3, fill=fill)
    text(x + w / 2, y + 2.5, label, fnt, fg, anchor="ma")
    return w


def badge(cx, cy, number, r=11):
    ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED,
            outline=(255, 255, 255), width=1.6)
    text(cx, cy, str(number), font(COND_B, 12 if number < 10 else 10.5),
         (255, 255, 255), anchor="mm")


def status_chip(x_right, y, status):
    colours = {"CONFIRMED": GREEN, "OFFICIAL": NAVY2,
               "REPORTED": (166, 106, 24), "CLAIM": RED}
    fnt = font(COND_B, 7.5)
    w = tw(status, fnt) + 8
    rrect((x_right - w, y, x_right, y + 12), 3, fill=colours[status])
    text(x_right - w / 2, y + 1.8, status, fnt, (255, 255, 255), anchor="ma")


# ---------------------------------------------------------------- scenes
def sky(box, top, bottom):
    x0, y0, x1, y1 = box
    steps = 24
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        rect((x0, y0 + (y1 - y0) * i / steps, x1,
              y0 + (y1 - y0) * (i + 1) / steps + 1), fill=c)


def building(x, y_base, w, h, body, roof=None, windows=(255, 226, 150)):
    rect((x, y_base - h, x + w, y_base), fill=body)
    if roof:
        poly([(x - 2, y_base - h), (x + w / 2, y_base - h - 9),
              (x + w + 2, y_base - h)], fill=roof)
    cols = max(2, int(w // 11))
    rows = max(2, int(h // 13))
    for c in range(cols):
        for r in range(rows):
            wx = x + 4 + c * (w - 8) / max(1, cols - 1) - 2.5
            wy = y_base - h + 5 + r * (h - 10) / max(1, rows - 1) - 2.5
            rect((wx, wy, wx + 5, wy + 5), fill=windows)


def person(x, y, h=13, colour=INK):
    ellipse((x - 2.2, y - h, x + 2.2, y - h + 4.4), fill=colour)
    line([(x, y - h + 4), (x, y - h * 0.42)], colour, 2)
    line([(x, y - h * 0.42), (x - 3.4, y)], colour, 1.7)
    line([(x, y - h * 0.42), (x + 3.4, y)], colour, 1.7)
    line([(x, y - h + 6), (x - 4, y - h * 0.55)], colour, 1.5)
    line([(x, y - h + 6), (x + 4, y - h * 0.55)], colour, 1.5)


def flame(cx, cy, scale=1.0):
    for dx, hgt, col in ((-7, 20, (232, 116, 32)), (0, 30, (244, 164, 42)),
                         (7, 17, (220, 72, 34))):
        poly([(cx + dx * scale - 6 * scale, cy),
              (cx + dx * scale, cy - hgt * scale),
              (cx + dx * scale + 6 * scale, cy)], fill=col)
    ellipse((cx - 5 * scale, cy - 8 * scale, cx + 5 * scale, cy),
            fill=(255, 214, 92))


def smoke(cx, cy, scale=1.0):
    for dx, dy, r in ((-14, 2, 10), (-4, -7, 13), (8, -4, 11), (17, 3, 8)):
        ellipse((cx + dx * scale - r * scale, cy + dy * scale - r * scale,
                 cx + dx * scale + r * scale, cy + dy * scale + r * scale),
                fill=(86, 88, 94, 205))


def drone(cx, cy, scale=1.0):
    for dx, dy in ((-16, -8), (16, -8), (-16, 8), (16, 8)):
        line([(cx, cy), (cx + dx * scale, cy + dy * scale)], INK, 2)
        ellipse((cx + dx * scale - 8 * scale, cy + dy * scale - 2.4 * scale,
                 cx + dx * scale + 8 * scale, cy + dy * scale + 2.4 * scale),
                outline=INK, width=1.4)
    rrect((cx - 10 * scale, cy - 5 * scale, cx + 10 * scale, cy + 5 * scale),
          4, fill=(44, 48, 56))
    ellipse((cx - 3 * scale, cy - 3 * scale, cx + 3 * scale, cy + 3 * scale),
            fill=RED)


def scene_kyiv(box):
    x0, y0, x1, y1 = box
    sky(box, (154, 178, 205), (232, 222, 198))
    rect((x0, y1 - 14, x1, y1), fill=(96, 104, 110))
    building(x0 + 8, y1 - 12, 52, 58, (120, 130, 146), (70, 80, 96))
    building(x1 - 58, y1 - 12, 50, 66, (108, 118, 136), (64, 74, 90))
    # shopping mall in the middle
    mx, mw = x0 + 74, x1 - x0 - 148
    rect((mx, y1 - 58, mx + mw, y1 - 12), fill=(214, 196, 168))
    rect((mx - 4, y1 - 64, mx + mw + 4, y1 - 56), fill=NAVY)
    text(mx + mw / 2, y1 - 63, "OASIS MALL", font(COND_B, 10),
         (255, 255, 255), anchor="ma")
    for i in range(6):
        wx = mx + 8 + i * (mw - 16) / 5
        rect((wx - 8, y1 - 48, wx + 8, y1 - 26), fill=(126, 168, 190))
    rect((mx + mw / 2 - 13, y1 - 28, mx + mw / 2 + 13, y1 - 12),
         fill=(70, 92, 112))
    smoke(mx + mw * 0.72, y1 - 72, 0.95)
    flame(mx + mw * 0.72, y1 - 52, 1.05)
    flame(mx + mw * 0.30, y1 - 50, 0.7)
    drone(x0 + 108, y0 + 20, 0.95)
    line([(x0 + 124, y0 + 26), (mx + mw * 0.68, y1 - 66)], RED, 1.6)
    for px in (mx + 18, mx + 42, mx + mw - 30):
        person(px, y1 - 3, 12, NAVY)


def scene_climate(box):
    x0, y0, x1, y1 = box
    sky(box, (250, 205, 150), (252, 238, 210))
    ellipse((x1 - 58, y0 + 8, x1 - 22, y0 + 44), fill=(246, 168, 44))
    for a in range(0, 360, 30):
        r1, r2 = 22, 29
        cx, cy = x1 - 40, y0 + 26
        line([(cx + r1 * math.cos(math.radians(a)),
               cy + r1 * math.sin(math.radians(a))),
              (cx + r2 * math.cos(math.radians(a)),
               cy + r2 * math.sin(math.radians(a)))], (232, 140, 32), 2.4)
    base = y1 - 14
    line([(x0 + 18, y0 + 12), (x0 + 18, base), (x0 + 190, base)], INK, 1.6)
    heights = [18, 26, 34, 44, 58]
    cols = [(120, 168, 190), (110, 160, 150), (226, 190, 90),
            (232, 140, 60), RED]
    for i, (hgt, col) in enumerate(zip(heights, cols)):
        bx = x0 + 30 + i * 34
        rect((bx, base - hgt, bx + 24, base), fill=col)
    line([(x0 + 26, base - 14), (x0 + 188, base - 66)], RED, 2.2)
    text(x0 + 96, y0 + 8, "NOVEMBER HEAT", font(COND_B, 10), RED, anchor="ma")
    # thermometer
    tx = x1 - 72
    rrect((tx - 8, y0 + 46, tx + 8, y1 - 22), 7, fill=(255, 255, 255),
          outline=INK, width=1.4)
    rect((tx - 4.5, y0 + 54, tx + 4.5, y1 - 24), fill=RED)
    ellipse((tx - 10, y1 - 30, tx + 10, y1 - 10), fill=RED, outline=INK, width=1.2)
    for i in range(4):
        ty = y0 + 54 + i * 9
        line([(tx + 6, ty), (tx + 12, ty)], INK, 1.2)


def scene_india(box):
    x0, y0, x1, y1 = box
    sky(box, (176, 205, 232), (246, 238, 214))
    cx = x0 + 104
    base = y1 - 16
    rect((x0 + 26, base - 34, x0 + 182, base), fill=(232, 218, 192))
    for i in range(7):
        px = x0 + 38 + i * 22
        rect((px, base - 30, px + 7, base - 4), fill=(255, 250, 238))
    rect((x0 + 20, base - 40, x0 + 188, base - 33), fill=(196, 170, 128))
    d.pieslice(xy((cx - 38, base - 72, cx + 38, base - 28)), 180, 360,
               fill=(190, 104, 70))
    arc((cx - 38, base - 72, cx + 38, base - 28), 180, 360,
        fill=(150, 80, 54), width=1.6)
    rect((cx - 40, base - 40, cx + 40, base - 33), fill=(150, 80, 54))
    line([(cx, base - 64), (cx, base - 78)], INK, 2)
    poly([(cx, base - 78), (cx + 20, base - 73), (cx, base - 68)],
         fill=(244, 140, 44))
    rect((x0 + 14, base, x1 - 14, base + 5), fill=(140, 128, 104))
    # seat arc
    sx, sy = x1 - 76, y1 - 18
    text(sx, y0 + 7, "SEATS 550 → 850", font(DEJA_SANS_B, 9), NAVY, anchor="ma")
    for row, radius, count in ((0, 26, 9), (1, 40, 13), (2, 54, 17)):
        for i in range(count):
            ang = math.radians(195 + 150 * i / (count - 1))
            px, py = sx + radius * math.cos(ang), sy + radius * math.sin(ang) * 0.82
            col = RED if row == 2 and i > 11 else (NAVY2 if i % 3 else GOLD)
            ellipse((px - 3.4, py - 3.4, px + 3.4, py + 3.4), fill=col)


def mini_frame(box, top, bottom):
    sky(box, top, bottom)


def scene_us_jobs(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (214, 228, 240), (250, 246, 232))
    base = y1 - 9
    heights = [34, 30, 27, 22, 16, 10]
    for i, hgt in enumerate(heights):
        bx = x0 + 16 + i * 22
        rect((bx, base - hgt, bx + 15, base),
             fill=GREEN if i == len(heights) - 1 else NAVY2)
    line([(x0 + 14, y0 + 12), (x0 + 142, base - 14)], RED, 2)
    poly([(x0 + 142, base - 14), (x0 + 130, base - 16), (x0 + 138, base - 5)],
         fill=RED)
    # briefcase
    bx, by = x1 - 52, y1 - 30
    rrect((bx, by, bx + 40, by + 24), 3, fill=(122, 82, 48), outline=INK, width=1)
    arc((bx + 11, by - 9, bx + 29, by + 5), 180, 360, fill=INK, width=2)
    rect((bx, by + 10, bx + 40, by + 13), fill=GOLD)


def scene_eu_visa(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (28, 58, 120), (66, 104, 168))
    cx, cy = x0 + 52, (y0 + y1) / 2
    for i in range(12):
        ang = math.radians(i * 30 - 90)
        px, py = cx + 21 * math.cos(ang), cy + 21 * math.sin(ang)
        ellipse((px - 3.6, py - 3.6, px + 3.6, py + 3.6), fill=(255, 204, 0))
    # passport + stamp
    px = x0 + 96
    rrect((px, y0 + 8, px + 44, y1 - 8), 3, fill=(24, 44, 92),
          outline=(255, 255, 255), width=1.2)
    ellipse((px + 13, y0 + 15, px + 31, y0 + 33), outline=GOLD, width=1.6)
    text(px + 22, y1 - 20, "VISA", font(COND_B, 9), (255, 255, 255), anchor="ma")
    line([(x1 - 44, y1 - 8), (x1 - 16, y0 + 10)], RED, 4)
    ellipse((x1 - 48, y1 - 18, x1 - 34, y1 - 4), outline=RED, width=2.4)


def scene_chip(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (226, 232, 238), (250, 248, 240))
    for i in range(4):
        px = x0 + 14 + i * 18
        rect((px, y0 + 16, px + 8, y1 - 10), fill=(196, 190, 176))
    poly([(x0 + 8, y0 + 16), (x0 + 44, y0 + 5), (x0 + 80, y0 + 16)],
         fill=(150, 142, 126))
    cx, cy = x0 + 126, (y0 + y1) / 2 + 2
    for i in range(-2, 3):
        line([(cx + i * 10, cy - 24), (cx + i * 10, cy - 32)], GOLD, 2.4)
        line([(cx + i * 10, cy + 24), (cx + i * 10, cy + 32)], GOLD, 2.4)
        line([(cx - 24, cy + i * 10), (cx - 32, cy + i * 10)], GOLD, 2.4)
        line([(cx + 24, cy + i * 10), (cx + 32, cy + i * 10)], GOLD, 2.4)
    rrect((cx - 24, cy - 24, cx + 24, cy + 24), 4, fill=(28, 34, 44))
    rrect((cx - 13, cy - 13, cx + 13, cy + 13), 3, fill=GREEN)
    text(cx, cy, "AI", font(COND_B, 13), (255, 255, 255), anchor="mm")
    ellipse((x1 - 42, y0 + 8, x1 - 12, y0 + 38), outline=RED, width=3)
    line([(x1 - 16, y0 + 34), (x1 - 4, y0 + 48)], RED, 3.4)


def tent(x, y_base, w, h, colour):
    poly([(x, y_base), (x + w / 2, y_base - h), (x + w, y_base)], fill=colour)
    poly([(x + w / 2 - 6, y_base), (x + w / 2, y_base - h * 0.55),
          (x + w / 2 + 6, y_base)], fill=(60, 56, 50))


def waves(box, y_top, colour=(62, 128, 168)):
    x0, _, x1, y1 = box
    rect((x0, y_top, x1, y1), fill=colour)
    for row in range(3):
        pts = []
        for px in range(int(x0), int(x1) + 1, 8):
            pts.append((px, y_top + 5 + row * 8 +
                        2.4 * math.sin((px - x0) / 13 + row)))
        line(pts, (210, 236, 248), 1.6)


def rain(box, count=26):
    x0, y0, x1, y1 = box
    for i in range(count):
        px = x0 + 8 + (i * 37) % max(20, int(x1 - x0 - 16))
        py = y0 + 5 + (i * 23) % max(16, int(y1 - y0 - 26))
        line([(px, py), (px - 4, py + 9)], (90, 140, 190), 1.4)


def scene_gaza(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (150, 164, 182), (214, 220, 224))
    rain(box, 30)
    tent(x0 + 14, y1 - 18, 52, 30, (226, 220, 204))
    tent(x0 + 72, y1 - 16, 60, 36, (204, 196, 178))
    tent(x0 + 138, y1 - 18, 50, 28, (232, 226, 210))
    waves(box, y1 - 18)
    person(x1 - 22, y1 - 4, 15, NAVY)


def scene_nepal(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (176, 208, 234), (240, 244, 238))
    poly([(x0 + 6, y1 - 16), (x0 + 62, y0 + 8), (x0 + 118, y1 - 16)],
         fill=(104, 126, 148))
    poly([(x0 + 44, y0 + 26), (x0 + 62, y0 + 8), (x0 + 82, y0 + 27),
          (x0 + 70, y0 + 22), (x0 + 60, y0 + 30), (x0 + 52, y0 + 22)],
         fill=(255, 255, 255))
    poly([(x0 + 92, y1 - 16), (x0 + 138, y0 + 20), (x1 - 8, y1 - 16)],
         fill=(86, 116, 104))
    waves(box, y1 - 16, (74, 142, 178))
    for i in range(5):
        px = x1 - 52 + i * 10
        rect((px, y1 - 27, px + 4, y1 - 17), fill=(255, 250, 238))
        flame(px + 2, y1 - 27, 0.28)


def scene_kim(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (188, 212, 232), (244, 238, 222))
    # port crane
    line([(x0 + 22, y1 - 12), (x0 + 22, y0 + 10), (x0 + 76, y0 + 10)],
         (70, 84, 100), 3)
    line([(x0 + 64, y0 + 10), (x0 + 64, y0 + 26)], INK, 1.6)
    rect((x0 + 52, y0 + 26, x0 + 76, y0 + 38), fill=(196, 92, 62))
    # factory
    rect((x1 - 58, y1 - 34, x1 - 12, y1 - 12), fill=(150, 160, 170))
    rect((x1 - 50, y0 + 12, x1 - 40, y1 - 12), fill=(120, 130, 142))
    smoke(x1 - 45, y0 + 10, 0.55)
    # armoured train
    ty = y1 - 26
    rrect((x0 + 34, ty, x0 + 150, ty + 17), 5, fill=(36, 64, 52))
    rect((x0 + 34, ty + 12, x0 + 150, ty + 15), fill=GOLD)
    for i in range(6):
        rect((x0 + 44 + i * 18, ty + 4, x0 + 56 + i * 18, ty + 10),
             fill=(255, 226, 150))
    line([(x0 + 8, y1 - 7), (x1 - 8, y1 - 7)], INK, 2)
    for i in range(9):
        px = x0 + 16 + i * 20
        line([(px, y1 - 10), (px, y1 - 4)], (110, 88, 64), 2)


def scene_congo(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (196, 222, 196), (246, 240, 214))
    poly([(x0, y1 - 22), (x0 + 58, y0 + 18), (x0 + 116, y1 - 22)],
         fill=(92, 138, 96))
    poly([(x0 + 82, y1 - 20), (x0 + 142, y0 + 26), (x1, y1 - 20)],
         fill=(74, 120, 84))
    rect((x0, y1 - 20, x1, y1), fill=(196, 168, 118))
    pts = [(x0 + 16, y1 - 6), (x0 + 70, y1 - 14), (x0 + 124, y1 - 8),
           (x1 - 18, y1 - 15)]
    line(pts, (150, 116, 76), 5)
    for px, py, col in ((x0 + 42, y1 - 5, RED), (x0 + 78, y1 - 8, NAVY),
                        (x0 + 112, y1 - 5, (120, 60, 120)),
                        (x0 + 142, y1 - 9, TEAL)):
        person(px, py, 16, col)
        ellipse((px + 5, py - 17, px + 13, py - 9), fill=(226, 196, 150))
    tent(x1 - 44, y1 - 16, 36, 20, (240, 238, 230))


def scene_brazil(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (168, 208, 226), (242, 240, 220))
    building(x0 + 10, y1 - 10, 34, 40, (132, 146, 160))
    building(x0 + 50, y1 - 10, 30, 50, (112, 128, 146))
    building(x1 - 44, y1 - 10, 34, 44, (126, 140, 154))
    rect((x0, y1 - 10, x1, y1), fill=(96, 104, 110))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 2
    poly([(cx - 24, cy - 24), (cx + 24, cy - 24), (cx + 24, cy + 4),
          (cx, cy + 28), (cx - 24, cy + 4)], fill=NAVY,
         outline=GOLD, width=2)
    ellipse((cx - 12, cy - 14, cx + 12, cy + 10), fill=(38, 150, 84))
    poly([(cx, cy - 10), (cx + 9, cy - 2), (cx, cy + 6), (cx - 9, cy - 2)],
         fill=(255, 210, 60))
    ellipse((cx - 4, cy - 6, cx + 4, cy + 2), fill=NAVY2)


def scene_quake(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (188, 220, 236), (238, 242, 228))
    poly([(x0, y0 + 6), (x0 + 74, y0 + 14), (x0 + 96, y0 + 38),
          (x0 + 78, y1 - 8), (x0, y1)], fill=(150, 178, 128))
    waves((x0 + 84, y0, x1, y1), y0 + 26, (84, 156, 196))
    cx, cy = x0 + 112, y0 + 38
    for r in (9, 17, 26):
        ellipse((cx - r, cy - r * 0.72, cx + r, cy + r * 0.72),
                outline=RED, width=1.8)
    ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=RED)
    pts = [(x0 + 12, y1 - 12), (x0 + 34, y1 - 12), (x0 + 42, y1 - 26),
           (x0 + 52, y1 - 4), (x0 + 62, y1 - 20), (x0 + 84, y1 - 12)]
    line(pts, RED, 2.2)
    text(x0 + 30, y0 + 8, "M5.3", font(COND_B, 13), RED)


def scene_space(box):
    x0, y0, x1, y1 = box
    mini_frame(box, (10, 18, 44), (28, 44, 84))
    for i in range(34):
        px = x0 + 6 + (i * 53) % int(x1 - x0 - 12)
        py = y0 + 5 + (i * 29) % int(y1 - y0 - 10)
        ellipse((px - 1.1, py - 1.1, px + 1.1, py + 1.1),
                fill=(255, 255, 255))
    ex, ey = x0 + 46, y1 - 24
    ellipse((ex - 24, ey - 24, ex + 24, ey + 24), fill=(62, 128, 196))
    poly([(ex - 16, ey - 14), (ex - 2, ey - 20), (ex + 4, ey - 8),
          (ex - 6, ey - 2), (ex - 18, ey - 4)], fill=(86, 168, 110))
    poly([(ex + 2, ey + 4), (ex + 16, ey + 2), (ex + 12, ey + 16),
          (ex + 2, ey + 14)], fill=(96, 176, 116))
    jx, jy = x1 - 34, y0 + 28
    ellipse((jx - 24, jy - 24, jx + 24, jy + 24), fill=(216, 178, 138))
    for dy, col in ((-14, (196, 150, 110)), (-5, (240, 216, 178)),
                    (4, (198, 132, 96)), (13, (232, 200, 158))):
        arc((jx - 23, jy + dy - 6, jx + 23, jy + dy + 6), 0, 180,
            fill=col, width=4)
    ellipse((jx + 4, jy + 5, jx + 16, jy + 13), fill=(196, 92, 62))
    arc((ex - 6, y0 + 2, jx + 16, ey + 16), 205, 338, fill=GOLD, width=1.8)
    # spacecraft on the arc
    sx, sy = x0 + 104, y0 + 20
    rect((sx - 26, sy - 7, sx - 8, sy + 7), fill=(92, 150, 210),
          outline=(255, 255, 255), width=0.8)
    rect((sx + 8, sy - 7, sx + 26, sy + 7), fill=(92, 150, 210),
          outline=(255, 255, 255), width=0.8)
    rrect((sx - 8, sy - 6, sx + 8, sy + 6), 3, fill=(232, 232, 236))
    ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=GOLD)


SCENES = {1: scene_kyiv, 2: scene_climate, 3: scene_india, 4: scene_us_jobs,
          5: scene_eu_visa, 6: scene_chip, 7: scene_gaza, 8: scene_nepal,
          9: scene_kim, 10: scene_congo, 11: scene_brazil,
          12: scene_quake, 13: scene_space}

LARGE = [
    dict(n=1, chip="4 KILLED · 30+ HURT", kicker="UKRAINE · WAR",
         head="Drone hits Kyiv mall minutes after the all-clear",
         body="A Russian drone struck the Obolon Oasis shopping centre in "
              "daytime near a metro hub — the third straight day of daytime "
              "strikes on the capital.",
         why="Civilian sites are being hit even as sirens fall silent.",
         src="Guardian · Kyiv Independent", status="CONFIRMED"),
    dict(n=2, chip="+2.05°C IN NOVEMBER", kicker="PLANET · CLIMATE",
         head="First month ever past 2°C of warming",
         body="Preliminary Copernicus data put November 2.05°C above "
              "pre-industrial levels, a threshold no single month had "
              "crossed before.",
         why="The Paris 1.5°C guardrail now looks further away than ever.",
         src="AFP · Guardian", status="CONFIRMED"),
    dict(n=3, chip="177–65 VOTE", kicker="INDIA · POLITICS",
         head="Upper house backs a far bigger lower house",
         body="The bill would lift the seat cap from 550 to 850 before the "
              "2029 elections; state legislatures must still ratify it.",
         why="It redraws representation for 1.4 billion people.",
         src="The Hindu · DD News", status="CONFIRMED"),
]

SMALL = [
    dict(n=4, chip="181,000 FILINGS", kicker="UNITED STATES · JOBS",
         head="Jobless claims lowest since 1969",
         body="New filings fell to 181,000, the lowest since May 1969.",
         src="US Labor Dept.", status="OFFICIAL"),
    dict(n=5, chip="8-STEP PLAN", kicker="EUROPE · RUSSIA",
         head="EU agrees plan to curb Russian visas",
         body="Ministers backed eight steps tightening entry for Russian travellers.",
         src="EU Council", status="OFFICIAL"),
    dict(n=6, chip="CHINA CHIPS PROBE", kicker="UNITED STATES · TECH",
         head="Senate grills Nvidia chief Huang",
         body="Lawmakers pressed him on China sales and alleged chip diversion.",
         src="US Senate · Wash. Post", status="OFFICIAL"),
    dict(n=7, chip="4,902 FAMILIES", kicker="GAZA · WINTER STORM",
         head="Floods swamp 67 tent camps",
         body="Winter rain inundated camps sheltering displaced families.",
         src="Anadolu · Save the Children", status="REPORTED"),
    dict(n=8, chip="3,915 DECLARED DEAD", kicker="NEPAL · FLOODS",
         head="Flood missing now listed as dead",
         body="3,292 Nepalis and 623 foreigners from August's glacier floods.",
         src="CNN · AP", status="CONFIRMED"),
    dict(n=9, chip="3-DAY VISIT ENDS", kicker="NORTH KOREA · CHINA",
         head="Kim wraps China trip, train home",
         body="Tianjin port and a smart factory closed the visit; armoured train departed.",
         src="AP · Korea Herald", status="CONFIRMED"),
    dict(n=10, chip="1,725+ FLEE", kicker="DR CONGO · DISPLACEMENT",
         head="Rebels drive thousands into Burundi",
         body="More than 1,725 people fled east DR Congo within 72 hours.",
         src="IRC", status="REPORTED"),
    dict(n=11, chip="SECURITY OVERHAUL", kicker="BRAZIL · POLICING",
         head="Sweeping security amendment enacted",
         body="The reform unifies national policing under one framework.",
         src="Wash. Post · Prensa Latina", status="CONFIRMED"),
    dict(n=12, chip="M5.3 · NO TSUNAMI", kicker="AUSTRALIA · QUAKE",
         head="Quake shakes Queensland coast",
         body="The tremor off Mackay was felt along 1,100 km of coastline.",
         src="Geoscience Australia", status="OFFICIAL"),
    dict(n=13, chip="20:14 UTC FLYBY", kicker="SPACE · NASA",
         head="Europa Clipper swings past Earth",
         body="It passed ~3,200 km off Africa, nine instruments bound for Jupiter.",
         src="NASA · Wash. Post", status="OFFICIAL"),
]

BRIEF = [
    ("CLIMATE", "UN agency forecasts strongest El Niño since 1950", "WMO"),
    ("SAUDI", "Houthi missile debris hits Riyadh tower, 4 hurt", "Al-Monitor"),
    ("EU", "Commission faults Meta over AI scam ads", "EU Comm."),
    ("DENMARK", "Joins France's nuclear deterrence pact in Paris", "Reuters"),
    ("HAITI", "Joint force retakes Carrefour power plant", "Wash. Post"),
    ("US POLICY", "Trump signs bipartisan energy permitting law", "Guardian"),
    ("ARGENTINA", "BHP & Lundin approve $8.7B copper-gold mine", "BHP"),
    ("OIL", "Brent crude falls 2.5% to $92.94 on US supply", "Rigzone"),
    ("MARKETS", "Wall St closes mixed; Nasdaq +0.3%, Dow -0.2%", "Nasdaq"),
    ("JAPAN", "Yen breaches 161 per dollar; US–Japan FX talks", "Treasury"),
    ("ISRAEL", "Six MPs back Eisenkot bid to oust Netanyahu", "Anadolu"),
    ("LEBANON", "Hezbollah supporters clash with army in Beirut", "Guardian"),
    ("IRAN · CLAIM", "Guards allege Hormuz mine; US sees no proof", "CBS"),
    ("MALAYSIA", "High court acquits ex-PM Muhyiddin of sedition", "The Star"),
    ("ETHIOPIA", "Parliament ratifies executive-presidency overhaul", "Wash. Post"),
    ("CHESS", "World title game 8 drawn; Sindarov leads 5–3", "FIDE"),
    ("OMAHA", "Warren Buffett dies at 96; pledged 99%+ of ~$158bn", "AP"),
]

NUMBERS = [
    ("4", "killed in Kyiv mall drone strike", "1"),
    ("+2.05°C", "November heat vs pre-industrial", "2"),
    ("550→850", "India lower-house seat cap", "3"),
    ("181,000", "new US filings, low since May 1969", "4"),
    ("4,902", "displaced Gaza families flooded", "7"),
    ("3,915", "Nepal flood missing declared dead", "8"),
]


def masthead():
    rect((12, 12, 1012, 80), fill=NAVY)
    rect((12, 80, 1012, 83), fill=RED)
    text(24, 18, "THE WORLD IN ONE DAY", font(COND_B, 11), GOLD)
    text(24, 32, "Thursday 3 December 2026", font(SERIF_B, 31),
         (255, 255, 255))
    text(1000, 20, "30 SOURCED STORIES", font(COND_B, 13),
         (255, 255, 255), anchor="ra")
    text(1000, 37, "13 DRAWN SCENES · 17 IN BRIEF", font(COND_B, 11), GOLD,
         anchor="ra")
    text(1000, 54, "Every story dated to this day", font(COND, 10),
         (198, 210, 228), anchor="ra")
    sub = ("Kyiv mall drone strike  ·  First month past 2°C  ·  "
           "India votes to grow parliament  ·  US jobless claims at a 1969 low")
    text(512, 87, sub, font(COND_SB, 12.5), NAVY, anchor="ma")


def numbers_strip():
    y0, y1 = 108, 150
    rect((12, y0, 1012, y1), fill=PAPER, outline=LINE, width=1)
    text(20, y0 + 3, "THE DAY IN NUMBERS", font(COND_B, 8.5), RED)
    col_w = 1000 / 6
    for i, (value, label, ref) in enumerate(NUMBERS):
        x = 12 + i * col_w
        if i:
            line([(x, y0 + 6), (x, y1 - 6)], LINE, 1)
        fnt = font(DEJA_SERIF_B, 16 if len(value) < 8 else 14.5)
        text(x + 10, y0 + 13, value, fnt, NAVY)
        text(x + 12 + tw(value, fnt), y0 + 13, ref, font(COND_B, 9), RED)
        wrapped(x + 10, y0 + 34, label, font(COND, 9), col_w - 18, 10,
                GREY, max_lines=1)


def large_card(x, y, w, h, story):
    rect((x, y, x + w, y + h), fill=PAPER, outline=LINE, width=1)
    scene_box = (x + 6, y + 6, x + w - 6, y + 92)
    SCENES[story["n"]](scene_box)
    rect(scene_box, outline=(0, 0, 0, 60), width=1)
    badge(x + 20, y + 20, story["n"], 12)
    chip(x + w - 6 - (tw(story["chip"], font(COND_B, 9)) + 10), y + 76,
         story["chip"])
    cy = y + 97
    text(x + 10, cy, story["kicker"], font(COND_B, 9.5), RED)
    cy += 13
    cy = wrapped(x + 10, cy, story["head"], font(COND_B, 16.5), w - 20, 17,
                 INK, max_lines=2)
    cy += 2
    cy = wrapped(x + 10, cy, story["body"], font(COND, 10.5), w - 20, 12,
                 (52, 52, 54), max_lines=3)
    cy += 3
    text(x + 10, cy, "WHY IT MATTERS:", font(COND_B, 9), NAVY)
    wrapped(x + 10 + tw("WHY IT MATTERS: ", font(COND_B, 9)), cy,
            story["why"], font(COND, 10), w - 20 - 86, 11.5,
            (52, 52, 54), max_lines=2)
    text(x + 10, y + h - 15, story["src"], font(COND_SB, 9), GREY)
    status_chip(x + w - 8, y + h - 16, story["status"])


def small_card(x, y, w, h, story):
    rect((x, y, x + w, y + h), fill=PAPER, outline=LINE, width=1)
    scene_box = (x + 5, y + 5, x + w - 5, y + 70)
    SCENES[story["n"]](scene_box)
    rect(scene_box, outline=(0, 0, 0, 60), width=1)
    badge(x + 16, y + 16, story["n"], 10)
    chip(x + w - 5 - (tw(story["chip"], font(COND_B, 7.5)) + 10), y + 57,
         story["chip"], size=7.5)
    cy = y + 74
    text(x + 8, cy, story["kicker"], font(COND_B, 8), RED)
    cy += 11
    cy = wrapped(x + 8, cy, story["head"], font(COND_B, 12.5), w - 16, 13,
                 INK, max_lines=2)
    cy += 1
    wrapped(x + 8, cy, story["body"], font(COND, 9.5), w - 16, 11,
            (52, 52, 54), max_lines=3)
    text(x + 8, y + h - 14, story["src"], font(COND_SB, 8), GREY)
    status_chip(x + w - 6, y + h - 15, story["status"])


# Continent outlines in a 1000x500 equirectangular space, drawn fresh.
CONTINENTS = [
    # North America
    [(35, 150), (70, 105), (130, 78), (205, 62), (275, 70), (315, 95),
     (300, 125), (322, 150), (292, 178), (262, 175), (248, 205),
     (228, 232), (205, 262), (188, 238), (168, 252), (150, 222),
     (118, 205), (82, 198), (48, 178)],
    # South America
    [(212, 282), (252, 268), (292, 292), (308, 335), (288, 392),
     (262, 452), (242, 468), (232, 408), (218, 348), (205, 308)],
    # Europe
    [(452, 128), (468, 96), (505, 78), (545, 82), (575, 105), (560, 132),
     (578, 152), (548, 168), (522, 152), (505, 172), (488, 150),
     (466, 162), (452, 148)],
    # Africa
    [(458, 190), (512, 178), (562, 190), (598, 228), (588, 292),
     (562, 362), (536, 402), (514, 368), (492, 300), (468, 252),
     (452, 218)],
    # Asia
    [(568, 108), (640, 72), (752, 58), (858, 72), (902, 112), (878, 152),
     (838, 168), (812, 205), (782, 188), (758, 232), (724, 268),
     (700, 228), (668, 252), (642, 208), (606, 196), (578, 158)],
    # South-East Asia islands
    [(712, 282), (758, 268), (798, 288), (782, 314), (736, 316),
     (708, 302)],
    # Australia
    [(806, 338), (862, 322), (902, 348), (910, 392), (872, 424),
     (820, 416), (796, 380)],
]

# story number -> (lon, lat) pin position
PINS = {1: (30.5, 50.4), 2: (-25, -38), 3: (78, 21), 4: (-98, 39),
        5: (10, 50), 6: (-122, 37), 7: (34.3, 31.4), 8: (84, 28),
        9: (121, 39), 10: (29, -2), 11: (-52, -10), 12: (149, -21),
        13: (-18, 8)}


def map_panel(x, y, w, h):
    rect((x, y, x + w, y + h), fill=PAPER, outline=LINE, width=1)
    rect((x, y, x + w, y + 20), fill=NAVY)
    text(x + 10, y + 4, "THE DAY ON THE MAP — PINS 1–13",
         font(COND_B, 11), (255, 255, 255))
    mx, my, mw, mh = x + 8, y + 26, w - 16, h - 52
    rect((mx, my, mx + mw, my + mh), fill=(196, 220, 232))
    for shape in CONTINENTS:
        pts = [(mx + px / 1000 * mw, my + py / 500 * mh) for px, py in shape]
        poly(pts, fill=(143, 171, 130), outline=(88, 118, 86), width=1.4)
    for n, (lon, lat) in PINS.items():
        px = mx + (lon + 180) / 360 * mw
        py = my + (90 - lat) / 180 * mh
        r = 8.5
        ellipse((px - r, py - r, px + r, py + r), fill=RED,
                outline=(255, 255, 255), width=1.3)
        text(px, py, str(n), font(COND_B, 8.5 if n < 10 else 7.5),
             (255, 255, 255), anchor="mm")
    text(x + 10, y + h - 20,
         "Pin 2 is global (climate); pin 13 is the Atlantic flyby.",
         font(COND, 9.5), GREY)


def brief_panel(x, y, w, h):
    rect((x, y, x + w, y + h), fill=PAPER, outline=LINE, width=1)
    rect((x, y, x + w, y + 20), fill=NAVY)
    text(x + 10, y + 4,
         "ALSO ON THURSDAY 3 DECEMBER — 17 MORE STORIES · ALL SOURCED",
         font(COND_B, 11), (255, 255, 255))
    col_w = (w - 24) / 2
    row_h = (h - 30) / 9
    for i, (tag, story, src) in enumerate(BRIEF):
        col, row = divmod(i, 9)
        cx = x + 10 + col * (col_w + 4)
        cy = y + 25 + row * row_h
        if col:
            line([(cx - 6, y + 26), (cx - 6, y + h - 6)], LINE, 1)
        text(cx, cy, tag, font(COND_B, 8), RED)
        text(cx + col_w - 2, cy, src, font(COND_SB, 8), GREY, anchor="ra")
        wrapped(cx, cy + 10, story, font(COND, 10), col_w - 2, 11,
                INK, max_lines=2)


def footer():
    y = 966
    line([(12, y - 6), (1012, y - 6)], NAVY, 1.4)
    text(12, y, "EXCLUDED · NOT 3 DEC:", font(COND_B, 9.5), RED)
    text(12 + tw("EXCLUDED · NOT 3 DEC: ", font(COND_B, 9.5)), y,
         "2 Dec — Kyiv embassy blast; Mauritania boat capsize; UAE quits "
         "Sudan Quad; MLB lockout  ·  1 Dec — Estonia border closure; "
         "India lower-house vote",
         font(COND, 9.5), GREY)
    text(12, y + 15,
         "All 30 stories occurred or broke on Thursday 3 December 2026. "
         "Scenes are drawn editorial artwork, not photographs.",
         font(COND_SB, 9.5), NAVY)
    text(12, y + 30,
         "CONFIRMED = 2+ outlets  ·  OFFICIAL = agency / official data  ·  "
         "REPORTED = aid or local tally  ·  CLAIM = unverified allegation",
         font(COND, 9.5), GREY)


def build():
    rect((6, 6, 1018, 1018), outline=NAVY, width=2)
    masthead()
    numbers_strip()
    gap = 8
    large_w = (1000 - 2 * gap) / 3
    for i, story in enumerate(LARGE):
        large_card(12 + i * (large_w + gap), 156, large_w, 196, story)
    small_w = (1000 - 4 * gap) / 5
    for row in range(2):
        for col in range(5):
            story = SMALL[row * 5 + col]
            small_card(12 + col * (small_w + gap), 358 + row * 166,
                       small_w, 160, story)
    map_panel(12, 690, 336, 262)
    brief_panel(356, 690, 656, 262)
    footer()
    out = Path(__file__).resolve().parent / "entry.png"
    final = img.resize((W, H), Image.LANCZOS)
    final.save(out, optimize=True)
    print(f"wrote {out} {final.size}")


if __name__ == "__main__":
    build()
