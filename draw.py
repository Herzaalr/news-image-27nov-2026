#!/usr/bin/env python3
"""Render THE WORLD — Friday 27 November 2026: a 1024x1024 newspaper
front page summing up one day's world news in a single image.

Every story below happened, or was first reported, on Friday 27 November
2026 (any time zone), verified against AP, Reuters, BBC, WSJ and other
named sources the morning of 29 Nov 2026. No invented facts, no quotes
that were not reported, no speculation shown as fact.

Deterministic: fixed seed, fixed fonts, no timestamps, no network.
Run:  python3 draw.py            -> writes entry.png next to this file
Requires Pillow (PIL) for rendering only; the submitted program (main.ts)
is stdlib-only and just copies entry.png.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
SEED = 20261127

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")

PAPER = (247, 242, 231)
INK = (20, 20, 20)
NAVY = (20, 33, 61)
RED = (180, 35, 24)
RED_DK = (140, 24, 16)
GOLD = (201, 162, 39)
TILE_BG = (255, 255, 255)
TILE_LINE = (216, 210, 192)
MUTED = (90, 86, 76)
TEAL = (14, 116, 110)
SKY = (158, 196, 222)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, fnt, fill, lh):
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=fnt, fill=fill)
    return y + len(lines) * lh


def fit_lines(d, text, fnt, max_w, max_lines):
    """Wrap text and hard-cap to max_lines, ellipsising the last line."""
    lines = wrap(d, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while len(lines) > 1 and d.textlength(lines[-1] + "…", font=fnt) > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] = lines[-1] + "…"
    return lines


# ---------------------------------------------------------------- scenes
# Each scene draws inside a (w x h) band at (x, y). Coordinates are fixed;
# the only randomness is a seeded RNG for star fields.

def scene_ship(d, x, y, w, h, rng):
    # Gulf of Oman: dark sea, bulk carrier, jet overhead
    d.rectangle([x, y, x + w, y + h], fill=(24, 48, 84))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(16, 74, 110))
    for i in range(7):
        wx = x + 12 + i * 44
        d.line([wx, y + h - 12, wx + 22, y + h - 6], fill=(255, 255, 255),
               width=2)
    # hull + containers
    d.polygon([(x + 60, y + 34), (x + 260, y + 34), (x + 244, y + 52),
               (x + 76, y + 52)], fill=(60, 60, 66))
    for i, c in enumerate([(178, 34, 34), (201, 162, 39), (40, 90, 160),
                           (14, 116, 110)]):
        d.rectangle([x + 84 + i * 42, y + 14, x + 120 + i * 42, y + 34],
                    fill=c)
    # jet + dashed flight path
    d.polygon([(x + 236, y + 2), (x + 276, y + 8), (x + 236, y + 12)],
              fill=(220, 220, 220))
    for i in range(6):
        d.line([x + 200 - i * 14, y + 8, x + 192 - i * 14, y + 8],
               fill=(255, 214, 90), width=2)


def scene_interview(d, x, y, w, h, rng):
    # Kyiv interview: desk, microphones, three small flags
    d.rectangle([x, y, x + w, y + h], fill=(38, 58, 96))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(120, 72, 32))
    d.rectangle([x, y + h - 16, x + w, y + h - 12], fill=(226, 196, 150))
    # three flags on the desk: Ukraine, US, Russia
    flag_cols = [[(0, 91, 187), (255, 213, 0)],
                 [(178, 34, 34), (255, 255, 255)],
                 [(255, 255, 255), (0, 57, 166)]]
    for i, cols in enumerate(flag_cols):
        fx = x + 44 + i * 104
        d.line([fx, y + 6, fx, y + 30], fill=(240, 240, 240), width=3)
        d.rectangle([fx, y + 6, fx + 44, y + 18], fill=cols[0])
        d.rectangle([fx, y + 18, fx + 44, y + 30], fill=cols[1])
    # speaker behind the desk + microphone
    d.ellipse([x + 138, y + 28, x + 168, y + 46], fill=(232, 214, 180))
    d.rectangle([x + 130, y + 46, x + 176, y + h - 16], fill=(30, 30, 34))
    d.line([x + 196, y + h - 16, x + 214, y + 30], fill=(200, 200, 200),
           width=3)
    d.ellipse([x + 208, y + 24, x + 222, y + 38], fill=(20, 20, 20))


def scene_court(d, x, y, w, h, rng):
    # Supreme Court of Canada: columns, pediment, maple leaf
    d.rectangle([x, y, x + w, y + h], fill=(72, 84, 96))
    d.polygon([(x + 30, y + 14), (x + w - 30, y + 14), (x + w // 2, y + 2)],
              fill=(226, 214, 180))
    for i in range(5):
        cx = x + 52 + i * 56
        d.rectangle([cx - 8, y + 18, cx + 8, y + h - 12],
                    fill=(240, 234, 214))
    d.rectangle([x + 20, y + h - 12, x + w - 20, y + h - 4],
                fill=(226, 214, 180))
    # maple leaf (stylised) on a white disc
    lx, ly = x + w - 56, y + 30
    d.ellipse([lx - 18, ly - 14, lx + 18, ly + 18], fill=(255, 255, 255))
    d.polygon([(lx, ly - 12), (lx + 4, ly - 4), (lx + 12, ly - 6),
               (lx + 8, ly + 2), (lx + 12, ly + 6), (lx + 3, ly + 6),
               (lx + 2, ly + 14), (lx - 2, ly + 14), (lx - 3, ly + 6),
               (lx - 12, ly + 6), (lx - 8, ly + 2), (lx - 12, ly - 6),
               (lx - 4, ly - 4)], fill=(178, 34, 34))


def scene_eu(d, x, y, w, h, rng):
    # Brussels summit table: EU stars, empty chairs, unsigned papers
    d.rectangle([x, y, x + w, y + h], fill=(20, 40, 110))
    cx, cy, r = x + 70, y + 32, 22
    for k in range(12):
        a = math.radians(k * 30 - 90)
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        d.ellipse([sx - 2.5, sy - 2.5, sx + 2.5, sy + 2.5],
                  fill=(255, 214, 90))
    # long table with papers, no signatures
    d.rectangle([x + 130, y + 34, x + w - 12, y + 46], fill=(120, 72, 32))
    d.rectangle([x + 136, y + 46, x + 142, y + h - 6], fill=(90, 54, 24))
    d.rectangle([x + w - 24, y + 46, x + w - 18, y + h - 6],
                fill=(90, 54, 24))
    for i in range(3):
        px = x + 150 + i * 52
        d.rectangle([px, y + 22, px + 40, y + 34], fill=(255, 255, 255))
        d.line([px + 6, y + 27, px + 34, y + 27], fill=(180, 180, 180),
               width=1)
    # three empty chairs
    for i in range(3):
        chx = x + 150 + i * 52
        d.rectangle([chx + 8, y + 48, chx + 32, y + 56], fill=(200, 200, 200))


def scene_markets(d, x, y, w, h, rng):
    # Wall Street + Black Friday: rising bars, arrow, shopping bag
    d.rectangle([x, y, x + w, y + h], fill=(16, 74, 54))
    for i, bh in enumerate([14, 22, 18, 30, 26, 40]):
        bx = x + 18 + i * 26
        d.rectangle([bx, y + h - 10 - bh, bx + 16, y + h - 10],
                    fill=(38, 160, 120))
    pts = [(x + 16, y + 44), (x + 90, y + 38), (x + 150, y + 30),
           (x + 210, y + 20), (x + 268, y + 8)]
    d.line(pts, fill=(255, 214, 90), width=4, joint="curve")
    d.polygon([(x + 268, y + 8), (x + 252, y + 6), (x + 264, y + 20)],
              fill=(255, 214, 90))
    # shopping bag
    bx, by = x + 252, y + 26
    d.rectangle([bx, by, bx + 42, by + 30], fill=(255, 255, 255))
    d.arc([bx + 10, by - 8, bx + 32, by + 10], start=180, end=360,
          fill=(255, 255, 255), width=3)
    d.text((bx + 6, by + 8), "$13bn", font=font(SANS_B, 13), fill=(16, 74, 54))


def scene_cloud(d, x, y, w, h, rng):
    # Cloud One breach: cloud, red crack, open padlock
    d.rectangle([x, y, x + w, y + h], fill=(24, 48, 84))
    # server racks
    for i in range(3):
        rx = x + 14 + i * 30
        d.rectangle([rx, y + 30, rx + 22, y + h - 8], fill=(60, 60, 66))
        for j in range(3):
            d.rectangle([rx + 4, y + 36 + j * 9, rx + 18, y + 41 + j * 9],
                        fill=(38, 160, 120) if j != 1 else (178, 34, 34))
    # cloud
    cx, cy = x + 210, y + 26
    for ox, oy, r in [(-30, 6, 16), (0, -6, 20), (28, 6, 16), (0, 10, 18)]:
        d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r],
                  fill=(220, 228, 240))
    # red crack through the cloud
    d.line([(cx - 8, cy - 14), (cx + 2, cy - 2), (cx - 4, cy + 8),
            (cx + 8, cy + 18)], fill=(220, 40, 30), width=3)
    # open padlock
    d.rectangle([x + 262, y + 40, x + 292, y + 56], fill=(201, 162, 39))
    d.arc([x + 266, y + 28, x + 288, y + 46], start=180, end=330,
          fill=(201, 162, 39), width=3)


def scene_courtroom(d, x, y, w, h, rng):
    # OpenAI v Apple: an apple, a chip, lightning between them
    d.rectangle([x, y, x + w, y + h], fill=(30, 30, 34))
    # apple
    ax, ay = x + 66, y + 32
    d.ellipse([ax - 22, ay - 14, ax + 22, ay + 18], fill=(220, 40, 40))
    d.ellipse([ax - 22, ay - 14, ax - 2, ay + 18], fill=(180, 30, 30))
    d.line([ax, ay - 14, ax + 4, ay - 24], fill=(120, 72, 32), width=3)
    d.ellipse([ax + 4, ay - 26, ax + 20, ay - 16], fill=(38, 160, 120))
    # chip
    cx, cy = x + 236, y + 32
    d.rectangle([cx - 22, cy - 22, cx + 22, cy + 22], fill=(20, 33, 61),
                outline=(255, 214, 90), width=2)
    d.rectangle([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 214, 90))
    for k in range(3):
        d.line([cx - 14 + k * 14, cy - 30, cx - 14 + k * 14, cy - 22],
               fill=(200, 200, 200), width=2)
        d.line([cx - 14 + k * 14, cy + 22, cx - 14 + k * 14, cy + 30],
               fill=(200, 200, 200), width=2)
    # lightning bolt between
    d.polygon([(x + 150, y + 6), (x + 138, y + 30), (x + 150, y + 30),
               (x + 140, y + 56), (x + 162, y + 26), (x + 150, y + 26)],
              fill=(255, 214, 90))


def scene_gavel(d, x, y, w, h, rng):
    # Mombasa court: gavel and sound block
    d.rectangle([x, y, x + w, y + h], fill=(96, 52, 44))
    d.rectangle([x + 30, y + h - 16, x + w - 30, y + h - 6],
                fill=(120, 72, 32))
    # gavel head + handle, diagonal
    d.polygon([(x + 90, y + 8), (x + 190, y + 8), (x + 190, y + 26),
               (x + 90, y + 26)], fill=(226, 196, 150))
    d.line([x + 140, y + 26, x + 140, y + h - 16], fill=(226, 196, 150),
           width=8)
    # sound block
    d.ellipse([x + 210, y + h - 30, x + 270, y + h - 14],
              fill=(60, 36, 24))
    # scales of justice, small
    sx, sy = x + 40, y + 34
    d.line([sx, sy, sx, sy + 16], fill=(201, 162, 39), width=2)
    d.line([sx - 12, sy, sx + 12, sy], fill=(201, 162, 39), width=2)
    d.ellipse([sx - 16, sy + 14, sx - 6, sy + 20], fill=(201, 162, 39))
    d.ellipse([sx + 6, sy + 14, sx + 16, sy + 20], fill=(201, 162, 39))


def scene_bike(d, x, y, w, h, rng):
    # Valencia: motorcycle, checkered flag, number 93
    d.rectangle([x, y, x + w, y + h], fill=(16, 12, 32))
    d.ellipse([x + w - 92, y + 4, x + w - 28, y + 58], fill=(255, 94, 120))
    d.ellipse([x + w - 84, y + 12, x + w - 36, y + 50], fill=(255, 170, 60))
    # checkered flag
    fx, fy = x + 16, y + 6
    for r in range(3):
        for c in range(4):
            col = (255, 255, 255) if (r + c) % 2 == 0 else (20, 20, 20)
            d.rectangle([fx + c * 10, fy + r * 10, fx + c * 10 + 10,
                         fy + r * 10 + 10], fill=col)
    d.line([fx, fy, fx, fy + 44], fill=(200, 200, 200), width=3)
    # road
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(40, 40, 44))
    for i in range(6):
        d.rectangle([x + 10 + i * 52, y + h - 9, x + 34 + i * 52,
                     y + h - 5], fill=(255, 214, 90))
    # motorcycle silhouette
    bx, by = x + 150, y + 34
    d.ellipse([bx - 34, by + 8, bx - 10, by + 28], fill=(10, 10, 10))
    d.ellipse([bx + 22, by + 8, bx + 46, by + 28], fill=(10, 10, 10))
    d.line([bx - 22, by + 18, bx + 34, by + 18], fill=(220, 40, 40),
           width=5)
    d.line([bx - 22, by + 18, bx - 4, by - 6], fill=(220, 40, 40), width=4)
    d.line([bx + 34, by + 18, bx + 14, by - 8], fill=(220, 40, 40), width=4)
    d.text((bx - 6, by - 2), "93", font=font(SANS_B, 16), fill=(255, 255, 255))


SCENES = [scene_ship, scene_interview, scene_court, scene_eu, scene_markets,
          scene_cloud, scene_courtroom, scene_gavel, scene_bike]

TILES = [
    ("US JET DISABLES SHIP AT IRAN BLOCKADE",
     "Pacific Archer hit in the Gulf of Oman after trying to run the naval blockade; 15th vessel disabled.",
     "AP / US CENTRAL COMMAND"),
    ("ZELENSKYY: TRUMP'S 'FRIEND' FOR PUTIN IS STRANGE",
     "Kyiv leader questions the US approach in a BBC interview; Trump says he wants a deal, not a feud.",
     "BBC / AP"),
    ("CANADA TOP COURT UPHOLDS QUEBEC BILL 21",
     "Supreme Court backs the 2019 ban on religious symbols for public workers; legislators exempt.",
     "AP / WSJ"),
    ("EU SUMMIT ENDS WITH NO BUDGET DEAL",
     "27 leaders leave Brussels after midnight with no 2028-34 budget or 45bn euro Ukraine loan; try again in Dec.",
     "EUROPEAN COUNCIL"),
    ("WALL ST'S BEST WEEK IN OVER A YEAR",
     "S&P 500 +1.6% on Black Friday; Nasdaq +2.3%; online sales near $13bn, Adobe says.",
     "AP / ADOBE"),
    ("HACKERS BREACH US AIR FORCE CLOUD",
     "Reuters: intruders reached Cloud One's control plane; Cyber Command called in; who did it unknown.",
     "REUTERS"),
    ("OPENAI COUNTERSUES APPLE",
     "Trade-secret theft and supplier pressure alleged in a California court; Apple sued first in July.",
     "BLOOMBERG"),
    ("KENYA CULT LEADER GUILTY OF 123 DEATHS",
     "Mombasa court convicts Paul Mackenzie of manslaughter over Shakahola fasts; 29 others also guilty.",
     "REUTERS"),
    ("MARQUEZ RETIRES AFTER EIGHTH TITLE",
     "Eight-time MotoGP champion quits days after equalling the record; Valencia is his last race.",
     "BBC SPORT"),
]

PANEL = [
    ("10", "Storm cleanup: 500,000 still without power",
     "Black Friday blackouts linger on the East Coast after the Thanksgiving nor'easter.",
     "NY POST"),
    ("11", "Lebanon bids to keep UN peacekeepers on",
     "PM Salam: France is drafting a plan to extend some UNIFIL work past year's end.",
     "AP"),
    ("12", "Forest beat Chelsea 3-2",
     "Gibbs-White scores twice at the City Ground; Chelsea's third straight defeat.",
     "REUTERS"),
    ("13", "US goods deficit hits $149.5bn",
     "October imports at a record $365.3bn, the Census Bureau reports on Friday.",
     "CENSUS"),
]

STRIP = [
    ("Pakistan, Turkey back Saudi Arabia vs Houthis", "AP"),
    ("Mexico protests DEA tip line to US", "AP"),
    ("SAP confirms security incident", "BLEEPINGCOMPUTER"),
    ("Antarctic sea ice hits record daily lows", "ANTARCTIC PROGRAM"),
    ("Spain's leaders hold final TV debate", "BBC"),
    ("Taiwan votes Saturday; 30 Chinese jets circle", "BBC"),
    ("Victoria goes to the polls", "JOURNAL OF OCCURRENCES"),
    ("India cabinet clears women's quota bills", "DECCAN CHRONICLE"),
    ("Putin approves $609bn defence budget", "DECCAN CHRONICLE"),
    ("Houthi strike in Yemen kills 11", "AP"),
    ("Congo Ebola outbreak passes 12,000 cases", "AP"),
    ("India v NZ: 2nd Test, NZ 246/5 on day 1", "DECCAN CHRONICLE"),
]


def draw_world_map(d, x, y, w, h, dots):
    """Schematic world map: rough continent blobs + numbered story dots."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 240))
    d.rectangle([x, y, x + w, y + h], outline=TILE_LINE, width=1)
    for gx in range(x + 40, x + w, 40):
        d.line([gx, y, gx, y + h], fill=(190, 210, 222), width=1)
    for gy in range(y + 24, y + h, 24):
        d.line([x, gy, x + w, gy], fill=(190, 210, 222), width=1)
    land = (122, 158, 110)
    d.polygon([(x + 18, y + 26), (x + 96, y + 16), (x + 118, y + 34),
               (x + 96, y + 58), (x + 60, y + 78), (x + 30, y + 62),
               (x + 14, y + 44)], fill=land)
    d.polygon([(x + 88, y + 84), (x + 118, y + 84), (x + 122, y + 112),
               (x + 104, y + 138), (x + 92, y + 112)], fill=land)
    d.polygon([(x + 196, y + 22), (x + 232, y + 16), (x + 244, y + 34),
               (x + 226, y + 52), (x + 200, y + 46)], fill=land)
    d.polygon([(x + 200, y + 58), (x + 244, y + 58), (x + 258, y + 84),
               (x + 238, y + 112), (x + 214, y + 96), (x + 198, y + 76)],
              fill=land)
    d.polygon([(x + 248, y + 18), (x + 340, y + 12), (x + 392, y + 26),
               (x + 380, y + 58), (x + 330, y + 74), (x + 290, y + 62),
               (x + 258, y + 48)], fill=land)
    d.polygon([(x + 336, y + 102), (x + 378, y + 100), (x + 386, y + 118),
               (x + 352, y + 126), (x + 334, y + 114)], fill=land)
    for num, fx, fy in dots:
        cx, cy = x + int(fx * w), y + int(fy * h)
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=RED,
                  outline=(255, 255, 255), width=2)
        tw = d.textlength(num, font=font(SANS_B, 11))
        d.text((cx - tw / 2, cy - 8), num, font=font(SANS_B, 11),
               fill=(255, 255, 255))


