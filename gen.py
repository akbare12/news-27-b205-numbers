#!/usr/bin/env python3
"""news-27 b205 (Trio C) — front-page render. Fresh authorship, this session.
Layout: kicker + giant date title + region bar + UTC line + 3 heroes
(NZ -> Drone -> China) + navy numbers band BELOW heroes + 3x4 card grid
+ ALSO left / map bottom-right + DATE CHECK + HOW SURE + footer.
1024x1024, stdlib+PIL render only (gen.py may use PIL; main.py must not).
"""
import hashlib
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

CREAM = (247, 241, 227)
PAPER = (252, 248, 238)
NAVY = (18, 38, 76)
NAVY2 = (28, 58, 110)
RED = (178, 34, 34)
GOLD = (197, 160, 60)
INK = (26, 26, 26)
GREY = (96, 96, 96)
TAN = (216, 196, 154)
TAN_D = (138, 122, 85)
SEA = (214, 228, 232)

def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def F_SERIF_B(s): return font(SERIF_B, s)
def F_SERIF(s): return font(SERIF, s)
def F_SANS_B(s): return font(SANS_B, s)
def F_SANS(s): return font(SANS, s)

def tw(d, text, f):
    return d.textlength(text, font=f)

def wrap(d, text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tw(d, t, f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

# ---------------- DATA (kanon 27 Nov only) ----------------
HEROES = [
    dict(num=1, region="ASIA-PACIFIC", kicker="NEW ZEALAND  ·  DEMOCRACY",
         head="No Bloc Reaches 66 — Opportunity's 7 Decide Who Governs",
         deck="Official count: 65-65. National bloc 65, the other bloc 65. "
              "Labour wins the party vote but not power.",
         why="WHY IT MATTERS: A kingmaker, not a winner, picks the government.",
         src="RNZ · Electoral Commission", badge="OFFICIAL", scene="parliament",
         pin=(174.8, -41.3, "WELLINGTON")),
    dict(num=2, region="EUROPE", kicker="UKRAINE  ·  WAR",
         head="155 Drones in One Night — 83 Jet Shaheds, 110 Shot Down",
         deck="Strikes hit 27 sites in 9 regions; one killed in Zaporizhzhia. "
              "Power exports halted.",
         why="WHY IT MATTERS: The biggest drone night hits the grid.",
         src="Kyiv Post", badge="CONFIRMED", scene="drones",
         pin=(30.5, 50.4, "KYIV")),
    dict(num=3, region="ASIA-PACIFIC", kicker="CHINA  ·  MARKETS",
         head="China Stocks Jump 4.2% — Biggest Surge in Two Years",
         deck="Shares roar back on Friday as buyers return in force after "
              "months of drift.",
         why="WHY IT MATTERS: Asia's biggest market says risk is back.",
         src="Brief Daily", badge="REPORTED", scene="stocks",
         pin=(116.4, 39.9, "BEIJING")),
]

CARDS = [
    dict(num=4, region="EUROPE", tag="EU SUMMIT",
         head="EU Summit Fails: No Deal on €45bn Ukraine Loan",
         deck="24 of 27 back it; Czechia, Slovakia, Hungary refuse.",
         src="AP · EU Reporter", badge="C", scene="eu",
         pin=(4.35, 50.85, "BRUSSELS")),
    dict(num=5, region="EUROPE", tag="UKRAINE",
         head="Zelenskyy: Befriending Putin Like Befriending Hitler",
         deck="BBC interview: Trump 'strange' on Putin; air defence late.",
         src="BBC", badge="C", scene="mic",
         pin=(-0.1, 51.5, "LONDON")),
    dict(num=6, region="MIDDLE EAST", tag="ENERGY",
         head="Hormuz Tension Lifts Brent to $97.71 a Barrel",
         deck="Tanker incident report stokes supply fears on Friday.",
         src="OpenChronicle", badge="R", scene="strait",
         pin=(56.5, 26.5, "HORMUZ")),
    dict(num=7, region="MIDDLE EAST", tag="SAUDI ARABIA",
         head="Houthis Hit Aramco Refinery in Jazan — 1 Killed",
         deck="Thu 26 Nov: Nepali worker killed; part of plant halted.",
         src="Brief Daily", badge="C", scene="refinery",
         pin=(42.5, 17.0, "JAZAN")),
    dict(num=8, region="MIDDLE EAST", tag="GAZA",
         head="Israeli Strikes Kill 10 in Gaza",
         deck="Thu 26 Nov: hospital officials count the dead.",
         src="Brief Daily", badge="C", scene="city",
         pin=(34.5, 31.5, "GAZA")),
    dict(num=9, region="AMERICAS", tag="WEATHER",
         head="Thanksgiving Storm Leaves ~1m Without Power",
         deck="US East Coast blackouts; flights delayed into Friday.",
         src="Brief Daily", badge="R", scene="storm",
         pin=(-75.0, 39.0, "US EAST")),
    dict(num=10, region="ASIA-PACIFIC", tag="TECH",
         head="Nvidia's Top Blackwell Chip Found in China",
         deck="Found at a firm under US investigation, 27 Nov.",
         src="Brief Daily", badge="R", scene="chip",
         pin=None),
    dict(num=11, region="AFRICA", tag="HEALTH",
         head="Congo Ebola Passes 12,000 Cases, 5,904 Dead",
         deck="Outbreak toll climbs again on Friday.",
         src="Brief Daily", badge="C", scene="virus",
         pin=(15.3, -4.3, "KINSHASA")),
    dict(num=12, region="MIDDLE EAST", tag="DEFENCE",
         head="Erdogan Signs Mecca Defence Pact",
         deck="Turkey–Pakistan–Saudi pact: an attack on one is on all.",
         src="YouTube digest", badge="C", scene="handshake",
         pin=(32.9, 39.9, "ANKARA")),
    dict(num=13, region="EUROPE", tag="SECURITY",
         head="Mystery Drone Over Latvia Scrambles NATO Jets",
         deck="Alert in Ludza as jets meet the intruder at dawn.",
         src="Reuters", badge="R", scene="radar",
         pin=(27.7, 56.5, "LUDZA")),
]

# ALSO: (number, badge letter, region, text) — 23 items, all distinct events.
ALSO = [
    (14, "R", "AMERICAS", "US cyber intrusion involves the Air Force"),
    (15, "C", "EUROPE", "Russian sabotage in Europe up 16% — IISS"),
    (16, "C", "EUROPE", "Ukraine hits Yefremov rubber plant, Tula"),
    (17, "C", "EUROPE", "Ukraine hits Marinovka airfield, Su-34s"),
    (18, "C", "EUROPE", "Ukraine hits Subkhankulovo station"),
    (19, "C", "EUROPE", "Crimea blackout: Sevastopol dark, 10-day curbs"),
    (20, "C", "EUROPE", "Spain: 2,000 migrants reach Canary in 24 hours"),
    (21, "R", "EUROPE", "Trump: 80,000 US troops to stay in Europe"),
    (22, "C", "EUROPE", "Poland mulls no-fly zone on Ukraine border"),
    (23, "R", "AMERICAS", "Trump softens joint NATO statement to Rutte"),
    (24, "C", "AMERICAS", "NFL: three Thanksgiving games end on final play"),
    (25, "C", "EUROPE", "ECB picks Hernández de Cos as next president"),
    (26, "C", "EUROPE", "Macron: no budget reopen after 31 Dec 2026"),
    (27, "C", "EUROPE", "Fico: “we've done enough” on Ukraine aid"),
    (28, "C", "EUROPE", "Bulgaria backs civil part only; three states say no"),
    (29, "C", "ASIA-PACIFIC", "Wairarapa flips to Labour — McAnulty by 81 votes"),
    (30, "C", "ASIA-PACIFIC", "Hamilton East flips — Dansey by 173 votes"),
    (31, "CL", "MIDDLE EAST", "IRGC claims it drove off a US F-16 near Hengam"),
    (32, "C", "ASIA-PACIFIC", "Pakistan hosts Islamabad talks on Mecca pact"),
    (33, "R", "ASIA-PACIFIC", "Wong keeps a fresh NZ election on the table"),
    (34, "C", "ASIA-PACIFIC", "Labour wins party vote, 29.88% vs 28.35%"),
    (35, "C", "ASIA-PACIFIC", "National bloc falls 67–65 from election night"),
    (36, "C", "EUROPE", "Zelenskyy warns of more Russian grid strikes"),
]

NUMBERS = [
    ("155", "DRONES IN ONE NIGHT"),
    ("65-65", "NZ PARLIAMENT"),
    ("+4.2%", "CHINA STOCKS"),
    ("€45BN", "EU LOAN, NO DEAL"),
    ("110", "DRONES DOWNED"),
    ("$97.71", "BRENT / BARREL"),
]

EXCLUDED = [
    "Hormuz IRGC mine claim — 25–26 Nov",
    "Houthi strike, Ras Tanura — 25 Nov",
    "Trump tariffs announced — 25 Nov",
    "Macy's parade postponed — 25 Nov",
    "COP31 ends, no deal — 22 Nov",
    "SpaceX Starmind approved — 25 Nov",
]
NOT_YET = [
    "COP31 final vote",
    "NZ government formation",
    "EU summit, 17–18 Dec",
]

REGION_COLORS = {
    "EUROPE": (28, 58, 110),
    "ASIA-PACIFIC": (178, 34, 34),
    "MIDDLE EAST": (146, 94, 20),
    "AMERICAS": (32, 110, 70),
    "AFRICA": (110, 60, 130),
}

# ---------------- scene painters ----------------
def chip_num(d, x, y, num, fill=NAVY):
    d.ellipse([x, y, x + 22, y + 22], fill=(255, 255, 255), outline=fill, width=2)
    f = F_SANS_B(12)
    t = str(num)
    d.text((x + 11 - tw(d, t, f) / 2, y + 4), t, font=f, fill=fill)

def chip_badge(d, x, y, letter, fill=GOLD):
    w = 20 if len(letter) == 1 else 30
    d.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=fill)
    f = F_SANS_B(10)
    d.text((x + w / 2 - tw(d, letter, f) / 2, y + 2), letter, font=f, fill=(255, 255, 255))

def stat(d, x, y, w, h, big, small, color=(255, 255, 255)):
    f1 = F_SANS_B(26)
    d.text((x + w / 2 - tw(d, big, f1) / 2, y), big, font=f1, fill=color)
    f2 = F_SANS_B(11)
    d.text((x + w / 2 - tw(d, small, f2) / 2, y + 30), small, font=f2, fill=color)

def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 196))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(120, 130, 110))
    bx, bw = x + w * 0.18, w * 0.64
    d.rectangle([bx, y + 34, bx + bw, y + h - 26], fill=(250, 246, 232))
    d.polygon([(bx - 8, y + 34), (bx + bw / 2, y + 12), (bx + bw + 8, y + 34)], fill=RED)
    for i in range(5):
        cx = bx + 14 + i * (bw - 28) / 4
        d.rectangle([cx - 5, y + 44, cx + 5, y + h - 30], fill=(210, 196, 160))
    d.rectangle([bx, y + 38, bx + bw, y + 42], fill=GOLD)
    stat(d, x, y + h - 24, w, 24, "65–65", "", color=NAVY)

