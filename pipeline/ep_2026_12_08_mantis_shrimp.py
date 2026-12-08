"""Mantis shrimp punch (18:00 slot, 2026-12-08, animal-facts channel).
Devices: shape-drawn peacock-style mantis shrimp with a folding club arm and impact flash, boiling bubble column,
open-hand size comparison, big arm diagram with a compressing coil spring and a padlock-style latch that flips open,
digital speed readout counting to ~50 MPH with speed streaks, cavitation loupe (water particles, bubbles growing
then collapsing into a flash and a shock ring) with a 4-step process chain, force-time graph with two spikes,
crab shell cracking + aquarium with spider-web glass crack, stalked eye with mid-band, 12 vs 3 receptor spectrum
bars, two-swatch colour test with shrimp-cross / human-check verdict rows.
Usage: python3 ep_2026_12_08_mantis_shrimp.py stills g1 g2 ... | scene i
"""
import os, sys, math, random
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-08-1800')
os.makedirs(R.HERE, exist_ok=True)

SH1 = (64, 150, 122)
SH2 = (40, 104, 86)
SH3 = (110, 190, 160)
SHB = (66, 128, 196)
SHR = (222, 86, 58)
SHO = (238, 156, 72)
EYE = (120, 176, 150)
WATER = (120, 186, 214)
GLASS = (170, 210, 226)
SHELL = (196, 96, 60)
SHELL2 = (150, 66, 40)
SPEC = [(150, 60, 200), (100, 70, 220), (60, 90, 230), (50, 140, 230), (40, 180, 200), (50, 190, 140),
        (90, 200, 80), (170, 210, 60), (230, 210, 60), (240, 160, 50), (236, 100, 50), (210, 50, 50)]
HUM = [(60, 100, 230), (60, 190, 90), (220, 60, 50)]


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)
def xf(pts, cx, cy, s=1.0, fx=1): return [(cx + s * fx * x, cy + s * y) for x, y in pts]
def ell(cx, cy, rx, ry, n=36): return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]
def fade(t, start, dur=0.3): return 1 - eo(p(t, start, dur))
def lerp(a, b, q): return a + (b - a) * q
def mix(c1, c2, q): return tuple(int(lerp(a, b, q)) for a, b in zip(c1, c2))


def sparkle(d, x, y, r, a, col=CREAM):
    if a <= 0: return
    d.polygon([(x, y - r), (x + r * 0.2, y - r * 0.2), (x + r, y), (x + r * 0.2, y + r * 0.2),
               (x, y + r), (x - r * 0.2, y + r * 0.2), (x - r, y), (x - r * 0.2, y - r * 0.2)], fill=A(col, a))


def flash(d, x, y, q, r=120):
    """impact burst, q 0..1 over its life"""
    if q <= 0 or q >= 1: return
    a = 1 - q
    rr = r * (0.4 + 0.8 * eo(q))
    for k in range(12):
        ang = k * math.pi / 6 + 0.2
        r0, r1 = rr * 0.55, rr * (1.0 if k % 2 else 0.75)
        d.line([(x + math.cos(ang) * r0, y + math.sin(ang) * r0), (x + math.cos(ang) * r1, y + math.sin(ang) * r1)],
               fill=A(GOLD, a), width=max(2, int(r * 0.05)))
    sparkle(d, x, y, rr * 0.5, a, CREAM)
    w = max(2, int(r * 0.04))
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=A(CREAM, a * 0.7), width=w)


def bubble(d, x, y, r, a, col=WATER):
    if a <= 0 or r < 1: return
    d.ellipse((x - r, y - r, x + r, y + r), outline=A(col, a), width=max(2, int(r * 0.18)))
    d.ellipse((x - r * 0.45, y - r * 0.6, x - r * 0.1, y - r * 0.25), fill=A(CREAM, a * 0.7))


def waterlines(d, y0, y1, G, a=0.25):
    for k in range(5):
        yy = lerp(y0, y1, k / 4)
        pts = [(x, yy + 8 * math.sin(x / 70 + G * 1.4 + k)) for x in range(110, 940, 20)]
        d.line(pts, fill=A(WATER, a * (0.5 + 0.5 * (k % 2))), width=2)


# ---------- mantis shrimp (faces +x, body centre at origin, ~640 units nose-to-tail) ----------
def arm_pts(strike):
    q = eio(clamp(strike))
    a1 = math.radians(lerp(65, 5, q))
    a2 = math.radians(lerp(205, -8, q))
    S = (165, 38)
    E = (S[0] + 78 * math.cos(a1), S[1] + 78 * math.sin(a1))
    Tp = (E[0] + 92 * math.cos(a2), E[1] + 92 * math.sin(a2))
    return S, E, Tp


