#!/usr/bin/env python3
"""Pure-graphic (no writings) companions for the BIND 9 series.
Deliberately no ImageFont import and no text calls: any accidental writing
crashes with NameError instead of shipping a labelled image."""
import os
import math
from PIL import Image, ImageDraw

OUT = "/mnt/d/k/internetworking/owlman/BIND9/other_images"
os.makedirs(OUT, exist_ok=True)
W, H = 1200, 675
BG = (13, 15, 20); PANEL = (24, 28, 40); PANEL2 = (32, 37, 54); GRID = (28, 33, 47)
BLUE = (96, 165, 250); CYAN = (80, 200, 230); RED = (240, 72, 62)
AMBER = (245, 184, 61); GREEN = (74, 222, 128); VIOLET = (139, 124, 246)
WHITE = (240, 242, 248); GREY = (150, 158, 178)


def new():
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 40): d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.rectangle([0, 0, W, 12], fill=(20, 22, 30)); d.rectangle([0, H - 12, W, H], fill=(20, 22, 30))
    return img, d


def panel(d, x, y, w, h, fill=PANEL, outline=(52, 60, 84), width=2, radius=16):
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=outline, width=width)


def arrow(d, x1, y1, x2, y2, col=BLUE, w=4, size=12):
    d.line([(x1, y1), (x2, y2)], fill=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - size * math.cos(a - math.pi / 6), y2 - size * math.sin(a - math.pi / 6))
    p2 = (x2 - size * math.cos(a + math.pi / 6), y2 - size * math.sin(a + math.pi / 6))
    d.polygon([p1, (x2, y2), p2], fill=col)


def save(img, n): img.save(os.path.join(OUT, n), quality=92)


# 1 — clients, resolver, and the DNS hierarchy above it
img, d = new()
panel(d, 60, 90, 1080, 500)
d.ellipse([565, 115, 635, 185], outline=VIOLET, width=5, fill=PANEL2)
for i in range(3):
    x = 290 + i * 240
    d.rounded_rectangle([x, 235, x + 140, 290], radius=10, outline=CYAN, width=4, fill=PANEL2)
    d.line([(600, 185), (x + 70, 231)], fill=GREY, width=3)
for i in range(3):
    x = 270 + i * 270
    d.rectangle([x, 345, x + 100, 400], outline=BLUE, width=4, fill=PANEL2)
    d.line([(360 + i * 240, 290), (x + 50, 341)], fill=GREY, width=3)
d.ellipse([510, 440, 690, 540], outline=AMBER, width=6, fill=PANEL2)
d.ellipse([570, 470, 630, 510], outline=AMBER, width=4)
for i in range(3):
    x = 320 + i * 270
    arrow(d, x + 50, 438, x + 50, 404, col=GREY, w=2, size=6)
for i in range(4):
    x = 180 + i * 260
    d.ellipse([x, 555, x + 30, 585], outline=GREY, width=4)
    arrow(d, x + 15, 551, 600, 544, col=GREY, w=2, size=5)
save(img, "part1.jpg")

# 2 — share donut and server racks
img, d = new()
panel(d, 60, 90, 480, 500)
cx, cy, r = 300, 320, 130
d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=(45, 52, 72), width=34)
d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 234, fill=BLUE, width=34)
d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=PANEL2, outline=GREY, width=3)
panel(d, 580, 90, 560, 500)
for i in range(4):
    x = 620 + i * 125
    d.rounded_rectangle([x, 150, x + 90, 480], radius=8, outline=GREY, width=3, fill=PANEL2)
    for k in range(6):
        d.rectangle([x + 14, 180 + k * 46, x + 76, 204 + k * 46], outline=BLUE if k % 2 else CYAN, width=2, fill=(26, 30, 42))
for k in range(10):
    d.rounded_rectangle([120 + k * 36, 540, 148 + k * 36, 556], radius=4,
                        fill=BLUE if k < 7 else (45, 52, 72))
save(img, "part2.jpg")

