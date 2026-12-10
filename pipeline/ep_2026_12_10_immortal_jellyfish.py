"""Immortal jellyfish (Turritopsis dohrnii): the jellyfish that turns back into a baby (18:00 slot, 2026-12-10,
animal-facts channel).
Devices: underwater look (swaying light rays + rising bubbles), shape-drawn translucent medusa (pulsing bell, red gut,
wiggling tentacles), a two-arrow life-cycle loop (BACK / AGAIN) between medusa and polyp, a fingertip + millimetre
ruler with a to-scale jelly on the nail, a one-way 'normal life' ladder (grow up / reproduce / die), three condition
chips + a shrink / tentacle-retract / sink sequence with a depth gauge, an hour counter (0 -> ~36 h) and an in-place
blob -> polyp colony transformation that buds and releases mini jellies, a lab tank whose cycle replays with a
1->10 counter and a 24-month timeline bar, a self-drawing infinity sign with a MAYBE stamp, predators (fish,
turtle, sea slug) closing in, a rotating DNA double helix under a sweeping magnifier, a circular loop arrow CTA.
Usage: python3 ep_2026_12_10_immortal_jellyfish.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-10-1800')
os.makedirs(R.HERE, exist_ok=True)

SAND = (58, 42, 28)
SAND2 = (84, 62, 42)
STEM = (206, 172, 128)
SKIN = (196, 156, 120)
NAIL = (232, 214, 190)
SEA = (120, 150, 150)
SHELL = (140, 110, 62)
SHELLD = (96, 74, 40)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)
def lerp(a, b, q): return a + (b - a) * q
def E(d, cx, cy, rx, ry, col): d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)


def fit(text, fname, size, col, maxw=820):
    while size > 30:
        im = timg(text, fname, size, col)
        if im.width - size * 0.5 <= maxw: return im
        size -= 4
    return timg(text, fname, size, col)


def show(L, im, cx, cy, t, s0, s1=None, dur=0.45, kind='rise', fo=0.3):
    """appear at s0 (rise or pop), fade out at s1"""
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


# ---------- underwater ----------
BUB = [(random.Random(k).uniform(90, 990), random.Random(k + 40).uniform(0, H), random.Random(k + 80).uniform(30, 70),
        random.Random(k + 120).uniform(3, 9), random.Random(k + 160).random() * 6.28) for k in range(22)]


def water(d, G, a=1.0):
    for k in range(5):
        sw = math.sin(G * 0.4 + k * 1.3) * 40
        x0 = 140 + k * 190 + sw
        al = (0.045 + 0.025 * math.sin(G * 0.7 + k)) * a
        d.polygon([(x0 - 30, 60), (x0 + 30, 60), (x0 + 140 + sw, 1700), (x0 - 40 + sw, 1700)], fill=A(GOLD, al))
    for x0, y0, sp, r, ph in BUB:
        y = (y0 - sp * G) % (H + 100) - 50
        x = x0 + 10 * math.sin(G * 1.5 + ph)
        d.ellipse((x - r, y - r, x + r, y + r), outline=A(CREAM, 0.28 * a), width=2)


def seafloor(d, y, a=1.0, seed=3):
    pts = [(60, y + 200)]
    for i in range(41):
        x = 60 + i * 24
        pts.append((x, y + 10 * math.sin(i * 0.7 + seed) + 6 * math.sin(i * 1.9)))
    pts.append((1020, y + 200))
    d.polygon(pts, fill=A(SAND, a))
    d.line(pts[1:-1], fill=A(SAND2, a), width=4)
    rnd = random.Random(seed)
    for k in range(26):
        px = rnd.uniform(90, 990)
        E(d, px, y + rnd.uniform(26, 120), rnd.uniform(5, 13), rnd.uniform(3, 6), A(SAND2, 0.8 * a))


# ---------- animals ----------
def jelly(d, cx, cy, s, a, t, tent=1.0, pulse=1.0, col=CREAM, gut=RED, blobq=0.0, edge=GOLD):
    """medusa; (cx, cy) = centre of the bell rim"""
    if a <= 0 or s <= 0.01: return
    ph = math.sin(t * 3.2) * pulse
    rx = 110 * s * (1 + 0.07 * ph) * (1 - 0.3 * blobq)
    ry = 118 * s * (1 - 0.09 * ph) * (1 - 0.55 * blobq)
    n = 14
    for k in range(n):
        u = k / (n - 1)
        x0 = cx + (u * 2 - 1) * rx * 0.88
        Ln = 230 * s * tent * (0.72 + 0.28 * math.sin(k * 1.7) ** 2)
        if Ln < 3: continue
        pts = []
        for i in range(10):
            v = i / 9
            pts.append((x0 + math.sin(v * 4 + t * 2.2 + k) * 14 * s * v + (x0 - cx) * 0.25 * v, cy + 4 * s + v * Ln))
        d.line(pts, fill=A(col, a * 0.6), width=max(1, int(3 * s)))
    if tent > 0.2:  # oral arms
        for k in (-1, 1):
            pts = [(cx + k * 8 * s + math.sin(v * 3 + t * 2 + k) * 10 * s * v, cy + v * 120 * s * tent) for v in [i / 7 for i in range(8)]]
            d.line(pts, fill=A(RED, a * 0.55), width=max(2, int(6 * s)))
    pts = []
    for i in range(41):
        th = math.pi + math.pi * i / 40
        pts.append((cx + rx * math.cos(th), cy + ry * math.sin(th)))
    pts.append((cx + rx * 0.92, cy + 9 * s)); pts.append((cx - rx * 0.92, cy + 9 * s))
    d.polygon(pts, fill=A(col, a * 0.30))
    d.line(pts + [pts[0]], fill=A(edge, a), width=max(2, int(5 * s)), joint='curve')
    inner = [(cx + rx * 0.68 * math.cos(math.pi + math.pi * i / 30), cy - 4 * s + ry * 0.7 * math.sin(math.pi + math.pi * i / 30))
             for i in range(31)]
    d.line(inner, fill=A(col, a * 0.35), width=max(1, int(3 * s)))
    for k in (-0.62, -0.21, 0.21, 0.62):
        d.line([(cx, cy - ry * 0.42), (cx + k * rx, cy + 5 * s)], fill=A(GOLD, a * 0.45), width=max(1, int(2 * s)))
    E(d, cx, cy - ry * 0.42, 24 * s * (1 - 0.2 * blobq), 32 * s * (1 - 0.3 * blobq), A(gut, a))
    E(d, cx - 7 * s, cy - ry * 0.5, 7 * s, 9 * s, A(CREAM, a * 0.35))


def blob(d, cx, by, s, a, t):
    """resting cyst on the seafloor; by = ground level"""
    if a <= 0: return
    pts = []
    for i in range(36):
        th = math.pi + math.pi * i / 35
        r = 1 + 0.08 * math.sin(i * 1.7 + t * 1.5)
        pts.append((cx + 78 * s * r * math.cos(th), by - 4 * s + 48 * s * r * math.sin(th)))
    d.polygon(pts, fill=A((176, 136, 98), a * 0.9))
    d.line(pts + [pts[0]], fill=A(GOLD, a), width=max(2, int(4 * s)))
    E(d, cx, by - 22 * s, 20 * s, 14 * s, A(RED, a))
    E(d, cx - 22 * s, by - 34 * s, 8 * s, 6 * s, A(CREAM, a * 0.4))


STEMS = [(0, 270, 0.0), (-62, 190, -0.25), (58, 225, 0.22), (-18, 130, -0.08), (104, 140, 0.4)]


def polyps(d, x, gy, s, a, t, grow=1.0, buds=0.0):
    """polyp colony; returns bud positions (on stems)"""
    out = []
    if a <= 0 or grow <= 0: return out
    d.line([(x - 120 * s * grow, gy), (x + 140 * s * grow, gy)], fill=A(STEM, a), width=max(2, int(8 * s)))
    for k, (dx, h, lean) in enumerate(STEMS):
        g = clamp(grow * 1.4 - k * 0.1)
        if g <= 0: continue
        hh = h * s * eo(g)
        bx = x + dx * s
        pts = []
        for i in range(9):
            v = i / 8
            pts.append((bx + lean * hh * v * v + math.sin(t * 1.3 + k + v * 2) * 5 * s * v, gy - hh * v))
        d.line(pts, fill=A(STEM, a), width=max(2, int(7 * s)))
        tx, ty = pts[-1]
        hr = 15 * s * eo(g)
        for j in range(8):
            th = -math.pi / 2 + (j - 3.5) * 0.36 + math.sin(t * 2 + j + k) * 0.08
            d.line([(tx, ty - hr * 0.6), (tx + math.cos(th) * 34 * s * eo(g), ty - hr * 0.6 + math.sin(th) * 34 * s * eo(g))],
                   fill=A(CREAM, a * 0.85), width=max(1, int(3 * s)))
        E(d, tx, ty, hr * 0.8, hr * 1.1, A(CREAM, a))
        E(d, tx, ty + 2 * s, hr * 0.35, hr * 0.45, A(RED, a * 0.8))
        bq = clamp(buds * 1.6 - k * 0.15)
        if bq > 0 and k < 4:
            px, py = pts[5]
            side = -1 if lean < 0 else 1
            jelly(d, px + side * 26 * s, py, 0.16 * s * eo(bq), a, t + k, tent=0.4)
            out.append((px + side * 26 * s, py))
    return out


def fish(d, x, y, s, a, face, t, gape=0.0):
    col = A(SEA, a)
    sw = math.sin(t * 8) * 0.18
    tx = x - face * 95 * s
    d.polygon([(tx, y), (tx - face * 55 * s, y - (40 + 12 * sw) * s), (tx - face * 46 * s, y + (40 - 12 * sw) * s)], fill=col)
    d.polygon([(x - face * 30 * s, y - 34 * s), (x + face * 10 * s, y - 62 * s), (x + face * 36 * s, y - 30 * s)], fill=col)
    E(d, x, y, 100 * s, 44 * s, col)
    E(d, x + face * 6 * s, y + 14 * s, 70 * s, 20 * s, A((160, 186, 184), a))
    E(d, x + face * 62 * s, y - 12 * s, 9 * s, 9 * s, A(INK, a))
    E(d, x + face * 64 * s, y - 14 * s, 3 * s, 3 * s, A(CREAM, a))
    if gape > 0:
        d.polygon([(x + face * 101 * s, y), (x + face * 74 * s, y + 4 * s), (x + face * 101 * s, y + 18 * s * gape)],
                  fill=A(INK, a))
    for k in range(3):
        xx = x + face * (-10 + k * 24) * s
        d.arc((xx - 18 * s, y - 28 * s, xx + 18 * s, y + 28 * s), 300 if face > 0 else 120, 60 if face > 0 else 240,
              fill=A((96, 124, 126), a), width=3)


def turtle(d, x, y, s, a, face, t):
    fl = math.sin(t * 3)
    for sx, sy, ln in ((50, -30, 1.0), (50, 30, 1.0), (-55, -26, 0.6), (-55, 26, 0.6)):
        ang = (0.6 + 0.35 * fl) * (1 if sy < 0 else -1) * (-1 if sx < 0 else 1)
        bx, by = x + face * sx * s, y + sy * s
        ex = bx + face * math.cos(ang) * 80 * s * ln
        ey = by + math.sin(ang) * 80 * s * ln * (1 if sy > 0 else 1) + (sy / abs(sy)) * 30 * s * ln
        d.line([(bx, by), (ex, ey)], fill=A(SKIN, a), width=max(3, int(24 * s * ln)))
    E(d, x + face * 112 * s, y - 4 * s, 30 * s, 24 * s, A(SKIN, a))
    E(d, x + face * 124 * s, y - 10 * s, 5 * s, 5 * s, A(INK, a))
    E(d, x, y, 100 * s, 66 * s, A(SHELL, a))
    E(d, x, y, 84 * s, 52 * s, A(SHELLD, a))
    for (hx, hy) in ((0, 0), (-46, -20), (46, -20), (-46, 22), (46, 22)):
        pts = [(x + hx * s + 22 * s * math.cos(k * math.pi / 3), y + hy * s + 18 * s * math.sin(k * math.pi / 3)) for k in range(6)]
        d.polygon(pts, outline=A(GOLD, a * 0.7), fill=A(SHELL, a))


def seaslug(d, x, gy, s, a, face, t):
    """nudibranch crawling on the ground"""
    pts = []
    for i in range(30):
        th = math.pi + math.pi * i / 29
        pts.append((x + 120 * s * math.cos(th), gy - 2 * s + 30 * s * math.sin(th)))
    d.polygon(pts, fill=A((222, 120, 80), a))
    for k in range(9):
        u = (k + 0.5) / 9
        bx = x + (u * 2 - 1) * 96 * s
        wig = math.sin(t * 4 + k) * 4 * s
        hgt = (26 + 16 * math.sin(math.pi * u)) * s
        d.polygon([(bx - 9 * s, gy - 22 * s), (bx + wig, gy - 22 * s - hgt), (bx + 9 * s, gy - 22 * s)], fill=A(GOLD, a))
        E(d, bx + wig, gy - 22 * s - hgt, 4 * s, 4 * s, A(CREAM, a))
    hx = x + face * 118 * s
    for k in (-1, 1):
        d.line([(hx, gy - 18 * s), (hx + face * 24 * s, gy - 46 * s + k * 8 * s)], fill=A((222, 120, 80), a), width=max(2, int(6 * s)))


# ---------- devices ----------
def arc_arrow(d, cx, cy, rx, ry, a0, a1, col, w, q=1.0, head=True):
    if q <= 0: return
    n = 40
    pts = []
    for i in range(n + 1):
        th = a0 + (a1 - a0) * q * i / n
        pts.append((cx + rx * math.cos(th), cy + ry * math.sin(th)))
    d.line(pts, fill=col, width=w, joint='curve')
    if head:
        (x1, y1), (x0, y0) = pts[-1], pts[-3]
        ang = math.atan2(y1 - y0, x1 - x0)
        hl = w * 3.2
        d.polygon([(x1 + math.cos(ang) * hl * 0.6, y1 + math.sin(ang) * hl * 0.6),
                   (x1 + math.cos(ang + 2.4) * hl, y1 + math.sin(ang + 2.4) * hl),
                   (x1 + math.cos(ang - 2.4) * hl, y1 + math.sin(ang - 2.4) * hl)], fill=col)


def rewind(d, x, y, s, col):
    for k in range(2):
        ox = x + (k - 0.5) * 46 * s
        d.polygon([(ox + 23 * s, y - 30 * s), (ox + 23 * s, y + 30 * s), (ox - 23 * s, y)], fill=col)


def finger(d, cx, top, a):
    bot = H - 56
    d.rounded_rectangle((cx - 165, top, cx + 165, top + 400), radius=160, fill=A(SKIN, a))
    d.rectangle((cx - 165, top + 200, cx + 165, bot), fill=A(SKIN, a))
    d.arc((cx - 165, top, cx + 165, top + 330), 180, 360, fill=A((150, 112, 84), a), width=4)
    d.line([(cx - 165, top + 165), (cx - 165, bot)], fill=A((150, 112, 84), a), width=4)
    d.line([(cx + 165, top + 165), (cx + 165, bot)], fill=A((150, 112, 84), a), width=4)
    d.rounded_rectangle((cx - 112, top + 34, cx + 112, top + 300), radius=100, fill=A(NAIL, a))
    d.line([(cx - 100, top + 250), (cx + 100, top + 250)], fill=A((210, 186, 160), a), width=3)
    for k in range(3):
        yy = top + 420 + k * 26
        d.arc((cx - 90, yy - 20, cx + 90, yy + 20), 200, 340, fill=A((160, 120, 92), a * 0.7), width=3)


def ruler(d, x0, y, mm_px, n, a, q=1.0):
    x1 = x0 + mm_px * n
    d.rounded_rectangle((x0 - 20, y - 6, x1 + 20, y + 64), radius=8, fill=A((214, 190, 140), a))
    for k in range(n + 1):
        if k / n > q: break
        xx = x0 + k * mm_px
        hh = 40 if k % 5 == 0 else 22
        d.line([(xx, y - 6), (xx, y - 6 + hh)], fill=A(INK, a), width=3)
    for k in (0, 5):
        if k <= n:
            place_txt = None


def lemniscate(d, cx, cy, sc, q, col, w):
    if q <= 0: return None
    n = 120
    pts = []
    for i in range(int(n * q) + 1):
        th = -math.pi / 2 + 2 * math.pi * i / n
        den = 1 + math.sin(th) ** 2
        pts.append((cx + sc * math.cos(th) / den, cy + sc * math.sin(th) * math.cos(th) / den))
    if len(pts) > 1:
        d.line(pts, fill=col, width=w, joint='curve')
    return pts[-1]


def helix(d, cx, y0, y1, t, a, amp=130):
    n = 44
    s1, s2 = [], []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        ph = i * 0.32 + t * 1.8
        s1.append((cx + amp * math.sin(ph), y, math.cos(ph)))
        s2.append((cx - amp * math.sin(ph), y, -math.cos(ph)))
    for i in range(0, n + 1, 2):
        (xa, ya, za), (xb, yb, zb) = s1[i], s2[i]
        cols = (RED, GOLD, CREAM, SEA)
        c = cols[(i // 2) % 4]
        d.line([(xa, ya), ((xa + xb) / 2, ya)], fill=A(c, a * 0.8), width=6)
        d.line([((xa + xb) / 2, ya), (xb, yb)], fill=A(cols[((i // 2) + 2) % 4], a * 0.8), width=6)
    for strand in (s1, s2):
        for i in range(n):
            (xa, ya, za), (xb, yb, zb) = strand[i], strand[i + 1]
            z = (za + zb) / 2
            d.line([(xa, ya), (xb, yb)], fill=A(GOLD, a * (0.45 + 0.55 * (z + 1) / 2)), width=int(8 + 6 * (z + 1) / 2))


def magnifier(d, x, y, r, a):
    d.ellipse((x - r, y - r, x + r, y + r), fill=A(CREAM, 0.08 * a), outline=A(CREAM, a), width=10)
    ang = math.radians(45)
    d.line([(x + math.cos(ang) * r, y + math.sin(ang) * r), (x + math.cos(ang) * (r + 120), y + math.sin(ang) * (r + 120))],
           fill=A(GOLD, a), width=24)


def tank(d, x0, y0, x1, y1, a):
    d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=A((40, 52, 52), 0.55 * a), outline=A(CREAM, 0.8 * a), width=5)
    d.line([(x0 + 10, y0 + 40), (x1 - 10, y0 + 40)], fill=A(SEA, 0.7 * a), width=3)
    d.rectangle((x0 + 5, y1 - 60, x1 - 5, y1 - 5), fill=A(SAND, a))
    d.line([(x0 + 30, y0 + 70), (x0 + 30, y1 - 80)], fill=A(CREAM, 0.18 * a), width=8)


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-7.0 "This jellyfish" 0.2-1.3 / "can turn back into" 1.4-3.3 / "a baby" 3.5-4.3 / "and grow up all over again" 4.6-6.7
    water(d, G)
    show(L, fit('THIS JELLYFISH', 'anton', 160, CREAM), CX, 380, t, -0.45, kind='pop')
    show(L, timg('can turn back into', 'cardoi', 66, GOLD), CX, 525, t, 1.4)
    wobble(L, 'A BABY.', 'anton', 175, RED, CX, 690, t, G, 3.45)
    gy = 1340
    seafloor(d, gy)
    # medusa on the right, polyp on the left
    jx, jy = CX + 175, 1000
    shrink = eo(p(t, 2.0, 1.4))
    jelly(d, jx, jy, 0.95 - 0.25 * shrink + 0.25 * eo(p(t, 4.8, 1.0)), 1, t, tent=1 - 0.5 * shrink + 0.5 * eo(p(t, 4.8, 1.0)))
    qp = eo(p(t, 3.3, 0.6))
    polyps(d, CX - 190, gy, 0.85, qp, t, grow=qp)
    # BACK arrow (above) and AGAIN arrow (below)
    qb = eio(p(t, 2.0, 1.3))
    arc_arrow(d, CX - 5, 1000, 260, 150, -0.35, -math.pi + 0.45, A(RED, 1), 12, qb)
    if qb > 0:
        show(L, chip('BACK', RED, 34, CREAM), CX - 5, 830, t, 2.4, kind='pop')
        rewind(d, CX - 5, 900, 0.7, A(RED, eo(p(t, 2.0, 0.4))))
    qa = eio(p(t, 4.7, 1.4))
    arc_arrow(d, CX - 5, 1080, 260, 170, math.pi - 0.2, 0.25, A(GOLD, 1), 12, qa)
    if qa > 0:
        show(L, chip('AND AGAIN', GOLD, 34), CX - 5, 1450, t, 5.3, kind='pop')


def s2(L, d, t, G, T):  # 7.0-13.55 "It's called the" 0.3-1.5 / "immortal" 1.5-2.4 / "jellyfish" 2.7-3.5 / "smaller than your little fingernail" 4.2-6.4
    water(d, G)
    show(L, chip('TURRITOPSIS DOHRNII', GOLD, 40), CX, 320, t, 0.3, kind='pop')
    show(L, timg('the', 'cardoi', 56, CREAM), CX, 405, t, 1.1)
    wobble(L, 'IMMORTAL', 'anton', 170, RED, CX, 525, t, G, 1.45)
    show(L, fit('JELLYFISH', 'anton', 120, CREAM), CX, 680, t, 2.65, kind='pop')
    # finger + ruler (smaller than a fingernail)
    qf = eo(p(t, 3.9, 0.7))
    if qf > 0:
        finger(d, CX, 1020 + (1 - qf) * 500, qf)
        mm = 60
        x0 = CX - mm * 4.5 / 2
        rq = eo(p(t, 4.4, 0.8))
        ruler(d, CX - mm * 5, 905, mm, 10, qf, rq)
        qj = eo(p(t, 4.9, 0.5))
        if qj > 0:
            # bracket = 4.5 mm
            d.line([(x0, 880), (x0 + mm * 4.5, 880)], fill=A(RED, qj), width=6)
            d.line([(x0, 866), (x0, 894)], fill=A(RED, qj), width=6)
            d.line([(x0 + mm * 4.5, 866), (x0 + mm * 4.5, 894)], fill=A(RED, qj), width=6)
            # to-scale jelly on the nail (bell ~ 4.5 mm = 270 px wide at this zoom -> s ~ 1.2 is too big; draw at bell = bracket)
            jelly(d, CX, 1170, 1.0, qj, t, tent=0.55)
    show(L, timg('smaller than your little fingernail', 'cardoi', 54, GOLD), CX, 790, t, 4.2)
    show(L, chip('BELL ≈ 4.5 MM', RED, 34, CREAM), CX, 1430, t, 5.2, kind='pop')


LADDER = [('GROW UP', 0.55, 'grow'), ('REPRODUCE', 1.65, 'eggs'), ('DIE.', 2.75, 'die')]


def s3(L, d, t, G, T):  # 13.55-16.9 "Most jellyfish" 0.25-0.95 / "grow up" 0.95-1.55 / "reproduce" 1.65-2.45 / "and die" 2.55-3.15
    water(d, G, 0.6)
    show(L, timg('Most jellyfish…', 'cardoi', 70, CREAM), CX, 330, t, 0.2)
    ys = [560, 840, 1120]
    for k, (lab, st, kind) in enumerate(LADDER):
        q = eo(p(t, st, 0.4))
        if q <= 0: continue
        y = ys[k]
        d.rounded_rectangle((150, y - 110, 890, y + 110), radius=26, fill=A((34, 26, 19), 0.9 * q),
                            outline=A(RED if kind == 'die' else GOLD, 0.7 * q), width=3)
        if kind == 'grow':
            gq = eo(p(t, st, 0.9))
            jelly(d, 300, y - 10, 0.25 + 0.35 * gq, q, t, tent=0.45)
        elif kind == 'eggs':
            jelly(d, 290, y - 10, 0.55, q, t, tent=0.45)
            for j in range(7):
                ph = ((t - st) * 0.8 + j / 7) % 1
                E(d, 360 + ph * 60 + 10 * math.sin(j * 2), y + 30 - ph * 80 + 14 * math.cos(j), 7, 7, A(CREAM, q * math.sin(math.pi * ph)))
        else:
            dq = eo(p(t, st + 0.2, 0.6))
            jelly(d, 300, y - 10 + dq * 30, 0.55, q, t, tent=0.45 - 0.3 * dq, pulse=1 - dq, col=DIM, gut=DIM, edge=DIM)
            if dq > 0:
                d.line([(240, y - 70), (360, y + 50)], fill=A(RED, dq), width=12)
                d.line([(360, y - 70), (240, y + 50)], fill=A(RED, dq), width=12)
        place(L, fit(lab, 'anton', 96, RED if kind == 'die' else CREAM, 420), 640, y, a=q)
        if k < 2:
            qa = eo(p(t, LADDER[k + 1][1] - 0.15, 0.3))
            if qa > 0:
                d.line([(640, y + 115), (640, y + 165)], fill=A(GOLD, qa), width=6)
                d.polygon([(626, y + 160), (654, y + 160), (640, y + 172)], fill=A(GOLD, qa))
    show(L, chip('ONE WAY ONLY', GOLD, 36), CX, 1340, t, 2.9, kind='pop')


def s4(L, d, t, G, T):  # 16.9-25.35 "But when this one is" 0.2-1.0 / "hurt" 1.0 / "starving" 1.7 / "old" 2.8 / "it shrinks" 3.5-4.2 / "pulls in its tentacles" 4.5-5.7 / "and sinks to the sea floor" 5.9-7.3 / "as a tiny blob" 7.4-8.3
    water(d, G)
    show(L, timg('But when this one is…', 'cardoi', 62, CREAM), CX, 320, t, 0.15, 3.3)
    for lab, st, x in (('HURT', 1.0, 195), ('STARVING', 1.7, 500), ('OLD', 2.8, 800)):
        show(L, chip(lab, RED, 40, CREAM), x, 425, t, st, 3.3, kind='pop')
    show(L, fit('IT SHRINKS', 'anton', 120, CREAM), CX, 340, t, 3.55, 4.35, kind='pop')
    show(L, fit('PULLS IN ITS TENTACLES', 'anton', 92, CREAM), CX, 340, t, 4.5, 5.75, kind='pop')
    show(L, fit('SINKS TO THE SEA FLOOR', 'anton', 92, CREAM), CX, 340, t, 5.95, 7.25, kind='pop')
    show(L, timg('…as a tiny blob.', 'cardoi', 72, GOLD), CX, 340, t, 7.45)
    gy = 1390
    seafloor(d, gy)
    # depth gauge
    d.line([(930, 640), (930, gy - 20)], fill=A(DIM, 0.8), width=4)
    for k in range(9):
        yy = 640 + k * (gy - 20 - 640) / 8
        d.line([(915, yy), (945, yy)], fill=A(DIM, 0.8), width=3)
    sh = eo(p(t, 3.5, 0.7))
    tn = 1 - eio(p(t, 4.5, 1.2))
    sk = eio(p(t, 5.9, 1.5))
    bq = eio(p(t, 7.0, 0.9))
    sc = 1.05 - 0.45 * sh
    stress = p(t, 1.0, 2.0)
    jy = lerp(780, gy - 6, sk)
    my = jy - 60 * sc
    d.polygon([(905, my), (880, my - 14), (880, my + 14)], fill=A(RED, 1))
    if bq < 1:
        jelly(d, CX - 20, jy, sc, 1 - bq, t, tent=tn, pulse=1 - 0.6 * stress, blobq=bq * 0.8)
    if bq > 0:
        blob(d, CX - 20, gy, 0.8, bq, t)
    # stress sparks while the chips land
    if 1.0 < t < 3.4:
        for k in range(6):
            ang = k * math.pi / 3 + t
            r = 150 + 20 * math.sin(t * 9 + k)
            d.line([(CX - 20 + math.cos(ang) * r, 700 + math.sin(ang) * r * 0.7),
                    (CX - 20 + math.cos(ang) * (r + 30), 700 + math.sin(ang) * (r + 30) * 0.7)], fill=A(RED, 0.6), width=5)


def s5(L, d, t, G, T):  # 25.35-34.05 "In about a day and a half" 0.25-1.65 / "the blob turns into a polyp" 1.85-3.95 / "its baby stage" 4.15-5.25 / "and that polyp grows" 5.55-6.95 / "brand new jellyfish" 6.95-8.35
    water(d, G)
    show(L, timg('In about…', 'cardoi', 62, CREAM), CX, 320, t, 0.2, 1.75)
    hq = eio(p(t, 0.3, 1.3))
    if t < 2.1:
        a = clamp((2.05 - t) / 0.3)
        place(L, timg(f'{int(round(36 * hq))} HOURS', 'anton', 170, GOLD), CX, 470, a=clamp(t * 4) * a)
        show(L, timg('a day and a half', 'cardoi', 54, CREAM), CX, 595, t, 1.0, 1.75)
        # clock face
        ca = clamp(t * 3) * a
        d.ellipse((CX - 70, 680, CX + 70, 820), outline=A(GOLD, ca), width=6)
        ang = -math.pi / 2 + hq * 2 * math.pi * 3
        d.line([(CX, 750), (CX + math.cos(ang) * 55, 750 + math.sin(ang) * 55)], fill=A(RED, ca), width=6)
        d.line([(CX, 750), (CX + math.cos(ang / 12 - 1.4) * 35, 750 + math.sin(ang / 12 - 1.4) * 35)], fill=A(CREAM, ca), width=6)
    show(L, timg('the blob turns into a', 'cardoi', 62, CREAM), CX, 320, t, 1.85, 5.4)
    show(L, fit('POLYP', 'anton', 170, RED), CX, 470, t, 3.3, 5.4, kind='pop')
    show(L, chip('= ITS BABY STAGE', GOLD, 40), CX, 610, t, 4.2, 5.4, kind='pop')
    show(L, timg('…which grows', 'cardoi', 62, CREAM), CX, 320, t, 5.6)
    show(L, fit('BRAND-NEW', 'anton', 140, GOLD), CX, 455, t, 6.9, kind='pop')
    show(L, fit('JELLYFISH', 'anton', 140, CREAM), CX, 600, t, 7.3, kind='pop')
    gy = 1390
    seafloor(d, gy)
    gr = eio(p(t, 2.0, 1.8))
    blob(d, CX, gy, 0.8, 1 - eo(p(t, 2.3, 1.0)), t)
    bud = eo(p(t, 5.6, 0.8))
    bpos = polyps(d, CX, gy, 1.25, gr, t, grow=gr, buds=bud)
    # detached jellies drifting up
    if t > 6.4:
        for k, (bx, by) in enumerate(bpos):
            life = t - 6.4 - k * 0.35
            if life <= 0: continue
            u = eo(clamp(life / 1.8))
            tx = bx + (k - 1.5) * 90 * u + 20 * math.sin(life * 2 + k)
            ty = lerp(by, 790 + (k % 2) * 90, u)
            jelly(d, tx, ty, 0.2 + 0.14 * u, 1, t + k, tent=0.5 + 0.4 * u)


def s6(L, d, t, G, T):  # 34.05-41.0 "A scientist in Japan" 0.35-1.85 / "reported his jellyfish doing this" 1.95-3.85 / "up to 10 times" 4.05-5.35 / "in just 2 years" 5.35-6.65
    water(d, G, 0.6)
    show(L, timg('A scientist in Japan', 'cardoi', 62, CREAM), CX, 320, t, 0.3)
    show(L, timg('reported his jellyfish doing this', 'cardoi', 50, GOLD), CX, 400, t, 1.95)
    show(L, timg('UP TO', 'cardob', 42, GOLD, track=6), CX, 485, t, 4.0)
    cq = p(t, 2.0, 2.6)
    n = max(1, int(math.ceil(10 * cq))) if t > 2.0 else 0
    if n:
        sc = 1 + 0.15 * max(0, 1 - ((t - 2.0) % 0.26) * 6) if n < 10 else 1 + 0.12 * max(0, 1 - (t - 4.6) * 4)
        place(L, timg(f'{n}×', 'anton', 190, RED), CX, 610, a=clamp((t - 2.0) * 5), s=sc)
    x0, y0, x1, y1 = 190, 760, 850, 1260
    qa = eo(p(t, 0.2, 0.6))
    tank(d, x0, y0, x1, y1, qa)
    # cycle inside the tank: fast while counting, slower afterwards
    if t < 2.0:
        u = 0.0
    elif t < 4.6:
        u = ((t - 2.0) / 0.26) % 1
    else:
        u = ((t - 4.6) / 1.4) % 1
    gyt = y1 - 60
    cx = (x0 + x1) / 2
    if u < 0.45:
        q = u / 0.45
        jelly(d, cx, lerp(940, gyt - 6, eio(q)), 0.75 - 0.35 * q, qa, t, tent=1 - q, blobq=q * 0.7)
    elif u < 0.6:
        blob(d, cx, gyt, 0.6, qa, t)
    else:
        q = (u - 0.6) / 0.4
        polyps(d, cx, gyt, 0.75, qa, t, grow=eo(clamp(q * 1.6)), buds=clamp(q * 2 - 1))
    # 24-month bar
    by = 1345
    tq = eio(p(t, 5.35, 1.0))
    d.rounded_rectangle((170, by, 870, by + 40), radius=20, fill=A(DIM, 0.4 * qa))
    if tq > 0.02:
        d.rounded_rectangle((170, by, 170 + 700 * tq, by + 40), radius=20, fill=A(GOLD, 1))
    for k in range(25):
        xx = 170 + k * 700 / 24
        d.line([(xx, by + 46), (xx, by + (64 if k % 12 == 0 else 54))], fill=A(CREAM, 0.6 * qa), width=3)
    show(L, fit('IN JUST 2 YEARS', 'anton', 80, CREAM), CX, 1460, t, 5.35, kind='pop')


def s7(L, d, t, G, T):  # 41.0-45.2 "So, can it live forever?" 0.2-1.7 / "In theory," 2.2-3.0 / "maybe." 3.4-3.9
    water(d, G)
    show(L, fit('SO… CAN IT LIVE', 'anton', 120, CREAM), CX, 380, t, 0.2, kind='pop')
    wobble(L, 'FOREVER?', 'anton', 190, RED, CX, 560, t, G, 1.15)
    q = eio(p(t, 1.1, 1.6))
    end = lemniscate(d, CX, 960, 300, q, A(GOLD, 1), 22)
    if end and q < 1:
        E(d, end[0], end[1], 18, 18, A(CREAM, 1))
    jelly(d, CX, 980 + math.sin(t * 2) * 10, 0.42, eo(p(t, 0.4, 0.5)), t, tent=0.8)
    show(L, timg('In theory…', 'cardoi', 72, CREAM), CX, 1270, t, 2.2)
    show(L, stamp('MAYBE.', RED, 90, -6), CX, 1410, t, 3.35, kind='pop')


def s8(L, d, t, G, T):  # 45.2-49.8 "In the wild" 0.4-1.1 / "fish" 1.4 / "turtles" 2.1 / "and sea slugs" 2.7-3.6 / "still eat it" 3.6-4.3
    water(d, G)
    show(L, fit('IN THE WILD', 'anton', 140, CREAM), CX, 350, t, 0.35, kind='pop')
    show(L, timg('…still eat it.', 'cardoi', 62, RED), CX, 490, t, 3.6)
    gy = 1380
    seafloor(d, gy)
    # tiny medusa in the middle, tiny polyp on the floor
    eat = p(t, 3.9, 0.25)
    jx, jy = CX + 40, 900
    jelly(d, jx, jy + math.sin(t * 2) * 8, 0.42, 1 - eat, t, tent=0.8)
    polyps(d, 890, gy, 0.5, 1, t, grow=1)
    qf = eo(p(t, 1.35, 1.0))
    if qf > 0:
        fx = lerp(-120, jx - 150, qf + 0.25 * eo(p(t, 3.5, 0.4)))
        fish(d, fx, 850, 1.1, 1, 1, t, gape=p(t, 3.3, 0.4))
        show(L, chip('FISH', CREAM, 34), 200, 960, t, 1.4, kind='pop')
    qt = eo(p(t, 2.05, 1.0))
    if qt > 0:
        turtle(d, lerp(1220, 780, qt), 1110, 1.0, 1, -1, t)
        show(L, chip('TURTLES', CREAM, 34), 790, 990, t, 2.1, kind='pop')
    qs = eo(p(t, 2.75, 1.4))
    if qs > 0:
        seaslug(d, lerp(-140, 560, qs), gy + 6, 0.9, 1, 1, t)
        show(L, chip('SEA SLUGS', CREAM, 34), 330, 1470, t, 2.85, kind='pop')
    if eat > 0 and eat < 1:
        for k in range(8):
            ang = k * math.pi / 4
            r = 40 + 80 * eat
            d.line([(jx + math.cos(ang) * r, jy + math.sin(ang) * r), (jx + math.cos(ang) * (r + 30), jy + math.sin(ang) * (r + 30))],
                   fill=A(GOLD, 1 - eat), width=5)


def s9(L, d, t, G, T):  # 49.8-53.95 "Scientists are now" 0.4-1.3 / "studying its genes" 1.3-2.6 / "for clues about aging" 2.6-4.0
    water(d, G, 0.6)
    show(L, chip('SCIENTISTS', GOLD, 44), CX, 320, t, 0.35, kind='pop')
    show(L, timg('are now studying its', 'cardoi', 60, CREAM), CX, 425, t, 1.1)
    wobble(L, 'GENES', 'anton', 170, RED, CX, 570, t, G, 2.05)
    show(L, timg('2022 genome study, PNAS', 'cardoi', 40, DIM), CX, 680, t, 2.3)
    qa = eo(p(t, 0.2, 0.7))
    helix(d, CX, 770, 1330, t, qa)
    my = lerp(830, 1260, 0.5 + 0.5 * math.sin(t * 1.4 - 1.2))
    magnifier(d, CX + 40, my, 110, eo(p(t, 1.4, 0.5)))
    show(L, timg('for clues about aging.', 'cardoi', 64, GOLD), CX, 1450, t, 2.65)


def s10(L, d, t, G, T):  # 53.95-58.4 "Follow" 0.25-0.55 / "for a fact that sounds made up" 0.55-2.55 / "every day" 2.95-3.65
    water(d, G)
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 390, t, 0.2)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 565, t, 0.5, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 725, t, 2.9)
    jelly(d, CX, 1080, 0.85, eo(p(t, 0.1, 0.5)), t, tent=0.8)
    rot = t * 1.2
    q = eo(p(t, 0.3, 0.8))
    arc_arrow(d, CX, 1100, 340, 300, rot, rot + 2.4, A(GOLD, 0.9), 12, q)
    arc_arrow(d, CX, 1100, 340, 300, rot + math.pi, rot + math.pi + 2.4, A(RED, 0.9), 12, q)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]
CUTS = [0.0, 7.0, 13.55, 16.9, 25.35, 34.05, 41.0, 45.2, 49.8, 53.95, 58.4]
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