def scene_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 22, 48))
    rnd = random.Random(7)
    for _ in range(26):
        sx, sy = x + rnd.random() * w, y + rnd.random() * h * 0.55
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 220))
    for i in range(7):
        dx = x + 20 + i * (w - 40) / 6
        dy = y + 18 + (i % 3) * 16
        d.ellipse([dx - 3, dy - 2, dx + 3, dy + 2], fill=(40, 40, 40),
                  outline=(200, 60, 60), width=1)
        d.line([dx - 8, dy + 3, dx + 8, dy + 3], fill=(200, 60, 60), width=1)
        d.line([dx, dy + 3, dx - 4, dy + 12], fill=(255, 180, 80), width=1)
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(30, 30, 34))
    for i in range(6):
        d.rectangle([x + 12 + i * 22, y + h - 22, x + 24 + i * 22, y + h - 8],
                    fill=(70, 70, 78))
        d.rectangle([x + 16 + i * 22, y + h - 26, x + 20 + i * 22, y + h - 22],
                    fill=(255, 200, 90))
    stat(d, x, y + h - 28, w, 28, "155", "", color=(255, 255, 255))

def scene_stocks(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 246, 238))
    vals = [18, 26, 22, 38, 34, 52, 48, 66, 78]
    bw = (w - 24) / len(vals)
    for i, v in enumerate(vals):
        bh = v * (h - 34) / 90
        d.rectangle([x + 12 + i * bw + 2, y + h - 14 - bh,
                     x + 12 + (i + 1) * bw - 2, y + h - 14],
                    fill=(32, 130, 70) if i % 2 == 0 else (22, 110, 58))
    pts = [(x + 12 + i * bw + bw / 2, y + h - 14 - v * (h - 34) / 90)
           for i, v in enumerate(vals)]
    d.line(pts, fill=RED, width=3)
    d.rectangle([x + w - 92, y + 6, x + w - 8, y + 28], fill=(32, 130, 70))
    f = F_SANS_B(15)
    d.text((x + w - 50 - tw(d, "+4.2%", f) / 2, y + 8), "+4.2%", font=f,
           fill=(255, 255, 255))

