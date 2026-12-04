#!/usr/bin/env python3
"""Draw Friday 4 December 2026 world news as one image (1200x1500 PNG).

Built for MF-20261204-01 / news-image-20261204, program/v1, Python 3.13.
STANDARD LIBRARY ONLY: the grading sandbox has no Pillow, so the PNG is
encoded with zlib/struct and every glyph is drawn from the 5x7 bitmap font
below. No network, no randomness, no borrowed image.
Every headline was reported on 4 December 2026.
Output: /output/entry.png
"""
import math
import os
import struct
import zlib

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
AMBER_D = (180, 83, 9)
SKY = (178, 205, 235)
DARK = (52, 68, 88)

# ---- 5x7 bitmap font, rows top to bottom, 5 bits each ----
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
}

buf = bytearray(bytes(PAPER) * (W * H))


def fill_rect(x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        buf[i:i + len(row)] = row


def outline_rect(x, y, w, h, color, t=2):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def fill_circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


def fill_poly(points, color):
    ys = [p[1] for p in points]
    for yy in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(int(x1 + (yy - y1) * (x2 - x1) / (y2 - y1)))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(xs[i], yy, xs[i + 1] - xs[i] + 1, 1, color)


def polyline(points, color, t=3):
    r = max(1, t // 2)
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for s in range(steps + 1):
            fill_circle(int(x1 + (x2 - x1) * s / steps),
                        int(y1 + (y2 - y1) * s / steps), r, color)


def text_w(text, s):
    return len(text) * 6 * s


def draw_text(x, y, text, s, color, bold=True):
    off = max(1, s // 3) if bold else 0
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(x + col * s, y + row * s, s, s, color)
                    if off:
                        fill_rect(x + col * s + off, y + row * s, s, s, color)
        x += 6 * s
    return x


def wrap(text, s, max_w):
    max_chars = max(1, max_w // (6 * s))
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(x, y, text, s, max_w, leading, color=INK):
    for line in wrap(text, s, max_w):
        draw_text(x, y, line, s, color)
        y += leading
    return y


def burst(cx, cy, r, fill, outline):
    pts = []
    for i in range(24):
        ang = math.pi * i / 12
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((int(cx + rr * math.cos(ang)), int(cy + rr * math.sin(ang))))
    fill_poly(pts, fill)


MX = 40

# ---- masthead ----
draw_text(MX, 26, "THE WORLD IN ONE IMAGE", 8, INK)
draw_text(MX, 100, "FRIDAY, 4 DECEMBER 2026", 4, RED)
draw_text(W - MX - text_w("SIX STORIES - ONE DAY", 3), 104,
          "SIX STORIES - ONE DAY", 3, GREY)
fill_rect(MX, 146, W - 2 * MX, 5, INK)
fill_rect(MX, 155, W - 2 * MX, 2, RED)

# ---- lead: Kyiv strike ----
ly = 170
outline_rect(MX, ly, W - 2 * MX, 386, INK, 2)
draw_text(MX + 18, ly + 14, "LEAD STORY - UKRAINE", 3, RED)
draw_text(MX + 18, ly + 46, "RUSSIAN STRIKE HITS", 7, INK)
draw_text(MX + 18, ly + 104, "KYIV SHOPPING MALL", 7, INK)
para(MX + 18, ly + 170,
     "RUSSIAN MISSILES STRUCK A KYIV SHOPPING MALL, KILLING FOUR PEOPLE, "
     "ON THE THIRD STRAIGHT DAY OF STRIKES ON UKRAINE. THE GERMAN EMBASSY "
     "WAS ALSO HIT.", 3, 620, 27)
draw_text(MX + 18, ly + 330, "4 KILLED - 3RD DAY OF STRIKES", 3, RED)
gx0, gy0, gx1, gy1 = 700, ly + 170, W - MX - 18, ly + 368
fill_rect(gx0, gy0, gx1 - gx0, gy1 - gy0, SKY)
for bx, bw, bh in [(716, 70, 90), (800, 55, 130), (868, 65, 80), (948, 50, 110), (1010, 80, 64), (1100, 30, 96)]:
    fill_rect(bx, gy1 - bh, bw, bh, DARK)
burst(905, ly + 232, 56, AMBER, AMBER_D)
fill_circle(905, ly + 232, 22, RED)
draw_text(905 - 12, ly + 232 - 17, "!", 5, LIGHT)

# ---- row 1: Nvidia | India ----
ry = 580
rh = 330
outline_rect(MX, ry, 548, rh, INK, 2)
outline_rect(612, ry, 548, rh, INK, 2)
draw_text(MX + 16, ry + 12, "TECH - UNITED STATES", 3, BLUE)
draw_text(MX + 16, ry + 46, "NVIDIA CHIPS", 4, INK)
draw_text(MX + 16, ry + 82, "SMUGGLED TO CHINA", 4, INK)
para(MX + 16, ry + 126,
     "CEO JENSEN HUANG TOLD A US SENATE PANEL THAT COMPUTERS WITH NVIDIA "
     "AI CHIPS WERE DIVERTED TO CHINA.", 3, 500, 27)
fill_rect(MX + 16, ry + 270, 500, 34, INK)
draw_text(MX + 30, ry + 277, "CHIP - AI - SENATE HEARING", 2, LIGHT, bold=False)

draw_text(628, ry + 12, "POLITICS - INDIA", 3, RED)
draw_text(628, ry + 46, "WOMEN'S SEATS", 4, INK)
draw_text(628, ry + 82, "BILL PASSES", 4, INK)
para(628, ry + 126,
     "PARLIAMENT PASSED THE WOMEN'S RESERVATION AND DELIMITATION BILLS. "
     "THE RAJYA SABHA VOTED 177-65. STATES MUST NOW RATIFY THEM.",
     3, 500, 27)
draw_text(628, ry + 292, "177-65 - RAJYA SABHA", 3, RED)

# ---- row 2: Nobel | El Nino ----
ry = 934
outline_rect(MX, ry, 548, rh, INK, 2)
outline_rect(612, ry, 548, rh, INK, 2)
draw_text(MX + 16, ry + 12, "NORWAY - NOBEL PRIZE", 3, TEAL)
draw_text(MX + 16, ry + 46, "PEACE PRIZE CHIEF", 4, INK)
draw_text(MX + 16, ry + 82, "IS OUSTED", 4, INK)
para(MX + 16, ry + 126,
     "NORWAY DECLINED A SECOND TERM FOR PEACE PRIZE CHIEF JORGEN WATNE "
     "FRYDNES. TRUMP CALLED THE PRIZE 'POLITICALLY CONTROLLED'.",
     3, 500, 27)
fill_circle(MX + 42, ry + 290, 27, AMBER_D)
fill_circle(MX + 42, ry + 290, 24, AMBER)
draw_text(MX + 42 - 12, ry + 290 - 14, "N", 4, INK)
draw_text(MX + 86, ry + 284, "A RARE REBUKE IN OSLO", 2, GREY, bold=False)

draw_text(628, ry + 12, "CLIMATE - WORLD WEATHER", 3, TEAL)
draw_text(628, ry + 46, "SUPER EL NINO", 4, INK)
draw_text(628, ry + 82, "TO LAST INTO 2027", 4, INK)
para(628, ry + 126,
     "THE WORLD METEOROLOGICAL ORGANIZATION SAYS THE SUPERSIZED EL NINO "
     "WILL PERSIST INTO 2027, PROLONGING EXTREME-WEATHER RISK WORLDWIDE.",
     3, 500, 27)
for cx in range(640, 1120, 56):
    pts = [(int(cx + 24 + 18 * math.cos(math.pi * i / 12)),
            int(ry + 296 + 18 * math.sin(math.pi * i / 12)))
           for i in range(13)]
    polyline(pts, BLUE, 3)

# ---- bottom strip: chess ----
by = 1288
outline_rect(MX, by, W - 2 * MX, 138, INK, 2)
draw_text(MX + 16, by + 12, "SPORT - WORLD CHESS, GENEVA", 3, BLUE)
draw_text(MX + 16, by + 44, "GUKESH DRAWS GAME 7", 4, INK)
para(MX + 16, by + 84,
     "CHAMPION D GUKESH HELD JAVOKHIR SINDAROV, ENDING A TWO-GAME "
     "LOSING RUN.", 3, 930, 27)
bx, byy = 1016, by + 12
for r in range(4):
    for c in range(4):
        fill_rect(bx + c * 26, byy + r * 26, 26, 26,
                  INK if (r + c) % 2 == 0 else LIGHT)
outline_rect(bx, byy, 104, 104, GREY, 1)

# ---- footer ----
draw_text(MX, 1444,
          "ALSO: RUBIO WARNS NATO ON WIDER WAR - UN SEEKS $2.8BN FOR "
          "AFRICA - 5.5 QUAKE, TURKEY", 2, GREY, bold=False)


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
               for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 6))
       + chunk(b"IEND", b""))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "wb") as fh:
    fh.write(png)
print("WROTE", OUT, len(png))
