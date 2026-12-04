#!/usr/bin/env python3
"""Paint the 3 December 2026 illustrated world front page (1024x1024).

Everything is drawn with Pillow primitives: the Kyiv lead scene, a
polygon world map carrying only red location dots, small national
flags, and a dozen miniature scenes (boat, chip, tent, tanker, dome,
thermometer, pumpjack, cube...). Output: entry.png beside this file.
"""

import pathlib
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
SIZE = 1024
PAPER = (247, 242, 231)
INK = (26, 24, 22)
RED = (179, 35, 27)
NAVY = (29, 53, 87)
GREY = (105, 100, 92)
CARD = (255, 253, 248)
LINE = (205, 196, 178)

FONT_DIR = pathlib.Path("/usr/share/fonts/truetype/dejavu")


def font(name, pts):
    if name.startswith("Noto"):
        return ImageFont.truetype(
            str(pathlib.Path("/usr/share/fonts/truetype/noto") / name), pts)
    return ImageFont.truetype(str(FONT_DIR / name), pts)


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
COND_B = "NotoSans-CondensedBold.ttf"
COND = "NotoSans-Condensed.ttf"

img = Image.new("RGB", (SIZE, SIZE), PAPER)
d = ImageDraw.Draw(img, "RGBA")


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(x, y, text, fnt, max_w, fill=INK, leading=None, max_lines=3):
    leading = leading or int(fnt.size * 1.18)
    for i, ln in enumerate(wrap(d, text, fnt, max_w)[:max_lines]):
        d.text((x, y + i * leading), ln, font=fnt, fill=fill)
    return y + min(len(wrap(d, text, fnt, max_w)), max_lines) * leading


