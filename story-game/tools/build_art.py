#!/usr/bin/env python3
"""Turn the generated source art into game assets (run from story-game/)."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

def native(path, box, w, h):
    """Resample a crop to its real pixel grid and key out the magenta."""
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    x0, y0, x1, y1 = box
    out = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        for i in range(w):
            cx, cy = x0 + (i + .5) * (x1 - x0) / w, y0 + (j + .5) * (y1 - y0) / h
            r, g, b = np.median(a[int(cy)-1:int(cy)+2, int(cx)-1:int(cx)+2].reshape(-1, 3), axis=0)
            if min(r, b) - g > 70 and min(r, b) > 90: continue
            out[j, i] = r, g, b, 255
    return Image.fromarray(out)

S, G = "art/source/", "game/assets/"
FW, FH, HIP = 56, 100, 62          # frame size; legs start at HIP
def frame(src, fn):
    f = Image.new("RGBA", (FW, FH)); fn(f, src); return f

def upright(f, src, lift):          # front/back: lift one leg (-1 left, 1 right)
    x, w = (FW - src.width) // 2, src.width
    bob = 1 if lift else 0
    top = src.crop((0, 0, w, HIP))
    for side in (-1, 1):
        box = (0, HIP, w // 2, src.height) if side < 0 else (w // 2, HIP, w, src.height)
        leg = src.crop(box)
        up = 5 if side == lift else 0
        if up: leg = leg.crop((0, up, leg.width, leg.height))   # shorten at the hip
        f.alpha_composite(leg, (x + box[0], FH - src.height + HIP))
    f.alpha_composite(top, (x, FH - src.height + bob))

def side(f, src, swing):            # side: two sheared copies of the leg
    x, base = (FW - src.width) // 2, FH - src.height
    leg = np.array(src)[HIP:]
    for k, dark in ((-swing, .72), (swing, 1)):
        for j, row in enumerate(leg):
            dx = round(k * j / len(leg)); dy = -round(abs(k) * .12) - (2 if k < 0 and abs(k) > 5 else 0)
            for i, p in enumerate(row):
                X, Y = x + i + dx, base + HIP + j + dy
                if p[3] and 0 <= X < FW and Y < FH:
                    f.putpixel((X, Y), tuple(int(c * dark) for c in p[:3]) + (255,))
    f.alpha_composite(src.crop((0, 0, src.width, HIP)), (x, base + (1 if swing else 0)))

def bounds(path, n):
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    m = ~((np.minimum(a[..., 0], a[..., 2]) - a[..., 1]) > 70)
    m = np.array(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5))) > 0
    W = a.shape[1]; res = []
    for i in range(n):
        s = m[:, W*i//n:W*(i+1)//n]; xs, ys = np.where(s.any(0))[0], np.where(s.any(1))[0]
        res.append((W*i//n + xs[0], ys[0], W*i//n + xs[-1] + 1, ys[-1] + 1))
    return res

sheet = Image.new("RGBA", (FW * 4, FH * 3))
for row, b in enumerate(bounds(S + "haru.png", 3)):
    s = native(S + "haru.png", b, round((b[2]-b[0]) / 6.95), min(FH, round((b[3]-b[1]) / 6.95)))
    print("haru", b, s.size)
    for col, step in enumerate((0, 1, 0, -1)):
        fn = (lambda f, q: side(f, q, step * 9)) if row == 2 else (lambda f, q: upright(f, q, step))
        sheet.paste(frame(s, fn), (col * FW, row * FH))
sheet.save(G + "haru.png")

m = Image.new("RGBA", (44 * 3, 38))
for i, b in enumerate(bounds(S + "mongdol.png", 3)):
    s = native(S + "mongdol.png", b, round((b[2]-b[0]) / 12), round((b[3]-b[1]) / 12))
    print("mongdol", b, s.size)
    if i == 0: s.paste(s.crop((25, 18, 30, 23)), (9, 18))   # restore the soft left eye
    m.paste(s, (i * 44 + (44 - s.width) // 2, 38 - s.height))
m.save(G + "mongdol.png")

for n in ("portrait", "smile", "surprise", "sad", "angry"): native(S + f"haru-{n}.png", (0, 0, 1254, 1254), 110, 110).save(G + f"haru-{n}.png")

# Harbour: paint out the figure that is baked into the mock-up.
bg = Image.open(S + "harbor.png").convert("RGB"); o = bg.copy()
def patch(dst, dx, dy=0, blur=2):
    x0, y0, x1, y1 = dst
    mask = Image.new("L", bg.size); ImageDraw.Draw(mask).rectangle(dst, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(blur))
    moved = Image.new("RGB", bg.size); moved.paste(o, (-dx, -dy))
    bg.paste(moved, (0, 0), mask)
patch((848, 296, 934, 310), 90, 24)
patch((850, 309, 906, 418), 110)
patch((906, 309, 962, 418), 58)
patch((850, 418, 1000, 504), -205)
patch((850, 500, 975, 516), 130, -6)
patch((1000, 440, 1135, 505), -350)
def put(im, name): im.quantize(256, dither=0).save(G + name + ".png", optimize=True)
put(bg, "harbor")

# Village square: the house on the right becomes the red-roofed family home; plus a daylight grade.
sq = Image.open(S + "square.png").convert("RGB"); a = np.array(sq).astype(float); hsv = np.array(sq.convert("HSV")).astype(int)
m = Image.new("L", sq.size); ImageDraw.Draw(m).polygon([(1262, 170), (1350, 140), (1440, 82), (1712, 112), (1722, 150), (1808, 185), (1800, 214), (1690, 160), (1640, 240), (1340, 205), (1264, 200)], fill=255)
roof = (np.array(m) > 0) & (hsv[..., 0] > 112) & (hsv[..., 0] < 160) & (hsv[..., 1] > 70) & (hsv[..., 2] > 62)
v = hsv[..., 2][roof] / 150; a[roof] = np.clip(np.stack([v * 226, v * 106, v * 84], 1), 0, 255)
put(Image.fromarray(a.astype("uint8")), "bg-square")
put(Image.fromarray(np.clip(a * [.93, 1.1, 1.16] + [4, 8, 10], 0, 255).astype("uint8")), "bg-square-day")

# Haru's room: add the props the script talks about, and a morning version.
rm = Image.open(S + "room.png").convert("RGB"); d = ImageDraw.Draw(rm); O = (34, 26, 48)
def cell(x, y, w, h, c): d.rectangle((x, y, x + w * 4 - 1, y + h * 4 - 1), fill=c)
cell(1324, 208, 13, 13, O); cell(1328, 212, 11, 11, (206, 190, 170)); cell(1336, 220, 7, 7, (92, 132, 146)); cell(1340, 232, 2, 4, (214, 168, 140)); cell(1352, 228, 2, 5, (214, 168, 140)); cell(1340, 228, 2, 1, O); cell(1352, 224, 2, 1, O)
cell(1436, 240, 18, 6, O); cell(1440, 236, 16, 6, (206, 156, 70)); cell(1448, 228, 12, 4, (222, 176, 88)); cell(1464, 220, 4, 2, (236, 196, 110)); cell(1444, 252, 14, 1, (160, 112, 56))
cell(372, 92, 18, 22, O); cell(376, 96, 16, 20, (198, 184, 164)); cell(388, 128, 10, 7, (118, 122, 140)); cell(396, 120, 6, 2, (118, 122, 140)); cell(396, 136, 1, 2, O); cell(412, 136, 1, 2, O)
cell(1488, 300 - 176, 6, 9, O); cell(1492, 128, 4, 7, (206, 198, 184)); cell(1496, 136, 2, 3, (120, 110, 116))
put(rm, "bg-room")
a = np.array(rm).astype(float); lum = a.mean(2); w = np.zeros(lum.shape, bool); w[85:238, 783:1206] = True
glass = w & (a[..., 2] > a[..., 0] + 14) | (w & (lum > 150)); day = 255 * (a / 255) ** .68 * [1.06, 1.0, .92]
g = np.clip(170 + lum[glass] * .5, 0, 236); day[glass] = np.stack([g * .86, g * .98, g], 1)
put(Image.fromarray(np.clip(day, 0, 255).astype("uint8")), "bg-room-day")