def shrimp(d, x, y, s=1.0, a=1.0, G=0.0, strike=0.0, fx=1, ghost=None):
    T = lambda pts: xf(pts, x, y, s, fx)
    w = lambda v: max(1, int(v * s))
    c1, c2, c3, cb, cr, co, ce = (SH1, SH2, SH3, SHB, SHR, SHO, EYE) if ghost is None else (ghost,) * 7
    sway = math.sin(G * 2.2) * 4
    # tail fan
    d.polygon(T([(-250, 4), (-330, -48 + sway), (-352, -30 + sway), (-282, 14)]), fill=A(cb, a))
    d.polygon(T([(-250, 18), (-330, 70 - sway), (-352, 52 - sway), (-282, 10)]), fill=A(cb, a))
    d.polygon(T([(-245, -8), (-345, 10), (-245, 30)]), fill=A(co if ghost is None else c1, a))
    # little legs under abdomen
    for k in range(5):
        lx = -180 + k * 46
        d.line(T([(lx, 50), (lx - 6, 78 + 4 * math.sin(G * 6 + k))]), fill=A(cr, a * 0.9), width=w(7))
    # abdomen segments
    for k in range(5, -1, -1):
        cx = 22 - k * 47
        ry = 60 - k * 4
        d.polygon(T(ell(cx, 10, 38, ry, 28)), fill=A(c1 if k % 2 == 0 else c2, a))
        if ghost is None:
            d.line(T([(cx - 20, 10 - ry * 0.75), (cx + 20, 10 - ry * 0.8)]), fill=A(c3, a * 0.8), width=w(6))
            d.line(T([(cx - 14, 10 + ry * 0.7), (cx + 14, 10 + ry * 0.75)]), fill=A(cb, a * 0.7), width=w(5))
    # carapace
    d.polygon(T([(48, -55), (150, -64), (205, -40), (210, 8), (165, 42), (48, 52)]), fill=A(c1, a))
    if ghost is None:
        d.line(T([(60, -40), (150, -50), (196, -32)]), fill=A(c3, a), width=w(7))
    # walking legs
    for k, lx in enumerate((70, 100, 130)):
        d.line(T([(lx, 45), (lx - 8, 92 + 3 * math.sin(G * 5 + k))]), fill=A(cr, a), width=w(9))
    # antennal scales + antennae
    d.polygon(T(ell(248, -12, 34, 12, 16)), fill=A(co, a))
    for k, (ax, ay) in enumerate(((330, -150), (370, -110))):
        wv = 10 * math.sin(G * 3 + k)
        d.line(T([(205, -28), ((205 + ax) / 2, (ay - 28) / 2 - 20 + wv), (ax, ay + wv)]), fill=A(co, a * 0.9), width=w(5))
    # eyes on stalks (far one first)
    for k, (ex, ey, sc) in enumerate(((206, -112, 0.85), (226, -120, 1.0))):
        d.line(T([(188 + k * 10, -48), (ex, ey + 18)]), fill=A(c2, a), width=w(12))
        d.polygon(T(ell(ex, ey, 20 * sc, 27 * sc, 24)), fill=A(ce if k else mix(ce, (0, 0, 0), 0.3), a))
        if ghost is None:
            for j in (-5, 0, 5):
                d.line(T([(ex - 17 * sc, ey + j * sc), (ex + 17 * sc, ey + j * sc)]), fill=A(INK, a * 0.75), width=w(3))
    # raptorial club arm
    S, E, Tp = arm_pts(strike)
    d.line(T([S, E]), fill=A(cr, a), width=w(26))
    d.line(T([E, Tp]), fill=A(cr, a), width=w(30))
    (ex_, ey_), = T([E])
    r = 15 * s
    d.ellipse((ex_ - r, ey_ - r, ex_ + r, ey_ + r), fill=A(cr, a))
    (tx, ty), = T([Tp])
    r = 24 * s
    d.ellipse((tx - r, ty - r, tx + r, ty + r), fill=A(mix(cr, CREAM, 0.15) if ghost is None else cr, a))
    return (tx, ty)


def strike_curve(t, t0, dur=0.12, hold=0.5, back=0.35):
    """0 folded -> 1 out (fast), hold, then fold back"""
    if t < t0: return 0.0
    if t < t0 + dur: return (t - t0) / dur
    if t < t0 + dur + hold: return 1.0
    return 1 - eio(p(t, t0 + dur + hold, back))


# ---------- scenes ----------
BOIL = [(random.Random(i).uniform(-70, 70), random.Random(i + 50).uniform(0, 1), random.Random(i + 90).uniform(8, 22)) for i in range(34)]


