"""Project Pigeon: B. F. Skinner's pigeon-guided missile, USA 1943-1953 (18:00 slot, 2026-12-06, animal theme day).
Devices: shape-drawn pigeon (pecking head) and missile with a porthole pilot, V-formation flock morphing into a missile
outline, typewritten contract sheet, blueprint grid with nose-cone cutaway and three numbered cockpits, lens + light
cone + screen optics diagram with a ship silhouette, pecking bird driving a crosshair and a deflecting rudder, three-bird
vote with direction arrows and a 2-1 tally, dot-matrix of pecks (each dot = 10) + 45-minute progress bar, target scope
with a wandering blip that settles in the bullseye, laughing officials then a folder dropped into an archive box,
porthole where the pigeon is swapped for a vacuum tube.
Usage: python3 ep_2026_12_06_pigeon_missile.py stills g1 g2 ... | scene i
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, comp,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-06-1800')
os.makedirs(R.HERE, exist_ok=True)

PIG = (150, 156, 166)
PIG2 = (124, 130, 142)
PIGD = (70, 72, 82)
NECK = (92, 136, 118)
BEAK = (206, 176, 150)
EYE = (232, 126, 44)
LEG = (204, 96, 84)
METAL = (92, 86, 76)
METAL2 = (124, 116, 102)
PAPER = (230, 218, 188)
DARK = (30, 22, 16)
GLASS = (78, 92, 96)
CARD = (150, 112, 70)
SUIT = (74, 64, 54)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)


def xf(pts, cx, cy, s=1.0, ang=0.0, fx=1):
    c, sn = math.cos(ang), math.sin(ang)
    return [(cx + s * (fx * x * c - y * sn), cy + s * (fx * x * sn + y * c)) for x, y in pts]


def ell(cx, cy, rx, ry, n=30):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ---------- props ----------
def pigeon(d, x, y, s=1.0, a=1.0, peck=0.0, fx=1, ang=0.0, legs=True, col=PIG):
    T = lambda pts: xf(pts, x, y, s, ang, fx)
    if legs:
        for lx in (15, 52):
            d.line(T([(lx, 50), (lx + 6, 120)]), fill=A(LEG, a), width=max(2, int(9 * s)))
            d.line(T([(lx + 6, 120), (lx + 30, 124)]), fill=A(LEG, a), width=max(2, int(7 * s)))
    d.polygon(T([(-100, -12), (-205, -32), (-218, 14), (-100, 36)]), fill=A(PIGD, a))
    d.polygon(T(ell(0, 0, 125, 72)), fill=A(col, a))
    d.polygon(T(ell(-25, -8, 92, 48)), fill=A(PIG2, a))
    for off in (0, 24):
        d.polygon(T([(-70, -12 + off), (5, -28 + off), (10, -17 + off), (-66, 0 + off)]), fill=A(PIGD, a))
    hx, hy = 100 + 38 * peck, -112 + 50 * peck
    d.polygon(T([(52, -20), (hx - 18, hy + 10), (hx + 20, hy + 20), (112, -10)]), fill=A(NECK, a))
    d.polygon(T(ell(76, -40, 44, 50)), fill=A(NECK, a))
    d.polygon(T(ell(hx, hy, 40, 37)), fill=A(col, a))
    d.polygon(T([(hx + 33, hy - 7), (hx + 74, hy + 5), (hx + 33, hy + 13)]), fill=A(BEAK, a))
    d.polygon(T(ell(hx + 36, hy - 5, 9, 6)), fill=A(CREAM, a))
    d.polygon(T(ell(hx + 10, hy - 9, 10, 10)), fill=A(EYE, a))
    d.polygon(T(ell(hx + 11, hy - 9, 4.5, 4.5)), fill=A(DARK, a))


def missile(d, cx, cy, s=1.0, ang=0.0, a=1.0, fin=0.0, pilot=True, outline_only=False, G=0.0):
    T = lambda pts: xf(pts, cx, cy, s, ang)
    body = [(-330, -60), (200, -60), (200, 60), (-330, 60)]
    nose = [(200 + 160 * k / 16, -60 * math.sqrt(max(0, 1 - (k / 16) ** 2))) for k in range(17)]
    nose += [(200 + 160 * k / 16, 60 * math.sqrt(max(0, 1 - (k / 16) ** 2))) for k in range(16, -1, -1)]
    fins = [[(-300, -60), (-230, -60), (-330, -160), (-372, -160)], [(-300, 60), (-230, 60), (-330, 160), (-372, 160)]]
    if outline_only:
        w = max(2, int(5 * s))
        whole = [(-330, -60), (200, -60)] + nose[:17] + nose[17:] + [(200, 60), (-330, 60)]
        d.line(T(whole + [whole[0]]), fill=A(GOLD, a), width=w)
        for f in fins:
            d.line(T(f + [f[0]]), fill=A(GOLD, a), width=w)
        return
    rud = [(x - 326, y) for x, y in xf([(-74, -14), (0, -14), (0, 14), (-74, 14)], 0, 0, 1.0, fin * 0.55)]
    for f in fins:
        d.polygon(T(f), fill=A(METAL2, a), outline=A(GOLD, a * 0.8))
    d.polygon(T(rud), fill=A(RED, a))
    d.polygon(T(body), fill=A(METAL, a), outline=A(GOLD, a * 0.8))
    d.polygon(T(nose), fill=A(METAL2, a), outline=A(GOLD, a * 0.8))
    d.polygon(T([(140, -60), (166, -60), (166, 60), (140, 60)]), fill=A(RED, a))
    for rx in (-200, -60, 70):
        d.line(T([(rx, -60), (rx, 60)]), fill=A(DARK, a * 0.6), width=max(1, int(3 * s)))
    # porthole with the pilot
    d.polygon(T(ell(258, -4, 34, 34)), fill=A(DARK, a), outline=A(CREAM, a))
    if pilot:
        bob = 3 * math.sin(G * 7)
        d.polygon(T(ell(252, 4 + bob, 17, 16)), fill=A(PIG, a))
        d.polygon(T([(266, 1 + bob), (284, 6 + bob), (266, 10 + bob)]), fill=A(BEAK, a))
        d.polygon(T(ell(256, 0 + bob, 4, 4)), fill=A(EYE, a))


def exhaust(d, cx, cy, s, ang, G, a=1.0):
    for k in range(6):
        ph = (G * 2.2 + k / 6) % 1
        lx = -380 - ph * 260
        r = (14 + 40 * ph)
        (x, y), = xf([(lx, 8 * math.sin(G * 9 + k))], cx, cy, s, ang)
        d.ellipse((x - r * s, y - r * s, x + r * s, y + r * s), fill=A((120, 110, 96), a * (1 - ph) * 0.55))


def bird(d, x, y, s, G, ph=0.0, a=1.0, col=CREAM):
    f = math.sin(G * 9 + ph)
    pts = [(-34, 10 * f), (-14, -8), (0, 4), (14, -8), (34, 10 * f)]
    d.line(xf(pts, x, y, s), fill=A(col, a), width=max(2, int(7 * s)), joint='curve')


def ship(d, cx, cy, s=1.0, a=1.0, col=CREAM):
    T = lambda pts: xf(pts, cx, cy, s)
    d.polygon(T([(-150, 0), (160, 0), (125, 42), (-132, 42)]), fill=A(col, a))
    d.polygon(T([(-60, -40), (55, -40), (55, 0), (-60, 0)]), fill=A(col, a))
    d.polygon(T([(-5, -78), (26, -78), (26, -40), (-5, -40)]), fill=A(col, a))
    d.line(T([(90, 0), (90, -95)]), fill=A(col, a), width=max(2, int(6 * s)))
    d.line(T([(-110, 0), (-110, -70)]), fill=A(col, a), width=max(2, int(6 * s)))


def crosshair(d, x, y, r, a=1.0, col=RED, w=5):
    d.ellipse((x - r, y - r, x + r, y + r), outline=A(col, a), width=w)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line([(x + dx * r * 0.45, y + dy * r * 0.45), (x + dx * r * 1.4, y + dy * r * 1.4)], fill=A(col, a), width=w)


def grid(d, x0, y0, x1, y1, step, a):
    for x in range(int(x0), int(x1) + 1, step):
        d.line([(x, y0), (x, y1)], fill=A(GOLD, a * 0.12), width=1)
    for y in range(int(y0), int(y1) + 1, step):
        d.line([(x0, y), (x1, y)], fill=A(GOLD, a * 0.12), width=1)


def arrow(d, x, y, dirn, a=1.0, col=GOLD, L=90):
    x0, x1 = x - dirn * L / 2, x + dirn * L / 2
    d.line([(x0, y), (x1 - dirn * 20, y)], fill=A(col, a), width=14)
    d.polygon([(x1, y), (x1 - dirn * 40, y - 30), (x1 - dirn * 40, y + 30)], fill=A(col, a))


def official(d, x, base, a=1.0, nod=0.0):
    d.chord((x - 95, base - 120, x + 95, base + 120), 180, 360, fill=A(SUIT, a))
    d.polygon([(x - 18, base - 120), (x + 18, base - 120), (x, base - 40)], fill=A(CREAM, a))
    hy = base - 175 + nod
    d.ellipse((x - 48, hy - 50, x + 48, hy + 50), fill=A((176, 150, 120), a))
    d.rectangle((x - 70, hy - 52, x + 70, hy - 38), fill=A(DARK, a))
    d.rounded_rectangle((x - 44, hy - 100, x + 44, hy - 40), radius=10, fill=A(DARK, a))
    d.rectangle((x - 44, hy - 58, x + 44, hy - 46), fill=A(RED, a * 0.8))


def tube(d, cx, cy, s=1.0, a=1.0, glow=1.0):
    d.rounded_rectangle((cx - 75 * s, cy - 170 * s, cx + 75 * s, cy + 90 * s), radius=int(75 * s), fill=A(GLASS, a), outline=A(CREAM, a), width=4)
    gc = tuple(int(GLASS[i] + (EYE[i] - GLASS[i]) * 0.3 * glow) for i in range(3))
    d.ellipse((cx - 55 * s, cy - 100 * s, cx + 55 * s, cy + 30 * s), fill=A(gc, a))
    d.rectangle((cx - 40 * s, cy - 90 * s, cx + 40 * s, cy + 40 * s), outline=A(METAL2, a), width=6)
    g = tuple(int(DIM[i] + (EYE[i] - DIM[i]) * glow) for i in range(3))
    d.line([(cx - 20 * s, cy + 30 * s), (cx - 20 * s, cy - 60 * s), (cx + 20 * s, cy - 60 * s), (cx + 20 * s, cy + 30 * s)], fill=A(g, a), width=6)
    d.rectangle((cx - 82 * s, cy + 80 * s, cx + 82 * s, cy + 150 * s), fill=A(DARK, a), outline=A(GOLD, a * 0.7), width=3)
    for k in range(4):
        px = cx + (-48 + k * 32) * s
        d.line([(px, cy + 150 * s), (px, cy + 195 * s)], fill=A(METAL2, a), width=6)


def flash(L, q, col=GOLD, amax=0.3):
    if q <= 0 or q >= 1: return
    L.alpha_composite(Image.new('RGBA', (W, H), col + (int(255 * amax * (1 - q)),)))


def typed(text, q):
    n = int(round(len(text) * clamp(q)))
    return text[:n]


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-4.25 "In World War Two" .2-1.2 / "America funded" 1.3-2.2 / "a missile" 2.2-2.7 / "steered by" 2.7-3.4 / "pigeons" 3.4-4.1
    place(L, timg('WWII', 'anton', 470, GOLD, shadow=False), CX, 860, a=0.08 * clamp(t * 3), s=1.06 - 0.06 * eo(t / T))
    rise(L, timg('In World War II,', 'cardoi', 80, GOLD), CX, 340, t, 0.2, 0.4)
    pop(L, timg('AMERICA FUNDED', 'anton', 116, CREAM), CX, 500, t, 1.3)
    pop(L, timg('A MISSILE', 'anton', 150, CREAM), CX, 665, t, 2.2)
    pop(L, timg('STEERED BY', 'anton', 104, CREAM), CX, 820, t, 2.75)
    pop(L, timg('PIGEONS.', 'anton', 205, RED), CX, 1000, t, 3.4)
    q = eio(p(t, 0.4, 1.4))
    if q > 0:
        mx = -420 + (CX + 440) * q
        my = 1330 + 10 * math.sin(G * 2.3) - 40 * q
        exhaust(d, mx, my, 0.82, -0.1, G, 1.0)
        missile(d, mx, my, 0.82, -0.1, 1.0, fin=0.3 * math.sin(G * 3), G=G)
    if t > 3.4:
        q2 = p(t, 3.4, 0.4)
        if q2 < 1:
            d.ellipse((CX + 250 - 90 * q2, 1260 - 90 * q2, CX + 250 + 90 * q2, 1260 + 90 * q2), outline=A(GOLD, 1 - q2), width=6)


FLOCK = [(0, 0), (-1, 1), (1, 1), (-2, 2), (2, 2), (-3, 3), (3, 3)]


def s2(L, d, t, G, T):  # 4.25-11.07 "Psychologist" .15 / "B.F. Skinner" .85-1.95 / "saw a flock in formation" 1.95-4.05 / "wondered" 4.15-4.95 / "could birds guide a bomb?" 5.05-6.65
    rise(L, timg('PSYCHOLOGIST', 'cardob', 46, GOLD, track=10), CX, 320, t, 0.1, 0.4)
    pop(L, timg('B. F. SKINNER', 'anton', 124, CREAM), CX, 440, t, 0.85)
    q = eo(p(t, 1.9, 1.7))
    qo = eo(p(t, 4.3, 0.9))
    if q > 0:
        lead_x = CX - 150 + (1 - q) * 800
        for k, c in enumerate((0, -1, 1, -2, 2, -3, 3)):
            bird(d, lead_x + abs(c) * 105, 700 + c * (70 - 50 * qo), 1.15, G, ph=k * 0.7, a=clamp(q * 3))
        rise(L, timg('a flock flying in formation…', 'cardoi', 56, GOLD), CX, 1010, t, 2.6, 0.5)
    if qo > 0:
        missile(d, CX + 10, 700, 1.1 + 0.05 * qo, math.pi, qo, outline_only=True)
    pop(L, timg('COULD BIRDS', 'anton', 120, CREAM), CX, 1200, t, 5.05)
    pop(L, timg('GUIDE A BOMB?', 'anton', 130, RED), CX, 1350, t, 5.7)


def s3(L, d, t, G, T):  # 11.07-15.9 "In 1943" .23-1.73 / "the government put in" 1.93-2.93 / "$25,000" 2.93-4.73
    rise(L, timg('In 1943,', 'cardoi', 80, GOLD), CX, 330, t, 0.2, 0.4)
    q = eo(p(t, 0.3, 0.5))
    if q > 0:
        x0, y0, x1, y1 = CX - 300, 470 + (1 - q) * 80, CX + 300, 1150 + (1 - q) * 80
        d.rectangle((x0 + 12, y0 + 12, x1 + 12, y1 + 12), fill=A(DARK, q * 0.6))
        d.rectangle((x0, y0, x1, y1), fill=A(PAPER, q))
        d.line([(x0 + 40, y0 + 120), (x1 - 40, y0 + 120)], fill=A(DIM, q), width=3)
        lines = [('U.S. GOVERNMENT', 'cardob', 46, INK, 0.5, 0.9, y0 + 70),
                 ('research contract', 'cardoi', 40, DIM, 0.9, 0.6, y0 + 160),
                 ('PROJECT:', 'cardob', 44, INK, 1.4, 0.4, y0 + 270),
                 ('PIGEON', 'anton', 90, INK, 1.75, 0.5, y0 + 360),
                 ('FUNDS:', 'cardob', 44, INK, 2.3, 0.4, y0 + 470),
                 ('$25,000', 'anton', 110, RED, 2.95, 0.9, y0 + 575)]
        for txt, fn, sz, col, st, du, yy in lines:
            s = typed(txt, p(t, st, du))
            if not s: continue
            im = timg(s, fn, sz, col, shadow=False)
            comp(L, im, x0 + 50 - int(sz * 0.25), yy - im.height / 2)
            if t < st + du + 0.3 and int(t * 6) % 2 == 0:
                d.rectangle((x0 + 50 + im.width - int(sz * 0.5), yy - sz * 0.35, x0 + 50 + im.width - int(sz * 0.5) + 6, yy + sz * 0.4), fill=A(INK, q))
    pop(L, timg('$25,000', 'anton', 170, GOLD), CX, 1330, t, 3.0)


def nose_cone(d, a, apex=450, base=1200, hw=330):
    d.polygon([(CX, apex), (CX + hw * 0.55, apex + (base - apex) * 0.35), (CX + hw, base), (CX - hw, base),
               (CX - hw * 0.55, apex + (base - apex) * 0.35)], outline=A(GOLD, a), width=5)
    d.line([(CX - hw, base), (CX + hw, base)], fill=A(GOLD, a), width=5)


def s4(L, d, t, G, T):  # 15.9-19.85 "The plan" .2-.7 / "three pigeons" 1.1-1.9 / "inside the missile's nose" 1.9-3.5
    pop(L, timg('THE PLAN:', 'anton', 110, CREAM), CX, 330, t, 0.15)
    ga = eo(p(t, 0.2, 0.5))
    grid(d, 90, 420, 950, 1490, 40, ga)
    q = eo(p(t, 0.3, 0.7))
    if q > 0:
        nose_cone(d, q)
        rise(L, timg('NOSE CONE  ·  CUTAWAY', 'cardob', 34, GOLD, track=6), CX, 1235, t, 0.5, 0.4)
    comps = [(CX, 830), (CX - 165, 1060), (CX + 165, 1060)]
    for k, (x, y) in enumerate(comps):
        qq = eo(p(t, 1.1 + k * 0.25, 0.35))
        if qq <= 0: continue
        d.rounded_rectangle((x - 92, y - 85, x + 92, y + 85), radius=14, fill=A((40, 32, 24), qq), outline=A(CREAM, qq), width=3)
        pigeon(d, x + 6, y + 20, 0.4 * (0.6 + 0.4 * eback(qq)), qq, peck=0.15 + 0.15 * math.sin(G * 4 + k), legs=False)
        place(L, timg(str(k + 1), 'anton', 50, RED), x - 70, y - 62, a=qq)
    pop(L, timg('3 PIGEONS', 'anton', 100, RED), CX, 1340, t, 1.1)
    rise(L, timg("inside the missile's nose", 'cardoi', 58, GOLD), CX, 1450, t, 2.0, 0.4)


def s5(L, d, t, G, T):  # 19.85-24.07 "A lens" .55-.95 / "projected the target" .95-2.15 / "onto a screen" 2.25-2.95 / "in front of each bird" 2.95-4.05
    pop(L, timg('A LENS', 'anton', 120, CREAM), CX, 330, t, 0.5)
    rise(L, timg('projected the target…', 'cardoi', 60, GOLD), CX, 450, t, 1.0, 0.4)
    cy = 880
    ql = eo(p(t, 0.5, 0.4))
    qr = eio(p(t, 1.0, 1.1))
    sx = 600
    if qr > 0:  # light cone from lens to screen (drawn first: the lens sits on top)
        ex = 330 + (sx - 330) * qr
        hh = 120 - 40 * qr
        d.polygon([(330, cy - 110), (ex, cy - hh), (ex, cy + hh), (330, cy + 110)], fill=A((86, 66, 40), 1))
        d.line([(330, cy - 110), (ex, cy - hh)], fill=A(GOLD, 0.9), width=3)
        d.line([(330, cy + 110), (ex, cy + hh)], fill=A(GOLD, 0.9), width=3)
    if ql > 0:  # target ship far left, lens
        ship(d, 165, cy + 30, 0.42, ql, CREAM)
        place(L, timg('TARGET', 'cardob', 30, DIM, track=6), 165, cy + 95, a=ql)
        sc = 0.6 + 0.4 * eback(ql)
        d.polygon(ell(330, cy, 26 * sc, 125 * sc), fill=A((112, 140, 150), ql), outline=A(CREAM, ql))
        d.polygon(ell(322, cy - 30, 6 * sc, 50 * sc), fill=A((190, 210, 214), ql))
        place(L, timg('LENS', 'cardob', 30, GOLD, track=6), 330, cy + 170, a=ql)
    qs = eo(p(t, 2.2, 0.4))
    if qs > 0:
        d.rectangle((sx, cy - 150 * qs, sx + 44, cy + 150 * qs), fill=A((210, 204, 186), qs), outline=A(GOLD, qs), width=3)
        if t > 2.3:
            ship(d, sx + 22, cy + 8, 0.13, clamp((t - 2.3) * 3), RED)
        rise(L, timg('ONTO A SCREEN', 'anton', 96, CREAM), CX, 1230, t, 2.25, 0.35)
    qp = eo(p(t, 2.95, 0.5))
    if qp > 0:
        pigeon(d, 790 + (1 - qp) * 200, cy + 40, 0.7, qp, peck=0.1, fx=-1)
        rise(L, timg('in front of each bird', 'cardoi', 60, GOLD), CX, 1350, t, 3.0, 0.4)


def s6(L, d, t, G, T):  # 24.07-29.33 "Trained with food" .23-1.13 / "they pecked at the target" 1.33-2.53 / "every peck" 2.73-3.83 / "nudged the fins" 3.93-5.13
    rise(L, timg('Trained with food,', 'cardoi', 62, CREAM), CX, 320, t, 0.2, 0.4)
    pop(L, timg('EVERY PECK', 'anton', 110, CREAM), CX, 450, t, 2.73)
    # screen with ship + crosshair
    sx0, sy0, sx1, sy1 = 640, 600, 920, 1000
    d.rectangle((sx0, sy0, sx1, sy1), fill=A((206, 200, 182), 1), outline=A(GOLD, 1), width=4)
    pk = max(0.0, math.sin(max(0, t - 1.33) * 2 * math.pi * 2.2)) if 1.33 < t < 5.0 else 0.0
    npk = int(max(0, t - 1.33) * 2.2) if t > 1.33 else 0
    drift = 70 * math.sin(G * 0.9) * (1 - clamp((t - 1.3) / 3.5))
    shx = (sx0 + sx1) / 2 + drift
    ship(d, shx, 820, 0.55, 1, (70, 64, 56))
    crosshair(d, (sx0 + sx1) / 2, 800, 44, 1, RED, 5)
    # grains falling into a dish under the beak
    if t < 1.6:
        for k in range(8):
            ph = (t * 1.3 + k / 8) % 1
            gx = 470 + 18 * math.sin(k * 2.1)
            d.ellipse((gx - 6, 600 + ph * 420 - 4, gx + 6, 600 + ph * 420 + 4), fill=A(GOLD, clamp(t * 3) * (1 - ph) * clamp((1.6 - t) * 3)))
    pigeon(d, 330, 900, 1.05, 1, peck=pk * 0.9)
    if pk > 0.85:
        d.ellipse((sx0 - 14, 800 - 14 + 40, sx0 + 14, 800 + 14 + 40), fill=A(GOLD, 0.9))
    # missile below with moving rudder
    fin = math.sin(npk * 1.7) * clamp(p(t, 3.9, 0.3)) * (0.4 + 0.6 * pk)
    missile(d, CX + 40, 1260, 0.62, 0.0, 1.0, fin=fin * 1.4, G=G)
    if t > 3.93:
        d.arc((CX + 40 - 0.62 * 470, 1260 - 120, CX + 40 - 0.62 * 330 + 40, 1260 + 120), 120, 240, fill=A(GOLD, clamp((t - 3.93) * 3)), width=5)
    rise(L, timg('nudged the fins.', 'cardoi', 64, GOLD), CX, 1450, t, 3.95, 0.4)


def s7(L, d, t, G, T):  # 29.33-32.97 "If one bird got it wrong" .17-1.47 / "the other two outvoted it" 1.67-3.47
    pop(L, timg('ONE BIRD WRONG?', 'anton', 110, CREAM), CX, 340, t, 0.15)
    xs = (225, 520, 815)
    flip = eio(p(t, 2.6, 0.35))
    for k, x in enumerate(xs):
        q = eo(p(t, 0.2 + k * 0.12, 0.35))
        if q <= 0: continue
        odd = k == 2
        pigeon(d, x - 10, 950, 0.62, q * (1 - 0.45 * flip if odd else 1), peck=0.1 + 0.1 * math.sin(G * 5 + k), fx=1)
        qa = eo(p(t, 0.6 + k * 0.1, 0.3))
        if qa > 0:
            if odd:
                dirn = -1 if flip < 0.5 else 1
                col = RED if flip < 0.5 else DIM
                arrow(d, x, 690, dirn, qa, col)
                if flip <= 0:
                    place(L, timg('?', 'anton', 70, RED), x + 70, 620, a=qa)
            else:
                arrow(d, x, 690, 1, qa, GOLD)
    qv = eo(p(t, 1.7, 0.35))
    if qv > 0:
        place(L, timg('VOTE', 'cardob', 44, GOLD, track=10), CX, 1150, a=qv)
        pop(L, timg('2 – 1', 'anton', 130, CREAM), CX, 1260, t, 1.75)
    pop(L, timg('OUTVOTED.', 'anton', 150, RED), CX, 1420, t, 2.55)


def s8(L, d, t, G, T):  # 32.97-38.23 "One pigeon reportedly" .23-1.43 / "pecked over 10,000 times" 1.43-3.53 / "in 45 minutes" 3.53-4.83
    rise(L, timg('ONE PIGEON,', 'anton', 100, CREAM), CX, 320, t, 0.2, 0.35)
    rise(L, timg('reportedly,', 'cardoi', 56, GOLD), CX, 425, t, 0.85, 0.35)
    cols, rows, step = 40, 25, 18
    gx0 = CX - (cols - 1) * step / 2
    gy0 = 520
    fill = eio(p(t, 1.43, 2.1))
    nf = int(fill * cols * rows)
    for r in range(rows):
        for c in range(cols):
            k = r * cols + c
            x, y = gx0 + c * step, gy0 + r * step
            if k < nf:
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=A(RED if k == nf - 1 else GOLD, 1))
            else:
                d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=A(DIM, 0.6 * clamp(t * 3)))
    place(L, timg('each dot = 10 pecks', 'cardoi', 42, (176, 156, 124)), CX, 990, a=clamp((t - 1.4) * 3))
    pop(L, timg('10,000+ PECKS', 'anton', 120, RED), CX, 1110, t, 2.0)
    qb = eo(p(t, 3.5, 0.3))
    if qb > 0:
        rise(L, timg('IN 45 MINUTES', 'anton', 86, CREAM), CX, 1260, t, 3.55, 0.3)
        bx0, bx1, by = 190, 850, 1400
        d.rounded_rectangle((bx0, by - 16, bx1, by + 16), radius=16, outline=A(GOLD, qb), width=3)
        fq = eio(p(t, 3.6, 1.25))
        if fq > 0:
            d.rounded_rectangle((bx0 + 5, by - 11, bx0 + 5 + (bx1 - bx0 - 10) * fq, by + 11), radius=11, fill=A(RED, qb))
        place(L, timg('0', 'cardob', 34, DIM), bx0, by + 48, a=qb)
        place(L, timg('45 min', 'cardob', 34, DIM), bx1 - 20, by + 48, a=qb)


def s9(L, d, t, G, T):  # 38.23-43.2 "In a 1944 demo" .47-2.27 / "the birds kept the target" 2.47-3.77 / "near dead center" 3.77-4.77
    rise(L, timg('In a 1944 demo,', 'cardoi', 66, GOLD), CX, 330, t, 0.45, 0.4)
    cy = 860
    q = eo(p(t, 0.3, 0.6))
    if q > 0:
        for r in (330, 230, 130):
            d.ellipse((CX - r * q, cy - r * q, CX + r * q, cy + r * q), outline=A(GOLD, 0.6 * q), width=3)
        d.line([(CX - 360 * q, cy), (CX + 360 * q, cy)], fill=A(GOLD, 0.35 * q), width=2)
        d.line([(CX, cy - 360 * q), (CX, cy + 360 * q)], fill=A(GOLD, 0.35 * q), width=2)
        sw = (G * 1.4) % (2 * math.pi)
        for k in range(14):
            a0 = sw - k * 0.05
            d.line([(CX, cy), (CX + 330 * q * math.cos(a0), cy + 330 * q * math.sin(a0))], fill=A(GOLD, 0.35 * (1 - k / 14) * q), width=4)
    hit = eo(p(t, 3.77, 0.3))
    inner = 50
    d.ellipse((CX - inner, cy - inner, CX + inner, cy + inner), outline=A(RED if hit > 0 else GOLD, 0.5 + 0.5 * hit), width=6 if hit else 3)
    conv = eio(p(t, 2.45, 1.3))
    if t > 0.9:
        def pos(tt):
            far = 1 - eio(clamp((tt - 2.45) / 1.3))
            r = 30 + 250 * far
            return (CX + r * math.cos(tt * 2.3) + 10 * math.sin(tt * 11), cy + r * math.sin(tt * 1.7) + 10 * math.cos(tt * 13))
        for k in range(10):
            x, y = pos(t - k * 0.06)
            rr = 16 - k
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=A(RED, (1 - k / 10) * 0.8 * clamp((t - 0.9) * 3)))
    rise(L, timg('the birds kept the target', 'cardoi', 58, CREAM), CX, 1270, t, 2.45, 0.4)
    pop(L, timg('NEAR DEAD CENTER.', 'anton', 104, RED), CX, 1385, t, 3.77)
    flash(L, p(t, 3.8, 0.4), RED, 0.15)


def s10(L, d, t, G, T):  # 43.2-46.96 "Officials still wouldn't take it seriously" .3-2.3 / "and canceled it" 2.5-3.6
    rise(L, timg('OFFICIALS', 'anton', 110, CREAM), CX, 330, t, 0.25, 0.35)
    rise(L, timg("still wouldn't take it seriously…", 'cardoi', 54, GOLD), CX, 445, t, 0.9, 0.4)
    fo = 1 - eo(p(t, 2.35, 0.35))
    if fo > 0:
        for k, x in enumerate((CX - 280, CX, CX + 280)):
            qa = eo(p(t, 0.3 + k * 0.12, 0.35))
            if qa <= 0: continue
            shake = 8 * math.sin(G * 14 + k) * clamp(p(t, 0.8 + k * 0.25, 0.2))
            official(d, x, 1200 + (1 - qa) * 60, qa * fo, nod=shake)
            qb = p(t, 0.8 + k * 0.25, 0.3)
            if qb > 0:
                bx, by = x + (40 if k < 2 else -40), 860 - k * 30
                s = 0.6 + 0.4 * eback(qb)
                d.rounded_rectangle((bx - 90 * s, by - 50 * s, bx + 90 * s, by + 50 * s), radius=30, fill=A(PAPER, fo * clamp(qb * 2)))
                d.polygon([(bx - 20, by + 45 * s), (bx + 10, by + 45 * s), (x, 1000)], fill=A(PAPER, fo * clamp(qb * 2)))
                place(L, timg('HA!', 'anton', 64, INK, shadow=False), bx, by, a=fo * clamp(qb * 2), s=s)
    q = eo(p(t, 2.4, 0.3))
    if q > 0:
        bx0, bx1, by0, by1 = CX - 230, CX + 230, 930, 1170
        fall = eio(p(t, 2.5, 0.55))
        fy = 600 + fall * 300
        # folder (behind box front)
        d.rectangle((CX - 170, fy, CX + 170, fy + 230), fill=A((196, 160, 96), q))
        d.rectangle((CX - 170, fy - 34, CX - 30, fy + 4), fill=A((196, 160, 96), q))
        place(L, timg('PROJECT PIGEON', 'cardob', 34, INK, shadow=False), CX, fy + 60, a=q)
        d.polygon([(bx0 - 20, by0), (bx1 + 20, by0), (bx1, by1), (bx0, by1)], fill=A(CARD, q), outline=A(DARK, q))
        d.line([(bx0, by0 + 30), (bx1, by0 + 30)], fill=A((120, 88, 52), q), width=4)
        place(L, timg('ARCHIVE', 'anton', 64, DARK, shadow=False), CX, by0 + 120, a=q)
    pop(L, timg('CANCELLED.', 'anton', 150, RED), CX, 1350, t, 2.55)


def s11(L, d, t, G, T):  # 46.96-51.28 "The Navy revived it" .24-1.44 / "after the war" 1.44-2.14 / "then scrapped it" 2.34-3.34 / "for electronics" 3.34-4.24
    pop(L, timg('THE NAVY', 'anton', 110, CREAM), CX, 330, t, 0.2)
    rise(L, timg('revived it after the war · 1948', 'cardoi', 52, GOLD), CX, 440, t, 0.85, 0.4)
    cy, r = 830, 250
    d.ellipse((CX - r - 26, cy - r - 26, CX + r + 26, cy + r + 26), fill=A(METAL2, 1))
    for k in range(12):
        a0 = k * math.pi / 6
        bx, by = CX + (r + 13) * math.cos(a0), cy + (r + 13) * math.sin(a0)
        d.ellipse((bx - 7, by - 7, bx + 7, by + 7), fill=A(METAL, 1))
    d.ellipse((CX - r, cy - r, CX + r, cy + r), fill=A((34, 30, 28), 1), outline=A(CREAM, 1), width=5)
    out = eio(p(t, 2.35, 0.6))
    if out < 1:
        pigeon(d, CX - 40 - out * 420, cy + 70 + out * 120, 1.0, 1 - out, peck=0.1 + 0.1 * math.sin(G * 4), legs=False)
    qi = eo(p(t, 3.3, 0.5))
    if qi > 0:
        tube(d, CX + (1 - qi) * 400, cy + 10, 1.0, qi, glow=0.6 + 0.4 * math.sin(G * 9))
    # mask outside the porthole ring for the sliding pieces: redraw the ring
    d.ellipse((CX - r - 26, cy - r - 26, CX + r + 26, cy + r + 26), outline=A(METAL2, 1), width=26)
    pop(L, timg('SCRAPPED', 'anton', 120, RED), CX, 1250, t, 2.35)
    rise(L, timg('for electronics · 1953', 'cardoi', 58, GOLD), CX, 1375, t, 3.35, 0.4)


def s12(L, d, t, G, T):  # 51.28-end "Follow" .22 / "for a fact that sounds made up" .52-2.42 / "every day" 2.52-3.32
    pop(L, timg('FOLLOW', 'anton', 180, CREAM), CX, 420, t, 0.2)
    rise(L, timg('for a fact that', 'cardoi', 66, GOLD), CX, 575, t, 0.55, 0.4)
    rise(L, timg('sounds made up,', 'cardoi', 66, GOLD), CX, 660, t, 1.2, 0.4)
    pop(L, timg('EVERY DAY.', 'anton', 140, RED), CX, 810, t, 2.5)
    q = eo(p(t, 0.3, 0.9))
    if q > 0:
        mx = CX + 40 - (1 - q) * 700
        my = 1220 + 14 * math.sin(G * 2.1)
        exhaust(d, mx, my, 0.82, -0.06, G, q)
        missile(d, mx, my, 0.82, -0.06, q, fin=0.25 * math.sin(G * 3), G=G)


CUTS = [0.0, 4.25, 11.07, 15.9, 19.85, 24.07, 29.33, 32.97, 38.23, 43.2, 46.96, 51.28, 55.6]
FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
R.SCENES = [(f, CUTS[i + 1] - CUTS[i]) for i, f in enumerate(FNS)]
R.STARTS = CUTS[:-1]
R.TOTAL = CUTS[-1]

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        os.makedirs(f'{R.HERE}/stills', exist_ok=True)
        for g in map(float, sys.argv[2:]):
            si, t = R.at_global(g)
            R.frame(si, t).save(f'{R.HERE}/stills/g{g:05.1f}.png')
    elif mode == 'scene':
        R.render_scene(int(sys.argv[2]))
