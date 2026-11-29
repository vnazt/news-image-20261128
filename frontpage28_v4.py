#!/usr/bin/env python3
"""frontpage28_v4.py — "The Day in Numbers" (1024x1024), news-image-20261128.

A NEW frame, not a polish of v3. Same 40 verified stories from
~/workspace/makefun/newsimg28/dossier.md (3 heroes + 10 cards + 27 briefs,
11 regions, 20 fields), same proven format (kicker + counts, serif masthead,
red italic deck, region chips, UTC strip, DATE CHECK, HOW SURE legend,
sources line) — but a genuinely different composition:

  * Dominant big-number stat strip directly under the deck (6 key figures).
  * Number-led heroes: hero 1 (Taiwan) is WIDE with a 22-seat bar chart +
    Chiang/Shen vote bars; heroes 2/3 are horizontal strips whose scenes
    carry a black caption bar with the big number ("12 YRS",
    "10 DEAD, 110 HURT"); every hero has a WHY IT MATTERS line.
  * Map is LARGE at top-right (same width as a v3 hero) with a clear
    3-column numbered legend below it — fully separated from DATE CHECK.
  * Richer drawn hero scenes (Taipei 101 as a glass tower with window
    grid + skyline + planes + ballot box; Victoria parliament with dome,
    columns, windows, steps, flag; Kunar school + ambulance + smoke).

v3's defects fixed here: the DATE CHECK box overlapped the map caption
(crop v3-map-check.png); no stat strip; text-only heroes; small cramped
map; no WHY IT MATTERS. Breadth is NOT the gap (40 stories / 11 regions /
20 fields already match the top entries), so no stories were added.

Facts: ONLY the dossier. Stat strip figures, bar-chart values and every
headline/body figure are dossier figures (Chiang 53.7% vs Shen 45.7% and
the 22-seat split are as specified for this build). "49+" not ">=49";
"1,246" with a comma; no ambiguous glyphs.

Field taxonomy (20, counted from the dossier, distinct fields across the
40 stories): Elections, Politics, War, Disaster, Earthquake, Weather,
Culture, Courts, Football, Motorsport, American football, Basketball,
Migration, Space, Protest, Military, Diplomacy, Cyber, Crypto, Health.

Card scenes, map continents/pins, region chips, UTC events, briefs,
DATE CHECK and sources line are reused from frontpage28_v3 (same 40
stories); the layout, stat strip, hero designs and hero scenes are new.
No network, deterministic output.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import frontpage28_v3 as v3
from frontpage28_v3 import (
    F, SERIF_B, SERIF_I, SANS_B, SANS, fit, wrap, sky,
    PAPER, NAVY, INK, MUTED, RED, CARD_BG, CARD_BORDER,
    REGIONS, UTC_EVENTS, BADGE, CARDS, BRIEFS, DATE_CHECK, SOURCES_LINE,
)

W, H = 1024, 1024

# ---------------------------------------------------------------- data
# Six key figures for the stat strip (dossier figures only).
STAT_STRIP = [
    ("53.7%", "KMT's vote in Taipei"),
    ("110", "hurt in Kunar blast"),
    ("1,246", "drones: Russia's claim"),
    ("12 yrs", "of Labor end, Victoria"),
    ("18\u20133", "sea tribunal ruling"),
    ("100th", "Macy's parade, NYC"),
]

HERO1 = dict(
    badge="CONFIRMED",
    place="EAST ASIA \u00b7 TAIPEI, TAIWAN",
    headline="KMT keeps Taipei and 11 posts; DPP doubles to 10",
    chart_sub="22 CITIES AND COUNTIES \u00b7 UNOFFICIAL COUNT",
    seats=[("KMT", 11, (37, 99, 235)), ("IND.", 1, (150, 150, 150)),
           ("DPP", 10, (5, 150, 105))],
    seats_note="KMT 11 \u00b7 Indep. 1 \u00b7 DPP 10 (5 in 2022)",
    votes=[("Chiang, KMT", 53.7, (37, 99, 235)),
           ("Shen", 45.7, (5, 150, 105))],
    body="Nuclear vote passes, 62.0% yes. DPP takes Taichung, ending 8 years of KMT rule.",
    why="Three verdicts in one day \u2014 map redrawn, opposition doubled, energy policy reversed.",
    src="08:00 UTC polls close \u00b7 Focus Taiwan \u00b7 AFP \u00b7 Reuters",
)

HEROB = [
    dict(num=2, scene="victoria", caption="12 YRS", badge="CONFIRMED",
         place="OCEANIA \u00b7 MELBOURNE, VICTORIA",
         headline="Victoria flips: Labor out after 12 years",
         body="Coalition takes 49+ of 88 seats; Wilson, 36, first woman premier; Carroll loses his seat.",
         why="A 12-year government wiped out in one night.",
         src="ABC \u00b7 Guardian \u00b7 Reuters"),
    dict(num=3, scene="kunar", caption="10 DEAD, 110 HURT", badge="CONFIRMED",
         place="SOUTH ASIA \u00b7 ASADABAD, KUNAR",
         headline="School blast in Kunar kills 10 children",
         body="10 dead, 110 hurt, mostly children. Cause disputed: depot blamed; TTP link alleged.",
         why="The day's deadliest incident for children; cause still contested.",
         src="about 05:30 UTC \u00b7 AP \u00b7 Reuters \u00b7 UNICEF"),
]

# Map legend: pin no. -> place (pins 1-13 from v3; 14 = Tiangong, in orbit).
MAP_LEGEND = [
    "1 Taipei", "2 Melbourne", "3 Kunar", "4 Kyiv", "5 Moe Bye",
    "6 Algiers", "7 Los Angeles", "8 Kamchatka", "9 Falklands",
    "10 Montevideo", "11 Lusail", "12 Jerusalem", "13 Crete",
    "14 Tiangong (orbit)",
]

# ---------------------------------------------------------------- new hero scenes (richer than v3)
def scene_taipei_v4(d, box):
    """Taipei skyline: glass Taipei 101 with window grid + mountains,
    planes, surrounding towers, red VOTE ballot box. NOT a flat pyramid."""
    x0, y0, x1, y1 = box
    sky(d, box, (168, 216, 238), (228, 240, 248))
    d.ellipse([x1 - 46, y0 + 8, x1 - 14, y0 + 40], fill=(255, 244, 190))
    # mountains: back (pale) then front (deeper green)
    d.polygon([(x0, y1 - 52), (x0 + 40, y0 + 66), (x0 + 90, y1 - 52)],
              fill=(170, 195, 175))
    d.polygon([(x0 + 60, y1 - 52), (x0 + 130, y0 + 52), (x0 + 200, y1 - 52)],
              fill=(150, 180, 160))
    d.polygon([(x0 + 170, y1 - 52), (x0 + 240, y0 + 74), (x1, y1 - 52)],
              fill=(165, 190, 170))
    # planes (PLA sorties, dossier: 33 warplanes near Taiwan)
    for px, py, s in ((x0 + 22, y0 + 22, 1.0), (x0 + 62, y0 + 34, 0.8),
                      (x1 - 96, y0 + 18, 0.9)):
        d.polygon([(px, py), (px + 16 * s, py + 3 * s), (px + 2 * s, py + 5 * s)],
                  fill=(90, 100, 110))
        d.line([(px + 4 * s, py + 2 * s), (px + 12 * s, py + 2 * s)],
               fill=(90, 100, 110), width=2)
    # surrounding towers (grey-blue, window dots)
    for tx, tw, th in ((x0 + 6, 26, 62), (x0 + 36, 22, 84),
                       (x1 - 62, 24, 70), (x1 - 34, 20, 52)):
        d.rectangle([tx, y1 - 14 - th, tx + tw, y1 - 14], fill=(120, 135, 150))
        for wy in range(y1 - 14 - th + 8, y1 - 18, 10):
            for wx in (tx + 5, tx + tw - 9):
                d.rectangle([wx, wy, wx + 4, wy + 4], fill=(220, 230, 240))
    # Taipei 101: 8 stacked glass tiers + podium + spire, window grid
    cx = x0 + 148
    base = y1 - 14
    d.rectangle([cx - 46, base - 12, cx + 46, base], fill=(52, 120, 105))
    tier_ws = [72, 64, 57, 50, 44, 38, 32, 26]
    th = 17
    yy = base - 12
    for i, tw in enumerate(tier_ws):
        top = yy - th
        # two-tone glass: left lighter, right deeper
        d.polygon([(cx - tw // 2, yy), (cx + tw // 2, yy),
                   (cx + tw // 2 - 4, top), (cx - tw // 2 + 4, top)],
                  fill=(72, 158, 138), outline=(30, 96, 82))
        d.polygon([(cx - tw // 2, yy), (cx, yy),
                   (cx - 2, top), (cx - tw // 2 + 4, top)],
                  fill=(96, 178, 158))
        # window grid: 2 horizontal lines + centre mullion
        for wy in (top + 6, top + 12):
            d.line([(cx - tw // 2 + 5, wy), (cx + tw // 2 - 5, wy)],
                   fill=(200, 225, 215), width=1)
        d.line([(cx, top + 2), (cx, yy - 2)], fill=(200, 225, 215), width=1)
        yy = top
    d.rectangle([cx - 2, yy - 16, cx + 2, yy], fill=(30, 96, 82))
    d.ellipse([cx - 3, yy - 20, cx + 3, yy - 14], fill=(220, 60, 60))
    # street
    d.rectangle([x0, y1 - 14, x1, y1], fill=(110, 118, 128))
    d.line([(x0 + 8, y1 - 7), (x1 - 8, y1 - 7)], fill=(250, 204, 21), width=2)
    # red VOTE ballot box, bottom-right, with check + slip
    bx, by = x1 - 88, y1 - 52
    d.polygon([(bx + 22, by - 18), (bx + 40, by - 18), (bx + 38, by - 2),
               (bx + 24, by - 2)], fill=(250, 244, 220),
              outline=(120, 120, 120))
    d.rectangle([bx, by, bx + 60, by + 38], fill=(255, 255, 255),
                outline=(30, 42, 74), width=2)
    d.rectangle([bx + 20, by + 5, bx + 40, by + 11], fill=(30, 42, 74))
    d.line([(bx + 12, by + 22), (bx + 22, by + 31), (bx + 48, by + 9)],
           fill=(185, 28, 28), width=4)


def scene_victoria_v4(d, box):
    """Victoria parliament: beige facade, pediment, dome, columns with
    windows between them, steps, flag, tree. Caption bar at the bottom."""
    x0, y0, x1, y1 = box
    cap = 16
    art = (x0, y0, x1, y1 - cap)
    sky(d, art, (190, 220, 240), (240, 244, 248))
    ax0, ay0, ax1, ay1 = art
    # flag
    d.line([(ax1 - 22, ay0 + 6), (ax1 - 22, ay0 + 26)], fill=(60, 60, 60), width=2)
    d.polygon([(ax1 - 22, ay0 + 6), (ax1 - 4, ay0 + 11), (ax1 - 22, ay0 + 16)],
              fill=(0, 47, 108))
    # dome
    cx = (ax0 + ax1) // 2
    d.pieslice([cx - 24, ay0 + 4, cx + 24, ay0 + 40], 180, 360,
               fill=(190, 170, 130), outline=(150, 130, 95))
    d.rectangle([cx - 2, ay0, cx + 2, ay0 + 6], fill=(150, 130, 95))
    # pediment + facade
    d.polygon([(ax0 + 28, ay0 + 38), (ax1 - 28, ay0 + 38), (cx, ay0 + 20)],
              fill=(214, 196, 160), outline=(180, 160, 120))
    d.rectangle([ax0 + 16, ay0 + 38, ax1 - 16, ay1 - 12], fill=(232, 220, 190))
    # windows between columns + columns
    for i in range(5):
        wx = ax0 + 30 + i * 22
        d.rectangle([wx, ay0 + 46, wx + 9, ay0 + 58], fill=(90, 100, 115))
    for i in range(6):
        px = ax0 + 24 + i * 20
        d.rectangle([px, ay0 + 42, px + 8, ay1 - 12], fill=(250, 244, 224))
    d.rectangle([ax0 + 16, ay0 + 38, ax1 - 16, ay0 + 44], fill=(214, 196, 160))
    # steps
    for i, sw in enumerate((118, 126, 134)):
        d.rectangle([cx - sw // 2, ay1 - 12 + i * 4, cx + sw // 2, ay1 - 8 + i * 4],
                    fill=(200, 190, 165))
    # tree
    d.rectangle([ax0 + 4, ay1 - 22, ax0 + 8, ay1 - 12], fill=(110, 80, 50))
    d.ellipse([ax0 - 2, ay1 - 40, ax0 + 14, ay1 - 20], fill=(90, 140, 80))
    d.rectangle([ax0, ay1 - 4, ax1, ay1], fill=(110, 140, 110))


def scene_kunar_v4(d, box):
    """Kunar school: white school + red roof, second building, smoke plume,
    ambulance with red cross. Caption bar at the bottom."""
    x0, y0, x1, y1 = box
    cap = 16
    art = (x0, y0, x1, y1 - cap)
    sky(d, art, (200, 215, 225), (238, 238, 235))
    ax0, ay0, ax1, ay1 = art
    d.polygon([(ax0, ay1 - 24), (ax0 + 34, ay0 + 22), (ax0 + 74, ay1 - 24)],
              fill=(150, 155, 160))
    d.polygon([(ax0 + 58, ay1 - 24), (ax0 + 108, ay0 + 12), (ax1, ay1 - 24)],
              fill=(130, 136, 142))
    # school: white walls, red roof, door, windows
    d.rectangle([ax0 + 14, ay0 + 44, ax0 + 78, ay1 - 4], fill=(250, 250, 248))
    d.polygon([(ax0 + 8, ay0 + 44), (ax0 + 84, ay0 + 44), (ax0 + 46, ay0 + 28)],
              fill=(185, 60, 50))
    d.rectangle([ax0 + 42, ay0 + 60, ax0 + 52, ay1 - 4], fill=(90, 70, 60))
    d.rectangle([ax0 + 20, ay0 + 52, ax0 + 30, ay0 + 62], fill=(120, 150, 180))
    d.rectangle([ax0 + 62, ay0 + 52, ax0 + 72, ay0 + 62], fill=(120, 150, 180))
    # second building
    d.rectangle([ax0 + 88, ay0 + 58, ax0 + 122, ay1 - 4], fill=(235, 232, 225))
    d.polygon([(ax0 + 84, ay0 + 58), (ax0 + 126, ay0 + 58), (ax0 + 105, ay0 + 46)],
              fill=(170, 80, 60))
    # smoke plume
    d.ellipse([ax0 + 108, ay0 + 4, ax0 + 132, ay0 + 20], fill=(120, 120, 120))
    d.ellipse([ax0 + 120, ay0 - 2, ax0 + 144, ay0 + 12], fill=(140, 140, 140))
    # ambulance: white van, red cross, wheels
    vx, vy = ax1 - 52, ay1 - 26
    d.rectangle([vx, vy, vx + 48, vy + 22], fill=(255, 255, 255),
                outline=(180, 30, 30), width=2)
    d.rectangle([vx + 30, vy + 4, vx + 44, vy + 18], fill=(200, 220, 240))
    d.rectangle([vx + 12, vy + 7, vx + 20, vy + 15], fill=(200, 30, 30))
    d.rectangle([vx + 14, vy + 5, vx + 18, vy + 17], fill=(200, 30, 30))
    d.ellipse([vx + 6, vy + 18, vx + 14, vy + 24], fill=(30, 30, 30))
    d.ellipse([vx + 34, vy + 18, vx + 42, vy + 24], fill=(30, 30, 30))
    d.rectangle([ax0, ay1 - 4, ax1, ay1], fill=(150, 140, 120))

SCENES_V4 = {"taipei": scene_taipei_v4, "victoria": scene_victoria_v4,
             "kunar": scene_kunar_v4}


def why_line(d, x, yy, text, cw):
    """WHY IT MATTERS line: red bold label, then the factual sentence
    wrapped (first line shares width with the label, then full width).
    Returns the y just below the block."""
    f_lab = F(SANS_B, 10)
    f_txt = F(SANS, 11)
    lab = "WHY IT MATTERS  "
    lw = d.textlength(lab, font=f_lab)
    d.text((x, yy), lab, font=f_lab, fill=RED)
    words = text.split()
    lines, cur = [], ""
    avail = cw - lw
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f_txt) <= avail:
            cur = t
        else:
            lines.append(cur)
            cur = wd
            avail = cw
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        raise ValueError(f"OVERFLOW why: {text!r}")
    d.text((x + lw, yy), lines[0], font=f_txt, fill=INK)
    for ln in lines[1:]:
        yy += 12
        d.text((x, yy), ln, font=f_txt, fill=INK)
    return yy + 12


def draw_stat_strip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_BORDER)
    d.rectangle([x, y, x + w, y + 3], fill=RED)
    cw = w // 6
    f_num = F(SANS_B, 26)
    f_lab = F(SANS, 10)
    for i, (num, lab) in enumerate(STAT_STRIP):
        cx = x + i * cw
        if i:
            d.line([(cx, y + 8), (cx, y + h - 8)], fill=(220, 214, 200))
        d.text((cx + 12, y + 7), num, font=f_num, fill=NAVY)
        d.text((cx + 12, y + 36), lab, font=f_lab, fill=MUTED)


def draw_map_panel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_BORDER)
    d.text((x + 8, y + 8), "WHERE IT HAPPENED \u2014 pins = story no.",
           font=F(SANS_B, 11), fill=INK)
    map_y0 = y + 24
    map_y1 = y + 24 + 142
    v3.draw_map(d, (x + 1, map_y0, x + w - 1, map_y1))
    # legend: 3 columns x 5 rows, pin number bold navy + place
    f_num = F(SANS_B, 9)
    f_leg = F(SANS, 9)
    col_w = (w - 16) // 3
    for i, item in enumerate(MAP_LEGEND):
        col, row = divmod(i, 5)
        lx = x + 8 + col * col_w
        ly = map_y1 + 6 + row * 10
        num, _, place = item.partition(" ")
        d.text((lx, ly), num, font=f_num, fill=NAVY)
        d.text((lx + d.textlength(num, font=f_num) + 3, ly), place,
               font=f_leg, fill=INK)


def draw_hero1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_BORDER)
    scene_w = 300
    scene_taipei_v4(d, (x + 1, y + 1, x + scene_w, y + h - 1))
    # LOCAL VOTE tag overlaid top-right of the scene
    tag = "LOCAL VOTE"
    f_tag = F(SANS_B, 10)
    tw = d.textlength(tag, font=f_tag) + 12
    d.rectangle([x + scene_w - tw - 6, y + 6, x + scene_w - 6, y + 22],
                fill=RED)
    d.text((x + scene_w - 6 - tw / 2, y + 14), tag, font=f_tag,
           fill=(255, 255, 255), anchor="mm")
    v3.num_disc(d, x + 16, y + 16, 1)
    cx = x + scene_w + 10
    cw = x + w - 8 - cx
    d.text((cx, y + 8), HERO1["place"], font=F(SANS_B, 10), fill=RED)
    v3.badge(d, x + w - 8, y + 6, HERO1["badge"])
    f_head = F(SANS_B, 20)
    lines = fit(d, HERO1["headline"], f_head, cw, 2, "hero1 headline")
    yy = y + 24
    for ln in lines:
        d.text((cx, yy), ln, font=f_head, fill=INK)
        yy += 23
    d.text((cx, yy + 2), HERO1["chart_sub"], font=F(SANS_B, 9), fill=MUTED)
    yy += 14
    # 22-seat bar chart: one row of squares, KMT blue / Ind grey / DPP green
    sq, gap = 12, 2
    sx, sy = cx, yy + 2
    for _name, n, col in HERO1["seats"]:
        for _ in range(n):
            d.rectangle([sx, sy, sx + sq, sy + sq], fill=col)
            sx += sq + gap
    yy = sy + sq + 4
    d.text((cx, yy), HERO1["seats_note"], font=F(SANS_B, 10), fill=INK)
    yy += 14
    # vote bars: bar length = vote share of the track (honest scale)
    for label, pct, col in HERO1["votes"]:
        lab = f"{label} {pct}%"
        d.text((cx, yy), lab, font=F(SANS_B, 11), fill=INK)
        lab_w = d.textlength(lab, font=F(SANS_B, 11))
        bx0 = cx + lab_w + 8
        bx1 = x + w - 8
        d.rectangle([bx0, yy + 2, bx1, yy + 10], fill=(230, 230, 230))
        d.rectangle([bx0, yy + 2, bx0 + (bx1 - bx0) * pct / 100.0, yy + 10],
                    fill=col)
        yy += 17
    f_body = F(SANS, 12)
    blines = fit(d, HERO1["body"], f_body, cw, 2, "hero1 body")
    for ln in blines:
        d.text((cx, yy), ln, font=f_body, fill=(60, 60, 60))
        yy += 14
    yy = why_line(d, cx, yy + 1, HERO1["why"], cw)
    d.text((cx, y + h - 12), HERO1["src"], font=F(SANS, 9), fill=MUTED)
    assert yy <= y + h - 12, f"hero1 overflow: yy={yy} panel ends {y + h}"


def draw_herob(d, hb, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_BORDER)
    scene_w = 150
    SCENES_V4[hb["scene"]](d, (x + 1, y + 1, x + scene_w, y + h - 1))
    # black caption bar with the big number, bottom of the scene
    d.rectangle([x + 1, y + h - 17, x + scene_w, y + h - 1], fill=(20, 20, 20))
    d.text(((x + 1 + x + scene_w) / 2, y + h - 9), hb["caption"],
           font=F(SANS_B, 11), fill=(255, 255, 255), anchor="mm")
    v3.num_disc(d, x + 14, y + 14, hb["num"], r=10)
    cx = x + scene_w + 8
    cw = x + w - 8 - cx
    d.text((cx, y + 6), hb["place"], font=F(SANS_B, 10), fill=RED)
    v3.badge(d, x + w - 8, y + 4, hb["badge"])
    f_head = F(SANS_B, 16)
    lines = fit(d, hb["headline"], f_head, cw, 2,
                f"herob{hb['num']} headline")
    yy = y + 20
    for ln in lines:
        d.text((cx, yy), ln, font=f_head, fill=INK)
        yy += 19
    f_body = F(SANS, 11)
    blines = fit(d, hb["body"], f_body, cw, 2, f"herob{hb['num']} body")
    for ln in blines:
        d.text((cx, yy), ln, font=f_body, fill=(60, 60, 60))
        yy += 13
    yy = why_line(d, cx, yy + 1, hb["why"], cw)
    d.text((cx, y + h - 11), hb["src"], font=F(SANS, 9), fill=MUTED)
    assert yy <= y + h - 11, f"herob{hb['num']} overflow: yy={yy}"


def draw_card_v4(d, img, c, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_BORDER)
    scene_h = 54
    # v3 scenes are drawn for ~70px-tall boxes (fixed offsets break in a
    # 54px box), so render at native height and downscale.
    tmp = Image.new("RGB", (w - 2, 70), (255, 255, 255))
    td = ImageDraw.Draw(tmp)
    v3.SCENES[c["scene"]](td, (0, 0, w - 2, 70))
    img.paste(tmp.resize((w - 2, scene_h), Image.LANCZOS), (x + 1, y + 1))
    v3.num_disc(d, x + 14, y + 14, c["num"], r=10)
    v3.badge(d, x + w - 8, y + 6, c["badge"])
    d.text((x + 7, y + scene_h + 5), c["place"], font=F(SANS_B, 9), fill=RED)
    f_head = F(SANS_B, 15)
    lines = fit(d, c["headline"], f_head, w - 14, 2, f"card{c['num']} headline")
    yy = y + scene_h + 18
    for ln in lines:
        d.text((x + 7, yy), ln, font=f_head, fill=INK)
        yy += 17
    f_body = F(SANS, 11)
    blines = fit(d, c["body"], f_body, w - 14, 2, f"card{c['num']} body")
    for ln in blines:
        d.text((x + 7, yy), ln, font=f_body, fill=(60, 60, 60))
        yy += 13
    d.text((x + 7, y + h - 10), c["src"], font=F(SANS, 9), fill=MUTED)
    assert yy <= y + h - 10, f"card{c['num']} overflow: yy={yy}"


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
    f_mast = F(SERIF_B, 52)
    assert d.textlength(mast, font=f_mast) <= 1004, "masthead too wide"
    d.text((512, 58), mast, font=f_mast, fill=INK, anchor="mm")
    d.text((512, 96),
           "Taiwan votes, Victoria flips, Kunar school blast kills 10 \u2014 "
           "Russia claims 1,246 drones downed",
           font=F(SERIF_I, 19), fill=RED, anchor="mm")

    # big-number stat strip
    draw_stat_strip(d, 8, 110, 1008, 50)

    # region chips
    f_chip = F(SANS_B, 11)
    widths = [d.textlength(f"{n} {c}", font=f_chip) + 14 for n, c, _ in REGIONS]
    total = sum(widths) + 4 * (len(REGIONS) - 1)
    assert total <= 1004, f"chips too wide: {total}"
    cx = (W - total) // 2
    for (name, count, col), w in zip(REGIONS, widths):
        d.rounded_rectangle([cx, 164, cx + w, 184], radius=4, fill=col)
        d.text((cx + w / 2, 174), f"{name} {count}", font=f_chip,
               fill=(255, 255, 255), anchor="mm")
        cx += w + 4

    # UTC strip
    d.rectangle([8, 188, 1016, 208], fill=NAVY)
    f_utc = F(SANS_B, 12)
    parts = [("SATURDAY IN UTC", (250, 204, 21))]
    for t, label in UTC_EVENTS:
        parts.append((f"  {t}", (250, 204, 21)))
        parts.append((f" {label}", (255, 255, 255)))
    total_w = sum(d.textlength(t, font=f_utc) for t, _ in parts)
    xx = (W - total_w) // 2
    for t, col in parts:
        d.text((xx, 198), t, font=f_utc, fill=col, anchor="lm")
        xx += d.textlength(t, font=f_utc)

    # hero row A: wide Taiwan hero + LARGE map top-right
    draw_hero1(d, 10, 212, 664, 224)
    draw_map_panel(d, 686, 212, 328, 224)

    # hero row B: Victoria + Kunar horizontal number-led strips
    draw_herob(d, HEROB[0], 10, 440, 500, 110)
    draw_herob(d, HEROB[1], 514, 440, 500, 110)

    # cards, 2 rows of 5
    cw = 196
    for i, c in enumerate(CARDS[:5]):
        draw_card_v4(d, img, c, 10 + i * (cw + 6), 554, cw, 146)
    for i, c in enumerate(CARDS[5:]):
        draw_card_v4(d, img, c, 10 + i * (cw + 6), 704, cw, 146)

    # ALSO ON: 27 briefs in 3 columns of 9
    d.text((10, 852), "ALSO ON SATURDAY 28 NOVEMBER \u2014 27 MORE STORIES, "
           "EACH WITH ITS SOURCE", font=F(SANS_B, 12), fill=INK)
    f_brief = F(SANS, 10)
    cols = [BRIEFS[i * 9:(i + 1) * 9] for i in range(3)]
    for ci, items in enumerate(cols):
        col_x = 10 + ci * 334
        yy = 866
        for num, head, src in items:
            line = f"{num}. {head} \u00b7 {src}"
            if d.textlength(line, font=f_brief) > 330:
                raise ValueError(f"OVERFLOW brief {num}: {line!r}")
            d.text((col_x, yy), f"{num}.", font=F(SANS_B, 10), fill=NAVY)
            d.text((col_x + 24, yy), f"{head} \u00b7 {src}", font=f_brief,
                   fill=INK)
            yy += 11

    # DATE CHECK — fully separated from the map (map is top-right now)
    d.rectangle([8, 968, 1016, 996], outline=RED, width=2)
    d.rectangle([8, 968, 118, 996], fill=RED)
    d.text((63, 982), "DATE CHECK", font=F(SANS_B, 12), fill=(255, 255, 255),
           anchor="mm")
    dc_lines = fit(d, DATE_CHECK, F(SANS, 10), 1016 - 128, 2, "date check")
    yy = 973
    for ln in dc_lines:
        d.text((126, yy), ln, font=F(SANS, 10), fill=INK)
        yy += 12

    # HOW SURE legend + sources
    lx = 10
    f_leg = F(SANS, 10)
    for label, meaning in [("OFFICIAL", "an authority\u2019s word"),
                           ("CONFIRMED", "2+ outlets"),
                           ("REPORTED", "one outlet"),
                           ("CLAIM", "one side, unverified"),
                           ("DISPUTED", "contested")]:
        d.rectangle([lx, 1000, lx + 10, 1010], fill=BADGE[label])
        d.text((lx + 14, 1005), f"{label} {meaning}", font=f_leg, fill=INK)
        lx += 14 + d.textlength(f"{label} {meaning}", font=f_leg) + 16
    d.text((10, 1012), SOURCES_LINE, font=F(SANS, 8), fill=MUTED)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