# 3 — six job glyphs
img, d = new()
panel(d, 60, 90, 1080, 500)
for i in range(6):
    cx = 250 + (i % 3) * 350; cy = 220 + (i // 3) * 220
    col = [CYAN, BLUE, VIOLET, GREEN, AMBER, RED][i]
    d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], outline=col, width=4, fill=PANEL2)
    if i == 0:  # zone book
        d.rectangle([cx - 40, cy - 45, cx + 40, cy + 45], outline=col, width=4)
        for k in range(3):
            d.line([(cx - 28, cy - 20 + k * 20), (cx + 28, cy - 20 + k * 20)], fill=GREY, width=3)
    elif i == 1:  # recursion loop
        d.arc([cx - 62, cy - 62, cx + 62, cy + 62], 200, 340, fill=col, width=5)
        arrow(d, cx + 40, cy - 52, cx + 60, cy - 30, col=col, w=4, size=9)
        d.arc([cx - 34, cy - 34, cx + 34, cy + 34], 20, 160, fill=col, width=5)
    elif i == 2:  # DNSSEC shield
        d.polygon([(cx, cy - 62), (cx + 52, cy - 34), (cx + 52, cy + 20), (cx, cy + 62), (cx - 52, cy + 20), (cx - 52, cy - 34)],
                  outline=col, width=5, fill=PANEL2)
        d.rectangle([cx - 16, cy - 8, cx + 16, cy + 24], outline=col, width=3)
    elif i == 3:  # transfer racks
        for k in range(2):
            d.rectangle([cx - 80 + k * 90, cy - 55, cx - 30 + k * 90, cy + 55], outline=col, width=4, fill=PANEL2)
        arrow(d, cx - 18, cy, cx + 22, cy, col=col, w=5, size=9)
    elif i == 4:  # update slot
        d.rectangle([cx - 70, cy + 10, cx + 70, cy + 60], outline=col, width=4, fill=PANEL2)
        for k in range(3):
            d.rectangle([cx - 54 + k * 38, cy - 30, cx - 28 + k * 38, cy - 4], outline=col, width=3)
    else:  # policy gate
        for k in range(4):
            d.line([(cx - 60 + k * 40, cy - 60), (cx - 60 + k * 40, cy + 60)], fill=col, width=6)
        d.line([(cx - 70, cy), (cx + 70, cy)], fill=col, width=3)
save(img, "part3.jpg")

# 4 — balance: one big block vs four small
img, d = new()
panel(d, 60, 90, 1080, 500)
d.line([(600, 150), (600, 490)], fill=GREY, width=8)
d.line([(300, 230), (900, 230)], fill=BLUE, width=8)
d.polygon([(600, 490), (530, 540), (670, 540)], fill=GREY)
d.rounded_rectangle([220, 260, 400, 380], radius=10, outline=BLUE, width=5, fill=PANEL2)
for k in range(3):
    d.line([(244, 292 + k * 26), (376, 292 + k * 26)], fill=GREY, width=4)