# ---------------------------------------------------------------- flags
def flag(x, y, w, h, code):
    """Simplified but recognisable national flags."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                outline=(140, 135, 125), width=1)
    H = lambda cols: [d.rectangle([x + 1, y + 1 + i * (h - 2) / len(cols),
                                    x + w - 1, y + 1 + (i + 1) * (h - 2) / len(cols)],
                                   fill=c) for i, c in enumerate(cols)]
    V = lambda cols: [d.rectangle([x + 1 + i * (w - 2) / len(cols), y + 1,
                                    x + 1 + (i + 1) * (w - 2) / len(cols), y + h - 1],
                                   fill=c) for i, c in enumerate(cols)]
    B, W, R, G, Y, K = (0, 87, 184), (255, 255, 255), (200, 30, 40), \
        (0, 140, 70), (255, 210, 0), (20, 20, 20)
    if code == "UA": H([B, Y])
    elif code == "ID": H([R, W])
    elif code == "IN":
        H([(255, 140, 0), W, G]); d.ellipse([x + w/2 - 3, y + h/2 - 3, x + w/2 + 3, y + h/2 + 3], outline=NAVY)
    elif code == "US":
        H([R, W, R, W, R, W, R]); d.rectangle([x + 1, y + 1, x + w * .45, y + h * .55], fill=NAVY)
        for r in range(3):
            for c in range(4):
                d.ellipse([x + 3 + c * 5, y + 3 + r * 4, x + 5 + c * 5, y + 5 + r * 4], fill=W)
    elif code == "MR":
        H([R, G, G, R]); d.ellipse([x + w/2 - 3, y + h/2 - 3, x + w/2 + 3, y + h/2 + 3], fill=Y)
    elif code == "KP": H([B, W, R, W, B])
    elif code == "CN":
        d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=R)
        d.ellipse([x + 3, y + 3, x + 8, y + 8], fill=Y)
    elif code == "PS":
        H([K, W, G]); d.polygon([(x + 1, y + 1), (x + w * .45, y + h / 2), (x + 1, y + h - 1)], fill=R)
    elif code == "IR": H([G, W, R])
    elif code == "ET":
        H([G, Y, R]); d.ellipse([x + w/2 - 4, y + h/2 - 4, x + w/2 + 4, y + h/2 + 4], fill=B)
    elif code == "SA":
        d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=(0, 110, 60))
        d.line([x + 4, y + h * .4, x + w - 4, y + h * .4], fill=W, width=2)
        d.line([x + 5, y + h * .68, x + w - 5, y + h * .68], fill=W, width=1)
    elif code == "NP":
        d.polygon([(x + 2, y + 1), (x + w - 2, y + h * .45), (x + w * .45, y + h * .45),
                   (x + w - 2, y + h - 1), (x + 2, y + h - 1)], fill=(220, 20, 60), outline=B)
    elif code == "KE": H([K, W, R, W, G])
    elif code == "PG":
        d.polygon([(x + 1, y + 1), (x + w - 1, y + 1), (x + 1, y + h - 1)], fill=K)
        d.polygon([(x + w - 1, y + 1), (x + w - 1, y + h - 1), (x + 1, y + h - 1)], fill=R)
        d.ellipse([x + 4, y + 3, x + 8, y + 7], fill=Y)
    elif code == "SD":
        H([R, W, K]); d.polygon([(x + 1, y + 1), (x + w * .4, y + h / 2), (x + 1, y + h - 1)], fill=G)
    elif code == "VE": H([Y, B, R])
    elif code == "MX": V([G, W, R])
    elif code == "CA":
        V([R, W, R]); d.polygon([(x + w/2, y + 3), (x + w/2 + 4, y + h - 4), (x + w/2 - 4, y + h - 4)], fill=R)
    elif code == "AR": H([(110, 180, 230), W, (110, 180, 230)])
    elif code == "JP":
        d.ellipse([x + w/2 - 4, y + h/2 - 4, x + w/2 + 4, y + h/2 + 4], fill=R)
    elif code == "FR": V([B, W, R])
    elif code == "SV": H([B, W, B])
    elif code == "HT": H([B, R])
    elif code == "AU":
        d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=NAVY)
        d.rectangle([x + 1, y + 1, x + w * .5, y + h * .5], fill=B)
        for sx, sy in [(0.7, 0.3), (0.8, 0.65), (0.62, 0.8), (0.25, 0.75)]:
            d.ellipse([x + w * sx - 1.5, y + h * sy - 1.5, x + w * sx + 1.5, y + h * sy + 1.5], fill=W)
    elif code == "CD":
        d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=(0, 150, 220))
        d.line([x + 1, y + h - 1, x + w - 1, y + 1], fill=R, width=4)
    elif code == "ES": H([R, Y, Y, R])
    elif code == "NO":
        d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=R)
        d.rectangle([x + w * .3, y + 1, x + w * .48, y + h - 1], fill=W)
        d.rectangle([x + 1, y + h * .38, x + w - 1, y + h * .62], fill=W)
        d.rectangle([x + w * .34, y + 1, x + w * .44, y + h - 1], fill=NAVY)
        d.rectangle([x + 1, y + h * .43, x + w - 1, y + h * .57], fill=NAVY)
    elif code == "CH":
        d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=R)
        d.rectangle([x + w/2 - 2, y + 3, x + w/2 + 2, y + h - 3], fill=W)
        d.rectangle([x + w/2 - 6, y + h/2 - 2, x + w/2 + 6, y + h/2 + 2], fill=W)
    elif code == "BTC":
        d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=(247, 147, 26))
        d.text((x + w/2, y + h/2), "B", font=font(SANS_B, 11), fill=W, anchor="mm")


# ------------------------------------------------------------ mini scenes
def scene_chip(x, y, s):
    d.rounded_rectangle([x, y, x + s, y + s], 4, fill=(30, 90, 60))
    d.rectangle([x + s*.28, y + s*.28, x + s*.72, y + s*.72], fill=(20, 20, 20), outline=(200, 200, 200))
    for i in range(4):
        p = x + 5 + i * (s - 10) / 3
        d.line([p, y + 2, p, y + s*.28], fill=(210, 180, 90), width=2)
        d.line([p, y + s*.72, p, y + s - 2], fill=(210, 180, 90), width=2)


def scene_boat(x, y, s):
    d.rectangle([x, y + s*.62, x + s, y + s], fill=(70, 130, 180))
    d.polygon([(x + 3, y + s*.62), (x + s - 3, y + s*.62), (x + s*.78, y + s*.85), (x + s*.22, y + s*.85)], fill=(120, 70, 40))
    d.line([x + s/2, y + 4, x + s/2, y + s*.62], fill=INK, width=2)
    d.polygon([(x + s/2 + 2, y + 6), (x + s/2 + 2, y + s*.55), (x + s*.85, y + s*.55)], fill=(240, 235, 220), outline=GREY)
    for i in range(3):
        d.arc([x + 2 + i * s/3, y + s*.8, x + s/3 + i * s/3, y + s*.98], 0, 180, fill=WAVE, width=2)


WAVE = (220, 240, 250)


def scene_tent(x, y, s):
    d.rectangle([x, y + s*.66, x + s, y + s], fill=(90, 140, 190))
    d.polygon([(x + s*.12, y + s*.7), (x + s/2, y + s*.18), (x + s*.88, y + s*.7)], fill=(225, 215, 195), outline=GREY)
    d.polygon([(x + s*.42, y + s*.7), (x + s/2, y + s*.42), (x + s*.58, y + s*.7)], fill=(90, 80, 70))
    for i in range(4):
        d.line([x + 4 + i * 9, y + 2, x + 1 + i * 9, y + 12], fill=(90, 140, 190), width=2)


def scene_tanker(x, y, s):
    d.rectangle([x, y + s*.68, x + s, y + s], fill=(60, 110, 160))
    d.polygon([(x + 2, y + s*.68), (x + s - 2, y + s*.68), (x + s*.85, y + s*.86), (x + s*.15, y + s*.86)], fill=(50, 55, 65))
    d.rectangle([x + s*.62, y + s*.3, x + s*.85, y + s*.68], fill=(235, 235, 230), outline=GREY)
    for i in range(3):
        d.rectangle([x + 5 + i * 11, y + s*.52, x + 13 + i * 11, y + s*.68], fill=(180, 60, 40))
    cx, cy = x + s*.2, y + s*.9
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK)
    for a in range(0, 360, 60):
        import math
        d.line([cx, cy, cx + 7 * math.cos(math.radians(a)), cy + 7 * math.sin(math.radians(a))], fill=INK, width=2)


def scene_dome(x, y, s):
    d.arc([x + s*.18, y + 2, x + s*.82, y + s*.62], 180, 360, fill=(190, 120, 70), width=5)
    d.line([x + s/2, y + 1, x + s/2, y + 8], fill=INK, width=2)
    for i in range(5):
        px = x + 5 + i * (s - 10) / 4
        d.rectangle([px - 2, y + s*.42, px + 2, y + s*.85], fill=(215, 205, 185), outline=GREY)
    d.rectangle([x + 2, y + s*.85, x + s - 2, y + s*.94], fill=(170, 160, 140))


def scene_thermo(x, y, s):
    d.ellipse([x + s*.55, y + 2, x + s - 2, y + s*.45], fill=(255, 190, 60), outline=(230, 140, 20))
    d.rounded_rectangle([x + s*.3, y + 3, x + s*.48, y + s*.8], 6, fill=(255, 255, 255), outline=GREY)
    d.rectangle([x + s*.34, y + s*.3, x + s*.44, y + s*.8], fill=RED)
    d.ellipse([x + s*.24, y + s*.72, x + s*.54, y + s - 2], fill=RED)


def scene_train(x, y, s):
    d.rounded_rectangle([x + 3, y + s*.18, x + s - 3, y + s*.68], 5, fill=(40, 110, 70), outline=INK)
    for i in range(3):
        d.rectangle([x + 7 + i * 12, y + s*.3, x + 15 + i * 12, y + s*.48], fill=(200, 230, 245))
    d.line([x + 2, y + s*.85, x + s - 2, y + s*.85], fill=INK, width=2)
    for i in range(5):
        d.line([x + 5 + i * 9, y + s*.78, x + 5 + i * 9, y + s*.92], fill=GREY, width=2)


def scene_pumpjack(x, y, s):
    d.line([x + s*.2, y + s*.9, x + s*.5, y + s*.35], fill=INK, width=3)
    d.line([x + s*.8, y + s*.9, x + s*.5, y + s*.35], fill=INK, width=3)
    d.line([x + s*.12, y + s*.22, x + s*.85, y + s*.42], fill=(160, 60, 40), width=5)
    d.ellipse([x + s*.06, y + s*.14, x + s*.24, y + s*.34], fill=(160, 60, 40))
    d.line([x + 2, y + s*.92, x + s - 2, y + s*.92], fill=INK, width=2)


def scene_cube(x, y, s):
    cols = [RED, (255, 140, 0), (255, 210, 0), (0, 160, 80), (0, 90, 200), (255, 255, 255)]
    cell = (s - 6) / 3
    for r in range(3):
        for c in range(3):
            d.rectangle([x + 3 + c * cell, y + 3 + r * cell,
                         x + 3 + (c + 1) * cell - 1, y + 3 + (r + 1) * cell - 1],
                        fill=cols[(r * 3 + c) % 6], outline=INK)


def scene_chart(x, y, s):
    d.rectangle([x + 2, y + 2, x + s - 2, y + s - 2], fill=(255, 255, 255), outline=GREY)
    pts = [(x + 5, y + s*.75), (x + s*.35, y + s*.55), (x + s*.55, y + s*.65), (x + s - 6, y + s*.25)]
    d.line(pts, fill=(0, 140, 70), width=3)
    d.polygon([(x + s - 6, y + s*.18), (x + s - 13, y + s*.3), (x + s - 3, y + s*.32)], fill=(0, 140, 70))


def scene_columns(x, y, s):
    d.polygon([(x + 2, y + s*.28), (x + s/2, y + 3), (x + s - 2, y + s*.28)], fill=NAVY)
    for i in range(4):
        px = x + 6 + i * (s - 12) / 3
        d.rectangle([px - 2, y + s*.34, px + 2, y + s*.82], fill=(215, 205, 185), outline=GREY)
    d.rectangle([x + 2, y + s*.84, x + s - 2, y + s*.93], fill=NAVY)


ICONS = {"chip": scene_chip, "boat": scene_boat, "tent": scene_tent,
         "tanker": scene_tanker, "dome": scene_dome, "thermo": scene_thermo,
         "train": scene_train, "pump": scene_pumpjack, "cube": scene_cube,
         "chart": scene_chart, "cols": scene_columns}

# ----------------------------------------------------------------- header
M = 26
d.rectangle([M, 22, SIZE - M, 27], fill=INK)
d.text((M, 34), "THE WORLD IN A DAY", font=font(SERIF_B, 42), fill=INK)
d.text((SIZE - M, 40), "Thursday 3 December 2026", font=font(SERIF_B, 21),
       fill=RED, anchor="ra")
d.text((SIZE - M, 66), "30 sourced stories · 6 continents · 12 drawn scenes",
       font=font(COND, 15), fill=GREY, anchor="ra")
d.line([M, 92, SIZE - M, 92], fill=INK, width=2)
d.line([M, 96, SIZE - M, 96], fill=RED, width=3)

# ------------------------------------------------------------- lead story
LX, LW = M, 600
d.text((LX, 106), "KYIV, UKRAINE — LEAD STORY", font=font(COND_B, 14), fill=RED)
flag(LX + 205, 104, 30, 20, "UA")
text_block(LX, 124, "Missile hits Kyiv shopping centre on third straight day of strikes",
           font(SERIF_B, 30), LW, leading=34, max_lines=2)
text_block(LX, 196, "At least 4 dead at the Obolon mall, dozens wounded; 33 civilians "
                    "killed in three days as drones and missiles overwhelm air defences.",
           font(SANS, 14), LW, fill=(60, 56, 50), leading=18, max_lines=2)

# Kyiv scene: skyline, mall, missile, fire, smoke
SX, SY, SW, SH = LX, 238, LW, 122
for i in range(SH):
    t = i / SH
    d.line([SX, SY + i, SX + SW, SY + i],
           fill=(int(250 - 60 * t), int(205 - 70 * t), int(160 - 40 * t)))
d.ellipse([SX + SW - 95, SY + 12, SX + SW - 55, SY + 52], fill=(255, 220, 130))
buildings = [(0, 40, 58), (62, 30, 46), (112, 48, 52), (168, 34, 40), (212, 44, 62),
             (430, 38, 54), (488, 52, 48), (540, 34, 60)]
for bx, bh, bw in buildings:
    d.rectangle([SX + bx, SY + SH - bh, SX + bx + bw, SY + SH], fill=(70, 72, 88))
    for wy in range(SY + SH - bh + 8, SY + SH - 8, 13):
        for wx in range(SX + bx + 7, SX + bx + bw - 6, 13):
            d.rectangle([wx, wy, wx + 6, wy + 7], fill=(255, 225, 150))
# mall block centre, in front of the skyline
MX0, MY0 = SX + 278, SY + SH - 78
d.rectangle([MX0, MY0, MX0 + 148, SY + SH], fill=(168, 162, 154), outline=(90, 88, 84), width=2)
d.rectangle([MX0, MY0, MX0 + 148, MY0 + 17], fill=NAVY)
d.text((MX0 + 40, MY0 + 8), "SHOPPING", font=font(COND_B, 13),
       fill=(255, 255, 255), anchor="mm")
d.text((MX0 + 112, MY0 + 8), "CENTRE", font=font(COND_B, 13),
       fill=(255, 255, 255), anchor="mm")
for i in range(5):
    d.rectangle([MX0 + 10 + i * 28, MY0 + 26, MX0 + 31 + i * 28, MY0 + 50],
                fill=(170, 205, 225), outline=(110, 120, 130))
d.rectangle([MX0 + 58, MY0 + 54, MX0 + 90, SY + SH], fill=(90, 100, 112))
# blast hole + flames + smoke
d.polygon([(MX0 + 52, MY0 + 16), (MX0 + 92, MY0 + 16), (MX0 + 80, MY0 + 46),
           (MX0 + 60, MY0 + 46)], fill=(35, 32, 30))
for fx, fh, fc in [(58, 34, (255, 120, 30)), (70, 46, (255, 170, 40)), (82, 30, (230, 70, 25))]:
    d.polygon([(MX0 + fx - 9, MY0 + 18), (MX0 + fx, MY0 + 18 - fh), (MX0 + fx + 9, MY0 + 18)], fill=fc)
for i, (ox, oy, r) in enumerate([(88, -30, 11), (110, -42, 15), (136, -52, 18)]):
    d.ellipse([MX0 + ox - r, MY0 + oy - r, MX0 + ox + r, MY0 + oy + r],
              fill=(90, 88, 92, 165 - i * 35))
# incoming missile with trail + a drone
d.line([SX + 120, SY + 14, MX0 + 66, MY0 - 34], fill=(255, 255, 255), width=3)
d.line([SX + 120, SY + 18, MX0 + 66, MY0 - 30], fill=(200, 195, 190), width=2)
d.polygon([(MX0 + 58, MY0 - 40), (MX0 + 78, MY0 - 26), (MX0 + 62, MY0 - 20)], fill=(60, 60, 66))
dx, dy = SX + 470, SY + 26
d.ellipse([dx - 7, dy - 4, dx + 7, dy + 4], fill=(45, 45, 52))
for ax, ay in [(-16, -9), (16, -9), (-16, 9), (16, 9)]:
    d.line([dx, dy, dx + ax, dy + ay], fill=(45, 45, 52), width=2)
    d.ellipse([dx + ax - 6, dy + ay - 2, dx + ax + 6, dy + ay + 2], outline=(45, 45, 52))
d.rectangle([SX, SY + SH - 20, SX + SW, SY + SH], fill=(30, 28, 34))
d.rectangle([SX, SY, SX + SW, SY + SH], outline=INK, width=2)
d.text((SX + 10, SY + SH - 17), "Obolon district, Kyiv — third day of daytime strikes",
       font=font(COND_B, 13), fill=(255, 255, 255))

# -------------------------------------------------------------------- map
PX, PW = 642, SIZE - M - 642
d.rounded_rectangle([PX, 106, PX + PW, 360], 8, fill=(226, 236, 242), outline=LINE, width=2)
d.text((PX + 14, 114), "WHERE IT HAPPENED", font=font(COND_B, 15), fill=NAVY)
d.text((PX + PW - 14, 114), "red dots = stories", font=font(COND, 13),
       fill=GREY, anchor="ra")
MAP = (PX + 10, 138, PX + PW - 10, 330)


def project(lon, lat):
    x = MAP[0] + (lon + 170) / 355 * (MAP[2] - MAP[0])
    y = MAP[1] + (74 - lat) / 132 * (MAP[3] - MAP[1])
    return x, y


CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-78, 58), (-65, 50), (-60, 46), (-70, 42), (-74, 39), (-76, 35), (-81, 31),
     (-81, 25), (-84, 30), (-89, 29), (-97, 26), (-97, 22), (-94, 18), (-87, 15),
     (-83, 9), (-78, 7), (-83, 15), (-90, 14), (-97, 16), (-105, 20), (-110, 24),
     (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-130, 54), (-145, 60), (-158, 58), (-165, 60)],
    # South America
    [(-78, 7), (-72, 12), (-62, 10), (-52, 5), (-44, -3), (-35, -8), (-39, -13),
     (-41, -23), (-48, -27), (-52, -33), (-58, -39), (-62, -41), (-65, -45),
     (-68, -50), (-68, -55), (-71, -54), (-74, -50), (-73, -44), (-73, -37),
     (-71, -30), (-70, -20), (-70, -18), (-75, -15), (-77, -12), (-80, -5), (-80, 1)],
    # Africa
    [(-17, 15), (-16, 21), (-13, 28), (-9, 32), (-6, 35), (10, 37), (11, 34),
     (20, 32), (30, 31), (32, 31), (34, 28), (38, 22), (40, 15), (43, 12),
     (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (38, -18), (36, -22),
     (33, -26), (28, -33), (20, -35), (17, -32), (15, -27), (13, -18), (12, -10),
     (9, -1), (9, 4), (-3, 5), (-8, 5), (-13, 8), (-17, 12)],
    # Europe
    [(-9, 43), (-9, 37), (-6, 36), (-2, 37), (0, 39), (3, 42), (7, 44), (10, 44),
     (12, 46), (14, 45), (18, 40), (16, 38), (18, 40), (20, 40), (23, 37), (24, 38),
     (26, 40), (28, 41), (30, 46), (32, 46), (38, 47), (40, 50), (48, 52), (50, 55),
     (45, 60), (40, 64), (35, 65), (32, 70), (25, 71), (18, 69), (14, 67), (10, 63),
     (5, 60), (5, 58), (8, 57), (10, 57), (12, 55), (18, 56), (21, 60), (25, 60),
     (28, 60), (30, 62), (28, 66), (24, 66), (20, 64), (18, 60), (12, 54), (8, 54),
     (3, 52), (0, 51), (-2, 50), (-5, 48), (-2, 44), (-9, 44)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 58), (-1, 57), (0, 54), (1, 51)],
    # Asia
    [(28, 41), (36, 36), (36, 33), (34, 28), (39, 21), (43, 12), (45, 12), (52, 15),
     (55, 17), (59, 22), (57, 26), (52, 26), (50, 29), (48, 30), (54, 26), (57, 27),
     (61, 25), (66, 25), (68, 23), (72, 20), (73, 16), (76, 10), (77, 8), (80, 10),
     (80, 15), (84, 19), (88, 22), (92, 21), (94, 17), (97, 15), (98, 10), (100, 6),
     (103, 1), (104, 8), (107, 11), (109, 15), (106, 20), (110, 20), (114, 22),
     (118, 25), (121, 28), (122, 31), (120, 34), (122, 37), (124, 40), (126, 41),
     (130, 42), (132, 43), (135, 45), (138, 46), (141, 50), (142, 54), (140, 56),
     (150, 60), (156, 52), (160, 55), (162, 60), (170, 66), (178, 66), (170, 70),
     (150, 70), (130, 72), (110, 74), (90, 75), (75, 72), (60, 69), (50, 68),
     (45, 64), (40, 60), (40, 52), (38, 47), (32, 46), (30, 46)],
    # Indonesia / Papua blobs
    [(95, 5), (104, -3), (106, -6), (100, -1), (96, 2)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (116, -3), (110, -3)],
    [(131, -1), (141, -3), (147, -6), (150, -9), (146, -8), (138, -7), (132, -4)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32),
     (134, -33), (136, -35), (138, -36), (140, -38), (145, -38), (150, -37),
     (153, -30), (153, -25), (151, -20), (149, -18), (146, -19), (143, -15),
     (142, -11), (142, -14), (141, -17), (140, -18), (136, -15), (135, -12),
     (132, -11), (130, -13), (126, -14), (122, -17), (118, -20), (114, -21)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 42), (139, 38), (135, 34), (131, 33)],
]
for poly in CONTINENTS:
    d.polygon([project(lon, lat) for lon, lat in poly],
              fill=(196, 210, 188), outline=(140, 160, 135))

DOTS = [(30.5, 50.4), (-96, 41.3), (6.1, 46.2), (77.2, 28.6), (-77, 38.9),
        (-16.5, 19.5), (117.2, 39.1), (34.3, 31.4), (56.5, 26.5), (38.7, 9),
        (138.9, -4.1), (-77, 38.9), (46.7, 24.6), (85.3, 27.7), (35.6, 3.1),
        (147.2, -9.5), (32.5, 15.6), (-66.9, 10.5), (-117, 32.5), (-75.7, 45.4),
        (-58.4, -34.6), (139.7, 35.7), (2.35, 48.9), (-89.2, 13.7), (-72.3, 18.5),
        (151.2, -33.9), (23.5, -2.5), (-3.7, 40.4), (10.7, 59.9), (139.7, 35.7)]
for lon, lat in DOTS:
    cx, cy = project(lon, lat)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED, outline=(255, 255, 255), width=1)
d.text((PX + 14, 338), "Europe · Africa · Asia · Americas · Oceania — every dot a sourced story",
       font=font(COND, 12.5), fill=GREY)

# ------------------------------------------------------- secondary stories
SECOND = [
    ("US", "OMAHA, UNITED STATES", "Warren Buffett dies at 96",
     "Pledged over 99% of his wealth, about $158bn.", "chart"),
    ("CH", "GENEVA, SWITZERLAND", "November past 2°C; record El Niño",
     "UN: peak due Dec–Jan; 49m more face acute food insecurity.", "thermo"),
    ("IN", "NEW DELHI, INDIA", "Parliament votes 550 → 850 seats",
     "Upper house passes expansion and district redraw bill.", "dome"),
]
SY2 = 368
cw = (SIZE - 2 * M - 24) / 3
for i, (code, place, head, sub, icon) in enumerate(SECOND):
    x = M + i * (cw + 12)
    d.rounded_rectangle([x, SY2, x + cw, SY2 + 92], 7, fill=CARD, outline=LINE, width=2)
    d.rectangle([x, SY2, x + cw, SY2 + 5], fill=RED)
    flag(x + 10, SY2 + 12, 28, 19, code)
    d.text((x + 44, SY2 + 14), place, font=font(COND_B, 12), fill=RED)
    ICONS[icon](x + cw - 48, SY2 + 12, 38)
    text_block(x + 10, SY2 + 36, head, font(SERIF_B, 17), cw - 62, leading=20, max_lines=2)
    text_block(x + 10, SY2 + 74, sub, font(COND, 12.5), cw - 20,
               fill=(70, 66, 60), leading=14, max_lines=1)

# --------------------------------------------------------------- story grid
GRID = [
    ("US", "WASHINGTON, USA", "Nvidia's Huang: chips smuggled to China", "chip"),
    ("MR", "OFF MAURITANIA", "224 dead as migrant boat from Senegal grounds", "boat"),
    ("KP", "TIANJIN, CHINA", "Kim Jong Un wraps up Beijing state visit", "train"),
    ("PS", "GAZA", "Floods swamp 20,000 tents; child drowns", "tent"),
    ("IR", "STRAIT OF HORMUZ", "More tankers hit sea mines; 163 ships turned back", "tanker"),
    ("ET", "ADDIS ABABA, ETHIOPIA", "Parliament approves presidential system for 2027", "cols"),
    ("ID", "WAMENA, PAPUA", "At least 17 killed in Papua unrest, reports to 38", None),
    ("BTC", "WASHINGTON, USA", "Bitcoin falls 9% on quantum-encryption warning", None),
    ("SA", "RIYADH, SAUDI ARABIA", "Houthi missile over Riyadh; 4 Syrian officers killed", None),
    ("NP", "KATHMANDU, NEPAL", "3,915 flood missing declared dead; toll past 5,000", None),
    ("KE", "TURKANA, KENYA", "Kenya starts oil output: 20,000 barrels a day", "pump"),
    ("PG", "PORT MORESBY, PNG", "Parliament rejects Bougainville independence vote", None),
    ("SD", "KHARTOUM, SUDAN", "UAE quits Sudan peace Quad; Nyala aid strike", None),
    ("VE", "CARACAS, VENEZUELA", "González returns after 2+ years in exile", None),
    ("MX", "TIJUANA, MEXICO", "Record storm floods Tijuana and S. California", None),
    ("CA", "OTTAWA, CANADA", "Carney abandons 2030 climate target", None),
    ("AR", "BUENOS AIRES, ARGENTINA", "Poverty rises to 43.4% in third quarter", None),
    ("JP", "TOKYO, JAPAN", "Yen weak near 160.9 per dollar; US yields over 5%", None),
    ("FR", "PARIS, FRANCE", "France to announce 8 new nuclear reactors", None),
    ("SV", "SAN SALVADOR, EL SALVADOR", "Mass trial of 500 gang suspects, 15,000 crimes", None),
    ("HT", "CARREFOUR, HAITI", "Troops retake power plant from gangs", None),
    ("AU", "NEW SOUTH WALES, AUSTRALIA", "Coalmine extension approved into the 2040s", None),
    ("CD", "EASTERN DR CONGO", "Fighting overwhelms hospital; Ebola vaccine trial", None),
    ("ES", "MADRID, SPAIN", "PP and Vox open talks to form government", None),
    ("NO", "OSLO, NORWAY", "Nobel chair ousted, breaking 125-year tradition", None),
    ("JP", "TOKYO, JAPAN", "Robot solves Rubik's Cube in 0.081 seconds", "cube"),
]
GY, COLS = 470, 4
gw = (SIZE - 2 * M - (COLS - 1) * 8) / COLS
gh = 66
for i, (code, place, head, icon) in enumerate(GRID):
    x = M + (i % COLS) * (gw + 8)
    y = GY + (i // COLS) * (gh + 5)
    d.rounded_rectangle([x, y, x + gw, y + gh], 6, fill=CARD, outline=LINE, width=1)
    flag(x + 8, y + 7, 26, 17, code)
    d.text((x + 40, y + 8), place, font=font(COND_B, 11), fill=RED)
    if icon:
        ICONS[icon](x + gw - 42, y + 22, 34)
    text_block(x + 8, y + 28, head, font(COND_B, 14.5),
               gw - 16 - (40 if icon else 0), leading=16, max_lines=2)

# sources box fills the last two grid slots
sx = M + 2 * (gw + 8)
sy = GY + 6 * (gh + 5)
d.rounded_rectangle([sx, sy, SIZE - M, sy + gh], 6, fill=NAVY)
text_block(sx + 12, sy + 9,
           "SOURCES — BBC · Guardian · France 24 · Al Jazeera · CNBC · AP · Reuters · UN News",
           font(COND_B, 13), 2 * gw - 8, fill=(255, 255, 255), leading=16, max_lines=2)
d.text((sx + 12, sy + 44), "All 30 stories reported Thursday 3 December 2026.",
       font=font(COND, 13), fill=(190, 210, 235))

d.line([M, 968, SIZE - M, 968], fill=INK, width=2)
d.text((SIZE / 2, 976),
       "Illustrated world front page — Kyiv mall strike · Buffett dies at 96 · November past 2°C · India 850-seat bill",
       font=font(COND_B, 14), fill=INK, anchor="ma")

out = HERE / "entry.png"
img.save(out, optimize=True)
print(out, img.size, out.stat().st_size)
