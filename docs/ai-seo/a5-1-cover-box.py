from PIL import Image, ImageDraw, ImageFont
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
K = 2
W, H = 1600 * K, 1000 * K
BG = (10, 10, 10)
GREY = (150, 150, 150)
LIGHT = (225, 225, 225)
RED = (235, 70, 50)

f_lab = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 15 * K)
f_val = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 15 * K)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

raw = Image.open(SRC).convert("RGBA")
bx0, by0, bx1, by1 = 101, 237, 1308, 2585          # развертка без вкладыша
box = raw.crop((bx0, by0, bx1, by1))
CW, CH = box.size
box = box.transpose(Image.ROTATE_270)   # поворот на 90 по часовой
tw = 1180 * K
s = tw / box.width
th = round(box.height * s)
box = box.resize((tw, th), Image.LANCZOS)
X0 = (W - tw) // 2
Y0 = 120 * K
img.paste(box, (X0, Y0), box)

def P(x, y):  # координаты исходного png -> холст после поворота
    cx, cy = x - bx0, y - by0
    rx, ry = CH - 1 - cy, cx
    return (X0 + rx * s, Y0 + ry * s)

def callout(text, tx, ty, anchor, side, color=GREY):
    ax, ay = anchor
    tw_ = d.textlength(text, font=f_lab)
    if side == "left":
        d.text((tx - tw_, ty - 9 * K), text, font=f_lab, fill=LIGHT)
        d.line([tx + 10 * K, ty, ax, ay], fill=color, width=1 * K)
    else:
        d.text((tx, ty - 9 * K), text, font=f_lab, fill=LIGHT)
        d.line([tx - 10 * K, ty, ax, ay], fill=color, width=1 * K)
    d.ellipse([ax - 3 * K, ay - 3 * K, ax + 3 * K, ay + 3 * K], fill=color)

def vcall(text, ax, ay, ly, color=GREY, align="center"):
    ax, ay, ly = ax * K, ay * K, ly * K
    tw_ = d.textlength(text, font=f_lab)
    up = ly < ay
    d.line([ax, ay, ax, ly + (20 * K if up else -4 * K)], fill=color, width=1 * K)
    d.ellipse([ax - 3 * K, ay - 3 * K, ax + 3 * K, ay + 3 * K], fill=color)
    tx_ = {"center": ax - tw_ / 2, "right": ax - tw_ - 8 * K, "left": ax + 8 * K}[align]
    d.text((tx_, ly), text, font=f_lab, fill=LIGHT)

# координаты в итоговом кадре 1600x1000
vcall("КАТ-КОНТУР", 520, 251, 62, RED)
vcall("ЛИНИЯ СГИБА", 1005, 228, 62)
vcall("QR-КОД", 778, 368, 768, align="right")
vcall("ЗНАК EAC", 810, 400, 768, align="left")

rows = [("ЦВЕТ", "CMYK · FOGRA39"), ("ТЕКСТ", "В КРИВЫХ"), ("РАСТР", "300 PPI"), ("ФАЙЛ", "PDF/X-1A")]
tx, ty = 120 * K, 820 * K

col, rw, rh = 92 * K, 300 * K, 30 * K
for i, (k, v) in enumerate(rows):
    yy = ty + i * rh
    d.line([tx, yy, tx + rw, yy], fill=(70, 70, 70), width=1 * K)
    d.text((tx, yy + 9 * K), k, font=f_lab, fill=GREY)
    d.text((tx + col, yy + 9 * K), v, font=f_val, fill=LIGHT)
d.line([tx, ty + 4 * rh, tx + rw, ty + 4 * rh], fill=(70, 70, 70), width=1 * K)

cap = [("РАЗВЕРТКА КОРОБКИ", f_lab, LIGHT), ("МАСЛО СЫРОДАВЛЕННОЕ", f_val, GREY), ("GREEN POWER", f_val, GREY)]
for i, (t, f, c) in enumerate(cap):
    w_ = d.textlength(t, font=f)
    d.text((W - 120 * K - w_, 840 * K + i * 22 * K), t, font=f, fill=c)

img = img.resize((W // K, H // K), Image.LANCZOS)
img.save(OUT, quality=88)
img.save(OUT.rsplit('.', 1)[0] + '.png')
print(img.size, round(s, 3))
