#!/usr/bin/env python3
"""frontpage28_v2.py — "The World in One Day", Saturday 28 November 2026.

Fresh v2 generator, written from scratch in this session. Draws the whole
1024x1024 front page with Pillow (stdlib + Pillow only, no network, fully
deterministic: same input -> same bytes). All 40 stories, figures and
certainty labels come from ~/workspace/makefun/newsimg28/dossier.md only.

What v2 fixes vs v1 (head-to-head 1-5 vs top 1-3):
  * card headlines +2px, card bodies +1px and shortened to max 2 lines
  * ALSO ON briefs +1px and shortened to one tight line each
  * header counts honest fields: 20 FIELDS (taxonomy in FIELDS below)
  * map pins 1-13 = heroes + cards; 14 = Tiangong, in orbit (v1 mislabelled)

Field taxonomy (one primary field per story, every story 1-40 assigned):
  Elections: 1,2,18,30 | Politics: 12,15 | War: 4,5,16,19 | Disaster: 3
  Earthquake: 7,8,28,29 | Weather: 33 | Culture: 6 | Courts: 9
  Football: 10,22,31,32,37,39 | Motorsport: 11,35,36
  American football: 23 | Basketball: 38 | Migration: 13 | Space: 14
  Protest: 17,21 | Military: 20,26 | Diplomacy: 24,40 | Cyber: 25
  Crypto: 27 | Health: 34  -> 20 fields total.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 240)
INK = (28, 28, 28)
NAVY = (30, 42, 74)
RED = (176, 42, 42)
GRAY = (107, 114, 128)
TEAL = (15, 118, 110)      # CONFIRMED
ORANGE = (194, 65, 12)     # CLAIM
DARKRED = (153, 27, 27)    # DISPUTED
SLATEGRAY = (100, 116, 139)  # REPORTED

FD = "/usr/share/fonts/truetype/dejavu"


def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"

CHIPS = [
    ("N. AMERICA 7", (29, 78, 216)),
    ("EUROPE 11", (14, 116, 144)),
    ("MIDDLE EAST 7", (180, 83, 9)),
    ("AFRICA 3", (21, 128, 61)),
    ("S. ASIA 1", (124, 58, 237)),
    ("E. ASIA 2", (190, 24, 93)),
    ("SE ASIA 2", (15, 118, 110)),
    ("OCEANIA 2", (3, 105, 161)),
    ("LATIN AM. 2", (161, 98, 7)),
    ("RUSSIA/UKR 2", (77, 124, 15)),
    ("SPACE/GLOBAL 1", (51, 65, 85)),
]


def fit_size(draw, text, font_name, start, max_w, floor=10):
    """Largest font size (<= start) at which text fits max_w."""
    size = start
    while size > floor:
        f = F(font_name, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return F(font_name, floor)


def wrap(draw, text, font, max_w):
    """Greedy word wrap. Raises if a single word is too wide."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(word, font=font) > max_w:
                raise ValueError("word too wide: %r" % word)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, font, fill, lh, max_lines=None):
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError("overflow: %d lines > %d: %r" % (len(lines), max_lines, lines))
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def one_line(draw, text, font, max_w, label):
    if draw.textlength(text, font=font) > max_w:
        raise ValueError("too wide (%s): %r" % (label, text))


# ---------------------------------------------------------------- scenes
def sky(d, x, y, w, h, color):
    d.rectangle([x, y, x + w, y + h], fill=color)


def scene_taipei(d, x, y, w, h):
    sky(d, x, y, w, h, (188, 216, 232))
    d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.92, y + h * 0.26], fill=(250, 220, 130))
    cx = x + w * 0.42
    # Taipei 101: stacked tapering tiers
    tiers = [(0.30, 0.98, 0.16), (0.26, 0.80, 0.14), (0.22, 0.62, 0.12),
             (0.18, 0.46, 0.10), (0.14, 0.32, 0.08), (0.10, 0.20, 0.06)]
    for tw, top, _ in tiers:
        d.polygon([(cx - w * tw / 2, y + h * top), (cx + w * tw / 2, y + h * top),
                   (cx + w * tw * 0.38, y + h * (top - 0.16)),
                   (cx - w * tw * 0.38, y + h * (top - 0.16))], fill=(46, 125, 91))
    d.rectangle([cx - 2, y + h * 0.02, cx + 2, y + h * 0.06], fill=(46, 125, 91))
    # side buildings
    d.rectangle([x + w * 0.06, y + h * 0.62, x + w * 0.22, y + h], fill=(120, 130, 140))
    d.rectangle([x + w * 0.66, y + h * 0.70, x + w * 0.84, y + h], fill=(105, 118, 130))
    # ballot box, bottom left
    bx, by, bw, bh = x + w * 0.05, y + h * 0.78, w * 0.20, h * 0.20
    d.rectangle([bx, by, bx + bw, by + bh], fill=(255, 255, 255), outline=(176, 42, 42), width=2)
    d.line([bx + bw * 0.2, by + bh * 0.55, bx + bw * 0.42, by + bh * 0.78,
            bx + bw * 0.85, by + bh * 0.25], fill=(176, 42, 42), width=3)