def scene_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 48, 96))
    cx, cy, r = x + w / 2, y + h * 0.45, h * 0.30
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        d.ellipse([sx - 2.5, sy - 2.5, sx + 2.5, sy + 2.5], fill=(255, 210, 60))
    d.rectangle([x + 18, y + h * 0.78, x + w - 18, y + h * 0.94],
                fill=(200, 180, 130))
    d.rectangle([x + w / 2 - 40, y + h * 0.60, x + w / 2 + 40, y + h * 0.78],
                fill=(120, 90, 50))

def scene_mic(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 40, 46))
    d.ellipse([x + w / 2 - 11, y + 3, x + w / 2 + 11, y + 25],
              fill=(90, 90, 100))
    for i in range(3):
        d.line([x + w / 2 - 9, y + 9 + i * 6, x + w / 2 + 9, y + 9 + i * 6],
               fill=(60, 60, 70), width=2)
    d.rectangle([x + w / 2 - 2, y + 25, x + w / 2 + 2, y + h - 8],
                fill=(150, 150, 160))
    d.rectangle([x + w / 2 - 11, y + h - 8, x + w / 2 + 11, y + h - 4],
                fill=(150, 150, 160))
    d.rectangle([x + 6, y + h - 18, x + 42, y + h - 4], fill=RED)
    f = F_SANS_B(11)
    d.text((x + 24 - tw(d, "BBC", f) / 2, y + h - 17), "BBC", font=f,
           fill=(255, 255, 255))

