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
def cap(d, r, y):   # knitted hat
    d.rectangle((15, y+3, 41, y+13), fill=(178, 74, 58), outline=O); d.rectangle((13, y+11, 43, y+16), fill=(205, 98, 74), outline=O)
    if r == 0: d.rectangle((21, y+26, 35, y+30), fill=(120, 112, 118))
def bun(d, r, y):
    d.ellipse((20 if r < 2 else 34, y-2, 36 if r < 2 else 48, y+11), fill=(205, 205, 214), outline=O)
def glasses(d, r, y):
    if r == 0: d.rectangle((19, y+17, 26, y+22), outline=O); d.rectangle((30, y+17, 37, y+22), outline=O); d.line((26, y+19, 30, y+19), fill=O)
    if r == 2: d.rectangle((14, y+17, 21, y+22), outline=O)
def tail(d, r, y):
    x = 38 if r == 0 else 12 if r == 1 else 42
    d.polygon([(x, y+8), (x+11, y+14), (x+9, y+36), (x+3, y+30)], fill=(150, 84, 52), outline=O)
    d.rectangle((x, y+8, x+4, y+12), fill=(244, 206, 90))
villager("npc-a", (92, 84, 90), (62, 74, 104), (74, 66, 62), (60, 54, 52), cap, 1, .98, (150, 150, 160))
villager("npc-b", (150, 84, 52), (222, 170, 70), (88, 104, 140), (236, 232, 220), tail, .96, .93)
villager("npc-c", (96, 74, 84), (232, 230, 226), (110, 100, 120), (90, 70, 70), glasses, .96, .99, (150, 190, 180))
villager("npc-d", (205, 205, 214), (142, 96, 120), (120, 100, 110), (120, 90, 70), bun, .98, .82)
villager("npc-e", (60, 52, 58), (112, 132, 92), (150, 132, 104), (100, 74, 52), glasses, .98, .99)
villager("npc-f", (52, 46, 84), (236, 196, 176), (96, 110, 150), (190, 90, 90), None, .98, .96)

villager("npc-g", (124, 78, 62), (188, 92, 88), (120, 110, 130), (110, 80, 70), None, 1, .94)
k = Image.new("RGBA", haru.size)
for r in range(3):
    for c in range(4): f = haru.crop((c*56, r*100, c*56+56, r*100+100)).resize((44, 72), 0); k.paste(f, (c*56+6, r*100+28))
k.save(G + "haru-kid.png")

mon = Image.open(G + "mongdol.png").convert("RGBA")
def critter(name, tint, light, top):
    a = np.array(mon); out = a.copy()
    for j in range(38):
        for i in range(132):
            r, g, b, al = map(int, a[j, i])
            if al and max(r, g, b) > 85:
                c = light if max(r, g, b) > 165 else tint; out[j, i, :3] = c
    out[:8] = 0; im = Image.fromarray(out); d = ImageDraw.Draw(im)
    for k in range(3): top(d, k * 44 + 22)
    im.save(G + name + ".png")
critter("echo-lamp", (232, 150, 76), (255, 226, 150), lambda d, x: (d.rectangle((x-6, 1, x+6, 10), fill=(255, 226, 150), outline=O), d.line((x-3, 0, x+3, 0), fill=O)))
critter("echo-leaf", (112, 158, 104), (200, 224, 160), lambda d, x: (d.polygon([(x, 9), (x-10, 4), (x-3, 1)], fill=(150, 200, 120), outline=O), d.polygon([(x, 9), (x+10, 3), (x+4, 0)], fill=(150, 200, 120), outline=O)))
critter("echo-shell", (206, 134, 150), (255, 220, 214), lambda d, x: [d.pieslice((x-10, 0, x+10, 18), 180, 360, fill=(255, 220, 214), outline=O)] + [d.line((x, 9, x+q, 2), fill=(206, 134, 150)) for q in (-6, 0, 6)])

random.seed(4)
def canvas(w, h, c): im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)
def planks(d, box, base, step=8, vertical=False):
    x0, y0, x1, y1 = box
    for n, p in enumerate(range(y0, y1, step)):
        c = tuple(max(0, q + random.randint(-7, 7)) for q in base); d.rectangle((x0, p, x1, min(y1, p+step-1)), fill=c); d.line((x0, p, x1, p), fill=tuple(int(q*.68) for q in base))
        for _ in range(4): x = random.randint(x0, x1-1); d.line((x, p, x, min(y1, p+step-1)), fill=tuple(int(q*.68) for q in base))