def scene_victoria(d, x, y, w, h):
    sky(d, x, y, w, h, (207, 227, 242))
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(120, 140, 110))
    bx, by = x + w * 0.18, y + h * 0.30
    bw, bh = w * 0.64, h * 0.52
    d.rectangle([bx, by, bx + bw, by + bh], fill=(217, 201, 168))
    d.polygon([(bx - w * 0.03, by), (bx + bw + w * 0.03, by),
               (bx + bw / 2, by - h * 0.14)], fill=(190, 170, 130))
    for i in range(5):
        cx = bx + bw * (0.12 + i * 0.19)
        d.rectangle([cx, by + h * 0.08, cx + w * 0.045, by + bh], fill=(240, 230, 205))
    d.rectangle([bx - w * 0.02, by + bh, bx + bw + w * 0.02, by + bh + h * 0.04],
                fill=(160, 140, 105))
    d.line([x + w * 0.5, by - h * 0.14, x + w * 0.5, by - h * 0.26], fill=(60, 60, 60), width=2)
    d.polygon([(x + w * 0.5, by - h * 0.26), (x + w * 0.62, by - h * 0.21),
               (x + w * 0.5, by - h * 0.16)], fill=(0, 82, 165))


def scene_kunar(d, x, y, w, h):
    sky(d, x, y, w, h, (223, 232, 238))
    d.polygon([(x, y + h * 0.55), (x + w * 0.28, y + h * 0.12), (x + w * 0.52, y + h * 0.55)],
              fill=(150, 160, 170))
    d.polygon([(x + w * 0.35, y + h * 0.60), (x + w * 0.68, y + h * 0.05),
               (x + w, y + h * 0.60)], fill=(170, 178, 186))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(205, 185, 150))
    sx, sy, sw, sh = x + w * 0.30, y + h * 0.52, w * 0.42, h * 0.28
    d.rectangle([sx, sy, sx + sw, sy + sh], fill=(245, 245, 240), outline=(90, 90, 90), width=1)
    for i in range(4):
        wx = sx + sw * (0.12 + i * 0.22)
        d.rectangle([wx, sy + sh * 0.22, wx + sw * 0.10, sy + sh * 0.55], fill=(70, 110, 150))
    d.rectangle([sx + sw * 0.44, sy + sh * 0.55, sx + sw * 0.58, sy + sh], fill=(90, 70, 50))
    # smoke plume
    for i, (ox, oy, r) in enumerate([(0.62, 0.42, 0.09), (0.66, 0.30, 0.11), (0.60, 0.18, 0.12)]):
        d.ellipse([x + w * (ox - r), y + h * (oy - r), x + w * (ox + r), y + h * (oy + r)],
                  fill=(120, 120, 120))


def scene_drones(d, x, y, w, h):
    sky(d, x, y, w, h, (22, 33, 58))
    for sx, sy in [(0.08, 0.12), (0.25, 0.06), (0.45, 0.15), (0.62, 0.08),
                   (0.80, 0.14), (0.92, 0.06), (0.35, 0.22)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2], fill=(255, 255, 255))
    # city silhouette
    for i, (bx, bw, bh) in enumerate([(0.02, 0.16, 0.34), (0.20, 0.12, 0.44), (0.34, 0.18, 0.30),
                                      (0.54, 0.14, 0.40), (0.70, 0.16, 0.32), (0.88, 0.10, 0.38)]):
        d.rectangle([x + w * bx, y + h * (1 - bh), x + w * (bx + bw), y + h], fill=(12, 18, 34))
        for wy in (0.68, 0.78, 0.88):
            d.rectangle([x + w * (bx + 0.03), y + h * wy, x + w * (bx + 0.06), y + h * (wy + 0.04)],
                        fill=(250, 200, 90))
    # drones + explosion glow
    for dx, dy in [(0.30, 0.30), (0.55, 0.22), (0.75, 0.34)]:
        d.ellipse([x + w * dx - 4, y + h * dy - 2, x + w * dx + 4, y + h * dy + 2], fill=(40, 40, 40))
        d.ellipse([x + w * dx - 1, y + h * dy - 1, x + w * dx + 1, y + h * dy + 1], fill=(255, 60, 60))
    d.ellipse([x + w * 0.55, y + h * 0.45, x + w * 0.75, y + h * 0.65], fill=(255, 140, 40))
    d.ellipse([x + w * 0.60, y + h * 0.50, x + w * 0.70, y + h * 0.60], fill=(255, 210, 90))


def scene_myanmar(d, x, y, w, h):
    sky(d, x, y, w, h, (242, 216, 168))
    d.polygon([(x, y + h * 0.60), (x + w * 0.30, y + h * 0.38), (x + w * 0.60, y + h * 0.60)],
              fill=(90, 130, 80))
    d.polygon([(x + w * 0.45, y + h * 0.62), (x + w * 0.75, y + h * 0.40), (x + w, y + h * 0.62)],
              fill=(70, 110, 65))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(120, 160, 90))
    hx, hy, hw, hh = x + w * 0.32, y + h * 0.50, w * 0.36, h * 0.26
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=(245, 240, 225))
    d.polygon([(hx - w * 0.03, hy), (hx + hw + w * 0.03, hy), (hx + hw / 2, hy - h * 0.14)],
              fill=(176, 42, 42))
    for i in range(3):
        wx = hx + hw * (0.15 + i * 0.30)
        d.rectangle([wx, hy + hh * 0.25, wx + hw * 0.12, hy + hh * 0.70], fill=(70, 90, 120))
    for i, (ox, oy, r) in enumerate([(0.70, 0.40, 0.08), (0.74, 0.28, 0.10), (0.68, 0.16, 0.09)]):
        d.ellipse([x + w * (ox - r), y + h * (oy - r), x + w * (ox + r), y + h * (oy + r)],
                  fill=(110, 110, 110))