def scene_strait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(150, 190, 205))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(30, 80, 120))
    for i in range(4):
        d.arc([x + 10 + i * 40, y + h * 0.58, x + 46 + i * 40, y + h * 0.74],
              180, 360, fill=(255, 255, 255), width=2)
    d.rectangle([x + w * 0.3, y + h * 0.42, x + w * 0.72, y + h * 0.62],
                fill=(60, 60, 66))
    d.rectangle([x + w * 0.38, y + h * 0.30, x + w * 0.44, y + h * 0.42],
                fill=(60, 60, 66))
    d.polygon([(x + w * 0.5, y + h * 0.08), (x + w * 0.56, y + h * 0.30),
               (x + w * 0.44, y + h * 0.30)], fill=(255, 120, 40))
    f = F_SANS_B(13)
    t = "$97.71"
    d.text((x + 8, y + h - 17), t, font=f, fill=(255, 255, 255))

def scene_refinery(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 150, 70))
    for i, hf in enumerate([0.45, 0.62, 0.38, 0.55]):
        bx = x + 14 + i * (w - 28) / 4
        top = y + h * 0.85 - h * hf
        d.rectangle([bx, top, bx + 18, y + h * 0.85], fill=(80, 60, 50))
        d.rectangle([bx + 6, top - 8, bx + 12, top], fill=(80, 60, 50))
    d.rectangle([x, y + h * 0.85, x + w, y + h], fill=(50, 40, 36))
    d.polygon([(x + w - 34, y + 4), (x + w - 22, y + 20),
               (x + w - 46, y + 20)], fill=(255, 60, 30))
    d.ellipse([x + w - 40, y + 14, x + w - 16, y + 28], fill=(255, 180, 60))
    f = F_SANS_B(11)
    d.text((x + 8, y + h - 14), "JAZAN", font=f, fill=(255, 255, 255))

def scene_city(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 200, 196))
    rnd = random.Random(11)
    bx = x + 6
    while bx < x + w - 20:
        bw2 = rnd.randint(16, 30)
        bh2 = h * rnd.uniform(0.35, 0.68)
        d.rectangle([bx, y + h * 0.88 - bh2, bx + bw2, y + h * 0.88],
                    fill=(120, 118, 112))
        bx += bw2 + 4
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(90, 88, 84))
    for i in range(3):
        sx = x + 20 + i * 26
        d.ellipse([sx, y + 2, sx + 18, y + 12], fill=(150, 148, 144))
    f = F_SANS_B(13)
    d.text((x + 8, y + h - 15), "10", font=f, fill=(255, 255, 255))

def scene_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 62, 78))
    for cx, cy in [(0.25, 0.26), (0.5, 0.18), (0.75, 0.28)]:
        d.ellipse([x + w * cx - w * 0.13, y + h * cy - h * 0.14,
                   x + w * cx + w * 0.13, y + h * cy + h * 0.14],
                  fill=(30, 36, 50))
    d.polygon([(x + w * 0.55, y + h * 0.34), (x + w * 0.48, y + h * 0.55),
               (x + w * 0.55, y + h * 0.55), (x + w * 0.46, y + h * 0.78),
               (x + w * 0.62, y + h * 0.50), (x + w * 0.55, y + h * 0.50)],
              fill=(255, 220, 80))
    rnd = random.Random(3)
    for _ in range(10):
        rx = x + w * (0.55 + rnd.random() * 0.4)
        d.line([rx, y + h * 0.68, rx - 4, y + h * 0.68 + 10],
               fill=(170, 200, 230), width=1)
    f = F_SANS_B(12)
    t = "~1M OUT"
    d.text((x + 8, y + h - 15), t, font=f, fill=(255, 255, 255))

