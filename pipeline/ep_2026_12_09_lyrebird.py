"""Superb lyrebird: the bird that can sound like a chainsaw (23:00 slot, 2026-12-09, animal-facts channel).
Devices: shape-drawn side-view lyrebird whose tail swings from a trailing train up into an upright lyre (outer
banded feathers + lacy filaments), oscilloscope waveforms (sawtooth chainsaw / bird chirps / camera clicks /
two-tone alarm) drawn as live polylines from the beak, eucalyptus + tree-fern forest silhouette strip, a lyre
instrument outline with plucked strings, a cassette tape with spinning reels and a 0->80% COPIED bar, a 'recorded
sounds' list of drawn objects (camera with flash burst, car with blinking lights, chainsaw with running chain teeth)
each with its own waveform, a zoo name tag + REPORTEDLY stamp with a tower crane swinging its load and a drill +
swinging hammer whose dotted sound waves travel into the bird, a music-player tracklist of copied forest birds
with a NOW PLAYING highlight stepping down, a spotlight cone for the twist, a courtship stage (male in display,
female walking off, a burst of ghost birds with '!' marks fleeing in panic, a dashed predator outline, a pause
icon as she stops and turns back).
Usage: python3 ep_2026_12_09_lyrebird.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-09-2300')
os.makedirs(R.HERE, exist_ok=True)

BR = (128, 94, 64)
BRD = (88, 63, 44)
BELLY = (166, 134, 100)
THROAT = (178, 112, 70)
TAILC = (206, 172, 128)
TAILD = (112, 80, 54)
FIL = (232, 216, 186)
LEAF = (64, 86, 58)
TRUNK = (70, 54, 40)
STEEL = (180, 176, 168)
GREEN = (120, 190, 110)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)
def lerp(a, b, q): return a + (b - a) * q
def mix(c1, c2, q): return tuple(int(lerp(a, b, clamp(q))) for a, b in zip(c1, c2))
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


def ell(cx, cy, rx, ry, ang, n=44):
    c, s = math.cos(ang), math.sin(ang)
    out = []
    for k in range(n):
        th = 2 * math.pi * k / n
        x, y = rx * math.cos(th), ry * math.sin(th)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


# ---------- lyrebird ----------
def lyrebird(d, cx, cy, s, a, face=1, beak=0.0, tail=0.0, female=False, sil=None, t=0.0, shimmer=0.0):
    """side view; (cx, cy) = point between the feet. tail 0 = trailing train, 1 = upright lyre.
    Returns the beak tip position."""
    if a <= 0: return (cx + face * 128 * s, cy - 238 * s)

    def C(c, extra=1.0):
        if sil is not None: return sil
        return A(c, a * extra)

    def P(x, y): return (cx + face * x * s, cy + y * s)
    def PP(pts): return [P(x, y) for x, y in pts]

    # ---- tail (behind everything)
    bx, by = -55, -150
    if female:
        phi = math.radians(168)
        dx, dy = math.cos(phi), math.sin(phi)
        px, py = -dy, dx
        Lt = 230
        poly = []
        for side in (1, -1):
            rng_ = range(13) if side == 1 else range(12, -1, -1)
            for i in rng_:
                u = i / 12
                off = side * (16 - 6 * u)
                poly.append((bx + dx * Lt * u + px * off, by + dy * Lt * u + py * off))
        d.polygon(PP(poly), fill=C(BRD))
    else:
        phi = math.radians(lerp(165, 268, tail))
        dx, dy = math.cos(phi), math.sin(phi)
        px, py = -dy, dx
        Lt = lerp(235, 300, tail)
        spread = 0.3 + 0.7 * tail
        # filaments
        for k in range(11):
            sk = lerp(-1, 1, k / 10) * 0.78
            pts = []
            for i in range(19):
                u = i / 18
                off = sk * (12 + 56 * math.sin(math.pi * u * 0.85)) * spread
                wig = math.sin(u * 9 + t * 3 + k) * 4 * shimmer
                al = Lt * 0.96 * u
                pts.append((bx + dx * al + px * (off + wig), by + dy * al + py * (off + wig)))
            d.line(PP(pts), fill=C(FIL, 0.55), width=max(1, int(3 * s)))
        # two outer lyre feathers
        for side in (-1, 1):
            pts = []
            for i in range(29):
                u = i / 28
                off = side * (14 + 62 * math.sin(math.pi * u * 0.85)
                              + 46 * max(0.0, (u - 0.78) / 0.22) ** 2) * spread
                al = Lt * u - 22 * max(0.0, (u - 0.86) / 0.14) ** 2
                pts.append((bx + dx * al + px * off, by + dy * al + py * off))
            P2 = PP(pts)
            d.line(P2, fill=C(TAILC), width=max(2, int(14 * s)), joint='curve')
            for i in range(3, 27, 3):
                X, Y = P2[i]
                E(d, X, Y, 6 * s, 6 * s, C(TAILD))
            X, Y = P2[-1]
            E(d, X, Y, 9 * s, 9 * s, C(TAILC))
    # ---- legs
    for (x0, y0, x1, y1) in ((5, -108, -6, -2), (26, -110, 30, -2)):
        d.line(PP([(x0, y0), (x1, y1)]), fill=C(BRD), width=max(2, int(8 * s)))
        d.line(PP([(x1 - 10, 0), (x1 + 24, 0)]), fill=C(BRD), width=max(2, int(6 * s)))
    # ---- body
    d.polygon(PP(ell(0, -150, 80, 52, math.radians(-18))), fill=C(BR))
    d.polygon(PP(ell(12, -128, 58, 26, math.radians(-14))), fill=C(BELLY, 0.9))
    d.polygon(PP(ell(-14, -160, 56, 30, math.radians(-12))), fill=C(BRD))
    # ---- neck + head
    d.line(PP([(40, -168), (70, -230)]), fill=C(BR), width=max(3, int(36 * s)))
    hx, hy = P(72, -238)
    E(d, hx, hy, 25 * s, 25 * s, C(BR))
    tx, ty = P(78, -218)
    E(d, tx, ty, 13 * s, 11 * s, C(THROAT, 0.9))
    # beak (lower mandible opens)
    d.polygon(PP([(90, -248), (130, -239), (92, -236)]), fill=C(INK, 0.9))
    ang = beak * 0.55
    ox, oy = 90, -237
    low = []
    for (x, y) in ((92, -236), (124, -234), (90, -230)):
        rx, ry = x - ox, y - oy
        low.append((ox + rx * math.cos(ang) - ry * math.sin(ang), oy + rx * math.sin(ang) + ry * math.cos(ang)))
    d.polygon(PP(low), fill=C(INK, 0.9))
    ex, ey = P(80, -245)
    E(d, ex, ey, 5.5 * s, 5.5 * s, C(INK))
    E(d, ex + face * 1.5 * s, ey - 1.5 * s, 1.8 * s, 1.8 * s, C(CREAM))
    return P(128, -238)


def songbird(d, x, y, s, flap, col, face=1):
    """small flying bird silhouette"""
    E(d, x, y, 16 * s, 8 * s, col)
    E(d, x + face * 15 * s, y - 4 * s, 7 * s, 7 * s, col)
    d.polygon([(x + face * 21 * s, y - 5 * s), (x + face * 30 * s, y - 3 * s), (x + face * 21 * s, y - 1 * s)], fill=col)
    d.polygon([(x - face * 14 * s, y), (x - face * 30 * s, y - 6 * s), (x - face * 28 * s, y + 6 * s)], fill=col)
    wy = -26 * flap
    d.polygon([(x - 6 * s, y - 2 * s), (x + 6 * s, y - 2 * s), (x - 6 * s, y + wy * s - 4 * s)], fill=col)
    d.polygon([(x - 2 * s, y - 2 * s), (x + 10 * s, y - 2 * s), (x - 14 * s, y + wy * 0.8 * s - 2 * s)], fill=col)


def hawk_outline(d, x, y, s, col, w=4):
    pts = [(-150, 10), (-60, -14), (-18, -22), (0, -42), (18, -22), (60, -14), (150, 10), (60, 4),
           (20, 10), (34, 56), (0, 46), (-34, 56), (-20, 10), (-60, 4)]
    P = [(x + a * s, y + b * s) for a, b in pts]
    # dashed outline
    for i in range(len(P)):
        a_, b_ = P[i], P[(i + 1) % len(P)]
        L_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        n = max(1, int(L_ / 18))
        for k in range(0, n, 2):
            u0, u1 = k / n, min(1, (k + 1) / n)
            d.line([(lerp(a_[0], b_[0], u0), lerp(a_[1], b_[1], u0)),
                    (lerp(a_[0], b_[0], u1), lerp(a_[1], b_[1], u1))], fill=col, width=w)


# ---------- sound ----------
def wave(d, x0, x1, y, amp, t, kind, col, w=4, step=4):
    n = max(2, int((x1 - x0) / step))
    pts = []
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        tap = math.sin(math.pi * u) ** 0.6
        if kind == 'saw':
            v = (((x * 0.075 + t * 26) % 1) * 2 - 1) * (0.65 + 0.35 * math.sin(x * 0.021 - t * 9))
        elif kind == 'chirp':
            v = math.sin(x * 0.32 + t * 22) * max(0.0, math.sin(x * 0.028 - t * 5)) ** 2
        elif kind == 'click':
            v = 0.0
            for xc in (0.3, 0.42):
                c = ((xc + t * 0.25) % 1)
                v += math.exp(-((u - c) / 0.012) ** 2) * (1 if xc < 0.35 else -0.8)
            v += 0.06 * math.sin(x * 0.9)
        elif kind == 'alarm':
            v = math.sin(x * (0.07 + 0.05 * (math.sin(t * 7) > 0)) + t * 30)
        else:
            v = math.sin(x * 0.2 + t * 10) * 0.3
        pts.append((x, y - v * amp * tap))
    d.line(pts, fill=col, width=w)


def sound_arcs(d, x, y, r0, n, t, col, face=1, a=1.0):
    for k in range(n):
        ph = ((t * 1.6) + k / n) % 1
        r = r0 + ph * 70
        al = a * math.sin(math.pi * ph)
        bb = (x - r, y - r, x + r, y + r)
        if face > 0: d.arc(bb, -40, 40, fill=A(GOLD, al), width=5)
        else: d.arc(bb, 140, 220, fill=A(GOLD, al), width=5)


# ---------- objects ----------
def camera(d, x, y, s, a, flash=0.0):
    col = A(CREAM, a)
    d.rounded_rectangle((x - 70 * s, y - 42 * s, x + 70 * s, y + 46 * s), radius=int(12 * s), fill=col)
    d.rounded_rectangle((x - 28 * s, y - 62 * s, x + 18 * s, y - 38 * s), radius=int(6 * s), fill=col)
    d.rectangle((x + 34 * s, y - 54 * s, x + 54 * s, y - 42 * s), fill=A(RED, a))
    E(d, x, y + 4 * s, 34 * s, 34 * s, A(INK, a))
    E(d, x, y + 4 * s, 22 * s, 22 * s, A(DIM, a))
    E(d, x - 7 * s, y - 3 * s, 6 * s, 6 * s, A(CREAM, a * 0.8))
    if flash > 0:
        fx, fy = x - 5 * s, y - 50 * s
        for k in range(8):
            th = k * math.pi / 4
            r1, r2 = 30 * s, (30 + 60 * flash) * s
            d.line([(fx + math.cos(th) * r1, fy + math.sin(th) * r1),
                    (fx + math.cos(th) * r2, fy + math.sin(th) * r2)], fill=A(GOLD, a * flash), width=5)


def car(d, x, y, s, a, t, on=True):
    col = A(CREAM, a)
    d.rounded_rectangle((x - 105 * s, y - 14 * s, x + 105 * s, y + 30 * s), radius=int(14 * s), fill=col)
    d.polygon([(x - 62 * s, y - 12 * s), (x - 38 * s, y - 50 * s), (x + 40 * s, y - 50 * s), (x + 66 * s, y - 12 * s)], fill=col)
    d.polygon([(x - 50 * s, y - 14 * s), (x - 32 * s, y - 42 * s), (x - 4 * s, y - 42 * s), (x - 4 * s, y - 14 * s)], fill=A(INK, a))
    d.polygon([(x + 4 * s, y - 14 * s), (x + 4 * s, y - 42 * s), (x + 36 * s, y - 42 * s), (x + 54 * s, y - 14 * s)], fill=A(INK, a))
    for wx in (-62, 62):
        E(d, x + wx * s, y + 30 * s, 22 * s, 22 * s, A(INK, a))
        E(d, x + wx * s, y + 30 * s, 10 * s, 10 * s, A(DIM, a))
    blink = on and (int(t * 6) % 2 == 0)
    lc = A(RED if blink else GOLD, a)
    E(d, x + 98 * s, y - 2 * s, 9 * s, 7 * s, lc)
    E(d, x - 98 * s, y - 2 * s, 9 * s, 7 * s, A(GOLD if blink else RED, a))
    if blink:
        for k in range(3):
            th = -0.5 + k * 0.5
            d.line([(x + 112 * s, y - 2 * s), (x + 112 * s + math.cos(th) * 34 * s, y - 2 * s + math.sin(th) * 34 * s)],
                   fill=A(GOLD, a), width=4)


def chainsaw(d, x, y, s, a, t, run=1.0):
    jit = math.sin(t * 70) * 2.5 * run
    x += jit; y += math.cos(t * 63) * 1.5 * run
    bar = A(STEEL, a)
    d.rounded_rectangle((x - 6 * s, y - 18 * s, x + 150 * s, y + 18 * s), radius=int(18 * s), fill=bar)
    # chain teeth moving
    off = (t * 120 * run) % 18
    for k in range(-1, 10):
        tx = x + (4 + k * 18 + off) * s
        if tx > x + 140 * s: continue
        d.polygon([(tx, y - 18 * s), (tx + 9 * s, y - 27 * s), (tx + 12 * s, y - 18 * s)], fill=A(DIM, a))
        tx2 = x + (140 - k * 18 - off) * s
        if tx2 < x: continue
        d.polygon([(tx2, y + 18 * s), (tx2 - 9 * s, y + 27 * s), (tx2 - 12 * s, y + 18 * s)], fill=A(DIM, a))
    d.rounded_rectangle((x - 100 * s, y - 44 * s, x + 10 * s, y + 40 * s), radius=int(16 * s), fill=A(RED, a))
    d.rectangle((x - 80 * s, y - 20 * s, x - 20 * s, y + 10 * s), fill=A(INK, a * 0.6))
    for k in range(4):
        d.line([(x - 74 * s + k * 16 * s, y - 14 * s), (x - 74 * s + k * 16 * s, y + 4 * s)], fill=A(DIM, a), width=3)
    d.arc((x - 80 * s, y - 92 * s, x + 4 * s, y - 20 * s), 180, 360, fill=A(CREAM, a), width=max(3, int(10 * s)))
    d.arc((x - 150 * s, y - 30 * s, x - 70 * s, y + 38 * s), 90, 270, fill=A(CREAM, a), width=max(3, int(10 * s)))


def drill(d, x, y, s, a, t, run=1.0):
    col = A(GOLD, a)
    d.rounded_rectangle((x - 60 * s, y - 30 * s, x + 40 * s, y + 10 * s), radius=int(14 * s), fill=col)
    d.polygon([(x - 40 * s, y + 6 * s), (x - 10 * s, y + 6 * s), (x - 20 * s, y + 70 * s), (x - 52 * s, y + 70 * s)], fill=col)
    d.rectangle((x - 56 * s, y + 58 * s, x - 14 * s, y + 80 * s), fill=A(INK, a * 0.8))
    d.rectangle((x + 40 * s, y - 22 * s, x + 62 * s, y + 2 * s), fill=A(STEEL, a))
    d.line([(x + 62 * s, y - 10 * s), (x + 116 * s, y - 10 * s)], fill=A(STEEL, a), width=max(2, int(7 * s)))
    off = (t * 60 * run) % 10
    for k in range(5):
        xx = x + (66 + k * 10 + off) * s
        if xx < x + 112 * s:
            d.line([(xx, y - 15 * s), (xx + 5 * s, y - 5 * s)], fill=A(DIM, a), width=2)


def hammer(d, x, y, s, a, ang):
    c, sn = math.cos(ang), math.sin(ang)

    def T(px, py): return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    d.polygon([T(-6, 0), T(6, 0), T(6, -110), T(-6, -110)], fill=A(TAILC, a))
    d.polygon([T(-34, -110), T(30, -110), T(30, -142), T(-34, -142)], fill=A(STEEL, a))
    d.polygon([T(30, -114), T(46, -118), T(46, -134), T(30, -138)], fill=A(STEEL, a))


def crane(d, x, by, s, a, t):
    col = A(GOLD, a * 0.85)
    top = by - 640 * s
    d.line([(x - 18 * s, by), (x - 18 * s, top)], fill=col, width=5)
    d.line([(x + 18 * s, by), (x + 18 * s, top)], fill=col, width=5)
    n = 14
    for k in range(n):
        y0 = by - k * (by - top) / n; y1 = by - (k + 1) * (by - top) / n
        d.line([(x - 18 * s, y0), (x + 18 * s, y1)], fill=col, width=3)
    jl, jr = x - 330 * s, x + 130 * s
    d.line([(jl, top), (jr, top)], fill=col, width=6)
    d.line([(jl, top + 26 * s), (x, top + 26 * s)], fill=col, width=3)
    for k in range(10):
        xx = jl + k * (x - jl) / 10
        d.line([(xx, top), (xx + (x - jl) / 20, top + 26 * s)], fill=col, width=2)
    d.line([(x, top - 70 * s), (jl + 40 * s, top)], fill=col, width=3)
    d.line([(x, top - 70 * s), (jr, top)], fill=col, width=3)
    d.line([(x, top - 70 * s), (x, top)], fill=col, width=5)
    d.rectangle((jr - 60 * s, top + 4 * s, jr, top + 44 * s), fill=A(DIM, a))
    # cable + swinging load
    hx = jl + 90 * s
    sw = math.sin(t * 1.8) * 0.12
    Lc = 300 * s
    lx, ly = hx + math.sin(sw) * Lc, top + math.cos(sw) * Lc
    d.line([(hx, top), (lx, ly)], fill=A(CREAM, a * 0.8), width=2)
    d.rectangle((lx - 50 * s, ly, lx + 50 * s, ly + 34 * s), fill=A(BRD, a), outline=A(GOLD, a), width=3)


def hazard_strip(d, y, a=1.0, x0=90, x1=990, h=26):
    d.rectangle((x0, y, x1, y + h), fill=A(INK, a))
    x = x0 - h
    while x < x1:
        d.polygon([(max(x0, x), y), (min(x1, x + h), y), (min(x1, x + 2 * h), y + h), (max(x0, x + h), y + h)],
                  fill=A(GOLD, a * 0.9))
        x += 2 * h


@functools.lru_cache(None)
def forest(y0=1290, seed=4):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for layer, (col, al) in enumerate(((LEAF, 0.45), ((44, 60, 40), 0.85))):
        x = 60 + layer * 60
        while x < 1030:
            if rnd.random() < 0.55:  # eucalypt: tall pale trunk + clumps
                hgt = rnd.uniform(380, 620) * (0.75 + 0.25 * layer)
                d.line([(x, y0 + 30), (x + rnd.uniform(-20, 20), y0 - hgt)], fill=A(TRUNK if layer else DIM, al), width=10)
                for k in range(5):
                    cx = x + rnd.uniform(-90, 90); cy = y0 - hgt + rnd.uniform(-40, 120)
                    E(d, cx, cy, rnd.uniform(50, 90), rnd.uniform(26, 44), A(col, al))
            else:  # tree fern
                hgt = rnd.uniform(140, 260)
                d.line([(x, y0 + 30), (x, y0 - hgt)], fill=A(TRUNK, al), width=12)
                for k in range(9):
                    th = math.pi + k * math.pi / 8
                    pts = []
                    for i in range(8):
                        u = i / 7
                        r = 150 * u
                        pts.append((x + math.cos(th) * r, y0 - hgt + math.sin(th) * r * 0.6 + 60 * u * u))
                    d.line(pts, fill=A(col, al), width=6)
            x += rnd.uniform(90, 170)
    d.rectangle((60, y0 + 20, 1020, y0 + 80), fill=A((40, 30, 22), 0.9))
    return im


def lyre_instrument(d, x, y, s, a, t, pluck=0.0):
    col = A(GOLD, a)
    w = max(3, int(12 * s))
    for side in (-1, 1):
        pts = []
        for i in range(25):
            u = i / 24
            off = side * (34 + 60 * math.sin(math.pi * u * 0.85) + 36 * max(0.0, (u - 0.78) / 0.22) ** 2)
            pts.append((x + off * s, y - (240 * u - 18 * max(0.0, (u - 0.86) / 0.14) ** 2) * s))
        d.line(pts, fill=col, width=w, joint='curve')
    d.line([(x - 80 * s, y - 196 * s), (x + 80 * s, y - 196 * s)], fill=col, width=w)
    d.rounded_rectangle((x - 50 * s, y - 14 * s, x + 50 * s, y + 18 * s), radius=int(10 * s), fill=col)
    for k in range(5):
        sx = x + (-36 + k * 18) * s
        vib = math.sin(t * 60 + k) * 4 * pluck * math.exp(-k * 0.2)
        d.line([(sx, y - 196 * s), (sx + vib, y - 100 * s), (sx, y - 10 * s)], fill=A(CREAM, a * 0.85), width=3)


def cassette(d, x, y, s, a, t, spin=1.0):
    w, h = 300 * s, 190 * s
    d.rounded_rectangle((x - w, y - h, x + w, y + h), radius=int(26 * s), fill=A((52, 40, 30), a), outline=A(GOLD, a), width=5)
    d.rounded_rectangle((x - w + 34 * s, y - h + 28 * s, x + w - 34 * s, y + 46 * s), radius=int(14 * s), fill=A(CREAM, a * 0.92))
    d.rectangle((x - w + 34 * s, y - h + 28 * s, x + w - 34 * s, y - h + 62 * s), fill=A(RED, a))
    d.rounded_rectangle((x - 150 * s, y - 52 * s, x + 150 * s, y + 30 * s), radius=int(36 * s), fill=A(INK, a))
    for k, rx in enumerate((-100, 100)):
        cx_ = x + rx * s; cy_ = y - 11 * s
        rr = (34 if k == 0 else 26) * s
        E(d, cx_, cy_, rr + 10 * s, rr + 10 * s, A(TRUNK, a))
        E(d, cx_, cy_, 22 * s, 22 * s, A(CREAM, a))
        for j in range(6):
            th = t * 6 * spin * (1 if k else 1) + j * math.pi / 3
            d.line([(cx_, cy_), (cx_ + math.cos(th) * 20 * s, cy_ + math.sin(th) * 20 * s)], fill=A(INK, a), width=4)
    d.polygon([(x - 120 * s, y + h), (x - 90 * s, y + 110 * s), (x + 90 * s, y + 110 * s), (x + 120 * s, y + h)], fill=A((70, 56, 42), a))
    for sx in (-w + 22 * s, w - 22 * s):
        for sy in (-h + 18 * s, h - 18 * s):
            E(d, x + sx, y + sy, 7 * s, 7 * s, A(DIM, a))


def pause_icon(d, x, y, a):
    d.rounded_rectangle((x - 30, y - 36, x - 10, y + 36), radius=6, fill=A(CREAM, a))
    d.rounded_rectangle((x + 10, y - 36, x + 30, y + 36), radius=6, fill=A(CREAM, a))


def stage_ground(d, y, a=1.0):
    d.rectangle((90, y, 990, y + 12), fill=A((72, 54, 38), a))
    rnd = random.Random(8)
    for k in range(30):
        px = rnd.uniform(100, 980)
        E(d, px, y + rnd.uniform(18, 60), rnd.uniform(6, 14), rnd.uniform(3, 6), A(LEAF, 0.55 * a))


def talk(t, rate=9.0, on=True):
    return (0.5 + 0.5 * math.sin(t * rate)) if on else 0.0


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-2.7 "This bird" 0.2-0.7 / "can sound exactly like" 0.7-1.8 / "a chainsaw." 1.8-2.6
    pop(L, timg('THIS BIRD', 'anton', 170, CREAM), CX, 390, t, -0.5, 0.35)
    rise(L, timg('can sound exactly like', 'cardoi', 66, GOLD), CX, 555, t, 0.65, 0.4)
    wobble(L, 'A CHAINSAW.', 'anton', 175, RED, CX, 730, t, G, 1.75)
    stage_ground(d, 1440)
    bx, by = lyrebird(d, 420, 1440, 1.25, 1, face=1, beak=0.35 + 0.65 * talk(t, 14), tail=0.0, t=t)
    on = eo(p(t, 0.0, 0.6))
    wave(d, bx + 10, bx + 10 + (930 - bx) * on, by, 60 + 30 * p(t, 1.7, 0.4), t, 'saw', A(RED, 0.95), w=5)
    q = eo(p(t, 1.8, 0.45))
    if q > 0:
        chainsaw(d, 770, 960 + (1 - q) * 40, 1.1, q, t)
        place(L, timg('=', 'anton', 100, GOLD), 760, 1050, a=q)


def s2(L, d, t, G, T):  # 2.7-8.6 "superb lyrebird" 0.5-1.7 / "SE Australia" 1.8-3.0 / "named for a tail" 3.1-4.2 / "shaped like an ancient harp" 4.2-5.9
    show(L, chip('SUPERB LYREBIRD', GOLD, 52), CX, 330, t, 0.45, kind='pop')
    show(L, timg('of south-eastern Australia', 'cardoi', 58, CREAM), CX, 445, t, 1.75, 3.0)
    show(L, timg('Named for its tail…', 'cardoi', 62, CREAM), CX, 445, t, 3.25)
    show(L, fit('…shaped like a LYRE', 'anton', 110, CREAM), CX, 590, t, 4.3)
    show(L, timg('an ancient harp', 'cardoi', 50, GOLD), CX, 700, t, 5.0)
    fa = eo(p(t, 0.0, 0.8))
    place(L, forest(), W / 2, H / 2, a=fa * (1 - 0.4 * p(t, 3.1, 0.6)))
    tl = eio(p(t, 3.2, 1.3))
    lyrebird(d, 400, 1440, 1.05, 1, face=1, beak=0.0, tail=tl, t=t, shimmer=tl)
    q = eo(p(t, 4.6, 0.6))
    if q > 0:
        lyre_instrument(d, 830, 1290, 0.95, q, t, pluck=max(0, 1 - (t - 5.3) * 2) if t > 5.3 else 0)
        # dotted link between tail and instrument
        for k in range(7):
            xx = lerp(560, 730, k / 6)
            E(d, xx, 1060 + 10 * math.sin(k), 5, 5, A(GOLD, q * 0.8))
        show(L, chip('LYRE', GOLD, 34), 830, 1360, t, 4.8, kind='pop')


def s3(L, d, t, G, T):  # 8.6-11.75 "Around 80%" 0.2-1.2 / "of its song" 1.2-1.8 / "is copied sounds" 1.8-2.9
    q = eio(p(t, 0.2, 1.0))
    n = int(round(80 * q))
    show(L, timg('AROUND', 'cardob', 50, GOLD, track=8), CX, 330, t, 0.1)
    place(L, timg(f'{n}%', 'anton', 230, RED), CX, 500, a=clamp(t * 4))
    show(L, timg('of its song is copied sounds', 'cardoi', 58, CREAM), CX, 670, t, 1.2)
    cassette(d, CX, 1000, 1.0, eo(p(t, 0.0, 0.4)), t, spin=1.0)
    place(L, timg('LYREBIRD MIX', 'anton', 52, INK, shadow=False), CX, 857, a=eo(p(t, 0.0, 0.4)))
    # bar
    x0, x1, y = 180, 860, 1310
    d.rounded_rectangle((x0, y, x1, y + 56), radius=28, fill=A(DIM, 0.45))
    xe = lerp(x0, x1, 0.8 * q)
    if q > 0.02:
        d.rounded_rectangle((x0, y, xe, y + 56), radius=28, fill=A(RED, 1))
    show(L, timg('COPIED', 'cardob', 40, CREAM, track=4), (x0 + xe) / 2, y + 28, t, 1.8)
    show(L, timg('OWN', 'cardob', 34, CREAM, track=4), lerp(x0, x1, 0.9), y + 28, t, 2.0)
    # chirp waveform under
    wave(d, 200, 840, 1440, 34, t, 'chirp', A(GOLD, 0.8 * eo(p(t, 0.3, 0.5))), w=4)


def s4(L, d, t, G, T):  # 11.75-20.0 "raised around people" 0.45-2.25 / "have copied" -2.85 / "camera shutters" 2.85-3.85 / "car alarms" 4.25-5.25 / "and, yes," 5.65-6.85 / "chainsaws" 7.25-8.05
    show(L, timg('Lyrebirds raised around people', 'cardoi', 58, CREAM), CX, 320, t, 0.35)
    show(L, chip('MOSTLY ZOO BIRDS', DIM, 34, CREAM), CX, 420, t, 1.2, kind='pop')
    # REC indicator
    if t > 2.2:
        rec_on = (t * 2) % 1 < 0.6
        E(d, 300, 525, 14, 14, A(RED, 1 if rec_on else 0.35))
        place(L, timg('have copied:', 'cardoi', 58, GOLD), CX + 20, 525, a=eo(p(t, 2.2, 0.4)))
    rows = [('CAMERA SHUTTERS', 2.85, 700, 'click'), ('CAR ALARMS', 4.25, 940, 'alarm'), ('CHAINSAWS', 7.25, 1200, 'saw')]
    for k, (lab, st, y, kind) in enumerate(rows):
        q = eo(p(t, st, 0.45))
        if q <= 0: continue
        xo = (1 - q) * -200
        col = RED if kind == 'saw' else CREAM
        if kind == 'click':
            fl = max(0.0, 1 - ((t - st) % 1.6) * 4) if t > st else 0
            camera(d, 250 + xo, y, 0.95, q, flash=fl)
        elif kind == 'alarm':
            car(d, 250 + xo, y, 0.9, q, t)
        else:
            chainsaw(d, 270 + xo, y, 0.85, q, t)
        place(L, fit(lab, 'anton', 76 if kind != 'saw' else 92, col, 420), 650, y - 38, a=q)
        wave(d, 460, 860, y + 40, 28, t, kind, A(GOLD if kind != 'saw' else RED, q), w=4)
    show(L, timg('…and, yes…', 'cardoi', 64, GOLD), CX, 1110, t, 5.65, 7.0, fo=0.25)
    # little bird at the bottom right, beak going
    lyrebird(d, 520, 1500, 0.5, eo(p(t, 0.2, 0.5)), face=1, beak=talk(t, 12), tail=0.0, t=t)


def s5(L, d, t, G, T):  # 20.0-26.0 "One zoo bird" 0.3-1.2 / "named Chook" 1.4-2.3 / "reportedly" 2.5-3.1 / "drills" 3.5 / "hammers" 4.0 / "building site next door" 4.4-5.8
    show(L, timg('One zoo bird, named…', 'cardoi', 58, CREAM), CX, 320, t, 0.25)
    # name tag on a string
    q = eo(p(t, 1.35, 0.5))
    if q > 0:
        sw = math.sin((t - 1.35) * 5) * 0.08 * max(0, 1 - (t - 1.35) * 0.6)
        tag = timg('CHOOK', 'anton', 120, INK, shadow=False)
        im = Image.new('RGBA', (tag.width + 60, tag.height + 30), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=20, fill=GOLD + (255,))
        E(dd, 34, im.height / 2, 11, 11, INK + (255,))
        im.alpha_composite(tag, (40, 12))
        im = im.rotate(math.degrees(sw), resample=Image.BICUBIC, expand=True)
        d.line([(CX - 160, 400), (CX - 150, 430)], fill=A(CREAM, q), width=3)
        place(L, im, CX, 490 + (1 - q) * -60, a=q)
    show(L, stamp('REPORTEDLY', RED, 54), 815, 610, t, 2.45, kind='pop')
    show(L, timg('Adelaide Zoo, Australia', 'cardoi', 44, GOLD), CX, 675, t, 1.6)
    hazard_strip(d, 1420, eo(p(t, 0.0, 0.5)))
    crane(d, 820, 1420, 1.0, eo(p(t, 0.0, 0.6)), t)
    # tools
    qd = eo(p(t, 3.45, 0.4))
    if qd > 0:
        drill(d, 640, 1110, 1.1, qd, t, run=1.0 if 3.5 < t < 5.6 else 0.0)
        show(L, timg('DRILLS', 'anton', 64, GOLD), 690, 1010, t, 3.5)
    qh = eo(p(t, 3.95, 0.4))
    if qh > 0:
        ang = -0.9 + 0.9 * abs(math.sin((t - 3.95) * 5))
        hammer(d, 800, 1330, 1.0, qh, ang)
        show(L, timg('HAMMERS', 'anton', 64, GOLD), 830, 1170, t, 4.0)
    # bird listening, then echoing
    bx, by = lyrebird(d, 250, 1420, 0.75, 1, face=1, beak=talk(t, 13, t > 4.6), tail=0.0, t=t)
    if t > 3.6:
        for k in range(6):
            ph = ((t - 3.6) * 0.9 + k / 6) % 1
            xx = lerp(600, bx + 20, ph); yy = lerp(1150, by, ph) - math.sin(math.pi * ph) * 60
            E(d, xx, yy, 7, 7, A(GOLD, math.sin(math.pi * ph)))
    show(L, timg('from a building site next door', 'cardoi', 50, CREAM), CX, 1500, t, 4.4)


TRACKS = [('round', 0.0), ('crest', 1.0), ('longtail', 2.0), ('bigbeak', 3.0), ('small', 4.0)]


def track_icon(d, x, y, kind, col):
    if kind == 'round':
        E(d, x, y, 22, 18, col); E(d, x + 18, y - 12, 11, 11, col)
    elif kind == 'crest':
        E(d, x, y, 22, 14, col); E(d, x + 20, y - 10, 10, 10, col)
        d.polygon([(x + 16, y - 18), (x + 12, y - 34), (x + 24, y - 20)], fill=col)
    elif kind == 'longtail':
        E(d, x, y, 18, 11, col); E(d, x + 17, y - 8, 9, 9, col)
        d.polygon([(x - 14, y), (x - 44, y + 14), (x - 40, y + 20)], fill=col)
    elif kind == 'bigbeak':
        E(d, x, y, 22, 16, col); E(d, x + 18, y - 10, 12, 12, col)
        d.polygon([(x + 26, y - 14), (x + 50, y - 8), (x + 26, y - 4)], fill=col)
    else:
        E(d, x, y, 14, 10, col); E(d, x + 12, y - 7, 7, 7, col)


def s6(L, d, t, G, T):  # 26.0-30.85 "In the wild" 0.2-1.0 / "males mostly copy" 1.1-2.3 / "other forest birds" 2.3-3.3 / "one after another" 3.5-4.6
    pop(L, timg('IN THE WILD', 'anton', 150, CREAM), CX, 340, t, 0.15)
    show(L, timg('males mostly copy other forest birds', 'cardoi', 52, GOLD), CX, 480, t, 1.1)
    place(L, forest(1500, 7), W / 2, H / 2, a=0.35 * eo(p(t, 0, 0.5)))
    # player panel
    q = eo(p(t, 0.4, 0.5))
    if q <= 0: return
    px0, py0, px1 = 150, 600, 890
    rh = 128
    d.rounded_rectangle((px0, py0, px1, py0 + 90 + rh * 5), radius=26, fill=A((30, 23, 17), 0.94 * q), outline=A(GOLD, 0.7 * q), width=3)
    place(L, timg('NOW PLAYING · MALE LYREBIRD', 'cardob', 30, GOLD, track=3, shadow=False), CX, py0 + 44, a=q)
    cur = -1
    if t > 3.4: cur = min(4, int((t - 3.4) / 0.32))
    if t > 1.2 and cur < 0: cur = 0
    for k, (kind, _) in enumerate(TRACKS):
        y = py0 + 90 + rh * k + rh / 2
        qa = eo(p(t, 0.6 + k * 0.12, 0.35)) * q
        if qa <= 0: continue
        act = (k == cur)
        if act:
            d.rounded_rectangle((px0 + 14, y - rh / 2 + 8, px1 - 14, y + rh / 2 - 8), radius=18, fill=A(RED, 0.85 * qa))
        track_icon(d, px0 + 70, y + 4, kind, A(CREAM if act else TAILC, qa))
        place(L, timg(f'COPIED SONG {k + 1}', 'anton', 44, CREAM if act else (200, 186, 160), shadow=False), 400, y - 18, a=qa)
        wave(d, 290, 520, y + 30, 14 if act else 6, t, 'chirp', A(GOLD, qa), w=3)
        # play / bars
        if act:
            for j in range(4):
                hh = 12 + 22 * abs(math.sin(t * 9 + j))
                d.rectangle((760 + j * 18, y + 20 - hh, 770 + j * 18, y + 20), fill=A(CREAM, qa))
        else:
            d.polygon([(770, y - 16), (770, y + 16), (798, y)], fill=A(DIM, qa))
    show(L, timg('…one after another.', 'cardoi', 58, CREAM), CX, 1400, t, 3.5)


def s7(L, d, t, G, T):  # 30.85-32.9 "But here's the strangest part." 0.25-1.95 (strangest 0.85)
    q = eo(p(t, 0.0, 0.6))
    d.polygon([(CX - 90, 160), (CX + 90, 160), (CX + 430, 1500), (CX - 430, 1500)], fill=A(GOLD, 0.10 * q))
    d.polygon([(CX - 50, 160), (CX + 50, 160), (CX + 260, 1500), (CX - 260, 1500)], fill=A(GOLD, 0.08 * q))
    E(d, CX, 1500, 430, 60, A(GOLD, 0.16 * q))
    show(L, timg("But here's the", 'cardoi', 80, CREAM), CX, 640, t, 0.2)
    wobble(L, 'STRANGEST', 'anton', 190, RED, CX, 820, t, G, 0.8)
    pop(L, timg('PART.', 'anton', 190, CREAM), CX, 1010, t, 1.3)
    lyrebird(d, CX - 20, 1500, 0.6, eo(p(t, 0.3, 0.5)), face=1, sil=A((10, 8, 6), 0.9 * q), tail=1.0, t=t)


FLOCK = [(random.Random(k).uniform(-1, 1), random.Random(k + 50).uniform(0.4, 1.0), random.Random(k + 90).random())
         for k in range(16)]


def s8(L, d, t, G, T):  # 32.9-42.25 "female tries to leave" 0.1-1.7 / "male can fake" 1.9-2.8 / "flock of panicked birds" 2.8-4.8 / "predator were close" 5.0-6.5 / "Scientists think it may" 6.8-7.8 / "trick her into staying" 7.8-9.2
    gy = 1440
    stage_ground(d, gy)
    # --- header texts in three phases
    show(L, timg('When a female tries to leave…', 'cardoi', 58, CREAM), CX, 320, t, 0.05, 2.7)
    show(L, fit('HE FAKES A WHOLE FLOCK', 'anton', 100, CREAM), CX, 330, t, 2.45, 6.55, kind='pop')
    show(L, timg('of panicked birds', 'cardoi', 60, RED), CX, 445, t, 3.6, 6.55)
    show(L, timg('as if a predator were close', 'cardoi', 52, GOLD), CX, 535, t, 5.0, 6.55)
    show(L, chip('SCIENTISTS THINK', GOLD, 36), CX, 320, t, 6.8, kind='pop')
    show(L, fit('IT MAY TRICK HER', 'anton', 110, CREAM), CX, 440, t, 7.75, kind='pop')
    show(L, fit('INTO STAYING.', 'anton', 110, RED), CX, 565, t, 8.3, kind='pop')
    # --- female: walks away, stops, turns back
    walk = eio(p(t, 0.2, 2.2))
    turn = t > 6.3
    fx = lerp(640, 790, walk)
    bob = math.sin(t * 9) * 4 if 0.2 < t < 2.4 else 0
    lyrebird(d, fx, gy + bob * 0, 0.78, 1, face=-1 if turn else 1, female=True, t=t)
    qa = p(t, 0.3, 0.4) * (1 - p(t, 2.6, 0.3))
    if qa > 0:
        d.line([(fx + 120, 1170), (fx + 190, 1170)], fill=A(GOLD, qa), width=6)
        d.polygon([(fx + 190, 1155), (fx + 215, 1170), (fx + 190, 1185)], fill=A(GOLD, qa))
    qp = p(t, 5.6, 0.3) * (1 - p(t, 7.0, 0.4))
    if qp > 0: pause_icon(d, fx, 1100, qp)
    if t > 7.0:
        for k in range(3):
            ph = ((t - 7.0) * 0.7 + k / 3) % 1
            E(d, lerp(fx - 60, 330, ph), 1150 - math.sin(math.pi * ph) * 40, 6, 6, A(RED, 0.8 * math.sin(math.pi * ph)))
    # --- male in display, singing the fake flock
    singing = 1.9 < t < 6.6
    bx, by = lyrebird(d, 300, gy, 0.95, 1, face=1, beak=talk(t, 15, singing), tail=1.0, t=t, shimmer=1.0)
    if singing: sound_arcs(d, bx, by, 20, 3, t, GOLD, a=0.9)
    # ghost flock bursting out of his beak
    if t > 2.8:
        for k, (dx, sp, ph) in enumerate(FLOCK):
            life = (t - 2.8 - ph * 1.2)
            if life <= 0 or t > 7.2: continue
            u = clamp(life / 2.4)
            x = bx + 40 + u * (180 + 420 * sp) + math.sin(life * 7 + k) * 30
            y = by - 60 - u * (300 + 260 * dx) + math.cos(life * 9 + k) * 40
            al = 0.75 * clamp(life * 3) * (1 - p(t, 6.7, 0.5))
            songbird(d, x, y, 1.3, 0.5 + 0.5 * math.sin(t * 22 + k), A(CREAM, al), face=1 if k % 2 else -1)
            if k % 3 == 0 and u > 0.2:
                place(L, timg('!', 'anton', 50, RED), x + 10, y - 40, a=al)
        show(L, stamp('FAKE', RED, 64, 10), 250, 820, t, 2.5, 6.55, kind='pop')
    # dashed predator outline
    qh = p(t, 5.0, 0.5) * (1 - p(t, 6.6, 0.4))
    if qh > 0:
        hawk_outline(d, 640, 690 + math.sin(t * 2) * 10, 1.1, A(DIM, qh), w=5)
        place(L, timg('?', 'anton', 80, DIM), 640, 760, a=qh)


def s9(L, d, t, G, T):  # 42.25-47.5 "Follow" 0.15-0.45 / "for a fact that sounds made up" 0.45-2.75 / "every day" 3.15-4.05
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 390, t, 0.1)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 565, t, 0.45, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 725, t, 3.1)
    place(L, forest(1440, 4), W / 2, H / 2, a=0.5 * eo(p(t, 0, 0.6)))
    stage_ground(d, 1440)
    bx, by = lyrebird(d, 380, 1440, 1.1, 1, face=1, beak=talk(t, 11), tail=eio(p(t, 0.3, 1.2)), t=t, shimmer=1.0)
    kinds = ['chirp', 'click', 'alarm', 'saw']
    kind = kinds[min(3, int(t / 1.3))]
    wave(d, bx + 10, 930, by, 34, t, kind, A(RED if kind == 'saw' else GOLD, eo(p(t, 0.3, 0.5))), w=4)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9]
CUTS = [0.0, 2.7, 8.6, 11.75, 20.0, 26.0, 30.85, 32.9, 42.25, 47.5]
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