def scene_macys(d, x, y, w, h):
    sky(d, x, y, w, h, (168, 200, 232))
    for i, (bx, bw, bh) in enumerate([(0.02, 0.14, 0.42), (0.18, 0.12, 0.55), (0.70, 0.14, 0.48),
                                      (0.86, 0.12, 0.38)]):
        d.rectangle([x + w * bx, y + h * (1 - bh), x + w * (bx + bw), y + h], fill=(110, 120, 135))
    # balloons
    for bx, by, col in [(0.28, 0.30, (220, 60, 60)), (0.52, 0.20, (50, 110, 200)),
                        (0.74, 0.32, (240, 190, 40))]:
        d.ellipse([x + w * (bx - 0.09), y + h * (by - 0.13), x + w * (bx + 0.09), y + h * (by + 0.13)],
                  fill=col, outline=(255, 255, 255), width=2)
        d.line([x + w * bx, y + h * (by + 0.13), x + w * bx, y + h * (by + 0.30)],
               fill=(60, 60, 60), width=1)
    for cx, cy, col in [(0.15, 0.15, (220, 60, 60)), (0.40, 0.10, (50, 110, 200)),
                        (0.62, 0.12, (240, 190, 40)), (0.88, 0.18, (60, 160, 90)),
                        (0.35, 0.55, (220, 120, 40)), (0.65, 0.60, (150, 80, 180))]:
        d.rectangle([x + w * cx, y + h * cy, x + w * cx + 5, y + h * cy + 3], fill=col)


def scene_la(d, x, y, w, h):
    sky(d, x, y, w, h, (245, 245, 240))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(140, 145, 155))
    for i, (bx, bw, bh) in enumerate([(0.05, 0.18, 0.22), (0.28, 0.14, 0.28), (0.48, 0.20, 0.20),
                                      (0.72, 0.16, 0.26)]):
        d.rectangle([x + w * bx, y + h * (0.72 - bh), x + w * (bx + bw), y + h * 0.72],
                    fill=(90, 95, 105))
    pts = [(0.02, 0.38), (0.12, 0.30), (0.18, 0.52), (0.24, 0.22), (0.30, 0.48),
           (0.38, 0.18), (0.46, 0.50), (0.54, 0.28), (0.62, 0.55), (0.70, 0.20),
           (0.78, 0.46), (0.86, 0.30), (0.94, 0.44), (0.98, 0.36)]
    d.line([(x + w * px, y + h * py) for px, py in pts], fill=(200, 40, 40), width=3)
    d.line([x + w * 0.45, y + h * 0.72, x + w * 0.52, y + h * 0.85, x + w * 0.48, y + h],
           fill=(60, 60, 60), width=2)


def scene_kamchatka(d, x, y, w, h):
    sky(d, x, y, w, h, (200, 204, 210))
    d.polygon([(x, y + h), (x + w * 0.50, y + h * 0.08), (x + w, y + h)], fill=(70, 72, 78))
    d.polygon([(x + w * 0.42, y + h * 0.22), (x + w * 0.50, y + h * 0.08),
               (x + w * 0.58, y + h * 0.22), (x + w * 0.54, y + h * 0.30),
               (x + w * 0.46, y + h * 0.30)], fill=(245, 245, 245))
    for i, (ox, oy, r) in enumerate([(0.50, 0.16, 0.10), (0.56, 0.08, 0.12), (0.44, 0.06, 0.09)]):
        d.ellipse([x + w * (ox - r), y + h * (oy - r), x + w * (ox + r), y + h * (oy + r)],
                  fill=(140, 140, 140))
    d.ellipse([x + w * 0.46, y + h * 0.10, x + w * 0.54, y + h * 0.18], fill=(255, 120, 30))
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(150, 155, 150))


def scene_falklands(d, x, y, w, h):
    sky(d, x, y, w, h, (180, 205, 225))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(90, 150, 200))
    for wy in (0.70, 0.80, 0.90):
        for i in range(3):
            ox = 0.10 + i * 0.33
            d.arc([x + w * ox, y + h * wy, x + w * (ox + 0.14), y + h * (wy + 0.10)],
                  180, 360, fill=(255, 255, 255), width=2)
    # oil rig
    rx, ry = x + w * 0.58, y + h * 0.18
    d.rectangle([rx, ry + h * 0.30, rx + w * 0.30, ry + h * 0.44], fill=(60, 60, 70))
    d.line([rx + w * 0.05, ry + h * 0.30, rx + w * 0.15, ry], fill=(60, 60, 70), width=3)
    d.line([rx + w * 0.25, ry + h * 0.30, rx + w * 0.15, ry], fill=(60, 60, 70), width=3)
    d.rectangle([rx + w * 0.10, ry - h * 0.04, rx + w * 0.20, ry + h * 0.02], fill=(220, 60, 60))
    # ship
    sx, sy = x + w * 0.06, y + h * 0.55
    d.polygon([(sx, sy), (sx + w * 0.28, sy), (sx + w * 0.24, sy + h * 0.10),
               (sx + w * 0.04, sy + h * 0.10)], fill=(40, 40, 50))
    d.rectangle([sx + w * 0.08, sy - h * 0.10, sx + w * 0.18, sy], fill=(240, 240, 240))