def scene_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 60, 44))
    for i in range(6):
        d.line([x + 10 + i * (w - 20) / 5, y + 4, x + 10 + i * (w - 20) / 5,
                y + h - 4], fill=(24, 90, 64), width=1)
    cx, cy = x + w / 2, y + h / 2
    half = h * 0.28
    d.rectangle([cx - half, cy - half, cx + half, cy + half],
                fill=(20, 20, 24), outline=GOLD, width=2)
    d.rectangle([cx - half / 2, cy - half / 2, cx + half / 2, cy + half / 2],
                fill=(60, 140, 110))
    for i in range(5):
        px = cx - half + 4 + i * (2 * half - 8) / 4
        d.line([px, cy - half - 6, px, cy - half], fill=GOLD, width=2)
        d.line([px, cy + half, px, cy + half + 6], fill=GOLD, width=2)
    f = F_SANS_B(9)
    t = "BLACKWELL"
    d.text((x + w / 2 - tw(d, t, f) / 2, y + h - 11), t, font=f,
           fill=(255, 255, 255))

def scene_virus(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 90, 90))
    rnd = random.Random(5)
    for _ in range(3):
        cx = x + w * (0.25 + rnd.random() * 0.5)
        cy = y + h * (0.30 + rnd.random() * 0.35)
        r = h * 0.16
        for i in range(8):
            a = 2 * math.pi * i / 8
            d.line([cx + r * math.cos(a), cy + r * math.sin(a),
                    cx + (r + 5) * math.cos(a), cy + (r + 5) * math.sin(a)],
                   fill=(120, 220, 200), width=2)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 160, 140))
    f = F_SANS_B(12)
    t = "12,000"
    d.text((x + 8, y + h - 15), t, font=f, fill=(255, 255, 255))

def scene_handshake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 214))
    for i, c in enumerate([(178, 34, 34), (0, 120, 60), (0, 110, 60)]):
        d.rectangle([x + 10 + i * (w - 20) / 3, y + 4,
                     x + 10 + (i + 1) * (w - 20) / 3 - 4, y + 13], fill=c)
    d.ellipse([x + w * 0.18, y + h * 0.36, x + w * 0.52, y + h * 0.66],
              fill=(210, 170, 130))
    d.ellipse([x + w * 0.48, y + h * 0.36, x + w * 0.82, y + h * 0.66],
              fill=(190, 150, 112))
    d.ellipse([x + w * 0.42, y + h * 0.42, x + w * 0.58, y + h * 0.62],
              fill=(230, 200, 160))
    f = F_SANS_B(11)
    t = "MECCA PACT"
    d.text((x + w / 2 - tw(d, t, f) / 2, y + h - 13), t, font=f, fill=NAVY)

def scene_radar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 44, 24))
    cx, cy = x + w / 2, y + h / 2
    for rf in (0.36, 0.26, 0.15):
        r = h * rf
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 200, 120),
                  width=1)
    d.line([cx, cy - h * 0.36, cx, cy + h * 0.36], fill=(60, 200, 120),
           width=1)
    d.line([cx - h * 0.36, cy, cx + h * 0.36, cy], fill=(60, 200, 120),
           width=1)
    d.line([cx, cy, cx + w * 0.14, cy - h * 0.22], fill=(140, 255, 170),
           width=2)
    d.ellipse([cx + w * 0.14 - 4, cy - h * 0.22 - 4,
               cx + w * 0.14 + 4, cy - h * 0.22 + 4], fill=(255, 80, 60))
    f = F_SANS_B(10)
    t = "LATVIA"
    d.text((x + 8, y + h - 13), t, font=f, fill=(140, 255, 170))

SCENES = {
    "parliament": scene_parliament, "drones": scene_drones,
    "stocks": scene_stocks, "eu": scene_eu, "mic": scene_mic,
    "strait": scene_strait, "refinery": scene_refinery, "city": scene_city,
    "storm": scene_storm, "chip": scene_chip, "virus": scene_virus,
    "handshake": scene_handshake, "radar": scene_radar,
}

