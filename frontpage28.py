#!/usr/bin/env python3
"""frontpage28.py — draws the 28 November 2026 world-news front page.

One image, 1024x1024, from the verified dossier only (40 stories, all
dated Saturday 28 November 2026). Pure Pillow, no network, deterministic:
same input always yields the same bytes.

Layout (fresh cover composition for 28 Nov, champion anatomy kept):
top bar -> masthead -> region chips -> UTC timeline -> 3-hero triptych
(Taiwan / Victoria / Kunar) -> 2 rows x 5 illustrated cards -> ALSO ON
(27 briefs) + numbered world map -> DATE CHECK -> certainty legend.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 10          # outer margin
G = 6           # gap between sections
CW = W - 2 * M  # content width = 1004

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype"
SERIF = f"{FD}/liberation/LiberationSerif-Bold.ttf"
SERIF_IT = f"{FD}/liberation/LiberationSerif-Italic.ttf"
SERIF_R = f"{FD}/liberation/LiberationSerif-Regular.ttf"
SANS = f"{FD}/liberation/LiberationSans-Regular.ttf"
SANS_B = f"{FD}/liberation/LiberationSans-Bold.ttf"
SANS_I = f"{FD}/liberation/LiberationSans-Italic.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
CARD = (255, 253, 246)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
NAVY2 = (34, 52, 88)
RED = (179, 38, 30)
GOLD = (212, 160, 60)
LINE = (198, 186, 162)
GRAY = (96, 92, 84)
LGRAY = (140, 134, 124)

CERT = {
    "OFFICIAL": (27, 94, 32),
    "CONFIRMED": (11, 93, 122),
    "REPORTED": (176, 121, 31),
    "CLAIM": (142, 36, 170),
    "DISPUTED": (179, 38, 30),
}

REGION_COLORS = {
    "N. AMERICA": (11, 93, 122),
    "EUROPE": (31, 90, 160),
    "MIDDLE EAST": (176, 90, 31),
    "AFRICA": (120, 90, 31),
    "S. ASIA": (142, 36, 170),
    "E. ASIA": (179, 38, 30),
    "SE ASIA": (27, 120, 60),
    "OCEANIA": (200, 120, 20),
    "LATIN AM.": (150, 40, 90),
    "RUSSIA/UKR": (70, 70, 90),
    "SPACE/GLOBAL": (40, 40, 40),
}

# ---------------------------------------------------------------- data
# (all facts from dossier.md; certainty per story; CLAIM figures labelled)
TOPLINE = "40 STORIES  \u00b7  11 REGIONS  \u00b7  13 SPORT & TECH  \u00b7  ALL HAPPENED OR FIRST REPORTED SAT 28 NOV 2026"
DECK = ("Taiwan votes, Victoria flips, a blast beside an Afghan school kills 10 "
        "\u2014 and Russia claims 1,246 drones downed")

REGIONS = [("N. AMERICA", 7), ("EUROPE", 11), ("MIDDLE EAST", 7),
           ("AFRICA", 3), ("S. ASIA", 1), ("E. ASIA", 2), ("SE ASIA", 2),
           ("OCEANIA", 2), ("LATIN AM.", 2), ("RUSSIA/UKR", 2),
           ("SPACE/GLOBAL", 1)]

TIMELINE = [("05:30", "Kunar blast"), ("08:00", "Taiwan polls close"),
            ("09:30", "Victoria concession"), ("13:15", "Kamchatka M6.7"),
            ("13:30", "Macy's parade"), ("17:30", "LA quake"),
            ("20:00", "Libertadores kick-off")]

# heroes: num, tag, cert, region_line, headline, body, meta, scene key
HEROES = [
    dict(num=1, tag="LOCAL VOTE", cert="CONFIRMED",
         region="EAST ASIA \u00b7 TAIPEI, TAIWAN",
         headline="KMT keeps Taipei and 11 posts; DPP doubles to 10",
         body=("Chiang Wan-an re-elected in Taipei with 53.7%; DPP takes "
               "Taichung. Nuclear referendum passes, 62.0% yes."),
         meta="08:00 UTC polls close \u00b7 Focus Taiwan \u00b7 AP \u00b7 Reuters",
         scene="taipei", seats=(11, 10, 1)),
    dict(num=2, tag="LABOR OUT", cert="CONFIRMED",
         region="OCEANIA \u00b7 MELBOURNE, VICTORIA",
         headline="Victoria flips: Labor out after 12 years",
         body=("Coalition takes \u226549 of 88 seats; Jess Wilson, 36, becomes "
               "the first woman premier; Carroll loses his own seat."),
         meta="09:30 UTC concession \u00b7 ABC \u00b7 Guardian",
         scene="victoria", seats=None),
    dict(num=3, tag="SCHOOL BLAST", cert="CONFIRMED",
         region="SOUTH ASIA \u00b7 ASADABAD, KUNAR",
         headline="School blast in Kunar kills 10 children",
         body=("10 dead, 110 hurt, mostly children. Cause disputed: depot "
               "negligence blamed; a TTP link alleged."),
         meta="\u224805:30 UTC \u00b7 AP \u00b7 Reuters \u00b7 UNICEF",
         scene="kunar", seats=None),
]

# cards 4-13: num, tag, cert, region_line, headline, body, meta, scene key
CARDS = [
    dict(num=4, tag="DRONE CLAIM", cert="CLAIM",
         region="RUSSIA / UKRAINE",
         headline="Russia claims 1,246 drones downed in a night",
         body=("Moscow's figure unverified; Kyiv hit, \u226510 civilians killed; "
               "Ukraine says 141 of 162 downed."),
         meta="\u224805:00 UTC \u00b7 Reuters \u00b7 AP", scene="drones"),
    dict(num=5, tag="AIR STRIKE", cert="CONFIRMED",
         region="SE ASIA \u00b7 MOE BYE & MRAUK-U",
         headline="Myanmar jets bomb wedding, market",
         body=("~21 killed at a wedding, incl. 5 children; 9 killed at a "
               "market in Mrauk-U."),
         meta="\u224812:00 UTC \u00b7 AFP \u00b7 BBC", scene="myanmar"),
    dict(num=6, tag="100TH PARADE", cert="CONFIRMED",
         region="N. AMERICA \u00b7 NEW YORK",
         headline="Macy's 100th parade, two days late",
         body=("First-ever postponement after the Thanksgiving storm; "
               "100 balloons, 2.5-mile route."),
         meta="13:30 UTC \u00b7 AP \u00b7 CNN", scene="macys"),
    dict(num=7, tag="M5.0 QUAKE", cert="CONFIRMED",
         region="N. AMERICA \u00b7 LOS ANGELES",
         headline="M5.0 quake shakes Los Angeles",
         body=("Off Manhattan Beach; 40+ aftershocks; no major damage; "
               "LAX Terminal 7 windows broken."),
         meta="17:30 UTC \u00b7 USGS \u00b7 AP", scene="laquake"),
    dict(num=8, tag="M6.7 QUAKE", cert="CONFIRMED",
         region="RUSSIA / UKRAINE \u00b7 KAMCHATKA",
         headline="M6.7 quake hits Kamchatka",
         body=("62 km NNW of Yelizovo, 191 km deep; no damage, "
               "no tsunami alert."),
         meta="13:15 UTC \u00b7 USGS \u00b7 NCS", scene="kamchatka"),
    dict(num=9, tag="SEA COURT", cert="CONFIRMED",
         region="S. ATLANTIC \u00b7 FALKLANDS",
         headline="Court lets Falklands oil project proceed",
         body=("ITLOS votes 18\u20133 against Argentina's bid; $2.1bn Sea Lion "
               "project goes ahead."),
         meta="Sat \u00b7 Reuters \u00b7 BBC", scene="falklands"),
    dict(num=10, tag="FINAL", cert="CONFIRMED",
         region="LATIN AM. \u00b7 MONTEVIDEO",
         headline="Palmeiras lift fourth Libertadores",
         body=("Beat Estudiantes 1\u20130; Sosa scores in the 52nd; 4th title, "
               "8th straight for Brazil."),
         meta="20:00 UTC kick-off \u00b7 Reuters \u00b7 FIFA", scene="palmeiras"),
    dict(num=11, tag="POLE", cert="CONFIRMED",
         region="MIDDLE EAST \u00b7 LUSAIL",
         headline="Russell on pole, Piastri wins Qatar Sprint",
         body=("Russell 1:21.695, Mercedes front row; Piastri wins "
               "Sprint ahead of Norris."),
         meta="Sat \u00b7 Formula1.com \u00b7 Reuters", scene="qatar"),
    dict(num=12, tag="UNITY OFFER", cert="CONFIRMED",
         region="MIDDLE EAST \u00b7 JERUSALEM",
         headline="Netanyahu offers Eisenkot first PM turn",
         body=("Rotation deal offered; Eisenkot to hold talks Sun; "
               "mandate runs to 6 Dec."),
         meta="Sat evening \u00b7 Reuters \u00b7 CNN", scene="netanyahu"),
    dict(num=13, tag="SEA RESCUE", cert="CONFIRMED",
         region="EUROPE \u00b7 CRETE, GREECE",
         headline="1,000 migrants reach Crete in a day",
         body=("~1,000 rescued in 12+ operations; 2 bodies found off "
               "Gavdos; sailed from Libya."),
         meta="Sat \u00b7 Reuters \u00b7 AP", scene="crete"),
]

# briefs 14-40: (num, one line, reported-single-source?)
BRIEFS = [
    (14, "Tiangong crew handover \u2014 first foreign astronaut returns \u00b7 Xinhua", False),
    (15, "South Africa buries Phumzile Mlambo-Ngcuka, 71 \u00b7 SAnews", False),
    (16, "Houthi missiles at Riyadh intercepted; targets claimed \u00b7 Reuters", False),
    (17, "Tbilisi marks 2nd anniversary of pro-EU protests \u00b7 AFP", False),
    (18, "Algeria holds local elections; turnout ~34% \u00b7 APS", False),
    (19, "MSF: 2 staff killed in Gaza clinic strike; IDF claim disputed \u00b7 Reuters", False),
    (20, "China flies 33 warplanes around Taiwan on vote day \u00b7 Reuters", False),
    (21, "Albania protests turn violent; 47 hurt on Independence Day \u00b7 Reuters", False),
    (22, "Man Utd humiliated 4\u20130 by Brentford at Old Trafford \u00b7 AP", False),
    (23, "Auburn upsets No. 6 Alabama 30\u201323 in Iron Bowl \u00b7 AP", False),
    (24, "Kuwait summons Iran envoy after drone strike \u00b7 TBS News \u2020", True),
    (25, "UK confirms DWP hit by deliberate cyberattack \u00b7 Reuters", False),
    (26, "CENTCOM calls Iranian naval claims a \u201cfabricated lie\u201d \u00b7 CNBC", False),
    (27, "Trump-linked WLFI token crashes ~50% in a day \u00b7 Reuters", False),
    (28, "M5.5 quake off New Zealand's North Island \u00b7 GEOFON \u2020", True),
    (29, "M4.5 quake off Peru \u00b7 particle.news \u2020", True),
    (30, "South Sudan extends voter registration to 5 Dec \u00b7 NEC", False),
    (31, "Real Madrid stunned 2\u20131 by Alav\u00e9s; Bellingham sent off \u00b7 Reuters", False),
    (32, "Bayern held 0\u20130 at Hamburg; Paderborn hit Schalke 8\u20131 \u00b7 AP", False),
    (33, "Thanksgiving storm cleanup: power restored in New Jersey \u00b7 PSE&G", False),
    (34, "Thousands rally in Ottawa to defend public health care \u00b7 GlobeNewswire", False),
    (35, "F2 Sprint: Stenshorne wins the 250th F2 race at Lusail \u00b7 FIA", False),
    (36, "MotoGP Valencia Sprint: Bezzecchi wins; M\u00e1rquez bike fire \u00b7 motogp.com", False),
    (37, "Serie A: Inter hit Genoa 4\u20130; Lazio stay unbeaten \u00b7 Reuters", False),
    (38, "NBA: Bucks stun Thunder 119\u2013111; Wizards fire Keefe \u00b7 Field Level Media", False),
    (39, "Atl\u00e9tico go 2nd in LaLiga; Rayo stun Betis \u00b7 AP", False),
    (40, "Chinese delegation wraps up three-day Cambodia visit \u00b7 AKP", False),
]

DATE_CHECK = ("Black Friday sales (Fri 27) \u00b7 China stocks soar (Fri 27) \u00b7 "
              "S&P France outlook cut (Fri 27) \u00b7 Pacific Archer strike (Thu 26) \u00b7 "
              "Macy's postponement decided (Wed 25) \u00b7 Spain votes (Sun 29) \u00b7 "
              "Qatar GP race (Sun 29) \u00b7 MotoGP farewell (Sun 29)")

SOURCES = ("Sources (28 Nov reports): AP, AFP, Reuters, USGS, Focus Taiwan, ABC, "
           "Guardian, Formula1.com, FIFA, Xinhua. \u2020 = single source (REPORTED). "
           "All art drawn; no photograph used.")

# ---------------------------------------------------------------- helpers
def wrap(d, text, fnt, max_w):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, fnt, max_w, fill=INK, leading=None, max_lines=None):
    """Draw wrapped text; return bottom y. Truncates with ellipsis if needed."""
    if leading is None:
        leading = int(fnt.size * 1.22)
    lines = wrap(d, text, fnt, max_w)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and d.textlength(lines[-1] + "\u2026", font=fnt) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + "\u2026"
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def chip(d, x, y, text, fnt, fill, fg=(255, 255, 255), pad_x=5, pad_y=2):
    """Rounded chip; returns right edge x."""
    tw = d.textlength(text, font=fnt)
    w = int(tw + 2 * pad_x)
    h = fnt.size + 2 * pad_y
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    d.text((x + pad_x, y + pad_y - 1), text, font=fnt, fill=fg)
    return x + w


def num_badge(d, cx, cy, n, r=11, fill=NAVY):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
              outline=(255, 255, 255), width=2)
    f = F(SANS_B, 13 if r >= 11 else 11)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((cx - tw / 2, cy - f.size / 2 - 1), t, font=f, fill=(255, 255, 255))


def vgrad(d, box, top, bot):
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / h
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def card_frame(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=CARD,
                        outline=LINE, width=1)

# ---------------------------------------------------------------- scenes
# Every scene is drawn flat-vector with Pillow primitives — no photos.
def _sky(d, x, y, w, h, top, bot):
    vgrad(d, (x, y, x + w, y + h), top, bot)


def _mountains(d, x, y, w, h, color, snow=True):
    pts = [(x, y + h), (x + w * 0.12, y + h * 0.25), (x + w * 0.28, y + h),
           (x + w * 0.45, y + h * 0.10), (x + w * 0.62, y + h),
           (x + w * 0.78, y + h * 0.30), (x + w, y + h)]
    d.polygon(pts, fill=color)
    if snow:
        for px, py, s in [(0.12, 0.25, 0.05), (0.45, 0.10, 0.05), (0.78, 0.30, 0.045)]:
            cx, cy = x + w * px, y + h * py
            d.polygon([(cx - w * s, cy + h * 0.10), (cx, cy - h * 0.06),
                       (cx + w * s, cy + h * 0.10)], fill=(245, 246, 248))


def scene_taipei(d, x, y, w, h):
    _sky(d, x, y, w, h, (168, 205, 226), (232, 241, 244))
    _mountains(d, x, y + h * 0.55, w, h * 0.45, (140, 165, 140), snow=False)
    # city blocks
    for bx, bw, bh in [(0.02, 0.10, 0.30), (0.14, 0.08, 0.22), (0.72, 0.09, 0.26),
                       (0.83, 0.11, 0.34), (0.60, 0.08, 0.18)]:
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                    fill=(90, 110, 125))
    # Taipei 101: tapered tiers
    cx = x + w * 0.50
    base = y + h
    tw = w * 0.085
    for i in range(7):
        ty = base - h * (0.42 + i * 0.075)
        th = h * 0.075
        ww = tw * (1 - i * 0.09)
        d.rectangle([cx - ww, ty, cx + ww, ty + th], fill=(47, 111, 106))
        d.rectangle([cx - ww, ty, cx + ww, ty + 2], fill=(90, 160, 152))
    d.polygon([(cx - 3, base - h * 0.97), (cx + 3, base - h * 0.97),
               (cx, base - h * 1.0)], fill=(47, 111, 106))
    d.line([(cx, base - h * 0.97), (cx, base - h * 1.02)], fill=(47, 111, 106), width=2)
    # ballot box, foreground left
    bx, by, bw, bh = x + w * 0.06, y + h * 0.72, w * 0.16, h * 0.24
    d.rectangle([bx, by, bx + bw, by + bh], fill=(255, 255, 255),
                outline=(120, 120, 120), width=1)
    d.rectangle([bx + bw * 0.2, by + 3, bx + bw * 0.8, by + 6], fill=RED)
    d.line([(bx + bw * 0.25, by + bh * 0.55), (bx + bw * 0.45, by + bh * 0.8),
            (bx + bw * 0.8, by + bh * 0.25)], fill=RED, width=3)


def scene_victoria(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 222, 190), (250, 244, 228))
    # parliament: cream block, columns, dome
    bx, by, bw, bh = x + w * 0.10, y + h * 0.30, w * 0.80, h * 0.62
    d.rectangle([bx, by, bx + bw, by + bh], fill=(232, 220, 196))
    d.rectangle([bx, by, bx + bw, by + h * 0.06], fill=(200, 184, 150))
    for i in range(6):
        cx = bx + bw * (0.08 + i * 0.168)
        d.rectangle([cx, by + h * 0.06, cx + w * 0.035, by + bh - h * 0.10],
                    fill=(248, 242, 226))
    d.rectangle([bx, by + bh - h * 0.10, bx + bw, by + bh], fill=(200, 184, 150))
    cx = x + w * 0.5
    d.pieslice([cx - w * 0.13, by - h * 0.26, cx + w * 0.13, by + h * 0.02],
               180, 360, fill=(176, 158, 120))
    d.line([(cx, by - h * 0.26), (cx, by - h * 0.33)], fill=(120, 100, 70), width=2)
    # flags
    for fx, fc in [(0.16, RED), (0.84, (31, 90, 160))]:
        d.line([(x + w * fx, by - h * 0.05), (x + w * fx, by - h * 0.22)],
               fill=(90, 80, 60), width=2)
        d.polygon([(x + w * fx, by - h * 0.22), (x + w * fx + w * 0.09, by - h * 0.18),
                   (x + w * fx, by - h * 0.14)], fill=fc)


def scene_kunar(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 214, 224), (238, 236, 228))
    _mountains(d, x, y + h * 0.30, w, h * 0.55, (120, 132, 150))
    # school
    bx, by, bw, bh = x + w * 0.30, y + h * 0.55, w * 0.42, h * 0.34
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 248, 240),
                outline=(150, 140, 120), width=1)
    d.polygon([(bx - w * 0.03, by), (bx + bw / 2, by - h * 0.14),
               (bx + bw + w * 0.03, by)], fill=(70, 110, 160))
    for i in range(3):
        d.rectangle([bx + bw * (0.12 + i * 0.30), by + bh * 0.25,
                     bx + bw * (0.12 + i * 0.30) + w * 0.10, by + bh * 0.55],
                    fill=(120, 160, 190))
    d.rectangle([bx + bw * 0.45, by + bh * 0.60, bx + bw * 0.57, by + bh],
                fill=(120, 90, 60))
    # smoke plume
    sx = x + w * 0.78
    for i, (r, a) in enumerate([(10, 170), (14, 160), (18, 150), (22, 140)]):
        d.ellipse([sx - r, y + h * 0.55 - i * h * 0.13 - r,
                   sx + r, y + h * 0.55 - i * h * 0.13 + r], fill=(a, a, a))


def scene_drones(d, x, y, w, h):
    _sky(d, x, y, w, h, (18, 28, 52), (48, 58, 92))
    # city silhouette with lit windows
    for bx, bw, bh in [(0.0, 0.14, 0.30), (0.15, 0.10, 0.42), (0.26, 0.12, 0.26),
                       (0.55, 0.12, 0.36), (0.68, 0.10, 0.24), (0.80, 0.14, 0.40)]:
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                    fill=(12, 16, 30))
        for wy in range(2):
            for wx in range(2):
                d.rectangle([x + w * (bx + 0.03 + wx * 0.05),
                             y + h - h * bh + 4 + wy * 8,
                             x + w * (bx + 0.03 + wx * 0.05) + 3,
                             y + h - h * bh + 7 + wy * 8], fill=(255, 210, 90))
    # explosion glow
    ex, ey = x + w * 0.72, y + h * 0.62
    for r, c in [(18, (255, 150, 40)), (12, (255, 190, 70)), (7, (255, 230, 140))]:
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=c)
    # drones: small white deltas with trails
    for dx, dy, s in [(0.15, 0.25, 1), (0.35, 0.15, 1), (0.55, 0.30, 1),
                      (0.80, 0.18, 1), (0.25, 0.45, 0.8)]:
        px, py = x + w * dx, y + h * dy
        d.line([(px - 14, py + 6), (px, py)], fill=(200, 210, 230), width=1)
        d.polygon([(px, py - 4), (px - 7, py + 4), (px + 7, py + 4)],
                  fill=(230, 235, 245))


def scene_myanmar(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 200, 150), (250, 232, 200))
    _mountains(d, x, y + h * 0.45, w, h * 0.40, (110, 140, 100), snow=False)
    # wedding pavilion
    px, py, pw = x + w * 0.08, y + h * 0.55, w * 0.40
    d.polygon([(px, py), (px + pw / 2, py - h * 0.22), (px + pw, py)],
              fill=(200, 60, 50))
    d.rectangle([px, py, px + pw, py + h * 0.30], fill=(245, 235, 210))
    d.rectangle([px + pw * 0.42, py + h * 0.10, px + pw * 0.58, py + h * 0.30],
                fill=(120, 80, 50))
    # market stalls
    for sx, c in [(0.58, (40, 120, 90)), (0.78, (200, 140, 40))]:
        d.polygon([(x + w * sx, y + h * 0.62), (x + w * (sx + 0.18), y + h * 0.62),
                   (x + w * (sx + 0.15), y + h * 0.50),
                   (x + w * (sx + 0.03), y + h * 0.50)], fill=c)
        d.rectangle([x + w * sx, y + h * 0.62, x + w * (sx + 0.18), y + h * 0.85],
                    fill=(120, 90, 60))
    # jet silhouette
    jx, jy = x + w * 0.62, y + h * 0.18
    d.polygon([(jx, jy), (jx + w * 0.16, jy + 3), (jx + w * 0.05, jy + 6),
               (jx - w * 0.02, jy + 5)], fill=(60, 60, 70))
    d.line([(jx - w * 0.10, jy + 8), (jx, jy + 3)], fill=(180, 180, 180), width=1)


def scene_macys(d, x, y, w, h):
    _sky(d, x, y, w, h, (170, 205, 230), (235, 242, 246))
    # buildings both sides
    for bx, bw, bh, c in [(0.0, 0.14, 0.55, (110, 125, 140)),
                          (0.86, 0.14, 0.62, (100, 115, 132))]:
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h], fill=c)
    # balloons
    for bx, by, r, c in [(0.30, 0.30, 0.13, (200, 60, 50)),
                         (0.52, 0.22, 0.11, (50, 110, 180)),
                         (0.70, 0.34, 0.09, (230, 180, 40))]:
        cx, cy, rr = x + w * bx, y + h * by, w * r
        d.ellipse([cx - rr, cy - rr * 0.9, cx + rr, cy + rr * 0.9], fill=c)
        d.line([(cx, cy + rr * 0.9), (cx - 4, y + h * 0.85)], fill=(100, 100, 100), width=1)
    # crowd dots
    for i in range(14):
        cx = x + w * (0.08 + i * 0.062)
        d.ellipse([cx - 3, y + h * 0.90 - 3, cx + 3, y + h * 0.90 + 3],
                  fill=((60, 90, 140), (180, 60, 50), (40, 120, 80))[i % 3])
    # confetti
    for cx, cy, c in [(0.22, 0.55, RED), (0.42, 0.62, GOLD), (0.62, 0.58, (50, 110, 180)),
                      (0.82, 0.52, RED), (0.34, 0.72, (40, 120, 80))]:
        d.rectangle([x + w * cx, y + h * cy, x + w * cx + 4, y + h * cy + 2], fill=c)


def scene_laquake(d, x, y, w, h):
    _sky(d, x, y, w, h, (214, 226, 235), (240, 240, 236))
    for bx, bw, bh in [(0.02, 0.12, 0.45), (0.16, 0.10, 0.60), (0.28, 0.13, 0.38),
                       (0.70, 0.12, 0.52), (0.84, 0.13, 0.42)]:
        d.rectangle([x + w * bx, y + h * 0.72 - h * bh, x + w * (bx + bw), y + h * 0.72],
                    fill=(70, 85, 105))
    # seismograph strip
    d.rectangle([x + w * 0.05, y + h * 0.30, x + w * 0.95, y + h * 0.55],
                fill=(255, 255, 255), outline=(150, 150, 150), width=1)
    pts = []
    import math
    for i in range(46):
        px = x + w * (0.07 + i * 0.019)
        py = y + h * 0.425 + math.sin(i * 1.1) * h * 0.07 * (1 if i % 7 else 2.2)
        pts.append((px, py))
    d.line(pts, fill=RED, width=2)
    # cracked ground
    d.line([(x + w * 0.45, y + h * 0.72), (x + w * 0.52, y + h * 0.85),
            (x + w * 0.47, y + h), (x + w * 0.60, y + h * 0.80)],
           fill=(60, 50, 40), width=2)


def scene_kamchatka(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 165, 185), (220, 225, 230))
    # volcano cone
    vx = x + w * 0.5
    d.polygon([(vx - w * 0.42, y + h), (vx, y + h * 0.18), (vx + w * 0.42, y + h)],
              fill=(90, 95, 105))
    d.polygon([(vx - w * 0.10, y + h * 0.30), (vx, y + h * 0.18),
               (vx + w * 0.10, y + h * 0.30), (vx + w * 0.05, y + h * 0.38),
               (vx - w * 0.05, y + h * 0.38)], fill=(245, 246, 248))
    # smoke
    for i, r in enumerate([8, 12, 16]):
        d.ellipse([vx - r, y + h * 0.16 - i * 8 - r, vx + r, y + h * 0.16 - i * 8 + r],
                  fill=(150, 150, 150))
    # snow peaks sides
    d.polygon([(x, y + h), (x + w * 0.12, y + h * 0.55), (x + w * 0.26, y + h)],
              fill=(120, 130, 145))
    d.polygon([(x + w, y + h), (x + w * 0.88, y + h * 0.60), (x + w * 0.74, y + h)],
              fill=(120, 130, 145))


def scene_falklands(d, x, y, w, h):
    _sky(d, x, y, w, h, (120, 170, 205), (190, 215, 230))
    # sea
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(40, 110, 160))
    for i in range(4):
        wy = y + h * (0.62 + i * 0.10)
        d.arc([x + w * 0.05, wy - 4, x + w * 0.35, wy + 4], 180, 360,
              fill=(220, 235, 245), width=2)
        d.arc([x + w * 0.55, wy - 4, x + w * 0.95, wy + 4], 180, 360,
              fill=(220, 235, 245), width=2)
    # oil platform
    px, py = x + w * 0.55, y + h * 0.30
    d.rectangle([px, py, px + w * 0.30, py + h * 0.10], fill=(60, 65, 75))
    d.line([(px + w * 0.05, py + h * 0.10), (px + w * 0.02, y + h * 0.62)],
           fill=(60, 65, 75), width=3)
    d.line([(px + w * 0.25, py + h * 0.10), (px + w * 0.28, y + h * 0.62)],
           fill=(60, 65, 75), width=3)
    d.polygon([(px + w * 0.10, py), (px + w * 0.14, py - h * 0.16),
               (px + w * 0.18, py)], fill=(60, 65, 75))
    # scales of justice
    sx, sy = x + w * 0.16, y + h * 0.30
    d.line([(sx, sy), (sx, sy + h * 0.28)], fill=(200, 160, 40), width=2)
    d.line([(sx - w * 0.09, sy + 2), (sx + w * 0.09, sy + 2)], fill=(200, 160, 40), width=2)
    d.arc([sx - w * 0.09, sy + h * 0.02, sx - w * 0.01, sy + h * 0.14], 0, 180,
          fill=(200, 160, 40), width=2)
    d.arc([sx + w * 0.01, sy + h * 0.02, sx + w * 0.09, sy + h * 0.14], 0, 180,
          fill=(200, 160, 40), width=2)


def scene_palmeiras(d, x, y, w, h):
    _sky(d, x, y, w, h, (40, 90, 60), (70, 130, 85))
    # stands
    d.rectangle([x, y + h * 0.42, x + w, y + h * 0.62], fill=(30, 60, 45))
    for i in range(22):
        cx = x + w * (0.04 + i * 0.044)
        d.ellipse([cx - 2, y + h * 0.50 - 2, cx + 2, y + h * 0.50 + 2],
                  fill=((255, 255, 255), (230, 200, 60), (200, 60, 50))[i % 3])
    # pitch
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(60, 140, 70))
    d.ellipse([x + w * 0.30, y + h * 0.66, x + w * 0.70, y + h * 0.98],
              outline=(255, 255, 255), width=2)
    # trophy
    tx, ty = x + w * 0.50, y + h * 0.28
    d.polygon([(tx - w * 0.07, ty), (tx + w * 0.07, ty), (tx + w * 0.04, ty + h * 0.14),
               (tx - w * 0.04, ty + h * 0.14)], fill=(230, 190, 60))
    d.arc([tx - w * 0.11, ty, tx - w * 0.03, ty + h * 0.08], 90, 270,
          fill=(230, 190, 60), width=3)
    d.arc([tx + w * 0.03, ty, tx + w * 0.11, ty + h * 0.08], 270, 90,
          fill=(230, 190, 60), width=3)
    d.rectangle([tx - w * 0.05, ty + h * 0.14, tx + w * 0.05, ty + h * 0.18],
                fill=(200, 160, 40))
    # ball
    bx, by = x + w * 0.78, y + h * 0.82
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(255, 255, 255),
              outline=(40, 40, 40), width=1)
    d.polygon([(bx, by - 3), (bx + 3, by + 1), (bx, by + 4), (bx - 3, by + 1)],
              fill=(40, 40, 40))


def scene_qatar(d, x, y, w, h):
    _sky(d, x, y, w, h, (20, 30, 60), (70, 80, 120))
    # floodlights
    for fx in [0.15, 0.85]:
        d.line([(x + w * fx, y + h * 0.15), (x + w * fx, y + h * 0.45)],
               fill=(180, 180, 180), width=2)
        d.ellipse([x + w * fx - 6, y + h * 0.12 - 4, x + w * fx + 6, y + h * 0.12 + 4],
                  fill=(255, 240, 180))
    # track band
    d.polygon([(x, y + h * 0.62), (x + w, y + h * 0.52), (x + w, y + h * 0.78),
               (x, y + h * 0.88)], fill=(70, 72, 80))
    d.line([(x, y + h * 0.75), (x + w, y + h * 0.65)], fill=(255, 255, 255), width=2)
    # race car
    cx, cy = x + w * 0.45, y + h * 0.60
    d.polygon([(cx - w * 0.22, cy + 6), (cx - w * 0.16, cy - 4), (cx + w * 0.05, cy - 6),
               (cx + w * 0.20, cy - 2), (cx + w * 0.22, cy + 6)], fill=(200, 40, 40))
    for wx in [-0.13, 0.13]:
        d.ellipse([cx + w * wx - 6, cy + 3, cx + w * wx + 6, cy + 13], fill=(20, 20, 20))
    # checkered flag
    fx, fy = x + w * 0.80, y + h * 0.30
    d.line([(fx, fy), (fx, fy + h * 0.22)], fill=(220, 220, 220), width=2)
    for i in range(3):
        for j in range(2):
            c = (20, 20, 20) if (i + j) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + i * 6, fy + j * 6, fx + i * 6 + 6, fy + j * 6 + 6], fill=c)


def scene_netanyahu(d, x, y, w, h):
    _sky(d, x, y, w, h, (235, 225, 200), (248, 242, 228))
    bx, by, bw, bh = x + w * 0.12, y + h * 0.34, w * 0.76, h * 0.58
    d.rectangle([bx, by, bx + bw, by + bh], fill=(228, 216, 190))
    d.rectangle([bx, by, bx + bw, by + h * 0.05], fill=(196, 178, 140))
    for i in range(5):
        cx = bx + bw * (0.10 + i * 0.20)
        d.rectangle([cx, by + h * 0.05, cx + w * 0.04, by + bh - h * 0.08],
                    fill=(246, 240, 222))
    cx = x + w * 0.5
    d.pieslice([cx - w * 0.12, by - h * 0.22, cx + w * 0.12, by + h * 0.02],
               180, 360, fill=(170, 150, 110))
    # two podiums
    for px, c in [(0.30, (31, 90, 160)), (0.62, (40, 120, 90))]:
        d.rectangle([x + w * px, y + h * 0.78, x + w * (px + 0.10), y + h * 0.94],
                    fill=c)
        d.ellipse([x + w * (px + 0.03), y + h * 0.70, x + w * (px + 0.07), y + h * 0.78],
                  fill=(220, 190, 150))


def scene_crete(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 195, 225), (215, 232, 240))
    d.rectangle([x, y + h * 0.50, x + w, y + h], fill=(35, 105, 155))
    for i in range(3):
        wy = y + h * (0.60 + i * 0.12)
        d.arc([x + w * 0.06, wy - 4, x + w * 0.40, wy + 4], 180, 360,
              fill=(215, 235, 245), width=2)
        d.arc([x + w * 0.55, wy - 4, x + w * 0.92, wy + 4], 180, 360,
              fill=(215, 235, 245), width=2)
    # rescue boat
    bx, by = x + w * 0.30, y + h * 0.42
    d.polygon([(bx, by), (bx + w * 0.34, by), (bx + w * 0.28, by + h * 0.16),
               (bx + w * 0.06, by + h * 0.16)], fill=(230, 110, 40))
    d.rectangle([bx + w * 0.10, by - h * 0.14, bx + w * 0.20, by], fill=(255, 255, 255))
    # life ring
    rx, ry = x + w * 0.76, y + h * 0.68
    d.ellipse([rx - 11, ry - 11, rx + 11, ry + 11], fill=(255, 255, 255))
    d.ellipse([rx - 11, ry - 11, rx + 11, ry + 11], outline=(230, 110, 40), width=4)
    d.ellipse([rx - 5, ry - 5, rx + 5, ry + 5], fill=(35, 105, 155))


SCENES = {"taipei": scene_taipei, "victoria": scene_victoria, "kunar": scene_kunar,
          "drones": scene_drones, "myanmar": scene_myanmar, "macys": scene_macys,
          "laquake": scene_laquake, "kamchatka": scene_kamchatka,
          "falklands": scene_falklands, "palmeiras": scene_palmeiras,
          "qatar": scene_qatar, "netanyahu": scene_netanyahu, "crete": scene_crete}

# ---------------------------------------------------------------- world map
CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 66),
           (-75, 62), (-65, 60), (-55, 47), (-65, 44), (-75, 35), (-80, 26),
           (-85, 20), (-90, 15), (-95, 17), (-105, 20), (-115, 28), (-125, 40),
           (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    "SA": [(-80, 10), (-75, 5), (-80, -3), (-80, -10), (-70, -18), (-70, -30),
           (-65, -40), (-68, -52), (-65, -55), (-55, -35), (-48, -28), (-40, -20),
           (-35, -8), (-45, -3), (-50, 0), (-60, 5), (-70, 10)],
    "AF": [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
           (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (32, -28), (20, -35),
           (15, -30), (12, -18), (8, -2), (9, 4), (-8, 4), (-15, 10)],
    "EU": [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
           (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (25, 65),
           (20, 70), (15, 70), (10, 62), (5, 60), (0, 55), (-5, 50)],
    "AS": [(30, 62), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76), (130, 72),
           (150, 70), (170, 66), (178, 64), (162, 60), (158, 52), (142, 50),
           (140, 40), (135, 35), (127, 33), (122, 30), (120, 22), (110, 20),
           (105, 10), (100, 8), (97, 15), (92, 20), (88, 22), (80, 15), (76, 8),
           (72, 20), (66, 25), (60, 25), (55, 27), (50, 29), (48, 30), (44, 29),
           (40, 31), (36, 36), (30, 36)],
    "OC": [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
           (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
           (150, -22), (146, -19), (142, -15), (142, -11), (136, -12), (132, -12),
           (130, -13), (126, -14), (122, -17), (118, -20)],
}
# story pins: (lon, lat) — nudge (dlon, dlat) for close pairs (Crete/Jerusalem)
PINS = [(121, 25, 0, 0), (71, 34.5, 0, 0), (37.6, 55.8, 0, 0), (145, -37.8, 0, 0),
        (25, 35.2, -4, 4), (97, 19.8, 0, 0), (35.2, 31.8, 4, -3),
        (-118.2, 34, 0, 0), (158.6, 53, 0, 0), (-59, -51.7, 0, 0),
        (-56.2, -34.9, 0, 0), (51.5, 25.4, 0, 0)]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    def proj(lon, lat):
        px = x + (lon + 180) / 360 * w
        py = y + (85 - lat) / 145 * h
        return (px, py)
    for pts in CONTINENTS.values():
        d.polygon([proj(lo, la) for lo, la in pts], fill=(196, 182, 150),
                  outline=(150, 132, 100))
    # orbit + satellite for Tiangong (story 13), kept inside the box
    d.arc([x + w * 0.45, y - h * 0.12, x + w * 0.98, y + h * 0.42], 200, 330,
          fill=(90, 90, 110), width=1)
    sx, sy = x + w * 0.80, y + h * 0.10
    d.rectangle([sx - 5, sy - 2, sx + 5, sy + 2], fill=(90, 90, 110))
    d.line([(sx - 9, sy), (sx - 5, sy)], fill=(90, 90, 110), width=2)
    d.line([(sx + 5, sy), (sx + 9, sy)], fill=(90, 90, 110), width=2)
    f = F(SANS_B, 9)
    lab = "13 orbit"
    lw = d.textlength(lab, font=f)
    d.text((min(sx - lw / 2, x + w - lw - 2), sy + 6), lab, font=f,
           fill=(90, 90, 110))
    for i, (lo, la, dlo, dla) in enumerate(PINS, start=1):
        px, py = proj(lo + dlo, la + dla)
        tx, ty = proj(lo, la)
        if (dlo, dla) != (0, 0):
            d.line([(tx, ty), (px, py)], fill=RED, width=1)
            d.ellipse([tx - 1.5, ty - 1.5, tx + 1.5, ty + 1.5], fill=RED)
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(i)
        tw = d.textlength(t, font=f)
        d.text((px - tw / 2, py - 5), t, font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- layout
def draw_topbar(d, y=0, h=24):
    d.rectangle([0, y, W, y + h], fill=NAVY)
    f1 = F(SANS_B, 13)
    d.text((M, y + 5), "THE WORLD IN ONE DAY", font=f1, fill=(255, 255, 255))
    f2 = F(SANS_B, 10)
    tw = d.textlength(TOPLINE, font=f2)
    d.text((W - M - tw, y + 7), TOPLINE, font=f2, fill=GOLD)
    return y + h


def draw_masthead(d, y=24, h=70):
    f1 = F(SERIF, 44)
    t = "Saturday 28 November 2026"
    tw = d.textlength(t, font=f1)
    d.text(((W - tw) / 2, y + 2), t, font=f1, fill=INK)
    f2 = F(SERIF_IT, 14)
    tw2 = d.textlength(DECK, font=f2)
    d.text(((W - tw2) / 2, y + 50), DECK, font=f2, fill=RED)
    d.line([(M, y + h - 1), (W - M, y + h - 1)], fill=LINE, width=1)
    return y + h


def draw_chips(d, y, h=22):
    n = len(REGIONS)
    gap = 4
    cw = (CW - gap * (n - 1)) / n
    f = F(SANS_B, 9)
    for i, (name, cnt) in enumerate(REGIONS):
        x = M + i * (cw + gap)
        d.rounded_rectangle([x, y, x + cw, y + h], radius=4,
                            fill=REGION_COLORS[name])
        t = f"{name} {cnt}"
        tw = d.textlength(t, font=f)
        d.text((x + (cw - tw) / 2, y + 5), t, font=f, fill=(255, 255, 255))
    return y + h


def draw_timeline(d, y, h=22):
    d.rectangle([M, y, W - M, y + h], fill=NAVY2)
    f1 = F(SANS_B, 10)
    f2 = F(SANS, 10)
    x = M + 8
    lab = "SATURDAY IN UTC"
    d.text((x, y + 5), lab, font=f1, fill=GOLD)
    x += d.textlength(lab, font=f1) + 14
    for tm, ev in TIMELINE:
        d.text((x, y + 5), tm, font=f1, fill=GOLD)
        x += d.textlength(tm, font=f1) + 4
        d.text((x, y + 5), ev, font=f2, fill=(255, 255, 255))
        x += d.textlength(ev, font=f2) + 16
    return y + h


def draw_hero(d, hero, x, y, w, h):
    card_frame(d, x, y, w, h)
    sh = 102  # scene height
    SCENES[hero["scene"]](d, x + 1, y + 1, w - 2, sh)
    num_badge(d, x + 16, y + 16, hero["num"], r=11)
    ftag = F(SANS_B, 9)
    tw = d.textlength(hero["tag"], font=ftag)
    tx = x + w - tw - 14
    d.rounded_rectangle([tx - 4, y + 8, tx + tw + 4, y + 8 + 15], radius=3, fill=RED)
    d.text((tx, y + 10), hero["tag"], font=ftag, fill=(255, 255, 255))
    fcert = F(SANS_B, 8)
    c = hero["cert"]
    cw = d.textlength(c, font=fcert) + 10
    d.rounded_rectangle([x + w - cw - 6, y + sh - 18, x + w - 6, y + sh - 3],
                        radius=3, fill=CERT[c])
    d.text((x + w - cw - 1, y + sh - 17), c, font=fcert, fill=(255, 255, 255))
    # region line
    fr = F(SANS_B, 9)
    d.text((x + 8, y + sh + 6), hero["region"], font=fr, fill=RED)
    # headline
    fh = F(SANS_B, 17)
    yy = text_block(d, x + 8, y + sh + 18, hero["headline"], fh, w - 16,
                    leading=19, max_lines=2)
    # seat bar for Taiwan
    if hero["seats"]:
        kmt, dpp, ind = hero["seats"]
        by = yy + 3
        bw = w - 16
        cell = bw / 22
        xx = x + 8
        for i, col in enumerate([(31, 90, 160)] * kmt + [(27, 120, 60)] * dpp
                                + [(140, 134, 124)] * ind):
            d.rectangle([xx + i * cell, by, xx + (i + 1) * cell - 1, by + 9], fill=col)
        fl = F(SANS_B, 8)
        d.text((x + 8, by + 11), "KMT 11", font=fl, fill=(31, 90, 160))
        rt = "DPP 10  (5 in 2022)"
        rtw = d.textlength(rt, font=fl)
        d.text((x + w - 8 - rtw, by + 11), rt, font=fl, fill=(27, 120, 60))
        yy = by + 22
    # body
    fb = F(SANS, 11)
    text_block(d, x + 8, yy + 2, hero["body"], fb, w - 16, leading=13,
               max_lines=2 if hero["seats"] else 3)
    # meta
    fm = F(SANS, 9)
    d.text((x + 8, y + h - 15), hero["meta"], font=fm, fill=GRAY)
    return y + h


def draw_card(d, card, x, y, w, h):
    card_frame(d, x, y, w, h)
    sh = 66  # scene height
    SCENES[card["scene"]](d, x + 1, y + 1, w - 2, sh)
    num_badge(d, x + 14, y + 14, card["num"], r=10)
    ftag = F(SANS_B, 8)
    tw = d.textlength(card["tag"], font=ftag)
    tx = x + w - tw - 12
    d.rounded_rectangle([tx - 4, y + 7, tx + tw + 4, y + 7 + 13], radius=3, fill=NAVY)
    d.text((tx, y + 8), card["tag"], font=ftag, fill=(255, 255, 255))
    fcert = F(SANS_B, 7)
    c = card["cert"]
    cw = d.textlength(c, font=fcert) + 8
    d.rounded_rectangle([x + w - cw - 5, y + sh - 15, x + w - 5, y + sh - 3],
                        radius=3, fill=CERT[c])
    d.text((x + w - cw - 1, y + sh - 14), c, font=fcert, fill=(255, 255, 255))
    fr = F(SANS_B, 8)
    d.text((x + 7, y + sh + 5), card["region"], font=fr, fill=RED)
    fh = F(SANS_B, 12)
    yy = text_block(d, x + 7, y + sh + 17, card["headline"], fh, w - 14,
                    leading=14, max_lines=2)
    fb = F(SANS, 10)
    text_block(d, x + 7, yy + 1, card["body"], fb, w - 14, leading=12,
               max_lines=3)
    fm = F(SANS, 8)
    d.text((x + 7, y + h - 13), card["meta"], font=fm, fill=GRAY)
    return y + h


def draw_also(d, y, h):
    d.rectangle([M, y, W - M, y + h], fill=CARD, outline=LINE, width=1)
    fh = F(SANS_B, 11)
    d.text((M + 8, y + 4), "ALSO ON SATURDAY 28 NOVEMBER \u2014 27 MORE STORIES, EACH WITH ITS SOURCE",
           font=fh, fill=INK)
    d.line([(M, y + 19), (W - M, y + 19)], fill=LINE, width=1)
    # briefs: 2 columns x 14 rows
    map_w = 252
    brief_w = CW - map_w - 8
    col_w = (brief_w - 8) / 2
    fb = F(SANS, 9)
    fn = F(SANS_B, 9)
    top = y + 22
    lead = 11
    for i, (num, text, _rep) in enumerate(BRIEFS):
        col = 0 if i < 14 else 1
        row = i if i < 14 else i - 14
        bx = M + 8 + col * (col_w + 8)
        by = top + row * lead
        d.text((bx, by), f"{num}", font=fn, fill=RED)
        d.text((bx + 20, by), text, font=fb, fill=INK)
    # map
    mx = W - M - map_w
    fm = F(SANS_B, 10)
    mt = "WHERE IT HAPPENED \u2014 pins = story no."
    d.text((mx, top - 16), mt, font=fm, fill=NAVY)
    draw_map(d, mx, top - 2, map_w, h - 40)
    d.text((mx, y + h - 14), "Stylised map \u2014 positions simplified; 13 = Tiangong, in orbit.",
           font=F(SANS_I, 8), fill=GRAY)
    return y + h


def draw_datecheck(d, y, h):
    d.rounded_rectangle([M, y, W - M, y + h], radius=4, outline=RED, width=2)
    f1 = F(SANS_B, 10)
    lab = "DATE CHECK"
    lw = d.textlength(lab, font=f1) + 10
    d.rectangle([M + 6, y + 6, M + 6 + lw, y + 6 + 15], fill=RED)
    d.text((M + 11, y + 8), lab, font=f1, fill=(255, 255, 255))
    f2 = F(SANS, 10)
    tx = M + 6 + lw + 8
    text_block(d, tx, y + 5, "Other days' news, left out: " + DATE_CHECK,
               f2, W - M - tx - 8, leading=13, max_lines=2)
    return y + h


def draw_footer(d, y, h):
    f1 = F(SANS_B, 9)
    f2 = F(SANS, 9)
    x = M
    for cert, desc in [("OFFICIAL", "an authority's word"),
                       ("CONFIRMED", "2+ outlets"),
                       ("REPORTED", "one outlet"),
                       ("CLAIM", "one side, unverified"),
                       ("DISPUTED", "contested")]:
        x = chip(d, x, y + 1, cert, f1, CERT[cert], pad_x=4, pad_y=1) + 3
        d.text((x, y + 2), desc, font=f2, fill=GRAY)
        x += d.textlength(desc, font=f2) + 10
    d.text((M, y + 16), SOURCES, font=F(SANS, 8), fill=GRAY)
    return y + h


def build(path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = draw_topbar(d)                       # 0-24
    y = draw_masthead(d, y + 0, 70)          # 24-94
    y = draw_chips(d, y + 6, 22)             # 100-122
    y = draw_timeline(d, y + 6, 22)          # 128-150
    # heroes triptych
    y += 6
    hw = (CW - 16) / 3
    for i, hero in enumerate(HEROES):
        draw_hero(d, hero, M + i * (hw + 8), y, hw, 234)
    y += 234 + 6
    # card rows: 5 per row
    cw5 = (CW - 32) / 5
    for r in range(2):
        for i in range(5):
            draw_card(d, CARDS[r * 5 + i], M + i * (cw5 + 8), y, cw5, 174)
        y += 174 + 6
    # ALSO ON + map
    y = draw_also(d, y, 184)
    y = draw_datecheck(d, y + 6, 42)
    y = draw_footer(d, y + 6, 30)
    assert y <= H, f"layout overflow: bottom={y} > {H}"
    img.save(path, format="PNG", optimize=True)
    return os.path.getsize(path)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    size = build(out)
    print(f"entry.png: {size} bytes ({size / 1024:.1f} KiB)")
    print("OK" if size <= 1048576 else "TOO BIG (>1 MiB)")