def scene_libertadores(d, x, y, w, h):
    sky(d, x, y, w, h, (58, 158, 79))
    d.ellipse([x + w * 0.30, y + h * 0.25, x + w * 0.70, y + h * 0.75], outline=(255, 255, 255), width=2)
    d.line([x + w * 0.50, y, x + w * 0.50, y + h], fill=(255, 255, 255), width=2)
    d.rectangle([x + w * 0.06, y + h * 0.30, x + w * 0.20, y + h * 0.70],
                outline=(255, 255, 255), width=2)
    # goal
    gx, gy = x + w * 0.72, y + h * 0.30
    d.rectangle([gx, gy, gx + w * 0.20, gy + h * 0.40], outline=(255, 255, 255), width=3)
    d.line([gx, gy + h * 0.13, gx + w * 0.20, gy + h * 0.13], fill=(255, 255, 255), width=1)
    d.line([gx, gy + h * 0.27, gx + w * 0.20, gy + h * 0.27], fill=(255, 255, 255), width=1)
    # ball
    d.ellipse([x + w * 0.38, y + h * 0.55, x + w * 0.46, y + h * 0.67], fill=(255, 255, 255),
              outline=(0, 0, 0), width=1)
    for cx, cy, col in [(0.15, 0.12, (240, 190, 40)), (0.85, 0.15, (220, 60, 60)),
                        (0.60, 0.08, (255, 255, 255)), (0.25, 0.85, (255, 255, 255)),
                        (0.80, 0.85, (240, 190, 40))]:
        d.rectangle([x + w * cx, y + h * cy, x + w * cx + 5, y + h * cy + 3], fill=col)


def scene_qatar(d, x, y, w, h):
    sky(d, x, y, w, h, (225, 215, 190))
    d.ellipse([x + w * 0.05, y + h * 0.15, x + w * 0.95, y + h * 0.85], fill=(90, 90, 95))
    d.ellipse([x + w * 0.18, y + h * 0.30, x + w * 0.82, y + h * 0.70], fill=(225, 215, 190))
    d.ellipse([x + w * 0.05, y + h * 0.15, x + w * 0.95, y + h * 0.85], outline=(255, 255, 255), width=2)
    # two cars on the track
    for cx, cy, col in [(0.30, 0.22, (200, 40, 40)), (0.58, 0.68, (40, 90, 200))]:
        d.rounded_rectangle([x + w * cx, y + h * cy, x + w * (cx + 0.16), y + h * (cy + 0.10)],
                            radius=4, fill=col)
        d.ellipse([x + w * (cx + 0.02), y + h * (cy + 0.08), x + w * (cx + 0.05), y + h * (cy + 0.13)],
                  fill=(20, 20, 20))
        d.ellipse([x + w * (cx + 0.11), y + h * (cy + 0.08), x + w * (cx + 0.14), y + h * (cy + 0.13)],
                  fill=(20, 20, 20))
    # checkered flag
    fx, fy = x + w * 0.82, y + h * 0.10
    for i in range(4):
        for j in range(2):
            col = (20, 20, 20) if (i + j) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + i * 6, fy + j * 6, fx + i * 6 + 6, fy + j * 6 + 6], fill=col)
    d.line([fx, fy, fx, fy + h * 0.22], fill=(60, 60, 60), width=2)


def scene_netanyahu(d, x, y, w, h):
    sky(d, x, y, w, h, (216, 226, 234))
    d.rectangle([x, y + h * 0.84, x + w, y + h], fill=(140, 150, 120))
    bx, by = x + w * 0.16, y + h * 0.34
    bw, bh = w * 0.68, h * 0.50
    d.rectangle([bx, by, bx + bw, by + bh], fill=(207, 196, 174))
    d.polygon([(bx + bw * 0.30, by), (bx + bw * 0.70, by), (bx + bw * 0.50, by - h * 0.16)],
              fill=(180, 168, 145))
    for i in range(4):
        cx = bx + bw * (0.10 + i * 0.22)
        d.rectangle([cx, by + h * 0.10, cx + w * 0.05, by + bh], fill=(240, 232, 210))
    for i, fx in enumerate([0.30, 0.70]):
        px = x + w * fx
        d.line([px, by - h * 0.16, px, by - h * 0.30], fill=(60, 60, 60), width=2)
        d.polygon([(px, by - h * 0.30), (px + w * 0.12, by - h * 0.26), (px, by - h * 0.22)],
                  fill=(0, 82, 165) if i == 0 else (255, 255, 255))


def scene_crete(d, x, y, w, h):
    sky(d, x, y, w, h, (150, 195, 230))
    d.ellipse([x + w * 0.80, y + h * 0.08, x + w * 0.92, y + h * 0.24], fill=(250, 220, 130))
    d.rectangle([x, y + h * 0.58, x + w, y + h], fill=(70, 140, 200))
    for wy in (0.66, 0.78, 0.90):
        for i in range(3):
            ox = 0.08 + i * 0.33
            d.arc([x + w * ox, y + h * wy, x + w * (ox + 0.14), y + h * (wy + 0.10)],
                  180, 360, fill=(255, 255, 255), width=2)
    # rescue boat
    bx, by = x + w * 0.28, y + h * 0.48
    d.polygon([(bx, by), (bx + w * 0.44, by), (bx + w * 0.38, by + h * 0.12),
               (bx + w * 0.06, by + h * 0.12)], fill=(230, 100, 30))
    d.rectangle([bx + w * 0.12, by - h * 0.10, bx + w * 0.32, by], fill=(245, 245, 245))
    d.ellipse([x + w * 0.76, y + h * 0.62, x + w * 0.86, y + h * 0.76], outline=(230, 100, 30), width=4)


