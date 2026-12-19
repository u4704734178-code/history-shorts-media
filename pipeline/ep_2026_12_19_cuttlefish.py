"""Cuttlefish: skin that works like a living TV screen (23:00 slot, 2026-12-19, animal-facts channel).
Devices: a shape-drawn cuttlefish whose mantle is a grid of "pixel" colour dots (chromatophores) driven by pattern
functions; an old wooden TV set with antennas, knobs and scanlines showing the cuttlefish; a cousin card with a small
octopus silhouette; a magnifying lens that zooms into the skin and morphs round colour sacs into square pixels;
a giant single-chromatophore diagram (pigment sac, 12 radial muscles, nerve from a brain with travelling pulses) that
SQUEEZES open and RELAXES shut, then flickers; skin spikes (papillae) growing over a rock-and-seaweed seabed;
a film-strip "NOW PLAYING" frame where dark stripes run down the body while a crab's eyes spin, then the tentacles
strike; a W-pupil eye with colour swatches draining to grey; a colour patchwork the cuttlefish blends into + HOW?;
question card; CTA back on the TV.
Usage: python3 ep_2026_12_19_cuttlefish.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-19-2300')
os.makedirs(R.HERE, exist_ok=True)

SKIN = (232, 212, 186)
SKIN_D = (196, 170, 140)
FIN = (214, 196, 170)
PIG = [(214, 170, 60), (196, 74, 52), (96, 58, 36)]  # yellow, red, brown chromatophores
BROWN = (70, 44, 28)
WOOD = (110, 72, 42)
WOOD_D = (76, 48, 28)
SCREEN = (16, 22, 26)
ROCK = (92, 86, 78)
ROCK_D = (64, 60, 54)
WEED = (88, 132, 70)
CRAB = (206, 96, 56)
CRAB_D = (150, 62, 36)
SAND = (196, 170, 112)
OCTO = (180, 110, 120)
OKG = (120, 200, 110)
PINK = (226, 150, 160)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)
def lerp(a, b, q): return a + (b - a) * q
def lerpc(c1, c2, q): return tuple(int(lerp(c1[i], c2[i], clamp(q))) for i in range(3))
def E(d, cx, cy, rx, ry, col): d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)
def sstep(x): x = clamp(x); return x * x * (3 - 2 * x)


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
def stamp(text, col, size=64, ang=-8):
    b = timg(text, 'anton', size, col, track=4, shadow=False)
    im = Image.new('RGBA', (b.width + 40, b.height + 20), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((6, 6, im.width - 7, im.height - 7), radius=12, outline=col + (255,), width=6)
    im.alpha_composite(b, (20, 10))
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)


# ---------- cuttlefish ----------
RX, RY = 200, 88  # mantle half-axes (local units)


@functools.lru_cache(None)
def dot_grid(step=22):
    pts = []
    for j, v in enumerate(range(-RY, RY + 1, step)):
        off = step / 2 if j % 2 else 0
        u = -RX + off
        while u <= RX:
            if (u / (RX - 10)) ** 2 + (v / (RY - 8)) ** 2 <= 1:
                h = (int(u * 7.31 + v * 3.17) * 2654435761) % 997
                pts.append((u, v, h % 3, h / 997))
            u += step
    return pts


def pat_wave(t, speed=6.0, k=0.035):
    return lambda u, v, h: 0.5 + 0.5 * math.sin(k * u + 0.02 * v - speed * t)


def pat_stripes(t, speed=10.0):
    # dark bands that travel from the rear of the mantle toward the head (u decreasing = toward head)
    return lambda u, v, h: sstep((math.sin(0.045 * u + speed * t) - 0.2) * 2.2)


def pat_calm(level=0.18):
    return lambda u, v, h: level * (0.6 + 0.8 * h)


def pat_mottle(t, amt=1.0):
    def f(u, v, h):
        n = 0.5 + 0.25 * math.sin(u * 0.05 + 1.3) * math.cos(v * 0.07) + 0.25 * math.sin(u * 0.11 + v * 0.09 + 2)
        return clamp(lerp(0.18, n * (0.4 + 0.9 * h), amt))
    return f


def pat_flash(t, rate=5.0):
    return lambda u, v, h: 0.5 + 0.5 * math.sin(rate * t + h * 12 + u * 0.01)


def cuttle(d, x, y, s, a=1.0, G=0.0, pat=None, flip=False, spikes=0.0, colfn=None, mono=None, strike=None, eye_spin=0.0):
    """mantle centre (x,y); head toward -x (or +x when flip). pat(u,v,h)->0..1 expansion of each colour sac.
    colfn(sx,sy,base_col)->col overrides a sac colour (for matching a background). strike=(tx,ty,q) tentacles."""
    if a <= 0: return None
    fx = -1 if flip else 1
    def P(lx, ly): return (x + fx * lx * s, y + ly * s)
    # fin fringe (wavy)
    pts = []
    for k in range(73):
        th = 2 * math.pi * k / 72
        r = 1 + (0.07 + 0.025 * math.sin(14 * th - 7 * G))
        pts.append(P(RX * r * math.cos(th) + 6, (RY + 4) * r * math.sin(th)))
    d.polygon(pts, fill=A(FIN, a))
    d.line(pts + [pts[0]], fill=A(SKIN_D, a), width=max(1, int(2 * s)))
    # papillae on the top edge
    if spikes > 0.01:
        for k in range(9):
            u = lerp(-160, 170, k / 8)
            vv = -RY * math.sqrt(max(0, 1 - (u / RX) ** 2)) - 4
            hgt = (22 + 18 * ((k * 37) % 5) / 4) * spikes
            d.polygon([P(u - 12, vv + 8), P(u + (k % 3 - 1) * 4, vv - hgt), P(u + 12, vv + 8)], fill=A(SKIN_D, a))
    # mantle
    d.ellipse((min(P(-RX, -RY)[0], P(RX, RY)[0]), y - RY * s, max(P(-RX, -RY)[0], P(RX, RY)[0]), y + RY * s), fill=A(SKIN, a))
    # colour sacs ("pixels")
    pat = pat or pat_calm()
    for u, v, kind, h in dot_grid():
        f = clamp(pat(u, v, h))
        r = s * (2.2 + 9.0 * f)
        col = PIG[kind] if mono is None else mono
        sx, sy = P(u, v)
        if colfn is not None:
            col = colfn(sx, sy, col)
        E(d, sx, sy, r, r, A(col, a * (0.55 + 0.45 * f)))
    # head
    hx, hy = P(-RX - 22, 4)
    E(d, hx, hy, 54 * s, 60 * s, A(SKIN, a))
    for u, v in ((-RX - 34, -26), (-RX - 10, 30), (-RX - 40, 18), (-RX - 6, -34)):
        ff = clamp(pat(u, v, 0.5))
        sx, sy = P(u, v)
        col = PIG[2] if mono is None else mono
        if colfn is not None: col = colfn(sx, sy, col)
        E(d, sx, sy, s * (2 + 7 * ff), s * (2 + 7 * ff), A(col, a * 0.8))
    # arms
    base = P(-RX - 62, 6)
    for k in range(8):
        sp = (k - 3.5) / 3.5
        wav = 10 * math.sin(G * 2.4 + k * 0.8)
        tip = P(-RX - 62 - 120 + abs(sp) * 22, 6 + sp * 54 + wav)
        mid = P(-RX - 62 - 60, 6 + sp * 34 + wav * 0.4)
        d.line([base, mid], fill=A(SKIN_D, a), width=max(2, int(14 * s)))
        d.line([mid, tip], fill=A(SKIN_D, a), width=max(2, int(8 * s)))
    # tentacle strike
    if strike is not None:
        tx, ty, q = strike
        if q > 0:
            for k in (-1, 1):
                ex_, ey_ = lerp(base[0], tx, q), lerp(base[1], ty + k * 10, q)
                d.line([base, (ex_, ey_)], fill=A(PINK, a), width=max(2, int(7 * s)))
                E(d, ex_, ey_, 11 * s, 9 * s, A(PINK, a))
    # eye with W-shaped pupil
    ex, ey = P(-RX - 16, -16)
    E(d, ex, ey, 22 * s, 18 * s, A((240, 226, 170), a))
    if eye_spin > 0:
        an = eye_spin
        d.line([(ex - 12 * s * math.cos(an), ey - 12 * s * math.sin(an)), (ex + 12 * s * math.cos(an), ey + 12 * s * math.sin(an))], fill=A(INK, a), width=max(2, int(5 * s)))
    else:
        w = [(-14, -4), (-7, 6), (0, -2), (7, 6), (14, -4)]
        d.line([(ex + fx * wx * s, ey + wy * s) for wx, wy in w], fill=A(INK, a), width=max(2, int(5 * s)))
    return base


def span_center(s):
    """screen offset from mantle centre to the visual centre of the whole animal (arms ~ -380, fin ~ +214)"""
    return (-380 + 214) / 2 * s


# ---------- props ----------
def tv(d, cx, cy, w, h, a, on=1.0):
    """wooden TV set centred (cx,cy); returns the screen box"""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    panel = 120
    if a <= 0: return (x0 + 40, y0 + 40, x1 - panel - 30, y1 - 40)
    # antennas
    d.line([(cx - 10, y0), (cx - 150, y0 - 130)], fill=A(DIM, a), width=6)
    d.line([(cx + 10, y0), (cx + 120, y0 - 150)], fill=A(DIM, a), width=6)
    E(d, cx - 150, y0 - 130, 10, 10, A(GOLD, a)); E(d, cx + 120, y0 - 150, 10, 10, A(GOLD, a))
    E(d, cx, y0 + 4, 40, 20, A(WOOD_D, a))
    d.rounded_rectangle((x0, y0, x1, y1), radius=40, fill=A(WOOD, a), outline=A(WOOD_D, a), width=8)
    # legs
    d.line([(x0 + 90, y1), (x0 + 60, y1 + 60)], fill=A(WOOD_D, a), width=14)
    d.line([(x1 - 90, y1), (x1 - 60, y1 + 60)], fill=A(WOOD_D, a), width=14)
    panel = 120
    sx0, sy0, sx1, sy1 = x0 + 40, y0 + 40, x1 - panel - 30, y1 - 40
    d.rounded_rectangle((sx0 - 8, sy0 - 8, sx1 + 8, sy1 + 8), radius=34, fill=A(WOOD_D, a))
    d.rounded_rectangle((sx0, sy0, sx1, sy1), radius=30, fill=A(lerpc((40, 40, 40), SCREEN, on), a))
    # knobs + speaker
    kx = x1 - panel / 2 - 20
    for k in range(2):
        ky = y0 + 110 + k * 120
        E(d, kx, ky, 34, 34, A(GOLD, a)); E(d, kx, ky, 24, 24, A(WOOD_D, a))
        an = 0.7 + k * 1.9
        d.line([(kx, ky), (kx + 22 * math.cos(an), ky + 22 * math.sin(an))], fill=A(GOLD, a), width=5)
    for k in range(5):
        yy = y1 - 170 + k * 26
        d.line([(kx - 34, yy), (kx + 34, yy)], fill=A(WOOD_D, a), width=6)
    return (sx0, sy0, sx1, sy1)


def scanlines(d, box, a, G):
    if box is None or a <= 0: return
    sx0, sy0, sx1, sy1 = box
    y = sy0 + 10 + (G * 40) % 8
    while y < sy1 - 10:
        d.line([(sx0 + 14, y), (sx1 - 14, y)], fill=A((0, 0, 0), 0.22 * a), width=2)
        y += 8
    # glare
    d.line([(sx0 + 40, sy0 + 60), (sx0 + 110, sy0 + 26)], fill=A(CREAM, 0.25 * a), width=8)


def octopus(d, x, y, s, a, G):
    if a <= 0: return
    E(d, x, y - 40 * s, 52 * s, 60 * s, A(OCTO, a))
    for k in range(8):
        sp = (k - 3.5) / 3.5
        pts = []
        for j in range(8):
            u = j / 7
            pts.append((x + sp * (24 + 70 * u) * s + 8 * s * math.sin(G * 3 + k + u * 5), y + (10 + 90 * u) * s))
        d.line(pts, fill=A(OCTO, a), width=max(2, int((12 - 6 * 0.5) * s)), joint='curve')
    for k in (-1, 1):
        E(d, x + k * 20 * s, y - 34 * s, 9 * s, 9 * s, A(CREAM, a)); E(d, x + k * 20 * s, y - 32 * s, 4 * s, 4 * s, A(INK, a))


def brain(d, x, y, s, a, glow=0.0):
    if a <= 0: return
    col = lerpc(PINK, (255, 220, 200), glow)
    E(d, x, y, 80 * s, 58 * s, A(col, a))
    d.line([(x, y - 54 * s), (x, y + 50 * s)], fill=A(shade(col, 0.7), a), width=max(2, int(4 * s)))
    for k in range(3):
        yy = y - 30 * s + k * 28 * s
        d.arc((x - 66 * s, yy - 14 * s, x - 10 * s, yy + 14 * s), 200, 340, fill=A(shade(col, 0.7), a), width=max(2, int(4 * s)))
        d.arc((x + 10 * s, yy - 14 * s, x + 66 * s, yy + 14 * s), 200, 340, fill=A(shade(col, 0.7), a), width=max(2, int(4 * s)))


def shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c)


def crab(d, x, y, s, a, G, spin=0.0, grabbed=0.0):
    if a <= 0: return
    for k in range(3):
        for side in (-1, 1):
            bx = x + side * (40 + k * 18) * s
            d.line([(bx, y + 10 * s), (bx + side * 40 * s, y + 40 * s), (bx + side * 50 * s, y + 70 * s)], fill=A(CRAB_D, a), width=max(2, int(7 * s)))
    for side in (-1, 1):
        cxp = x + side * 80 * s; cyp = y - 40 * s
        d.line([(x + side * 50 * s, y - 10 * s), (cxp, cyp)], fill=A(CRAB_D, a), width=max(2, int(9 * s)))
        E(d, cxp, cyp, 24 * s, 18 * s, A(CRAB, a))
        d.polygon([(cxp, cyp - 6 * s), (cxp + side * 30 * s, cyp - 24 * s), (cxp + side * 12 * s, cyp)], fill=A(SCREEN, a))
    E(d, x, y, 70 * s, 44 * s, A(CRAB, a))
    for side in (-1, 1):
        sx = x + side * 22 * s
        d.line([(sx, y - 36 * s), (sx, y - 70 * s)], fill=A(CRAB_D, a), width=max(2, int(5 * s)))
        E(d, sx, y - 76 * s, 11 * s, 11 * s, A(CREAM, a))
        an = spin * (1 if side > 0 else -1.3)
        E(d, sx + 5 * s * math.cos(an), y - 76 * s + 5 * s * math.sin(an), 5 * s, 5 * s, A(INK, a))


def rock(d, x, y, rx, ry, a):
    E(d, x, y, rx, ry, A(ROCK, a)); E(d, x - rx * 0.25, y - ry * 0.35, rx * 0.45, ry * 0.3, A(shade(ROCK, 1.2), a))


def weed(d, x, y, hgt, a, G, ph=0.0):
    if a <= 0: return
    pts = [(x + 18 * math.sin(G * 1.8 + ph + j * 0.6) * (j / 10), y - hgt * j / 10) for j in range(11)]
    d.line(pts, fill=A(WEED, a), width=10, joint='curve')
    for j in range(2, 10, 2):
        px, py = pts[j]
        side = 1 if j % 4 else -1
        E(d, px + side * 18, py, 20, 9, A(WEED, a))


def film(d, x0, y0, x1, y1, a):
    d.rectangle((x0, y0, x1, y1), fill=A((14, 12, 10), a))
    for yy, hh in ((y0 + 10, 26), (y1 - 36, 26)):
        x = x0 + 20
        while x < x1 - 30:
            d.rounded_rectangle((x, yy, x + 30, yy + hh), radius=6, fill=A((70, 62, 52), a))
            x += 56
    d.rectangle((x0 + 10, y0 + 50, x1 - 10, y1 - 50), fill=A((30, 46, 54), a))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.55 "This animal can" 0.1-0.9 / "turn its skin" 1.0-1.7 / "into a" 1.8 / "living TV screen" 2.2-3.4
    show(L, timg('This animal can', 'cardoi', 70, GOLD), CX, 300, t, 0.08, dur=0.4)
    show(L, timg('TURN ITS SKIN INTO A', 'anton', 100, CREAM), CX, 430, t, 0.95, kind='pop')
    show(L, timg('LIVING TV SCREEN', 'anton', 132, GOLD), CX, 575, t, 2.15, kind='pop')
    q = 1.0
    box = tv(d, CX, 1090, 800, 560, q, on=eo(p(t, 0.05, 0.3)))
    sx0, sy0, sx1, sy1 = box
    s = 0.78
    mx = (sx0 + sx1) / 2 - span_center(s)
    speed = 6 + 8 * p(t, 2.1, 0.6)
    cuttle(d, mx, (sy0 + sy1) / 2, s, q, G, pat=pat_wave(t, speed))
    scanlines(d, box, q, G)


def s2(L, d, t, G, T):  # 3.55-6.88 "Meet the" 0.15 / "cuttlefish" 0.55-1.4 / "a cousin of the octopus" 1.65-3.1
    show(L, timg('Meet the', 'cardoi', 66, GOLD), CX, 310, t, 0.05)
    show(L, timg('CUTTLEFISH', 'anton', 180, CREAM), CX, 455, t, 0.5, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    s = 1.15
    bob = 10 * math.sin(G * 1.6)
    cuttle(d, CX + 60 - span_center(s) * 0 + 60, 870 + bob, s, q, G, pat=pat_flash(t, 2.5))
    oq = eo(p(t, 1.6, 0.4))
    show(L, chip('A COUSIN OF THE OCTOPUS', GOLD, 40), CX, 1130, t, 1.65, kind='pop')
    if oq > 0:
        # family bracket
        d.line([(CX - 250, 1215), (CX - 250, 1250), (CX + 250, 1250), (CX + 250, 1215)], fill=A(GOLD, oq), width=4)
        octopus(d, CX + 250, 1340, 0.7, oq, G)
        d.line([(CX - 250, 1250), (CX - 250, 1290)], fill=A(GOLD, oq), width=4)
        cuttle(d, CX - 220, 1345, 0.28, oq, G, pat=pat_calm(0.3))
    show(L, timg('(not a fish at all)', 'cardoi', 46, CREAM), CX, 1470, t, 2.3)


def s3(L, d, t, G, T):  # 6.88-11.8 "Its skin is packed with" 0.13-1.4 / "up to millions" 1.53-2.2 / "of tiny color sacs" 2.23-3.5 / "like pixels" 4.04-4.7
    show(L, timg('ITS SKIN IS PACKED WITH', 'anton', 86, CREAM), CX, 300, t, 0.1, kind='pop')
    show(L, timg('UP TO MILLIONS', 'anton', 130, GOLD), CX, 420, t, 1.5, kind='pop')
    show(L, timg('of tiny color sacs…', 'cardoi', 62, CREAM), CX, 530, t, 2.25, 3.95)
    show(L, timg('…LIKE PIXELS!', 'anton', 120, RED), CX, 535, t, 4.0, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    s = 0.95
    mx, my = CX + 110, 1250
    pat = pat_wave(t, 3.0, 0.03)
    cuttle(d, mx, my, s, q, G, pat=pat)
    # magnifier over the mantle
    lq = eo(p(t, 1.4, 0.5))
    if lq > 0:
        LX, LY, LR = CX, 840, 230
        fx_, fy_ = mx + 40 * s, my - 10 * s  # focus point on the mantle
        d.line([(fx_ - 60, fy_ - 60), (LX + LR * 0.5, LY + LR * 0.88)], fill=A(GOLD, 0.35 * lq), width=3)
        d.line([(fx_ + 60, fy_ - 60), (LX + LR * 0.88, LY + LR * 0.5)], fill=A(GOLD, 0.35 * lq), width=3)
        d.ellipse((fx_ - 70, fy_ - 70, fx_ + 70, fy_ + 70), outline=A(GOLD, lq), width=4)
        E(d, LX, LY, LR * lq, LR * lq, A(SKIN, lq))
        sq = eio(p(t, 4.05, 0.5))  # circle -> square pixels
        step = 46
        zoom = 0.42
        for j in range(-6, 7):
            for i in range(-6, 7):
                px, py = LX + i * step + (step / 2 if (j % 2 and sq < 0.5) else 0) * (1 - sq), LY + j * step
                if math.hypot(px - LX, py - LY) > LR * lq - 22: continue
                u, v = 40 + i * step * zoom, -10 + j * step * zoom
                h = ((i * 31 + j * 17) % 7) / 7
                f = clamp(pat(u, v, h))
                kind = (i * 5 + j * 3) % 3
                col = PIG[kind]
                r = 6 + 14 * f
                rr = lerp(r, step / 2 - 3, sq)
                cr = lerp(rr, 3, sq)
                if sq < 0.02:
                    E(d, px, py, r, r, A(col, lq))
                else:
                    d.rounded_rectangle((px - rr, py - rr, px + rr, py + rr), radius=int(cr), fill=A(col, lq))
        d.ellipse((LX - LR * lq, LY - LR * lq, LX + LR * lq, LY + LR * lq), outline=A(GOLD, lq), width=10)
        d.line([(LX + LR * 0.72 * lq, LY + LR * 0.72 * lq), (LX + LR * 1.05 * lq, LY + LR * 1.05 * lq)], fill=A(WOOD, lq), width=26)
    show(L, chip('COLOR SAC', GOLD, 34), CX - 290, 640, t, 2.4, 3.9, kind='pop')


def s4(L, d, t, G, T):  # 11.8-21.45 "Each one is ringed by" 0.16-1.3 / "tiny muscles" 1.26-2.2 / "wired to the brain" 2.36-3.3 / "Squeeze" 3.65 / "and the color spreads" 4.65-5.6 / "Relax" 6.07 / "and it shrinks" 7.07-7.9 / "in a fraction of a second" 8.17-9.3
    show(L, timg('EACH ONE IS RINGED BY', 'anton', 84, CREAM), CX, 300, t, 0.12, kind='pop')
    show(L, timg('TINY MUSCLES', 'anton', 130, RED), CX, 415, t, 1.3, kind='pop')
    q = eo(p(t, 0.0, 0.4))
    DX, DY, RO = CX - 30, 1000, 270
    # sac radius: small -> squeeze (open) -> relax (shut) -> fast flicker
    op = eio(p(t, 3.7, 0.5)) * (1 - eio(p(t, 6.1, 0.6)))
    if t > 8.2:
        op = 0.5 + 0.5 * math.sin((t - 8.2) * 14)
    rs = lerp(48, 190, op)
    # outer ring
    d.ellipse((DX - RO, DY - RO, DX + RO, DY + RO), outline=A(DIM, q), width=3)
    # sac
    E(d, DX, DY, rs + 6, rs + 6, A(shade(PIG[1], 0.7), q))
    E(d, DX, DY, rs, rs, A(PIG[1], q))
    rnd = random.Random(4)
    for k in range(int(10 + 50 * op)):
        an = rnd.uniform(0, 6.28); rr = rs * math.sqrt(rnd.random()) * 0.9
        E(d, DX + rr * math.cos(an), DY + rr * math.sin(an), 4, 4, A(shade(PIG[1], 0.6), q))
    # radial muscles (contracting = thicker, brighter)
    mq = eo(p(t, 0.2, 0.5)) * q
    if mq > 0:
        for k in range(12):
            an = k * math.pi / 6
            a0 = (DX + (rs + 8) * math.cos(an), DY + (rs + 8) * math.sin(an))
            a1 = (DX + (RO - 4) * math.cos(an), DY + (RO - 4) * math.sin(an))
            wd = int(lerp(14, 26, op))
            d.line([a0, a1], fill=A(lerpc((150, 70, 60), RED, op), mq), width=wd)
    # brain + nerve with pulses
    BX, BY = CX + 300, 590
    bq = eo(p(t, 2.3, 0.4))
    firing = (3.6 < t < 6.0) or t > 8.2
    brain(d, BX, BY, 0.75, bq, glow=0.7 if firing else 0.0)
    if bq > 0:
        n0 = (BX - 30, BY + 40); n1 = (DX + RO * 0.7, DY - RO * 0.7)
        d.line([n0, ((n0[0] + n1[0]) / 2 + 60, (n0[1] + n1[1]) / 2), n1], fill=A(GOLD, bq), width=5, joint='curve')
        if firing:
            for k in range(3):
                u = ((t * 2.2) + k / 3) % 1
                mxp = (n0[0] + n1[0]) / 2 + 60
                if u < 0.5:
                    px, py = lerp(n0[0], mxp, u * 2), lerp(n0[1], (n0[1] + n1[1]) / 2, u * 2)
                else:
                    px, py = lerp(mxp, n1[0], u * 2 - 1), lerp((n0[1] + n1[1]) / 2, n1[1], u * 2 - 1)
                E(d, px, py, 10, 10, A((255, 240, 160), bq))
        show(L, timg('BRAIN', 'cardob', 36, PINK), BX + 10, BY - 70, t, 2.35, dur=0.3)
    show(L, chip('MUSCLE', RED, 32, fg=CREAM), CX - 300, 700, t, 1.5, 8.0, kind='pop')
    show(L, chip('COLOR SAC', GOLD, 32), CX - 300, 1330, t, 0.4, 3.3, kind='pop')
    # bottom words
    show(L, timg('SQUEEZE', 'anton', 120, RED), CX, 1370, t, 3.6, 5.9, kind='pop')
    show(L, timg('→ the color spreads', 'cardoi', 54, CREAM), CX, 1470, t, 4.7, 5.9)
    show(L, timg('RELAX', 'anton', 120, GOLD), CX, 1370, t, 6.05, 8.0, kind='pop')
    show(L, timg('→ it shrinks', 'cardoi', 54, CREAM), CX, 1470, t, 7.1, 8.0)
    show(L, block('IN A FRACTION OF A SECOND', 'anton', 92, CREAM, 820), CX, 1420, t, 8.2, kind='pop')


def s5(L, d, t, G, T):  # 21.45-25.25 "It can even raise" 0.1-0.9 / "bumps and spikes" 0.9-1.9 / "to copy rocks and seaweed" 2.21-3.5
    show(L, timg('IT CAN EVEN RAISE', 'anton', 92, CREAM), CX, 300, t, 0.08, kind='pop')
    show(L, timg('BUMPS & SPIKES', 'anton', 130, GOLD), CX, 420, t, 0.88, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    # seabed
    d.rectangle((60, 1250, W - 60, 1330), fill=A(shade(SAND, 0.55), q))
    rock(d, 250, 1230, 120, 70, q); rock(d, 820, 1240, 140, 80, q); rock(d, 560, 1270, 90, 45, q)
    wq = eo(p(t, 3.0, 0.4))
    for k, (wx, hh) in enumerate(((150, 330), (390, 260), (700, 300), (930, 360))):
        weed(d, wx, 1260, hh * wq, wq, G, ph=k)
    sp = eo(p(t, 1.0, 0.8))
    s = 1.15
    cuttle(d, CX + 150, 880, s, q, G, pat=pat_mottle(t, eo(p(t, 1.0, 1.0))), spikes=sp)
    show(L, timg('to copy rocks and seaweed', 'cardoi', 58, CREAM), CX, 1440, t, 2.25)


def s6(L, d, t, G, T):  # 25.25-34.72 "And one species" 0.15-1.0 / "plays a movie" 1.15-2.0 / "while it hunts" 2.25-3.0 / "Dark stripes" 3.34-4.2 / "ripple down its body" 4.34-5.6 / "which seems to confuse" 5.89-6.9 / "a crab's eyes" 6.99-7.8 / "until it's too late" 8.2-9.3
    show(L, chip('BROADCLUB CUTTLEFISH', GOLD, 38), CX, 295, t, 0.3, kind='pop')
    show(L, timg('PLAYS A MOVIE', 'anton', 130, CREAM), CX, 420, t, 1.12, kind='pop')
    show(L, timg('while it hunts', 'cardoi', 58, GOLD), CX, 530, t, 2.25)
    q = eo(p(t, 0.0, 0.4))
    FX0, FY0, FX1, FY1 = 90, 620, 990, 1250
    film(d, FX0, FY0, FX1, FY1, q)
    # NOW PLAYING tag
    pq = eo(p(t, 1.15, 0.3))
    if pq > 0:
        d.polygon([(FX0 + 30, FY0 + 66), (FX0 + 30, FY0 + 96), (FX0 + 56, FY0 + 81)], fill=A(RED, pq))
        place(L, timg('NOW PLAYING', 'cardob', 30, CREAM), FX0 + 155, FY0 + 81, a=pq)
    st = eo(p(t, 3.3, 0.5))
    def pat(u, v, h, _t=t):
        base = 0.15
        return lerp(base, pat_stripes(_t, 9.0)(u, v, h), st)
    strike_q = eo(p(t, 8.25, 0.18))
    CRX, CRY = 790, 1080
    grab = strike_q
    cuttle(d, 420, 950, 0.95, q, G, pat=pat, flip=True, mono=BROWN, strike=(CRX - 40, CRY - 20, strike_q) if t > 8.25 else None)
    # crab (pulled toward the cuttlefish after the strike)
    pull = eio(p(t, 8.6, 0.5))
    spin = (t - 6.4) * 9 if t > 6.4 and t < 8.4 else 0.0
    crab(d, lerp(CRX, CRX - 140, pull), lerp(CRY, CRY - 60, pull), 0.9, q, G, spin=spin)
    if 6.5 < t < 8.4:
        for k, (ox, oy) in enumerate(((-60, -170), (10, -200), (70, -165))):
            if t > 6.5 + k * 0.2:
                place(L, timg('?', 'anton', 70, GOLD), CRX + ox, CRY + oy + 6 * math.sin(G * 6 + k), a=eo(p(t, 6.5 + k * 0.2, 0.2)))
    show(L, block('Dark stripes ripple down its body…', 'cardoi', 56, CREAM, 820), CX, 1360, t, 3.35, 5.75)
    show(L, block('…and seem to confuse the crab', 'cardoi', 56, CREAM, 820), CX, 1360, t, 5.9, 8.1)
    show(L, stamp('TOO LATE!', RED, 96, -6), CX, 1390, t, 8.85, kind='pop')


PATCH = [(196, 170, 112), (150, 84, 60), (96, 130, 74), (176, 140, 96), (120, 100, 80), (210, 196, 150)]


def patch_col(x, y):
    i = int((x - 60) // 110); j = int((y - 600) // 110)
    return PATCH[(i * 7 + j * 3 + (i * j) % 4) % len(PATCH)]


def s7(L, d, t, G, T):  # 34.72-42.12 "The twist?" 0.14-0.7 / "Scientists think" 0.98-1.8 / "cuttlefish are colorblind" 1.78-3.3 / "Yet they still match" 3.55-4.5 / "their surroundings" 4.55-5.5 / "How?" 5.71 / "No one is sure" 6.33-7.2
    SW = 3.5
    aA = 1 - p(t, SW, 0.3)
    if aA > 0:
        show(L, timg('THE TWIST?', 'anton', 130, RED), CX, 300, t, 0.1, SW - 0.3, kind='pop')
        show(L, timg('Scientists think they are', 'cardoi', 60, CREAM), CX, 420, t, 0.95, SW - 0.3)
        show(L, timg('COLORBLIND', 'anton', 150, GOLD), CX, 550, t, 2.5, SW - 0.3, kind='pop')
        eq = eo(p(t, 0.1, 0.4)) * aA
        if eq > 0:
            EX, EY = CX, 930
            E(d, EX, EY, 300, 190, A(SKIN, eq))
            E(d, EX, EY, 240, 160, A((236, 214, 150), eq))
            w = [(-150, -40), (-75, 60), (0, -10), (75, 60), (150, -40)]
            d.line([(EX + x, EY + y) for x, y in w], fill=A(INK, eq), width=46, joint='curve')
            # swatches draining to grey
            g = eio(p(t, 2.6, 0.7))
            cols = [(214, 64, 46), (230, 160, 40), (226, 210, 70), (110, 190, 90), (70, 140, 210), (150, 90, 190)]
            for k, c in enumerate(cols):
                gray = int(sum(c) / 3)
                cc = lerpc(c, (gray, gray, gray), g)
                x = CX - 375 + k * 150
                d.rounded_rectangle((x - 55, 1230, x + 55, 1340), radius=16, fill=A(cc, eq))
            show(L, timg('what it may see', 'cardoi', 46, DIM), CX, 1410, t, 2.7, SW - 0.3)
    if t > SW:
        bq = eo(p(t, SW, 0.4))
        show(L, timg('YET THEY STILL MATCH', 'anton', 96, CREAM), CX, 300, t, SW + 0.05, kind='pop')
        show(L, timg('THEIR SURROUNDINGS', 'anton', 96, GOLD), CX, 410, t, 4.5, kind='pop')
        X0, Y0, X1, Y1 = 60, 600, W - 60, 1260
        i = 0
        y = Y0
        while y < Y1:
            x = X0
            while x < X1:
                d.rectangle((x, y, min(X1, x + 110), min(Y1, y + 110)), fill=A(patch_col(x + 1, y + 1), bq))
                x += 110
            y += 110
        d.rectangle((X0, Y0, X1, Y1), outline=A(GOLD, bq), width=3)
        m = eio(p(t, 4.2, 1.6))
        def colfn(sx, sy, c, _m=m): return lerpc(c, patch_col(sx, sy), _m)
        s = 1.05
        cuttle(d, CX + 150, 930, s, bq, G, pat=lambda u, v, h: lerp(0.5, 1.0, m), colfn=colfn)
        show(L, timg('HOW?', 'anton', 150, RED), CX, 1360, t, 5.68, kind='pop')
        show(L, timg('No one is sure.', 'cardoi', 60, CREAM), CX, 1470, t, 6.3)


def s8(L, d, t, G, T):  # 42.12-43.92 "Would you want" 0.16-0.8 / "skin" 0.86 / "like this?" 1.06-1.6
    pop(L, timg('WOULD YOU WANT', 'anton', 120, CREAM), CX, 420, t, 0.1)
    pop(L, timg('SKIN', 'anton', 180, GOLD), CX, 600, t, 0.8)
    pop(L, timg('LIKE THIS?', 'anton', 140, RED), CX, 775, t, 1.02)
    q = eo(p(t, 0.0, 0.3))
    cuttle(d, CX + 140, 1160, 1.15, q, G, pat=pat_flash(t, 9.0))


def s9(L, d, t, G, T):  # 43.92-47.21 "Follow" 0.13-0.5 / "for a fact that sounds made up" 0.5-2.1 / "every day" 2.34-3.0
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 370, t, 0.08)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 545, t, 0.5, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 705, t, 2.3)
    q = eo(p(t, 0.0, 0.35))
    box = tv(d, CX, 1180, 700, 480, q)
    sx0, sy0, sx1, sy1 = box
    s = 0.66
    mx = (sx0 + sx1) / 2 - span_center(s)
    pat = pat_stripes(t, 9.0) if t > 2.3 else pat_wave(t, 7.0)
    cuttle(d, mx, (sy0 + sy1) / 2, s, q, G, pat=pat)
    scanlines(d, box, q, G)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9]
CUTS = [0.0, 3.55, 6.88, 11.8, 21.45, 25.25, 34.72, 42.12, 43.92, 47.21]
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