def sea(d, box, a, b, lines=160):
    x0, y0, x1, y1 = box; d.rectangle(box, fill=a)
    for _ in range(lines): x, y = random.randint(x0, x1), random.randint(y0, y1); d.line((x, y, min(x1, x+random.randint(3, 14)), y), fill=b)
def box(d, r, fill, hi=None):
    d.rectangle(r, fill=fill, outline=O)
    if hi: d.line((r[0]+1, r[1]+1, r[2]-1, r[1]+1), fill=hi)

# Ferry deck, 462x213 cells
im, d = canvas(462, 213, (24, 70, 92))
for y in range(0, 60): t = y/60; d.line((0, y, 462, y), fill=(int(226-40*t), int(120+30*t), int(110-10*t)))
d.polygon([(280, 60), (310, 38), (338, 30), (366, 42), (400, 60)], fill=(92, 70, 104)); d.rectangle((345, 18, 351, 34), fill=(232, 214, 200)); d.rectangle((344, 14, 352, 18), fill=(255, 236, 160))
sea(d, (0, 60, 462, 213), (24, 70, 92), (44, 112, 124), 420); sea(d, (60, 60, 150, 110), (52, 90, 104), (255, 170, 110), 60)
d.polygon([(30, 100), (432, 100), (456, 128), (432, 196), (30, 196)], fill=(222, 214, 198), outline=O); planks(d, (36, 110, 424, 188), (170, 118, 84)); d.polygon([(425, 110), (446, 128), (425, 188)], fill=(170, 118, 84), outline=O)
for x in range(40, 430, 26): box(d, (x, 90, x+3, 110), (232, 224, 210))
d.line((36, 91, 432, 91), fill=(244, 236, 220)); d.line((36, 92, 432, 92), fill=O); d.line((36, 99, 432, 99), fill=(244, 236, 220))
box(d, (60, 58, 168, 134), (236, 226, 206), (255, 246, 226)); d.rectangle((54, 52, 174, 62), fill=(196, 84, 66), outline=O)
for x in (72, 104): box(d, (x, 74, x+22, 94), (255, 200, 110)); 
box(d, (138, 76, 158, 134), (120, 80, 64)); d.ellipse((94, 104, 114, 124), fill=(240, 120, 90), outline=O); d.ellipse((100, 110, 108, 118), fill=(236, 226, 206), outline=O)
box(d, (250, 118, 310, 130), (146, 96, 70), (190, 132, 94)); box(d, (350, 112, 374, 132), (150, 106, 72), (190, 140, 96)); box(d, (376, 118, 394, 134), (132, 90, 64), (180, 130, 90))
im.save(G + "bg-ferry.png")

def room(name, wall, floor, draw):
    im, d = canvas(376, 184, (20, 18, 43)); d.rectangle((12, 8, 363, 82), fill=wall, outline=O); d.rectangle((12, 74, 363, 82), fill=tuple(int(c*.7) for c in wall), outline=O)
    planks(d, (13, 83, 362, 174), floor, 9); d.rectangle((12, 82, 363, 175), outline=O); draw(d); im.save(G + name + ".png")
def window(d, x, y, sky=(255, 176, 120)):
    box(d, (x, y, x+46, y+34), (110, 74, 58)); d.rectangle((x+3, y+3, x+43, y+31), fill=sky); d.rectangle((x+3, y+21, x+43, y+31), fill=(44, 98, 116)); d.line((x+23, y+3, x+23, y+31), fill=(110, 74, 58)); d.line((x+3, y+16, x+43, y+16), fill=(110, 74, 58))
def home(d):
    window(d, 150, 22); box(d, (30, 28, 58, 82), (128, 84, 62), (170, 116, 84)); d.rectangle((52, 56, 54, 59), fill=(244, 206, 90))
    box(d, (240, 60, 346, 110), (236, 220, 200), (255, 246, 226)); d.rectangle((241, 76, 345, 109), fill=(96, 128, 150), outline=O); box(d, (314, 63, 342, 75), (255, 250, 240))
    box(d, (78, 60, 132, 94), (150, 100, 70), (196, 138, 96)); box(d, (90, 52, 104, 60), (232, 180, 90)); box(d, (112, 50, 126, 61), (240, 232, 214)); d.rectangle((115, 53, 123, 58), fill=(120, 150, 160))
    box(d, (210, 26, 232, 48), (240, 232, 214)); d.rectangle((213, 29, 229, 45), fill=(140, 160, 150))
    d.ellipse((140, 116, 236, 158), fill=(170, 84, 78), outline=O); d.ellipse((150, 121, 226, 153), fill=(206, 122, 98)); box(d, (22, 100, 50, 140), (128, 84, 62), (170, 116, 84)); box(d, (354, 34, 359, 44), (240, 232, 214))