SCENES = {1: scene_taipei, 2: scene_victoria, 3: scene_kunar, 4: scene_drones,
          5: scene_myanmar, 6: scene_macys, 7: scene_la, 8: scene_kamchatka,
          9: scene_falklands, 10: scene_libertadores, 11: scene_qatar,
          12: scene_netanyahu, 13: scene_crete}

# ---------------------------------------------------------------- data
HEROES = [
    dict(n=1, tag="EAST ASIA · TAIPEI, TAIWAN", badge="CONFIRMED",
         head="KMT keeps Taipei and 11 posts; DPP doubles to 10",
         body="KMT 11, DPP 10, Ind 1. Chiang re-elected in Taipei, 53.7%. Nuclear vote passes, 62.0% yes.",
         meta="Focus Taiwan · AFP · Reuters", seatbar=True),
    dict(n=2, tag="OCEANIA · MELBOURNE, VICTORIA", badge="CONFIRMED",
         head="Victoria flips: Labor out after 12 years",
         body="Coalition takes ≥49 of 88 seats; Wilson, 36, first woman premier; Carroll loses his seat.",
         meta="ABC · Guardian · Reuters", seatbar=False),
    dict(n=3, tag="SOUTH ASIA · ASADABAD, KUNAR", badge="CONFIRMED",
         head="School blast in Kunar kills 10 children",
         body="10 dead, 110 hurt, mostly children. Cause disputed: depot blamed; TTP link alleged.",
         meta="≈05:30 UTC · AP · Reuters · UNICEF", seatbar=False),
]

CARDS = [
    dict(n=4, tag="RUSSIA / UKRAINE", badge="CLAIM",
         head="Russia claims record 1,246 drones downed",
         body="Claim unverified; Kyiv hit, ≥10 civilians killed.",
         meta="Overnight · AP · Reuters", scene=scene_drones),
    dict(n=5, tag="SE ASIA · MOE BYE & MRAUK-U", badge="CONFIRMED",
         head="Myanmar jets bomb wedding, market",
         body="~21 killed at a wedding, incl. 5 children; 9 at market.",
         meta="Sat · AFP · BBC", scene=scene_myanmar),
    dict(n=6, tag="N. AMERICA · NEW YORK", badge="CONFIRMED",
         head="Macy's 100th parade, two days late",
         body="First-ever postponement; 100 balloons, 2.5-mile route.",
         meta="13:30 UTC · AP · CNN", scene=scene_macys),
    dict(n=7, tag="N. AMERICA · LOS ANGELES", badge="CONFIRMED",
         head="M5.0 quake shakes Los Angeles",
         body="Off Manhattan Beach; 40+ aftershocks; no major damage.",
         meta="17:30 UTC · USGS · AP", scene=scene_la),
    dict(n=8, tag="RUSSIA/UKRAINE · KAMCHATKA", badge="CONFIRMED",
         head="M6.7 quake hits Kamchatka",
         body="62 km NNW of Yelizovo, 191 km deep; no damage.",
         meta="13:15 UTC · USGS · NCS", scene=scene_kamchatka),
    dict(n=9, tag="S. ATLANTIC · FALKLANDS", badge="CONFIRMED",
         head="Court lets Falklands oil project proceed",
         body="ITLOS votes 18–3; $2.1bn Sea Lion project proceeds.",
         meta="Sat · Reuters · CNN · BBC", scene=scene_falklands),
    dict(n=10, tag="LATIN AM. · MONTEVIDEO", badge="CONFIRMED",
         head="Palmeiras lift fourth Libertadores",
         body="Sosa's 52nd-minute goal; 4th title for Palmeiras.",
         meta="Sat · Reuters · FIFA · ESPN", scene=scene_libertadores),
    dict(n=11, tag="MIDDLE EAST · LUSAIL", badge="CONFIRMED",
         head="Russell on pole; Piastri wins Sprint",
         body="Russell takes pole 1:21.695; Piastri wins the Sprint.",
         meta="Sat · Formula1.com · Reuters", scene=scene_qatar),
    dict(n=12, tag="MIDDLE EAST · JERUSALEM", badge="CONFIRMED",
         head="Netanyahu offers Eisenkot first turn",
         body="Rotation deal offered; Eisenkot talks Sun 29 Nov.",
         meta="Sat evening · Reuters · CNN", scene=scene_netanyahu),
    dict(n=13, tag="EUROPE · CRETE, GREECE", badge="CONFIRMED",
         head="1,000 migrants reach Crete in a day",
         body="≈1,000 rescued in 12+ operations; 2 bodies off Gavdos.",
         meta="Sat · Reuters · AP", scene=scene_crete),
]

