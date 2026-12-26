#!/usr/bin/env python3
"""Placeholder villagers, creatures and places, until final art arrives (run from story-game/)."""
from PIL import Image, ImageDraw
import numpy as np, colorsys, random
G = "game/assets/"
haru = Image.open(G + "haru.png").convert("RGBA")

def villager(name, hair, coat, legs, boots, extra=None, sx=1., sy=1., shirt=None):
    a = np.array(haru); out = a.copy()
    for j in range(a.shape[0]):
        fy = j % 100
        for i in range(a.shape[1]):
            r, g, b, al = map(int, a[j, i])
            if not al: continue
            h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255); t = None
            if v < .22 or (v < .3 and s > .6 and fy > 30): continue            # outline
            if .45 < h < .6 and s > .15 and v < .62: t = coat, v / .53
            elif .6 <= h < .78 and v < .5: t = (hair if fy < 34 else legs), v / .32
            elif (h < .04 or h > .95) and s > .5 and fy > 78: t = boots, v / .75
            elif h < .13 and s > .5 and v > .5 and fy > 22: t = coat, .85       # bag and cords vanish
            elif h < .06 and s > .5 and fy <= 22: t = hair, 1                   # hair clips
            elif shirt and fy > 33 and v > .85 and s < .45 and fy < 62 and 18 < i % 56 < 38: t = shirt, 1
            if t: out[j, i, :3] = [min(255, int(c * min(1.25, max(.6, t[1])))) for c in t[0]]
    im = Image.fromarray(out); sheet = Image.new("RGBA", im.size)
    for row in range(3):
        for c in range(4):
            f = im.crop((c*56, row*100, c*56+56, row*100+100)); w, h = round(56*sx), round(100*sy)
            f = f.resize((w, h), 0); cell = Image.new("RGBA", (56, 100)); cell.paste(f, ((56-w)//2, 100-h))
            if extra: extra(ImageDraw.Draw(cell), row, 100-h)
            sheet.paste(cell, (c*56, row*100))
    sheet.save(G + name + ".png")

O = (29, 26, 58)
villager("npc-f", (52, 46, 84), (236, 196, 176), (96, 110, 150), (190, 90, 90), None, .98, .96)

k = Image.new("RGBA", haru.size)
for r in range(3):
    for c in range(4): f = haru.crop((c*56, r*100, c*56+56, r*100+100)).resize((44, 72), 0); k.paste(f, (c*56+6, r*100+28))
k.save(G + "haru-kid.png")