def s1(L, d, t, G, T):  # 0-4.55 "This animal" .1-.8 / "punches so fast" .8-2.0 / "that the water around its fist" 2.0-3.8 / "boils" 3.8-4.4
    waterlines(d, 1180, 1500, G, 0.2)
    sx, sy = CX - 60, 1390
    sa = eo(p(t, 0.2, 0.5))
    st = strike_curve(t, 3.62, 0.1, 5)
    tip = shrimp(d, sx, sy, 0.78, sa, G, st)
    if t > 3.72:
        q = p(t, 3.72, 0.55)
        flash(d, tip[0], tip[1], q, 110)
        for bx, ph, r in BOIL:
            life = ((t - 3.72) * 0.9 + ph) % 1.0
            grow = clamp((t - 3.72) * 3)
            bubble(d, tip[0] + bx * (0.5 + life), tip[1] - 20 - life * 330, r * (0.6 + 0.6 * life) * grow, (1 - life) * grow)
    rise(L, timg('This animal', 'cardoi', 84, GOLD), CX, 400, t, 0.05, 0.45)
    pop(L, timg('PUNCHES', 'anton', 175, CREAM), CX, 580, t, 0.75)
    pop(L, timg('SO FAST', 'anton', 175, CREAM), CX, 765, t, 1.35)
    rise(L, timg('the water around its fist…', 'cardoi', 60, CREAM), CX, 935, t, 2.05, 0.45)
    wobble(L, 'BOILS.', 'anton', 210, RED, CX, 1100, t, G, 3.75)


def hand(d, cx, cy, s, a):
    if a <= 0: return
    col = A(CREAM, a * 0.55); fill = A(DIM, a * 0.22); wd = max(3, int(6 * s))
    palm = (cx - 150 * s, cy - 60 * s, cx + 150 * s, cy + 230 * s)
    fingers = [(-120, 230), (-42, 285), (40, 270), (114, 215)]
    for fx_, fh in fingers:
        box = (cx + (fx_ - 34) * s, cy - (fh + 20) * s, cx + (fx_ + 34) * s, cy + 10 * s)
        d.rounded_rectangle(box, radius=int(34 * s), fill=fill, outline=col, width=wd)
    th = [(cx - 150 * s, cy + 40 * s), (cx - 270 * s, cy - 70 * s), (cx - 230 * s, cy - 110 * s), (cx - 140 * s, cy - 30 * s)]
    d.polygon(th, fill=fill)
    d.line(th + [th[0]], fill=col, width=wd)
    d.rounded_rectangle(palm, radius=int(70 * s), fill=fill, outline=col, width=wd)


def s2(L, d, t, G, T):  # 4.55-9.5 "It's the" 4.7-5.0 / "mantis shrimp" 5.0-6.4 / "a sea creature" 6.7-7.5 / "often smaller than your hand" 7.5-9.4
    rise(L, timg('MEET THE', 'cardob', 44, GOLD, track=8), CX, 320, t, 0.1, 0.4)
    pop(L, timg('MANTIS', 'anton', 165, CREAM), CX, 470, t, 0.45)
    pop(L, timg('SHRIMP', 'anton', 165, RED), CX, 640, t, 1.3)
    hq = eo(p(t, 2.9, 0.6))
    hand(d, CX + 10, 1010, 0.8, hq)
    sc = lerp(1.15, 0.5, eio(p(t, 2.9, 0.7)))
    sy = lerp(1000, 1090, hq)
    shrimp(d, CX + 20, sy, sc, eo(p(t, 0.3, 0.6)), G, 0.0)
    rise(L, timg('a sea creature…', 'cardoi', 62, GOLD), CX, 1330, t, 2.15, 0.45)
    rise(L, timg('often smaller than your hand.', 'cardo', 58, CREAM), CX, 1430, t, 3.0, 0.5)


# arm diagram: pivot P, upper arm to elbow, fore-arm/club
def arm_diagram(d, cx, cy, s, a, G, comp=0.0, release=0.0, ghost=True):
    """comp: spring compression 0..1; release: 0 folded .. 1 struck"""
    P = (cx - 250 * s, cy - 40 * s)
    q = eio(clamp(release))
    a1 = math.radians(lerp(8, -12, q))
    E = (P[0] + 360 * s * math.cos(a1), P[1] + 360 * s * math.sin(a1))
    a2 = math.radians(lerp(176, -18, q))
    Tp = (E[0] + 300 * s * math.cos(a2), E[1] + 300 * s * math.sin(a2) + 70 * s * (1 - q))
    if ghost:
        off = (26 * s, -22 * s)
        d.line([(P[0] + off[0], P[1] + off[1]), (E[0] + off[0], E[1] + off[1])], fill=A(SHR, a * 0.3), width=int(64 * s))
        d.line([(E[0] + off[0], E[1] + off[1]), (Tp[0] + off[0], Tp[1] + off[1])], fill=A(SHR, a * 0.3), width=int(72 * s))
    d.line([P, E], fill=A(SHR, a), width=int(64 * s))
    d.line([E, Tp], fill=A(mix(SHR, SHO, 0.25), a), width=int(72 * s))
    for (px, py), r in ((P, 44), (E, 40)):
        r *= s
        d.ellipse((px - r, py - r, px + r, py + r), fill=A(SH2, a), outline=A(GOLD, a * 0.8), width=max(2, int(4 * s)))
    r = 60 * s
    d.ellipse((Tp[0] - r, Tp[1] - r, Tp[0] + r, Tp[1] + r), fill=A(mix(SHR, CREAM, 0.12), a), outline=A(GOLD, a), width=max(2, int(5 * s)))
    # coil spring above the upper arm (compresses), snaps loose on release
    L0 = 280 * s * (1 - 0.38 * comp) if release <= 0 else 280 * s * (0.62 + 0.38 * eo(clamp(release * 3)))
    x0, y0 = P[0] + 40 * s, P[1] - 70 * s
    n = 9
    amp = 30 * s * (1 + 0.35 * comp)
    pts = []
    for k in range(n * 8 + 1):
        u = k / (n * 8)
        pts.append((x0 + u * L0, y0 + amp * math.sin(u * n * 2 * math.pi)))
    glow = comp * (1 - clamp(release * 4))
    if glow > 0:
        d.line(pts, fill=A(GOLD, a * 0.35 * glow), width=int(16 * s))
    d.line(pts, fill=A(GOLD, a), width=max(3, int(7 * s)))
    d.line([(x0, y0 - 40 * s), (x0, y0 + 40 * s)], fill=A(DIM, a), width=max(3, int(8 * s)))
    # latch: hook at the spring's end
    lx, ly = x0 + L0 + 26 * s, y0
    ang = -1.4 * eo(clamp(release * 5))
    hk = [(0, -38), (0, 30), (34, 30)]
    hk = [(lx + (u * math.cos(ang) - v * math.sin(ang)) * s, ly + (u * math.sin(ang) + v * math.cos(ang)) * s) for u, v in hk]
    d.line(hk, fill=A(CREAM, a), width=max(3, int(10 * s)))
    return Tp, (lx, ly)