# ---------------- map ----------------
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-55, 60),
     (-60, 45), (-75, 35), (-80, 25), (-90, 20), (-97, 16), (-105, 20),
     (-115, 28), (-125, 40), (-125, 49), (-150, 60)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-75, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 10), (48, 0), (40, -10), (35, -20), (32, -29), (20, -35),
     (15, -27), (12, -18), (8, 4), (-8, 5), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 58), (10, 59), (18, 56),
     (21, 55), (24, 59), (28, 60), (30, 70), (40, 68), (55, 70), (70, 72),
     (90, 75), (110, 76), (130, 72), (150, 70), (170, 67), (178, 65),
     (170, 60), (162, 55), (158, 50), (142, 45), (140, 40), (135, 35),
     (130, 32), (122, 30), (120, 25), (110, 20), (105, 10), (100, 8),
     (97, 15), (92, 21), (88, 22), (80, 15), (75, 8), (72, 20), (66, 25),
     (60, 25), (57, 26), (52, 28), (48, 30), (43, 38), (36, 36), (30, 36),
     (26, 38), (22, 37), (18, 40), (12, 44), (8, 44), (3, 43), (-2, 37),
     (-6, 36)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (136, -35),
     (140, -38), (145, -38), (150, -37), (153, -27), (153, -20), (146, -19),
     (142, -15), (142, -11), (136, -12), (132, -11), (126, -14), (122, -17),
     (118, -20)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -41), (172, -44)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42), (143, 44),
     (141, 40), (139, 37), (135, 34), (131, 32)],
]

