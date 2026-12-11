"""Peregrine falcon: fastest animal on Earth in a dive (23:00 slot, 2026-12-11, animal-facts channel).
Devices: a falcon silhouette (top view, wings open -> tucked into a teardrop) overtaking a shape-drawn race car on a
road with speed lines, a perched side-view falcon portrait (slate hood, black moustache, barred cream chest, yellow
eye ring) on a name plate, a vertical altitude ruler with a falcon climbing, tucking and plunging along a dotted path,
an LED segment speed bar filling to 200+ MPH, a sky scene with a free-falling skydiver, the diving falcon and a
"radar" readout clocking 242 MPH, a two-panel split card (nostril cone deflecting airflow arrows / third eyelid sliding
across the eye), a mid-air strike on a pigeon with a feather puff, a falling population curve with a cracking eggshell
and a DDT label, a skyline at night with the falcon nesting on a rooftop ledge as the curve climbs back, a question
card with speed lines, and the CTA.
Usage: python3 ep_2026_12_11_peregrine_falcon.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-11-2300')
os.makedirs(R.HERE, exist_ok=True)

SLATE = (96, 108, 124)
SLATE_D = (46, 50, 60)
SLATE_L = (150, 160, 172)
YEL = (236, 196, 64)
CHEST = (232, 220, 196)
SKY = (34, 46, 66)
SKY_L = (66, 92, 122)
CAR = (200, 52, 40)
PIGEON = (150, 150, 160)
GREEN = (110, 200, 120)
NIGHT = (22, 26, 40)
BLD = (40, 42, 52)
WIN = (232, 196, 110)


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


def overlay(L, fn):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay))
    L.alpha_composite(lay)


def speedlines(d, x0, y0, x1, y1, ang, t, a, n=14, seed=1, col=CREAM, length=160, speed=900):
    """streaks moving along `ang` (direction of travel of the *air*) inside a box"""
    if a <= 0: return
    rnd = random.Random(seed)
    ca, sa = math.cos(ang), math.sin(ang)
    for k in range(n):
        bx = rnd.uniform(x0, x1); by = rnd.uniform(y0, y1)
        ph = rnd.uniform(0, 1)
        span = math.hypot(x1 - x0, y1 - y0)
        u = ((t * speed / span) + ph) % 1
        cx = bx + ca * (u - 0.5) * span; cy = by + sa * (u - 0.5) * span
        if not (x0 - 50 < cx < x1 + 50 and y0 - 50 < cy < y1 + 50): continue
        ln = length * rnd.uniform(0.5, 1.2)
        fa = a * (0.25 + 0.5 * rnd.random()) * math.sin(math.pi * u)
        d.line([(cx, cy), (cx - ca * ln, cy - sa * ln)], fill=A(col, fa), width=rnd.choice((2, 3, 4)))


# ---------- falcon (top view, flying) ----------
def falcon_fly(d, x, y, s, ang, tuck, a, flap=0.0, glow=0.0):
    """top-view silhouette; forward = `ang` (radians, screen coords). tuck 0 = wings spread, 1 = folded teardrop."""
    if a <= 0: return
    ca, sa = math.cos(ang), math.sin(ang)

    def P(lx, ly): return (x + s * (lx * ca - ly * sa), y + s * (lx * sa + ly * ca))
    tk = clamp(tuck)
    if glow > 0:
        E(d, x, y, 120 * s, 120 * s, A(GOLD, 0.12 * glow * a))
    span = 1 - 0.3 * flap
    for sg in (-1, 1):
        tip = (lerp(-40, -86, tk), sg * lerp(178 * span, 24, tk))
        mid = (lerp(26, 2, tk), sg * lerp(92 * span, 26, tk))
        trail = (lerp(-26, -40, tk), sg * lerp(64 * span, 20, tk))
        wing = [P(32, sg * 10), P(*mid), P(*tip), P(*trail), P(-8, sg * 12)]
        d.polygon(wing, fill=A(SLATE, a))
        # dark wing tips
        d.polygon([P(*tip), P(lerp(mid[0], tip[0], 0.6), lerp(mid[1], tip[1], 0.6)),
                   P(lerp(trail[0], tip[0], 0.55), lerp(trail[1], tip[1], 0.55))], fill=A(SLATE_D, a))
    tw = lerp(22, 9, tk)
    d.polygon([P(-58, -7), P(-104, -tw), P(-110, 0), P(-104, tw), P(-58, 7)], fill=A(SLATE_D, a))
    body = [P(80, 0), P(68, -13), P(40, -17), P(0, -16), P(-40, -11), P(-64, -6), P(-64, 6), P(-40, 11), P(0, 16),
            P(40, 17), P(68, 13)]
    d.polygon(body, fill=A(SLATE_L, a))
    d.polygon([P(46, -6), P(-40, -4), P(-40, 4), P(46, 6)], fill=A(SLATE, a))
    hx, hy = P(66, 0)
    E(d, hx, hy, 17 * s, 17 * s, A(SLATE_D, a))
    d.polygon([P(80, -5), P(94, 0), P(80, 5)], fill=A(YEL, a))


# ---------- falcon (side view, perched, facing left) ----------
def falcon_perch(d, x, y, s, a, blink=0.0, look=0.0):
    if a <= 0: return

    def P(lx, ly): return (x + lx * s, y + ly * s)
    d.polygon([P(18, 60), P(44, 178), P(12, 184), P(-6, 72)], fill=A(SLATE_D, a))               # tail
    d.polygon([P(-28, -78), P(34, -64), P(58, 20), P(46, 140), P(8, 128), P(-18, 40)], fill=A(SLATE, a))  # wing
    for k in range(5):  # wing bars
        yy = -40 + k * 34
        d.line([P(6, yy), P(48, yy + 12)], fill=A(SLATE_D, 0.8 * a), width=max(2, int(5 * s)))
    E(d, *P(-26, 6), 44 * s, 82 * s, A(CHEST, a))                                                  # chest
    for k in range(6):
        yy = -20 + k * 18
        for j in range(3):
            xx = -52 + j * 20 + (k % 2) * 8
            d.line([P(xx, yy), P(xx + 10, yy + 2)], fill=A(SLATE_D, 0.75 * a), width=max(2, int(4 * s)))
    E(d, *P(-34, -104), 44 * s, 42 * s, A(SLATE_D, a))                                             # hood
    E(d, *P(-46, -80), 22 * s, 20 * s, A(CHEST, a))                                                # cheek
    d.polygon([P(-44, -104), P(-30, -104), P(-26, -62), P(-40, -60)], fill=A(INK, a))              # moustache
    ex, ey = P(-50 + 2 * look, -110)
    E(d, ex, ey, 14 * s, 14 * s, A(YEL, a))
    if blink > 0.05:  # third eyelid / blink: a pale film sweeping across
        E(d, ex, ey, 10 * s, 10 * s, A(INK, a))
        w = 20 * s * blink
        d.chord((ex - 12 * s, ey - 12 * s, ex + 12 * s, ey + 12 * s), 90, 270, fill=A(CREAM, 0.6 * a * blink))
    else:
        E(d, ex, ey, 9 * s, 9 * s, A(INK, a))
        E(d, ex - 3 * s, ey - 3 * s, 3 * s, 3 * s, A(CREAM, a))
    d.polygon([P(-66, -118), P(-96, -112), P(-106, -96), P(-98, -82), P(-92, -92), P(-72, -88)], fill=A((30, 32, 42), a))  # hooked beak
    E(d, *P(-72, -106), 9 * s, 10 * s, A(YEL, a))                                                 # cere
    for fx in (-40, -14):                                                                          # feet
        d.line([P(fx, 78), P(fx, 104)], fill=A(YEL, a), width=max(3, int(8 * s)))
        d.line([P(fx - 12, 106), P(fx + 12, 106)], fill=A(YEL, a), width=max(3, int(7 * s)))


# ---------- props ----------
def race_car(d, x, y, s, a, G=0.0):
    """side view, facing right; (x,y) = ground under the middle"""
    if a <= 0: return

    def P(lx, ly): return (x + lx * s, y + ly * s)
    d.polygon([P(-150, -18), P(-140, -50), P(-60, -56), P(-30, -82), P(20, -82), P(40, -56), P(150, -44), P(170, -22),
               P(160, -14), P(-150, -14)], fill=A(CAR, a))
    d.polygon([P(-150, -50), P(-170, -86), P(-128, -86), P(-120, -54)], fill=A(CAR, a))            # rear wing
    d.polygon([P(-24, -78), P(14, -78), P(28, -58), P(-36, -58)], fill=A(INK, a))                  # cockpit
    d.line([P(-100, -34), P(120, -30)], fill=A(CREAM, a), width=max(2, int(6 * s)))
    for wx in (-100, 100):
        E(d, *P(wx, -20), 26 * s, 26 * s, A(INK, a))
        E(d, *P(wx, -20), 11 * s, 11 * s, A(DIM, a))
        sp = G * 30
        cxw, cyw = P(wx, -20)
        d.line([(cxw + math.cos(sp) * 20 * s, cyw + math.sin(sp) * 20 * s),
                (cxw - math.cos(sp) * 20 * s, cyw - math.sin(sp) * 20 * s)], fill=A(DIM, a), width=3)


def pigeon(d, x, y, s, a, flap, ang=0.0):
    """side view, facing right"""
    if a <= 0: return
    ca, sa = math.cos(ang), math.sin(ang)

    def P(lx, ly): return (x + s * (lx * ca - ly * sa), y + s * (lx * sa + ly * ca))
    body = [P(46 * math.cos(th) - 6, 24 * math.sin(th)) for th in [i * 2 * math.pi / 28 for i in range(28)]]
    d.polygon([P(-40, -6), P(-84, -12), P(-84, 10), P(-40, 8)], fill=A(PIGEON, a))
    d.polygon(body, fill=A(PIGEON, a))
    hx, hy = P(46, -18)
    E(d, hx, hy, 17 * s, 17 * s, A(PIGEON, a))
    E(d, *P(52, -21), 4 * s, 4 * s, A(INK, a))
    d.polygon([P(62, -20), P(74, -15), P(62, -12)], fill=A(DIM, a))
    wy = -70 * math.cos(flap)
    d.polygon([P(18, -8), P(-30, wy), P(-46, wy * 0.8), P(-20, -4)], fill=A((120, 120, 132), a))


def diver(d, x, y, s, a, G):
    """free-falling skydiver, belly to earth, seen from the side; head to the left"""
    if a <= 0: return

    def P(lx, ly): return (x + lx * s, y + ly * s)
    fl = 6 * math.sin(G * 9)
    lw = max(3, int(14 * s))
    d.line([P(-30, 0), P(40, 4)], fill=A(RED, a), width=max(4, int(30 * s)))                       # torso
    d.line([P(-20, -6), P(-50, -48 + fl), P(-80, -54 + fl)], fill=A(RED, a), width=lw, joint='curve')  # arm
    d.line([P(36, 0), P(70, -40 - fl), P(104, -46 - fl)], fill=A(RED, a), width=lw, joint='curve')    # leg
    E(d, *P(-52, -4), 20 * s, 18 * s, A(CREAM, a))                                                   # helmet
    d.line([P(-66, -8), P(-58, -10)], fill=A(INK, a), width=max(2, int(6 * s)))


def egg(d, x, y, s, a, crack):
    if a <= 0: return
    E(d, x, y, 46 * s, 60 * s, A((214, 170, 130), a))
    for (ox, oy, r) in ((-14, -20, 7), (12, 6, 6), (-6, 26, 5), (18, -28, 4)):
        E(d, x + ox * s, y + oy * s, r * s, r * s, A((150, 90, 60), a))
    if crack > 0:
        pts = [(-44, -4), (-26, 6), (-12, -8), (4, 8), (20, -6), (34, 6), (46, -2)]
        k = max(2, int(len(pts) * crack + 0.5))
        d.line([(x + px * s, y + py * s) for px, py in pts[:k]], fill=A(INK, a), width=max(3, int(5 * s)))


def building(d, x0, x1, top, base, a, seed, lit=0.8):
    d.rectangle((x0, top, x1, base), fill=A(BLD, a))
    rnd = random.Random(seed)
    for yy in range(int(top) + 24, int(base) - 20, 44):
        for xx in range(int(x0) + 16, int(x1) - 24, 34):
            if rnd.random() < 0.45:
                d.rectangle((xx, yy, xx + 16, yy + 22), fill=A(WIN, a * lit * rnd.uniform(0.4, 1)))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.85 "This animal can" 0.2-1.0 / "fall out of the sky" 1.0-2.2 / "faster than a race car" 2.2-3.8
    rise(L, timg('This animal can', 'cardoi', 72, GOLD), CX, 300, t, 0.1, 0.4)
    wobble(L, 'FALL OUT', 'anton', 170, CREAM, CX, 440, t, G, 0.95)
    wobble(L, 'OF THE SKY', 'anton', 150, CREAM, CX, 590, t, G, 1.5)
    show(L, timg('faster than a', 'cardoi', 60, GOLD), CX, 1280, t, 2.2)
    show(L, timg('RACE CAR', 'anton', 140, RED), CX, 1400, t, 2.75, kind='pop')
    q = eo(p(t, 0.0, 0.4))
    road = 1170
    d.rectangle((60, road, W - 60, road + 40), fill=A((44, 38, 34), q))
    for k in range(9):
        xx = (60 + k * 130 - (t * 900) % 130)
        d.rectangle((xx, road + 16, xx + 60, road + 24), fill=A(CREAM, 0.6 * q))
    cx_ = lerp(300, 520, eio(p(t, 0.0, 3.8)))
    race_car(d, cx_, road, 0.95, q, G)
    speedlines(d, 60, 1000, W - 60, 1150, math.pi, t, 0.5 * q, n=10, seed=3, length=120, speed=1400)
    # falcon dives in from top-right and overtakes the car
    u = eio(p(t, 0.9, 2.6))
    fx, fy = lerp(980, 760, u), lerp(620, 1060, u)
    if t > 3.5: fx += (t - 3.5) * 700
    ang = math.atan2(1060 - 620, 760 - 980)
    if u > 0:
        speedlines(d, fx - 300, fy - 340, fx + 300, fy + 40, ang, t, 0.8, n=12, seed=7, col=GOLD, length=200, speed=2000)
    falcon_fly(d, fx, fy, 1.2, ang, 0.85 + 0.15 * u, clamp((t - 0.8) * 4))


def s2(L, d, t, G, T):  # 3.85-5.52 "Meet the" 0.14-0.44 / "peregrine falcon" 0.44-1.5
    show(L, timg('Meet the', 'cardoi', 64, GOLD), CX, 300, t, 0.05)
    show(L, timg('PEREGRINE', 'anton', 170, CREAM), CX, 440, t, 0.4, kind='pop')
    show(L, timg('FALCON', 'anton', 170, GOLD), CX, 610, t, 0.95, kind='pop')
    q = eo(p(t, 0.0, 0.4))
    d.rounded_rectangle((CX - 300, 1360, CX + 300, 1420), radius=10, fill=A((70, 52, 36), q), outline=A(GOLD, q), width=4)
    place(L, timg('Falco peregrinus', 'cardoi', 44, CREAM), CX, 1392, a=q)
    falcon_perch(d, CX + 20, 1150 + (1 - q) * 40, 1.25, q, look=math.sin(t * 2))


ALT = (170, 330, 1430)  # ruler x, top y, bottom y


def s3(L, d, t, G, T):  # 5.52-9.92 "It climbs high" 0.1-1.2 / "tucks its wings" 1.46-2.4 / "and drops like a missile" 2.7-4.2
    x, y0, y1 = ALT
    q = eo(p(t, 0.0, 0.4))
    d.line([(x, y0), (x, y1)], fill=A(GOLD, q), width=5)
    for k in range(12):
        yy = y0 + k * (y1 - y0) / 11
        d.line([(x - (22 if k % 3 == 0 else 12), yy), (x, yy)], fill=A(GOLD, q), width=3)
    place(L, timg('ALTITUDE', 'cardob', 30, GOLD, track=4).rotate(90, expand=True), x - 50, (y0 + y1) / 2, a=q)
    show(L, timg('CLIMBS HIGH', 'anton', 110, CREAM), CX + 80, 330, t, 0.25, 2.55, kind='pop')
    show(L, timg('TUCKS ITS WINGS', 'anton', 96, GOLD), CX + 80, 460, t, 1.5, 2.55, kind='pop')
    show(L, timg('DROPS LIKE A', 'anton', 96, CREAM), CX + 80, 330, t, 2.85, kind='pop')
    show(L, timg('MISSILE', 'anton', 170, RED), CX + 80, 480, t, 3.55, kind='pop')
    # path: spiral climb (0-1.4), hover+tuck (1.4-2.7), plunge (2.7-4.2)
    path = []
    for i in range(60):
        u = i / 59
        path.append((560 + 220 * math.sin(u * 3 * math.pi) * (1 - u * 0.6), lerp(1200, 650, u)))
    if t < 1.4:
        k = eio(p(t, 0.0, 1.4)) * 59
        i = int(k); fx, fy = path[min(i, 59)]
        nx, ny = path[min(i + 1, 59)]
        ang = math.atan2(ny - fy, nx - fx) if i < 59 else -math.pi / 2
        tuck, flap = 0.0, math.sin(t * 18)
        trail = path[:i + 1]
    elif t < 2.7:
        fx, fy = path[-1][0], path[-1][1] - 30 * eo(p(t, 1.4, 0.6))
        ang = lerp(-math.pi / 2, math.pi / 2, eio(p(t, 1.6, 1.0)))
        tuck, flap = eio(p(t, 1.5, 0.8)), 0.0
        trail = path
    else:
        u = p(t, 2.7, 1.1) ** 2
        fx, fy = path[-1][0] + 20 * u, lerp(path[-1][1] - 30, 1450, u)
        ang = math.pi / 2; tuck, flap = 1.0, 0.0
        trail = path
        if u > 0:
            speedlines(d, fx - 120, fy - 600, fx + 120, fy - 80, math.pi / 2, t, 0.9, n=10, seed=11, col=GOLD, length=220, speed=2600)
            d.line([(fx, path[-1][1] - 30), (fx, fy - 60)], fill=A(RED, 0.45), width=6)
    for j in range(0, len(trail) - 1, 2):
        d.line([trail[j], trail[j + 1]], fill=A(CREAM, 0.45), width=4)
    # altitude marker
    d.polygon([(x + 8, fy), (x + 34, fy - 14), (x + 34, fy + 14)], fill=A(RED, q))
    if t < 4.0 or fy < 1500:
        falcon_fly(d, fx, fy, 0.72, ang, tuck, q, flap=flap)


def s4(L, d, t, G, T):  # 9.92-13.92 "Scientists estimate" 0.1-1.6 / "its dives top" 1.6-2.3 / "200 miles an hour" 2.3-3.9
    show(L, timg('Scientists estimate its dives top', 'cardoi', 50, GOLD), CX, 310, t, 0.1)
    v = 200 * eo(p(t, 1.2, 1.3))
    n = int(round(v))
    place(L, timg(f'{n}' + ('+' if t > 2.5 else ''), 'anton', 300, CREAM), CX, 560, a=clamp((t - 1.1) * 4))
    show(L, timg('MILES PER HOUR', 'anton', 80, RED), CX, 760, t, 3.0, kind='pop')
    show(L, timg('(over 320 km/h)', 'cardoi', 44, DIM), CX, 845, t, 3.3)
    # LED segment bar
    q = eo(p(t, 0.0, 0.4))
    x0, x1, yb = CX - 380, CX + 380, 1010
    d.rounded_rectangle((x0 - 16, yb - 60, x1 + 16, yb + 60), radius=16, fill=A((26, 22, 18), q), outline=A(GOLD, q), width=4)
    segs = 20
    for k in range(segs):
        sx = x0 + k * (x1 - x0) / segs
        on = (k + 1) / segs <= v / 200 + 1e-6
        col = GREEN if k < 10 else (YEL if k < 16 else RED)
        d.rectangle((sx + 4, yb - 40, sx + (x1 - x0) / segs - 4, yb + 40), fill=A(col if on else (50, 46, 40), q))
    for k, lab in ((0, '0'), (10, '100'), (20, '200')):
        place(L, timg(lab, 'cardob', 34, CREAM), x0 + k * (x1 - x0) / segs, yb + 96, a=q)
    # tucked falcon streaking across below
    fx = lerp(-150, W + 150, p(t, 1.4, 2.4))
    speedlines(d, 60, 1200, W - 60, 1420, 0.0, t, 0.6 * clamp(t - 1.3), n=14, seed=5, col=GOLD, length=200, speed=2400)
    falcon_fly(d, fx, 1310, 0.8, 0.0, 1.0, clamp((t - 1.3) * 4))


def s5(L, d, t, G, T):  # 13.92-20.65 "One trained falcon" 0.09-1.4 / "named Frightful" 1.49-2.6 / "was reportedly clocked at" 2.6-3.99 / "242" 3.99-5.2 / "chasing a skydiver" 5.29-6.6
    q = eo(p(t, 0.0, 0.4))
    d.rounded_rectangle((80, 560, W - 80, 1500), radius=30, fill=A(SKY, 0.85 * q))
    for k in range(4):  # clouds drifting up (we're falling)
        cy = 1500 - ((t * 260 + k * 260) % 940)
        cx = 220 + (k * 237) % 620
        E(d, cx, cy, 90, 26, A(SKY_L, 0.5 * q)); E(d, cx + 50, cy - 14, 60, 22, A(SKY_L, 0.5 * q))
    show(L, timg('One trained falcon named', 'cardoi', 54, GOLD), CX, 300, t, 0.1)
    show(L, timg('FRIGHTFUL', 'anton', 150, CREAM), CX, 430, t, 1.7, kind='pop')
    speedlines(d, 100, 600, W - 100, 1480, -math.pi / 2, t, 0.5 * q, n=16, seed=9, length=140, speed=1300)
    dx, dy = 360 + 20 * math.sin(t * 1.3), 1180 + 10 * math.sin(t * 2.1)
    diver(d, dx, dy, 1.1, clamp((t - 4.9) * 3), G)
    fx, fy = 700 + 14 * math.sin(t * 1.7), lerp(1500, 1080, eo(p(t, 0.2, 1.2)))
    falcon_fly(d, fx, fy, 0.85, math.pi / 2, 1.0, q)
    # radar readout
    if t > 2.6:
        rq = eo(p(t, 2.6, 0.35))
        bx0, by0, bx1, by1 = CX - 300, 640, CX + 300, 880
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=18, fill=A((10, 14, 10), rq), outline=A(GREEN, rq), width=4)
        place(L, timg('REPORTEDLY CLOCKED AT', 'cardob', 30, GREEN, track=3, shadow=False), CX, by0 + 40, a=rq)
        v = 242 * eo(p(t, 3.4, 0.9))
        place(L, timg(f'{int(round(v))} MPH', 'anton', 130, GREEN, shadow=False), CX, by0 + 150, a=rq)
        # radar sweep from the box to the falcon
        if t > 3.4:
            for k in range(3):
                rr = ((t - 3.4) * 300 + k * 70) % 220
                d.arc((fx - rr, fy - rr, fx + rr, fy + rr), 200, 340, fill=A(GREEN, 0.6 * (1 - rr / 220)), width=3)
    show(L, timg('(1999, behind a skydiver)', 'cardoi', 42, CREAM), CX, 1445, t, 5.3)


def s6(L, d, t, G, T):  # 20.65-28.17 "At that speed" 0.17-0.9 / "little bony cones in its nostrils" 1.07-2.9 / "are thought to tame the rushing air" 3.07-4.6 / "and a clear third eyelid" 4.82-6.3 / "shields its eyes" 6.32-7.4
    show(L, timg('At 200+ mph…', 'cardoi', 64, GOLD), CX, 300, t, 0.1)
    # top panel: nostril
    q1 = eo(p(t, 0.6, 0.4))
    px0, py0, px1, py1 = 90, 400, W - 90, 900
    d.rounded_rectangle((px0, py0, px1, py1), radius=24, fill=A(SKY_L, q1), outline=A(GOLD, q1), width=4)
    # big falcon head profile (facing left), clipped to the panel
    hs = 3.2
    hx_, hy_ = 700, 990
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    falcon_perch(ImageDraw.Draw(lay), hx_, hy_, hs, q1)
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((px0 + 4, py0 + 4, px1 - 4, py1 - 4), radius=22, fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), Image.new('L', (W, H), 0), mask))
    L.alpha_composite(lay)
    nx_, ny_ = hx_ - 76 * hs, hy_ - 108 * hs
    E(d, nx_, ny_, 13, 13, A(INK, q1))
    if t > 1.4:  # the bony cone (tubercle) inside the nostril, under a zoom ring
        cq = eo(p(t, 1.4, 0.4))
        rr = 62 + 5 * math.sin(t * 6)
        d.ellipse((nx_ - rr, ny_ - rr, nx_ + rr, ny_ + rr), outline=A(RED, cq), width=5)
        d.polygon([(nx_ - 8, ny_ - 9 * cq), (nx_ + 12 * cq, ny_), (nx_ - 8, ny_ + 9 * cq)], fill=A(CREAM, q1 * cq))
    # airflow arrows: straight in before 3.1, deflected after
    defl = eio(p(t, 3.1, 1.0))
    for k in range(4):
        u = ((t * 1.3) + k / 4) % 1
        yy = ny_ - 45 + k * 30
        sx = lerp(130, nx_ - 70, u)
        ey_ = yy + (yy - ny_) * 2.5 * defl * u
        a_ = q1 * math.sin(math.pi * u) * clamp(t - 0.9)
        d.line([(sx - 70, yy + (ey_ - yy) * 0.5), (sx, ey_)], fill=A(CREAM, a_), width=5)
        d.polygon([(sx + 14, ey_), (sx - 4, ey_ - 9), (sx - 4, ey_ + 9)], fill=A(CREAM, a_))
    show(L, chip('BONY NOSTRIL CONES', GOLD, 36), CX, 420, t, 1.2, kind='pop')
    show(L, timg('thought to tame the rushing air', 'cardoi', 46, CREAM), CX, 948, t, 3.1)
    # bottom panel: eye
    q2 = eo(p(t, 4.7, 0.4))
    py0, py1 = 1010, 1460
    d.rounded_rectangle((px0, py0, px1, py1), radius=24, fill=A((30, 24, 18), q2), outline=A(GOLD, q2), width=4)
    ex, ey = CX + 10, 1225
    E(d, ex, ey, 210, 150, A(SLATE_D, q2))
    E(d, ex, ey, 120, 120, A(YEL, q2))
    E(d, ex, ey, 92, 92, A(INK, q2))
    E(d, ex - 30, ey - 30, 18, 18, A(CREAM, q2))
    if t > 5.0:  # membrane sweeps across, front to back, repeatedly
        cyc = ((t - 5.0) / 1.1) % 1
        m = math.sin(math.pi * clamp(cyc * 1.4))
        if m > 0.01:
            xr = ex - 125 + 250 * m
            lay_w = xr - (ex - 125)

            def mem(dd):
                dd.ellipse((ex - 125, ey - 125, ex - 125 + 2 * lay_w, ey + 125), fill=A((200, 220, 230), 0.42 * q2))
                dd.arc((ex - 125, ey - 125, ex - 125 + 2 * lay_w, ey + 125), -90, 90, fill=A(CREAM, 0.8 * q2), width=4)
            if lay_w > 2:
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                mem(ImageDraw.Draw(lay))
                mask = Image.new('L', (W, H), 0)
                ImageDraw.Draw(mask).ellipse((ex - 120, ey - 120, ex + 120, ey + 120), fill=255)
                lay.putalpha(Image.composite(lay.getchannel('A'), Image.new('L', (W, H), 0), mask))
                L.alpha_composite(lay)
    show(L, chip('CLEAR THIRD EYELID', GOLD, 36), CX, 1030, t, 5.0, kind='pop')
    show(L, timg('shields its eyes', 'cardoi', 50, CREAM), CX, 1420, t, 6.3)


def s7(L, d, t, G, T):  # 28.17-30.90 "Then it knocks its prey" 0.15-1.3 / "out of the air with its feet" 1.35-2.6
    show(L, timg('Then it knocks its prey', 'cardoi', 60, GOLD), CX, 300, t, 0.1)
    show(L, timg('OUT OF THE AIR', 'anton', 120, CREAM), CX, 430, t, 1.3, kind='pop')
    show(L, timg('WITH ITS FEET', 'anton', 110, RED), CX, 560, t, 2.15, kind='pop')
    hit = 1.35
    px_ = lerp(140, 520, clamp(t / hit))
    py_ = 1100
    if t < hit:
        pigeon(d, px_, py_, 1.4, 1, t * 16)
        u = eio(p(t, 0.0, hit))
        fx, fy = lerp(820, px_ + 10, u), lerp(620, py_ - 70, u)
        speedlines(d, fx - 220, fy - 360, fx + 220, fy + 20, math.atan2(py_ - 620, px_ - 820), t, 0.8, n=10, seed=13,
                   col=GOLD, length=200, speed=2400)
        falcon_fly(d, fx, fy, 1.1, math.atan2(py_ - 70 - 620, px_ - 820), 1.0, 1)
    else:
        u = t - hit
        # pigeon tumbles away, falcon swoops on
        pigeon(d, px_ + 140 * u, py_ + 260 * u * u + 60 * u, 1.4, clamp(1 - u * 0.7), 0.4, ang=u * 4)
        fx, fy = px_ + 520 * u, py_ - 70 - 120 * u
        falcon_fly(d, fx, fy, 1.1, -0.5, clamp(1 - u * 2), 1, flap=math.sin(t * 16) * clamp(u * 2))
        rnd = random.Random(4)
        for k in range(14):  # feather puff
            ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(120, 360)
            x = px_ + math.cos(ang) * sp * u; y = py_ + math.sin(ang) * sp * u + 120 * u * u
            rot = ang + u * 6
            fa = clamp(1 - u / 1.3)
            d.polygon([(x + math.cos(rot) * 18, y + math.sin(rot) * 18), (x + math.cos(rot + 2.6) * 6, y + math.sin(rot + 2.6) * 6),
                       (x - math.cos(rot) * 18, y - math.sin(rot) * 18), (x + math.cos(rot - 2.6) * 6, y + math.sin(rot - 2.6) * 6)],
                      fill=A(CREAM, fa))
        if u < 0.25:
            r = 60 + 500 * u
            d.ellipse((px_ - r, py_ - r, px_ + r, py_ + r), outline=A(CREAM, 1 - u * 4), width=8)
        show(L, stamp('WHAM!', RED, 110, -6), 330, 830, t, hit, hit + 1.0, kind='pop')


CURVE = [(0.0, 0.95), (0.18, 0.9), (0.32, 0.8), (0.45, 0.45), (0.58, 0.12), (0.7, 0.05)]


def s8(L, d, t, G, T):  # 30.90-37.21 "The twist?" 0.08-0.7 / "A pesticide," 0.86-1.9 / "DDT," 2.04-3.4 / "nearly wiped it out" 3.63-4.8 / "of the eastern United States" 4.93-6.2
    show(L, timg('THE TWIST?', 'anton', 150, GOLD), CX, 330, t, 0.05, kind='pop')
    show(L, timg('a pesticide', 'cardoi', 60, CREAM), CX, 470, t, 0.95)
    show(L, chip('DDT', RED, 64, CREAM), CX, 580, t, 2.0, kind='pop')
    # chart
    q = eo(p(t, 0.2, 0.4))
    x0, x1, y0, y1 = 150, 900, 690, 1100
    d.line([(x0, y0), (x0, y1), (x1, y1)], fill=A(GOLD, q), width=4)
    place(L, timg('peregrines, eastern US', 'cardoi', 36, CREAM), (x0 + x1) / 2, y1 + 38, a=q)
    k = eio(p(t, 2.2, 2.6)) * CURVE[-1][0]
    pts = []
    for i in range(80):
        u = i / 79 * k
        for j in range(len(CURVE) - 1):
            if CURVE[j][0] <= u <= CURVE[j + 1][0]:
                w = (u - CURVE[j][0]) / (CURVE[j + 1][0] - CURVE[j][0])
                v = lerp(CURVE[j][1], CURVE[j + 1][1], eio(w)); break
        else:
            v = CURVE[0][1]
        pts.append((x0 + (x1 - x0) * u / 0.7 * 0.62, y1 - (y1 - y0) * v))
    if len(pts) > 1 and k > 0:
        d.line(pts, fill=A(RED, 1), width=7, joint='curve')
        E(d, pts[-1][0], pts[-1][1], 10, 10, A(RED, 1))
    egg(d, 770, 860, 1.2, eo(p(t, 1.0, 0.4)), eio(p(t, 2.4, 1.0)))
    if t > 2.4:
        place(L, timg('thin eggshells', 'cardoi', 34, CREAM), 770, 965, a=clamp((t - 2.6) * 3))
    show(L, stamp('NEARLY WIPED OUT', RED, 92, -6), CX, 1290, t, 3.7, kind='pop')
    show(L, timg('in the eastern United States', 'cardoi', 50, CREAM), CX, 1440, t, 4.95)


def s9(L, d, t, G, T):  # 37.21-40.48 "Today, it's back," 0.17-1.4 / "nesting on skyscrapers" 1.59-3.0
    show(L, timg('Today it’s', 'cardoi', 64, GOLD), CX, 300, t, 0.1)
    show(L, timg('BACK.', 'anton', 200, GREEN), CX, 450, t, 0.9, kind='pop')
    show(L, timg('nesting on skyscrapers', 'cardoi', 58, CREAM), CX, 590, t, 1.6)
    q = eo(p(t, 0.0, 0.5))
    d.rounded_rectangle((80, 680, W - 80, 1490), radius=26, fill=A(NIGHT, q))
    E(d, 820, 790, 50, 50, A(CREAM, 0.8 * q))
    E(d, 840, 776, 44, 44, A(NIGHT, q))
    rise_ = eo(p(t, 0.1, 1.2))
    base = 1490
    for (bx0, bx1, h, sd) in ((100, 250, 420, 1), (250, 380, 300, 2), (520, 680, 380, 4), (680, 840, 260, 5),
                              (840, 940, 340, 6)):
        building(d, bx0, bx1, base - h * rise_, base, q, sd)
    tall_top = base - 620 * rise_
    building(d, 380, 520, tall_top, base, q, 3)
    d.rectangle((370, tall_top - 12, 530, tall_top), fill=A((70, 72, 84), q))  # ledge
    # nest + falcon on the ledge
    if t > 1.5:
        nq = eo(p(t, 1.5, 0.4))
        for k in range(7):
            d.arc((392 + k * 6, tall_top - 34, 470 + k * 6, tall_top + 4), 0, 180, fill=A((150, 112, 70), nq), width=4)
        for k in range(3):
            E(d, 418 + k * 20, tall_top - 22, 10, 12, A((214, 170, 130), nq))
    fy = lerp(700, tall_top - 46, eo(p(t, 0.4, 1.0)))
    if t < 1.4:
        falcon_fly(d, 470 + 60 * (1 - eo(p(t, 0.4, 1.0))), fy, 0.6, math.pi / 2, 0.3, q, flap=math.sin(t * 16))
    else:
        falcon_perch(d, 470, tall_top - 104, 0.5, 1, look=math.sin(t * 3))


def s10(L, d, t, G, T):  # 40.48-42.70 "What's the fastest" 0.2-1.2 / "you've ever gone?" 1.2-2.1
    speedlines(d, 60, 280, W - 60, 1500, math.pi, t, 0.6, n=22, seed=17, col=GOLD, length=260, speed=1800)
    pop(L, timg("WHAT'S THE", 'anton', 120, CREAM), CX, 480, t, 0.15)
    pop(L, timg('FASTEST', 'anton', 210, RED), CX, 660, t, 0.5)
    pop(L, timg("YOU'VE EVER GONE?", 'anton', 100, CREAM), CX, 840, t, 1.2)
    show(L, timg('Tell me in the comments', 'cardoi', 50, GOLD), CX, 960, t, 1.5)
    falcon_fly(d, lerp(W + 150, CX, eo(p(t, 0.0, 0.9))), 1230, 1.0, math.pi, 1.0, 1)


def s11(L, d, t, G, T):  # 42.70-47.2 "Follow" 0.25-0.6 / "for a fact that sounds made up" 0.6-2.4 / "every day" 2.61-3.4
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 380, t, 0.2)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 555, t, 0.6, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 715, t, 2.6)
    # falcon circles (wings spread, soaring)
    ang = t * 1.4
    fx, fy = CX + 250 * math.cos(ang), 1120 + 120 * math.sin(ang)
    falcon_fly(d, fx, fy, 0.75, ang + math.pi / 2, 0.0, eo(p(t, 0.1, 0.5)), flap=0.3 * math.sin(t * 5),
               glow=clamp((t - 2.6) * 2))


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
CUTS = [0.0, 3.85, 5.52, 9.92, 13.92, 20.65, 28.17, 30.90, 37.21, 40.48, 42.70, 47.2]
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