def main():
    rng = random.Random(SEED)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = font(SERIF_B, 52)
    f_date = font(SANS_B, 15)
    f_tick = font(SANS_B, 13)
    f_head = font(SANS_B, 15)
    f_sum = font(SANS, 12)
    f_src = font(SANS_B, 10)
    f_panel_h = font(SANS_B, 15)
    f_panel_head = font(SANS_B, 13)
    f_panel_sum = font(SANS, 11)
    f_strip_h = font(SANS_B, 11)
    f_strip_s = font(SANS_B, 9)
    f_foot = font(SANS, 10)

    # ---- masthead
    d.rectangle([0, 0, W, 86], fill=NAVY)
    d.rectangle([0, 86, W, 89], fill=GOLD)
    title = "THE WORLD"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 4), title, font=f_mast, fill=(255, 255, 255))
    date_line = "FRIDAY 27 NOVEMBER 2026  •  25 STORIES  •  ONE DAY"
    dw = d.textlength(date_line, font=f_date)
    d.text(((W - dw) / 2, 62), date_line, font=f_date, fill=(255, 214, 90))

    # ---- ticker strip
    d.rectangle([0, 89, W, 112], fill=(255, 255, 255))
    d.line([0, 112, W, 112], fill=TILE_LINE, width=1)
    tick = "GULF OF OMAN  •  KYIV  •  OTTAWA  •  BRUSSELS  •  NEW YORK  •  MOMBASA  •  VALENCIA"
    tw2 = d.textlength(tick, font=f_tick)
    d.text(((W - tw2) / 2, 95), tick, font=f_tick, fill=NAVY)

    # ---- 3x3 tile grid
    gx0, gy0, tw_, th, gap = 14, 120, 324, 184, 12
    for i, (headline, summary, src) in enumerate(TILES):
        col, row = i % 3, i // 3
        x = gx0 + col * (tw_ + gap)
        y = gy0 + row * (th + 10)
        d.rectangle([x, y, x + tw_, y + th], fill=TILE_BG, outline=TILE_LINE,
                    width=1)
        SCENES[i](d, x + 1, y + 1, tw_ - 2, 62, rng)
        d.ellipse([x + 8, y + 8, x + 28, y + 28], fill=RED,
                  outline=(255, 255, 255), width=2)
        num = str(i + 1)
        nw = d.textlength(num, font=font(SANS_B, 11))
        d.text((x + 18 - nw / 2, y + 11), num, font=font(SANS_B, 11),
               fill=(255, 255, 255))
        tx = x + 10
        lines = wrap(d, headline, f_head, tw_ - 20)
        yy = text_block(d, tx, y + 70, lines[:3], f_head, INK, 18)
        slines = wrap(d, summary, f_sum, tw_ - 20)
        text_block(d, tx, yy + 3, slines[:3], f_sum, (52, 50, 44), 15)
        d.text((tx, y + th - 18), src, font=f_src, fill=RED_DK)

    # ---- ALSO TODAY panel
    py0, ph = 700, 162
    d.rectangle([14, py0, 1010, py0 + ph], fill=TILE_BG, outline=TILE_LINE,
                width=1)
    d.rectangle([14, py0, 1010, py0 + 26], fill=RED)
    d.text((24, py0 + 4), "ALSO TODAY", font=f_panel_h, fill=(255, 255, 255))
    d.text((560, py0 + 6), "WHERE IT HAPPENED", font=font(SANS_B, 11),
           fill=(255, 214, 90))
    sy = py0 + 26
    for i, (num, headline, summary, src) in enumerate(PANEL):
        yy = sy + i * 34
        if i:
            d.line([24, yy, 566, yy], fill=TILE_LINE, width=1)
        d.ellipse([24, yy + 7, 44, yy + 27], fill=NAVY)
        nw = d.textlength(num, font=font(SANS_B, 11))
        d.text((34 - nw / 2, yy + 10), num, font=font(SANS_B, 11),
               fill=(255, 255, 255))
        d.text((52, yy + 2), headline, font=f_panel_head, fill=INK)
        d.text((52, yy + 18), summary, font=f_panel_sum, fill=(52, 50, 44))
        sw = d.textlength(src, font=f_src)
        d.text((566 - sw, yy + 2), src, font=f_src, fill=RED_DK)
    draw_world_map(d, 582, sy + 4, 420, ph - 34,
                   [("10", 0.10, 0.30), ("11", 0.60, 0.44),
                    ("12", 0.48, 0.28), ("13", 0.22, 0.52)])

    # ---- headline strip: 12 one-liners, 2 rows of 6
    st_y, st_h = 872, 124
    d.rectangle([14, st_y, 1010, st_y + st_h], fill=TILE_BG,
                outline=TILE_LINE, width=1)
    d.rectangle([14, st_y, 1010, st_y + 22], fill=NAVY)
    d.text((24, st_y + 3), "MORE TODAY — 12 IN BRIEF", font=font(SANS_B, 12),
           fill=(255, 255, 255))
    cell_w = (1010 - 14) // 6
    f_strip_h = font(SANS_B, 10)
    for i, (headline, src) in enumerate(STRIP):
        col, row = i % 6, i // 6
        cx = 14 + col * cell_w
        cy = st_y + 22 + row * 51
        if col:
            d.line([cx, cy + 3, cx, cy + 48], fill=TILE_LINE, width=1)
        if row:
            d.line([cx + 2, cy, cx + cell_w - 2, cy], fill=TILE_LINE, width=1)
        lines = fit_lines(d, headline, f_strip_h, cell_w - 14, 2)
        text_block(d, cx + 7, cy + 3, lines, f_strip_h, INK, 13)
        d.text((cx + 7, cy + 32), src, font=f_strip_s, fill=RED_DK)

    # ---- footer
    foot = ("All 25 stories happened or were first reported on Friday 27 November 2026.  "
            "Sources as named on each item.")
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, 1002), foot, font=f_foot, fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
