"""Sedlec Ossuary, Czech Republic: a chandelier made of human bones (23:00 slot, 2026-12-29, first WORLD-STRANGE video).
Devices: a shape-drawn swaying BONE CHANDELIER with skull cups and flickering candles + DON'T LOOK UP first frame; a
mini CZECH FLAG chip; a turning GLOBE with a falling MAP PIN on central Europe and a chapel SILHOUETTE with glowing
windows; a LEGEND stamp + hooded abbot silhouette sprinkling soil, a dotted route JERUSALEM -> SEDLEC; a GRAVE FIELD
that fills row by row; a TIMELINE (1300s BLACK DEATH / 1400s WARS) with a rising grave counter; a SKULL PYRAMID that
stacks row by row next to a monk with a lantern; a COUNTER to 40,000 with a skull GARLAND swag; a BONE CHECKLIST around
the chandelier; a SIGNATURE spelled stroke by stroke in bones; a half-open DOOR with a candle; CTA with globe + pin.
Usage: python3 ep_2026_12_29_bone_chandelier.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-29-2300')
os.makedirs(R.HERE, exist_ok=True)

BONE = (230, 218, 188)
BONE_D = (168, 152, 122)
FLAME = (255, 196, 92)
FLAME_C = (255, 240, 190)
SOIL = (120, 84, 52)
FWHITE = (236, 232, 222)
FRED = (200, 44, 44)
FBLUE = (28, 74, 150)
NIGHT = (30, 26, 34)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)
def lerp(a, b, q): return a + (b - a) * q
def E(d, cx, cy, rx, ry, col): d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)


def show(L, im, cx, cy, t, s0, s1=None, dur=0.45, kind='rise', fo=0.3):
    if t < s0: return
    a = 1.0
    if s1 is not None:
        a = clamp((s1 + fo - t) / fo)
        if a <= 0: return
    q = p(t, s0, dur)
    if kind == 'pop':
        place(L, im, cx, cy, a=clamp(q * 2.5) * a, s=0.6 + 0.4 * eback(q))
    else:
        place(L, im, cx, cy + (1 - eo(q)) * 40, a=eo(q) * a)


@functools.lru_cache(None)
def chip(text, col, size=40, fg=INK):
    b = timg(text, 'cardob', size, fg, track=3, shadow=False)
    pad = int(size * 0.25)
    w = b.width - 2 * pad + 44; h = int(size * 1.55)
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((4, 4, 4 + w, 4 + h), radius=h // 2, fill=col + (255,))
    im.alpha_composite(b, (4 + 22 - pad, 4 + (h - b.height) // 2 + 2))
    return im


@functools.lru_cache(None)
def flag_chip(text, size=40):
    b = timg(text, 'cardob', size, INK, track=3, shadow=False)
    pad = int(size * 0.25)
    fw, fh = int(size * 1.5), int(size * 1.0)
    w = b.width - 2 * pad + 44 + fw + 18; h = int(size * 1.55)
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((4, 4, 4 + w, 4 + h), radius=h // 2, fill=CREAM + (255,))
    fx, fy = 4 + 24, 4 + (h - fh) // 2
    dd.rectangle((fx, fy, fx + fw, fy + fh // 2), fill=FWHITE + (255,))
    dd.rectangle((fx, fy + fh // 2, fx + fw, fy + fh), fill=FRED + (255,))
    dd.polygon([(fx, fy), (fx + fw * 0.5, fy + fh / 2), (fx, fy + fh)], fill=FBLUE + (255,))
    dd.rectangle((fx, fy, fx + fw, fy + fh), outline=INK + (255,), width=2)
    im.alpha_composite(b, (fx + fw + 14 - pad, 4 + (h - b.height) // 2 + 2))
    return im


@functools.lru_cache(None)
def stamp_img(text, col=RED, size=84, ang=-8):
    b = timg(text, 'anton', size, col, shadow=False)
    w, h = b.width + 50, b.height + 30
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((4, 4, w - 4, h - 4), radius=14, outline=col + (255,), width=7)
    im.alpha_composite(b, ((w - b.width) // 2, (h - b.height) // 2))
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)


# ---------- props ----------
def skull(d, x, y, s, a, col=BONE):
    if a <= 0: return
    E(d, x, y, 34 * s, 31 * s, A(col, a))
    d.rounded_rectangle((x - 20 * s, y + 10 * s, x + 20 * s, y + 42 * s), radius=int(9 * s), fill=A(col, a))
    for ex in (-1, 1):
        E(d, x + ex * 13 * s, y + 6 * s, 9 * s, 10 * s, A(INK, a))
    d.polygon([(x, y + 16 * s), (x - 5 * s, y + 26 * s), (x + 5 * s, y + 26 * s)], fill=A(INK, a))
    for k in range(-2, 3):
        d.line([(x + k * 7 * s, y + 31 * s), (x + k * 7 * s, y + 41 * s)], fill=A(BONE_D, a), width=max(1, int(2 * s)))


def bone(d, x0, y0, x1, y1, w, a, col=BONE):
    if a <= 0: return
    d.line([(x0, y0), (x1, y1)], fill=A(col, a), width=max(2, int(w)))
    ang = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(ang), math.cos(ang)
    r = w * 0.62
    for (bx, by) in ((x0, y0), (x1, y1)):
        for sg in (-1, 1):
            E(d, bx + nx * sg * w * 0.45, by + ny * sg * w * 0.45, r, r, A(col, a))


def flame(d, x, y, s, a, G, ph=0.0):
    if a <= 0: return
    fl = 1 + 0.18 * math.sin(G * 11 + ph) + 0.1 * math.sin(G * 17 + ph * 2)
    E(d, x, y, 40 * s, 40 * s * fl, A(FLAME, a * 0.10))
    d.polygon([(x, y - 30 * s * fl), (x - 9 * s, y), (x, y + 8 * s), (x + 9 * s, y)], fill=A(FLAME, a))
    E(d, x, y - 2 * s, 4 * s, 9 * s * fl, A(FLAME_C, a))


def chandelier(d, cx, cy, s, a, G, sway=1.0, top=60):
    """front view; cy = hub centre"""
    if a <= 0: return
    off = 18 * s * sway * math.sin(G * 1.1)
    hx = cx + off
    # chain of small bones
    n = max(1, int((cy - 70 * s - top) / (30 * s)))
    for i in range(n):
        y0 = top + i * (cy - 70 * s - top) / n
        y1 = top + (i + 1) * (cy - 70 * s - top) / n
        bone(d, cx + off * (y0 - top) / (cy - top), y0 + 3, cx + off * (y1 - top) / (cy - top), y1 - 3, 6 * s, a, BONE_D)
    # arms: 3 per side, two tiers
    tips = []
    for tier, (dy, span, lift) in enumerate(((0, 300, 90), (95, 210, 60))):
        for sg in (-1, 1):
            for k, fr in enumerate((0.45, 1.0)):
                if tier == 1 and k == 0: continue
                ex = hx + sg * span * fr * s
                ey = cy + dy * s - lift * fr * s + 20 * s
                mx = hx + sg * span * fr * 0.5 * s
                my = cy + dy * s + 50 * s
                bone(d, hx, cy + dy * s, mx, my, 12 * s, a)
                bone(d, mx, my, ex, ey, 12 * s, a)
                tips.append((ex, ey))
    # garlands of tiny skulls between outer tips
    for sg in (-1, 1):
        x0, y0 = hx, cy + 150 * s
        x1, y1 = hx + sg * 300 * s, cy - 50 * s
        for i in range(1, 7):
            u = i / 7
            gx = lerp(x0, x1, u); gy = lerp(y0, y1, u) + 70 * s * math.sin(math.pi * u)
            skull(d, gx, gy, 0.42 * s, a)
    # hub: big skull + pelvis-ish plate
    E(d, hx, cy + 40 * s, 70 * s, 26 * s, A(BONE_D, a))
    skull(d, hx, cy - 20 * s, 1.35 * s, a)
    # lower drop: spine of vertebrae
    for i in range(5):
        E(d, hx, cy + 120 * s + i * 26 * s, (16 - i * 2) * s, 9 * s, A(BONE, a))
    # skull cups + candles
    for i, (ex, ey) in enumerate(tips):
        skull(d, ex, ey, 0.62 * s, a)
        d.rectangle((ex - 7 * s, ey - 52 * s, ex + 7 * s, ey - 16 * s), fill=A(FWHITE, a))
        flame(d, ex, ey - 58 * s, s, a, G, ph=i * 1.7)


def globe(d, cx, cy, r, a, G, spin=0.25):
    if a <= 0: return
    E(d, cx, cy, r, r, A((44, 36, 30), a))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=A(GOLD, a), width=5)
    for k in range(1, 4):
        yy = cy + r * (k - 2) * 0.5
        hw = math.sqrt(max(0, r * r - (yy - cy) ** 2))
        d.line([(cx - hw, yy), (cx + hw, yy)], fill=A(GOLD, a * 0.45), width=2)
    for k in range(6):
        ph = (G * spin + k / 6) % 1.0
        w = r * math.cos(ph * math.pi)
        if abs(w) < 2: continue
        d.ellipse((cx - abs(w), cy - r, cx + abs(w), cy + r), outline=A(GOLD, a * 0.35), width=2)
    # a stylised europe blob
    pts = [(-0.05, -0.45), (0.18, -0.52), (0.32, -0.35), (0.25, -0.18), (0.38, -0.05), (0.2, 0.05),
           (0.05, -0.05), (-0.12, 0.02), (-0.2, -0.15), (-0.12, -0.32)]
    d.polygon([(cx + x * r, cy + y * r) for x, y in pts], fill=A(DIM, a * 0.8))


def pin(d, x, y, s, a, drop=1.0):
    if a <= 0: return
    yy = y - (1 - eo(drop)) * 260
    E(d, x, y + 4, 22 * s * eo(drop), 7 * s * eo(drop), A(INK, a * 0.6))
    d.polygon([(x - 26 * s, yy - 60 * s), (x + 26 * s, yy - 60 * s), (x, yy)], fill=A(RED, a))
    E(d, x, yy - 66 * s, 28 * s, 28 * s, A(RED, a))
    E(d, x, yy - 66 * s, 11 * s, 11 * s, A(CREAM, a))


def chapel(d, cx, base, s, a, glow=0.0, G=0.0):
    if a <= 0: return
    col = A((14, 11, 9), a)
    d.rectangle((cx - 190 * s, base - 220 * s, cx + 190 * s, base), fill=col)
    d.polygon([(cx - 215 * s, base - 215 * s), (cx, base - 360 * s), (cx + 215 * s, base - 215 * s)], fill=col)
    d.rectangle((cx - 50 * s, base - 470 * s, cx + 50 * s, base - 300 * s), fill=col)
    d.polygon([(cx - 62 * s, base - 465 * s), (cx, base - 640 * s), (cx + 62 * s, base - 465 * s)], fill=col)
    d.line([(cx, base - 640 * s), (cx, base - 720 * s)], fill=col, width=int(10 * s))
    d.line([(cx - 26 * s, base - 690 * s), (cx + 26 * s, base - 690 * s)], fill=col, width=int(10 * s))
    d.ellipse((cx - 190 * s, base - 225 * s, cx + 190 * s, base - 210 * s), outline=A(GOLD, a * 0.4), width=2)
    fl = 0.8 + 0.2 * math.sin(G * 9)
    for wx in (-120, 120):
        d.rounded_rectangle((cx + (wx - 28) * s, base - 180 * s, cx + (wx + 28) * s, base - 80 * s), radius=int(26 * s),
                            fill=A(FLAME, a * glow * fl))
    d.rounded_rectangle((cx - 40 * s, base - 120 * s, cx + 40 * s, base), radius=int(38 * s), fill=A((60, 40, 26), a))
    d.rounded_rectangle((cx - 28 * s, base - 410 * s, cx + 28 * s, base - 350 * s), radius=int(26 * s), fill=A(FLAME, a * glow * 0.7 * fl))


def hooded(d, x, y, s, a, col=(16, 12, 10), arm=0.0, lantern=False, G=0.0):
    """hooded robed figure, feet at y"""
    if a <= 0: return
    c = A(col, a)
    d.polygon([(x - 90 * s, y), (x + 90 * s, y), (x + 42 * s, y - 250 * s), (x - 42 * s, y - 250 * s)], fill=c)
    E(d, x, y - 285 * s, 52 * s, 60 * s, c)
    d.polygon([(x - 52 * s, y - 285 * s), (x, y - 360 * s), (x + 52 * s, y - 285 * s)], fill=c)
    E(d, x + 14 * s, y - 275 * s, 28 * s, 34 * s, A((4, 3, 2), a))
    d.ellipse((x - 52 * s, y - 345 * s, x + 52 * s, y - 225 * s), outline=A(GOLD, a * 0.35), width=2)
    if arm:
        ax, ay = x + 40 * s, y - 210 * s
        hx2, hy2 = ax + 120 * s * arm, ay - 30 * s * arm
        d.line([(ax, ay), (hx2, hy2)], fill=c, width=int(30 * s))
        E(d, hx2, hy2, 16 * s, 16 * s, c)
    if lantern:
        lx, ly = x + 120 * s, y - 150 * s
        d.line([(x + 40 * s, y - 200 * s), (lx, ly - 60 * s)], fill=c, width=int(26 * s))
        d.line([(lx, ly - 60 * s), (lx, ly - 30 * s)], fill=A(GOLD, a), width=3)
        d.rectangle((lx - 22 * s, ly - 30 * s, lx + 22 * s, ly + 30 * s), outline=A(GOLD, a), width=4)
        flame(d, lx, ly + 10 * s, 0.9 * s, a, G)


def cross(d, x, y, s, a, col=DIM):
    if a <= 0: return
    d.rectangle((x - 6 * s, y - 60 * s, x + 6 * s, y), fill=A(col, a))
    d.rectangle((x - 24 * s, y - 46 * s, x + 24 * s, y - 34 * s), fill=A(col, a))
    E(d, x, y, 34 * s, 8 * s, A((50, 38, 28), a))


@functools.lru_cache(None)
def num_img(n, size=190, col=CREAM):
    return timg(f'{n:,}', 'anton', size, col)


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-7.1 "Czech" 0.4 / "chandelier" 2.8 / "made of human bones" 3.6-4.9 / "nobody knows" 5.4 / "whose" 6.3
    q = eo(p(t, 0.0, 0.2)) if t > 0 else 1.0
    q = 1.0
    chandelier(d, CX, 800, 1.22, q, G)
    # first frame: big words
    show(L, timg("DON'T LOOK UP", 'anton', 130, RED), CX, 1420, t, -1, s1=1.6)
    show(L, flag_chip('CZECH REPUBLIC', 44), CX, 300, t, 0.35, kind='pop')
    show(L, timg('A CHANDELIER', 'anton', 120, CREAM), CX, 1330, t, 2.75, s1=5.1, kind='pop')
    show(L, timg('MADE OF HUMAN BONES', 'anton', 88, GOLD), CX, 1460, t, 3.6, s1=5.1, kind='pop')
    show(L, timg('NOBODY KNOWS', 'anton', 110, CREAM), CX, 1330, t, 5.35, kind='pop')
    show(L, timg('WHOSE.', 'anton', 120, RED), CX, 1460, t, 6.25, kind='pop')


def s2(L, d, t, G, T):  # 7.1-9.6 "hangs" 0.4 / "little chapel" 0.9-1.5 / "Sedlec" 1.8
    q = eo(p(t, 0.0, 0.35))
    ga = q * clamp((1.3 - t) / 0.4)
    globe(d, CX, 700, 300, ga, G)
    pin(d, CX + 20, 700 - 300 * 0.28, 1.0, ga, drop=p(t, 0.15, 0.5))
    ca = eo(p(t, 0.9, 0.45))
    chapel(d, CX, 1300, 1.0, ca, glow=ca, G=G)
    show(L, flag_chip('CZECH REPUBLIC', 40), CX, 300, t, 0.0, kind='pop', dur=0.01)
    show(L, timg('SEDLEC', 'anton', 140, GOLD), CX, 1420, t, 1.75, kind='pop')
    show(L, chip('A LITTLE CHAPEL', CREAM, 38), CX, 1530 - 30, t, 0.9, s1=1.7, kind='pop')


def s3(L, d, t, G, T):  # 9.6-14.0 "Legend" 0.2 / "abbot" 1.1 / "sprinkled" 1.4 / "holy soil" 1.9 / "Jerusalem" 2.8 / "graveyard" 3.6
    q = eo(p(t, 0.0, 0.3))
    show(L, stamp_img('LEGEND SAYS', GOLD, 92, -6), CX, 320, t, 0.15, kind='pop')
    # route
    ra = eo(p(t, 2.7, 0.4))
    if ra > 0:
        x0, y0, x1, y1 = CX + 330, 700, CX - 300, 640
        n = 16
        for i in range(int(n * eo(p(t, 2.75, 0.8)))):
            u = i / n
            xx = lerp(x0, x1, u); yy = lerp(y0, y1, u) - 90 * math.sin(math.pi * u)
            E(d, xx, yy, 6, 6, A(GOLD, ra))
        place(L, chip('JERUSALEM', GOLD, 32), x0 - 40, y0 + 50, a=ra)
        place(L, chip('SEDLEC', CREAM, 32), x1 + 30, y1 + 50, a=ra)
    hooded(d, CX - 120, 1260, 1.25, q, arm=eo(p(t, 1.1, 0.4)))
    # soil falling
    if t > 1.4:
        hx2, hy2 = CX - 120 + 40 * 1.25 + 120 * 1.25, 1260 - 210 * 1.25 - 30 * 1.25
        for k in range(26):
            ph = (G * 1.3 + k * 0.137) % 1.0
            xx = hx2 + 10 + 60 * ph + 14 * math.sin(k * 3.1)
            yy = hy2 + 20 + ph * 420
            E(d, xx, yy, 5, 5, A(SOIL, clamp((t - 1.4) * 2) * (1 - ph * 0.6)))
    for i, gx in enumerate((CX + 80, CX + 190, CX + 300)):
        cross(d, gx, 1290, 1.0, eo(p(t, 3.5 + i * 0.1, 0.3)))
    show(L, timg('HOLY SOIL', 'anton', 120, CREAM), CX, 1390, t, 1.85, kind='pop')
    show(L, chip('c. 1278 · ON THE GRAVEYARD', CREAM, 36), CX, 1515, t, 3.55, kind='pop')


def s4(L, d, t, G, T):  # 14.0-16.8 "Suddenly" 0.2 / "everyone" 0.9 / "buried here" 1.9-2.6
    rows = 6
    n_on = 0
    for r in range(rows):
        y = 760 + r * 110
        sc = 0.6 + r * 0.1
        cols = 5 + r
        for c in range(cols):
            k = r * 12 + c
            st = 0.3 + k * 0.03
            a = eo(p(t, st, 0.25))
            if a > 0: n_on += 1
            x = CX - (cols - 1) * 75 * sc / 0.8 / 2 + c * 75 * sc / 0.8
            cross(d, x, y, sc, a, col=BONE_D if r % 2 else DIM)
    show(L, timg('SUDDENLY', 'anton', 110, CREAM), CX, 320, t, 0.15, kind='pop')
    show(L, timg('EVERYONE', 'anton', 130, GOLD), CX, 460, t, 0.85, kind='pop')
    show(L, timg('WANTED IN', 'anton', 110, RED), CX, 1460, t, 1.9, kind='pop')


def s5(L, d, t, G, T):  # 16.8-19.9 "Then came" 0.3 / "Black Death" 0.9-1.6 / "then war" 2.2-2.8
    q = eo(p(t, 0.0, 0.3))
    y = 760
    d.line([(CX - 380, y), (CX - 380 + 760 * eo(p(t, 0.1, 0.6)), y)], fill=A(GOLD, q), width=6)
    for i, (xx, lab, sub, st, col) in enumerate(((CX - 200, '1300s', 'BLACK DEATH', 0.9, RED),
                                                  (CX + 200, '1400s', 'WARS', 2.2, CREAM))):
        a = eo(p(t, st, 0.35))
        E(d, xx, y, 18 * a, 18 * a, A(col, a))
        place(L, timg(lab, 'cardob', 52, GOLD), xx, y - 80, a=a)
        place(L, timg(sub, 'anton', 92 if i == 0 else 110, col), xx, y + 110, a=a, s=0.6 + 0.4 * eback(p(t, st, 0.45)))
    # rising grave counter
    nshow = int(30000 * eo(p(t, 0.9, 2.0)))
    ca = eo(p(t, 0.9, 0.3))
    if ca > 0:
        for k in range(18):
            u = k / 17
            if u > nshow / 30000: break
            cross(d, CX - 360 + u * 720, 1280 - (k % 3) * 40, 0.8, ca, col=DIM)
        place(L, timg('THOUSANDS OF GRAVES', 'anton', 88, CREAM), CX, 1440, a=ca)
    show(L, timg('THEN CAME...', 'anton', 120, CREAM), CX, 340, t, 0.25, kind='pop')


def s6(L, d, t, G, T):  # 19.9-25.8 "bones" 0.8 / "dug up" 1.2 / "piled" 2.1 / "pyramids" 2.7 / "reportedly" 3.6 / "half-blind monk" 4.5-5.6
    base = 1200
    rows = [6, 5, 4, 3, 2, 1]
    k = 0
    px = CX - 110
    for r, n in enumerate(rows):
        for c in range(n):
            st = 0.9 + k * 0.09
            a = eo(p(t, st, 0.2))
            x = px - (n - 1) * 34 + c * 68
            y = base - r * 62 - (1 - a) * 50
            skull(d, x, y, 0.85, a)
            k += 1
    hooded(d, CX + 270, 1290, 0.95, eo(p(t, 4.4, 0.4)), lantern=True, G=G)
    show(L, timg('DUG UP', 'anton', 120, CREAM), CX, 320, t, 1.1, s1=2.5, kind='pop')
    show(L, timg('PILED INTO PYRAMIDS', 'anton', 92, GOLD), CX, 320, t, 2.65, kind='pop')
    show(L, chip('REPORTEDLY', CREAM, 38), CX, 450, t, 3.55, kind='pop')
    show(L, timg('BY A HALF-BLIND MONK', 'anton', 86, RED), CX, 1440, t, 4.45, kind='pop')


def s7(L, d, t, G, T):  # 25.8-33.2 "1870" 0.4 / "woodcarver" 1.9 / "arranged" 2.7 / "at least" 4.0 / "40,000" 4.3 / "people" 5.2 / "garlands of skulls" 6.1-7.0
    show(L, timg('1870', 'anton', 150, GOLD), CX, 330, t, 0.35, kind='pop')
    show(L, chip('FRANTIŠEK RINT · WOODCARVER', CREAM, 36), CX, 470, t, 1.85, kind='pop')
    # carving knife + bone being placed
    ka = eo(p(t, 1.9, 0.3)) * clamp((4.0 - t) / 0.3)
    if ka > 0:
        bx = CX + 20 * math.sin(G * 3)
        bone(d, bx - 160, 820, bx + 160, 820, 26, ka)
        d.polygon([(CX + 60, 700), (CX + 220, 640), (CX + 230, 655), (CX + 70, 715)], fill=A(CREAM, ka))
        d.rounded_rectangle((CX + 210, 630, CX + 300, 670), radius=10, fill=A((110, 70, 40), ka))
        show(L, timg('ARRANGED THEM', 'anton', 100, CREAM), CX, 1000, t, 2.65, s1=3.9, kind='pop')
    ca = eo(p(t, 4.0, 0.3))
    if ca > 0 and t < 6.0 + 0.3:
        a2 = ca * clamp((6.3 - t) / 0.3)
        n = int(40000 * eo(p(t, 4.1, 1.0)) / 100) * 100
        place(L, num_img(n, 200, CREAM), CX, 820, a=a2)
        place(L, chip('AT LEAST', GOLD, 40), CX, 650, a=a2)
        place(L, timg('PEOPLE', 'anton', 120, RED), CX, 1000, a=a2 * eo(p(t, 5.15, 0.3)))
    ga = eo(p(t, 6.0, 0.4))
    if ga > 0:
        for row, yb in enumerate((780, 1020)):
            for i in range(11):
                u = i / 10
                gx = CX - 380 + 760 * u
                gy = yb + 120 * math.sin(math.pi * u) + 6 * math.sin(G * 2 + i)
                skull(d, gx, gy, 0.7, ga * eo(p(t, 6.0 + i * 0.04 + row * 0.2, 0.25)))
        show(L, timg('GARLANDS OF SKULLS', 'anton', 92, GOLD), CX, 1440, t, 6.05, kind='pop')


def s8(L, d, t, G, T):  # 33.2-37.5 "that chandelier" 0.4-1.3 / "said to hold" 1.8-2.5 / "every bone" 2.7-3.4 / "in the body" 3.4-4.0
    chandelier(d, CX, 760, 0.9, 1.0, G, top=60)
    show(L, timg('THAT CHANDELIER', 'anton', 100, CREAM), CX, 1290, t, 0.4, kind='pop')
    show(L, chip('SAID TO HOLD', CREAM, 40), CX, 1400, t, 1.75, kind='pop')
    show(L, timg('EVERY BONE IN THE BODY', 'anton', 80, GOLD), CX, 1500, t, 2.65, kind='pop')
    labels = [('SKULL', 180, 360), ('JAW', 860, 360), ('RIBS', 170, 1110), ('SPINE', 860, 1110),
              ('PELVIS', 150, 760), ('FEMUR', 880, 760)]
    for i, (lab, x, y) in enumerate(labels):
        a = eo(p(t, 2.7 + i * 0.16, 0.25))
        x = min(max(x, 170), 870)
        place(L, chip(lab, GOLD if i % 2 == 0 else CREAM, 32), x, y, a=a, s=0.7 + 0.3 * eback(p(t, 2.7 + i * 0.16, 0.35)))


# signature strokes in a 0..1 box per letter (x0, y0, x1, y1)
LETTERS = {
    'R': [(0, 1, 0, 0), (0, 0, 0.75, 0.05), (0.75, 0.05, 0.75, 0.45), (0.75, 0.45, 0, 0.5), (0.2, 0.5, 0.85, 1)],
    'I': [(0.5, 0, 0.5, 1)],
    'N': [(0, 1, 0, 0), (0, 0, 0.85, 1), (0.85, 1, 0.85, 0)],
    'T': [(0, 0, 1, 0), (0.5, 0, 0.5, 1)],
}


def s9(L, d, t, G, T):  # 37.5-41.7 "Then he" 0.3 / "signed" 0.7 / "his name" 1.0-1.6 / "in" 2.5 / "bones" 3.4
    show(L, timg('HE SIGNED HIS NAME', 'anton', 96, CREAM), CX, 340, t, 0.6, kind='pop')
    strokes = []
    x = CX - 330
    for ch, wch in (('R', 150), ('I', 70), ('N', 150), ('T', 150)):
        for (a0, b0, a1, b1) in LETTERS[ch]:
            strokes.append((x + a0 * wch, 620 + b0 * 300, x + a1 * wch, 620 + b1 * 300))
        x += wch + 45
    n = len(strokes)
    for i, (x0, y0, x1, y1) in enumerate(strokes):
        st = 1.0 + i * (1.5 / n)
        a = eo(p(t, st, 0.18))
        if a <= 0: continue
        shrink = 22
        L_ = math.hypot(x1 - x0, y1 - y0) or 1
        ux, uy = (x1 - x0) / L_, (y1 - y0) / L_
        bone(d, x0 + ux * shrink, y0 + uy * shrink, x1 - ux * shrink, y1 - uy * shrink, 22, a)
    show(L, chip('BUILT FROM BONES', GOLD, 40), CX, 1080, t, 2.5, kind='pop')
    show(L, timg('...IN BONES.', 'anton', 140, RED), CX, 1400, t, 3.35, kind='pop')


def s10(L, d, t, G, T):  # 41.7-43.6 "Would you" 0.3 / "walk in" 0.9 / "alone" 1.3
    q = eo(p(t, 0.0, 0.3))
    dx, dy = CX, 1060
    d.rounded_rectangle((dx - 200, dy - 380, dx + 200, dy + 260), radius=190, fill=A((10, 8, 7), q))
    d.rounded_rectangle((dx - 200, dy - 380, dx + 200, dy + 260), radius=190, outline=A(GOLD, q * 0.7), width=6)
    op = eo(p(t, 0.2, 1.2))
    dw = 360 * (1 - 0.55 * op)
    d.polygon([(dx - 180, dy - 330), (dx - 180 + dw, dy - 330 + 30 * op), (dx - 180 + dw, dy + 250 - 20 * op), (dx - 180, dy + 250)],
              fill=A((70, 46, 28), q))
    d.line([(dx - 180 + dw - 30, dy - 40), (dx - 180 + dw - 30, dy + 20)], fill=A(GOLD, q), width=8)
    # eyes in the dark
    ea = eo(p(t, 1.3, 0.3)) * (0.6 + 0.4 * math.sin(G * 6))
    for ex in (-30, 30):
        E(d, dx + 120 + ex, dy - 60, 9, 6, A(FLAME, ea))
    flame(d, dx + 300, dy + 200, 1.2, q, G)
    d.rectangle((dx + 290, dy + 205, dx + 310, dy + 260), fill=A(FWHITE, q))
    show(L, timg('WOULD YOU WALK IN', 'anton', 100, CREAM), CX, 340, t, 0.25, kind='pop')
    show(L, timg('THERE ALONE?', 'anton', 130, RED), CX, 1450, t, 1.25, kind='pop')


def s11(L, d, t, G, T):  # 43.6-48.6 "Follow" 0.3 / "for a strange story" 0.6-1.7 / "from somewhere in the world" 1.9-3.0 / "every day" 3.4
    q = eo(p(t, 0.0, 0.35))
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 370, t, 0.25)
    rise(L, block('for a strange story from somewhere in the world,', 'cardoi', 58, GOLD, maxw=780), CX, 570, t, 0.6, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 780, t, 3.35)
    globe(d, CX, 1200, 230, q, G, spin=0.35)
    pin(d, CX + 15, 1200 - 230 * 0.28, 0.8, q, drop=p(t, 0.4, 0.5))


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
CUTS = [0.0, 7.1, 9.6, 14.0, 16.8, 19.9, 25.8, 33.2, 37.5, 41.7, 43.6, 48.6]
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
