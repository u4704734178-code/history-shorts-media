"""Why the fridge makes bread go stale faster (18:00 slot, 2026-12-26, EVERYDAY FUN FACTS, cartoon style).
Look: bright flat palette over a slowly sliding KITCHEN-TILE grid with drifting crumbs (new background device), thick
dark outlines, Archivo Black outlined captions + Comic Relief bubbles. Devices: an original BREAD-SLICE character that
turns grey and cracked when stale, a sneaky FRIDGE character with a swinging door and frost, a desert-sun "DRIED OUT"
myth crossed out, a poking FINGER squashing soft bread, a round MICROSCOPE WINDOW showing wavy starch strands + water
drops turning into stacked hexagon CRYSTALS (and melting back), a falling THERMOMETER, a KNOCK-KNOCK brick bread, a RAIN
CLOUD + steaming kettle, a FAST-FORWARD sign, a cool FREEZER character in shades + giant PAUSE sign, a TOASTER character
popping the slice, an OVEN with heat waves, steam swirls, a three-way vote board, CTA with confetti.
Helpers (text, bubbles, bursts, faces, puffs) come from the 2026-12-25 episode.
Usage: python3 ep_2026_12_26_bread_fridge.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random
from PIL import Image, ImageDraw
import render as R
from render import place, p, eo, eio, eback, clamp, CX, W, H
import ep_2026_12_25_pen_cap_hole as K
from ep_2026_12_25_pen_cap_hole import (ct, bubble, burst, chip, squash, show, wob, face, puff, arrow, no_sign, E, A,
                                        mix, lerp, F_COM, YEL, MINT, CORAL, SKY, CREAM, OUT, WHITE, OW, STEEL)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-26-1800')
os.makedirs(R.HERE, exist_ok=True)

CRUST = (204, 128, 58); CRUMB = (255, 226, 160); STALE_C = (196, 186, 160); STALE_K = (150, 120, 90)
FRIDGE = (236, 244, 252); FROST = (200, 232, 255); WATER = (90, 170, 240); STARCH = (250, 236, 190)
FLAME = (255, 140, 40); STEEL_D = (160, 170, 186); BOX = (150, 210, 255)

BGS = [(255, 241, 196), (255, 222, 228), (210, 246, 234), (255, 236, 200), (205, 233, 255), (210, 246, 234),
       (205, 233, 255), (205, 233, 255), (255, 241, 196), (255, 222, 228), (255, 236, 200), (210, 246, 234),
       (255, 241, 196)]


def make_bg():
    return Image.new('RGBA', (W, H), BGS[0] + (255,))


def scene_of(G):
    for i in range(len(CUTS) - 1):
        if G < CUTS[i + 1]: return i
    return len(CUTS) - 2


CR = [(random.Random(k).uniform(40, W - 40), random.Random(k + 300).uniform(0, 1), random.Random(k + 600).uniform(8, 16),
       random.Random(k + 900).uniform(0.02, 0.05)) for k in range(18)]


def dust(G):
    base = BGS[scene_of(G)]
    lay = Image.new('RGBA', (W, H), base + (255,))
    d = ImageDraw.Draw(lay)
    tile = 150
    ox = (G * 14) % tile; oy = (G * 22) % tile
    dark = mix(base, (255, 255, 255), 0.45)
    for i in range(-1, W // tile + 2):
        for j in range(-1, H // tile + 2):
            if (i + j) % 2 == 0:
                x, y = i * tile - ox, j * tile - oy
                d.rounded_rectangle((x + 6, y + 6, x + tile - 6, y + tile - 6), radius=22, fill=dark + (255,))
    for x, ph, r, sp in CR:
        y = ((G * sp + ph) % 1) * (H + 80) - 40
        a = G * 1.5 + ph * 7
        pts = [(x + math.cos(a + k * 2.1) * r, y + math.sin(a + k * 2.1) * r * 0.8) for k in range(3)]
        d.polygon(pts, fill=mix(base, CRUST, 0.35) + (255,))
    return lay


R.make_bg = make_bg
R.dust = dust


# ---------- characters & props ----------
def bread(d, cx, by, s=1.0, sx=1.0, sy=1.0, G=0.0, mood='happy', stale=0.0, ph=0.0, look=0.0, shiver=0.0):
    """original bread-slice character: two rounded top bumps, crust outline, crumb dots; stale -> grey + cracks"""
    if sx <= 0.01: return
    cx += math.sin(G * 40 + ph) * 6 * shiver
    w = 300 * s * sx; h = 300 * s * sy
    top = by - h
    crust = mix(CRUST, STALE_K, stale); crumb = mix(CRUMB, STALE_C, stale)
    r = w * 0.3
    for col, ins, wd in ((crust, 0, OW), (crumb, 26 * s, 0)):
        x0, x1 = cx - w / 2 + ins, cx + w / 2 - ins
        yb = by - ins
        d.rounded_rectangle((x0, top + r, x1, yb), radius=int(30 * s), fill=col, outline=OUT if wd else None, width=wd)
        d.ellipse((x0 - 18 * s + (ins * 0.3), top + ins, cx + 14 * s, top + 2 * r + 20 * s - ins * 0.2), fill=col,
                  outline=OUT if wd else None, width=wd)
        d.ellipse((cx - 14 * s, top + ins, x1 + 18 * s - (ins * 0.3), top + 2 * r + 20 * s - ins * 0.2), fill=col,
                  outline=OUT if wd else None, width=wd)
        if wd:  # hide inner outline seams
            d.rectangle((x0 + wd, top + r + 30 * s, x1 - wd, yb - wd - 4), fill=col)
            d.ellipse((x0 - 18 * s + wd, top + wd, cx + 14 * s - wd, top + 2 * r + 20 * s - wd), fill=col)
            d.ellipse((cx - 14 * s + wd, top + wd, x1 + 18 * s - wd, top + 2 * r + 20 * s - wd), fill=col)
    rnd = random.Random(7)
    for k in range(9):
        x = cx + rnd.uniform(-0.32, 0.32) * w; y = top + rnd.uniform(0.35, 0.9) * h
        E(d, x, y, 6 * s, 4 * s, mix(crumb, crust, 0.35), 0)
    if stale > 0.3:
        a = clamp((stale - 0.3) / 0.7)
        for (x0, y0, pts) in ((-0.3, 0.3, [(0.05, 0.08), (-0.02, 0.16), (0.06, 0.24)]),
                              (0.25, 0.55, [(-0.06, 0.06), (0.02, 0.14), (-0.05, 0.22)])):
            P = [(cx + x0 * w, top + y0 * h)] + [(cx + (x0 + dx) * w, top + (y0 + dy * a) * h) for dx, dy in pts]
            d.line(P, fill=OUT, width=max(3, int(6 * s)), joint='curve')
    face(d, cx, top + h * 0.58, s * 0.95, G, mood, look, ph)


def fridge(d, cx, by, s=1.0, G=0.0, mood='happy', door=0.0, frost=0.0, sx=1.0, sy=1.0, shades=False, label=None):
    """original fridge character; door (0 closed .. 1 open) swings to the right revealing a frosty inside"""
    if sx <= 0.01: return (cx, by)
    w = 340 * s * sx; h = 640 * s * sy
    x0, x1, top = cx - w / 2, cx + w / 2, by - h
    d.rounded_rectangle((x0 + 14, top + 14, x1 + 14, by + 14), radius=int(50 * s), fill=OUT)
    d.rounded_rectangle((x0, top, x1, by), radius=int(50 * s), fill=FRIDGE, outline=OUT, width=OW)
    # inside
    if door > 0.02:
        d.rounded_rectangle((x0 + 22 * s, top + 22 * s, x1 - 22 * s, by - 22 * s), radius=int(34 * s),
                            fill=mix(FROST, WHITE, 0.3), outline=OUT, width=6)
        for k in range(1, 3):
            y = top + h * k / 3
            d.line([(x0 + 26 * s, y), (x1 - 26 * s, y)], fill=STEEL_D, width=max(4, int(8 * s)))
        # door panel swung out (perspective squeeze)
        dw = w * (1 - door) + 60 * s * door
        d.polygon([(x1, top + 10 * s), (x1 + dw, top + 40 * s * door), (x1 + dw, by - 40 * s * door), (x1, by - 10 * s)],
                  fill=mix(FRIDGE, STEEL_D, 0.25), outline=OUT, width=OW)
    else:
        d.line([(x0 + 10, top + h * 0.33), (x1 - 10, top + h * 0.33)], fill=OUT, width=max(4, int(7 * s)))
        d.rounded_rectangle((x0 + 30 * s, top + h * 0.40, x0 + 54 * s, top + h * 0.60), radius=int(12 * s),
                            fill=STEEL, outline=OUT, width=5)
        d.rounded_rectangle((x0 + 30 * s, top + h * 0.12, x0 + 54 * s, top + h * 0.24), radius=int(12 * s),
                            fill=STEEL, outline=OUT, width=5)
        face(d, cx + 20 * s, top + h * 0.58, s * 1.1, G, mood, ph=0.6, shades=shades)
    if frost > 0:
        for k in range(7):
            a = G * 1.2 + k * 0.9
            x = cx + math.sin(a * 1.3 + k) * w * 0.7
            y = top + ((G * 0.18 + k / 7) % 1) * h
            snow(d, x, y, 16 * s * frost)
    return (x1, top)


def snow(d, x, y, r, col=WHITE):
    for k in range(3):
        a = k * math.pi / 3
        d.line([(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], fill=OUT,
               width=max(4, int(r * 0.45)) + 4)
    for k in range(3):
        a = k * math.pi / 3
        d.line([(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], fill=col,
               width=max(3, int(r * 0.45)))


def drop(d, x, y, r, col=WATER, a=1.0):
    pts = [(x, y - r * 1.6)] + [(x + math.cos(t) * r, y + math.sin(t) * r) for t in [i * math.pi / 10 - 0.15 for i in range(12)]]
    d.polygon(pts, fill=A(col, a), outline=A(OUT, a), width=5)
    E(d, x - r * 0.35, y - r * 0.2, r * 0.2, r * 0.28, A(WHITE, a), 0)


def hexa(d, x, y, r, col=WHITE, a=1.0):
    pts = [(x + math.cos(k * math.pi / 3 + math.pi / 6) * r, y + math.sin(k * math.pi / 3 + math.pi / 6) * r) for k in range(6)]
    d.polygon(pts, fill=A(col, a), outline=A(OUT, a), width=6)


def micro(L, d, cx, cy, r, G, q, water=1.0, label=None, t=0.0, lt=0.0):
    """round microscope window: q=0 wavy starch gel with water drops, q=1 stacked hexagon crystals"""
    E(d, cx + 12, cy + 12, r + 14, r + 14, OUT, 0)
    E(d, cx, cy, r + 14, r + 14, YEL, OW)
    E(d, cx, cy, r, r, mix(STARCH, WHITE, 0.4), 6)
    # starch strands
    if q < 1:
        for k in range(5):
            y0 = cy - r * 0.6 + k * r * 0.3
            amp = 26 * (1 - q)
            pts = [(cx - r * 0.8 + i * r * 0.08, y0 + math.sin(i * 0.9 + G * 3 + k) * amp) for i in range(21)
                   if (cx - r * 0.8 + i * r * 0.08 - cx) ** 2 + (y0 - cy) ** 2 < (r * 0.92) ** 2]
            if len(pts) > 1:
                d.line(pts, fill=A(OUT, 1 - q), width=18, joint='curve')
                d.line(pts, fill=A(CRUST, 1 - q), width=10, joint='curve')
    # crystals pack in
    if q > 0:
        for i in range(-2, 3):
            for j in range(-2, 3):
                x = cx + i * r * 0.3 + (j % 2) * r * 0.15; y = cy + j * r * 0.26
                if (x - cx) ** 2 + (y - cy) ** 2 > (r * 0.75) ** 2: continue
                k = (i + 2) * 5 + (j + 2)
                qq = clamp(q * 1.6 - k * 0.025)
                if qq > 0:
                    hexa(d, x + (1 - qq) * 60 * math.sin(k), y + (1 - qq) * 60 * math.cos(k), r * 0.14 * eback(qq, 2),
                         mix(WHITE, STARCH, 0.5), 1.0)
    # water drops: inside the gel, pushed outward when water<1
    for k in range(6):
        a = k * math.pi / 3 + 0.4
        rr = r * (0.42 + 0.95 * (1 - water))
        x = cx + math.cos(a) * rr + math.sin(G * 4 + k) * 8
        y = cy + math.sin(a) * rr
        drop(d, x, y, 22)
    if label:
        show(L, chip(label, WHITE, 40), cx, cy + r + 70, t, lt)


def thermo(d, x, y, h, lvl, col=CORAL):
    d.rounded_rectangle((x - 34, y - h, x + 34, y), radius=34, fill=WHITE, outline=OUT, width=OW)
    E(d, x, y + 20, 58, 58, col, OW)
    top = y - 30 - (h - 70) * clamp(lvl)
    d.rounded_rectangle((x - 16, top, x + 16, y), radius=16, fill=col)
    E(d, x, y + 20, 44, 44, col, 0)
    for k in range(5):
        yy = y - 60 - k * (h - 90) / 4
        d.line([(x + 34, yy), (x + 60, yy)], fill=OUT, width=6)


def toaster(d, cx, by, s, sx, sy, G, mood='happy', pop_q=0.0, stale=0.0):
    if sx <= 0.01: return
    w, h = 420 * s * sx, 300 * s * sy
    top = by - h
    # slice behind, rising
    bread(d, cx, top + 120 * s - pop_q * 260 * s, 0.85 * s, G=G, mood='wow' if pop_q > 0.5 else 'happy', stale=stale, ph=2)
    d.rounded_rectangle((cx - w / 2 + 14, top + 14, cx + w / 2 + 14, by + 14), radius=int(70 * s), fill=OUT)
    d.rounded_rectangle((cx - w / 2, top, cx + w / 2, by), radius=int(70 * s), fill=CORAL, outline=OUT, width=OW)
    d.rounded_rectangle((cx - w * 0.36, top - 10, cx + w * 0.36, top + 30 * s), radius=int(16 * s), fill=OUT)
    d.rounded_rectangle((cx + w / 2 - 10, top + h * 0.3 + pop_q * -20, cx + w / 2 + 50 * s, top + h * 0.3 + 34 * s),
                        radius=10, fill=STEEL, outline=OUT, width=6)
    face(d, cx, top + h * 0.55, s, G, mood, ph=1.1)


def oven(d, cx, by, s, sx, sy, G, glow=0.0):
    if sx <= 0.01: return
    w, h = 400 * s * sx, 380 * s * sy
    top = by - h
    d.rounded_rectangle((cx - w / 2 + 14, top + 14, cx + w / 2 + 14, by + 14), radius=int(40 * s), fill=OUT)
    d.rounded_rectangle((cx - w / 2, top, cx + w / 2, by), radius=int(40 * s), fill=MINT, outline=OUT, width=OW)
    for k in range(3):
        E(d, cx - w * 0.3 + k * w * 0.3, top + 40 * s, 18 * s, 18 * s, WHITE, 5)
    win = mix((90, 60, 60), FLAME, glow)
    d.rounded_rectangle((cx - w * 0.38, top + 90 * s, cx + w * 0.38, by - 40 * s), radius=int(30 * s), fill=win,
                        outline=OUT, width=OW)
    d.rounded_rectangle((cx - w * 0.3, top + 70 * s, cx + w * 0.3, top + 84 * s), radius=6, fill=STEEL, outline=OUT, width=4)


def waves(d, cx, cy, n, G, col=FLAME, a=1.0, sp=1.0):
    for k in range(n):
        x = cx + (k - (n - 1) / 2) * 70
        lf = (G * 0.8 * sp + k * 0.33) % 1
        pts = [(x + math.sin(i * 0.8 + G * 6 + k) * 14, cy - lf * 140 - i * 12) for i in range(10)]
        d.line(pts, fill=A(OUT, a * (1 - lf)), width=16, joint='curve')
        d.line(pts, fill=A(col, a * (1 - lf)), width=9, joint='curve')


def cloud(d, cx, cy, s, col=WHITE):
    for dx, dy, r in ((-90, 10, 70), (0, -30, 95), (95, 10, 70), (0, 30, 80)):
        E(d, cx + dx * s, cy + dy * s, r * s, r * s * 0.85, col, OW)
    for dx, dy, r in ((-90, 10, 62), (0, -30, 87), (95, 10, 62), (0, 30, 72)):
        E(d, cx + dx * s, cy + dy * s, r * s, r * s * 0.85, col, 0)


def finger(d, x, y, s):
    d.rounded_rectangle((x - 50 * s, y - 380 * s, x + 50 * s, y), radius=int(50 * s), fill=(255, 205, 170), outline=OUT,
                        width=OW)
    d.rounded_rectangle((x - 30 * s, y - 80 * s, x + 30 * s, y - 20 * s), radius=int(20 * s), fill=(255, 230, 220),
                        outline=OUT, width=5)


def ff_sign(d, cx, cy, s, col=SKY):
    for k in range(2):
        x = cx - 60 * s + k * 110 * s
        d.polygon([(x - 60 * s, cy - 80 * s), (x + 60 * s, cy), (x - 60 * s, cy + 80 * s)], fill=col, outline=OUT, width=OW)


def pause_sign(d, cx, cy, s):
    E(d, cx, cy, 130 * s, 130 * s, SKY, OW + 2)
    for k in (-1, 1):
        d.rounded_rectangle((cx + k * 45 * s - 24 * s, cy - 70 * s, cx + k * 45 * s + 24 * s, cy + 70 * s), radius=int(10 * s),
                            fill=WHITE, outline=OUT, width=6)


def xmark(d, cx, cy, r, q, a=1.0):
    for a_, b_ in (((cx - r, cy - r * 0.8), (cx + r, cy + r * 0.8)), ((cx + r, cy - r * 0.8), (cx - r, cy + r * 0.8))):
        x1 = lerp(a_[0], b_[0], q); y1 = lerp(a_[1], b_[1], q)
        d.line([a_, (x1, y1)], fill=A(OUT, a), width=54)
        d.line([a_, (x1, y1)], fill=A(CORAL, a), width=34)


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-5.70 fridge 0.4 / secretly 0.9 / ruining 1.5 / bread 2.1 / In there 2.7 / stale 3.9 / faster 4.8
    show(L, ct('YOUR FRIDGE', 104, SKY), CX, 320, t, 0.3)
    wob(L, 'IS RUINING', 86, CORAL, CX, 450, t, G, 1.45)
    if t < 2.7:
        q = eback(p(t, 0.0, 0.6), 2.0)
        fridge(d, CX - 130, 1480 + (1 - q) * 700, 1.25, G, mood='happy', shades=t > 0.9, label=None)
        if t > 0.9:
            show(L, chip('SECRETLY...', WHITE, 40), CX - 130, 1580, t, 0.9)
        sx, sy = squash(p(t, 2.0, 0.5))
        bread(d, CX + 250, 1500, 0.75, sx, sy, G, mood='happy', look=-0.6)
    else:
        dq = eo(p(t, 2.6, 0.4))
        fridge(d, CX - 150, 1480, 1.25, G, door=dq, frost=dq)
        st = eio(p(t, 3.8, 1.6))
        bread(d, CX - 150, 1260, 0.62, G=G, mood='worried' if st > 0.3 else 'wow', stale=st, shiver=1.0)
        show(L, ct('STALE', 110, mix(CRUMB, STALE_K, 0.5)), CX, 590, t, 3.85)
        show(L, burst('FASTER!', 74, YEL, tcol=CORAL, pad=0.9), CX + 280, 820, t, 4.75)


def s2(L, d, t, G, T):  # 5.70-7.05 Wait 0.1 / what 0.7
    show(L, burst('WAIT...', 100, YEL, tcol=CORAL, pad=0.95), CX, 430, t, 0.05)
    show(L, ct('WHAT?!', 150, SKY), CX, 760, t, 0.65)
    sx, sy = squash(p(t, 0.0, 0.5))
    bread(d, CX, 1550, 1.2, sx, sy, G, mood='wow', stale=0.6)
    for k in range(3):
        if t > 0.6 + k * 0.15:
            q = squash(p(t, 0.6 + k * 0.15, 0.4))[0]
            if q > 0:
                im = ct('?', int(90 * q) + 1, [CORAL, MINT, SKY][k])
                place(L, im, CX - 260 + k * 260, 1010 + math.sin(G * 6 + k) * 15 - (k % 2) * 60)


def s3(L, d, t, G, T):  # 7.05-10.20 twist 0.45 / Stale bread 1.35 / isn't 1.95 / dried out 2.35-2.75
    show(L, chip('PLOT TWIST!', CORAL, 50, WHITE), CX, 300, t, 0.35)
    show(L, ct('STALE BREAD', 96, CREAM), CX, 440, t, 1.3)
    show(L, ct("ISN'T DRIED OUT", 84, MINT), CX, 560, t, 1.9)
    # desert sun drying idea, crossed out
    sx, sy = squash(p(t, 0.0, 0.5))
    if sx > 0:
        for k in range(10):
            a = k * math.pi / 5 + G * 0.8
            d.line([(CX + 250 + math.cos(a) * 110 * sx, 860 + math.sin(a) * 110 * sx),
                    (CX + 250 + math.cos(a) * 160 * sx, 860 + math.sin(a) * 160 * sx)], fill=OUT, width=18)
            d.line([(CX + 250 + math.cos(a) * 112 * sx, 860 + math.sin(a) * 112 * sx),
                    (CX + 250 + math.cos(a) * 158 * sx, 860 + math.sin(a) * 158 * sx)], fill=YEL, width=10)
        E(d, CX + 250, 860, 90 * sx, 90 * sy, YEL, OW)
        face(d, CX + 250, 850, 0.8 * sx, G, 'happy', shades=True)
        bread(d, CX - 120, 1430, 1.0, sx, sy, G, mood='worried' if t < 2.35 else 'happy', stale=0.7, look=0.5)
        # dry cracked ground
        d.rounded_rectangle((180, 1440, 900, 1520), radius=30, fill=(232, 196, 130), outline=OUT, width=OW)
        for k in range(5):
            x = 260 + k * 150
            d.line([(x, 1450), (x + 30, 1480), (x - 10, 1510)], fill=OUT, width=6)
    if t > 2.3:
        xmark(d, CX + 60, 1110, 340, eo(p(t, 2.3, 0.3)))


def s4(L, d, t, G, T):  # 10.20-15.25 Fresh 0.1 / soft 0.8 / water 1.6 / starch 2.6 / squishy gel 4.0-4.4
    show(L, ct('FRESH BREAD', 96, CORAL), CX, 310, t, 0.05)
    show(L, chip('= SOFT', MINT, 50), CX, 430, t, 0.75)
    if t < 1.55:
        pk = max(0.0, math.sin((t - 0.6) * 7)) if t > 0.6 else 0.0
        sx, sy = squash(p(t, 0.0, 0.5))
        bread(d, CX, 1450, 1.4, sx * (1 + 0.12 * pk), sy * (1 - 0.18 * pk), G, mood='happy' if pk < 0.5 else 'wow')
        if t > 0.6:
            finger(d, CX + 40, 1450 - 1.4 * 300 * (1 - 0.18 * pk) + 10, 1.0)
        if pk > 0.5:
            show(L, burst('SQUISH!', 56, YEL, tcol=SKY, pad=0.8), CX - 260, 900, t, 0.8)
    else:
        micro(L, d, CX + 40, 1000, 330, G, 0.0, water=1.0)
        show(L, chip('WATER', WATER, 42, WHITE), CX + 300, 640, t, 1.55)
        show(L, chip('STARCH', CRUST, 42, WHITE), CX - 230, 640, t, 2.55)
        show(L, ct('SQUISHY GEL!', 88, MINT), CX + 40, 1480, t, 3.95)


def s5(L, d, t, G, T):  # 15.25-21.05 cools 0.75 / pushes 1.95 / water out 2.55 / packs 3.35 / hard little crystals 4.25-4.85
    show(L, ct('AS IT COOLS...', 84, SKY), CX, 300, t, 0.65)
    thermo(d, 150, 1500, 520, 0.9 - 0.7 * eio(p(t, 0.7, 1.5)), col=lerp_col(t))
    w = 1 - eio(p(t, 1.9, 1.2))
    q = eio(p(t, 3.3, 1.2))
    micro(L, d, CX + 70, 960, 320, G, q, water=w)
    if t > 1.9:
        show(L, chip('WATER OUT!', WATER, 42, WHITE), CX + 70, 520, t, 2.5, s1=3.9)
        for k in range(3):
            arrow(d, CX + 70 + math.cos(k * 2.1 + 0.4) * 160, 960 + math.sin(k * 2.1 + 0.4) * 160,
                  CX + 70 + math.cos(k * 2.1 + 0.4) * (230 + 60 * eo(p(t, 1.9, 0.6))),
                  960 + math.sin(k * 2.1 + 0.4) * (230 + 60 * eo(p(t, 1.9, 0.6))), WATER, 14)
    show(L, ct('HARD LITTLE', 84, CREAM), CX + 40, 1430, t, 4.2)
    wob(L, 'CRYSTALS!', 110, CORAL, CX + 40, 1560, t, G, 4.6)


def lerp_col(t):
    return mix(CORAL, SKY, eio(p(t, 0.7, 1.5)))


def s6(L, d, t, G, T):  # 21.05-23.45 even happens 0.35 / humid kitchen 1.25-1.65
    show(L, ct('EVEN IN A', 80, CREAM), CX, 310, t, 0.3)
    show(L, ct('HUMID KITCHEN!', 92, SKY), CX, 430, t, 1.2)
    sx, sy = squash(p(t, 0.0, 0.5))
    cloud(d, CX - 40, 700, 1.1 * sx)
    for k in range(7):
        lf = (G * 1.3 + k / 7) % 1
        x = CX - 220 + k * 70
        drop(d, x, 800 + lf * 500, 16, a=clamp(min(lf, 1 - lf) * 5) * (1 if sx > 0 else 0))
    bread(d, CX - 40, 1520, 1.0, sx, sy, G, mood='angry', stale=0.85)
    # steaming kettle on the right
    kq = squash(p(t, 1.2, 0.5))
    if kq[0] > 0:
        kx, ky = CX + 300, 1460
        E(d, kx, ky, 110 * kq[0], 90 * kq[1], MINT, OW)
        d.polygon([(kx + 90, ky - 20), (kx + 190, ky - 90), (kx + 180, ky - 60), (kx + 100, ky + 30)], fill=MINT,
                  outline=OUT, width=6)
        waves(d, kx + 190, ky - 110, 1, G, WHITE)
    show(L, chip('STILL HARD', WHITE, 40), CX - 40, 1640, t, 1.6)


def s7(L, d, t, G, T):  # 23.45-27.90 crystals 0.45 / form faster 1.35 / cold 2.15 / fridge 3.15 / speeds it up 3.55
    show(L, ct('CRYSTALS FORM', 82, CREAM), CX, 300, t, 0.4)
    show(L, ct('FASTER IN THE COLD', 74, SKY), CX, 410, t, 1.3)
    sx, sy = squash(p(t, 0.0, 0.5))
    fq = eo(p(t, 3.1, 0.4))
    fridge(d, CX - 170, 1450, 1.0, G, door=1.0, frost=1.0, sx=sx, sy=sy)
    if sx > 0:
        # crystals multiply inside the fridge
        n = int(clamp((t - 0.4) / 3.5) * 14)
        for k in range(n):
            x = CX - 170 + ((k * 73) % 200) - 100
            y = 900 + ((k * 131) % 440)
            hexa(d, x, y, 26 + 4 * math.sin(G * 6 + k), mix(WHITE, FROST, 0.5))
        bread(d, CX - 170, 1340, 0.5, G=G, mood='worried', stale=clamp((t - 0.4) / 3.5), shiver=1.0)
    if t > 2.1:
        thermo(d, CX + 300, 1000, 300, 0.15, col=SKY)
        snow(d, CX + 300, 640, 40)
    if t > 3.1:
        ff_sign(d, CX + 280, 1330, 0.9 * fq)
        show(L, burst('SPEEDS IT UP!', 58, YEL, tcol=CORAL, pad=0.85), CX, 1620, t, 3.5)


def s8(L, d, t, G, T):  # 27.90-33.10 freezer 0.2 / below freezing 1.1 / almost stops 2.3-2.7 / freeze 3.7 / instead 4.5
    show(L, ct('THE FREEZER?', 92, SKY), CX, 300, t, 0.15)
    show(L, chip('BELOW 0°C / 32°F', WHITE, 44), CX, 420, t, 1.05)
    sx, sy = squash(p(t, 0.0, 0.5))
    if t < 3.6:
        # freezer chest character in shades
        if sx > 0:
            bx, by = CX - 120, 1350
            w, h = 380 * sx, 300 * sy
            d.rounded_rectangle((bx - w / 2 + 14, by - h + 14, bx + w / 2 + 14, by + 14), radius=40, fill=OUT)
            d.rounded_rectangle((bx - w / 2, by - h, bx + w / 2, by), radius=40, fill=BOX, outline=OUT, width=OW)
            d.rounded_rectangle((bx - w / 2 - 14, by - h - 40 * sy, bx + w / 2 + 14, by - h + 30 * sy), radius=24,
                                fill=mix(BOX, WHITE, 0.4), outline=OUT, width=OW)
            face(d, bx, by - h * 0.45, 1.0 * sx, G, 'happy', shades=True)
            for k in range(4):
                snow(d, bx - 200 + k * 130, by - h - 110 + math.sin(G * 3 + k) * 20, 20)
        if t > 2.2:
            pq = squash(p(t, 2.2, 0.5))
            if pq[0] > 0:
                pause_sign(d, CX + 270, 1000, pq[0])
            show(L, ct('ALMOST STOPS', 84, CORAL), CX, 1530, t, 2.25)
    else:
        bq = squash(p(t, 3.55, 0.5))
        bread(d, CX, 1450, 1.2, bq[0], bq[1], G, mood='happy')
        if bq[0] > 0:
            for k in range(6):
                a = k * math.pi / 3 + G * 0.7
                snow(d, CX + math.cos(a) * 330, 1270 + math.sin(a) * 260, 26)
        show(L, burst('FREEZE IT!', 86, YEL, tcol=SKY, pad=0.9), CX, 720, t, 3.65)
        show(L, chip('INSTEAD', MINT, 48), CX, 930, t, 4.45)


def s9(L, d, t, G, T):  # 33.10-36.45 Already stale 0.1-0.5 / pop 1.2 / oven 1.8 / toaster 2.5
    show(L, ct('ALREADY STALE?', 86, CREAM), CX, 300, t, 0.05)
    sx, sy = squash(p(t, 0.0, 0.5))
    if t < 1.1:
        bread(d, CX, 1300, 1.1, sx, sy, G, mood='worried', stale=0.9)
        place(L, ct('KNOCK KNOCK', 60, STALE_K), CX, 760 + math.sin(G * 12) * 6, a=clamp((t - 0.3) * 4))
    else:
        oq = squash(p(t, 1.7, 0.5))
        oven(d, CX - 210, 1480, 0.85, oq[0], oq[1], G, glow=0.6)
        if oq[0] > 0:
            waves(d, CX - 210, 1100, 3, G)
        show(L, chip('OVEN', MINT, 46), CX - 210, 1600, t, 1.75)
        tq = squash(p(t, 2.4, 0.5))
        toaster(d, CX + 220, 1480, 0.75, tq[0], tq[1], G, pop_q=eback(p(t, 2.6, 0.5), 2.5), stale=0.9)
        show(L, chip('TOASTER', CORAL, 46, WHITE), CX + 220, 1600, t, 2.45)
        show(L, ct('POP IT IN!', 90, SKY), CX, 430, t, 1.15)


def s10(L, d, t, G, T):  # 36.45-39.80 heat 0.15 / melts 0.45 / crystals 1.05 / soft again 2.35-2.65
    show(L, ct('HEAT MELTS', 90, CORAL), CX, 300, t, 0.1)
    show(L, ct('THE CRYSTALS', 84, CREAM), CX, 410, t, 1.0)
    q = 1 - eio(p(t, 0.5, 1.6))
    micro(L, d, CX + 30, 880, 260, G, q, water=1 - q)
    waves(d, CX + 30, 1300, 5, G, a=clamp((2.5 - t) / 0.3), sp=1.4)
    if t > 2.3:
        bq = squash(p(t, 2.3, 0.5))
        pk = max(0.0, math.sin((t - 2.3) * 8)) * 0.15
        bread(d, CX + 30, 1660, 0.6, bq[0] * (1 + pk), bq[1] * (1 - pk), G, mood='wow')
        show(L, burst('SOFT AGAIN!', 60, MINT, tcol=WHITE, pad=0.85), CX + 30, 1250, t, 2.35)


def s11(L, d, t, G, T):  # 39.80-41.80 Just eat 0.1-0.5 / warm 1.2
    show(L, ct('JUST EAT IT', 96, CREAM), CX, 320, t, 0.05)
    wob(L, 'WARM!', 150, CORAL, CX, 480, t, G, 1.15)
    sx, sy = squash(p(t, 0.0, 0.5))
    bread(d, CX, 1480, 1.3, sx, sy, G, mood='happy')
    if sx > 0:
        for k in range(3):
            lf = (G * 0.7 + k / 3) % 1
            x = CX - 120 + k * 120
            pts = [(x + math.sin(i * 0.7 + G * 4 + k) * 22, 1040 - lf * 160 - i * 18) for i in range(10)]
            d.line(pts, fill=A(OUT, 1 - lf), width=18, joint='curve')
            d.line(pts, fill=A(WHITE, 1 - lf), width=10, joint='curve')


def s12(L, d, t, G, T):  # 41.80-43.50 Where 0.1 / keep your bread 0.6-1.0
    show(L, bubble('Where do you keep YOUR bread?', 64, 640), CX, 470, t, 0.05)
    for k, (lab, col, tc) in enumerate((('COUNTER', YEL, OUT), ('FRIDGE', SKY, WHITE), ('FREEZER', MINT, OUT))):
        show(L, chip(lab, col, 46, tc), CX, 900 + k * 150, t, 0.35 + k * 0.15)
    sx, sy = squash(p(t, 0.1, 0.5))
    bread(d, CX - 280, 1540, 0.55, sx, sy, G, mood='wow', look=0.8)
    show(L, chip('TELL ME IN THE COMMENTS', YEL, 38), CX + 80, 1640, t, 0.9)


def s13(L, d, t, G, T):  # 43.50-46.40 Follow 0.1 / fun fact 0.7 / every day 1.4
    show(L, ct('FOLLOW', 150, CORAL), CX, 360, t, 0.05)
    show(L, ct('for a fun fact', 74, CREAM, path=F_COM, sw=7), CX, 520, t, 0.65, kind='rise')
    wob(L, 'EVERY DAY!', 120, MINT, CX, 660, t, G, 1.35)
    sx, sy = squash(p(t, 0.1, 0.5))
    hop = abs(math.sin(G * 4.5)) * 40
    bread(d, CX - 190, 1520 - hop, 0.9, sx, sy, G, mood='happy')
    hop2 = abs(math.sin(G * 4.5 + 1.5)) * 30
    fridge(d, CX + 200, 1560 - hop2, 0.75, G, mood='happy', sx=sx, sy=sy)
    if t > 1.35:
        rnd = random.Random(5)
        for k in range(30):
            x0 = rnd.uniform(120, 920); vy = rnd.uniform(200, 420); ph = rnd.uniform(0, 6)
            y = 760 + (t - 1.35) * vy
            x = x0 + 30 * math.sin(G * 3 + ph)
            d.rectangle((x - 9, y - 5, x + 9, y + 5), fill=[YEL, MINT, CORAL, SKY][k % 4], outline=OUT, width=2)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13]
CUTS = [0.0, 5.70, 7.05, 10.20, 15.25, 21.05, 23.45, 27.90, 33.10, 36.45, 39.80, 41.80, 43.50, 46.40]
R.SCENES = [(f, CUTS[i + 1] - CUTS[i]) for i, f in enumerate(FNS)]
R.STARTS = CUTS[:-1]
R.TOTAL = CUTS[-1]

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        os.makedirs(f'{R.HERE}/stills', exist_ok=True)
        for g in map(float, sys.argv[2:]):
            si, tt = R.at_global(g)
            R.frame(si, tt).save(f'{R.HERE}/stills/g{g:05.1f}.png')
    elif mode == 'scene':
        R.render_scene(int(sys.argv[2]))
    elif mode == 'total':
        print(R.TOTAL, R.STARTS)