BRIEFS = [
    (14, "Tiangong crew handover · Xinhua"),
    (15, "S. Africa buries Mlambo-Ngcuka, 71 · SA govt"),
    (16, "Houthi missiles at Riyadh intercepted · Reuters"),
    (17, "Tbilisi marks 2 yrs of pro-EU protests · AFP"),
    (18, "Algeria holds local elections · APS"),
    (19, "MSF: 2 staff killed in Gaza strike · Reuters"),
    (20, "China flies 33 warplanes near Taiwan · Reuters"),
    (21, "Albania protests turn violent · Reuters"),
    (22, "Man Utd humiliated 4–0 by Brentford · AP"),
    (23, "Auburn upsets No. 6 Alabama 30–23 · AP"),
    (24, "Kuwait summons Iran envoy † · TBS News"),
    (25, "UK confirms DWP hit by cyberattack · Reuters"),
    (26, "CENTCOM rejects Iran naval claims · Vozia"),
    (27, "Trump-linked WLFI token crashes ~50% · Reuters"),
    (28, "M5.5 quake off New Zealand † · GEOFON"),
    (29, "M4.5 quake off Peru † · particle.news"),
    (30, "S. Sudan extends voter registration · qncnews"),
    (31, "Real Madrid stunned 2–1 by Alavés · Reuters"),
    (32, "Bayern held 0–0; Paderborn hit Schalke 8–1 · AP"),
    (33, "Storm cleanup: power restored in N.J. · PSE&G"),
    (34, "Ottawa rally defends public health care · OHC"),
    (35, "F2 Sprint: Stenshorne wins 250th race · FIA F2"),
    (36, "Bezzecchi wins Valencia MotoGP Sprint · MotoGP"),
    (37, "Serie A: Inter hit Genoa 4–0 · Reuters"),
    (38, "NBA: Bucks stun Thunder 119–111 · Field Level"),
    (39, "Atlético go 2nd; Rayo stun Betis · AP"),
    (40, "China delegation wraps up Cambodia visit · AKP"),
]

UTC_EVENTS = [
    ("05:30", "Kunar blast"),
    ("07:00", "S. Africa funeral"),
    ("13:15", "Kamchatka"),
    ("13:30", "Macy's parade"),
    ("17:10", "NZ quake"),
    ("17:30", "LA quake"),
]

DATE_CHECK = ("DATE CHECK — Other days' news, left out: Black Friday sales (Fri 27) · "
              "China stocks soar (Fri 27) · S&P France outlook cut (Fri 27) · "
              "Pacific Archer strike (Thu 26) · Macy's postponement decided (Wed 25) · "
              "Spain votes (Sun 29) · Qatar GP race (Sun 29) · MotoGP farewell (Sun 29)")

BADGE_COLORS = {"CONFIRMED": TEAL, "CLAIM": ORANGE, "DISPUTED": DARKRED,
                "REPORTED": SLATEGRAY, "OFFICIAL": NAVY}

# Simplified continent outlines (lon, lat), my own rough shapes.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70), (-80, 73),
     (-75, 62), (-70, 45), (-75, 35), (-80, 25), (-85, 30), (-90, 21), (-95, 18),
     (-105, 20), (-115, 30), (-125, 40), (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-48, -28), (-55, -35), (-60, -40), (-65, -45), (-70, -52), (-73, -50),
     (-73, -40), (-72, -30), (-70, -20), (-75, -15), (-80, -5)],
    [(-18, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15),
     (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -30), (20, -35),
     (15, -30), (12, -18), (9, -5), (9, 5), (0, 5), (-8, 5), (-15, 10)],
    [(0, 36), (10, 38), (15, 40), (20, 40), (25, 38), (30, 36), (35, 36), (40, 38),
     (45, 40), (50, 45), (55, 50), (60, 55), (65, 60), (70, 65), (75, 70), (80, 73),
     (90, 75), (100, 76), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 66), (170, 66), (178, 65), (170, 60), (160, 55), (150, 50), (140, 45),
     (135, 43), (130, 38), (127, 35), (122, 30), (120, 25), (115, 22), (110, 20),
     (105, 10), (100, 8), (95, 10), (90, 15), (85, 20), (80, 15), (75, 10),
     (70, 8), (65, 12), (60, 20), (55, 25), (50, 28), (48, 30), (45, 28), (40, 30),
     (35, 36), (30, 36), (25, 35), (20, 38), (15, 38), (10, 37), (5, 36), (0, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14),
     (122, -17), (118, -20), (113, -22)],
]

# story number -> (lon, lat) for map pins 1-13. Pins 11/12/13 nudged a few
# degrees so the circles do not overlap on this small stylised map.
PINS = {1: (121, 23.5), 2: (145, -37.8), 3: (71, 34.9), 4: (30.5, 50.4),
        5: (96, 21), 6: (-74, 40.7), 7: (-118.2, 34), 8: (158.5, 53),
        9: (-58, -51.7), 10: (-56.2, -34.9), 11: (54, 22), 12: (38, 29),
        13: (22, 32)}


def badge(d, x, y, text):
    f = F(SANS_B, 10)
    tw = d.textlength(text, font=f)
    w = tw + 10
    d.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=BADGE_COLORS[text])
    d.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def num_badge(d, x, y, n, r=11):
    d.ellipse([x - r, y - r, x + r, y + r], fill=NAVY, outline=(255, 255, 255), width=2)
    f = F(SANS_B, 10 if r <= 8 else 12)
    t = str(n)
    d.text((x - d.textlength(t, font=f) / 2, y - (6 if r <= 8 else 7)), t, font=f,
           fill=(255, 255, 255))


