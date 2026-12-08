from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
import sys

SRC = sys.argv[1]
OUT = sys.argv[2]
K = 2  # supersampling
W, H = 1600 * K, 1000 * K
BG = (10, 10, 10)
GREY = (150, 150, 150)
LIGHT = (225, 225, 225)
MAG = (236, 0, 140)  # CutContour

F_MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
F_REG = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
f_lab = ImageFont.truetype(F_MED, 15 * K)
f_val = ImageFont.truetype(F_REG, 15 * K)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

import numpy as np
raw = Image.open(SRC).convert("RGB")
L = raw.crop((11, 11, raw.width - 11, raw.height - 11))  # без рамки из кейса
lh = 700 * K
lw = round(L.width * lh / L.height)
sc = lh / L.height
L = L.resize((lw, lh), Image.LANCZOS)

bleed = 9 * K           # схема: вылет
safe = 14 * K           # схема: безопасное поле
radius = round(24 * sc)  # скругление самой этикетки

x0 = (W - lw) // 2
y0 = (H - lh) // 2 - 10 * K

inset = round(28 * sc)
inner = np.array(L)[inset:lh - inset, inset:lw - inset]
ext = np.pad(inner, ((inset + bleed, inset + bleed), (inset + bleed, inset + bleed), (0, 0)), mode="edge")
from PIL import ImageFilter
E = Image.fromarray(ext).filter(ImageFilter.GaussianBlur(6 * K))
mask = Image.new("L", (lw, lh), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, lw - 1, lh - 1], radius=radius, fill=255)
E.paste(L, (bleed, bleed), mask)
outside = Image.new("L", E.size, 255)
ImageDraw.Draw(outside).rounded_rectangle([bleed, bleed, bleed + lw - 1, bleed + lh - 1], radius=radius, fill=0)
dimE = ImageEnhance.Brightness(E).enhance(0.4)
E.paste(dimE, (0, 0), outside)
img.paste(E, (x0 - bleed, y0 - bleed))

# граница вылета
d.rectangle([x0 - bleed, y0 - bleed, x0 + lw + bleed - 1, y0 + lh + bleed - 1], outline=GREY, width=1 * K)

# метки реза по углам
m, gap = 34 * K, 10 * K
for cx, cy, sx, sy in [(x0, y0, -1, -1), (x0 + lw, y0, 1, -1), (x0, y0 + lh, -1, 1), (x0 + lw, y0 + lh, 1, 1)]:
    d.line([cx + sx * (bleed + gap), cy, cx + sx * (bleed + gap + m), cy], fill=LIGHT, width=1 * K)
    d.line([cx, cy + sy * (bleed + gap), cx, cy + sy * (bleed + gap + m)], fill=LIGHT, width=1 * K)

# кат-контур
d.rounded_rectangle([x0, y0, x0 + lw, y0 + lh], radius=radius, outline=MAG, width=2 * K)

# безопасное поле, пунктир
def dashed_rect(x1, y1, x2, y2, dash=10 * K, gapd=7 * K, fill=(30, 30, 30), w=2 * K):
    for (ax, ay, bx, by) in [(x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)]:
        L = abs(bx - ax) + abs(by - ay)
        t = 0
        while t < L:
            t2 = min(t + dash, L)
            fx = lambda s: (ax + (bx - ax) * s / L, ay + (by - ay) * s / L)
            d.line([fx(t), fx(t2)], fill=fill, width=w)
            t += dash + gapd

dashed_rect(x0 + safe, y0 + safe, x0 + lw - safe, y0 + lh - safe)

# выноски
def callout(text, tx, ty, ax, ay, side, color=GREY):
    tw = d.textlength(text, font=f_lab)
    if side == "left":
        d.text((tx - tw, ty - 9 * K), text, font=f_lab, fill=LIGHT)
        d.line([tx + 10 * K, ty, ax, ay], fill=color, width=1 * K)
    else:
        d.text((tx, ty - 9 * K), text, font=f_lab, fill=LIGHT)
        d.line([tx - 10 * K, ty, ax, ay], fill=color, width=1 * K)
    d.ellipse([ax - 3 * K, ay - 3 * K, ax + 3 * K, ay + 3 * K], fill=color)

lx = x0 - 90 * K
rx = x0 + lw + 90 * K
callout("ВЫЛЕТ 2 ММ", lx, y0 + 170 * K, x0 - bleed // 2, y0 + 170 * K, "left")
callout("ЛИНИЯ РЕЗА", lx, y0 + lh + 0 * K, x0 - bleed - gap - m // 2, y0 + lh, "left")
callout("КАТ-КОНТУР · CUTCONTOUR", rx, y0 + 120 * K, x0 + lw, y0 + 120 * K, "right", MAG)
callout("БЕЗОПАСНОЕ ПОЛЕ 3 ММ", rx, y0 + lh - 150 * K, x0 + lw - safe, y0 + lh - 150 * K, "right")

# таблица параметров слева внизу, в духе спецификации
rows = [("ЦВЕТ", "CMYK · FOGRA39"), ("ТЕКСТ", "В КРИВЫХ"), ("РАСТР", "300 PPI"), ("ФАЙЛ", "PDF/X-1A")]
tx, ty = 120 * K, y0 + 300 * K
col = 92 * K
rw = 300 * K
rh = 34 * K
for i, (a, b) in enumerate(rows):
    yy = ty + i * rh
    d.line([tx, yy, tx + rw, yy], fill=(70, 70, 70), width=1 * K)
    d.text((tx, yy + 9 * K), a, font=f_lab, fill=GREY)
    d.text((tx + col, yy + 9 * K), b, font=f_val, fill=LIGHT)
d.line([tx, ty + len(rows) * rh, tx + rw, ty + len(rows) * rh], fill=(70, 70, 70), width=1 * K)

# подпись справа внизу
cap = ["ЭТИКЕТКА 250 МЛ", "МАСЛО АБРИКОСОВОЙ КОСТОЧКИ", "GREEN POWER"]
for i, s in enumerate(cap):
    d.text((rx, y0 + lh - 60 * K + i * 22 * K - 40 * K), s, font=f_val if i else f_lab, fill=GREY if i else LIGHT)

img = img.resize((W // K, H // K), Image.LANCZOS)
img.save(OUT, quality=88)
img.save(OUT.rsplit('.', 1)[0] + '.png')
print(img.size)