def s3(L, d, t, G, T):  # 9.5-14.15 "Tucked under its body" 9.6-10.6 / "are two clubs" 10.6-11.9 / "held back" 12.2-12.8 / "like a loaded spring" 12.8-14.0
    rise(L, timg('Tucked under its body…', 'cardoi', 64, GOLD), CX, 350, t, 0.1, 0.45)
    pop(L, timg('TWO CLUBS', 'anton', 165, CREAM), CX, 520, t, 1.5)
    a = eo(p(t, 0.3, 0.6))
    comp = eio(p(t, 2.7, 1.3))
    arm_diagram(d, CX + 30, 900, 1.0, a, G, comp, 0.0, ghost=t > 1.5)
    rise(L, timg('held back like a', 'cardoi', 62, CREAM), CX, 1250, t, 2.7, 0.45)
    wobble(L, 'LOADED SPRING', 'anton', 130, RED, CX, 1395, t, G, 3.3)


def s4(L, d, t, G, T):  # 14.15-20.5 "When the latch lets go" 14.3-15.4 / "a club shoots out" 15.5-16.7 / "about 50 miles an hour" 16.8-18.2 / "in under 3 thousandths of a second" 18.5-20.4
    pop(L, timg('THE LATCH LETS GO', 'anton', 118, CREAM), CX, 340, t, 0.15)
    rel = clamp((t - 1.0) / 0.12) if t >= 1.0 else 0.0
    a = 1.0
    Tp, lp = arm_diagram(d, CX + 30, 760, 0.82, a, G, 1.0 if t < 1.0 else 0.0, rel)
    if t >= 1.0:
        q = p(t, 1.08, 0.6)
        flash(d, Tp[0], Tp[1], q, 150)
        for k in range(6):
            yy = Tp[1] - 90 + k * 36
            fa = (1 - p(t, 1.1, 0.8)) * 0.8
            if fa > 0:
                d.line([(Tp[0] - 320 - k * 25, yy), (Tp[0] - 90, yy)], fill=A(CREAM, fa), width=4)
    # speed readout
    sq = p(t, 2.65, 0.6)
    if sq > 0:
        v = int(round(50 * eo(sq)))
        place(L, timg(f'~{v}', 'anton', 230, RED), CX, 1080, a=clamp(sq * 3), s=1 + 0.1 * (1 - p(t, 3.25, 0.25)) * (sq >= 1))
        rise(L, timg('MILES AN HOUR', 'cardob', 48, GOLD, track=8), CX, 1225, t, 2.8, 0.45)
        for k in range(5):
            yy = 1010 + k * 34
            ph = ((G * 2.2 + k * 0.37) % 1.0)
            xs = 150 + ph * 120
            d.line([(xs, yy), (xs + 90, yy)], fill=A(GOLD, 0.5 * clamp(sq * 3)), width=3)
            d.line([(W - 260 + ph * 60, yy), (W - 190 + ph * 60, yy)], fill=A(GOLD, 0.5 * clamp(sq * 3)), width=3)
    rise(L, timg('in under', 'cardoi', 58, CREAM), CX, 1345, t, 4.35, 0.4)
    pop(L, timg('0.003 SECONDS', 'anton', 120, CREAM), CX, 1455, t, 4.7)


PART = [(random.Random(i * 3).uniform(-1, 1), random.Random(i * 3 + 1).uniform(-1, 1), random.Random(i * 3 + 2).uniform(0, 6.28)) for i in range(90)]
BUBS = [(random.Random(500 + i).uniform(-0.15, 0.95), random.Random(700 + i).uniform(-0.6, 0.6),
         random.Random(900 + i).uniform(10, 34), random.Random(1100 + i).uniform(0, 0.8)) for i in range(26)]


