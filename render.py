"""Render the 3 December 2026 global briefing poster at 1024x1024.

Local-only Pillow renderer. The shipped entrypoint (main.py) is pure
stdlib and byte-copies the PNG produced here.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor, downscaled at the end for crisp edges
W = H = 1024 * S
OUT = Path(__file__).resolve().parent / "entry.png"

NAVY = (13, 33, 64)
NAVY2 = (22, 52, 96)
PAPER = (247, 243, 234)
CARD = (255, 253, 248)
INK = (23, 32, 43)
MUTED = (96, 106, 120)
LINE = (214, 207, 192)
RED = (190, 44, 38)
TEAL = (14, 116, 120)
AMBER = (214, 138, 24)
GREEN = (38, 128, 74)
BLUE = (43, 96, 168)
PURPLE = (104, 72, 160)

SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIFB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def rr(d, box, radius, **kw):
    x0, y0, x1, y1 = box
    safe = max(0.0, min(radius, (x1 - x0) / 2 - 0.6, (y1 - y0) / 2 - 0.6))
    d.rounded_rectangle([v * S for v in box], radius=safe * S, **kw)


def rect(d, box, **kw):
    d.rectangle([v * S for v in box], **kw)


def ell(d, box, **kw):
    d.ellipse([v * S for v in box], **kw)


def poly(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def line(d, pts, fill, width=2):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S))


def text(d, xy, s, fnt, fill=INK, anchor="la"):
    d.text((xy[0] * S, xy[1] * S), s, font=fnt, fill=fill, anchor=anchor)


def text_w(d, s, fnt):
    return d.textlength(s, font=fnt) / S


def wrap(d, s, fnt, max_w):
    words, rows, cur = s.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(d, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            rows.append(cur)
            cur = word
    if cur:
        rows.append(cur)
    return rows


def block(d, x, y, s, fnt, max_w, leading, fill=INK, max_rows=99):
    rows = wrap(d, s, fnt, max_w)[:max_rows]
    for i, row in enumerate(rows):
        text(d, (x, y + i * leading), row, fnt, fill)
    return y + len(rows) * leading


CHIP_COLORS = {
    "CONFIRMED": RED,
    "OFFICIAL": BLUE,
    "REPORTED": (154, 96, 12),
    "FORECAST": PURPLE,
}


def chip(d, x, y, label, align_right=False, height=15):
    fnt = font(SANSB, 8 if height >= 15 else 7)
    w = text_w(d, label, fnt) + 12
    if align_right:
        x -= w
    rr(d, (x, y, x + w, y + height), height / 2 - 0.5, fill=CHIP_COLORS[label])
    text(d, (x + w / 2, y + height / 2), label, fnt, (255, 255, 255), anchor="mm")
    return w


def number_badge(d, cx, cy, n, fill=RED, r=11):
    ell(d, (cx - r, cy - r, cx + r, cy + r), fill=fill, outline=(255, 255, 255), width=int(2 * S))
    text(d, (cx, cy + 0.5), str(n), font(SANSB, 11 if n < 10 else 9.5),
         (255, 255, 255), anchor="mm")


# ---------------------------------------------------------------- scenes
def scene(d, kind, x, y, w, h):
    """Simple flat-shape scene clipped to the given box (approx. by design)."""
    skies = {
        "kyiv": (52, 62, 92), "train": (176, 205, 224), "heat": (250, 205, 140),
        "boat": (150, 198, 220), "parliament": (222, 226, 214),
        "chart": (220, 232, 244), "chip": (36, 48, 74), "tents": (168, 182, 196),
        "flood": (188, 214, 226), "space": (16, 24, 52), "visa": (226, 220, 198),
        "flee": (238, 214, 168), "quake": (214, 222, 200),
    }
    rect(d, (x, y, x + w, y + h), fill=skies[kind])
    cx, base = x + w / 2, y + h
    if kind == "kyiv":
        for i, bw in enumerate([0.16, 0.13, 0.18, 0.12, 0.16]):
            bx = x + w * (0.06 + i * 0.19)
            bh = h * (0.42 + (i % 3) * 0.14)
            rect(d, (bx, base - bh, bx + w * bw, base), fill=(24, 30, 48))
            for r in range(3):
                for c in range(2):
                    if (i + r + c) % 3:
                        rect(d, (bx + 5 + c * 11, base - bh + 7 + r * 13,
                                 bx + 11 + c * 11, base - bh + 13 + r * 13),
                             fill=(250, 205, 110))
        poly(d, [(cx - 26, y + 34), (cx - 6, y + 12), (cx + 2, y + 28),
                 (cx + 24, y + 14), (cx + 18, y + 36), (cx + 34, y + 44),
                 (cx, y + 48), (cx - 34, y + 44)], fill=(244, 124, 42))
        ell(d, (cx - 13, y + 24, cx + 13, y + 46), fill=(255, 196, 64))
    elif kind == "train":
        poly(d, [(x, base - h * 0.34), (x + w * 0.3, y + h * 0.24),
                 (x + w * 0.52, base - h * 0.34)], fill=(112, 150, 132))
        poly(d, [(x + w * 0.42, base - h * 0.34), (x + w * 0.72, y + h * 0.18),
                 (x + w, base - h * 0.34)], fill=(88, 128, 112))
        rect(d, (x, base - h * 0.34, x + w, base), fill=(96, 110, 96))
        ty = base - h * 0.52
        rr(d, (x + w * 0.16, ty, x + w * 0.86, ty + h * 0.30), 7, fill=(38, 84, 62))
        rect(d, (x + w * 0.16, ty + h * 0.20, x + w * 0.86, ty + h * 0.25),
             fill=(240, 200, 84))
        for i in range(6):
            wx = x + w * (0.21 + i * 0.105)
            rect(d, (wx, ty + 6, wx + w * 0.065, ty + 6 + h * 0.11),
                 fill=(214, 234, 240))
        line(d, [(x + 8, base - 8), (x + w - 8, base - 8)], (60, 60, 60), 3)
        for i in range(9):
            tx = x + 14 + i * (w - 28) / 8
            line(d, [(tx, base - 13), (tx, base - 3)], (90, 70, 50), 3)
    elif kind == "heat":
        gd = h * 0.84
        gx = x + w * 0.13
        ell(d, (gx, y + h * 0.08, gx + gd, y + h * 0.08 + gd),
             fill=(84, 150, 196))
        for dx, dy, r in [(0.10, 0.22, 0.20), (0.48, 0.44, 0.26), (0.22, 0.64, 0.15)]:
            ell(d, (gx + gd * dx, y + h * 0.08 + gd * dy,
                    gx + gd * (dx + r * 1.5), y + h * 0.08 + gd * (dy + r)),
                 fill=(96, 168, 96))
        tx = x + w * 0.68
        rr(d, (tx, y + h * 0.10, tx + 20, y + h * 0.78), 10, fill=(255, 252, 244),
           outline=(150, 90, 60), width=int(2 * S))
        rect(d, (tx + 6, y + h * 0.24, tx + 14, y + h * 0.80), fill=RED)
        ell(d, (tx - 4, y + h * 0.70, tx + 24, y + h * 0.70 + 28), fill=RED)
        text(d, (x + w * 0.84, y + h * 0.34), "+2.05°", font(SANSB, 21), RED, anchor="mm")
        text(d, (x + w * 0.84, y + h * 0.56), "November", font(SANSB, 11),
             (140, 70, 30), anchor="mm")
    elif kind == "boat":
        rect(d, (x, base - h * 0.36, x + w, base), fill=(36, 104, 150))
        for i in range(5):
            wy = base - h * 0.30 + i * 7
            line(d, [(x + 8 + (i % 2) * 16, wy), (x + w * 0.4, wy - 4),
                     (x + w * 0.7, wy), (x + w - 10, wy - 4)], (170, 216, 238), 2)
        poly(d, [(cx - w * 0.30, base - h * 0.40), (cx + w * 0.30, base - h * 0.40),
                 (cx + w * 0.18, base - h * 0.18), (cx - w * 0.18, base - h * 0.18)],
             fill=(122, 74, 44))
        line(d, [(cx, base - h * 0.40), (cx, y + h * 0.16)], (80, 56, 36), 3)
        poly(d, [(cx + 3, y + h * 0.18), (cx + 3, base - h * 0.44),
                 (cx + w * 0.24, base - h * 0.44)], fill=(250, 246, 232))
        poly(d, [(cx - 3, y + h * 0.26), (cx - 3, base - h * 0.44),
                 (cx - w * 0.20, base - h * 0.44)], fill=(236, 224, 196))
    elif kind == "parliament":
        rect(d, (x, base - 10, x + w, base), fill=(150, 140, 118))
        poly(d, [(cx - w * 0.34, y + h * 0.34), (cx, y + h * 0.12),
                 (cx + w * 0.34, y + h * 0.34)], fill=(168, 92, 52))
        rect(d, (cx - w * 0.34, y + h * 0.34, cx + w * 0.34, y + h * 0.44),
             fill=(190, 120, 70))
        for i in range(6):
            colx = cx - w * 0.28 + i * w * 0.112
            rect(d, (colx, y + h * 0.46, colx + w * 0.05, base - 10),
                 fill=(244, 238, 224))
    elif kind == "chart":
        for i in range(4):
            gy = y + 8 + i * (h - 16) / 3
            line(d, [(x + 10, gy), (x + w - 10, gy)], (188, 204, 220), 1.4)
        pts = [(x + w * 0.08, y + h * 0.24), (x + w * 0.32, y + h * 0.38),
               (x + w * 0.54, y + h * 0.34), (x + w * 0.74, y + h * 0.58),
               (x + w * 0.92, y + h * 0.78)]
        line(d, pts, TEAL, 4)
        for px, py in pts:
            ell(d, (px - 5, py - 5, px + 5, py + 5), fill=TEAL)
        text(d, (x + w * 0.30, y + h * 0.72), "181k", font(SANSB, 19), TEAL, anchor="mm")
    elif kind == "chip":
        s = min(w, h) * 0.52
        rr(d, (cx - s / 2, y + h / 2 - s / 2, cx + s / 2, y + h / 2 + s / 2), 8,
           fill=(24, 140, 84), outline=(140, 230, 180), width=int(2 * S))
        rr(d, (cx - s * 0.26, y + h / 2 - s * 0.26, cx + s * 0.26,
               y + h / 2 + s * 0.26), 5, fill=(16, 60, 42))
        pin = min(9.0, h * 0.20)
        for i in range(5):
            t = -s * 0.36 + i * s * 0.18
            line(d, [(cx + t, y + h / 2 - s / 2), (cx + t, y + h / 2 - s / 2 - pin)],
                 (200, 210, 220), 3)
            line(d, [(cx + t, y + h / 2 + s / 2), (cx + t, y + h / 2 + s / 2 + pin)],
                 (200, 210, 220), 3)
            line(d, [(cx - s / 2 - pin, y + h / 2 + t), (cx - s / 2, y + h / 2 + t)],
                 (200, 210, 220), 3)
            line(d, [(cx + s / 2, y + h / 2 + t), (cx + s / 2 + pin, y + h / 2 + t)],
                 (200, 210, 220), 3)
    elif kind == "tents":
        for i in range(14):
            rx = x + 8 + i * (w - 16) / 13
            line(d, [(rx, y + 4), (rx - 6, y + h * 0.42)], (220, 232, 244), 2)
        rect(d, (x, base - h * 0.20, x + w, base), fill=(96, 124, 150))
        for i, tx in enumerate([0.10, 0.38, 0.66]):
            bx = x + w * tx
            poly(d, [(bx, base - h * 0.16), (bx + w * 0.13, base - h * 0.52),
                     (bx + w * 0.26, base - h * 0.16)],
                 fill=[(240, 238, 228), (214, 226, 238), (240, 230, 210)][i])
            poly(d, [(bx + w * 0.09, base - h * 0.16), (bx + w * 0.13, base - h * 0.36),
                     (bx + w * 0.17, base - h * 0.16)], fill=(70, 84, 100))
    elif kind == "flood":
        poly(d, [(x, base - h * 0.30), (x + w * 0.30, y + h * 0.08),
                 (x + w * 0.55, base - h * 0.30)], fill=(120, 148, 168))
        poly(d, [(x + w * 0.38, base - h * 0.30), (x + w * 0.68, y + h * 0.16),
                 (x + w, base - h * 0.30)], fill=(96, 126, 150))
        poly(d, [(x + w * 0.24, y + h * 0.24), (x + w * 0.30, y + h * 0.08),
                 (x + w * 0.37, y + h * 0.24)], fill=(255, 255, 255))
        rect(d, (x, base - h * 0.30, x + w, base), fill=(64, 132, 178))
        for i in range(3):
            wy = base - h * 0.22 + i * 8
            line(d, [(x + 8, wy), (x + w * 0.35, wy - 4), (x + w * 0.65, wy),
                     (x + w - 8, wy - 4)], (190, 224, 244), 2)
    elif kind == "space":
        for sx, sy in [(0.12, 0.2), (0.3, 0.7), (0.55, 0.15), (0.8, 0.3),
                       (0.9, 0.75), (0.18, 0.85), (0.68, 0.85)]:
            ell(d, (x + w * sx, y + h * sy, x + w * sx + 3, y + h * sy + 3),
                fill=(255, 255, 255))
        pd = h * 0.86
        ell(d, (x + w * 0.07, base - pd - 3, x + w * 0.07 + pd, base - 3),
            fill=(64, 128, 196))
        ell(d, (x + w * 0.07 + pd * 0.22, base - pd * 0.78,
                x + w * 0.07 + pd * 0.62, base - pd * 0.42),
            fill=(96, 172, 104))
        bx, by = x + w * 0.66, y + h * 0.34
        rr(d, (bx - 12, by - 9, bx + 12, by + 9), 3, fill=(226, 230, 236))
        rect(d, (bx - 44, by - 6, bx - 14, by + 6), fill=(70, 110, 190))
        rect(d, (bx + 14, by - 6, bx + 44, by + 6), fill=(70, 110, 190))
        ell(d, (bx - 5, by + 9, bx + 5, by + 19), fill=(250, 190, 70))
    elif kind == "visa":
        pw = h * 0.78
        rr(d, (cx - pw / 2, y + h * 0.08, cx + pw / 2, base - h * 0.08), 5,
           fill=(32, 62, 120))
        er = h * 0.17
        ell(d, (cx - er, y + h * 0.20, cx + er, y + h * 0.20 + er * 2),
            outline=(240, 204, 110), width=int(2.2 * S))
        line(d, [(cx - pw * 0.32, y + h * 0.72), (cx + pw * 0.32, y + h * 0.72)],
             (240, 204, 110), 2.6)
        line(d, [(cx - pw * 0.22, y + h * 0.84), (cx + pw * 0.22, y + h * 0.84)],
             (240, 204, 110), 2.6)
        poly(d, [(x + w * 0.80, y + h * 0.66), (x + w * 0.88, y + h * 0.80),
                 (x + w * 0.98, y + h * 0.40)], fill=RED)
    elif kind == "flee":
        poly(d, [(x, base), (x + w * 0.34, y + h * 0.30), (x + w * 0.62, base)],
             fill=(168, 140, 92))
        poly(d, [(x + w * 0.44, base), (x + w * 0.76, y + h * 0.22), (x + w, base)],
             fill=(140, 116, 76))
        for i, fx in enumerate([0.30, 0.46, 0.60, 0.72]):
            px, py = x + w * fx, base - h * (0.30 - i * 0.03)
            ell(d, (px - 5, py - 22, px + 5, py - 12), fill=(52, 40, 30))
            line(d, [(px, py - 12), (px, py + 2)], (52, 40, 30), 4)
            line(d, [(px, py + 2), (px - 7, py + 14)], (52, 40, 30), 3.4)
            line(d, [(px, py + 2), (px + 8, py + 13)], (52, 40, 30), 3.4)
            rect(d, (px + 4, py - 16, px + 15, py - 4),
                 fill=[RED, TEAL, AMBER, BLUE][i])
    elif kind == "quake":
        rect(d, (x, base - h * 0.26, x + w, base), fill=(128, 112, 84))
        for i, bx in enumerate([0.08, 0.34, 0.62]):
            hx = x + w * bx
            rect(d, (hx, base - h * 0.58, hx + w * 0.22, base - h * 0.24),
                 fill=(240, 234, 218))
            poly(d, [(hx - 4, base - h * 0.58), (hx + w * 0.11, base - h * 0.78),
                     (hx + w * 0.22 + 4, base - h * 0.58)], fill=(176, 84, 56))
        line(d, [(x + w * 0.42, base - h * 0.24), (x + w * 0.50, base - h * 0.12),
                 (x + w * 0.46, base - 2), (x + w * 0.58, base)], (40, 32, 24), 3.4)
        for r in (16, 28):
            d.arc([ (cx - r) * S, (y + h * 0.30 - r) * S,
                    (cx + r) * S, (y + h * 0.30 + r) * S],
                  start=200, end=340, fill=RED, width=int(3 * S))


LEADS = [
    dict(n=1, kind="kyiv", head="Ukraine counts 25 dead from Wednesday strikes",
         dek="Kyiv tallied the toll on Thursday: the German embassy and "
             "National Opera were hit, 90+ hurt. A drone then killed 4 at "
             "the Obolon Oasis mall on Thursday.",
         why="Why it matters: the war's civilian toll is still climbing daily.",
         src="BBC / Reuters", status="CONFIRMED"),
    dict(n=2, kind="train", head="Kim Jong Un ends China visit, heads home by train",
         dek="North Korea's leader wrapped up a three-day state visit to "
             "China on Thursday and left by armoured train, Seoul's "
             "intelligence service reported.",
         why="Why it matters: Pyongyang is leaning harder on Beijing.",
         src="Yonhap / NIS", status="REPORTED"),
    dict(n=3, kind="heat", head="November first month past 2°C of warming",
         dek="Copernicus data put November at 2.05°C above pre-industrial "
             "levels — the first single month beyond the 2°C mark, AFP "
             "reported on Thursday.",
         why="Why it matters: a symbolic climate line has been crossed.",
         src="AFP / Copernicus", status="REPORTED"),
]

CARDS = [
    dict(n=4, kind="boat", head="Mauritania boat: 224 feared dead",
         dek="171 alive of ~395 aboard after capsize.",
         src="BBC / IOM", status="REPORTED"),
    dict(n=5, kind="parliament", head="India upper house backs bigger parliament",
         dek="Seats 550 → 850, passed 177–65.",
         src="The Hindu / DD", status="CONFIRMED"),
    dict(n=6, kind="chart", head="US jobless claims fall to 181,000",
         dek="Lowest weekly level since 1969.",
         src="US Labor Dept", status="OFFICIAL"),
    dict(n=7, kind="chip", head="Senators grill Nvidia's Huang on China chips",
         dek="Export controls under Senate questioning.",
         src="Washington Post", status="CONFIRMED"),
    dict(n=8, kind="tents", head="Gaza winter storm floods 67 tent camps",
         dek="4,902 families hit by flooding.",
         src="Anadolu", status="REPORTED"),
    dict(n=9, kind="flood", head="Nepal declares 3,915 flood missing dead",
         dek="Missing from floods now counted as dead.",
         src="CNN / AP", status="CONFIRMED"),
    dict(n=10, kind="space", head="Europa Clipper swings past Earth",
         dek="Flyby 20:14 UTC, ~3,200 km up.",
         src="NASA", status="OFFICIAL"),
    dict(n=11, kind="visa", head="EU ministers agree 8-step Russian visa curb",
         dek="Tighter entry rules in eight steps.",
         src="EU Council", status="OFFICIAL"),
    dict(n=12, kind="flee", head="1,725+ flee DR Congo rebels to Burundi",
         dek="New displacement across the border.",
         src="IRC", status="REPORTED"),
    dict(n=13, kind="quake", head="M5.3 quake shakes Mackay, Australia",
         dek="No tsunami threat issued.",
         src="Geoscience Australia", status="OFFICIAL"),
]

BRIEF = [
    ("Saudi Arabia", "Houthi debris hits Riyadh tower, 4 hurt", "Al-Monitor", "REPORTED"),
    ("West Bank", "Pope condemns church arson attack", "AP", "CONFIRMED"),
    ("Haiti", "Salvadoran troops deploy against gangs", "France 24", "REPORTED"),
    ("Sudan", "UN warns famine risk, 19m hungry", "UN", "OFFICIAL"),
    ("Japan", "Air patrols answer China claims", "SCMP", "REPORTED"),
    ("Wall Street", "Dow futures slide 208 points", "Investopedia", "REPORTED"),
    ("Brazil", "Security amendment enacted into law", "Prensa Latina", "OFFICIAL"),
    ("Climate", "El Niño strongest since 1950 ahead", "WMO", "FORECAST"),
    ("Japan", "Yen breaches 161 per dollar", "Treasury", "OFFICIAL"),
    ("Israel", "MPs back Eisenkot leadership bid", "Anadolu", "REPORTED"),
    ("Lebanon", "Hezbollah supporters clash in Beirut", "Guardian", "REPORTED"),
    ("Iran", "Hormuz mine claim stays unverified", "CBS", "REPORTED"),
    ("Malaysia", "Ex-PM Muhyiddin acquitted of sedition", "The Star", "CONFIRMED"),
    ("Ethiopia", "Parliament backs executive-presidency overhaul", "Wash. Post", "REPORTED"),
    ("Chess", "Sindarov leads Gukesh 4.5–2.5, game 8 drawn", "FIDE", "OFFICIAL"),
    ("Oil", "Brent crude falls 2.5% to $92.94", "Rigzone", "REPORTED"),
    ("Argentina", "BHP/Lundin approve $8.7B copper-gold project", "BHP", "OFFICIAL"),
]

# Simplified continent outlines in (lon, lat) — hand-drawn, recognisable.
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-135, 69), (-120, 71), (-105, 68), (-92, 69),
     (-82, 68), (-78, 62), (-85, 55), (-80, 50), (-70, 45), (-66, 44),
     (-70, 40), (-74, 38), (-76, 34), (-81, 31), (-81, 25), (-84, 29),
     (-89, 29), (-94, 29), (-97, 26), (-97, 21), (-94, 17), (-87, 15),
     (-83, 9), (-78, 7), (-83, 10), (-88, 14), (-92, 15), (-97, 16),
     (-102, 18), (-105, 21), (-110, 24), (-114, 29), (-117, 33),
     (-122, 37), (-124, 42), (-124, 47), (-130, 54), (-140, 60),
     (-155, 60), (-162, 60)],
    # Greenland
    [(-58, 64), (-44, 60), (-32, 68), (-22, 70), (-20, 76), (-32, 82),
     (-52, 80), (-58, 72)],
    # South America
    [(-78, 7), (-72, 11), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -14), (-40, -21), (-48, -26), (-52, -33),
     (-58, -39), (-62, -41), (-65, -45), (-67, -50), (-68, -54),
     (-71, -54), (-73, -46), (-73, -38), (-71, -30), (-70, -20),
     (-75, -15), (-79, -8), (-80, -4), (-77, 3)],
    # Africa
    [(-17, 15), (-16, 21), (-13, 28), (-9, 32), (-2, 35), (10, 37),
     (11, 34), (20, 32), (30, 31), (33, 27), (36, 22), (39, 20),
     (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -10),
     (38, -18), (35, -24), (32, -29), (27, -34), (20, -35), (17, -32),
     (15, -27), (13, -18), (13, -10), (9, -2), (9, 4), (4, 6),
     (-3, 5), (-8, 5), (-13, 8), (-17, 12)],
    # Europe
    [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (-5, 48), (0, 50), (5, 53),
     (8, 55), (8, 57), (12, 56), (18, 56), (21, 55), (24, 58), (28, 59),
     (30, 60), (28, 66), (32, 70), (45, 68), (55, 68), (50, 60),
     (48, 52), (40, 50), (34, 46), (28, 45), (24, 40), (22, 37),
     (19, 42), (14, 45), (10, 44), (7, 44), (3, 43), (3, 39),
     (-2, 37), (-6, 36)],
    # Asia (incl. Arabia, India, SE Asia)
    [(30, 70), (50, 69), (70, 72), (90, 75), (110, 74), (130, 72),
     (150, 70), (170, 67), (178, 65), (162, 60), (156, 51), (142, 50),
     (140, 40), (135, 35), (129, 33), (126, 38), (122, 38), (120, 32),
     (122, 28), (115, 23), (108, 18), (109, 12), (104, 8), (100, 6),
     (98, 10), (94, 17), (92, 21), (88, 22), (84, 19), (80, 13),
     (77, 8), (74, 14), (72, 20), (67, 24), (61, 25), (57, 26),
     (52, 26), (50, 29), (48, 30), (52, 24), (55, 24), (59, 22),
     (55, 17), (48, 14), (43, 12), (39, 20), (36, 28), (34, 31),
     (36, 36), (30, 36), (27, 37), (30, 41), (34, 42), (40, 43),
     (48, 44), (50, 52), (55, 60), (45, 66)],
    # Indonesia / Papua blobs
    [(95, 5), (104, -3), (110, -7), (114, -8), (106, -6), (98, 2)],
    [(109, 1), (113, 4), (119, 1), (117, -3), (110, -3)],
    [(131, -1), (141, -3), (147, -7), (142, -8), (133, -4)],
    # Japan
    [(130, 31), (134, 34), (138, 36), (141, 40), (142, 44), (140, 42),
     (137, 37), (132, 33)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 55), (1, 51)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (130, -32), (136, -35), (140, -38), (145, -38), (150, -37),
     (153, -30), (153, -26), (150, -22), (146, -19), (143, -15),
     (142, -11), (141, -17), (136, -15), (136, -12), (132, -11),
     (126, -14), (122, -17), (118, -20)],
    # New Zealand
    [(167, -46), (172, -41), (174, -37), (178, -38), (175, -40),
     (170, -44), (168, -47)],
]

PINS = {1: (31, 50), 2: (127, 40), 3: (-24, 2), 4: (-16, 19), 5: (79, 22),
        6: (-99, 40), 7: (-76, 39), 8: (34, 31), 9: (84, 28), 10: (-152, -12),
        11: (5, 50), 12: (24, -3), 13: (149, -21)}


def draw_map(d, x, y, w, h):
    rr(d, (x, y, x + w, y + h), 10, fill=(196, 222, 238), outline=LINE, width=int(1.4 * S))
    # graticule
    for i in range(1, 6):
        gx = x + w * i / 6
        line(d, [(gx, y + 6), (gx, y + h - 6)], (172, 204, 226), 1)
    for i in range(1, 4):
        gy = y + h * i / 4
        line(d, [(x + 6, gy), (x + w - 6, gy)], (172, 204, 226), 1)

    def proj(lon, lat):
        px = x + (lon + 170) / 350 * w
        py = y + (78 - lat) / 136 * h
        return px, py

    for shape in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in shape]
        poly(d, pts, fill=(238, 228, 196), outline=(168, 152, 112))
    for n, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        number_badge(d, px, py, n, fill=RED if n <= 3 else NAVY2, r=10)
    text(d, (x + 10, y + h - 20), "Pins 1–13 match the cards above · 10 = Europa Clipper flyby",
         font(SANS, 9.5), (52, 78, 104))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    rect(d, (0, 0, 1024, 76), fill=NAVY)
    rect(d, (0, 76, 1024, 80), fill=RED)
    text(d, (22, 10), "GLOBAL BRIEFING", font(SERIFB, 40), (255, 255, 255))
    text(d, (24, 54), "One day, thirty stories — every one sourced and status-checked",
         font(SANS, 12.5), (190, 206, 230))
    text(d, (1002, 14), "Thursday", font(SANSB, 17), (255, 255, 255), anchor="ra")
    text(d, (1002, 36), "3 December 2026", font(SANSB, 17), (255, 214, 120), anchor="ra")
    text(d, (1002, 58), "30 stories · 13 cards + 17 brief", font(SANS, 11),
         (190, 206, 230), anchor="ra")

    # Numbers strip
    stats = [("25", "dead counted in Ukraine"), ("224", "feared dead off Mauritania"),
             ("2.05°C", "November warming"), ("181k", "US jobless claims"),
             ("3,915", "Nepal missing declared dead")]
    sx = 22
    for value, label in stats:
        text(d, (sx, 88), value, font(SANSB, 19), RED)
        vw = text_w(d, value, font(SANSB, 19))
        text(d, (sx + vw + 7, 94), label, font(SANS, 11), INK)
        sx += vw + 14 + text_w(d, label, font(SANS, 11)) + 22

    # Lead cards
    lead_y, lead_h, gap = 120, 228, 12
    lead_w = (1024 - 44 - gap * 2) / 3
    for i, lead in enumerate(LEADS):
        x = 22 + i * (lead_w + gap)
        rr(d, (x, lead_y, x + lead_w, lead_y + lead_h), 10, fill=CARD,
           outline=LINE, width=int(1.4 * S))
        scene(d, lead["kind"], x + 1, lead_y + 1, lead_w - 2, 82)
        number_badge(d, x + 18, lead_y + 18, lead["n"], fill=RED, r=12)
        ty = block(d, x + 13, lead_y + 90, lead["head"], font(SANSB, 16.5),
                   lead_w - 26, 20, max_rows=2)
        ty = block(d, x + 13, ty + 3, lead["dek"], font(SANS, 11.3),
                   lead_w - 26, 14.5, fill=(52, 62, 76), max_rows=4)
        block(d, x + 13, lead_y + lead_h - 42, lead["why"], font(SANS, 10.3),
              lead_w - 26, 13, fill=TEAL, max_rows=2)
        text(d, (x + 13, lead_y + lead_h - 17), lead["src"], font(SANSB, 10), MUTED)
        chip(d, x + lead_w - 12, lead_y + lead_h - 19, lead["status"], align_right=True)

    # Ten smaller cards, 5 x 2
    grid_y, card_h = 360, 122
    card_w = (1024 - 44 - gap * 4) / 5
    for i, card in enumerate(CARDS):
        col, row = i % 5, i // 5
        x = 22 + col * (card_w + gap)
        y = grid_y + row * (card_h + gap)
        rr(d, (x, y, x + card_w, y + card_h), 9, fill=CARD,
           outline=LINE, width=int(1.3 * S))
        scene(d, card["kind"], x + 1, y + 1, card_w - 2, 40)
        number_badge(d, x + 15, y + 15, card["n"], fill=NAVY2, r=10.5)
        ty = block(d, x + 10, y + 46, card["head"], font(SANSB, 11.6),
                   card_w - 20, 14, max_rows=2)
        block(d, x + 10, ty + 2, card["dek"], font(SANS, 10.2),
              card_w - 20, 12.5, fill=(52, 62, 76), max_rows=2)
        text(d, (x + 10, y + card_h - 15), card["src"], font(SANSB, 8.6), MUTED)
        chip(d, x + card_w - 9, y + card_h - 17, card["status"], align_right=True)

    # Map (left) + also-today brief (right)
    bot_y = grid_y + 2 * card_h + gap + 14
    text(d, (22, bot_y), "WHERE IT HAPPENED", font(SANSB, 13), NAVY)
    draw_map(d, 22, bot_y + 20, 492, 268)

    bx = 530
    text(d, (bx, bot_y), "ALSO TODAY — 17 MORE, ONE LINE EACH", font(SANSB, 13), NAVY)
    rr(d, (bx, bot_y + 20, 1002, bot_y + 288), 10, fill=CARD,
       outline=LINE, width=int(1.4 * S))
    ly = bot_y + 30
    for place, item, src, status in BRIEF:
        text(d, (bx + 12, ly), "•", font(SANSB, 11), RED)
        label = f"{place}: "
        text(d, (bx + 24, ly), label, font(SANSB, 10.6), INK)
        lw = text_w(d, label, font(SANSB, 10.6))
        text(d, (bx + 24 + lw, ly), item, font(SANS, 10.6), (40, 50, 64))
        iw = text_w(d, item, font(SANS, 10.6))
        src_txt = f"({src})"
        text(d, (bx + 24 + lw + iw + 6, ly), src_txt, font(SANS, 9.4), MUTED)
        sw = text_w(d, src_txt, font(SANS, 9.4))
        chip(d, bx + 24 + lw + iw + 12 + sw, ly + 1, status, height=12)
        ly += 15.2

    # Excluded line + footer
    foot_y = bot_y + 300
    block(d, 22, foot_y,
          "Not 3 December, so not counted above: Buffett's death was 1 Dec "
          "(Thursday saw tributes only) · Estonia border closure 1 Dec · "
          "UAE quit the Sudan Quad 2 Dec · India's lower-house vote was earlier.",
          font(SANS, 10.4), 980, 13.5, fill=(110, 84, 40), max_rows=2)
    rect(d, (0, 986, 1024, 1024), fill=NAVY)
    fx = 22
    text(d, (fx, 997), "Status chips:", font(SANSB, 11), (255, 255, 255))
    fx += 86
    meanings = [("CONFIRMED", "verified by sources"), ("OFFICIAL", "from the authority"),
                ("REPORTED", "single-source / attributed"),
                ("FORECAST", "projection, not yet fact")]
    for label, meaning in meanings:
        w = chip(d, fx, 996, label)
        text(d, (fx + w + 6, 998), meaning, font(SANS, 10.5), (205, 218, 238))
        fx += w + 12 + text_w(d, meaning, font(SANS, 10.5)) + 18
    text(d, (1002, 998), "3 Dec 2026", font(SANSB, 10.5), (255, 214, 120), anchor="ra")

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save(OUT, "PNG", optimize=True)
    print(f"saved {OUT} {img.size}")


if __name__ == "__main__":
    main()