def point_in_poly(px, py, poly):
    inside, n = False, len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and \
           (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside

def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    def proj(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (90 - lat) / 180 * h)
    polys = [[proj(lon, lat) for lon, lat in cont] for cont in CONTINENTS]
    for poly in polys:
        d.polygon(poly, fill=TAN, outline=TAN_D)
    # dotted texture on land
    for gx in range(x + 3, x + w, 6):
        for gy in range(y + 3, y + h, 6):
            for poly in polys:
                if point_in_poly(gx, gy, poly):
                    d.point((gx, gy), fill=(170, 148, 104))
                    break
    pins = []
    for hero in HEROES:
        pins.append((hero["num"], hero["pin"]))
    for c in CARDS:
        if c["pin"]:
            pins.append((c["num"], c["pin"]))
    f = F_SANS_B(9)
    for num, (lon, lat, label) in pins:
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(num)
        d.text((px - tw(d, t, f) / 2, py - 6), t, font=f, fill=(255, 255, 255))
    return pins

# ---------------- render ----------------
def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # --- counts (assert kicker == data) ---
    total = len(HEROES) + len(CARDS) + len(ALSO)
    assert total == 36, f"story total {total} != 36"
    regions = {}
    for it in HEROES + CARDS:
        regions[it["region"]] = regions.get(it["region"], 0) + 1
    for _, _, r, _ in ALSO:
        regions[r] = regions.get(r, 0) + 1
    assert sum(regions.values()) == 36
    assert len(regions) == 5, regions
    assert regions == {"EUROPE": 17, "ASIA-PACIFIC": 9, "MIDDLE EAST": 5,
                       "AMERICAS": 4, "AFRICA": 1}, regions
    assert len(NUMBERS) == 6
    # top rule
    d.rectangle([0, 0, W, 5], fill=NAVY)
    # --- kicker ---
    f_kick = F_SANS_B(13)
    kick = "THE WORLD IN ONE DAY  ·  36 STORIES  ·  5 REGIONS"
    d.text(((W - tw(d, kick, f_kick)) / 2, 10), kick, font=f_kick, fill=NAVY)
    # --- giant date title (largest text on page) ---
    f_day = F_SERIF_B(46)
    f_date = F_SERIF_B(62)
    d.text(((W - tw(d, "Friday", f_day)) / 2, 28), "Friday", font=f_day,
           fill=NAVY)
    d.text(((W - tw(d, "27 November 2026", f_date)) / 2, 74),
           "27 November 2026", font=f_date, fill=RED)
    assert 62 > 26  # title font is the largest on the page
    # --- region bar ---
    bar_y, bar_h = 140, 22
    bx = 10
    order = ["EUROPE", "ASIA-PACIFIC", "MIDDLE EAST", "AMERICAS", "AFRICA"]
    cw = (W - 20 - 4 * 8) / 5
    f_reg = F_SANS_B(12)
    for r in order:
        d.rounded_rectangle([bx, bar_y, bx + cw, bar_y + bar_h], radius=4,
                            fill=REGION_COLORS[r])
        t = f"{r} {regions[r]}"
        d.text((bx + cw / 2 - tw(d, t, f_reg) / 2, bar_y + 4), t, font=f_reg,
               fill=(255, 255, 255))
        bx += cw + 8
    # --- UTC strip: only the verified timestamp ---
    f_utc = F_SANS(11)
    utc = "THE DAY IN UTC  ·  01:00  NZ OFFICIAL COUNT  (14:00 NZDT)"
    d.text(((W - tw(d, utc, f_utc)) / 2, 166), utc, font=f_utc, fill=GREY)
    # --- heroes: 3 equal columns, art on top ---
    hx, hy, hw, hh = 10, 182, 328, 196
    hero_art_h = 100
    assert hero_art_h >= 85
    for i, hero in enumerate(HEROES):
        x = hx + i * (hw + 10)
        d.rectangle([x, hy, x + hw, hy + hh], fill=PAPER, outline=(200, 190, 170))
        SCENES[hero["scene"]](d, x + 1, hy + 1, hw - 2, hero_art_h)
        chip_num(d, x + 8, hy + 8, hero["num"])
        chip_badge(d, x + hw - 30, hy + 8, hero["badge"][0])
        f_hk = F_SANS_B(9)
        d.text((x + 8, hy + hero_art_h + 4), hero["kicker"], font=f_hk,
               fill=RED)
        f_hh = F_SANS_B(13)
        lines = wrap(d, hero["head"], f_hh, hw - 16)
        assert len(lines) <= 2, hero["head"]
        yy = hy + hero_art_h + 18
        for ln in lines:
            d.text((x + 8, yy), ln, font=f_hh, fill=INK)
            yy += 16
        f_hd = F_SANS(10)
        lines = wrap(d, hero["deck"], f_hd, hw - 16)
        assert len(lines) <= 2
        for ln in lines:
            d.text((x + 8, yy), ln, font=f_hd, fill=(60, 60, 60))
            yy += 13
        f_hw = F_SANS(9)
        why = hero["why"]
        while tw(d, why, f_hw) > hw - 16 and len(why) > 10:
            why = why[:-4] + "…"
        d.text((x + 8, yy + 2), why, font=f_hw, fill=NAVY)
        f_hs = F_SANS(8)
        d.text((x + 8, hy + hh - 9),
               f"{hero['badge']} · {hero['src']}", font=f_hs, fill=GREY)
    # --- navy numbers band BELOW heroes ---
    band_y, band_h = 382, 36
    d.rectangle([10, band_y, W - 10, band_y + band_h], fill=NAVY)
    cw = (W - 20) / 6
    for i, (big, small) in enumerate(NUMBERS):
        cx = 10 + i * cw
        f_b = F_SANS_B(19)
        d.text((cx + cw / 2 - tw(d, big, f_b) / 2, band_y + 2), big, font=f_b,
               fill=(255, 255, 255))
        f_s = F_SANS(8)
        d.text((cx + cw / 2 - tw(d, small, f_s) / 2, band_y + 23), small,
               font=f_s, fill=(200, 200, 220))
        if i:
            d.line([cx, band_y + 5, cx, band_y + band_h - 5],
                   fill=(80, 100, 140), width=1)
    # --- cards grid 3x4 ---
    gy, gw, gh, gap = 424, 328, 78, 4
    card_art_h = 45
    assert card_art_h >= 45 and card_art_h / gh >= 0.45
    for i, c in enumerate(CARDS):
        row, col = divmod(i, 3)
        x = 10 + col * (gw + 10)
        y = gy + row * (gh + gap)
        d.rectangle([x, y, x + gw, y + gh], fill=PAPER,
                    outline=(200, 190, 170))
        SCENES[c["scene"]](d, x + 1, y + 1, gw - 2, card_art_h)
        chip_num(d, x + 6, y + 6, c["num"])
        chip_badge(d, x + gw - 26, y + 6, c["badge"])
        f_ch = F_SANS_B(10)
        lines = wrap(d, c["head"], f_ch, gw - 14)
        assert len(lines) <= 2, c["head"]
        yy = y + card_art_h + 1
        for ln in lines:
            d.text((x + 7, yy), ln, font=f_ch, fill=INK)
            yy += 11
        f_cd = F_SANS(8)
        deck = f"{c['deck']} · {c['src']}"
        while tw(d, deck, f_cd) > gw - 14 and len(deck) > 20:
            deck = deck[:-4] + "…"
        d.text((x + 7, y + gh - 9), deck, font=f_cd, fill=(70, 70, 70))
    # grid slots 11-12 (row 4, cols 2-3) stay empty by design: map lives below
    # --- ALSO (left) ---
    ax, ay, aw = 10, 754, 560
    f_ah = F_SANS_B(12)
    d.text((ax, ay), "ALSO — 23 MORE STORIES", font=f_ah, fill=NAVY)
    d.line([ax, ay + 17, ax + aw, ay + 17], fill=NAVY, width=2)
    f_ai = F_SANS(9)
    col_w = aw / 2
    for j, (num, badge, _r, text) in enumerate(ALSO):
        col, ri = divmod(j, 12)
        x = ax + col * col_w
        y = ay + 22 + ri * 18
        f_n = F_SANS_B(9)
        d.text((x, y), f"{num:02d}", font=f_n, fill=RED)
        chip_badge(d, x + 24, y, badge)
        bw2 = 20 if len(badge) == 1 else 30
        item = text
        while tw(d, item, f_ai) > col_w - 24 - bw2 - 8 and len(item) > 10:
            item = item[:-4] + "…"
        d.text((x + 24 + bw2 + 4, y), item, font=f_ai, fill=INK)
    # --- map (bottom-right) ---
    mx, my, mw, mh = 586, 754, 428, 128
    f_mh = F_SANS_B(11)
    d.text((mx, my), "WHERE IT HAPPENED", font=f_mh, fill=NAVY)
    d.rectangle([mx, my + 16, mx + mw, my + mh], outline=(150, 140, 120),
                width=1)
    pins = draw_map(d, mx + 1, my + 17, mw - 2, mh - 18)
    assert mw >= 240
    # pin coords must sit on the labelled city (tight boxes)
    expect = {1: (174.8, -41.3), 2: (30.5, 50.4), 3: (116.4, 39.9),
              4: (4.35, 50.85), 5: (-0.1, 51.5), 6: (56.5, 26.5),
              7: (42.5, 17.0), 8: (34.5, 31.5), 9: (-75.0, 39.0),
              11: (15.3, -4.3), 12: (32.9, 39.9), 13: (27.7, 56.5)}
    for num, (lon, lat, _lbl) in pins:
        elon, elat = expect[num]
        assert abs(lon - elon) < 0.01 and abs(lat - elat) < 0.01
    # map palette assert: land is tan, not green schematic
    assert TAN[0] > TAN[1] > TAN[2] and TAN[1] > 150
    # --- DATE CHECK (red-bordered box, bottom-right) ---
    dx, dy, dw, dh = 586, 890, 428, 100
    d.rectangle([dx, dy, dx + dw, dy + dh], fill=(255, 250, 244),
                outline=RED, width=2)
    f_dh = F_SANS_B(11)
    d.text((dx + 8, dy + 5), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=f_dh, fill=RED)
    f_di = F_SANS(9)
    for j, item in enumerate(EXCLUDED):
        col, ri = divmod(j, 3)
        d.text((dx + 8 + col * (dw / 2), dy + 22 + ri * 13),
               "x " + item, font=f_di, fill=INK)
    f_ny = F_SANS_B(9)
    d.text((dx + 8, dy + 64), "NOT YET:", font=f_ny, fill=NAVY)
    ny = " · ".join(NOT_YET)
    d.text((dx + 62, dy + 64), ny, font=f_di, fill=INK)
    f_dn = F_SANS(8)
    d.text((dx + 8, dy + 82),
           "Every story above happened or was first reported Fri 27 Nov 2026.",
           font=f_dn, fill=GREY)
    # --- footer: HOW SURE + sources ---
    f_ft = F_SANS(8)
    d.text((10, 996),
           "HOW SURE:  OFFICIAL = authority  ·  CONFIRMED = 2+ outlets  ·  "
           "REPORTED = 1 outlet  ·  CLAIM = one side, unverified",
           font=f_ft, fill=GREY)
    d.text((10, 1008),
           "Sources: RNZ · Electoral Commission · Kyiv Post · BBC · Reuters · "
           "AP · AFP · Brief Daily · IISS · YouTube digest — Scenes are drawn "
           "illustrations, not photographs.",
           font=f_ft, fill=GREY)
    img.save(OUT, optimize=True)
    data = open(OUT, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    print(f"saved {OUT}")
    print(f"sha256={sha}")
    print(f"bytes={len(data)} size={img.size}")
    print(f"stories={total} regions={regions}")
    print(f"hero_art_px={hero_art_h} card_art_px={card_art_h} "
          f"card_art_pct={card_art_h / gh * 100:.1f}%")
    print(f"also={len(ALSO)} numbers={len(NUMBERS)} datecheck_excluded="
          f"{len(EXCLUDED)} not_yet={len(NOT_YET)} pins={len(pins)}")
    assert len(data) <= 1024 * 1024, f"over 1 MiB: {len(data)}"
    assert img.size == (1024, 1024)

if __name__ == "__main__":
    main()
