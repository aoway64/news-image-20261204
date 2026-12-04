#!/usr/bin/env python3
"""Draw Friday 4 December 2026 world news as one image (1200x1500 PNG).

Built for MF-20261204-01 / news-image-20261204, program/v1, Python 3.13.
Every headline below was reported on 4 December 2026 (checked that morning
against live news round-ups). No network, no randomness, no borrowed image:
all shapes and text are drawn here with Pillow + a system sans font.
Output: /output/entry.png
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 1500
OUT = "/output/entry.png"

PAPER = (248, 244, 233)
INK = (22, 22, 22)
RED = (179, 38, 30)
BLUE = (29, 78, 216)
TEAL = (13, 110, 110)
GREY = (96, 92, 82)
LIGHT = (255, 255, 255)
AMBER = (245, 158, 11)
SKY = (178, 205, 235)

CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


def font(bold, size):
    for path in CANDIDATES:
        if ("Bold" in path) == bold and os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, text, fnt, x, y, max_w, leading, fill=INK):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def burst(draw, cx, cy, r, fill, outline):
    pts = []
    for i in range(24):
        ang = math.pi * i / 12
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill, outline=outline)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
MX = 40

# ---- masthead ----
d.text((MX, 28), "THE WORLD IN ONE IMAGE", font=font(True, 66), fill=INK)
d.text((MX, 108), "FRIDAY, 4 DECEMBER 2026", font=font(True, 32), fill=RED)
d.text((W - MX - 330, 112), "SIX STORIES  •  ONE DAY", font=font(True, 24), fill=GREY)
d.line([(MX, 156), (W - MX, 156)], fill=INK, width=5)
d.line([(MX, 164), (W - MX, 164)], fill=RED, width=2)

# ---- lead: Kyiv strike ----
ly = 184
d.rectangle([MX, ly, W - MX, 560], outline=INK, width=2)
d.text((MX + 18, ly + 14), "LEAD STORY  —  UKRAINE", font=font(True, 22), fill=RED)
d.text((MX + 18, ly + 46), "RUSSIAN STRIKE HITS", font=font(True, 52), fill=INK)
d.text((MX + 18, ly + 104), "KYIV SHOPPING MALL", font=font(True, 52), fill=INK)
lead = ("A Russian aerial attack struck a shopping mall in Kyiv, killing "
        "four people — the third straight day of strikes on Ukraine. "
        "A strike also hit the German embassy compound.")
y = para(d, lead, font(False, 24), MX + 18, ly + 176, 620, 32)
d.text((MX + 18, ly + 312), "4 KILLED  •  3RD DAY OF STRIKES", font=font(True, 26), fill=RED)
# skyline + burst graphic, right side
gx0, gy0, gx1, gy1 = 760, ly + 170, W - MX - 18, 560 - 18
d.rectangle([gx0, gy0, gx1, gy1], fill=SKY)
for bx, bw, bh in [(775, 70, 90), (855, 55, 130), (920, 65, 80), (995, 50, 110)]:
    d.rectangle([bx, gy1 - bh, bx + bw, gy1], fill=(52, 68, 88))
burst(d, 890, gy0 + 62, 58, AMBER, (180, 83, 9))
d.ellipse([868, gy0 + 40, 912, gy0 + 84], fill=RED)
d.text((881, gy0 + 48), "!", font=font(True, 30), fill=LIGHT)

# ---- row 1: Nvidia | India ----
ry = 584
rh = 330
for x0, x1 in [(MX, 588), (612, W - MX)]:
    d.rectangle([x0, ry, x1, ry + rh], outline=INK, width=2)
# Nvidia
d.text((MX + 16, ry + 12), "TECH  —  UNITED STATES", font=font(True, 20), fill=BLUE)
d.text((MX + 16, ry + 42), "NVIDIA CHIPS", font=font(True, 40), fill=INK)
d.text((MX + 16, ry + 88), "SMUGGLED TO CHINA", font=font(True, 40), fill=INK)
para(d, "CEO Jensen Huang told a US Senate committee that computers "
        "containing Nvidia AI chips were diverted to China through a "
        "complex supply chain.",
     font(False, 22), MX + 16, ry + 142, 500, 29)
d.rectangle([MX + 16, ry + 262, MX + 516, ry + 300], fill=INK)
d.text((MX + 30, ry + 270), "CHIP  •  AI  •  SENATE HEARING", font=font(True, 20), fill=LIGHT)
# India
d.text((628, ry + 12), "POLITICS  —  INDIA", font=font(True, 20), fill=RED)
d.text((628, ry + 42), "WOMEN'S SEATS", font=font(True, 40), fill=INK)
d.text((628, ry + 88), "BILL PASSES", font=font(True, 40), fill=INK)
para(d, "Parliament passed bills on women's reservation and delimitation: "
        "the Rajya Sabha voted 177–65. States must now ratify them.",
     font(False, 22), 628, ry + 142, 500, 29)
d.text((628, ry + 262), "177–65  •  RAJYA SABHA", font=font(True, 26), fill=RED)

# ---- row 2: Nobel | El Nino ----
ry = 938
for x0, x1 in [(MX, 588), (612, W - MX)]:
    d.rectangle([x0, ry, x1, ry + rh], outline=INK, width=2)
# Nobel
d.text((MX + 16, ry + 12), "NORWAY  —  NOBEL PRIZE", font=font(True, 20), fill=TEAL)
d.text((MX + 16, ry + 42), "PEACE PRIZE CHIEF", font=font(True, 40), fill=INK)
d.text((MX + 16, ry + 88), "IS OUSTED", font=font(True, 40), fill=INK)
para(d, "Norway declined to give Nobel Peace Prize committee head "
        "Jorgen Watne Frydnes a second term. Trump called the prize "
        "'politically controlled'.",
     font(False, 22), MX + 16, ry + 142, 500, 29)
d.ellipse([MX + 16, ry + 262, MX + 76, ry + 322], fill=AMBER, outline=(180, 83, 9))
d.text((MX + 34, ry + 276), "N", font=font(True, 30), fill=INK)
d.text((MX + 92, ry + 278), "A RARE REBUKE IN OSLO", font=font(True, 20), fill=GREY)
# El Nino
d.text((628, ry + 12), "CLIMATE  —  WORLD WEATHER", font=font(True, 20), fill=TEAL)
d.text((628, ry + 42), "SUPER EL NINO", font=font(True, 40), fill=INK)
d.text((628, ry + 88), "TO LAST INTO 2027", font=font(True, 40), fill=INK)
para(d, "The World Meteorological Organization says the supersized "
        "El Nino will persist into 2027, prolonging extreme-weather "
        "risk around the world.",
     font(False, 22), 628, ry + 142, 500, 29)
for i, wx in enumerate(range(628, 1128, 60)):
    d.arc([wx, ry + 268, wx + 50, ry + 300], 0, 180, fill=BLUE, width=3)
d.text((628, ry + 300), "", font=font(False, 20), fill=INK)

# ---- bottom strip: chess + also today ----
by = 1292
d.rectangle([MX, by, W - MX, 1430], outline=INK, width=2)
d.text((MX + 16, by + 10), "SPORT  —  WORLD CHESS, GENEVA", font=font(True, 20), fill=BLUE)
d.text((MX + 16, by + 38), "GUKESH DRAWS GAME 7", font=font(True, 34), fill=INK)
d.text((MX + 16, by + 80), "Champion D Gukesh held Javokhir Sindarov, ending a two-game losing run.",
       font=font(False, 20), fill=INK)
# mini chessboard
bx, byy = 1010, by + 8
for r in range(4):
    for c in range(4):
        d.rectangle([bx + c * 26, byy + r * 26, bx + c * 26 + 26, byy + r * 26 + 26],
                    fill=INK if (r + c) % 2 == 0 else LIGHT, outline=GREY)
d.text((bx + 8, byy + 108), "8x8", font=font(True, 16), fill=GREY)

# ---- footer: also today ----
fy = 1452
d.text((MX, fy), "ALSO TODAY:  Rubio warns on widening Ukraine war at NATO  •  UN seeks $2.8bn for Africa hunger  •  5.5 quake in Turkey",
       font=font(False, 17), fill=GREY)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.save(OUT)
print("WROTE", OUT, img.size)
