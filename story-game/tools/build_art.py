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

native(S + "haru-portrait.png", (0, 0, 1254, 1254), 110, 110).save(G + "haru-portrait.png")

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
bg.save(G + "harbor.png", optimize=True)
