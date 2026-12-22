"""Bolas spider: catches moths with a sticky silk 'lasso' (23:00 slot, 2026-12-22, animal-facts channel).
Devices: a NIGHT SKY (moon + twinkling stars) with a shape-drawn spider hanging from a branch and swinging a glowing
glue ball like a PENDULUM; a FIELD-GUIDE SPECIMEN TAG; an orb WEB drawn line by line then stamped NO WEB; a labelled
CALLOUT DIAGRAM with a MAGNIFIER inset on the glue ball; a PERFUME BOTTLE spraying a scent cloud; a wavy SCENT TRAIL
that male moths fly along into the glue + STUCK stamp; a NIGHT TIMELINE (8 PM - 4 AM) with two scent bars, one ending
near 11 PM; an HOURGLASS (~30 min) + the ball shrinking into the spider and a fresh one growing; a two-panel
'SPOT THE SPIDER' leaf card; question card; CTA with the swinging spider.
Usage: python3 ep_2026_12_22_bolas_spider.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-22-2300')
os.makedirs(R.HERE, exist_ok=True)

BODY = (150, 110, 72)
BODY_D = (104, 74, 46)
BODY_L = (196, 156, 108)
LEG = (120, 88, 58)
SILK = (226, 222, 210)
GLUE = (246, 214, 120)
MOTH = (176, 150, 112)
MOTH_D = (120, 100, 74)
MOTH_B = (120, 140, 176)
MOTH_BD = (78, 94, 126)
BRANCH = (88, 62, 40)
LEAF = (64, 104, 58)
LEAF_D = (44, 76, 40)
MOON = (240, 228, 190)
GLASS = (150, 190, 200)
SAND = (222, 186, 120)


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
def stamp_img(text, col=RED, size=84, ang=-8):
    b = timg(text, 'anton', size, col, shadow=False)
    w, h = b.width + 50, b.height + 30
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((4, 4, w - 4, h - 4), radius=14, outline=col + (255,), width=7)
    im.alpha_composite(b, ((w - b.width) // 2, (h - b.height) // 2))
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)


# ---------- props ----------
STARS = [((i * 197) % 960 + 60, (i * 131) % 1500 + 90, 2 + (i % 3)) for i in range(46)]


def sky(d, G, a, moon=(840, 300), mr=70):
    if a <= 0: return
    for k, (x, y, r) in enumerate(STARS):
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(G * 2.1 + k * 1.7))
        E(d, x, y, r, r, A(CREAM, a * tw * 0.7))
    for k in range(4, 0, -1):
        E(d, moon[0], moon[1], mr + k * 14, mr + k * 14, A(MOON, a * 0.04 * (5 - k)))
    E(d, moon[0], moon[1], mr, mr, A(MOON, a))
    E(d, moon[0] - mr * 0.3, moon[1] - mr * 0.2, mr * 0.18, mr * 0.15, A((214, 200, 160), a))
    E(d, moon[0] + mr * 0.25, moon[1] + mr * 0.3, mr * 0.12, mr * 0.1, A((214, 200, 160), a))


def branch(d, x0, x1, y, a, w=26):
    if a <= 0: return
    d.line([(x0, y + 10), (x1, y - 10)], fill=A(BRANCH, a), width=w)
    for bx, by, ang in ((x0 + (x1 - x0) * 0.3, y + 4, -0.8), (x0 + (x1 - x0) * 0.75, y - 6, -0.6)):
        d.line([(bx, by), (bx + 70 * math.cos(ang), by + 70 * math.sin(ang))], fill=A(BRANCH, a), width=w // 2)
        E(d, bx + 80 * math.cos(ang), by + 80 * math.sin(ang), 34, 16, A(LEAF, a))


def spider(d, x, y, s, a, reach=None):
    """x,y = centre of abdomen. reach = (rx, ry) point the raised front leg holds."""
    if a <= 0: return
    cx, cy = x, y - 62 * s  # cephalothorax above abdomen (hangs head-up)
    legs = [(-1, -0.95, 1.0), (-1, -0.35, 0.95), (-1, 0.25, 0.9), (-1, 0.8, 0.85),
            (1, -0.95, 1.0), (1, -0.35, 0.95), (1, 0.25, 0.9), (1, 0.8, 0.85)]
    for k, (sd, ang, ln) in enumerate(legs):
        if reach is not None and k == 0:
            continue
        a0 = ang
        kx = cx + sd * 60 * s * math.cos(a0 * 0.6); ky = cy + 44 * s * math.sin(a0) - 26 * s
        fx = cx + sd * 98 * s * ln; fy = cy + 70 * s * math.sin(a0) + 20 * s
        d.line([(cx, cy), (kx, ky), (fx, fy)], fill=A(LEG, a), width=max(2, int(8 * s)), joint='curve')
    if reach is not None:
        rx, ry = reach
        kx = cx - 70 * s; ky = cy - 30 * s
        d.line([(cx, cy), (kx, ky), (rx, ry)], fill=A(LEG, a), width=max(2, int(8 * s)), joint='curve')
    E(d, x, y, 58 * s, 64 * s, A(BODY, a))
    E(d, x - 18 * s, y - 16 * s, 24 * s, 28 * s, A(BODY_L, a))
    for hx in (-30, 30):  # the two 'horns' of Mastophora
        E(d, x + hx * s, y - 50 * s, 13 * s, 13 * s, A(BODY_L, a))
    E(d, x + 12 * s, y + 22 * s, 16 * s, 12 * s, A(BODY_D, a))
    E(d, cx, cy, 30 * s, 26 * s, A(BODY_D, a))
    for ex in (-9, 9):
        E(d, cx + ex * s, cy - 10 * s, 4 * s, 4 * s, A(INK, a))


def glue(d, x, y, r, a, glow=True):
    if a <= 0 or r <= 0.5: return
    if glow:
        for k in range(3, 0, -1):
            E(d, x, y, r + k * r * 0.45, r + k * r * 0.45, A(GLUE, a * 0.07 * (4 - k)))
    E(d, x, y, r, r, A(GLUE, a))
    E(d, x - r * 0.35, y - r * 0.35, r * 0.3, r * 0.3, A((255, 246, 210), a))


def pend(G, rate=1.4, amp=0.55): return amp * math.sin(G * rate)


def bolas_rig(d, x, y, s, a, G, swing=True, line=260, ball=18, rate=1.4, amp=0.5, phase=None):
    """spider hanging at (x,y) from a thread above; returns glue ball position."""
    th = pend(G, rate, amp) if swing else 0.0
    if phase is not None: th = phase
    hx, hy = x - 70 * s, y - 92 * s   # raised front-leg tip
    bx = hx + math.sin(th) * line * s
    by = hy + math.cos(th) * line * s
    d.line([(hx, hy), (bx, by)], fill=A(SILK, a * 0.9), width=max(2, int(3 * s)))
    spider(d, x, y, s, a, reach=(hx, hy))
    glue(d, bx, by, ball * s, a)
    return bx, by


def moth(d, x, y, s, a, G, col=MOTH, dcol=MOTH_D, flap=True, ang=0.0):
    if a <= 0: return
    f = 0.55 + 0.45 * abs(math.sin(G * 14)) if flap else 1.0
    ca, sa = math.cos(ang), math.sin(ang)
    def T(u, v): return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    for sd in (-1, 1):
        d.polygon([T(0, -8), T(sd * 70 * f, -46), T(sd * 62 * f, 10), T(0, 6)], fill=A(col, a))
        d.polygon([T(0, 4), T(sd * 46 * f, 20), T(sd * 30 * f, 44), T(0, 18)], fill=A(dcol, a))
        d.line([T(0, -18), T(sd * 18, -44)], fill=A(dcol, a), width=max(1, int(3 * s)))
    d.line([T(0, -20), T(0, 30)], fill=A(dcol, a), width=max(2, int(14 * s)))


def bottle(d, x, y, s, a, spray=0.0, t=0.0):
    if a <= 0: return
    d.rounded_rectangle((x - 80 * s, y - 70 * s, x + 80 * s, y + 120 * s), radius=int(34 * s), fill=A(GLASS, a * 0.55), outline=A(CREAM, a), width=max(2, int(5 * s)))
    d.rounded_rectangle((x - 66 * s, y - 10 * s, x + 66 * s, y + 106 * s), radius=int(26 * s), fill=A((214, 120, 150), a * 0.8))
    d.rectangle((x - 26 * s, y - 104 * s, x + 26 * s, y - 70 * s), fill=A(GOLD, a))
    d.rounded_rectangle((x - 34 * s, y - 150 * s, x + 34 * s, y - 104 * s), radius=int(10 * s), fill=A(DIM, a))
    d.line([(x + 34 * s, y - 128 * s), (x + 54 * s, y - 128 * s)], fill=A(DIM, a), width=max(2, int(10 * s)))
    if spray > 0:
        for k in range(16):
            ph = ((t * 0.9 + k / 16) % 1)
            px = x + 60 * s + ph * 380 * s
            py = y - 128 * s + math.sin(k * 2.3 + t * 3) * ph * 120 * s
            r = (6 + ph * 22) * s
            E(d, px, py, r, r, A((236, 170, 196), spray * (1 - ph) * 0.6))


def hourglass(d, x, y, s, a, frac, flip=0.0):
    if a <= 0: return
    w, h = 110 * s, 170 * s
    d.rectangle((x - w - 16 * s, y - h - 22 * s, x + w + 16 * s, y - h), fill=A(BRANCH, a))
    d.rectangle((x - w - 16 * s, y + h, x + w + 16 * s, y + h + 22 * s), fill=A(BRANCH, a))
    top = [(x - w, y - h), (x + w, y - h), (x + 10 * s, y - 8 * s), (x - 10 * s, y - 8 * s)]
    bot = [(x - 10 * s, y + 8 * s), (x + 10 * s, y + 8 * s), (x + w, y + h), (x - w, y + h)]
    # sand: top shrinks, bottom grows
    ft = 1 - frac
    if ft > 0.02:
        yy = y - 8 * s - (h - 8 * s) * ft * 0.85
        ww = 10 * s + (w - 10 * s) * (y - 8 * s - yy) / (h - 8 * s)
        d.polygon([(x - ww, yy), (x + ww, yy), (x + 10 * s, y - 8 * s), (x - 10 * s, y - 8 * s)], fill=A(SAND, a))
    if frac > 0.02:
        hh = (h - 8 * s) * frac * 0.85
        d.polygon([(x - w * frac ** 0.5 * 0.95, y + h), (x, y + h - hh), (x + w * frac ** 0.5 * 0.95, y + h)], fill=A(SAND, a))
    if 0.02 < frac < 0.98:
        d.line([(x, y - 8 * s), (x, y + h - (h - 8 * s) * frac * 0.85)], fill=A(SAND, a), width=max(2, int(4 * s)))
    d.polygon(top, outline=A(CREAM, a), width=max(2, int(5 * s)))
    d.polygon(bot, outline=A(CREAM, a), width=max(2, int(5 * s)))


def leaf(d, x, y, s, a):
    if a <= 0: return
    d.polygon([(x - 190 * s, y), (x - 60 * s, y - 120 * s), (x + 120 * s, y - 100 * s), (x + 200 * s, y),
               (x + 120 * s, y + 100 * s), (x - 60 * s, y + 120 * s)], fill=A(LEAF, a))
    d.line([(x - 210 * s, y), (x + 190 * s, y)], fill=A(LEAF_D, a), width=max(2, int(6 * s)))
    for k in range(-2, 3):
        d.line([(x + k * 60 * s, y), (x + k * 60 * s + 50 * s, y - 70 * s)], fill=A(LEAF_D, a), width=max(2, int(4 * s)))
        d.line([(x + k * 60 * s, y), (x + k * 60 * s + 50 * s, y + 70 * s)], fill=A(LEAF_D, a), width=max(2, int(4 * s)))


def blob(d, x, y, s, a, legs=False):
    """day disguise: a lumpy white-brown resting shape; legs=True shows the tucked legs of the spider."""
    if a <= 0: return
    if legs:
        for sd in (-1, 1):
            for k in range(3):
                d.line([(x + sd * 30 * s, y - 20 * s + k * 18 * s), (x + sd * 66 * s, y - 34 * s + k * 26 * s)], fill=A(LEG, a), width=max(2, int(6 * s)))
    E(d, x, y, 62 * s, 54 * s, A((226, 222, 206), a))
    E(d, x + 16 * s, y + 14 * s, 34 * s, 26 * s, A((150, 120, 90), a))
    E(d, x - 22 * s, y - 18 * s, 18 * s, 14 * s, A((246, 244, 234), a))
    E(d, x + 30 * s, y - 24 * s, 10 * s, 9 * s, A((120, 96, 70), a))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.0 "This spider can" 0.2-1.0 / "catch moths" 1.0-1.7 / "with a sticky lasso" 1.7-2.8
    q = eo(p(t, 0.0, 0.3))
    sky(d, G, q, moon=(870, 1020), mr=55)
    branch(d, 120, 960, 720, q)
    bx, by = bolas_rig(d, 560, 880, 1.25, q, G, rate=2.2, amp=0.6, ball=24)
    ma = eo(p(t, 1.0, 0.4))
    moth(d, lerp(1000, 760, eo(p(t, 1.0, 1.6))), 1250 + 40 * math.sin(G * 3), 1.1, ma, G)
    show(L, timg('THIS SPIDER CAN', 'anton', 92, CREAM), CX, 300, t, 0.15, kind='pop')
    show(L, timg('CATCH MOTHS', 'anton', 140, GOLD), CX, 440, t, 1.0, kind='pop')
    show(L, timg('WITH A STICKY LASSO', 'anton', 96, RED), CX, 1440, t, 1.8, kind='pop')


def s2(L, d, t, G, T):  # 3.0-4.95 "Meet the" 0.3-0.7 / "bolas spider" 0.7-1.7
    q = eo(p(t, 0.0, 0.35))
    sky(d, G, q * 0.5)
    tg = eo(p(t, 0.1, 0.45))
    if tg > 0:  # field-guide specimen tag
        x0, y0, x1, y1 = 170, 560, 870, 1340
        d.rounded_rectangle((x0, y0, x1, y1), radius=24, fill=A((222, 206, 170), tg), outline=A(GOLD, tg), width=8)
        E(d, x0 + 60, y0 + 60, 18, 18, A(INK, tg))
        d.line([(x0 + 60, y0 + 60), (x0 - 10, y0 - 120)], fill=A(SILK, tg), width=4)
        d.line([(x0 + 40, y1 - 150), (x1 - 40, y1 - 150)], fill=A(DIM, tg), width=3)
        spider(d, CX, 990, 2.0, tg)
        place(L, timg('FIELD GUIDE', 'cardob', 40, (90, 70, 50), track=6, shadow=False), CX + 140, y0 + 60, a=tg)
    show(L, timg('MEET THE', 'cardoi', 70, CREAM), CX, 330, t, 0.3)
    show(L, timg('BOLAS SPIDER', 'anton', 130, GOLD), CX, 450, t, 0.7, kind='pop')
    show(L, timg('Mastophora & relatives', 'cardoi', 46, (90, 70, 50), shadow=False), CX, 1235, t, 0.9)
    show(L, chip('HUNTING FEMALE: 1-2 CM', GOLD, 40), CX, 1440, t, 1.1, kind='pop')


def web(d, cx, cy, r, a, q):
    n = 12
    for k in range(n):
        if k / n > q * 1.6: break
        an = k * 2 * math.pi / n
        d.line([(cx, cy), (cx + r * math.cos(an), cy + r * math.sin(an))], fill=A(SILK, a * 0.8), width=3)
    rings = int(clamp(q * 1.3 - 0.3) * 9)
    for j in range(1, rings + 1):
        rr = r * j / 9.5
        pts = [(cx + rr * math.cos(k * 2 * math.pi / n), cy + rr * math.sin(k * 2 * math.pi / n)) for k in range(n + 1)]
        d.line(pts, fill=A(SILK, a * 0.6), width=2)


def s3(L, d, t, G, T):  # 4.95-6.5 "It doesn't" 0.25-0.55 / "build a web" 0.55-1.45
    q = eo(p(t, 0.0, 0.3))
    web(d, CX, 930, 340, q, p(t, 0.05, 1.0))
    show(L, timg("IT DOESN'T BUILD", 'anton', 96, CREAM), CX, 340, t, 0.2, kind='pop')
    show(L, timg('A WEB', 'anton', 150, GOLD), CX, 480, t, 0.6, kind='pop')
    if t > 0.85:
        xa = eo(p(t, 0.85, 0.25))
        d.line([(CX - 300 * xa, 630), (CX + 300 * xa, 1230)], fill=A(RED, 1), width=26)
        d.line([(CX + 300 * xa, 630), (CX - 300 * xa, 1230)], fill=A(RED, 1), width=26)
    show(L, stamp_img('NO WEB', RED, 96, -6), CX, 1400, t, 0.95, kind='pop')


def callout(L, d, a, x0, y0, x1, y1, text, col=CREAM, size=50, side='r'):
    if a <= 0: return
    d.line([(x0, y0), (x1, y1)], fill=A(col, a), width=4)
    E(d, x0, y0, 9, 9, A(col, a))
    im = timg(text, 'anton', size, col)
    place(L, im, x1 + (im.width / 2 - 10) * (1 if side == 'r' else -1), y1, a=a)


def s4(L, d, t, G, T):  # 6.5-12.45 "Instead" 0.1-0.7 / "hangs from one thread" 0.9-2.2 / "swings a silk line" 2.4-3.7 / "tiny ball of glue" 3.9-5.1
    q = eo(p(t, 0.0, 0.35))
    sky(d, G, q * 0.45, moon=(900, 300), mr=50)
    branch(d, 60, 1000, 560, q)
    show(L, timg('INSTEAD:', 'anton', 96, CREAM), CX, 300, t, 0.1, kind='pop')
    ta = eo(p(t, 0.9, 0.5))
    sx, sy = 420, 860
    if ta > 0:  # single trapeze thread
        d.line([(sx - 60, 566), (sx - 60, lerp(566, sy - 70, ta))], fill=A(SILK, 1), width=4)
    sa = eo(p(t, 0.9, 0.4))
    sw = eo(p(t, 2.4, 0.6))
    bx, by = sx - 80, sy - 106
    if sa > 0:
        if sw > 0:
            bx, by = bolas_rig(d, sx, sy, 1.15, sa, G, line=300 * sw + 10, ball=16 * eo(p(t, 3.9, 0.4)) + 0.1, rate=1.6, amp=0.45 * sw)
        else:
            spider(d, sx, sy, 1.15, sa)
            bx, by = sx - 80, sy - 106
    callout(L, d, eo(p(t, 1.3, 0.35)), sx - 60, 640, 640, 680, '1 THREAD', GOLD)
    callout(L, d, eo(p(t, 3.0, 0.35)), lerp(sx - 80, bx, 0.6), lerp(sy - 106, by, 0.6), 720, 980, 'SILK LINE', CREAM)
    ga = eo(p(t, 3.9, 0.4))
    if ga > 0:  # magnifier inset on the glue ball
        mx, my = 760, 1290
        d.line([(bx, by), (mx - 120, my - 80)], fill=A(GOLD, ga * 0.8), width=3)
        E(d, mx, my, 150, 150, A((34, 26, 20), ga))
        d.ellipse((mx - 150, my - 150, mx + 150, my + 150), outline=A(GOLD, ga), width=10)
        d.line([(mx + 106, my + 106), (mx + 180, my + 180)], fill=A(GOLD, ga), width=22)
        glue(d, mx, my, 70, ga)
        for k in range(6):  # folded fibre hinted inside
            an = k * 1.05 + G
            d.arc((mx - 40, my - 40, mx + 40, my + 40), math.degrees(an), math.degrees(an) + 40, fill=A((214, 170, 80), ga), width=3)
    show(L, timg('BALL OF GLUE', 'anton', 72, GOLD), 330, 1290, t, 4.1, kind='pop')
    show(L, timg('about 2.5 mm', 'cardoi', 48, CREAM), 330, 1375, t, 4.5)


def s5(L, d, t, G, T):  # 12.45-16.0 "It gives off" 0.35-0.95 / "a perfume" 0.95-1.55 / "that smells like" 1.55-2.35 / "a female moth" 2.35-3.45
    q = eo(p(t, 0.0, 0.35))
    show(L, timg('IT GIVES OFF A', 'anton', 92, CREAM), CX, 300, t, 0.3, kind='pop')
    show(L, timg('PERFUME', 'anton', 160, GOLD), CX, 450, t, 0.95, kind='pop')
    bottle(d, 300, 930, 1.5, q, spray=eo(p(t, 1.0, 0.4)), t=t)
    ma = eo(p(t, 2.3, 0.45))
    if ma > 0:
        d.rounded_rectangle((560, 1060, 940, 1380), radius=24, fill=A((40, 32, 26), ma), outline=A(GOLD, ma), width=5)
        moth(d, 750, 1190, 1.4, ma, G, flap=False)
        place(L, timg('FEMALE MOTH', 'anton', 50, CREAM), 750, 1330, a=ma)
    show(L, timg('THAT SMELLS LIKE', 'cardoi', 46, CREAM), 305, 1300, t, 1.6)
    show(L, timg('= HER SCENT', 'anton', 80, RED), 290, 1400, t, 2.6, kind='pop')


def s6(L, d, t, G, T):  # 16.0-19.5 "Male moths" 0.2-1.1 / "follow the scent" 1.1-2.1 / "straight into the glue" 2.2-3.3
    q = eo(p(t, 0.0, 0.35))
    sky(d, G, q * 0.6, moon=(860, 260), mr=55)
    branch(d, 60, 560, 600, q)
    spider(d, 260, 760, 0.9, q, reach=(200, 680))
    bx, by = 360, 1050
    d.line([(200, 680), (bx, by)], fill=A(SILK, q), width=3)
    glue(d, bx, by, 22, q)
    ta = eo(p(t, 1.0, 0.6))
    if ta > 0:  # wavy scent trail from the spider out to the right
        pts = []
        for k in range(60):
            u = k / 59
            if u > ta: break
            pts.append((bx + u * 640, by + 120 * u + 50 * math.sin(u * 14 - G * 3)))
        for k in range(0, len(pts) - 1, 2):
            d.line([pts[k], pts[k + 1]], fill=A((236, 170, 196), 0.75), width=6)
    for j, dl in enumerate((0.2, 0.75, 1.3)):
        u = 1 - eio(p(t, dl, 2.6 - dl * 0.6))
        if t < dl: continue
        mx = bx + u * 640 + 40 * (j - 1) * u
        my = by + 120 * u + 50 * math.sin(u * 14 - G * 3) + 80 * (j - 1) * u
        stuck = u < 0.02
        moth(d, mx + (10 * j if stuck else 0), my + (12 * j - 12 if stuck else 0), 0.8, 1, G, flap=not stuck)
    show(L, timg('MALE MOTHS', 'anton', 120, GOLD), CX, 300, t, 0.2, kind='pop')
    show(L, timg('FOLLOW THE SCENT', 'anton', 84, CREAM), CX, 430, t, 1.1, kind='pop')
    show(L, timg('STRAIGHT INTO THE GLUE', 'anton', 72, CREAM), CX, 1380, t, 2.2, kind='pop')
    show(L, stamp_img('STUCK!', RED, 90, -8), 600, 1200, t, 2.9, kind='pop')


def s7(L, d, t, G, T):  # 19.5-25.5 "One species" 0.2-1.2 / "even changes its perfume" 1.3-2.8 / "late at night" 2.8-3.6 / "to lure a moth that flies later" 3.8-5.8
    show(L, timg('ONE SPECIES EVEN', 'anton', 86, CREAM), CX, 300, t, 0.2, kind='pop')
    show(L, timg('CHANGES ITS PERFUME', 'anton', 92, GOLD), CX, 420, t, 1.4, kind='pop')
    q = eo(p(t, 0.0, 0.4))
    x0, x1, yb = 180, 860, 820
    if q > 0:  # night timeline 8 PM .. 4 AM
        d.rounded_rectangle((x0 - 80, 600, x1 + 80, 1330), radius=26, fill=A((26, 24, 34), q), outline=A(GOLD, q), width=5)
        d.line([(x0, yb), (x1, yb)], fill=A(CREAM, q), width=4)
        for k, lab in enumerate(('8 PM', '10', '12', '2', '4 AM')):
            xx = x0 + k * (x1 - x0) / 4
            d.line([(xx, yb - 14), (xx, yb + 14)], fill=A(CREAM, q), width=4)
            place(L, timg(lab, 'cardob', 40, CREAM), xx, yb - 48, a=q)
        place(L, timg('NIGHT', 'anton', 50, DIM), x0 + 70, 650, a=q)
    def tx(h): return x0 + (h - 20) / 8 * (x1 - x0)  # h in 20..28
    prog = clamp((t - 0.6) / 4.4)
    hnow = 20 + 8 * prog
    if q > 0:
        mxp = tx(hnow)
        E(d, mxp, 690, 24, 24, A(MOON, q))
        E(d, mxp + 10, 684, 20, 20, A((26, 24, 34), q))
        d.line([(mxp, 840), (mxp, 1300)], fill=A(MOON, q * 0.35), width=2)
    a_end = min(hnow, 23.0)
    if q > 0 and hnow > 20.05:  # scent A (early moth) bar ends ~11 PM; scent B bar continues
        d.rounded_rectangle((tx(20), 940, tx(a_end), 990), radius=20, fill=A((236, 170, 196), 1))
        d.rounded_rectangle((tx(20), 1080, tx(hnow), 1130), radius=20, fill=A((150, 170, 236), 1))
        moth(d, tx(20) + 240, 905, 0.45, 1, G, col=MOTH, dcol=MOTH_D)
        place(L, timg('SCENT A', 'anton', 40, (236, 170, 196)), tx(20) + 110, 905, a=1)
        place(L, timg('SCENT B', 'anton', 40, (150, 170, 236)), tx(20) + 110, 1045, a=1)
    if hnow > 23.2:
        ca = eo(p(t, 2.9, 0.4))
        d.line([(tx(23), 900), (tx(23), 1180)], fill=A(RED, ca), width=6)
        place(L, timg('~11 PM', 'anton', 46, RED), tx(23), 1220, a=ca)
        moth(d, tx(26.5), 1020, 0.6, ca, G, col=MOTH_B, dcol=MOTH_BD)
        place(L, timg('LATE MOTH', 'anton', 40, CREAM), tx(26.5), 1270, a=ca)
    show(L, timg('to lure a moth that flies later', 'cardoi', 56, CREAM), CX, 1440, t, 3.8)


def s8(L, d, t, G, T):  # 25.5-31.3 "If nothing comes" 0.2-0.9 / "within about half an hour" 0.9-2.2 / "reportedly eats the glue ball" 2.6-4.4 / "makes a fresh one" 4.7-5.7
    show(L, timg('NO CATCH IN', 'anton', 96, CREAM), CX, 300, t, 0.2, kind='pop')
    show(L, timg('~30 MINUTES?', 'anton', 120, GOLD), CX, 430, t, 1.0, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    fa = q * clamp((2.6 - t) / 0.3)
    hourglass(d, CX, 950, 1.4, fa, clamp((t - 0.6) / 1.8))
    ea = eo(p(t, 2.4, 0.4))
    if ea > 0:
        branch(d, 140, 900, 640, ea)
        d.line([(500, 650), (500, 790)], fill=A(SILK, ea), width=4)
        # ball reels in and shrinks (eaten), then a fresh one grows and drops
        eat = eio(p(t, 2.9, 1.3))
        new = eo(p(t, 4.6, 0.7))
        hx, hy = 500 - 80, 860 - 106
        if new <= 0:
            ln = 280 * (1 - eat) + 6
            r = 22 * (1 - eat)
        else:
            ln = 280 * new + 6
            r = 22 * min(1, new * 1.5)
        th = 0.25 * math.sin(G * 1.6)
        bx, by = hx + math.sin(th) * ln, hy + math.cos(th) * ln
        d.line([(hx, hy), (bx, by)], fill=A(SILK, ea), width=3)
        spider(d, 500, 860, 1.15, ea, reach=(hx, hy))
        glue(d, bx, by, r, ea)
        if 3.4 < t < 4.6:
            for k in range(3):
                E(d, 470 + k * 30, 770 - 20 * math.sin(G * 10 + k), 6, 6, A(GLUE, ea))
    show(L, chip('REPORTEDLY', DIM, 40, CREAM), CX, 1260, t, 2.6, s1=4.5, kind='pop')
    show(L, timg('IT EATS THE GLUE BALL', 'anton', 82, RED), CX, 1360, t, 2.9, s1=4.5, kind='pop')
    show(L, timg('...AND MAKES A FRESH ONE', 'anton', 78, GOLD), CX, 1360, t, 4.7, kind='pop')


def s9(L, d, t, G, T):  # 31.3-34.75 "By day" 0.2-0.8 / "some look just like" 1.0-2.2 / "bird droppings" 2.2-3.0
    show(L, timg('BY DAY', 'anton', 140, GOLD), CX, 320, t, 0.15, kind='pop')
    show(L, timg('SPOT THE SPIDER', 'cardoi', 64, CREAM), CX, 460, t, 0.9)
    for k, cx in enumerate((300, 760)):
        a = eo(p(t, 0.3 + 0.3 * k, 0.4))
        if a <= 0: continue
        d.rounded_rectangle((cx - 210, 600, cx + 210, 1180), radius=24, fill=A((44, 36, 30), a), outline=A(GOLD, a), width=5)
        leaf(d, cx, 890, 0.95, a)
        blob(d, cx + 10, 880, 1.1, a, legs=(k == 1 and t > 2.6))
        place(L, timg('A' if k == 0 else 'B', 'anton', 64, CREAM), cx - 160, 650, a=a)
    show(L, timg('JUST LIKE A BIRD DROPPING', 'anton', 72, CREAM), CX, 1290, t, 1.8, kind='pop')
    show(L, chip('B IS THE SPIDER', GOLD, 40), 760, 1400, t, 2.7, kind='pop')


def s10(L, d, t, G, T):  # 34.75-36.9 "Would you want" 0.45-0.85 / "a lasso" 0.85-1.35 / "like this?" 1.35-1.95
    q = eo(p(t, 0.0, 0.3))
    sky(d, G, q * 0.6, moon=(870, 1020), mr=55)
    show(L, timg('WOULD YOU WANT', 'anton', 100, CREAM), CX, 310, t, 0.3, kind='pop')
    show(L, timg('A LASSO', 'anton', 160, GOLD), CX, 460, t, 0.8, kind='pop')
    show(L, timg('LIKE THIS?', 'anton', 120, RED), CX, 1420, t, 1.3, kind='pop')
    branch(d, 160, 920, 640, q)
    bolas_rig(d, 520, 820, 1.2, q, G, rate=3.0, amp=0.7, line=280)


def s11(L, d, t, G, T):  # 36.9-42.0 "Follow" 0.2 / "for a fact that sounds made up" 0.5-2.5 / "every day" 2.9-3.5
    q = eo(p(t, 0.0, 0.35))
    sky(d, G, q, moon=(820, 1180), mr=70)
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 370, t, 0.15)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 545, t, 0.5, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 705, t, 2.85)
    branch(d, 80, 700, 930, q)
    bolas_rig(d, 400, 1110, 1.05, q, G, rate=1.8, amp=0.5, line=250)
    moth(d, 760 + 30 * math.sin(G * 1.3), 1420 + 30 * math.sin(G * 2.1), 0.8, q, G)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
CUTS = [0.0, 3.0, 4.95, 6.5, 12.45, 16.0, 19.5, 25.5, 31.3, 34.75, 36.9, 42.0]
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