d.line([(300, 230), (260, 258)], fill=GREY, width=3)
d.line([(300, 230), (360, 258)], fill=GREY, width=3)
for k in range(4):
    d.rounded_rectangle([720 + (k % 2) * 90, 255 + (k // 2) * 80, 790 + (k % 2) * 90, 315 + (k // 2) * 80],
                        radius=6, outline=[GREEN, CYAN, VIOLET, AMBER][k], width=4, fill=PANEL2)
d.line([(900, 230), (850, 258)], fill=GREY, width=3)
d.line([(900, 230), (950, 258)], fill=GREY, width=3)
save(img, "part4.jpg")

# 5 — wire blocks with pointer chains into a 16-bit slot
img, d = new()
panel(d, 60, 90, 1080, 500)
for k in range(6):
    d.rectangle([120 + k * 70, 150, 172 + k * 70, 210], outline=GREY, width=3, fill=PANEL2)
for k in range(3):
    y = 260 + k * 80
    d.rounded_rectangle([120, y, 430, y + 54], radius=8, outline=BLUE, width=4, fill=PANEL2)
    d.rounded_rectangle([470, y, 700, y + 54], radius=8, outline=CYAN, width=3, fill=PANEL2)
for k in range(3):
    arrow(d, 440, 287 + k * 80, 462, 287 + k * 80, col=GREY, w=3, size=7)
for k in range(4):
    x = 760 + k * 60
    d.ellipse([x, 250, x + 34, 284], outline=BLUE, width=3)
    if k < 3: arrow(d, x + 34, 267, x + 58, 267, col=BLUE, w=3, size=6)
d.rectangle([760, 380, 1020, 440], outline=RED, width=5, fill=(40, 22, 26))
for k in range(8):
    d.rectangle([780 + k * 28, 400, 800 + k * 28, 420], outline=RED if k == 7 else GREY, width=2)
save(img, "part5.jpg")

# 6 — daemon core surrounded by bug nodes
img, d = new()
panel(d, 60, 90, 1080, 500)
d.ellipse([470, 250, 730, 440], outline=AMBER, width=6, fill=PANEL2)
d.ellipse([540, 300, 660, 390], outline=BLUE, width=4)
for a in range(0, 360, 45):
    x = 600 + 380 * math.cos(math.radians(a)); y = 345 + 200 * math.sin(math.radians(a))
    if x < 100 or x > 1100 or y < 110 or y > 570: continue
    d.line([(600, 345), (x, y)], fill=(60, 68, 92), width=3)
    col = RED if a % 90 == 0 else AMBER
    d.ellipse([x - 24, y - 24, x + 24, y + 24], outline=col, width=4, fill=PANEL2)
    d.line([(x - 10, y - 10), (x + 10, y + 10)], fill=col, width=3)
    d.line([(x - 10, y + 10), (x + 10, y - 10)], fill=col, width=3)
save(img, "part6.jpg")

# 7 — 64 KiB buffer grid, last cell red, then zero slot and burst
img, d = new()
panel(d, 60, 90, 1080, 500)
for r in range(8):
    for c in range(12):
        x = 110 + c * 42; y = 140 + r * 34
        col = RED if (r == 7 and c == 11) else GREY
        d.rectangle([x, y, x + 34, y + 26], outline=col, width=2, fill=PANEL2)
d.rectangle([110 + 11 * 42, 140 + 7 * 34, 110 + 11 * 42 + 34, 140 + 7 * 34 + 26], fill=(60, 26, 30), outline=RED, width=4)
arrow(d, 640, 430, 720, 430, col=RED, w=5, size=10)
d.rounded_rectangle([740, 390, 900, 470], radius=8, outline=RED, width=5, fill=(40, 22, 26))
d.rectangle([775, 420, 865, 440], outline=GREY, width=2)
for a in range(0, 360, 30):
    x1 = 960 + 40 * math.cos(math.radians(a)); y1 = 430 + 40 * math.sin(math.radians(a))
    x2 = 960 + 90 * math.cos(math.radians(a)); y2 = 430 + 90 * math.sin(math.radians(a))
    d.line([(x1, y1), (x2, y2)], fill=RED, width=5)
save(img, "part7.jpg")

# 8 — branch tree with EOL padlock
img, d = new()
panel(d, 60, 90, 1080, 500)
for k in range(3):
    y = 170 + k * 150
    col = [GREEN, GREEN, RED][k]
    d.line([(160, y), (1040, y)], fill=(60, 68, 92), width=5)
    for j in range(3):
        x = 330 + j * 260
        d.ellipse([x - 16, y - 16, x + 16, y + 16], outline=col, width=5, fill=PANEL2)
    if k == 2:
        d.rectangle([980, y - 40, 1040, y + 40], outline=RED, width=5, fill=PANEL2)
        d.arc([992, y - 20, 1028, y + 14], 180, 360, fill=RED, width=5)
        d.rectangle([1000, y - 2, 1020, y + 14], outline=RED, width=3)
d.line([(160, 170), (160, 470)], fill=GREY, width=4)
d.line([(160, 170), (160, 170)], fill=GREY, width=4)
save(img, "part8.jpg")

# 9 — two chains: seven nodes and six nodes, both ending at a dead resolver
img, d = new()
panel(d, 60, 90, 1080, 500)
for row, n in enumerate([7, 6]):
    y = 200 + row * 180
    for i in range(n):
        x = 110 + i * 140
        col = RED if i >= n - 3 else BLUE
        d.ellipse([x, y - 26, x + 52, y + 26], outline=col, width=4, fill=PANEL2)
        if i < n - 1: arrow(d, x + 54, y, x + 82, y, col=GREY, w=3, size=6)
    d.rounded_rectangle([1010, y - 40, 1090, y + 40], radius=8, outline=RED, width=5, fill=(40, 22, 26))
    for a in range(0, 360, 45):
        d.line([(1050, y), (1050 + 55 * math.cos(math.radians(a)), y + 55 * math.sin(math.radians(a)))], fill=RED, width=3)
save(img, "part9.jpg")

# 10 — ladder, shield, flow restrictor
img, d = new()
panel(d, 60, 90, 1080, 500)
for i in range(5):
    y = 480 - i * 70; x = 140 + i * 18
    d.rounded_rectangle([x, y, x + 300, y + 34], radius=8, fill=PANEL2,
                        outline=GREEN if i == 4 else GREY, width=3)
d.polygon([(760, 160), (870, 200), (870, 310), (760, 380), (650, 310), (650, 200)],
          fill=PANEL2, outline=GREEN, width=5)
d.line([(715, 255), (750, 295), (810, 215)], fill=GREEN, width=9)
# valve / rate limiter
d.ellipse([900, 170, 1040, 310], outline=AMBER, width=5)
for k in range(4):
    d.line([(970, 180 + k * 34), (970, 200 + k * 34)], fill=AMBER, width=4)
d.line([(900, 240), (860, 240)], fill=AMBER, width=5)
d.line([(1040, 240), (1080, 240)], fill=AMBER, width=5)
save(img, "part10.jpg")
print("wrote", len([f for f in os.listdir(OUT) if f.endswith('.jpg')]), "companions")