"""Wombat cube poop (23:00 slot, 2026-12-07, first episode of the animal-facts-only channel).
Devices: isometric shaded cube dropping with corner sparkles, shape-drawn walking wombat (blunt nose, round ears),
shape-drawn Australia + Tasmania with a pulsing south-east range, night sky + moon with a 10x10 cube dot-matrix
counter to ~100, magnified 0-2 cm ruler, circle-to-square superellipse morph inside a tube ring, X-ray wombat with
a coiled gut and a glowing last stretch, intestine cross-section ring with stiff (solid) vs stretchy (spring) bands,
blob drying (water droplets) and being squeezed into a cube, 14-day calendar with stamped days + a leaf crawling
along a winding gut line, rock and log with stacked cubes, scent waves and a sniffing second wombat, ball-rolls-off
vs cube-stays test with check/cross, prize medal with laurel and cube emblem.
Usage: python3 ep_2026_12_07_wombat_cubes.py stills g1 g2 ... | scene i
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, comp,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-07-2300')
os.makedirs(R.HERE, exist_ok=True)

FUR = (132, 108, 86)
FUR2 = (100, 80, 62)
FUR3 = (160, 136, 110)
NOSE = (40, 30, 24)
POO_T = (164, 118, 76)
POO_L = (126, 88, 54)
POO_R = (92, 63, 38)
DARK = (30, 22, 16)
ROCK = (110, 104, 98)
ROCK2 = (84, 78, 72)
WOOD = (118, 80, 48)
WOOD2 = (150, 106, 66)
LAND = (150, 96, 56)
SEA = (34, 46, 52)
WATER = (140, 190, 214)
GREEN = (120, 160, 80)
SKY = (24, 28, 44)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)


def xf(pts, cx, cy, s=1.0, fx=1):
    return [(cx + s * fx * x, cy + s * y) for x, y in pts]


def ell(cx, cy, rx, ry, n=40):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def fade(t, start, dur=0.3):
    return 1 - eo(p(t, start, dur))


def sparkle(d, x, y, r, a, col=GOLD):
    if a <= 0: return
    d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22),
               (x, y + r), (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=A(col, a))


# ---------- cube ----------
def cube(d, cx, cy, sz, a=1.0, outline=False):
    k = 0.866
    top = [(cx, cy - sz), (cx + k * sz, cy - 0.5 * sz), (cx, cy), (cx - k * sz, cy - 0.5 * sz)]
    left = [(cx - k * sz, cy - 0.5 * sz), (cx, cy), (cx, cy + sz), (cx - k * sz, cy + 0.5 * sz)]
    right = [(cx, cy), (cx + k * sz, cy - 0.5 * sz), (cx + k * sz, cy + 0.5 * sz), (cx, cy + sz)]
    d.polygon(left, fill=A(POO_L, a))
    d.polygon(right, fill=A(POO_R, a))
    d.polygon(top, fill=A(POO_T, a))
    if outline:
        w = max(2, int(sz * 0.03))
        for poly in (top, left, right):
            d.line(poly + [poly[0]], fill=A(DARK, a * 0.6), width=w)
    return [(cx, cy - sz), (cx + k * sz, cy - 0.5 * sz), (cx + k * sz, cy + 0.5 * sz), (cx, cy + sz),
            (cx - k * sz, cy + 0.5 * sz), (cx - k * sz, cy - 0.5 * sz), (cx, cy)]


def flatcube(d, x, y, s, a=1.0):
    """front view: square with a light top strip"""
    d.rectangle((x - s / 2, y - s / 2, x + s / 2, y + s / 2), fill=A(POO_L, a))
    d.rectangle((x - s / 2, y - s / 2, x + s / 2, y - s / 2 + s * 0.22), fill=A(POO_T, a))
    d.rectangle((x + s / 2 - s * 0.18, y - s / 2 + s * 0.22, x + s / 2, y + s / 2), fill=A(POO_R, a))


# ---------- wombat (faces +x; feet at y=0; ~380 units long) ----------
def wombat(d, x, y, s=1.0, a=1.0, G=0.0, fx=1, walk=1.0, col=None, xray=0.0):
    ph = G * 7 * walk
    bob = abs(math.sin(ph)) * 6 * walk
    T = lambda pts: xf([(px, py - bob) for px, py in pts], x, y, s, fx)
    T0 = lambda pts: xf(pts, x, y, s, fx)
    body = col or FUR
    dark = col or FUR2
    # far legs
    for lx, ph0 in ((-90, math.pi), (80, 0)):
        sw = 14 * math.sin(ph + ph0) * walk
        d.polygon(T0([(lx - 18 + sw, -50), (lx + 18 + sw, -50), (lx + 20 + sw * 1.4, 0), (lx - 16 + sw * 1.4, 0)]), fill=A(dark, a))
    # body
    d.polygon(T(ell(-10, -95, 165, 82)), fill=A(body, a))
    if col is None:
        d.polygon(T([(-160, -110), (-120, -160), (-30, -178), (60, -172), (120, -150), (40, -140), (-60, -150), (-130, -130)]), fill=A(FUR3, a * 0.35))
    # head
    d.polygon(T(ell(150, -112, 68, 58)), fill=A(body, a))
    d.polygon(T([(150, -165), (205, -150), (232, -112), (228, -78), (190, -60), (150, -62)]), fill=A(body, a))
    # ears
    for ex in (118, 150):
        d.polygon(T(ell(ex, -172, 17, 22, 16)), fill=A(dark, a))
    if col is None:
        # nose pad, eye
        d.rounded_rectangle([min(T([(204, -122)])[0][0], T([(238, -122)])[0][0]), T([(204, -122)])[0][1],
                             max(T([(204, -122)])[0][0], T([(238, -122)])[0][0]), T([(238, -84)])[0][1]], radius=int(10 * s), fill=A(NOSE, a))
        (ex, ey), = T([(168, -130)])
        r = 7 * s
        d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=A(NOSE, a))
        d.ellipse((ex - r * 0.35 + r * 0.3, ey - r * 0.6, ex + r * 0.35 + r * 0.3, ey), fill=A(CREAM, a * 0.8))
    # near legs
    for lx, ph0 in ((-60, 0), (110, math.pi)):
        sw = 14 * math.sin(ph + ph0) * walk
        d.polygon(T0([(lx - 20 + sw, -55), (lx + 20 + sw, -55), (lx + 22 + sw * 1.4, 0), (lx - 18 + sw * 1.4, 0)]), fill=A(body, a))
        d.polygon(T0([(lx - 20 + sw * 1.4, -10), (lx + 26 + sw * 1.4, -10), (lx + 28 + sw * 1.4, 0), (lx - 20 + sw * 1.4, 0)]), fill=A(dark, a))
    if xray > 0:
        gut(d, T, s, xray, G)


GUT = None


def gut_path():
    global GUT
    if GUT is None:
        pts = []
        # stomach entry near the chest, then loops back and forth, colon running to the rear
        for k in range(260):
            u = k / 259
            px = 90 - 230 * u + 30 * math.sin(u * 2 * math.pi * 5)
            py = -95 + 42 * math.sin(u * 2 * math.pi * 3.5 + 0.6) * (1 - 0.3 * u)
            pts.append((px, py))
        for k in range(40):
            u = k / 39
            pts.append((-140 - 12 * u, -95 + 6 * math.sin(u * 3)))
        GUT = pts
    return GUT


def gut(d, T, s, a, G):
    pts = T(gut_path())
    w = max(3, int(13 * s))
    d.line(pts, fill=A(CREAM, a * 0.75), width=w, joint='curve')
    tail = pts[-55:]
    glow = 0.7 + 0.3 * math.sin(G * 6)
    d.line(tail, fill=A(RED, a * glow), width=int(w * 1.5), joint='curve')


# ---------- Australia ----------
AUS = [(113.5, -22), (114, -26), (115, -34), (117.5, -35), (123, -34), (129, -31.6), (131.5, -31.5), (135, -34.8),
       (137.5, -33), (138, -35.5), (140, -38), (144, -38.3), (146.5, -39), (150, -37.5), (153, -31), (153.5, -28),
       (153, -25), (150.5, -22.5), (146, -19), (145.4, -15), (143.5, -14), (142.5, -10.7), (141.5, -13), (141.5, -17),
       (139.5, -17.5), (136.5, -15.5), (136.8, -12.2), (132.5, -11.5), (130, -13), (129, -15), (126, -14),
       (122, -17.5), (121, -19.5), (117, -20.7)]
TAS = [(144.6, -40.7), (148.3, -40.9), (148, -43.2), (146.8, -43.6), (145.3, -42.2)]
RANGE = [(139, -34.5), (142, -33), (146, -30), (150, -28), (152.5, -28.5), (151, -33), (149.8, -37.6), (146.5, -38.9),
         (143.5, -38.4), (140.2, -37.9)]


def mxy(lon, lat, cx=CX, cy=1080, k=15.0):
    return cx + (lon - 134) * k, cy - (lat + 26) * k * 1.12


# ---------- props ----------
def rock(d, cx, base, a):
    d.polygon([(cx - 170, base), (cx - 150, base - 120), (cx - 90, base - 170), (cx + 90, base - 175), (cx + 150, base - 120), (cx + 175, base)], fill=A(ROCK, a))
    d.polygon([(cx - 90, base - 170), (cx + 90, base - 175), (cx + 70, base - 150), (cx - 80, base - 148)], fill=A((140, 134, 126), a))
    d.polygon([(cx + 40, base), (cx + 150, base - 120), (cx + 175, base)], fill=A(ROCK2, a))


def log(d, cx, cy, a, r=95, L=300):
    d.rectangle((cx - L / 2, cy - r, cx + L / 2, cy + r), fill=A(WOOD, a))
    for k in range(4):
        yy = cy - r + 30 + k * 45
        d.line([(cx - L / 2 + 10, yy), (cx + L / 2 - 30, yy + 6)], fill=A((92, 62, 36), a), width=4)
    d.ellipse((cx + L / 2 - r * 0.55, cy - r, cx + L / 2 + r * 0.55, cy + r), fill=A(WOOD2, a))
    for k in (0.75, 0.5, 0.25):
        d.ellipse((cx + L / 2 - r * 0.55 * k, cy - r * k, cx + L / 2 + r * 0.55 * k, cy + r * k), outline=A(WOOD, a), width=3)


def leaf(d, x, y, s, a, ang=0.0):
    pts = []
    for k in range(20):
        u = k / 19 * math.pi
        pts.append((math.cos(u) * 40, -math.sin(u) * 18))
    for k in range(20):
        u = k / 19 * math.pi
        pts.append((-math.cos(u) * 40, math.sin(u) * 18))
    c, sn = math.cos(ang), math.sin(ang)
    P = [(x + s * (px * c - py * sn), y + s * (px * sn + py * c)) for px, py in pts]
    d.polygon(P, fill=A(GREEN, a))
    d.line([(x - 40 * s * c, y - 40 * s * sn), (x + 40 * s * c, y + 40 * s * sn)], fill=A((80, 110, 50), a), width=max(2, int(3 * s)))


def superellipse(cx, cy, r, n, m=72):
    pts = []
    for k in range(m):
        th = 2 * math.pi * k / m
        c, s = math.cos(th), math.sin(th)
        x = r * math.copysign(abs(c) ** (2 / n), c)
        y = r * math.copysign(abs(s) ** (2 / n), s)
        pts.append((cx + x, cy + y))
    return pts


def check(d, x, y, s, a, col):
    d.line([(x - 30 * s, y), (x - 8 * s, y + 24 * s), (x + 34 * s, y - 28 * s)], fill=A(col, a), width=max(3, int(12 * s)), joint='curve')


def cross(d, x, y, s, a, col):
    w = max(3, int(12 * s))
    d.line([(x - 26 * s, y - 26 * s), (x + 26 * s, y + 26 * s)], fill=A(col, a), width=w)
    d.line([(x - 26 * s, y + 26 * s), (x + 26 * s, y - 26 * s)], fill=A(col, a), width=w)


# ---------- scenes (times in comments are global seconds) ----------
def s1(L, d, t, G, T):  # 0-4.1 "There's an animal" .2-.7 / "that poops cubes" .7-1.9 / "real cubes" 2.1-3.0 / "with corners" 3.0-3.7
    rise(L, timg("There's an animal", 'cardoi', 72, GOLD), CX, 320, t, 0.15, 0.35)
    pop(L, timg('THAT POOPS', 'anton', 150, CREAM), CX, 470, t, 0.7)
    pop(L, timg('CUBES.', 'anton', 230, RED), CX, 660, t, 1.15)
    # cube drops and lands with a squash
    q = p(t, 0.9, 0.55)
    if q > 0:
        y = 1130 - 900 * (1 - q * q) if q < 1 else 1130
        land = p(t, 1.45, 0.25)
        sq = 1 + 0.12 * math.sin(land * math.pi) if 0 < land < 1 else 1
        rot = 0
        cs = cube(d, CX, y, 170 * sq, 1.0, outline=True)
        if q >= 1 and t < 1.9:
            for k in range(6):
                ang = math.pi * (0.1 + 0.16 * k)
                r0 = 230 + 120 * p(t, 1.45, 0.4)
                aa = 1 - p(t, 1.45, 0.45)
                d.line([(CX + math.cos(ang) * r0, 1300 - math.sin(ang) * r0 * 0.3), (CX + math.cos(ang) * (r0 + 40), 1300 - math.sin(ang) * (r0 + 40) * 0.3)], fill=A(CREAM, aa), width=5)
        # corners
        if t > 3.0:
            for k, (vx, vy) in enumerate(cs[:6]):
                qa = eback(clamp(p(t, 3.0 + k * 0.08, 0.3)))
                sparkle(d, vx, vy, 34 * qa * (0.85 + 0.15 * math.sin(G * 8 + k)), clamp((t - 3.0) * 4))
    pop(L, timg('REAL CUBES.', 'anton', 96, CREAM), CX - 170, 1420, t, 2.1)
    pop(L, timg('WITH CORNERS.', 'anton', 96, GOLD), CX + 120, 1525, t, 3.05)


def s2(L, d, t, G, T):  # 4.1-8.35 "Meet the" 4.4-4.8 / "wombat" 4.8-5.6 / "a chunky, burrowing animal" 5.7-7.2 / "from Australia" 7.5-8.3
    rise(L, timg('Meet the', 'cardoi', 70, GOLD), CX, 310, t, 0.3, 0.35)
    pop(L, timg('WOMBAT', 'anton', 210, CREAM), CX, 470, t, 0.7)
    # burrow mound + wombat walking in
    q = eo(p(t, 0.0, 0.5))
    mq = eo(p(t, 1.6, 0.6))
    if mq > 0:
        d.pieslice((CX + 120, 1020, CX + 460, 1260), 180, 360, fill=A((88, 64, 40), mq))
        d.pieslice((CX + 230, 1090, CX + 350, 1200), 180, 360, fill=A(DARK, mq))
    d.line([(90, 1140), (990, 1140)], fill=A(DIM, q * 0.6), width=3)
    wx = -260 + 640 * eo(p(t, 0.0, 2.6))
    walking = 1.0 if t < 2.6 else max(0.0, 1 - (t - 2.6) * 3)
    wombat(d, wx, 1140, 1.0, q, G, fx=1, walk=walking)
    pop(L, timg('CHUNKY · BURROWING', 'anton', 72, GOLD), CX, 640, t, 1.6)
    # Australia inset
    aq = eo(p(t, 3.3, 0.5))
    if aq > 0:
        k = 8.5
        cx, cy = CX + 60, 1360
        d.polygon([mxy(*pp, cx, cy, k) for pp in AUS], fill=A(LAND, aq), outline=A(CREAM, aq * 0.7))
        d.polygon([mxy(*pp, cx, cy, k) for pp in TAS], fill=A(LAND, aq), outline=A(CREAM, aq * 0.7))
        pr = 0.6 + 0.4 * math.sin(G * 5)
        d.polygon([mxy(*pp, cx, cy, k) for pp in RANGE], fill=A(RED, aq * 0.7 * pr))
        (tx, ty) = mxy(147, -42.2, cx, cy, k)
        d.ellipse((tx - 14, ty - 14, tx + 14, ty + 14), fill=A(RED, aq * 0.7 * pr))
        place(L, timg('AUSTRALIA', 'anton', 64, CREAM), cx - 330, cy - 40, a=aq)


def s3(L, d, t, G, T):  # 8.35-14.05 "In one night" 8.5-9.4 / "up to about a hundred of them" 9.5-11.5 / "each roughly two centimeters wide" 11.6-13.7
    nq = eo(p(t, 0.0, 0.5))
    # moon + stars
    if nq > 0:
        mx, my = 830, 330
        d.ellipse((mx - 60, my - 60, mx + 60, my + 60), fill=A(CREAM, nq))
        d.ellipse((mx - 30, my - 75, mx + 80, my + 45), fill=A((28, 22, 18), nq))
        rnd = random.Random(5)
        for k in range(16):
            sx, sy = rnd.uniform(110, 960), rnd.uniform(270, 420)
            if abs(sx - mx) < 100: continue
            sparkle(d, sx, sy, 8 + 5 * math.sin(G * 3 + k), nq * 0.7, CREAM)
    rise(L, timg('In one night,', 'cardoi', 72, GOLD), CX - 60, 330, t, 0.15, 0.35)
    # counter + 10x10 grid
    cq = eio(p(t, 1.2, 2.0))
    n = int(round(100 * cq))
    lab = f'UP TO ~{n}' if n >= 100 else f'UP TO {n}'
    place(L, timg(lab, 'anton', 150, RED if n >= 100 else CREAM), CX, 520, a=clamp((t - 1.1) * 4))
    if t > 1.1:
        g0x, g0y, st = CX - 9 * 17, 650, 34
        for i in range(100):
            r_, c_ = divmod(i, 10)
            if i >= n: break
            flatcube(d, g0x + c_ * st, g0y + r_ * st, 28, 1.0)
    # ruler + magnified cube
    rq = eo(p(t, 3.2, 0.5))
    if rq > 0:
        x0, y0, cm = CX - 340, 1330, 110
        d.rectangle((x0 - 20, y0, x0 + 3 * cm + 20, y0 + 90), fill=A(GOLD, rq))
        for mm in range(0, 31):
            xx = x0 + mm * cm / 10
            hh = 50 if mm % 10 == 0 else (32 if mm % 5 == 0 else 20)
            d.line([(xx, y0), (xx, y0 + hh)], fill=A(INK, rq), width=3 if mm % 10 == 0 else 2)
            if mm % 10 == 0:
                place(L, timg(str(mm // 10), 'anton', 40, INK, shadow=False), xx, y0 + 70, a=rq)
        gq = eback(clamp(p(t, 3.4, 0.45)))
        if gq > 0:
            sz = 2 * cm
            d.rectangle((x0, y0 - sz * gq, x0 + sz, y0), fill=A(POO_L, rq))
            d.rectangle((x0, y0 - sz * gq, x0 + sz, y0 - sz * gq + 0.2 * sz * gq), fill=A(POO_T, rq))
            d.rectangle((x0 + sz * 0.84, y0 - sz * gq + 0.2 * sz * gq, x0 + sz, y0), fill=A(POO_R, rq))
        pop(L, timg('~2 CM', 'anton', 120, CREAM), CX + 200, 1220, t, 3.9)
        rise(L, timg('(about ¾ inch)', 'cardoi', 44, GOLD), CX + 200, 1320, t, 4.3, 0.3)
        rise(L, timg('each, roughly', 'cardoi', 52, GOLD), CX + 200, 1125, t, 3.3, 0.3)


def s4(L, d, t, G, T):  # 14.05-17.85 "So how does a" 14.4-15.2 / "round tube" 15.2-16.3 / "make a square?" 16.5-17.5
    rise(L, timg('So how does a', 'cardoi', 72, GOLD), CX, 320, t, 0.3, 0.35)
    pop(L, timg('ROUND TUBE', 'anton', 150, CREAM), CX, 470, t, 1.1)
    q = eo(p(t, 0.2, 0.5))
    if q > 0:
        cy = 950
        d.ellipse((CX - 300, cy - 300, CX + 300, cy + 300), fill=A((70, 48, 36), q), outline=A(CREAM, q * 0.8), width=6)
        d.ellipse((CX - 240, cy - 240, CX + 240, cy + 240), fill=A((40, 28, 20), q))
        m = eio(p(t, 2.4, 1.0))
        n = 2 + 12 * m
        r = 190 - 30 * m
        d.polygon(superellipse(CX, cy, r, n), fill=A(POO_L, q))
        if m > 0.9:
            for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                sparkle(d, CX + sx * r * 0.97, cy + sy * r * 0.97, 30 * eback(clamp(p(t, 3.3 + k * 0.05, 0.3))), 1)
        if t > 2.5:
            place(L, timg('?', 'anton', 220, CREAM), CX, cy, a=clamp((t - 2.5) * 3) * (0.5 + 0.5 * abs(math.sin(G * 3))))
    pop(L, timg('MAKE A SQUARE?', 'anton', 120, RED), CX, 1400, t, 2.45)


def s5(L, d, t, G, T):  # 17.85-21.15 "The secret" 18.2-18.9 / "seems to be" 19.1-19.8 / "inside its gut" 19.8-21.0
    pop(L, timg('THE SECRET', 'anton', 140, CREAM), CX, 340, t, 0.35)
    rise(L, timg('seems to be', 'cardoi', 66, GOLD), CX, 480, t, 1.2, 0.35)
    q = eo(p(t, 0.0, 0.5))
    xr = eo(p(t, 1.9, 0.6))
    if q > 0:
        d.rounded_rectangle((90, 640, 950, 1260), radius=22, fill=A((28, 36, 44), q * (0.35 + 0.5 * xr)), outline=A(GOLD, q * 0.6), width=3)
        wombat(d, CX - 40, 1190, 1.95, q * (1 - 0.6 * xr), G * 0.3, fx=1, walk=0.0)
        if xr > 0:
            wombat(d, CX - 40, 1190, 1.95, xr * 0.35, G * 0.3, fx=1, walk=0.0, col=(70, 96, 110), xray=xr)
    pop(L, timg('INSIDE ITS GUT.', 'anton', 120, RED), CX, 1400, t, 1.95)


def ring(d, cx, cy, Rr, a, G, sq=0.0, phase=0.0, hi_stiff=0.0, hi_str=0.0):
    """intestine cross-section: 4 quarter arcs, stiff (solid red) at top/bottom, stretchy (gold springs) at the sides.
    sq = squeeze amount 0..1; stiff and stretchy parts move with different timing."""
    w = 56
    for k in range(4):
        a0 = -135 + 90 * k  # quarter arcs centred on top(-90), right(0), bottom(90), left(180)
        stiff = (k % 2 == 0)
        if stiff:
            rr = Rr - 30 * sq * (0.5 + 0.5 * math.sin(phase))
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), a0 + 3, a0 + 87, fill=A(RED, a * (0.85 + 0.15 * hi_stiff)), width=w)
        else:
            rr = Rr - 30 * sq * (0.5 + 0.5 * math.sin(phase + 1.9))
            pts = []
            for j in range(61):
                ang = math.radians(a0 + 3 + 84 * j / 60)
                rad = rr + 18 * math.sin(j * 1.1 + G * (6 if sq > 0 else 1.5))
                pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
            d.line(pts, fill=A(GOLD, a * (0.85 + 0.15 * hi_str)), width=14, joint='curve')
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), a0 + 3, a0 + 87, fill=A(GOLD, a * 0.25), width=w)


def s6(L, d, t, G, T):  # 21.15-25.35 "The end of a wombat's intestine" 21.3-23.0 / "has stiff bands" 23.0-24.0 / "and stretchy bands" 24.1-25.2
    rise(L, timg("The end of a wombat's", 'cardoi', 66, GOLD), CX, 310, t, 0.15, 0.35)
    pop(L, timg('INTESTINE', 'anton', 140, CREAM), CX, 450, t, 1.25)
    q = eo(p(t, 0.2, 0.6))
    if q > 0:
        cy = 930
        # tube side view tapering into the cross-section
        ring(d, CX, cy, 260 * (0.6 + 0.4 * q), q, G, hi_stiff=p(t, 2.0, 0.3), hi_str=p(t, 3.0, 0.3))
        d.ellipse((CX - 150, cy - 150, CX + 150, cy + 150), fill=A(POO_L, q * 0.9))
        if t > 1.9:
            qa = eo(p(t, 1.9, 0.35))
            d.line([(CX - 60, cy + 285), (CX - 230, 1285)], fill=A(RED, qa), width=4)
        if t > 3.0:
            qa = eo(p(t, 3.0, 0.35))
            d.line([(CX + 285, cy + 40), (CX + 200, 1285)], fill=A(GOLD, qa), width=4)
    pop(L, timg('STIFF', 'anton', 100, RED), CX - 230, 1340, t, 2.0)
    pop(L, timg('STRETCHY', 'anton', 100, GOLD), CX + 170, 1340, t, 3.0)
    rise(L, timg('bands', 'cardoi', 54, CREAM), CX, 1440, t, 3.3, 0.3)


def s7(L, d, t, G, T):  # 25.35-32.2 "As the poop dries" 25.6-26.7 / "and gets squeezed" 26.8-27.6 / "those bands push differently" 27.9-29.5 / "pressing flat sides" 29.8-31.0 / "and corners" 31.2-32.0
    cy = 930
    # top captions swap
    a1 = fade(t, 2.35, 0.25)
    if a1 > 0:
        L1 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        pop(L1, timg('DRIES', 'anton', 120, WATER), CX - 210, 380, t, 0.85)
        pop(L1, timg('+ SQUEEZED', 'anton', 120, CREAM), CX + 120, 380, t, 1.45)
        if a1 < 1: L1.putalpha(L1.getchannel('A').point(lambda v: int(v * a1)))
        L.alpha_composite(L1)
    pop(L, timg('BANDS PUSH', 'anton', 110, CREAM), CX, 330, t, 2.55)
    pop(L, timg('DIFFERENTLY', 'anton', 110, GOLD), CX, 460, t, 3.55)
    sq = eo(p(t, 1.45, 0.5))
    ph = G * 7
    ring(d, CX, cy, 260, 1.0, G, sq=sq, phase=ph, hi_stiff=0.5 + 0.5 * math.sin(ph) if t > 2.55 else 0,
         hi_str=0.5 + 0.5 * math.sin(ph + 1.9) if t > 2.55 else 0)
    # blob: round + wet -> square + dry
    m = eio(p(t, 2.6, 3.4))
    n = 2 + 12 * m
    r = 165 - 30 * eio(p(t, 0.25, 2.0)) - 8 * sq * (0.5 + 0.5 * math.sin(ph))
    dry = eio(p(t, 0.25, 2.5))
    col = tuple(int(c0 + (c1 - c0) * dry) for c0, c1 in zip((96, 70, 50), POO_L))
    d.polygon(superellipse(CX, cy, r, n), fill=A(col, 1))
    if dry < 1:
        d.polygon(superellipse(CX - r * 0.3, cy - r * 0.35, r * 0.25, 2), fill=A(WATER, 0.5 * (1 - dry)))
    # droplets leaving
    if 0.2 < t < 2.8:
        for k in range(10):
            life = ((t - 0.2) * 0.9 + k * 0.1) % 1
            ang = k * 2 * math.pi / 10 + 0.3
            rad = 120 + life * 330
            dx, dy = CX + rad * math.cos(ang), cy + rad * math.sin(ang)
            aa = math.sin(math.pi * life) * (1 - p(t, 2.2, 0.6))
            d.polygon([(dx, dy - 22), (dx + 12, dy), (dx, dy + 12), (dx - 12, dy)], fill=A(WATER, aa))
    # flat sides highlight, then corners
    if t > 4.45:
        qa = eo(p(t, 4.45, 0.4))
        for sx, sy, ex, ey in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            d.line([(CX + sx * r * 0.82, cy + sy * r * 0.99), (CX + ex * r * 0.82, cy + ey * r * 0.99)] if sy == ey else
                   [(CX + sx * r * 0.99, cy + sy * r * 0.82), (CX + ex * r * 0.99, cy + ey * r * 0.82)], fill=A(CREAM, qa), width=8)
    if t > 5.85:
        for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            sparkle(d, CX + sx * r, cy + sy * r, 40 * eback(clamp(p(t, 5.85 + k * 0.06, 0.3))), 1)
    pop(L, timg('FLAT SIDES', 'anton', 110, CREAM), CX, 1350, t, 4.45)
    pop(L, timg('+ CORNERS', 'anton', 110, RED), CX, 1475, t, 5.85)


def s8(L, d, t, G, T):  # 32.2-36.15 "And it's slow" 32.4-33.2 / "a meal can take" 33.5-34.2 / "up to two weeks" 34.2-35.1 / "to pass through" 35.2-36.0
    rise(L, timg("And it's", 'cardoi', 70, GOLD), CX - 220, 340, t, 0.2, 0.35)
    pop(L, timg('SLOW.', 'anton', 160, RED), CX + 130, 330, t, 0.5)
    # calendar 2 x 7
    q = eo(p(t, 0.9, 0.5))
    if q > 0:
        x0, y0, cw, ch = CX - 3.5 * 112, 560, 112, 120
        d.rounded_rectangle((x0 - 14, y0 - 70, x0 + 7 * cw + 14, y0 + 2 * ch + 14), radius=16, fill=A((34, 25, 18), q), outline=A(GOLD, q * 0.8), width=3)
        d.rectangle((x0 - 14, y0 - 70, x0 + 7 * cw + 14, y0 - 14), fill=A(RED, q * 0.85))
        place(L, timg('DAYS', 'cardob', 34, CREAM, track=8), CX, y0 - 42, a=q)
        nd = int(14 * clamp((t - 1.3) / 2.0))
        for i in range(14):
            r_, c_ = divmod(i, 7)
            cx_, cy_ = x0 + c_ * cw + cw / 2, y0 + r_ * ch + ch / 2
            d.rectangle((cx_ - cw / 2 + 4, cy_ - ch / 2 + 4, cx_ + cw / 2 - 4, cy_ + ch / 2 - 4), outline=A(DIM, q), width=2)
            place(L, timg(str(i + 1), 'cardob', 34, DIM), cx_ - 30, cy_ - 34, a=q)
            if i < nd:
                cross(d, cx_ + 8, cy_ + 10, 0.9, 1, RED)
    # winding gut line with a leaf crawling along
    lq = eo(p(t, 1.0, 0.5))
    if lq > 0:
        pts = [(140 + 760 * u, 1130 + 70 * math.sin(u * 2 * math.pi * 2.5)) for u in [k / 120 for k in range(121)]]
        d.line(pts, fill=A(CREAM, lq * 0.5), width=26, joint='curve')
        u = clamp((t - 1.3) / 2.5)
        i = int(u * 120)
        lx, ly = pts[i]
        nx, ny = pts[min(120, i + 1)]
        leaf(d, lx, ly, 1.0, lq, math.atan2(ny - ly, nx - lx))
    pop(L, timg('UP TO 2 WEEKS', 'anton', 120, CREAM), CX, 1350, t, 2.0)
    rise(L, timg('for one meal to pass through', 'cardoi', 54, GOLD), CX, 1460, t, 3.0, 0.3)


def s9(L, d, t, G, T):  # 36.15-37.6 "But why" 36.3-36.7 / "cubes?" 36.7-37.5
    rise(L, timg('But', 'cardoi', 80, GOLD), CX, 420, t, 0.1, 0.3)
    pop(L, timg('WHY', 'anton', 260, CREAM), CX, 620, t, 0.2)
    pop(L, timg('CUBES?', 'anton', 210, RED), CX, 860, t, 0.6)
    q = eo(p(t, 0.3, 0.4))
    if q > 0:
        bounce = abs(math.sin(G * 5)) * 60
        cube(d, CX, 1230 - bounce, 110, q, outline=True)


def s10(L, d, t, G, T):  # 37.6-44.25 "Wombats leave them on rocks and logs" 37.8-39.8 / "as smelly messages" 40.0-41.0 / "to other wombats" 41.1-41.9 / "and flat sides don't roll away" 42.2-44.1
    base = 1180
    # top captions: first set fades out at 40.0
    a1 = 1 - eo(p(t, 2.3, 0.25))
    if a1 > 0:
        L1 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        pop(L1, timg('ON ROCKS', 'anton', 120, CREAM), CX - 170, 340, t, 1.2)
        pop(L1, timg('& LOGS', 'anton', 120, GOLD), CX + 230, 340, t, 1.8)
        if a1 < 1: L1.putalpha(L1.getchannel('A').point(lambda v: int(v * a1)))
        L.alpha_composite(L1)
    pop(L, timg('SMELLY MESSAGES', 'anton', 110, CREAM), CX, 340, t, 2.4)
    rise(L, timg('to other wombats', 'cardoi', 60, GOLD), CX, 455, t, 3.5, 0.3)
    q = eo(p(t, 0.0, 0.5))
    d.line([(90, base), (990, base)], fill=A(DIM, q * 0.6), width=3)
    rock(d, 300, base, q)
    log(d, 740, base - 95, q, L=260)
    # cubes stack on the rock (flat top at ~base-172) and on the log (top at base-190)
    rtop, ltop = base - 172, base - 190
    for k, (cx_, cy_, st) in enumerate(((250, rtop - 34, 1.2), (318, rtop - 34, 1.35), (284, rtop - 34 - 60, 1.5),
                                         (700, ltop - 34, 1.75), (766, ltop - 34, 1.9))):
        qq = p(t, st, 0.3)
        if qq <= 0: continue
        y = cy_ - 260 * (1 - qq * qq)
        cube(d, cx_, y, 38, 1.0, outline=True)
    # scent waves
    if t > 2.4:
        sa = eo(p(t, 2.4, 0.4))
        for k, (sx, top) in enumerate(((284, rtop - 140), (733, ltop - 90))):
            for j in range(3):
                ph = (G * 0.8 + j / 3) % 1
                pts = [(sx + (j - 1) * 34 + 14 * math.sin(yy * 0.05 + G * 4 + j), top - 20 - yy) for yy in range(0, 130, 6)]
                d.line(pts, fill=A(GREEN, sa * 0.8 * math.sin(math.pi * ph) + 0.2 * sa), width=6, joint='curve')
    # ball rolls off the log end; cubes stay
    if t > 4.5:
        bq = clamp((t - 4.5) * 4)
        u = clamp((t - 4.75) / 0.8)
        r = 30
        if u < 0.4:
            bx = 800 + 70 * (u / 0.4) ** 1.5
            by = ltop - r
        else:
            v = (u - 0.4) / 0.6
            bx = 870 + 50 * v
            by = ltop - r + (base - ltop) * v * v
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=A(POO_L, bq))
        d.ellipse((bx - r * 0.5, by - r * 0.6, bx - r * 0.05, by - r * 0.15), fill=A(POO_T, bq))
        if u >= 1:
            cross(d, 968, base - 140, 1.0, clamp((t - 5.55) * 4), RED)
            check(d, 733, ltop - 150, 1.2, clamp((t - 5.65) * 4), GREEN)
            check(d, 284, rtop - 170, 1.2, clamp((t - 5.75) * 4), GREEN)
    pop(L, timg("FLAT SIDES DON'T", 'anton', 100, CREAM), CX, 1370, t, 4.7)
    pop(L, timg('ROLL AWAY.', 'anton', 120, RED), CX, 1485, t, 5.6)


def medal(d, cx, cy, s, a, G):
    # ribbon
    d.polygon([(cx - 110 * s, cy - 330 * s), (cx - 30 * s, cy - 330 * s), (cx + 40 * s, cy - 120 * s), (cx - 40 * s, cy - 110 * s)], fill=A(RED, a))
    d.polygon([(cx + 110 * s, cy - 330 * s), (cx + 30 * s, cy - 330 * s), (cx - 40 * s, cy - 120 * s), (cx + 40 * s, cy - 110 * s)], fill=A((170, 48, 36), a))
    d.ellipse((cx - 170 * s, cy - 170 * s, cx + 170 * s, cy + 170 * s), fill=A(GOLD, a))
    d.ellipse((cx - 140 * s, cy - 140 * s, cx + 140 * s, cy + 140 * s), outline=A((180, 140, 70), a), width=max(2, int(8 * s)))
    # laurel
    for side in (-1, 1):
        for k in range(7):
            ang = math.radians(110 + k * 18) if side < 0 else math.radians(70 - k * 18)
            lx, ly = cx + math.cos(ang) * 205 * s, cy + math.sin(ang) * 205 * s
            leaf(d, lx, ly, 0.75 * s, a, ang + math.pi / 2 * side)
    cube(d, cx, cy + 6 * s, 70 * s, a)
    gl = (G * 0.6) % 1
    sparkle(d, cx - 110 * s + 220 * s * gl, cy - 100 * s + 200 * s * gl, 26 * s * math.sin(math.pi * gl), a, CREAM)


def s11(L, d, t, G, T):  # 44.25-47.0 "That study won an" 44.4-45.6 / "Ig Nobel Prize" 45.6-46.9
    rise(L, timg('That study won an', 'cardoi', 70, GOLD), CX, 330, t, 0.15, 0.35)
    q = eback(clamp(p(t, 0.3, 0.6)))
    if q > 0:
        medal(d, CX, 900, 1.15 * q, clamp(p(t, 0.3, 0.3)), G)
    pop(L, timg('IG NOBEL PRIZE', 'anton', 130, RED), CX, 1330, t, 1.35)
    rise(L, block('(2019, physics: research that makes you laugh, then think)', 'cardoi', 44, CREAM, 760), CX, 1465, t, 1.9, 0.35)


def s12(L, d, t, G, T):  # 47.0-end "Follow" 47.2-47.6 / "for a fact that sounds made up" 47.6-49.3 / "every day" 49.8-50.4
    pop(L, timg('FOLLOW', 'anton', 180, CREAM), CX, 420, t, 0.15)
    rise(L, timg('for a fact that', 'cardoi', 66, GOLD), CX, 575, t, 0.6, 0.4)
    rise(L, timg('sounds made up,', 'cardoi', 66, GOLD), CX, 660, t, 1.4, 0.4)
    pop(L, timg('EVERY DAY.', 'anton', 140, RED), CX, 810, t, 2.75)
    base = 1300
    q = eo(p(t, 0.1, 0.6))
    d.line([(90, base), (990, base)], fill=A(DIM, q * 0.6), width=3)
    wx = 1250 - 900 * clamp(t / 4.2)
    wombat(d, wx, base, 0.8, q, G, fx=-1, walk=1.0)
    # it leaves a little trail of cubes
    for k, drop_x in enumerate((760, 560, 360)):
        if wx < drop_x - 150:
            cube(d, drop_x, base - 30, 30, 1.0, outline=True)


CUTS = [0.0, 4.1, 8.35, 14.05, 17.85, 21.15, 25.35, 32.2, 36.15, 37.6, 44.25, 47.0, 51.2]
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