def build():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    M = 12
    CW = W - 2 * M  # 1000

    # ---- kicker bar
    d.rectangle([0, 0, W, 26], fill=NAVY)
    fk = F(SANS_B, 15)
    left = "THE WORLD IN ONE DAY"
    right = "40 STORIES · 11 REGIONS · 20 FIELDS"
    d.text((M, 5), left, font=fk, fill=(255, 255, 255))
    d.text((W - M - d.textlength(right, font=fk), 5), right, font=fk, fill=(255, 255, 255))
    d.text((W / 2 - d.textlength("ALL HAPPENED OR FIRST REPORTED SAT 28 NOV 2026", font=F(SANS, 11)) / 2,
            7), "ALL HAPPENED OR FIRST REPORTED SAT 28 NOV 2026",
           font=F(SANS, 11), fill=(200, 210, 235))

    # ---- masthead
    fm = fit_size(d, "Saturday 28 November 2026", SERIF_B, 62, CW)
    d.text((W / 2 - d.textlength("Saturday 28 November 2026", font=fm) / 2, 30),
           "Saturday 28 November 2026", font=fm, fill=INK)

    # ---- deck
    deck = "Taiwan votes, Victoria flips, Kunar school blast kills 10 — Russia claims 1,246 drones downed"
    fd = fit_size(d, deck, SERIF, 19, CW, floor=14)
    d.text((W / 2 - d.textlength(deck, font=fd) / 2, 100), deck, font=fd, fill=RED)

    # ---- region chips
    fc = F(SANS_B, 11)
    total = sum(d.textlength(t, font=fc) + 12 for t, _ in CHIPS) + 10 * 4
    assert total <= CW, "chips too wide: %d" % total
    x = M + (CW - total) / 2
    for text, col in CHIPS:
        tw = d.textlength(text, font=fc)
        d.rounded_rectangle([x, 128, x + tw + 12, 152], radius=4, fill=col)
        d.text((x + 6, 134), text, font=fc, fill=(255, 255, 255))
        x += tw + 12 + 4

    # ---- UTC strip
    d.rectangle([M, 156, M + CW, 178], fill=NAVY)
    fu = F(SANS_B, 11)
    fu2 = F(SANS, 11)
    total_u = (d.textlength("SATURDAY IN UTC", font=fu) + 18
               + sum(d.textlength(t, font=fu) + 4 + d.textlength(l, font=fu2) + 16
                     for t, l in UTC_EVENTS))
    assert total_u <= CW - 16, "UTC strip too wide: %d" % total_u
    x = M + 8
    d.text((x, 163), "SATURDAY IN UTC", font=fu, fill=(250, 220, 130))
    x += d.textlength("SATURDAY IN UTC", font=fu) + 18
    for i, (t, label) in enumerate(UTC_EVENTS):
        d.text((x, 163), t, font=fu, fill=(250, 220, 130))
        x += d.textlength(t, font=fu) + 4
        d.text((x, 163), label, font=fu2, fill=(255, 255, 255))
        x += d.textlength(label, font=fu2) + 16

    # ---- heroes
    hy, hh = 184, 200
    hw = (CW - 16) / 3
    for i, hro in enumerate(HEROES):
        x = M + i * (hw + 8)
        d.rectangle([x, hy, x + hw, hy + hh], fill=(255, 255, 255),
                    outline=(200, 195, 185), width=1)
        SCENES[hro["n"]](d, x + 1, hy + 1, hw - 2, 78)
        num_badge(d, x + 16, hy + 16, hro["n"])
        badge(d, x + hw - 82, hy + 8, hro["badge"])
        y = hy + 82
        ft = F(SANS_B, 11)
        d.text((x + 8, y), hro["tag"], font=ft, fill=RED)
        y += 14
        if hro["seatbar"]:
            # KMT 11 / DPP 10 / Ind 1 of 22, labels inside the bar
            bx = x + 8
            bw2 = hw - 16
            segs = [(11, (29, 78, 216), "KMT 11"), (10, (21, 128, 61), "DPP 10"),
                    (1, (150, 150, 150), "")]
            sx = bx
            for n, col, lab in segs:
                sw = bw2 * n / 22
                d.rectangle([sx, y, sx + sw, y + 12], fill=col)
                if lab:
                    d.text((sx + 4, y + 1), lab, font=F(SANS_B, 9), fill=(255, 255, 255))
                sx += sw
            y += 15
        fh = F(SANS_B, 19)
        lines = wrap(d, hro["head"], fh, hw - 16)
        y = draw_lines(d, lines, x + 8, y, fh, INK, 21, max_lines=2)
        fb = F(SANS, 12)
        blines = wrap(d, hro["body"], fb, hw - 16)
        y = draw_lines(d, blines, x + 8, y + 1, fb, (50, 50, 50), 13, max_lines=2)
        if y > hy + hh - 16:
            raise ValueError("hero %d body overflows: ends %d, meta at %d"
                             % (hro["n"], y, hy + hh - 16))
        d.text((x + 8, hy + hh - 16), hro["meta"], font=F(SANS, 10), fill=GRAY)

    # ---- cards, 2 rows x 5
    cy = 390
    cw = (CW - 20) / 5
    ch = 166
    for row in range(2):
        for col in range(5):
            c = CARDS[row * 5 + col]
            x = M + col * (cw + 5)
            y = cy + row * (ch + 6)
            d.rectangle([x, y, x + cw, y + ch], fill=(255, 255, 255),
                        outline=(200, 195, 185), width=1)
            c["scene"](d, x + 1, y + 1, cw - 2, 74)
            num_badge(d, x + 15, y + 15, c["n"])
            badge(d, x + cw - 78, y + 7, c["badge"])
            yy = y + 78
            ft = F(SANS_B, 10)
            d.text((x + 6, yy), c["tag"], font=ft, fill=RED)
            yy += 12
            fh = F(SANS_B, 15)
            lines = wrap(d, c["head"], fh, cw - 12)
            yy = draw_lines(d, lines, x + 6, yy, fh, INK, 17, max_lines=2)
            fb = F(SANS, 11)
            blines = wrap(d, c["body"], fb, cw - 12)
            yy = draw_lines(d, blines, x + 6, yy + 1, fb, (50, 50, 50), 12, max_lines=2)
            if yy > y + ch - 13:
                raise ValueError("card %d body overflows: ends %d, meta at %d"
                                 % (c["n"], yy, y + ch - 13))
            d.text((x + 6, y + ch - 13), c["meta"], font=F(SANS, 10), fill=GRAY)

    # ---- ALSO ON + map
    ay = 734
    ah = 196
    d.rectangle([M, ay, M + CW, ay + ah], fill=(255, 255, 255), outline=(200, 195, 185), width=1)
    d.text((M + 8, ay + 6), "ALSO ON SATURDAY 28 NOVEMBER — 27 MORE STORIES, EACH WITH ITS SOURCE",
           font=F(SANS_B, 12), fill=INK)
    map_x, map_y, map_w, map_h = M + CW - 330, ay + 26, 322, ah - 32
    # briefs, 2 columns x 14 rows
    fb = F(SANS, 11)
    col_w = (map_x - M - 16) / 2
    for i, (n, txt) in enumerate(BRIEFS):
        col = 0 if i < 14 else 1
        row = i if i < 14 else i - 14
        bx = M + 8 + col * (col_w + 8)
        by = ay + 26 + row * 12
        line = "%d  %s" % (n, txt)
        one_line(d, line, fb, col_w, "brief %d" % n)
        d.text((bx, by), line, font=fb, fill=INK)
    # map
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], fill=(207, 224, 232))
    d.text((map_x + 6, map_y + 4), "WHERE IT HAPPENED — pins = story no.",
           font=F(SANS_B, 10), fill=INK)

    def proj(lon, lat):
        px = map_x + (lon + 180) / 360 * map_w
        py = map_y + 18 + (85 - lat) / 145 * (map_h - 22)
        return px, py

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(216, 201, 163),
                  outline=(180, 165, 125))
    for n, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        num_badge(d, px, py, n, r=8)
    # Tiangong = story 14, in orbit
    sx, sy = map_x + map_w - 34, map_y + 20
    d.ellipse([sx - 8, sy - 4, sx + 8, sy + 4], fill=(120, 120, 120))
    d.rectangle([sx - 16, sy - 2, sx - 8, sy + 2], fill=(90, 90, 160))
    d.rectangle([sx + 8, sy - 2, sx + 16, sy + 2], fill=(90, 90, 160))
    d.text((map_x + 6, map_y + map_h - 14), "14 = Tiangong, in orbit. Stylised map — positions simplified.",
           font=F(SANS, 9), fill=GRAY)

    # ---- DATE CHECK
    dy = 936
    d.rectangle([M, dy, M + CW, dy + 52], outline=RED, width=2, fill=(255, 245, 245))
    fdc = F(SANS_B, 12)
    d.text((M + 8, dy + 5), "DATE CHECK", font=fdc, fill=RED)
    fdt = F(SANS, 12)
    rest = ("Other days' news, left out: Black Friday sales (Fri 27) · China stocks soar (Fri 27) · "
            "S&P France outlook cut (Fri 27) · Pacific Archer strike (Thu 26) · Macy's postponement "
            "decided (Wed 25) · Spain votes (Sun 29) · Qatar GP race (Sun 29) · MotoGP farewell (Sun 29)")
    lines = wrap(d, rest, fdt, CW - 16)
    draw_lines(d, lines, M + 8, dy + 22, fdt, INK, 15, max_lines=2)

    # ---- legend
    ly = 994
    lx = M
    for text, col in [("OFFICIAL", NAVY), ("CONFIRMED", TEAL), ("REPORTED", SLATEGRAY),
                      ("CLAIM", ORANGE), ("DISPUTED", DARKRED)]:
        f = F(SANS_B, 10)
        tw = d.textlength(text, font=f)
        d.rectangle([lx, ly, lx + tw + 10, ly + 14], fill=col)
        d.text((lx + 5, ly + 2), text, font=f, fill=(255, 255, 255))
        lx += tw + 10 + 6
        d.text((lx, ly + 2), {"OFFICIAL": "an authority's word", "CONFIRMED": "2+ outlets",
                              "REPORTED": "one outlet", "CLAIM": "one side, unverified",
                              "DISPUTED": "contested"}[text], font=F(SANS, 10), fill=GRAY)
        lx += d.textlength({"OFFICIAL": "an authority's word", "CONFIRMED": "2+ outlets",
                            "REPORTED": "one outlet", "CLAIM": "one side, unverified",
                            "DISPUTED": "contested"}[text], font=F(SANS, 10)) + 14

    # ---- sources footer
    src = ("Sources (28 Nov reports): AP, AFP, Reuters, USGS, Focus Taiwan, ABC, Guardian, "
           "Formula1.com, FIFA, Xinhua.  † = single source (REPORTED).  All art drawn; no photograph used.")
    one_line(d, src, F(SANS, 10), CW, "sources")
    d.text((M, 1012), src, font=F(SANS, 10), fill=GRAY)

    return im


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img = build()
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")