def chip(text, col):
    im = timg(text, 'cardob', 40, INK, track=3, shadow=False)
    out = Image.new('RGBA', (im.width + 30, 64), (0, 0, 0, 0))
    dd = ImageDraw.Draw(out)
    dd.rounded_rectangle((0, 0, out.width - 1, 63), radius=30, fill=col + (255,))
    out.alpha_composite(im, (15, (64 - im.height) // 2 + 2))
    return out


def s5(L, d, t, G, T):  # 20.5-28.9 "The water can't get out of the way" 20.6-22.4 / "rips into tiny bubbles" 22.7-24.6 / "when they collapse" 24.8-26.0 / "flash with light" 26.2-27.6 / "and hit again" 27.7-28.7
    rise(L, block("The water can't get\nout of the way.", 'cardoi', 62, CREAM, 900), CX, 360, t, 0.1, 0.45)
    cx, cy, Rr = CX, 860, 330
    shake = 0
    if 7.4 < t < 7.8:
        shake = 14 * math.sin(t * 90) * (1 - p(t, 7.4, 0.4))
    cx += shake
    mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((cx - Rr, cy - Rr, cx + Rr, cy + Rr), fill=255)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.ellipse((cx - Rr, cy - Rr, cx + Rr, cy + Rr), fill=(18, 40, 52, 235))
    # club tip entering from left, stopping near the centre
    ce = eo(p(t, 0.2, 0.5))
    clx = cx - Rr - 140 + ce * (Rr + 40)
    # water particles pushed away from the club
    for ux, uy, ph in PART:
        px = cx + ux * Rr * 0.95; py = cy + uy * Rr * 0.95
        dx, dy = px - (clx + 110), py - cy
        dist = math.hypot(dx, dy) + 1
        push = ce * 9000 / (dist + 60)
        px += dx / dist * push * 0.3 + 6 * math.sin(G * 2 + ph); py += dy / dist * push * 0.3
        ld.ellipse((px - 5, py - 5, px + 5, py + 5), fill=A(WATER, 0.55))
    ld.line([(clx - 300, cy), (clx, cy)], fill=A(SHR, 1), width=120)
    ld.ellipse((clx - 80, cy - 80, clx + 80, cy + 80), fill=A(mix(SHR, CREAM, 0.12), 1))
    # bubbles: grow 2.2-4.0, shrink 4.3-5.6
    grow = eo(p(t, 2.2, 1.6)); shrink = eio(p(t, 4.3, 1.3))
    for bx, by, br, dl in BUBS:
        g = clamp((grow * 1.4 - dl * 0.5))
        r = br * g * (1 - shrink)
        bxp = clx + 100 + bx * 220; byp = cy + by * 260
        bubble(ld, bxp, byp, r, clamp(g * 2))
        if 5.6 <= t < 6.6 and r <= 0.5:
            pass
    # flash 5.7, shock ring at 7.4
    fq = p(t, 5.7, 0.8)
    if 0 < fq < 1:
        glow = (1 - fq)
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        gd.ellipse((cx - Rr, cy - Rr, cx + Rr, cy + Rr), fill=A(CREAM, 0.25 * glow))
        lay.alpha_composite(gl)
        sp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        spd = ImageDraw.Draw(sp)
        for bx, by, br, dl in BUBS[::3]:
            sparkle(spd, clx + 100 + bx * 220, cy + by * 260, 26 + 30 * eo(fq), glow, CREAM)
        lay.alpha_composite(sp)
    sq = p(t, 7.4, 0.9)
    if 0 < sq < 1:
        rr = 60 + 420 * eo(sq)
        ld.ellipse((clx + 120 - rr, cy - rr, clx + 120 + rr, cy + rr), outline=A(GOLD, 1 - sq), width=12)
        rr2 = rr * 0.7
        ld.ellipse((clx + 120 - rr2, cy - rr2, clx + 120 + rr2, cy + rr2), outline=A(CREAM, (1 - sq) * 0.7), width=6)
    clip = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    clip.paste(lay, (0, 0), mask)
    L.alpha_composite(clip)
    d.ellipse((cx - Rr, cy - Rr, cx + Rr, cy + Rr), outline=A(GOLD, 0.9), width=8)
    d.line([(cx + Rr * 0.7, cy + Rr * 0.7), (cx + Rr * 0.7 + 90, cy + Rr * 0.7 + 90)], fill=A(GOLD, 0.9), width=22)
    # process chain
    steps = [('BUBBLES', WATER, 2.4, CX - 200, 1330), ('COLLAPSE', DIM, 4.5, CX + 190, 1330),
             ('FLASH', CREAM, 5.7, CX - 200, 1440), ('HIT AGAIN', RED, 7.35, CX + 190, 1440)]
    for k, (tx, col, ts, x, y) in enumerate(steps):
        pop(L, chip(tx, col), x, y, t, ts, 0.35)
    for (x0, y0, x1, y1, ts) in ((CX - 70, 1330, CX + 40, 1330, 4.4), (CX - 70, 1440, CX + 40, 1440, 7.25)):
        aq = eo(p(t, ts, 0.3))
        if aq > 0:
            xe = lerp(x0, x1, aq)
            d.line([(x0, y0), (xe, y0)], fill=A(GOLD, aq), width=6)
            d.polygon([(xe + 16, y0), (xe - 4, y0 - 14), (xe - 4, y0 + 14)], fill=A(GOLD, aq))


def s6(L, d, t, G, T):  # 28.9-31.15 "So every punch" 29.1-30.0 / "lands twice" 30.0-31.0
    pop(L, timg('EVERY PUNCH', 'anton', 150, CREAM), CX, 390, t, 0.25)
    pop(L, timg('LANDS TWICE.', 'anton', 160, RED), CX, 560, t, 1.15)
    x0, x1, yb, yt = 170, 880, 1180, 760
    ga = eo(p(t, 0.1, 0.4))
    d.line([(x0, yt - 20), (x0, yb)], fill=A(DIM, ga), width=4)
    d.line([(x0, yb), (x1, yb)], fill=A(DIM, ga), width=4)
    lab = timg('FORCE', 'cardob', 34, DIM, track=6)
    place(L, lab.rotate(90, expand=True), x0 - 40, (yt + yb) / 2, a=ga)
    rise(L, timg('TIME →', 'cardob', 34, DIM, track=6), x1 - 80, yb + 40, t, 0.1, 0.4)

    def f(x):
        u = (x - x0) / (x1 - x0)
        return (math.exp(-((u - 0.3) / 0.025) ** 2) * 1.0 + math.exp(-((u - 0.66) / 0.02) ** 2) * 0.8
                + 0.04 * math.sin(u * 60))
    prog = p(t, 0.35, 1.35)
    if prog > 0:
        xe = x0 + (x1 - x0) * prog
        pts = [(x, yb - 8 - f(x) * (yb - yt - 40)) for x in range(x0, int(xe) + 1, 3)]
        if len(pts) > 1:
            d.line(pts, fill=A(GOLD, 1), width=7)
        d.ellipse((pts[-1][0] - 9, pts[-1][1] - 9, pts[-1][0] + 9, pts[-1][1] + 9), fill=A(CREAM, 1))
    for u, txt, col, ts in ((0.3, 'CLUB', SHR, 0.75), (0.66, 'BUBBLES', WATER, 1.3)):
        xx = x0 + (x1 - x0) * u
        pop(L, timg(txt, 'cardob', 40, col, track=4), xx, yt - 30, t, ts, 0.35)
        if t > ts:
            flash(d, xx, yt + 30, p(t, ts, 0.5), 70)
    rise(L, timg('hit 1 + hit 2', 'cardoi', 60, CREAM), CX, 1320, t, 1.5, 0.4)


def crab(d, cx, cy, s, a, crack):
    pts = []
    for k in range(40):
        ang = 2 * math.pi * k / 40
        r = 1 + 0.06 * math.cos(ang * 8) * (1 if math.sin(ang) < 0 else 0.3)
        pts.append((cx + math.cos(ang) * 180 * s * r, cy + math.sin(ang) * 110 * s * r))
    for side in (-1, 1):
        for k in range(3):
            bx = cx + side * (120 + k * 30) * s; by = cy + (20 + k * 20) * s
            d.line([(bx, by), (bx + side * 70 * s, by + 50 * s), (bx + side * 80 * s, by + 100 * s)], fill=A(SHELL2, a), width=int(14 * s))
        d.line([(cx + side * 140 * s, cy - 40 * s), (cx + side * 230 * s, cy - 110 * s)], fill=A(SHELL2, a), width=int(20 * s))
        d.ellipse((cx + side * 230 * s - 40 * s, cy - 150 * s, cx + side * 230 * s + 40 * s, cy - 90 * s), fill=A(SHELL, a))
    if crack > 0:
        o = 26 * s * eo(crack)
        left = [(x - o * 0.5 if x < cx else x, y) for x, y in pts]
        d.polygon([q if q[0] < cx else (cx - o * 0.5, q[1]) for q in left], fill=A(SHELL, a))
        right = [(x + o * 0.5 if x >= cx else x, y) for x, y in pts]
        d.polygon([q if q[0] >= cx else (cx + o * 0.5, q[1]) for q in right], fill=A(SHELL, a))
        zz = [(cx, cy - 115 * s), (cx - 14 * s, cy - 60 * s), (cx + 12 * s, cy - 10 * s), (cx - 10 * s, cy + 50 * s), (cx + 6 * s, cy + 115 * s)]
        d.line(zz, fill=A(INK, a), width=int(8 * s))
    else:
        d.polygon(pts, fill=A(SHELL, a))
    for ex in (-30, 30):
        d.ellipse((cx + ex * s - 10 * s, cy - 100 * s, cx + ex * s + 10 * s, cy - 80 * s), fill=A(INK, a))


def webcrack(d, x, y, q, rmax, a):
    rnd = random.Random(42)
    n = 11
    angs = [2 * math.pi * k / n + rnd.uniform(-0.2, 0.2) for k in range(n)]
    lens = [rmax * rnd.uniform(0.6, 1.0) for _ in range(n)]
    for ang, ln in zip(angs, lens):
        l = ln * eo(q)
        pts = [(x, y)]
        for j in range(1, 5):
            rr = l * j / 4
            pts.append((x + math.cos(ang) * rr + rnd.uniform(-5, 5), y + math.sin(ang) * rr + rnd.uniform(-5, 5)))
        d.line(pts, fill=A(CREAM, a), width=4)
    for ring in (0.25, 0.5, 0.78):
        if q < ring: continue
        pts = []
        for ang, ln in zip(angs + angs[:1], lens + lens[:1]):
            rr = ln * ring
            pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
        d.line(pts, fill=A(CREAM, a * 0.8), width=3)


def s7(L, d, t, G, T):  # 31.15-36.5 "Crab shells crack" 31.3-32.5 / "and one captive shrimp" 32.8-34.0 / "reportedly broke the glass" 34.0-35.4 / "of its own tank" 35.4-36.4
    ca = eo(p(t, 0.05, 0.4))
    crab(d, CX, 560, 1.0, ca, p(t, 0.85, 0.3))
    if t > 0.85:
        flash(d, CX, 500, p(t, 0.85, 0.5), 110)
    pop(L, timg('CRACK.', 'anton', 120, RED), CX, 330, t, 0.85)
    # tank
    ta = eo(p(t, 1.6, 0.5))
    if ta > 0:
        x0, y0, x1, y1 = CX - 310, 820, CX + 310, 1230
        d.rectangle((x0, y0 + 50, x1, y1), fill=A((26, 56, 70), ta * 0.85))
        waterlines(d, y0 + 70, y1 - 60, G, 0.25 * ta)
        for k in range(16):
            gx = x0 + 20 + k * 38
            d.ellipse((gx - 18, y1 - 36, gx + 18, y1 - 4), fill=A(DIM, ta))
        d.rectangle((x0, y0, x1, y1), outline=A(GLASS, ta), width=8)
        d.line([(x0 + 30, y0 + 30), (x0 + 30, y1 - 60)], fill=A(GLASS, ta * 0.3), width=10)
        st = strike_curve(t, 3.35, 0.1, 3)
        tip = shrimp(d, CX + 30, 1120, 0.5, ta, G, st)
        if t > 3.42:
            hx, hy = x1 - 4, tip[1]
            webcrack(d, hx, hy, p(t, 3.42, 0.5), 190, 0.95)
            flash(d, hx, hy, p(t, 3.42, 0.5), 90)
    rise(L, timg('One captive shrimp reportedly', 'cardoi', 54, CREAM), CX, 1350, t, 1.65, 0.45)
    rise(L, timg('broke the glass of its own tank.', 'cardoi', 54, CREAM), CX, 1425, t, 3.4, 0.45)


def eye(d, cx, cy, s, a, G):
    d.line([(cx, cy + 200 * s), (cx - 10 * s, cy + 330 * s)], fill=A(SH2, a), width=int(70 * s))
    d.polygon(ell(cx, cy, 150 * s, 200 * s, 48), fill=A(EYE, a))
    d.polygon(ell(cx - 30 * s, cy - 60 * s, 60 * s, 80 * s, 24), fill=A(mix(EYE, CREAM, 0.35), a * 0.6))
    band = 46 * s
    d.rectangle((cx - 148 * s, cy - band, cx + 148 * s, cy + band), fill=A(SH2, a))
    for k in range(6):
        yy = cy - band + (k + 0.5) * 2 * band / 6
        d.line([(cx - 140 * s, yy), (cx + 140 * s, yy)], fill=A(SPEC[(k * 2 + int(G * 3)) % 12], a * 0.85), width=max(2, int(8 * s)))
    pr = 22 * s
    for k, dx in enumerate((-55, 0, 55)):
        d.ellipse((cx + dx * s - pr, cy - pr * 0.6, cx + dx * s + pr, cy + pr * 0.6), fill=A(INK, a * 0.9))


def bars(L, d, cols, cx, y, bw, gap, h, t, t0, step):
    n = len(cols)
    tot = n * bw + (n - 1) * gap
    for k, c in enumerate(cols):
        q = eback(p(t, t0 + k * step, 0.3)) if t > t0 + k * step else 0
        if q <= 0: continue
        x = cx - tot / 2 + k * (bw + gap)
        hh = h * q
        d.rounded_rectangle((x, y - hh / 2, x + bw, y + hh / 2), radius=int(bw / 3), fill=A(c, min(1, q)))


def s8(L, d, t, G, T):  # 36.5-41.25 "And those eyes?" 36.6-37.4 / "12 kinds of color receptors" 38.0-39.6 / "We have three" 40.2-40.9
    pop(L, timg('AND THOSE EYES?', 'anton', 125, CREAM), CX, 340, t, 0.1)
    ea = eo(p(t, 0.3, 0.5))
    if ea > 0:
        eye(d, CX, 690, 0.95 - 0.25 * eio(p(t, 1.4, 0.6)), ea, G)
    rise(L, timg('MANTIS SHRIMP', 'cardob', 42, GOLD, track=6), CX - 150, 1035, t, 1.45, 0.4)
    pop(L, timg('12', 'anton', 110, GOLD), CX + 230, 1030, t, 2.6, 0.4)
    bars(L, d, SPEC, CX, 1175, 50, 14, 110, t, 1.5, 0.09)
    rise(L, timg('YOU', 'cardob', 42, CREAM, track=6), CX - 150, 1300, t, 3.7, 0.4)
    pop(L, timg('3', 'anton', 110, CREAM), CX + 230, 1290, t, 3.9, 0.4)
    bars(L, d, HUM, CX, 1435, 50, 14, 110, t, 3.75, 0.12)


def tick(d, x, y, s, a, col):
    d.line([(x - 22 * s, y), (x - 6 * s, y + 18 * s), (x + 26 * s, y - 20 * s)], fill=A(col, a), width=int(10 * s))


def xmark(d, x, y, s, a, col):
    d.line([(x - 20 * s, y - 20 * s), (x + 20 * s, y + 20 * s)], fill=A(col, a), width=int(10 * s))
    d.line([(x - 20 * s, y + 20 * s), (x + 20 * s, y - 20 * s)], fill=A(col, a), width=int(10 * s))


def head(d, x, y, s, a):
    d.ellipse((x - 34 * s, y - 70 * s, x + 34 * s, y), fill=A(CREAM, a))
    d.pieslice((x - 60 * s, y + 4 * s, x + 60 * s, y + 110 * s), 180, 360, fill=A(CREAM, a))


def s9(L, d, t, G, T):  # 41.25-45.8 "Yet in one study" 41.5-42.7 / "it was worse than us" 43.0-44.3 / "at telling colors apart" 44.3-45.6
    rise(L, timg('Yet in one study…', 'cardoi', 66, GOLD), CX, 340, t, 0.2, 0.45)
    pop(L, timg('WORSE THAN US', 'anton', 135, RED), CX, 490, t, 2.15)
    q = eio(p(t, 0.4, 2.6))
    c1 = (214, 52, 46)
    c2 = mix((236, 206, 60), (226, 96, 48), q)
    sa = eo(p(t, 0.3, 0.4))
    for x, c in ((CX - 170, c1), (CX + 170, c2)):
        d.rounded_rectangle((x - 140, 650, x + 140, 930), radius=26, fill=A(c, sa), outline=A(GOLD, sa * 0.8), width=4)
    rise(L, timg('A', 'anton', 64, INK, shadow=False), CX - 170, 790, t, 0.4, 0.4)
    rise(L, timg('B', 'anton', 64, INK, shadow=False), CX + 170, 790, t, 0.4, 0.4)
    ra = eo(p(t, 2.0, 0.4))
    shrimp(d, CX - 230, 1090, 0.33, ra, G, 0.0)
    rise(L, timg('mixed them up', 'cardoi', 52, CREAM), CX + 60, 1080, t, 2.1, 0.4)
    if t > 2.3: xmark(d, CX + 300, 1080, 1.0, eo(p(t, 2.3, 0.3)), RED)
    hb = eo(p(t, 3.0, 0.4))
    head(d, CX - 230, 1250, 0.9, hb)
    rise(L, timg('told them apart', 'cardoi', 52, CREAM), CX + 60, 1225, t, 3.05, 0.4)
    if t > 3.3: tick(d, CX + 300, 1225, 1.0, eo(p(t, 3.3, 0.3)), (110, 200, 110))
    rise(L, timg('telling colors apart', 'cardob', 44, GOLD, track=4), CX, 1420, t, 3.0, 0.45)


def s10(L, d, t, G, T):  # 45.8-50.2 "Follow" 46.0-46.3 / "for a fact that sounds made up" 46.3-48.0 / "every day" 48.3-48.9
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 400, t, 0.15)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 575, t, 0.55, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 735, t, 2.45)
    waterlines(d, 1000, 1360, G, 0.2)
    st = strike_curve(t, 1.2, 0.1, 0.5) + strike_curve(t, 2.9, 0.1, 0.6)
    tip = shrimp(d, CX - 40, 1150, 1.0, eo(p(t, 0.2, 0.6)), G, clamp(st))
    for ts in (1.3, 3.0):
        if t > ts:
            flash(d, tip[0], tip[1], p(t, ts, 0.5), 100)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]
CUTS = [0.0, 4.55, 9.5, 14.15, 20.5, 28.9, 31.15, 36.5, 41.25, 45.8, 50.2]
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