room("bg-room", (198, 178, 160), (150, 104, 80), home)
def clinic(d):
    window(d, 60, 20, (170, 206, 214)); box(d, (22, 28, 48, 82), (190, 206, 200), (230, 240, 236)); d.rectangle((42, 56, 44, 59), fill=(90, 110, 110))
    for x in (212, 250, 288, 326):
        box(d, (x, 18, x+34, 82), (120, 92, 80), (160, 126, 104))
        for y in (24, 38, 52, 66): d.rectangle((x+3, y, x+31, y+10), fill=(70, 60, 72)); [d.rectangle((x+5+q*7, y+3, x+9+q*7, y+10), fill=random.choice([(150, 200, 196), (232, 200, 140), (206, 150, 160), (180, 190, 220)])) for q in range(4)]
    box(d, (120, 92, 214, 118), (204, 190, 170), (240, 230, 210)); box(d, (136, 84, 154, 94), (240, 236, 226)); box(d, (184, 80, 196, 94), (232, 160, 90)); box(d, (24, 112, 76, 134), (120, 156, 156), (170, 200, 196))
    d.ellipse((160, 24, 184, 48), fill=(244, 240, 230), outline=O); d.line((172, 36, 172, 28), fill=O); d.line((172, 36, 178, 38), fill=O)
room("bg-clinic", (188, 204, 198), (168, 148, 130), clinic)

# Hill below the lighthouse
im, d = canvas(462, 213, (240, 160, 130))
for y in range(0, 70): t = y/70; d.line((0, y, 462, y), fill=(int(120+130*t), int(96+80*t), int(140-10*t)))
sea(d, (0, 70, 462, 110), (34, 84, 106), (255, 170, 120), 150)
d.polygon([(0, 104), (120, 92), (300, 96), (462, 84), (462, 213), (0, 213)], fill=(104, 134, 92), outline=O)
for _ in range(900): x, y = random.randint(0, 461), random.randint(108, 212); d.line((x, y, x+random.randint(0, 2), y-2), fill=random.choice([(84, 114, 82), (136, 160, 104), (120, 146, 96)]))
d.polygon([(0, 168), (170, 150), (300, 128), (348, 112), (384, 112), (340, 140), (200, 184), (0, 204)], fill=(206, 170, 136)); [d.point((random.randint(0, 340), random.randint(140, 196)), fill=(170, 136, 112)) for _ in range(200)]
d.polygon([(340, 112), (350, 22), (384, 22), (394, 112)], fill=(240, 230, 214), outline=O); d.polygon([(343, 84), (345, 62), (389, 62), (391, 84)], fill=(196, 84, 66), outline=O); box(d, (346, 12, 388, 24), (90, 80, 100)); box(d, (354, 0, 380, 13), (255, 240, 170)); box(d, (358, 92, 376, 112), (96, 66, 60)); box(d, (362, 40, 370, 50), (255, 210, 120))
for x in range(6, 330, 24): box(d, (x, 100, x+2, 114), (150, 110, 84))
d.line((6, 104, 326, 104), fill=(150, 110, 84)); d.line((6, 109, 326, 109), fill=(150, 110, 84))
for x, y in ((40, 134), (120, 128), (430, 150), (410, 184), (250, 196)):
    d.ellipse((x-12, y-10, x+12, y+8), fill=(70, 104, 84), outline=O)
    for _ in range(9): q, w = x+random.randint(-9, 9), y+random.randint(-7, 4); d.rectangle((q, w, q+2, w+2), fill=random.choice([(150, 140, 220), (120, 150, 230), (190, 150, 220)]))
im.save(G + "bg-hill.png")

# Village square: the harbour painting mirrored, with cobbles in place of the sea.
h = Image.open(G + "harbor.png").convert("RGB"); sq = h.crop((0, 0, 1846, 480)).transpose(0); im = Image.new("RGB", (1846, 852)); 
stone = h.crop((640, 432, 850, 492)); stone = stone.resize((210, 60), 0)
for y in range(420, 852, 60):
    for n, x in enumerate(range(-((y//60*97) % 210), 1846, 210)): im.paste(stone if (n+y//60) % 2 else stone.transpose(0), (x, y))
im.paste(sq.crop((0, 0, 1846, 420)), (0, 0)); seam = sq.crop((0, 420, 1846, 480)); m = Image.linear_gradient("L").resize((1846, 60)).transpose(1)
im.paste(seam, (0, 420), m); im.save(G + "bg-square.png", optimize=True)
