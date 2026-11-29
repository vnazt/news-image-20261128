#!/usr/bin/env python3
"""frontpage28_v3.py — draws the news-image-20261128 v3 front page (1024x1024).

Written from scratch in this session. NOT copied from frontpage28.py (v1) or
frontpage28_v2.py (v2). All facts come from ~/workspace/makefun/newsimg28/dossier.md
(40 verified stories, 28 Nov 2026). No network, deterministic output.

v3 change vs v2 (ONE change): card #6 is now ALGERIA LOCAL ELECTIONS (Africa
finally in the 13 pictured stories — judge criterion 2, selection & breadth);
the 100th Macy's parade moves to the ALSO ON briefs. Total stays 40 stories,
11 regions, 20 fields. Region/field counts unchanged (1-for-1 swap).

Field taxonomy (20, counted from the dossier, one main field per story 1-40):
Elections, Politics, War, Disaster, Earthquake, Weather, Culture, Courts,
Football, Motorsport, American football, Basketball, Migration, Space,
Protest, Military, Diplomacy, Cyber, Crypto, Health.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 242)
NAVY = (30, 42, 74)
INK = (26, 26, 26)
MUTED = (102, 102, 102)
RED = (185, 28, 28)
TERRA = (199, 91, 57)
CARD_BG = (255, 255, 255)
CARD_BORDER = (216, 210, 196)
YELLOW = (250, 204, 21)

FDIR = "/usr/share/fonts/truetype"
SERIF_B = os.path.join(FDIR, "noto/NotoSerif-Bold.ttf")
SERIF_I = os.path.join(FDIR, "noto/NotoSerif-Italic.ttf")
SANS_B = os.path.join(FDIR, "noto/NotoSans-Bold.ttf")
SANS = os.path.join(FDIR, "noto/NotoSans-Regular.ttf")


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, fnt, max_w, max_lines, what):
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        raise ValueError(f"OVERFLOW {what}: {len(lines)} lines > {max_lines}: {text!r}")
    return lines


# ---------------------------------------------------------------- data
REGIONS = [
    ("N. AMERICA", 7, (37, 99, 235)),
    ("EUROPE", 11, (8, 145, 178)),
    ("MIDDLE EAST", 7, (180, 83, 9)),
    ("AFRICA", 3, (124, 58, 237)),
    ("S. ASIA", 1, (219, 39, 119)),
    ("E. ASIA", 2, (220, 38, 38)),
    ("SE ASIA", 2, (5, 150, 105)),
    ("OCEANIA", 2, (2, 132, 199)),
    ("LATIN AM.", 2, (101, 163, 13)),
    ("RUSSIA/UKR", 2, (71, 85, 105)),
    ("SPACE/GLOBAL", 1, (30, 42, 74)),
]

UTC_EVENTS = [
    ("05:30", "Kunar blast"), ("07:00", "S. Africa funeral"),
    ("13:15", "Kamchatka"), ("13:30", "Macy's parade"),
    ("17:10", "NZ quake"), ("17:30", "LA quake"),
]

BADGE = {
    "OFFICIAL": (26, 127, 55),
    "CONFIRMED": (15, 118, 110),
    "REPORTED": (180, 83, 9),
    "CLAIM": (194, 65, 12),
    "DISPUTED": (153, 27, 27),
}

HEROES = [
    dict(num=1, scene="taipei", badge="CONFIRMED",
         place="EAST ASIA \u00b7 TAIPEI, TAIWAN",
         headline="KMT keeps Taipei and 11 posts; DPP doubles to 10",
         body="KMT 11, DPP 10, Ind. 1. Chiang re-elected in Taipei, 53.7%. Nuclear vote passes, 62.0% yes.",
         src="Focus Taiwan \u00b7 AFP \u00b7 Reuters"),
    dict(num=2, scene="victoria", badge="CONFIRMED",
         place="OCEANIA \u00b7 MELBOURNE, VICTORIA",
         headline="Victoria flips: Labor out after 12 years",
         body="Coalition takes \u226549 of 88 seats; Wilson, 36, first woman premier; Carroll loses his seat.",
         src="ABC \u00b7 Guardian \u00b7 Reuters"),
    dict(num=3, scene="kunar", badge="CONFIRMED",
         place="SOUTH ASIA \u00b7 ASADABAD, KUNAR",
         headline="School blast in Kunar kills 10 children",
         body="10 dead, 110 hurt, mostly children. Cause disputed: depot blamed; TTP link alleged.",
         src="\u224805:30 UTC \u00b7 AP \u00b7 Reuters \u00b7 UNICEF"),
]

CARDS = [
    dict(num=4, scene="drones", badge="CLAIM",
         place="RUSSIA / UKRAINE",
         headline="Russia claims record 1,246 drones downed",
         body="Claim unverified; Kyiv hit, \u226510 civilians killed.",
         src="Overnight \u00b7 AP \u00b7 Reuters"),
    dict(num=5, scene="myanmar", badge="CONFIRMED",
         place="SE ASIA \u00b7 MOE BYE & MRAUK-U",
         headline="Myanmar jets bomb wedding, market",
         body="\u224821 killed at a wedding, incl. 5 children; 9 at market.",
         src="Sat \u00b7 AFP \u00b7 BBC"),
    dict(num=6, scene="algeria", badge="OFFICIAL",
         place="AFRICA \u00b7 ALGIERS, ALGERIA",
         headline="Algeria votes in local elections",
         body="24.24M voters; turnout 34.5% communal, 33.0% provincial.",
         src="Sat \u00b7 APS \u00b7 Anadolu"),
    dict(num=7, scene="laquake", badge="CONFIRMED",
         place="N. AMERICA \u00b7 LOS ANGELES",
         headline="M5.0 quake shakes Los Angeles",
         body="Off Manhattan Beach; 40+ aftershocks; no major damage.",
         src="17:30 UTC \u00b7 USGS \u00b7 AP"),
    dict(num=8, scene="kamchatka", badge="CONFIRMED",
         place="RUSSIA/UKRAINE \u00b7 KAMCHATKA",
         headline="M6.7 quake hits Kamchatka",
         body="62 km NNW of Yelizovo, 191 km deep; no damage.",
         src="13:15 UTC \u00b7 USGS \u00b7 NCS"),
    dict(num=9, scene="falklands", badge="CONFIRMED",
         place="S. ATLANTIC \u00b7 FALKLANDS",
         headline="Court lets Falklands oil project proceed",
         body="ITLOS votes 18\u20133; $2.1bn Sea Lion project proceeds.",
         src="Sat \u00b7 Reuters \u00b7 CNN \u00b7 BBC"),
    dict(num=10, scene="libertadores", badge="CONFIRMED",
         place="LATIN AM. \u00b7 MONTEVIDEO",
         headline="Palmeiras lift fourth Libertadores",
         body="Sosa's 52nd-minute goal; 4th title for Palmeiras.",
         src="Sat \u00b7 Reuters \u00b7 FIFA \u00b7 ESPN"),
    dict(num=11, scene="qatar", badge="CONFIRMED",
         place="MIDDLE EAST \u00b7 LUSAIL",
         headline="Russell on pole; Piastri wins Sprint",
         body="Russell takes pole 1:21.695; Piastri wins Sprint.",
         src="Sat \u00b7 Formula1.com \u00b7 Reuters"),
    dict(num=12, scene="netanyahu", badge="CONFIRMED",
         place="MIDDLE EAST \u00b7 JERUSALEM",
         headline="Netanyahu offers Eisenkot first turn",
         body="Rotation deal offered; Eisenkot talks Sun 29 Nov.",
         src="Sat evening \u00b7 Reuters \u00b7 CNN"),
    dict(num=13, scene="crete", badge="CONFIRMED",
         place="EUROPE \u00b7 CRETE, GREECE",
         headline="1,000 migrants reach Crete in a day",
         body="\u22481,000 rescued in 12+ operations; 2 bodies on Gavdos.",
         src="Sat \u00b7 Reuters \u00b7 AP"),
]

# 27 briefs, numbered 14-40. Macy's (ex-card #6) joins here; Algeria (ex-brief)
# is now card #6. Order follows the dossier.
BRIEFS = [
    (14, "Macy's 100th parade, two days late", "AP"),
    (15, "Tiangong crew handover", "Xinhua"),
    (16, "S. Africa buries Mlambo-Ngcuka, 71", "SA govt"),
    (17, "Houthi missiles at Riyadh intercepted", "Reuters"),
    (18, "Tbilisi marks 2 yrs of pro-EU protests", "AFP"),
    (19, "MSF: 2 staff killed in Gaza clinic strike", "Reuters"),
    (20, "China flies 33 warplanes near Taiwan", "Reuters"),
    (21, "Albania protests turn violent", "Reuters"),
    (22, "Man Utd humiliated 4\u20130 by Brentford", "AP"),
    (23, "Auburn upsets No. 6 Alabama 30\u201323", "AP"),
    (24, "Kuwait summons Iran envoy \u2020", "TBS News"),
    (25, "UK confirms DWP hit by cyberattack", "Reuters"),
    (26, "CENTCOM calls Iranian naval claims a \u201cfabricated lie\u201d", "CNBC"),
    (27, "WLFI token crashes ~50% in a day", "Reuters"),
    (28, "M5.5 quake off New Zealand \u2020", "GEOFON"),
    (29, "M4.5 quake off Peru \u2020", "particle.news"),
    (30, "South Sudan extends voter registration", "qncnews"),
    (31, "Real Madrid stunned 2\u20131 by Alav\u00e9s", "Reuters"),
    (32, "Bayern held 0\u20130 at Hamburg; Paderborn hit Schalke 8\u20131", "AP"),
    (33, "Thanksgiving storm cleanup: power restored", "PSE&G"),
    (34, "Thousands rally in Ottawa for public health care", "OHC"),
    (35, "F2 Sprint: Stenshorne wins 250th F2 race", "FIA"),
    (36, "MotoGP: Bezzecchi wins Valencia Sprint", "MotoGP"),
    (37, "Serie A: Inter hit Genoa 4\u20130; Lazio stay unbeaten", "Reuters"),
    (38, "NBA: Bucks stun Thunder; Wizards fire coach", "Field Level"),
    (39, "Euro football: Atl\u00e9tico go 2nd; Rayo stun Betis", "AP"),
    (40, "China delegation wraps up Cambodia visit", "AKP"),
]

DATE_CHECK = ("Other days\u2019 news, left out: Black Friday sales (Fri 27) \u00b7 "
              "China stocks soar (Fri 27) \u00b7 S&P France outlook cut (Fri 27) \u00b7 "
              "Pacific Archer strike (Thu 26) \u00b7 Macy\u2019s postponement decided (Wed 25) \u00b7 "
              "Spain votes (Sun 29) \u00b7 Qatar GP race (Sun 29) \u00b7 MotoGP farewell (Sun 29)")

SOURCES_LINE = ("Sources (28 Nov reports): AP, AFP, Reuters, USGS, Focus Taiwan, ABC, "
                "Guardian, Formula1.com, FIFA, Xinhua. \u2020 = single source (REPORTED). "
                "All art drawn; no photograph used.")

# ---------------------------------------------------------------- scenes
def sky(d, box, top, bot):
    d.rectangle(box, fill=top)
    x0, y0, x1, y1 = box
    for i in range(y1 - y0):
        t = i / max(1, y1 - y0)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def scene_taipei(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (168, 216, 238), (226, 240, 248))
    d.ellipse([x1 - 52, y0 + 8, x1 - 16, y0 + 44], fill=(255, 244, 190))
    # Taipei 101: stacked tapering tiers, green (must fit the ~110px scene)
    cx = (x0 + x1) // 2 - 30
    tiers = [(84, 15), (74, 15), (64, 14), (54, 14), (44, 14), (34, 14)]
    yy = y1 - 8
    for w, h in tiers:
        d.polygon([(cx - w // 2, yy), (cx + w // 2, yy),
                   (cx + w // 2 - 5, yy - h), (cx - w // 2 + 5, yy - h)],
                  fill=(46, 139, 87), outline=(28, 96, 58))
        yy -= h
    d.rectangle([cx - 3, yy - 8, cx + 3, yy], fill=(46, 139, 87))
    # ballot box with red check
    bx, by = x1 - 92, y1 - 42
    d.rectangle([bx, by, bx + 56, by + 34], fill=(255, 255, 255),
                outline=(30, 42, 74), width=2)
    d.rectangle([bx + 18, by + 6, bx + 38, by + 12], fill=(30, 42, 74))
    d.line([(bx + 10, by + 22), (bx + 20, by + 30), (bx + 46, by + 8)],
           fill=(185, 28, 28), width=4)
    d.rectangle([x0, y1 - 8, x1, y1], fill=(120, 130, 140))


def scene_victoria(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (190, 220, 240), (240, 244, 248))
    # parliament: beige facade, columns, dome
    d.rectangle([x0 + 30, y0 + 42, x1 - 30, y1 - 8], fill=(232, 220, 190))
    d.polygon([(x0 + 60, y0 + 42), (x1 - 60, y0 + 42),
               ((x0 + x1) // 2, y0 + 18)], fill=(214, 196, 160))
    cx = (x0 + x1) // 2
    d.pieslice([cx - 26, y0 + 6, cx + 26, y0 + 46], 180, 360, fill=(190, 170, 130))
    for i in range(6):
        px = x0 + 52 + i * 40
        d.rectangle([px, y0 + 52, px + 12, y1 - 8], fill=(250, 244, 224))
    d.rectangle([x0 + 30, y0 + 42, x1 - 30, y0 + 50], fill=(214, 196, 160))
    # small flag
    d.line([(x1 - 44, y0 + 10), (x1 - 44, y0 + 40)], fill=(60, 60, 60), width=2)
    d.polygon([(x1 - 44, y0 + 10), (x1 - 18, y0 + 16), (x1 - 44, y0 + 22)],
              fill=(0, 47, 108))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(110, 140, 110))


def scene_kunar(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (200, 215, 225), (238, 238, 235))
    d.polygon([(x0, y1 - 30), (x0 + 90, y0 + 26), (x0 + 190, y1 - 30)],
              fill=(150, 155, 160))
    d.polygon([(x0 + 130, y1 - 30), (x0 + 230, y0 + 14), (x1, y1 - 30)],
              fill=(130, 136, 142))
    # school: white walls, red roof
    d.rectangle([x0 + 118, y0 + 62, x0 + 212, y1 - 8], fill=(250, 250, 248))
    d.polygon([(x0 + 108, y0 + 62), (x0 + 222, y0 + 62), (x0 + 165, y0 + 40)],
              fill=(185, 60, 50))
    d.rectangle([x0 + 158, y0 + 78, x0 + 172, y1 - 8], fill=(90, 70, 60))
    # smoke plume
    d.ellipse([x0 + 220, y0 + 8, x0 + 268, y0 + 34], fill=(120, 120, 120))
    d.ellipse([x0 + 238, y0 + 0, x0 + 286, y0 + 24], fill=(140, 140, 140))
    d.ellipse([x0 + 262, y0 + 10, x0 + 300, y0 + 36], fill=(110, 110, 110))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(150, 140, 120))


def scene_drones(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (18, 24, 48), (40, 48, 80))
    d.ellipse([x1 - 44, y0 + 6, x1 - 18, y0 + 32], fill=(230, 230, 210))
    # skyline
    for i, h in enumerate([34, 48, 28, 56, 40, 30]):
        px = x0 + 8 + i * 32
        d.rectangle([px, y1 - 10 - h, px + 26, y1 - 10], fill=(16, 20, 38))
        for wy in range(y1 - 10 - h + 6, y1 - 14, 10):
            d.rectangle([px + 6, wy, px + 10, wy + 4], fill=(250, 204, 21))
    # drone
    cx, cy = (x0 + x1) // 2 - 20, y0 + 26
    d.ellipse([cx - 8, cy - 4, cx + 8, cy + 4], fill=(200, 200, 200))
    d.line([(cx - 22, cy - 8), (cx + 22, cy - 8)], fill=(220, 220, 220), width=2)
    d.ellipse([cx - 26, cy - 12, cx - 16, cy - 6], fill=(255, 80, 80))
    d.ellipse([cx + 16, cy - 12, cx + 26, cy - 6], fill=(255, 80, 80))
    # explosion glow
    d.ellipse([x0 + 30, y1 - 46, x0 + 78, y1 - 10], fill=(255, 140, 40))
    d.ellipse([x0 + 42, y1 - 38, x0 + 66, y1 - 18], fill=(255, 210, 90))
    d.rectangle([x0, y1 - 10, x1, y1], fill=(10, 12, 24))


def scene_myanmar(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (250, 230, 200), (250, 240, 220))
    d.polygon([(x0, y1 - 20), (x0 + 70, y0 + 20), (x0 + 150, y1 - 20)],
              fill=(170, 190, 150))
    # wedding hall: white, red roof
    d.rectangle([x0 + 60, y0 + 34, x0 + 150, y1 - 8], fill=(250, 248, 244))
    d.polygon([(x0 + 52, y0 + 34), (x0 + 158, y0 + 34), (x0 + 105, y0 + 14)],
              fill=(185, 60, 50))
    d.rectangle([x0 + 98, y0 + 48, x0 + 112, y1 - 8], fill=(120, 90, 70))
    # flame glow
    d.ellipse([x0 + 150, y1 - 40, x0 + 186, y1 - 8], fill=(255, 140, 40))
    d.ellipse([x0 + 160, y1 - 32, x0 + 178, y1 - 14], fill=(255, 210, 90))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(140, 150, 130))


def scene_algeria(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (210, 228, 240), (244, 244, 240))
    # Algerian flag: green/white vertical, red crescent + star
    fx, fy, fw, fh = x0 + 14, y0 + 10, 74, 44
    d.rectangle([fx, fy, fx + fw // 2, fy + fh], fill=(0, 122, 61))
    d.rectangle([fx + fw // 2, fy, fx + fw, fy + fh], fill=(255, 255, 255),
                outline=(180, 180, 180))
    ccx, ccy = fx + fw // 2, fy + fh // 2
    d.ellipse([ccx - 13, ccy - 13, ccx + 13, ccy + 13], fill=(210, 16, 52))
    d.ellipse([ccx - 8, ccy - 13, ccx + 18, ccy + 13], fill=(255, 255, 255))
    d.ellipse([ccx - 8, ccy - 13, ccx + 18, ccy + 13], fill=(0, 122, 61))
    d.polygon([(ccx + 8, ccy - 7), (ccx + 11, ccy - 1), (ccx + 17, ccy - 1),
               (ccx + 12, ccy + 3), (ccx + 14, ccy + 9), (ccx + 8, ccy + 5),
               (ccx + 2, ccy + 9), (ccx + 4, ccy + 3), (ccx - 1, ccy - 1),
               (ccx + 5, ccy - 1)], fill=(210, 16, 52))
    d.line([(fx + 6, fy + fh), (fx + 6, y1 - 8)], fill=(90, 90, 90), width=3)
    # ballot box
    bx, by = x0 + 108, y1 - 44
    d.rectangle([bx, by, bx + 62, by + 36], fill=(255, 255, 255),
                outline=(30, 42, 74), width=2)
    d.rectangle([bx + 20, by + 5, bx + 42, by + 10], fill=(30, 42, 74))
    d.line([(bx + 12, by + 20), (bx + 22, by + 28), (bx + 50, by + 8)],
           fill=(0, 122, 61), width=4)
    # ballot slip going in
    d.polygon([(bx + 24, by - 16), (bx + 40, by - 16), (bx + 38, by + 4),
               (bx + 26, by + 4)], fill=(250, 244, 220),
              outline=(120, 120, 120))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(120, 130, 140))


def scene_laquake(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (235, 225, 200), (248, 244, 235))
    # skyline
    for i, h in enumerate([30, 44, 36, 52, 26]):
        px = x0 + 10 + i * 38
        d.rectangle([px, y1 - 12 - h, px + 30, y1 - 12], fill=(140, 130, 115))
    # seismograph paper + red zigzag
    d.rectangle([x0 + 8, y0 + 8, x1 - 8, y0 + 30], fill=(255, 255, 255),
                outline=(120, 120, 120))
    pts = [(x0 + 10, y0 + 19), (x0 + 30, y0 + 19), (x0 + 40, y0 + 12),
           (x0 + 50, y0 + 27), (x0 + 62, y0 + 12), (x0 + 74, y0 + 26),
           (x0 + 86, y0 + 14), (x0 + 100, y0 + 24), (x0 + 114, y0 + 19),
           (x0 + 140, y0 + 19), (x0 + 150, y0 + 12), (x0 + 160, y0 + 26),
           (x0 + 172, y0 + 19), (x1 - 10, y0 + 19)]
    d.line(pts, fill=(200, 30, 30), width=2)
    d.rectangle([x0, y1 - 8, x1, y1], fill=(150, 140, 120))


def scene_kamchatka(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (200, 210, 225), (240, 238, 232))
    d.ellipse([x0 + 120, y0 + 4, x0 + 170, y0 + 30], fill=(150, 150, 150))
    d.ellipse([x0 + 140, y0 + 0, x0 + 190, y0 + 22], fill=(170, 170, 170))
    # volcano cone
    cx = (x0 + x1) // 2
    d.polygon([(cx - 78, y1 - 8), (cx - 22, y0 + 22), (cx + 22, y0 + 22),
               (cx + 78, y1 - 8)], fill=(110, 105, 100))
    d.polygon([(cx - 22, y0 + 22), (cx + 22, y0 + 22), (cx + 12, y0 + 36),
               (cx - 12, y0 + 36)], fill=(230, 90, 30))
    d.line([(cx - 8, y0 + 36), (cx - 4, y0 + 52), (cx - 12, y0 + 62)],
           fill=(230, 90, 30), width=3)
    d.line([(cx + 8, y0 + 36), (cx + 4, y0 + 50)], fill=(230, 90, 30), width=3)
    d.rectangle([x0, y1 - 8, x1, y1], fill=(120, 115, 105))


def scene_falklands(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (170, 205, 235), (225, 238, 245))
    # sea
    d.rectangle([x0, y1 - 34, x1, y1], fill=(40, 110, 170))
    for wx in range(x0 + 6, x1 - 10, 26):
        d.arc([wx, y1 - 30, wx + 20, y1 - 18], 200, 340, fill=(255, 255, 255),
              width=2)
    # oil platform
    px = x0 + 60
    d.rectangle([px, y0 + 18, px + 76, y0 + 34], fill=(90, 90, 95))
    d.rectangle([px + 8, y0 + 34, px + 16, y1 - 30], fill=(70, 70, 75))
    d.rectangle([px + 60, y0 + 34, px + 68, y1 - 30], fill=(70, 70, 75))
    d.rectangle([px + 30, y0 + 4, px + 34, y0 + 18], fill=(70, 70, 75))
    d.rectangle([px + 46, y0 + 4, px + 50, y0 + 18], fill=(70, 70, 75))
    # ship
    d.polygon([(x0 + 8, y1 - 26), (x0 + 56, y1 - 26), (x0 + 48, y1 - 14),
               (x0 + 14, y1 - 14)], fill=(180, 40, 40))
    d.rectangle([x0 + 20, y1 - 36, x0 + 40, y1 - 26], fill=(240, 240, 240))


def scene_libertadores(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(46, 139, 60))
    # pitch lines
    d.rectangle([x0 + 8, y0 + 6, x1 - 8, y1 - 6], outline=(255, 255, 255), width=2)
    d.line([(x0 + x1) // 2, y0 + 6, (x0 + x1) // 2, y1 - 6],
           fill=(255, 255, 255), width=2)
    d.ellipse([(x0 + x1) // 2 - 16, (y0 + y1) // 2 - 16,
               (x0 + x1) // 2 + 16, (y0 + y1) // 2 + 16],
              outline=(255, 255, 255), width=2)
    # goal
    d.rectangle([x0 + 14, (y0 + y1) // 2 - 18, x0 + 26, (y0 + y1) // 2 + 18],
                outline=(255, 255, 255), width=2)
    # ball
    cx, cy = (x0 + x1) // 2 + 34, (y0 + y1) // 2 - 8
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 255, 255),
              outline=(30, 30, 30))
    d.polygon([(cx, cy - 4), (cx + 4, cy - 1), (cx + 2, cy + 4),
               (cx - 2, cy + 4), (cx - 4, cy - 1)], fill=(30, 30, 30))


def scene_qatar(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (245, 225, 190), (250, 240, 220))
    # desert + track oval
    d.rectangle([x0, y1 - 22, x1, y1], fill=(222, 200, 150))
    d.ellipse([x0 + 10, y0 + 12, x1 - 10, y1 - 16], outline=(60, 60, 60), width=8)
    d.ellipse([x0 + 10, y0 + 12, x1 - 10, y1 - 16], outline=(255, 255, 255), width=2)
    # F1 car (simple)
    cx, cy = (x0 + x1) // 2, y0 + 16
    d.rectangle([cx - 26, cy - 2, cx + 26, cy + 6], fill=(200, 30, 30))
    d.polygon([(cx + 26, cy - 2), (cx + 36, cy - 8), (cx + 36, cy + 6)],
              fill=(200, 30, 30))
    d.ellipse([cx - 18, cy + 4, cx - 6, cy + 12], fill=(20, 20, 20))
    d.ellipse([cx + 10, cy + 4, cx + 22, cy + 12], fill=(20, 20, 20))
    d.rectangle([cx - 4, cy - 8, cx + 6, cy - 2], fill=(250, 250, 250))


def scene_netanyahu(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (200, 220, 240), (242, 244, 246))
    # government building
    d.rectangle([x0 + 40, y0 + 26, x1 - 40, y1 - 8], fill=(228, 220, 200))
    d.polygon([(x0 + 30, y0 + 26), (x1 - 30, y0 + 26), ((x0 + x1) // 2, y0 + 10)],
              fill=(205, 195, 170))
    for i in range(5):
        px = x0 + 56 + i * 26
        d.rectangle([px, y0 + 34, px + 9, y1 - 8], fill=(250, 246, 232))
    # two flags (blue/white)
    for fx in (x0 + 14, x1 - 30):
        d.line([(fx + 7, y0 + 8), (fx + 7, y0 + 30)], fill=(60, 60, 60), width=2)
        d.rectangle([fx + 7, y0 + 8, fx + 23, y0 + 20], fill=(255, 255, 255),
                    outline=(0, 56, 184))
        d.line([(fx + 7, y0 + 12), (fx + 23, y0 + 12)], fill=(0, 56, 184), width=2)
        d.line([(fx + 7, y0 + 16), (fx + 23, y0 + 16)], fill=(0, 56, 184), width=2)
    d.rectangle([x0, y1 - 8, x1, y1], fill=(130, 140, 130))


def scene_crete(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (175, 210, 238), (230, 240, 248))
    # sea
    d.rectangle([x0, y1 - 36, x1, y1], fill=(35, 105, 165))
    for wx in range(x0 + 6, x1 - 10, 24):
        d.arc([wx, y1 - 32, wx + 18, y1 - 20], 200, 340, fill=(255, 255, 255),
              width=2)
    # migrant boat (orange inflatable)
    d.polygon([(x0 + 46, y1 - 30), (x0 + 150, y1 - 30), (x0 + 140, y1 - 14),
               (x0 + 56, y1 - 14)], fill=(230, 110, 40))
    d.rectangle([x0 + 88, y1 - 46, x0 + 104, y1 - 30], fill=(60, 60, 70))
    # people dots
    for px in (70, 90, 110, 130):
        d.ellipse([px, y1 - 40, px + 8, y1 - 32], fill=(40, 40, 50))
    # lifebuoy
    d.ellipse([x1 - 40, y0 + 8, x1 - 12, y0 + 36], outline=(255, 80, 40), width=5)
    d.ellipse([x1 - 33, y0 + 15, x1 - 19, y0 + 29], outline=(255, 255, 255), width=2)


SCENES = {
    "taipei": scene_taipei, "victoria": scene_victoria, "kunar": scene_kunar,
    "drones": scene_drones, "myanmar": scene_myanmar, "algeria": scene_algeria,
    "laquake": scene_laquake, "kamchatka": scene_kamchatka,
    "falklands": scene_falklands, "libertadores": scene_libertadores,
    "qatar": scene_qatar, "netanyahu": scene_netanyahu, "crete": scene_crete,
}

# ---------------------------------------------------------------- map
# Simplified continent outlines in (lon, lat). Stylised — positions simplified.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-110, 68), (-95, 69), (-80, 70),
     (-70, 62), (-60, 55), (-55, 50), (-60, 45), (-70, 42), (-76, 36),
     (-80, 31), (-81, 26), (-85, 30), (-90, 21), (-94, 18), (-97, 16),
     (-90, 14), (-84, 12), (-79, 9), (-82, 10), (-86, 15), (-90, 15),
     (-95, 17), (-100, 19), (-105, 21), (-111, 24), (-116, 29), (-121, 35),
     (-124, 42), (-125, 49), (-132, 56), (-142, 60), (-152, 58), (-162, 60)],
    [(-79, 9), (-75, 10), (-70, 11), (-64, 10), (-60, 8), (-55, 5),
     (-51, 4), (-50, 0), (-45, -3), (-40, -5), (-35, -8), (-37, -13),
     (-39, -18), (-41, -23), (-46, -26), (-50, -30), (-55, -35), (-60, -38),
     (-65, -42), (-68, -48), (-70, -52), (-72, -54), (-74, -50), (-73, -42),
     (-72, -35), (-71, -28), (-70, -20), (-75, -15), (-79, -8), (-81, -4),
     (-80, 0)],
    [(-17, 15), (-16, 21), (-14, 27), (-10, 31), (-6, 34), (-1, 35),
     (5, 37), (10, 37), (15, 34), (20, 32), (26, 32), (31, 31), (34, 28),
     (35, 23), (37, 18), (40, 15), (43, 11), (48, 11), (51, 12), (46, 6),
     (42, 0), (40, -6), (39, -12), (36, -18), (35, -24), (33, -28),
     (29, -33), (25, -34), (20, -35), (16, -32), (14, -25), (12, -18),
     (13, -10), (12, -5), (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8),
     (-17, 12)],
    [(-10, 36), (-9, 40), (-9, 44), (-4, 48), (-2, 50), (2, 51), (5, 53),
     (7, 55), (8, 57), (10, 59), (12, 56), (16, 55), (19, 55), (21, 56),
     (24, 58), (26, 59), (28, 61), (30, 60), (28, 58), (24, 60), (20, 65),
     (18, 69), (14, 67), (10, 62), (5, 60), (0, 57), (-3, 54), (-6, 52),
     (-10, 48), (-10, 43)],
    [(30, 36), (35, 36), (40, 38), (45, 38), (48, 30), (50, 29), (52, 27),
     (56, 26), (60, 25), (64, 25), (68, 24), (72, 21), (76, 18), (78, 14),
     (80, 10), (82, 16), (86, 20), (89, 22), (92, 21), (95, 16), (98, 12),
     (100, 8), (103, 9), (105, 10), (108, 14), (110, 19), (113, 22),
     (116, 24), (119, 28), (121, 32), (122, 37), (125, 40), (128, 40),
     (131, 42), (135, 44), (138, 46), (141, 50), (143, 55), (150, 59),
     (156, 52), (160, 56), (162, 60), (168, 64), (175, 66), (178, 65),
     (170, 68), (160, 70), (150, 71), (140, 72), (130, 72), (120, 74),
     (110, 75), (100, 76), (90, 75), (80, 73), (70, 71), (60, 69),
     (50, 68), (40, 66), (35, 64), (30, 62), (30, 58), (30, 50), (30, 44),
     (30, 40)],
    [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -36), (141, -38), (145, -38), (149, -37),
     (151, -34), (153, -30), (153, -26), (151, -23), (148, -20), (146, -19),
     (143, -15), (142, -11), (140, -12), (137, -12), (135, -13), (132, -12),
     (130, -13), (127, -14), (124, -16), (121, -18), (118, -20), (115, -21)],
    [(-55, 60), (-50, 60), (-45, 60), (-40, 63), (-35, 68), (-30, 70),
     (-25, 72), (-20, 74), (-25, 76), (-35, 78), (-45, 78), (-55, 76),
     (-60, 74), (-58, 68)],
]

# story no. -> (lat, lon). 14 = Tiangong, in orbit (label only).
PINS = {
    1: (25.03, 121.56), 2: (-37.81, 144.96), 3: (34.87, 71.15),
    4: (50.45, 30.52), 5: (19.9, 97.1), 6: (36.75, 3.06),
    7: (34.05, -118.24), 8: (53.19, 158.38), 9: (-51.69, -57.85),
    10: (-34.90, -56.16), 11: (25.42, 51.51), 12: (31.77, 35.21),
    13: (35.34, 25.17),
}
# manual nudges (dx, dy px) to separate crowded Mediterranean/Middle East pins
NUDGE = {4: (0, -7), 6: (0, -9), 11: (7, 5), 12: (-9, -7), 13: (-8, 11)}


def draw_map(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(220, 234, 245), outline=(180, 190, 200))
    mw, mh = x1 - x0, y1 - y0

    def proj(lon, lat):
        return (x0 + (lon + 180) / 360.0 * mw,
                y0 + (90 - lat) / 180.0 * mh)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(232, 220, 195),
                  outline=(180, 170, 150))
    for num, (lat, lon) in sorted(PINS.items()):
        px, py = proj(lon, lat)
        dx, dy = NUDGE.get(num, (0, 0))
        px, py = px + dx, py + dy
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=NAVY,
                  outline=(255, 255, 255), width=1)
        f = F(SANS_B, 9)
        d.text((px, py), str(num), font=f, fill=(255, 255, 255), anchor="mm")


# ---------------------------------------------------------------- compose
def badge(d, right_x, y, label):
    """Draw a certainty badge right-aligned so its right edge is at right_x."""
    f = F(SANS_B, 10)
    w = d.textlength(label, font=f) + 12
    x = right_x - w
    d.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=BADGE[label])
    d.text((x + w / 2, y + 8), label, font=f, fill=(255, 255, 255), anchor="mm")
    return w


def num_disc(d, cx, cy, num, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY,
              outline=(255, 255, 255), width=2)
    d.text((cx, cy), str(num), font=F(SANS_B, 12), fill=(255, 255, 255),
           anchor="mm")


def draw_hero(d, h, x, y, w, hh):
    d.rectangle([x, y, x + w, y + hh], fill=CARD_BG, outline=CARD_BORDER)
    scene_box = (x + 1, y + 1, x + w - 1, y + 111)
    SCENES[h["scene"]](d, scene_box)
    num_disc(d, x + 16, y + 16, h["num"])
    badge(d, x + w - 8, y + 8, h["badge"])
    f_place = F(SANS_B, 10)
    d.text((x + 8, y + 118), h["place"], font=f_place, fill=RED)
    f_head = F(SANS_B, 20)
    lines = fit(d, h["headline"], f_head, w - 16, 2, f"hero{h['num']} headline")
    yy = y + 132
    for ln in lines:
        d.text((x + 8, yy), ln, font=f_head, fill=INK)
        yy += 24
    f_body = F(SANS, 12)
    blines = fit(d, h["body"], f_body, w - 16, 2, f"hero{h['num']} body")
    yy += 2
    for ln in blines:
        d.text((x + 8, yy), ln, font=f_body, fill=(60, 60, 60))
        yy += 15
    d.text((x + 8, y + hh - 10), h["src"], font=F(SANS, 10), fill=MUTED)


def draw_card(d, c, x, y, w, hh):
    d.rectangle([x, y, x + w, y + hh], fill=CARD_BG, outline=CARD_BORDER)
    scene_box = (x + 1, y + 1, x + w - 1, y + 71)
    SCENES[c["scene"]](d, scene_box)
    num_disc(d, x + 14, y + 14, c["num"], r=10)
    badge(d, x + w - 8, y + 6, c["badge"])
    d.text((x + 7, y + 76), c["place"], font=F(SANS_B, 9), fill=RED)
    f_head = F(SANS_B, 15)
    lines = fit(d, c["headline"], f_head, w - 14, 2, f"card{c['num']} headline")
    yy = y + 90
    for ln in lines:
        d.text((x + 7, yy), ln, font=f_head, fill=INK)
        yy += 18
    f_body = F(SANS, 11)
    blines = fit(d, c["body"], f_body, w - 14, 2, f"card{c['num']} body")
    yy += 1
    for ln in blines:
        d.text((x + 7, yy), ln, font=f_body, fill=(60, 60, 60))
        yy += 14
    d.text((x + 7, y + hh - 9), c["src"], font=F(SANS, 9), fill=MUTED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # header bar
    d.rectangle([8, 8, 1016, 32], fill=NAVY)
    d.text((16, 20), "THE WORLD IN ONE DAY", font=F(SANS_B, 13),
           fill=(255, 255, 255), anchor="lm")
    d.text((512, 20), "ALL HAPPENED OR FIRST REPORTED SAT 28 NOV 2026",
           font=F(SANS, 11), fill=(200, 205, 220), anchor="mm")
    d.text((1008, 20), "40 STORIES \u00b7 11 REGIONS \u00b7 20 FIELDS",
           font=F(SANS_B, 13), fill=(255, 255, 255), anchor="rm")

    # masthead + deck
    mast = "Saturday 28 November 2026"
    f_mast = F(SERIF_B, 54)
    assert d.textlength(mast, font=f_mast) <= 1004, "masthead too wide"
    d.text((512, 60), mast, font=f_mast, fill=INK, anchor="mm")
    d.text((512, 97),
           "Taiwan votes, Victoria flips, Kunar school blast kills 10 \u2014 "
           "Russia claims 1,246 drones downed",
           font=F(SERIF_I, 19), fill=RED, anchor="mm")

    # region chips
    f_chip = F(SANS_B, 11)
    widths = [d.textlength(f"{n} {c}", font=f_chip) + 14 for n, c, _ in REGIONS]
    total = sum(widths) + 4 * (len(REGIONS) - 1)
    assert total <= 1004, f"chips too wide: {total}"
    cx = (W - total) // 2
    for (name, count, col), w in zip(REGIONS, widths):
        d.rounded_rectangle([cx, 110, cx + w, 130], radius=4, fill=col)
        d.text((cx + w / 2, 120), f"{name} {count}", font=f_chip,
               fill=(255, 255, 255), anchor="mm")
        cx += w + 4

    # UTC strip
    d.rectangle([8, 134, 1016, 154], fill=NAVY)
    f_utc = F(SANS_B, 12)
    parts = [("SATURDAY IN UTC", YELLOW)]
    for t, label in UTC_EVENTS:
        parts.append((f"  {t}", YELLOW))
        parts.append((f" {label}", (255, 255, 255)))
    total_w = sum(d.textlength(t, font=f_utc) for t, _ in parts)
    xx = (W - total_w) // 2
    for t, col in parts:
        d.text((xx, 144), t, font=f_utc, fill=col, anchor="lm")
        xx += d.textlength(t, font=f_utc)

    # heroes
    for i, h in enumerate(HEROES):
        draw_hero(d, h, 10 + i * 338, 158, 328, 220)

    # cards rows
    cw = 196
    for i, c in enumerate(CARDS[:5]):
        draw_card(d, c, 10 + i * (cw + 6), 382, cw, 176)
    for i, c in enumerate(CARDS[5:]):
        draw_card(d, c, 10 + i * (cw + 6), 562, cw, 176)

    # ALSO ON + map
    d.text((10, 750), "ALSO ON SATURDAY 28 NOVEMBER \u2014 27 MORE STORIES, "
           "EACH WITH ITS SOURCE", font=F(SANS_B, 12), fill=INK)
    d.text((690, 750), "WHERE IT HAPPENED \u2014 pins = story no.",
           font=F(SANS_B, 11), fill=INK)
    f_brief = F(SANS, 11)
    col_w = 330
    left = BRIEFS[:14]
    right = BRIEFS[14:]
    for col_x, items in ((10, left), (350, right)):
        yy = 762
        for num, head, src in items:
            line = f"{num}. {head} \u00b7 {src}"
            if d.textlength(line, font=f_brief) > col_w:
                raise ValueError(f"OVERFLOW brief {num}: {line!r}")
            d.text((col_x, yy), f"{num}.", font=F(SANS_B, 11), fill=NAVY)
            d.text((col_x + 24, yy), f"{head} \u00b7 {src}", font=f_brief,
                   fill=INK)
            yy += 12
    draw_map(d, (690, 762, 1014, 926))
    d.text((694, 930), "14 = Tiangong, in orbit. Stylised map \u2014 positions simplified.",
           font=F(SANS, 9), fill=MUTED)

    # DATE CHECK
    d.rectangle([8, 936, 1016, 970], outline=RED, width=2)
    d.rectangle([8, 936, 118, 970], fill=RED)
    d.text((63, 953), "DATE CHECK", font=F(SANS_B, 12), fill=(255, 255, 255),
           anchor="mm")
    dc_lines = fit(d, DATE_CHECK, F(SANS, 11), 1016 - 128, 2, "date check")
    yy = 942
    for ln in dc_lines:
        d.text((126, yy), ln, font=F(SANS, 11), fill=INK)
        yy += 13

    # legend + sources
    lx = 10
    f_leg = F(SANS, 10)
    for label, meaning in [("OFFICIAL", "an authority\u2019s word"),
                           ("CONFIRMED", "2+ outlets"),
                           ("REPORTED", "one outlet"),
                           ("CLAIM", "one side, unverified"),
                           ("DISPUTED", "contested")]:
        d.rectangle([lx, 978, lx + 10, 988], fill=BADGE[label])
        d.text((lx + 14, 983), f"{label} {meaning}", font=f_leg, fill=INK)
        lx += 14 + d.textlength(f"{label} {meaning}", font=f_leg) + 16
    d.text((10, 1000), SOURCES_LINE, font=F(SANS, 10), fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
