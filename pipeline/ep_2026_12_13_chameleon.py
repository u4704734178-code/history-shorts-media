"""Chameleon ballistic tongue: 0-60 mph in a hundredth of a second (18:00 slot, 2026-12-13, animal-facts channel).
Devices: a shape-drawn chameleon (casque head, turret eye, curled tail, gripping feet) on a branch firing its club-tipped
tongue at a cricket beside a stopwatch that stops at 0.01 s; a hue-shifting name portrait with a rolling turret eye; a
cut-away "catapult" (bone rod, gold coil spring stretched by red squeezing muscle bands, a stored-energy bar) above a bow
whose string is drawn back in sync, then both let go (spring snaps off the rod, arrow flies); a giant thumb with a tiny
chameleon and a vertical G-gauge with a 0->264 counter; a ruler with body-length brackets the tongue shoots across
(1x, 2x, 2.5x); two pipettes (fast-dripping spit vs a slow honey-like strand) with x400; a balance scale (chameleon vs
cricket, 3 blocks vs 1); a falling thermometer with snow next to two performance bars (shot stays, muscles drop);
a question card with a flicking tongue; CTA with a catch.
Usage: python3 ep_2026_12_13_chameleon.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-13-1800')
os.makedirs(R.HERE, exist_ok=True)

GRN = (112, 168, 86)
GRN_D = (70, 112, 56)
GRN_L = (178, 214, 128)
TONG = (226, 120, 132)
TONG_D = (176, 70, 90)
BARK = (92, 66, 42)
LEAF = (88, 120, 64)
CRICK = (128, 96, 52)
CRICK_D = (82, 60, 32)
SKIN = (222, 182, 146)
SKIN_D = (180, 136, 104)
STEEL = (170, 168, 160)
ICE = (170, 214, 240)
MUC = (200, 226, 150)
SPIT = (190, 220, 245)
OKG = (120, 200, 110)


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
def stamp(text, col, size=64, ang=-8):
    b = timg(text, 'anton', size, col, track=4, shadow=False)
    im = Image.new('RGBA', (b.width + 40, b.height + 20), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((6, 6, im.width - 7, im.height - 7), radius=12, outline=col + (255,), width=6)
    im.alpha_composite(b, (20, 10))
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)


def shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c)


def hue(c, sh):
    """cheap hue drift between green, teal and gold for the colour-change shimmer"""
    g, tl, gd = GRN, (84, 160, 140), (196, 170, 80)
    u = (math.sin(sh) + 1) / 2; w = (math.sin(sh * 0.7 + 1.3) + 1) / 2
    base = tuple(lerp(lerp(g[i], tl[i], u * 0.6), gd[i], w * 0.35) for i in range(3))
    k = sum(c) / max(1, sum(GRN))
    return tuple(int(clamp(v * k, 0, 255)) for v in base)


# ---------- chameleon ----------
MOUTH = (140, 4)


def cham(d, x, y, s, a=1.0, G=0.0, tip=None, eye=None, sh=None, open_=False, flip=False):
    """chameleon facing +x (or -x if flip), body centre (x,y); feet at y+70*s. tip = screen point of tongue tip.
    Returns the mouth point."""
    if a <= 0: return (x, y)
    fx = -1 if flip else 1
    def P(lx, ly): return (x + fx * lx * s, y + ly * s)
    body = GRN if sh is None else hue(GRN, sh)
    dark = shade(body, 0.62); light = tuple(int(lerp(v, 235, 0.35)) for v in body)
    # tail: spiral
    cxs, cys = -168, 46
    pts = []
    for k in range(46):
        u = k / 45
        th = math.radians(-55 - u * 560)
        r = 52 * (1 - u) + 9
        pts.append((cxs + r * math.cos(th), cys + r * math.sin(th)))
    pts = [(-112, -2), (-128, 0)] + pts
    for k in range(len(pts) - 1):
        wd = max(2, int((24 - 18 * k / len(pts)) * s))
        d.line([P(*pts[k]), P(*pts[k + 1])], fill=A(body, a), width=wd)
    # legs (behind body)
    for (hx, hy), (kx, ky), (fx_, fy) in (((-66, 20), (-92, 48), (-74, 70)), ((44, 18), (66, 48), (80, 70))):
        d.line([P(hx, hy), P(kx, ky), P(fx_, fy)], fill=A(dark, a), width=max(3, int(17 * s)), joint='curve')
        d.line([P(fx_ - 14, fy + 2), P(fx_ + 14, fy + 2)], fill=A(dark, a), width=max(2, int(9 * s)))
    # body
    d.ellipse((*P(-118, -58), *P(78, 44)) if not flip else (P(78, -58)[0], P(78, -58)[1], P(-118, 44)[0], P(-118, 44)[1]), fill=A(body, a))
    # crest along the back
    for k in range(9):
        u = k / 8
        bx = lerp(-100, 50, u)
        by = -52 * math.sqrt(max(0, 1 - ((bx + 20) / 98) ** 2)) - 6
        d.polygon([P(bx - 8, by + 4), P(bx, by - 12), P(bx + 8, by + 4)], fill=A(dark, a))
    # stripes
    for k, bx in enumerate((-80, -40, 0, 40)):
        d.line([P(bx, -30), P(bx + 10, 22)], fill=A(light, 0.55 * a), width=max(2, int(9 * s)))
    d.line([P(-100, 18), P(60, 24)], fill=A(light, 0.6 * a), width=max(2, int(6 * s)))
    # head + casque
    head = [P(48, -40), P(70, -92), P(100, -58), P(142, -14), P(144, 6), P(112, 28), P(56, 30)]
    d.polygon(head, fill=A(body, a))
    d.line([P(70, -92), P(100, -58), P(142, -14)], fill=A(dark, a), width=max(2, int(5 * s)))
    # mouth
    if open_:
        d.polygon([P(144, 2), P(98, 14), P(140, 12)], fill=A(INK, a))
    d.line([P(144, 4), P(98, 14)], fill=A(INK, a), width=max(2, int(4 * s)))
    # turret eye
    ex, ey = P(98, -22)
    E(d, ex, ey, 24 * s, 24 * s, A(dark, a))
    E(d, ex, ey, 19 * s, 19 * s, A(body, a))
    for rr in (14, 9):
        d.ellipse((ex - rr * s, ey - rr * s, ex + rr * s, ey + rr * s), outline=A(dark, a), width=max(1, int(2 * s)))
    if eye is None:
        ang = math.sin(G * 1.7) * 1.2 + math.sin(G * 0.6)
        ox, oy = math.cos(ang) * 8 * s, math.sin(ang) * 8 * s
    else:
        dx, dy = eye[0] - ex, eye[1] - ey
        ln = math.hypot(dx, dy) or 1
        ox, oy = dx / ln * 9 * s, dy / ln * 9 * s
    E(d, ex + ox, ey + oy, 6 * s, 6 * s, A(INK, a))
    E(d, ex + ox - 2 * s, ey + oy - 2 * s, 2 * s, 2 * s, A(CREAM, a))
    m = P(*MOUTH)
    if tip is not None:
        tongue(d, m, tip, s, a)
    return m


def tongue(d, m, tip, s, a):
    d.line([m, tip], fill=A(TONG_D, a), width=max(3, int(13 * s)))
    d.line([m, tip], fill=A(TONG, a), width=max(2, int(8 * s)))
    E(d, tip[0], tip[1], 18 * s, 18 * s, A(TONG_D, a))
    E(d, tip[0], tip[1], 14 * s, 14 * s, A(TONG, a))
    E(d, tip[0] - 5 * s, tip[1] - 5 * s, 4 * s, 4 * s, A((255, 236, 236), a))


def shot(t, t0, reach=0.12, hold=0.15, back=0.45):
    """tongue extension 0..1..0 for a shot fired at t0"""
    if t < t0: return 0.0
    u = t - t0
    if u < reach: return eo(u / reach)
    if u < reach + hold: return 1.0
    return 1 - eio(clamp((u - reach - hold) / back))


def cricket(d, x, y, s, a, ang=0.0, G=0.0):
    if a <= 0: return
    c, sn = math.cos(ang), math.sin(ang)
    def P(lx, ly): return (x + s * (lx * c - ly * sn), y + s * (lx * sn + ly * c))
    # big hind leg
    d.line([P(-6, 0), P(-34, -26), P(-52, 14)], fill=A(CRICK_D, a), width=max(2, int(6 * s)), joint='curve')
    for k in (-1, 1):
        d.line([P(10 + 6 * k, 6), P(14 + 10 * k, 22)], fill=A(CRICK_D, a), width=max(2, int(3 * s)))
    E(d, *P(-6, 0), 30 * s, 12 * s, A(CRICK, a))
    E(d, *P(26, -2), 11 * s, 10 * s, A(CRICK_D, a))
    wig = 4 * math.sin(G * 9)
    d.line([P(34, -6), P(60, -30 + wig), P(80, -22 + wig)], fill=A(CRICK_D, a), width=max(1, int(2 * s)))
    d.line([P(34, -4), P(64, -18 - wig), P(84, -6 - wig)], fill=A(CRICK_D, a), width=max(1, int(2 * s)))


def branch(d, x0, y0, x1, y1, a, seed=1, leaves=True):
    if a <= 0: return
    d.line([(x0, y0), (x1, y1)], fill=A(BARK, a), width=18)
    if not leaves: return
    rnd = random.Random(seed)
    for k in range(5):
        u = (k + 0.5) / 5
        bx, by = lerp(x0, x1, u), lerp(y0, y1, u)
        side = -1 if k % 2 else 1
        lx, ly = bx + rnd.uniform(-10, 10), by + side * 28
        E(d, lx, ly, 30, 12, A(LEAF, a))
        d.line([(bx, by), (lx, ly)], fill=A(BARK, a), width=4)


def stopwatch(d, x, y, r, a, frac, col=GOLD):
    if a <= 0: return
    d.rectangle((x - 14, y - r - 34, x + 14, y - r - 8), fill=A(col, a))
    d.line([(x + r * 0.7, y - r * 0.7), (x + r * 0.85 + 12, y - r * 0.85 - 12)], fill=A(col, a), width=10)
    E(d, x, y, r + 8, r + 8, A(col, a))
    E(d, x, y, r, r, A((30, 24, 18), a))
    for k in range(12):
        an = k * math.pi / 6
        d.line([(x + math.sin(an) * r * 0.8, y - math.cos(an) * r * 0.8), (x + math.sin(an) * r * 0.92, y - math.cos(an) * r * 0.92)],
               fill=A(CREAM, a), width=3)
    an = frac * 2 * math.pi
    d.line([(x, y), (x + math.sin(an) * r * 0.78, y - math.cos(an) * r * 0.78)], fill=A(RED, a), width=6)
    E(d, x, y, 8, 8, A(RED, a))


def zigzag(d, x0, x1, y, amp, n, col, width):
    pts = [(x0, y)]
    for k in range(1, 2 * n):
        pts.append((lerp(x0, x1, k / (2 * n)), y + (amp if k % 2 else -amp)))
    pts.append((x1, y))
    d.line(pts, fill=col, width=width, joint='curve')


def bow(d, x, y, h, pull, a, arrow_x=None):
    """vertical bow, belly to the right; pull = how far the string is drawn back (px)"""
    if a <= 0: return
    top, bot = (x, y - h), (x, y + h)
    pts = []
    for k in range(25):
        u = k / 24
        yy = lerp(y - h, y + h, u)
        xx = x + 70 * math.sin(math.pi * u) - pull * 0.12 * math.sin(math.pi * u)
        pts.append((xx, yy))
    d.line(pts, fill=A(BARK, a), width=14, joint='curve')
    d.rectangle((pts[12][0] - 9, y - 26, pts[12][0] + 9, y + 26), fill=A(GOLD, a))
    nock = (x - pull, y)
    d.line([top, nock, bot], fill=A(CREAM, a), width=3)
    ax = nock[0] if arrow_x is None else arrow_x
    d.line([(ax, y), (ax + 230, y)], fill=A(GOLD, a), width=6)
    d.polygon([(ax + 230, y - 14), (ax + 262, y), (ax + 230, y + 14)], fill=A(CREAM, a))
    for k in (-1, 1):
        d.polygon([(ax, y), (ax + 34, y), (ax + 20, y + k * 18), (ax - 8, y + k * 18)], fill=A(RED, a))


def thumb(d, x, y, s, a):
    if a <= 0: return
    def P(lx, ly): return (x + lx * s, y + ly * s)
    d.rounded_rectangle((*P(-120, -60), *P(120, 520)), radius=int(118 * s), fill=A(SKIN, a))
    d.rounded_rectangle((*P(-74, -20), *P(74, 150)), radius=int(64 * s), fill=A((236, 206, 184), a), outline=A(SKIN_D, a), width=max(2, int(4 * s)))
    for k in range(2):
        yy = 300 + k * 40
        d.arc((*P(-80, yy - 20), *P(80, yy + 20)), 200, 340, fill=A(SKIN_D, a), width=max(2, int(4 * s)))


def scale_beam(d, cx, cy, half, ang, a):
    c, sn = math.cos(ang), math.sin(ang)
    L_ = (cx - half * c, cy - half * sn); R_ = (cx + half * c, cy + half * sn)
    d.polygon([(cx - 60, cy + 330), (cx + 60, cy + 330), (cx, cy)], fill=A(DIM, a))
    d.rectangle((cx - 120, cy + 330, cx + 120, cy + 352), fill=A(DIM, a))
    d.line([L_, R_], fill=A(GOLD, a), width=12)
    E(d, cx, cy, 14, 14, A(CREAM, a))
    return L_, R_


def pan(d, top, a, drop=150, w=150):
    x, y = top
    d.line([(x, y), (x - w * 0.8, y + drop)], fill=A(GOLD, 0.8 * a), width=3)
    d.line([(x, y), (x + w * 0.8, y + drop)], fill=A(GOLD, 0.8 * a), width=3)
    d.chord((x - w, y + drop - 40, x + w, y + drop + 40), 0, 180, fill=A(GOLD, a))
    return (x, y + drop)


def snowflake(d, x, y, r, a):
    for k in range(3):
        an = k * math.pi / 3
        d.line([(x - math.cos(an) * r, y - math.sin(an) * r), (x + math.cos(an) * r, y + math.sin(an) * r)], fill=A(ICE, a), width=3)


def bar(d, x0, y, w, h, frac, col, a):
    d.rounded_rectangle((x0, y - h / 2, x0 + w, y + h / 2), radius=h // 2, fill=A((44, 36, 28), a), outline=A(DIM, a), width=2)
    if frac > 0.01:
        d.rounded_rectangle((x0 + 4, y - h / 2 + 4, x0 + 4 + (w - 8) * frac, y + h / 2 - 4), radius=h // 2 - 4, fill=A(col, a))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-5.85 "This animal can" 0.2-1.0 / "fire its tongue" 1.0-1.8 / "from zero" 1.8-2.6 / "to sixty" 3.0-3.6 / "in a hundredth of a second" 4.18-5.68
    show(L, timg('This animal can', 'cardoi', 72, GOLD), CX, 310, t, 0.15, dur=0.4)
    show(L, timg('FIRE ITS TONGUE', 'anton', 140, CREAM), CX, 455, t, 0.95, kind='pop')
    show(L, timg('0', 'anton', 190, GOLD), CX - 250, 660, t, 1.95, kind='pop')
    show(L, timg('→ 60 MPH', 'anton', 150, GOLD), CX + 90, 665, t, 3.0, kind='pop')
    # stopwatch + time
    swq = eo(p(t, 4.15, 0.3))
    run = p(t, 4.35, 0.25)
    stopwatch(d, CX - 230, 905, 82, swq, run)
    show(L, timg('0.01 SEC', 'anton', 140, RED), CX + 120, 905, t, 4.35, kind='pop')
    show(L, timg('(a hundredth of a second)', 'cardoi', 44, CREAM), CX + 100, 1010, t, 4.6)
    # chameleon on branch + cricket
    q = eo(p(t, 0.0, 0.4))
    branch(d, 80, 1390, 1000, 1350, q, seed=3)
    BX, BY = 800, 1290
    fire = 4.38
    e = shot(t, fire, 0.07, 0.18, 0.5)
    mx, my = 0, 0
    m = cham(d, 330, 1250, 1.1, q, G, sh=G * 0.6, eye=(BX, BY) if t > 3.0 else None, open_=e > 0)
    if e > 0:
        tip = (lerp(m[0], BX, e), lerp(m[1], BY, e))
        tongue(d, m, tip, 1.1, 1)
        if t < fire + 0.25:
            for k in range(4):  # speed lines
                yy = BY - 30 + k * 20
                d.line([(tip[0] - 160, yy), (tip[0] - 40, yy)], fill=A(CREAM, 0.6), width=3)
    if t < fire + 0.07:
        cricket(d, BX + 20, BY - 4, 1.0, q, G=G)
    elif e > 0:
        tip = (lerp(m[0], BX, e), lerp(m[1], BY, e))
        cricket(d, tip[0] + 20, tip[1] - 4, 1.0, 1, G=G)
    if t > fire + 0.07:
        show(L, stamp('THWACK!', RED, 60, 8), BX + 40, BY - 130, t, fire + 0.07, fire + 0.9, kind='pop')


def s2(L, d, t, G, T):  # 5.85-7.52 "Meet the" 0.17-0.87 / "chameleon" 0.87-1.47
    show(L, timg('Meet the', 'cardoi', 66, GOLD), CX, 330, t, 0.05)
    show(L, timg('CHAMELEON', 'anton', 185, CREAM), CX, 480, t, 0.8, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    for k in range(3):
        rr = 330 + k * 70
        d.ellipse((CX - rr, 990 - rr * 0.6, CX + rr, 990 + rr * 0.6), outline=A(GOLD, 0.18 - k * 0.05), width=3)
    branch(d, 90, 1150, 980, 1130, q, seed=8)
    cham(d, CX + 40, 1060 + 4 * math.sin(G * 2), 2.0, q, G, sh=G * 2.2)
    show(L, chip('A LIZARD THAT HUNTS WITH ITS TONGUE', GOLD, 34), CX, 1340, t, 0.9, kind='pop')


def s3(L, d, t, G, T):  # 7.52-16.6 "Its tongue" 0.2-0.9 / "is a loaded catapult" 1.1-2.6 / "A muscle" 2.98-3.58 / "slowly stretches" 3.68-4.58 / "springy tissue" 4.58-5.28 / "inside it" 5.28-6.08 / "like pulling back a bow" 6.18-7.38 / "Then" 7.68 / "lets go" 8.38-8.88
    show(L, timg('ITS TONGUE IS A', 'anton', 96, CREAM), CX, 300, t, 0.15, kind='pop')
    show(L, timg('LOADED CATAPULT', 'anton', 120, GOLD), CX, 420, t, 1.3, kind='pop')
    q = eo(p(t, 0.0, 0.4))
    # cut-away tongue panel
    x0, x1, y0, y1 = CX - 400, CX + 400, 520, 900
    d.rounded_rectangle((x0, y0, x1, y1), radius=24, fill=A((30, 24, 20), 0.85 * q), outline=A(GOLD, q), width=3)
    RY = 710
    REL = 8.38
    stretch = eio(p(t, 3.7, 3.6))
    rel = eo(p(t, REL, 0.25))
    # bone rod
    d.rounded_rectangle((x0 + 60, RY - 14, x1 - 150, RY + 14), radius=14, fill=A(STEEL, q))
    # spring: anchored on the left, stretched to the right, snaps off the end at release
    sx0 = x0 + 70 + rel * 520
    sx1 = lerp(x0 + 300, x1 - 160, stretch) + rel * 420
    amp = lerp(52, 30, stretch)
    sa = q * (1 - p(t, REL + 0.15, 0.3))
    if sa > 0:
        zigzag(d, sx0, sx1, RY, amp, 9, A(GOLD, sa), 7)
    # muscle bands squeezing
    if t > 2.95 and t < REL + 0.1:
        mq = eo(p(t, 2.95, 0.35)) * clamp((REL + 0.1 - t) * 6)
        sq = 0.5 + 0.5 * math.sin(t * 5)
        for k in range(4):
            bx = lerp(x0 + 120, x1 - 220, k / 3)
            hh = lerp(92, 66, stretch) + 6 * sq
            d.rounded_rectangle((bx - 26, RY - hh, bx + 26, RY - hh + 24), radius=10, fill=A(RED, mq))
            d.rounded_rectangle((bx - 26, RY + hh - 24, bx + 26, RY + hh), radius=10, fill=A(RED, mq))
            d.line([(bx, RY - hh - 40), (bx, RY - hh - 6)], fill=A(RED, mq), width=5)
            d.line([(bx, RY + hh + 6), (bx, RY + hh + 40)], fill=A(RED, mq), width=5)
    # labels
    show(L, timg('BONE', 'cardob', 34, STEEL), x1 - 90, RY, t, 0.5, REL - 0.2, dur=0.3)
    show(L, timg('MUSCLE', 'cardob', 38, RED), x0 + 140, y0 + 40, t, 2.98, REL - 0.2, dur=0.3)
    show(L, timg('SPRINGY TISSUE', 'cardob', 38, GOLD), CX + 130, y0 + 40, t, 4.6, REL - 0.2, dur=0.3)
    # stored energy bar
    eng = stretch * (1 - eo(p(t, REL, 0.2)))
    show(L, timg('STORED ENERGY', 'cardob', 30, CREAM), x0 + 150, y1 - 48, t, 3.7, dur=0.3)
    if t > 3.7:
        bar(d, x0 + 290, y1 - 48, 470, 34, eng, GOLD, eo(p(t, 3.7, 0.3)))
    if t > REL:
        for k in range(5):  # snap lines
            yy = RY - 60 + k * 30
            d.line([(x1 - 120 + 60 * rel, yy), (x1 - 30, yy)], fill=A(CREAM, 0.8 * (1 - p(t, REL + 0.3, 0.4))), width=4)
    # bow
    bq = eo(p(t, 6.1, 0.4))
    pull = 150 * eio(p(t, 6.25, 1.1)) * (1 - eo(p(t, REL, 0.08)))
    ax = None
    if t > REL:
        ax = CX - 260 + 1400 * eo(p(t, REL, 0.5))
    bow(d, CX - 260, 1170, 190, pull, bq, arrow_x=ax)
    show(L, timg('like pulling back a bow…', 'cardoi', 62, CREAM), CX, 1440, t, 6.2, REL - 0.1)
    show(L, timg('…THEN LETS GO!', 'anton', 120, RED), CX, 1440, t, REL - 0.05, kind='pop')


def s4(L, d, t, G, T):  # 16.6-20.8 "One thumb-sized" 0.22-1.12 / "chameleon" 1.12-1.72 / "hit" 1.72 / "264" 1.92-3.52 / "G's" 3.52-4.02
    q = eo(p(t, 0.0, 0.4))
    show(L, chip('THUMB-SIZED', GOLD, 44), CX - 170, 300, t, 0.3, kind='pop')
    show(L, timg('Rhampholeon spinosus', 'cardoi', 44, CREAM), CX - 170, 380, t, 0.9)
    thumb(d, CX - 170, 1060, 1.0, q)
    cham(d, CX - 180, 966, 0.42, q, G, sh=G)
    # G gauge
    gq = eo(p(t, 1.6, 0.4))
    GX, GT, GB = CX + 290, 520, 1380
    if gq > 0:
        d.rounded_rectangle((GX - 40, GT, GX + 40, GB), radius=40, fill=A((40, 32, 26), gq), outline=A(GOLD, gq), width=3)
        v = eio(p(t, 1.92, 1.6))
        top = lerp(GB - 8, GT + 8, v)
        if v > 0:
            d.rounded_rectangle((GX - 30, top, GX + 30, GB - 8), radius=30, fill=A(RED if v > 0.98 else GOLD, gq))
        for k in range(0, 301, 50):
            yy = lerp(GB - 8, GT + 8, k / 264) if k <= 264 else None
            if yy and yy > GT:
                d.line([(GX - 64, yy), (GX - 44, yy)], fill=A(CREAM, gq), width=3)
        n = int(round(264 * v))
        place(L, timg(f'{n}', 'anton', 170, RED if v > 0.98 else GOLD), GX - 10, 1500, a=gq)
    show(L, timg('G', 'anton', 110, CREAM), GX + 175, 1495, t, 3.5, kind='pop')
    show(L, timg('PEAK ACCELERATION', 'cardob', 34, GOLD), GX - 20, 470, t, 1.8, dur=0.3)


def s5(L, d, t, G, T):  # 20.8-23.85 "Its tongue reached" 0.17-0.97 / "two and a half times" 0.97-2.07 / "its body length" 2.07-2.87
    q = eo(p(t, 0.0, 0.35))
    show(L, timg('ITS TONGUE REACHED', 'anton', 100, CREAM), CX, 320, t, 0.1, kind='pop')
    Y, s = 1000, 0.75
    hx = 130 + 118 * s
    branch(d, 70, Y + 70 * s + 10, hx + 120 * s, Y + 70 * s + 10, q, seed=5, leaves=False)
    m = (hx + MOUTH[0] * s, Y + MOUTH[1] * s)
    rump = hx - 118 * s
    unit = m[0] - rump  # body length, rump to snout
    # body bracket
    bq = eo(p(t, 0.25, 0.35))
    if bq > 0:
        by = Y - 120 * s
        d.line([(rump, by + 16), (rump, by), (m[0], by), (m[0], by + 16)], fill=A(GOLD, bq), width=4)
        show(L, timg('BODY = 1×', 'cardob', 36, GOLD), (rump + m[0]) / 2, by - 30, t, 0.25, dur=0.3)
    # ruler from the snout
    RY = 1180
    rq = eo(p(t, 0.2, 0.4))
    if rq > 0:
        d.rectangle((m[0], RY, m[0] + unit * 2.6, RY + 64), fill=A((60, 46, 32), rq), outline=A(GOLD, rq), width=2)
        for k in range(27):
            xx = m[0] + unit * k / 10
            hh = 40 if k % 10 == 0 else (26 if k % 5 == 0 else 14)
            d.line([(xx, RY), (xx, RY + hh)], fill=A(CREAM, rq), width=3 if k % 10 == 0 else 2)
    e = eo(p(t, 0.95, 1.1))
    tipx = m[0] + 2.5 * unit * e
    cham(d, hx, Y, s, q, G, tip=(tipx, m[1]) if e > 0 else None, open_=e > 0, eye=(m[0] + 400, m[1]))
    for mult, lab, tt, col, sz in ((1, '1×', 1.05, CREAM, 56), (2, '2×', 1.5, GOLD, 64), (2.5, '2.5×', 1.95, RED, 80)):
        xx = m[0] + mult * unit
        if t > tt:
            aq = eo(p(t, tt, 0.25))
            up = mult == 2.5
            d.line([(xx, RY - 40), (xx, RY + (110 if up else 80))], fill=A(col, aq), width=5)
            show(L, timg(lab, 'anton', sz, col), xx + (45 if up else 0), RY + (150 if up else 130), t, tt, dur=0.3)
    show(L, timg('2.5× ITS BODY LENGTH', 'anton', 92, GOLD), CX, 460, t, 2.05, kind='pop')
    show(L, timg('(in that tiny species)', 'cardoi', 44, CREAM), CX, 560, t, 2.3)


def s6(L, d, t, G, T):  # 23.85-32.3 "The tip" 0.19-0.59 / "coated in mucus" 0.69-1.69 / "about 400 times thicker" 1.69-3.59 / "than human spit" 3.59-4.79 / "strong enough to reel in prey" 5.09-6.79 / "up to a third of its weight" 6.79-8.29
    SW = 4.85
    aA = 1 - p(t, SW, 0.3)
    if aA > 0:
        show(L, chip('THE STICKY TIP', GOLD, 40), CX, 300, t, 0.1, SW - 0.3, kind='pop')
        show(L, timg('×400 THICKER', 'anton', 140, GOLD), CX, 440, t, 1.95, SW - 0.3, kind='pop')
        for k, (x, col, lab, t0) in enumerate(((CX - 210, SPIT, 'HUMAN SPIT', 3.55), (CX + 210, MUC, 'CHAMELEON MUCUS', 0.7))):
            pq = eo(p(t, 0.3 if k else 3.4, 0.4)) * aA
            if pq <= 0: continue
            d.rounded_rectangle((x - 46, 560, x + 46, 760), radius=20, fill=A((60, 70, 74), pq), outline=A(CREAM, pq), width=3)
            d.rounded_rectangle((x - 40, 640, x + 40, 754), radius=16, fill=A(col, 0.85 * pq))
            d.polygon([(x - 18, 760), (x + 18, 760), (x + 6, 820), (x - 6, 820)], fill=A((90, 100, 104), pq))
            if k == 0:  # spit: fast drips
                for j in range(3):
                    u = ((t - 3.5) * 1.6 + j / 3) % 1
                    if t > 3.6:
                        E(d, x, lerp(830, 1250, u ** 1.6), 10, 13, A(col, pq * (1 - 0.6 * u)))
            else:  # mucus: one slow honey strand
                ln = 40 + 340 * eio(p(t, 0.8, 4.0))
                d.line([(x, 820), (x, 820 + ln)], fill=A(col, pq), width=9)
                E(d, x, 820 + ln + 8, 18 + 6 * p(t, 0.8, 4.0), 22 + 6 * p(t, 0.8, 4.0), A(col, pq))
                E(d, x - 5, 820 + ln + 2, 4, 5, A((250, 255, 230), pq))
            show(L, timg(lab, 'cardob', 40, CREAM), x, 1330, t, 0.7 if k else 3.6, SW - 0.3, dur=0.3)
    # part B: balance scale
    if t > SW:
        bq = eo(p(t, SW, 0.4))
        show(L, timg('STRONG ENOUGH TO', 'cardoi', 64, CREAM), CX, 300, t, SW + 0.15)
        show(L, timg('REEL IN PREY', 'anton', 130, CREAM), CX, 420, t, 5.3, kind='pop')
        show(L, timg('UP TO 1/3 OF ITS WEIGHT', 'anton', 86, GOLD), CX, 545, t, 6.8, kind='pop')
        ang = math.radians(9 * eo(p(t, SW + 0.2, 0.8)))
        Lp, Rp = scale_beam(d, CX, 880, 330, -ang, bq)
        lp_ = pan(d, Lp, bq); rp_ = pan(d, Rp, bq)
        # chameleon on the left pan (it is heavier: that side sits lower)
        m = cham(d, lp_[0] + 10, lp_[1] - 70 * 0.55 - 6, 0.55, bq, G, eye=(rp_[0], rp_[1] - 30))
        # blocks
        for k in range(3):
            d.rectangle((lp_[0] - 105 + k * 72, lp_[1] + 60, lp_[0] - 45 + k * 72, lp_[1] + 112), fill=A(GOLD, bq), outline=A(INK, bq), width=2)
        d.rectangle((rp_[0] - 30, rp_[1] + 60, rp_[0] + 30, rp_[1] + 112), fill=A(GOLD, bq), outline=A(INK, bq), width=2)
        show(L, timg('3', 'anton', 44, INK, shadow=False), lp_[0] - 3, lp_[1] + 86, t, SW + 0.3, dur=0.2)
        show(L, timg('1', 'anton', 44, INK, shadow=False), rp_[0], rp_[1] + 86, t, SW + 0.3, dur=0.2)
        e = shot(t, 5.25, 0.1, 99, 0.4)
        prey = (rp_[0] - 10, rp_[1] - 36)
        cricket(d, prey[0] + 10, prey[1], 1.3, bq, G=G)
        if t > 5.25 and e > 0:
            tip = (lerp(m[0], prey[0], e), lerp(m[1], prey[1], e))
            tongue(d, m, tip, 0.55, 1)
        show(L, timg('PREY', 'cardob', 38, CREAM), rp_[0], rp_[1] + 160, t, 6.8, dur=0.3)
        show(L, timg('CHAMELEON', 'cardob', 38, CREAM), lp_[0], lp_[1] + 160, t, 6.8, dur=0.3)


FLAKES = [(random.Random(i).uniform(90, 990), random.Random(i + 50).uniform(0, 1), random.Random(i + 9).uniform(10, 18)) for i in range(16)]


def s7(L, d, t, G, T):  # 32.3-38.85 "And the twist?" 0.15-0.85 / "Because it runs on a spring" 1.15-2.45 / "the shot stays fast" 2.65-3.95 / "even in the cold" 3.95-4.85 / "when muscles slow down" 5.15-6.35
    show(L, timg('AND THE TWIST?', 'anton', 130, RED), CX, 320, t, 0.12, 2.5, kind='pop')
    show(L, chip('IT RUNS ON A SPRING', GOLD, 40), CX, 460, t, 1.15, 2.5, kind='pop')
    show(L, timg('IT STAYS FAST', 'anton', 120, CREAM), CX, 310, t, 2.65, kind='pop')
    show(L, timg('EVEN IN THE COLD', 'anton', 100, ICE), CX, 440, t, 3.95, kind='pop')
    cold = eio(p(t, 3.95, 1.2))
    # snow
    if cold > 0:
        for x, ph, r in FLAKES:
            u = (ph + (t - 3.95) * 0.25) % 1
            snowflake(d, x + 20 * math.sin(t + ph * 6), lerp(560, 1480, u), r, 0.8 * cold)
    # thermometer
    q = eo(p(t, 1.0, 0.4))
    TX, TT, TB = 200, 640, 1300
    if q > 0:
        d.rounded_rectangle((TX - 26, TT, TX + 26, TB), radius=26, fill=A((40, 34, 30), q), outline=A(CREAM, q), width=3)
        E(d, TX, TB + 30, 50, 50, A(CREAM, q))
        col = tuple(int(lerp(a_, b_, cold)) for a_, b_ in zip(RED, ICE))
        E(d, TX, TB + 30, 42, 42, A(col, q))
        lvl = lerp(TT + 60, TB - 200, cold)
        d.rectangle((TX - 12, lvl, TX + 12, TB + 10), fill=A(col, q))
        for k in range(8):
            yy = TT + 40 + k * 75
            d.line([(TX + 30, yy), (TX + 52, yy)], fill=A(CREAM, q), width=3)
    # performance bars
    X0, BW = 330, 600
    aq1 = eo(p(t, 2.65, 0.35))
    if aq1 > 0:
        show(L, timg('TONGUE SHOT (spring)', 'cardob', 40, GOLD), X0 + BW / 2, 800, t, 2.65, dur=0.3)
        f1 = lerp(1.0, 0.86, cold)
        bar(d, X0, 880, BW, 64, f1, GOLD, aq1)
        if cold > 0.95:
            show(L, timg('STILL FAST', 'anton', 64, OKG), X0 + BW / 2, 975, t, 5.0, kind='pop')
    aq2 = eo(p(t, 5.1, 0.35))
    if aq2 > 0:
        show(L, timg('MUSCLES', 'cardob', 40, CREAM), X0 + BW / 2, 1110, t, 5.1, dur=0.3)
        f2 = lerp(1.0, 0.55, eio(p(t, 5.5, 0.8)))
        bar(d, X0, 1190, BW, 64, f2, RED, aq2)
        show(L, timg('SLOW DOWN', 'anton', 64, RED), X0 + BW / 2, 1285, t, 5.7, kind='pop')
    show(L, block('Per 10 °C colder: shot speed −10–19%, muscle-powered pull-back −42% or more (veiled chameleons, PNAS 2010)',
                  'cardoi', 34, DIM, 820), CX, 1440, t, 5.3)


def s8(L, d, t, G, T):  # 38.85-40.65 "Would you want" 0.19-0.69 / "a tongue like this?" 0.69-1.59
    pop(L, timg('WOULD YOU WANT', 'anton', 120, CREAM), CX, 440, t, 0.12)
    pop(L, timg('A TONGUE', 'anton', 170, GOLD), CX, 610, t, 0.65)
    pop(L, timg('LIKE THIS?', 'anton', 140, RED), CX, 780, t, 1.05)
    q = eo(p(t, 0.0, 0.35))
    branch(d, 120, 1260, 960, 1240, q, seed=11)
    e = shot(t, 0.5, 0.1, 0.1, 0.3) + shot(t, 1.2, 0.1, 0.1, 0.3)
    m = cham(d, CX - 120, 1170, 1.15, q, G, sh=G * 1.5, open_=e > 0)
    if e > 0:
        tongue(d, m, (m[0] + 260 * e, m[1] - 30 * e), 1.15, 1)


def s9(L, d, t, G, T):  # 40.65-44.6 "Follow" 0.21-0.51 / "for a fact that sounds made up" 0.51-2.31 / "every day" 2.61-3.31
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 380, t, 0.1)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 555, t, 0.5, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 715, t, 2.6)
    q = eo(p(t, 0.0, 0.35))
    branch(d, 80, 1300, 1000, 1260, q, seed=13)
    BX, BY = 820, 1080
    fire = 2.65
    e = shot(t, fire, 0.08, 0.15, 0.5)
    m = cham(d, 300, 1210, 1.1, q, G, sh=G, eye=(BX, BY), open_=e > 0)
    if t < fire + 0.08:
        cricket(d, BX + 20, BY - 4 + 8 * math.sin(G * 3), 1.0, q, G=G)
    if e > 0:
        tip = (lerp(m[0], BX, e), lerp(m[1], BY, e))
        tongue(d, m, tip, 1.1, 1)
        if t > fire + 0.08:
            cricket(d, tip[0] + 20, tip[1] - 4, 1.0, 1, G=G)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9]
CUTS = [0.0, 5.85, 7.52, 16.6, 20.8, 23.85, 32.3, 38.85, 40.65, 44.6]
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
