"""Greenland shark: the ~400-year-old vertebrate (23:00 slot, 2026-12-06, animal fun-facts day).
Devices: shape-drawn Greenland shark (slow tail sweep, two small dorsals), faint year odometer rolling back to 1776,
shape-drawn North Atlantic / Arctic map with dotted range and ice floes, X-ray skeleton with a magnifier sweeping the
cartilage spine, eye cross-section zooming to a glowing lens core, onion-layer lens growing outward + padlock on the
core, 5 m measuring tape with a human silhouette for scale, age odometer to ~392 with a 272-512 error bar, horizontal
lifespan bar chart (human / bowhead / shark with a hatched uncertainty band), three-row fact strip (ruler under 1 cm,
walker outpacing the shark, cake with ~150).
Usage: python3 ep_2026_12_06_greenland_shark.py stills g1 g2 ... | scene i
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, comp,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-06-2300')
os.makedirs(R.HERE, exist_ok=True)

SKIN = (118, 120, 128)
SKIN2 = (86, 86, 94)
BELLY = (150, 150, 152)
DARK = (30, 22, 16)
SEA = (40, 52, 58)
ICE = (214, 224, 226)
LAND = (92, 74, 52)
BONE = (200, 212, 214)
LENS = (170, 196, 204)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)


def xf(pts, cx, cy, s=1.0, ang=0.0, fx=1):
    c, sn = math.cos(ang), math.sin(ang)
    return [(cx + s * (fx * x * c - y * sn), cy + s * (fx * x * sn + y * c)) for x, y in pts]


def ell(cx, cy, rx, ry, n=36):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def rot_about(pts, ox, oy, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c) for x, y in pts]


# ---------- the shark (snout points to +x; 1 unit ~ 1 px at s=1, total length ~740) ----------
TOP = [(300, 4), (292, -24), (268, -48), (210, -70), (110, -84), (0, -88), (-100, -78), (-200, -54), (-280, -28), (-322, -16)]
BOT = [(-322, 16), (-280, 28), (-200, 52), (-100, 74), (0, 84), (100, 80), (200, 64), (262, 44), (292, 22)]
TAIL = [(-322, -16), (-352, -40), (-418, -98), (-446, -104), (-430, -52), (-412, 0), (-430, 52), (-440, 78), (-410, 74), (-352, 34), (-322, 16)]
D1 = [(0, -86), (30, -128), (62, -124), (78, -84)]
D2 = [(-150, -66), (-130, -98), (-106, -96), (-98, -70)]
PEC = [(150, 58), (96, 136), (128, 140), (186, 60)]
PEL = [(-120, 68), (-156, 108), (-128, 106), (-92, 72)]


def shark(d, x, y, s=1.0, a=1.0, G=0.0, fx=1, sway=1.0, col=SKIN, outline=None, skeleton=0.0):
    sw = 0.14 * sway * math.sin(G * 1.6)
    tail = rot_about(TAIL, -322, 0, sw)
    body = TOP + [(-322, -16)] + tail[1:-1] + BOT
    bend = lambda pts: [(px, py + (14 * sway * math.sin(G * 1.6 - 1.2) * clamp((-px - 60) / 260) if px < -60 else 0)) for px, py in pts]
    T = lambda pts: xf(bend(pts), x, y, s, 0, fx)
    for f in (D1, D2, PEL):
        d.polygon(T(f), fill=A(SKIN2 if col == SKIN else col, a))
    d.polygon(T(body), fill=A(col, a), outline=A(outline, a) if outline else None)
    if col == SKIN:
        # darker back / paler belly
        d.polygon(T([(260, -50), (110, -80), (0, -84), (-100, -74), (-200, -50), (-270, -24), (-200, -20), (-80, -30), (60, -34), (220, -30)]), fill=A(SKIN2, a * 0.55))
        d.polygon(T([(250, 46), (200, 58), (100, 72), (0, 78), (-100, 66), (-200, 44), (-100, 40), (40, 46), (180, 40)]), fill=A(BELLY, a * 0.5))
        for gx in (150, 162, 174, 186, 198):
            d.line(T([(gx, -16), (gx - 6, 22)]), fill=A(SKIN2, a), width=max(1, int(3 * s)))
        d.line(T([(236, 40), (270, 34)]), fill=A(SKIN2, a), width=max(1, int(3 * s)))
        ex, ey = T([(236, -22)])[0]
        r = 10 * s
        d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=A((40, 70, 78), a))
        d.ellipse((ex - r * 0.45, ey - r * 0.45, ex + r * 0.45, ey + r * 0.45), fill=A(ICE, a * 0.8))
    d.polygon(T(PEC), fill=A(SKIN2 if col == SKIN else col, a))
    if skeleton > 0:
        # X-ray: cartilage spine as soft segments, skull block
        for k in range(26):
            vx = 150 - k * 18.5
            (px, py), = T([(vx, -4 + 0.02 * (vx + 300) * 0)])
            r = 7 * s
            d.rounded_rectangle((px - r, py - r * 1.3, px + r, py + r * 1.3), radius=int(r * 0.6), fill=A(BONE, skeleton * 0.85))
        d.polygon(T([(150, -40), (270, -30), (290, 0), (270, 26), (150, 34)]), outline=A(BONE, skeleton), width=max(2, int(4 * s)))
        for k in range(1, 9):
            vx = 130 - k * 50
            d.line(T([(vx, -6), (vx - 14, -50 + k * 3)]), fill=A(BONE, skeleton * 0.5), width=max(1, int(3 * s)))
            d.line(T([(vx, 6), (vx - 14, 46 - k * 3)]), fill=A(BONE, skeleton * 0.5), width=max(1, int(3 * s)))


def bubbles(d, x0, y0, G, a=1.0, n=6, seed=1):
    rnd = random.Random(seed)
    for k in range(n):
        ph = (G * 0.35 + rnd.random()) % 1
        bx = x0 + rnd.uniform(-30, 30) + 8 * math.sin(G * 2 + k)
        by = y0 - ph * 260
        r = 4 + rnd.random() * 7
        d.ellipse((bx - r, by - r, bx + r, by + r), outline=A(ICE, a * (1 - ph) * 0.6), width=2)


def walker(d, x, y, s, G, a=1.0, col=CREAM):
    ph = G * 6
    hip = (x, y - 100 * s)
    neck = (x + 6 * s, y - 190 * s)
    w = max(2, int(12 * s))
    for sgn in (1, -1):
        sa = 0.45 * math.sin(ph) * sgn
        knee = (hip[0] + 50 * s * math.sin(sa), hip[1] + 50 * s * math.cos(sa))
        foot = (knee[0] + 50 * s * math.sin(sa - 0.2 * (1 + sgn * math.sin(ph))), knee[1] + 50 * s * math.cos(sa))
        d.line([hip, knee, foot], fill=A(col, a), width=w, joint='curve')
        aa = -0.5 * math.sin(ph) * sgn
        elb = (neck[0] + 45 * s * math.sin(aa), neck[1] + 10 * s + 45 * s * math.cos(aa))
        hand = (elb[0] + 40 * s * math.sin(aa + 0.4), elb[1] + 40 * s * math.cos(aa + 0.4))
        d.line([(neck[0], neck[1] + 8 * s), elb, hand], fill=A(col, a), width=w, joint='curve')
    d.line([hip, neck], fill=A(col, a), width=w)
    r = 24 * s
    d.ellipse((neck[0] - r + 4 * s, neck[1] - 2 * r - 4 * s, neck[0] + r + 4 * s, neck[1] - 4 * s), fill=A(col, a))


def human(d, x, base, h, a=1.0, col=CREAM):
    # standing silhouette of height h px, feet at base
    u = h / 100
    d.ellipse((x - 7 * u, base - 100 * u, x + 7 * u, base - 86 * u), fill=A(col, a))
    d.rounded_rectangle((x - 11 * u, base - 84 * u, x + 11 * u, base - 46 * u), radius=int(5 * u), fill=A(col, a))
    d.rounded_rectangle((x - 16 * u, base - 82 * u, x - 11 * u, base - 50 * u), radius=int(2 * u), fill=A(col, a))
    d.rounded_rectangle((x + 11 * u, base - 82 * u, x + 16 * u, base - 50 * u), radius=int(2 * u), fill=A(col, a))
    d.rounded_rectangle((x - 10 * u, base - 48 * u, x - 1 * u, base), radius=int(2 * u), fill=A(col, a))
    d.rounded_rectangle((x + 1 * u, base - 48 * u, x + 10 * u, base), radius=int(2 * u), fill=A(col, a))


def padlock(d, x, y, s, a=1.0, col=GOLD):
    d.arc((x - 30 * s, y - 70 * s, x + 30 * s, y - 10 * s), 180, 360, fill=A(col, a), width=max(2, int(10 * s)))
    d.line([(x - 30 * s, y - 40 * s), (x - 30 * s, y - 8 * s)], fill=A(col, a), width=max(2, int(10 * s)))
    d.line([(x + 30 * s, y - 40 * s), (x + 30 * s, y - 8 * s)], fill=A(col, a), width=max(2, int(10 * s)))
    d.rounded_rectangle((x - 46 * s, y - 12 * s, x + 46 * s, y + 58 * s), radius=int(10 * s), fill=A(col, a))
    d.ellipse((x - 9 * s, y + 8 * s, x + 9 * s, y + 26 * s), fill=A(DARK, a))
    d.rectangle((x - 4 * s, y + 20 * s, x + 4 * s, y + 42 * s), fill=A(DARK, a))


def flash(L, q, col=GOLD, amax=0.3):
    if q <= 0 or q >= 1: return
    L.alpha_composite(Image.new('RGBA', (W, H), col + (int(255 * amax * (1 - q)),)))


# ---------- map ----------
def mxy(lon, lat):
    return 520 + (lon + 25) * 7.4, 1230 - (lat - 55) * 18.5


GREENLAND = [(-73, 78), (-68, 80), (-60, 82), (-45, 83.3), (-30, 83.4), (-20, 82), (-18, 79.5), (-20, 76), (-22, 72.5),
             (-25, 70), (-32, 68), (-38, 65.6), (-42, 62), (-44, 59.8), (-48, 61), (-51, 64), (-53, 67), (-55, 70.5),
             (-58, 75), (-66, 76.5)]
ICELAND = [(-24, 65.5), (-22.5, 66.4), (-16, 66.5), (-13.6, 65.2), (-15, 64.2), (-18.5, 63.4), (-22.7, 63.8)]
BAFFIN = [(-91, 72), (-80, 73.5), (-72, 71.5), (-66, 68), (-62, 66.5), (-64.5, 63), (-73, 62.5), (-78, 64), (-86, 66), (-91, 66)]
LABRADOR = [(-91, 55), (-91, 62), (-79, 62), (-77, 58), (-69, 59), (-64, 60.3), (-61, 56.5), (-57, 55), (-91, 55)]
SCAND = [(4.8, 58), (5.5, 61), (8, 63), (12, 65.5), (14, 67.5), (18, 69.5), (24, 71), (31, 70.4), (40, 70), (40, 55), (12, 55), (10, 58), (6, 58)]
SVALBARD = [(11, 79.5), (16, 80.2), (22, 80.4), (27, 79.6), (21, 78), (17, 76.6), (13, 77.6)]
BRITAIN = [(-5.5, 55), (-6, 57), (-5, 58.6), (-3, 58.6), (-2, 57.6), (-1.8, 55.5)]


@functools.lru_cache(None)
def land_mask():
    m = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(m)
    for poly in (GREENLAND, ICELAND, BAFFIN, LABRADOR, SCAND, SVALBARD, BRITAIN):
        md.polygon([mxy(*q) for q in poly], fill=255)
    return m


def draw_map(L0, q, G, dots=0.0):
    x0, y0 = mxy(-65, 55); x1, y1 = mxy(40, 84)
    x0, x1 = 100, 940
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rectangle((x0, y1, x1, y0), fill=A(SEA, q * 0.9), outline=A(GOLD, q * 0.8), width=3)
    if dots > 0:
        m = land_mask()
        k = 0
        for yy in range(int(y1) + 14, int(y0) - 6, 26):
            for xx in range(x0 + 14, x1 - 6, 26):
                k += 1
                if m.getpixel((xx, yy)): continue
                ph = (yy - y1) / (y0 - y1)
                if dots < 1 - ph * 0.0 and (k * 37 % 100) / 100 > dots: continue
                tw = 0.6 + 0.4 * math.sin(G * 2 + k)
                d.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), fill=A(GOLD, q * 0.55 * tw))
    for poly in (GREENLAND, ICELAND, BAFFIN, LABRADOR, SCAND, SVALBARD, BRITAIN):
        pts = [mxy(*pp) for pp in poly]
        d.polygon(pts, fill=A(LAND, q), outline=A(CREAM, q * 0.6))
    # Greenland ice sheet
    d.polygon([mxy(*pp) for pp in [(-60, 81), (-40, 82.4), (-26, 81.5), (-24, 76), (-27, 71), (-36, 67), (-44, 62.5), (-49, 64), (-51, 69), (-55, 75), (-62, 79)]],
              fill=A(ICE, q * 0.85))
    for k in range(7):
        fx = 150 + (k * 113 + G * 6) % 780
        fy = y1 + 26 + (k * 37) % 30
        d.polygon(ell(fx, fy, 22 + (k % 3) * 8, 8, 8), fill=A(ICE, q * 0.7))
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rectangle((x0, y1, x1, y0), fill=255)
    L.putalpha(Image.composite(L.getchannel('A'), m, m))
    L0.alpha_composite(L)
    ImageDraw.Draw(L0).rectangle((x0, y1, x1, y0), outline=A(GOLD, q * 0.8), width=3)


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-4.9 "There may be" .1-.6 / "sharks alive today" .6-2.0 / "born before" 2.3-3.2 / "the United States" 3.2-4.2 / "existed" 4.2-4.8
    qy = eio(p(t, 2.3, 1.9))
    yr = int(round(2026 - (2026 - 1776) * qy))
    pulse = 1 + 0.06 * max(0, 1 - (t - 4.2) * 3) if t > 4.2 else 1
    place(L, timg(str(yr), 'anton', 400, RED if t > 4.2 else GOLD, shadow=False), CX, 1060, a=0.10 * clamp(t * 3) + (0.06 if t > 4.2 else 0), s=pulse)
    rise(L, timg('There may be', 'cardoi', 70, GOLD), CX, 320, t, 0.1, 0.35)
    pop(L, timg('SHARKS ALIVE TODAY', 'anton', 112, CREAM), CX, 450, t, 0.6)
    rise(L, timg('that were born before', 'cardoi', 66, GOLD), CX, 590, t, 2.2, 0.35)
    pop(L, timg('THE UNITED STATES', 'anton', 106, CREAM), CX, 720, t, 3.2)
    pop(L, timg('EXISTED.', 'anton', 190, RED), CX, 900, t, 4.15)
    q = eo(p(t, 0.0, 1.2))
    sx = 1250 - 620 * eio(p(t, 0.0, 4.9)) - 120 * (1 - q)
    shark(d, sx, 1380, 0.78, q, G, fx=-1)
    bubbles(d, sx - 250, 1330, G, q * 0.8, seed=3)


def s2(L, d, t, G, T):  # 4.9-12.1 "Meet" .2 / "the Greenland shark" .8-1.9 / "a giant of the freezing" 2.1-3.6 / "dark waters" 3.7-4.7 / "of the North Atlantic" 5.0-6.0 / "and the Arctic" 6.1-7.1
    rise(L, timg('Meet the', 'cardoi', 66, GOLD), CX, 310, t, 0.15, 0.35)
    pop(L, timg('GREENLAND SHARK', 'anton', 124, CREAM), CX, 430, t, 0.8)
    q = eo(p(t, 1.8, 0.6))
    if q > 0:
        draw_map(L, q, G, dots=eio(p(t, 4.6, 1.8)))
        # tiny shark icon cruising in the Denmark Strait / Irminger Sea
        mx, my = mxy(-34 + 6 * math.sin(G * 0.3), 63.5)
        shark(d, mx, my, 0.1, q, G, fx=-1 if math.cos(G * 0.3) > 0 else 1)
    if t > 5.0:
        qa = eo(p(t, 5.0, 0.4))
        x, y = mxy(-30, 58.5)
        place(L, timg('NORTH ATLANTIC', 'cardob', 34, CREAM, track=6), x, y, a=qa)
    if t > 6.1:
        qa = eo(p(t, 6.1, 0.4))
        x, y = mxy(5, 76.5)
        place(L, timg('ARCTIC', 'cardob', 34, CREAM, track=6), x, y, a=qa)
    rise(L, timg('freezing, dark waters', 'cardoi', 62, GOLD), CX, 1330, t, 2.9, 0.4)
    pop(L, timg('NORTH ATLANTIC · ARCTIC', 'anton', 74, CREAM), CX, 1440, t, 5.0)


def s3(L, d, t, G, T):  # 12.1-17.5 "For years" .2-1.0 / "no one could tell its age" 1.1-2.6 / "It has no bony growth rings" 2.8-4.5 / "to count" 4.5-5.0
    rise(L, timg('For years,', 'cardoi', 66, GOLD), CX, 310, t, 0.2, 0.35)
    pop(L, timg('HOW OLD?', 'anton', 140, CREAM), CX, 450, t, 1.1)
    q = eo(p(t, 0.3, 0.6))
    xr = eo(p(t, 2.6, 0.5))
    if q > 0:
        sx, sy, ss = CX + 75, 900, 0.95
        # x-ray light box
        d.rounded_rectangle((90, 650, 950, 1150), radius=18, fill=A((28, 40, 46), q * (0.4 + 0.5 * xr)), outline=A(GOLD, q * 0.6), width=3)
        shark(d, sx, sy, ss, q * (1 - 0.65 * xr), G * 0.4, fx=1, sway=0.3)
        if xr > 0:
            shark(d, sx, sy, ss, xr * 0.35, G * 0.4, fx=1, sway=0.3, col=(60, 90, 100), skeleton=xr)
            # magnifier sweeping along the spine
            mq = eio(p(t, 2.9, 1.8))
            mx = sx + 150 * ss - mq * 420 * ss
            my = sy - 4 * ss
            r = 78
            d.ellipse((mx - r, my - r, mx + r, my + r), outline=A(CREAM, xr), width=8)
            d.line([(mx + r * 0.7, my + r * 0.7), (mx + r * 1.6, my + r * 1.6)], fill=A(CREAM, xr), width=16)
            if t > 4.0:
                place(L, timg('?', 'anton', 80, RED), mx, my - 120, a=clamp((t - 4.0) * 3))
    pop(L, timg('NO BONY GROWTH RINGS', 'anton', 92, RED), CX, 1280, t, 2.85)
    rise(L, timg('to count.', 'cardoi', 62, GOLD), CX, 1395, t, 4.5, 0.35)


def eye_diagram(d, cx, cy, R0, a, core=0.0, G=0.0):
    d.ellipse((cx - R0, cy - R0, cx + R0, cy + R0), fill=A((52, 62, 66), a), outline=A(CREAM, a), width=6)
    d.ellipse((cx - R0 * 0.82, cy - R0 * 0.82, cx + R0 * 0.82, cy + R0 * 0.82), outline=A(GOLD, a * 0.5), width=3)
    lr = R0 * 0.42
    d.ellipse((cx - lr, cy - lr, cx + lr, cy + lr), fill=A(LENS, a), outline=A(ICE, a), width=4)
    if core > 0:
        cr = lr * 0.38
        glow = 0.75 + 0.25 * math.sin(G * 5)
        for k in range(4, 0, -1):
            rr = cr * (1 + k * 0.25 * core)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=A(RED, a * core * 0.12 * glow))
        d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=A(RED, a * core))


def s4(L, d, t, G, T):  # 17.5-23.5 "So in 2016" .4-2.1 / "scientists radiocarbon-dated" 2.4-4.3 / "the core of its eye lens" 4.3-5.9
    rise(L, timg('So, in', 'cardoi', 66, GOLD), CX, 310, t, 0.35, 0.35)
    pop(L, timg('2016', 'anton', 150, CREAM), CX, 440, t, 1.2)
    rise(L, timg('scientists', 'cardoi', 62, GOLD), CX, 560, t, 2.4, 0.3)
    pop(L, timg('RADIOCARBON-DATED', 'anton', 96, CREAM), CX, 670, t, 3.1)
    z = eio(p(t, 0.4, 3.6))
    q = eo(p(t, 0.2, 0.6))
    if q > 0:
        # shark head close-up that hands over to the eye diagram
        hs = 2.2
        hx = CX - 236 * hs + 0
        sa = q * (1 - eio(p(t, 2.6, 0.8)))
        if sa > 0:
            shark(d, hx, 1080, hs, sa, G * 0.3, fx=1, sway=0.0)
            ex, ey = hx + 236 * hs, 1080 - 22 * hs
            rr = 34 + 30 * math.sin(G * 4) ** 2
            d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), outline=A(GOLD, sa), width=4)
        ea = eo(p(t, 2.6, 0.8))
        if ea > 0:
            eye_diagram(d, CX, 1060, 250 * (0.4 + 0.6 * ea), ea, core=eo(p(t, 4.4, 0.6)), G=G)
            place(L, timg('LENS', 'cardob', 34, GOLD, track=6), CX, 1060 + 250 * (0.4 + 0.6 * ea) * 0.42 + 34, a=ea)
    if t > 4.4:
        qa = eo(p(t, 4.4, 0.4))
        place(L, timg('C-14', 'anton', 60, RED), CX + 300, 860, a=qa)
        d.line([(CX + 260, 890), (CX + 60, 1040)], fill=A(RED, qa), width=4)
    rise(L, timg('THE CORE OF ITS EYE LENS', 'anton', 82, CREAM), CX, 1420, t, 4.3, 0.35)


def s5(L, d, t, G, T):  # 23.5-27.0 "which forms before birth" .2-1.7 / "and never changes" 1.9-3.3
    cy = 860
    n = 9
    grow = eio(p(t, 0.1, 1.8))
    for k in range(n, 0, -1):
        if k > 1 + grow * (n - 1) + 0.999: continue
        r = 44 + (k - 1) * 40
        qq = clamp(1 + grow * (n - 1) - (k - 1))
        col = tuple(int(LENS[i] * (0.55 + 0.45 * (k / n))) for i in range(3))
        d.ellipse((CX - r, cy - r * 0.94, CX + r, cy + r * 0.94), fill=A(col, qq), outline=A(ICE, qq * 0.6), width=2)
    d.ellipse((CX - 44, cy - 41, CX + 44, cy + 41), fill=A(RED, 1))
    # labels with leader lines
    if t > 0.3:
        qa = eo(p(t, 0.3, 0.4))
        d.line([(CX - 30, cy), (CX - 380, cy - 300)], fill=A(RED, qa), width=4)
        place(L, timg('CORE', 'anton', 58, RED), CX - 380, cy - 345, a=qa)
    if t > 1.0:
        qa = eo(p(t, 1.0, 0.4))
        r = 44 + 8 * 40
        d.line([(CX + r * 0.72, cy - r * 0.68), (CX + 300, cy - 330)], fill=A(GOLD, qa), width=3)
        place(L, timg('later layers', 'cardoi', 44, GOLD), CX + 260, cy - 372, a=qa)
    pq = eback(clamp(p(t, 1.95, 0.4)))
    if t > 1.95:
        padlock(d, CX, cy - 20, 0.9 * pq, clamp((t - 1.95) * 4))
    pop(L, timg('FORMS BEFORE BIRTH', 'anton', 98, CREAM), CX, 1340, t, 0.4)
    pop(L, timg('…AND NEVER CHANGES.', 'anton', 86, RED), CX, 1460, t, 1.95)
    rise(L, timg('a time capsule from birth', 'cardoi', 54, GOLD), CX, 330, t, 2.2, 0.35)


def s6(L, d, t, G, T):  # 27.0-30.2 "The biggest female" .2-1.3 / "about 5 m long" 1.5-3.0
    pop(L, timg('THE BIGGEST FEMALE', 'anton', 100, CREAM), CX, 320, t, 0.3)
    q = eo(p(t, 0.1, 0.6))
    L_px = 760
    sc = L_px / 746
    x0 = CX - L_px / 2
    if q > 0:
        shark(d, x0 + 446 * sc + (1 - q) * 200, 800, sc, q, G, fx=1, sway=0.8)
    # measuring tape
    tq = eio(p(t, 1.5, 1.2))
    ty = 1000
    if t > 1.4:
        d.rectangle((x0, ty, x0 + L_px * tq, ty + 46), fill=A(GOLD, 1))
        for m in range(6):
            mx = x0 + m * L_px / 5
            if mx <= x0 + L_px * tq + 1:
                d.line([(mx, ty), (mx, ty + 46)], fill=A(INK, 1), width=4)
                place(L, timg(f'{m} m', 'cardob', 34, CREAM), mx, ty + 82, a=1)
            for k in range(1, 10):
                sx_ = mx + k * L_px / 50
                if m < 5 and sx_ <= x0 + L_px * tq:
                    d.line([(sx_, ty), (sx_, ty + (20 if k == 5 else 12))], fill=A(INK, 1), width=2)
    # human for scale (~1.75 m)
    hq = eo(p(t, 2.0, 0.5))
    if hq > 0:
        hh = 1.75 * L_px / 5
        human(d, x0 + L_px - 60, 1460, hh * 0.999, hq, CREAM)
        d.line([(x0 + L_px - 120, 1460), (x0 + L_px - 120, 1460 - hh)], fill=A(DIM, hq), width=3)
        place(L, timg('you ~1.75 m', 'cardoi', 40, DIM), x0 + L_px - 80, 1460 - hh - 36, a=hq)
    pop(L, timg('ABOUT 5 M', 'anton', 120, RED), CX - 200, 1300, t, 1.5)
    rise(L, timg('(16 ft)', 'cardoi', 50, GOLD), CX - 200, 1410, t, 2.0, 0.3)


def s7(L, d, t, G, T):  # 30.2-35.5 "came out at roughly" .2-1.2 / "390 years old" 1.2-3.1 / "give or take 120" 3.4-5.0
    rise(L, timg('came out at roughly', 'cardoi', 66, GOLD), CX, 320, t, 0.2, 0.35)
    cq = eio(p(t, 0.9, 1.6))
    n = int(round(392 * cq))
    hit = t > 2.5
    sc = 1 + 0.08 * max(0, 1 - (t - 2.5) * 4) if hit else 1
    # odometer drums
    s = f'{n:03d}'
    for k, ch in enumerate(s):
        x = CX - 200 + k * 200
        d.rounded_rectangle((x - 88, 470, x + 88, 760), radius=16, fill=A((34, 25, 18), 1), outline=A(GOLD, 0.8), width=3)
        d.line([(x - 88, 615), (x + 88, 615)], fill=A(INK, 0.6), width=2)
        place(L, timg(ch, 'anton', 230, RED if hit else CREAM, shadow=False), x, 610, s=sc)
    pop(L, timg('YEARS OLD', 'anton', 110, CREAM), CX, 860, t, 2.3)
    # error bar 272 .. 512 on an axis 200..600
    bq = eo(p(t, 3.4, 0.5))
    if bq > 0:
        ax0, ax1, ay = 130, 910, 1180
        X = lambda v: ax0 + (v - 200) / 400 * (ax1 - ax0)
        d.line([(ax0, ay), (ax1, ay)], fill=A(DIM, bq), width=3)
        for v in (200, 300, 400, 500, 600):
            d.line([(X(v), ay - 10), (X(v), ay + 10)], fill=A(DIM, bq), width=3)
            place(L, timg(str(v), 'cardob', 30, DIM), X(v), ay + 40, a=bq)
        sp = eio(p(t, 3.5, 0.9))
        lo, hi = 392 - 120 * sp, 392 + 120 * sp
        d.rectangle((X(lo), ay - 60, X(hi), ay - 30), fill=A(GOLD, bq * 0.55))
        for v in (lo, hi):
            d.line([(X(v), ay - 80), (X(v), ay - 10)], fill=A(GOLD, bq), width=5)
        d.ellipse((X(392) - 16, ay - 61, X(392) + 16, ay - 29), fill=A(RED, bq))
        if sp > 0.95:
            place(L, timg('272', 'anton', 54, GOLD), X(272), ay - 120, a=bq)
            place(L, timg('512', 'anton', 54, GOLD), X(512), ay - 120, a=bq)
    pop(L, timg('± 120 YEARS', 'anton', 100, GOLD), CX, 1370, t, 3.45)


def s8(L, d, t, G, T):  # 35.5-39.3 "Even the low end" .4-1.3 / "would make it" 1.3-1.8 / "the longest-lived vertebrate known" 1.8-3.6
    rise(L, timg('Even the low end', 'cardoi', 66, GOLD), CX, 320, t, 0.35, 0.35)
    ax0, ax1 = 140, 900
    X = lambda v: ax0 + v / 520 * (ax1 - ax0)
    rows = [('HUMAN (record)', 122, None, CREAM, 0.3), ('BOWHEAD WHALE', 211, None, CREAM, 0.6), ('GREENLAND SHARK', 272, 512, RED, 0.9)]
    for k, (lab, v, v2, col, st) in enumerate(rows):
        y = 560 + k * 230
        q = eo(p(t, st, 0.4))
        if q <= 0: continue
        place(L, timg(lab, 'cardob', 40, col if col != CREAM else CREAM, track=4), ax0 + 10 + timg(lab, 'cardob', 40, col, track=4).width / 2 - 10, y - 50, a=q)
        g = eio(p(t, st + 0.1, 0.8))
        d.rectangle((ax0, y, X(v * g), y + 70), fill=A(col if col != CREAM else GOLD, q))
        if v2 and g >= 1:
            g2 = eio(p(t, st + 0.9, 0.7))
            xe = X(v + (v2 - v) * g2)
            d.rectangle((X(v), y, xe, y + 70), outline=A(RED, q), width=4)
            for hx in range(int(X(v)), int(xe) - 10, 24):
                d.line([(hx, y + 70), (min(hx + 30, xe), y)], fill=A(RED, q * 0.6), width=3)
        num = f'{v}' if not v2 else f'{v}–{v2}'
        if g > 0.9:
            im = timg(num + ' yrs', 'anton', 52, INK, shadow=False)
            comp(L, im, ax0 + 16 - int(52 * 0.25), y + 35 - im.height / 2)
    hq = eo(p(t, 1.3, 0.3))
    if hq > 0:
        xl = X(272)
        for ya, yb in ((535, 712), (765, 942), (995, 1250)):
            d.line([(xl, ya), (xl, yb)], fill=A(GOLD, hq), width=3)
        place(L, timg('low end', 'cardoi', 40, GOLD), xl + 80, 1240, a=hq)
    pop(L, timg('LONGEST-LIVED', 'anton', 110, CREAM), CX, 1420 - 40, t, 1.8)
    rise(L, timg('vertebrate known', 'cardoi', 56, GOLD), CX, 1490, t, 2.6, 0.3)


def cake(d, cx, base, s, a, n_lit, G):
    d.rounded_rectangle((cx - 120 * s, base - 110 * s, cx + 120 * s, base), radius=int(12 * s), fill=A((150, 104, 74), a))
    d.rounded_rectangle((cx - 120 * s, base - 120 * s, cx + 120 * s, base - 84 * s), radius=int(12 * s), fill=A(CREAM, a))
    for k in range(5):
        dx = cx - 100 * s + k * 50 * s
        d.ellipse((dx - 12 * s, base - 96 * s, dx + 12 * s, base - 66 * s), fill=A(CREAM, a))
    d.rectangle((cx - 140 * s, base, cx + 140 * s, base + 12 * s), fill=A(GOLD, a))
    for k in range(9):
        x = cx - 104 * s + k * 26 * s
        d.rectangle((x - 4 * s, base - 160 * s, x + 4 * s, base - 120 * s), fill=A(ICE, a))
        if k < n_lit:
            fl = 1 + 0.15 * math.sin(G * 13 + k)
            d.ellipse((x - 6 * s, base - (180 + 8 * fl) * s, x + 6 * s, base - 160 * s), fill=A(GOLD, a))


def s9(L, d, t, G, T):  # 39.3-46.35 "It grows less than a centimetre a year" .3-2.2 / "cruises slower than you walk" 2.5-4.2 / "and may not breed until it's around 150" 4.3-6.9
    # row 1: ruler
    q1 = eo(p(t, 0.2, 0.4))
    if q1 > 0:
        y = 420
        d.rectangle((150, y - 40, 470, y + 40), fill=A(GOLD, q1))
        for k in range(0, 33):
            x = 150 + k * 10
            hgt = 30 if k % 10 == 0 else (20 if k % 5 == 0 else 12)
            d.line([(x, y - 40), (x, y - 40 + hgt)], fill=A(INK, q1), width=2)
        gq = eio(p(t, 0.9, 1.0))
        d.rectangle((150, y + 8, 150 + 92 * gq, y + 28), fill=A(RED, q1))
        pop(L, timg('< 1 CM', 'anton', 92, CREAM), 700, y - 20, t, 0.6)
        rise(L, timg('of growth a year', 'cardoi', 46, GOLD), 700, y + 60, t, 1.2, 0.3)
    # row 2: walker outpaces the shark
    q2 = eo(p(t, 2.4, 0.4))
    if q2 > 0:
        y = 960
        d.line([(110, y + 10), (930, y + 10)], fill=A(DIM, q2 * 0.6), width=3)
        prog = clamp((t - 2.4) / 4.5)
        walker(d, 580 + 300 * prog, y, 0.9, G, q2)
        shark(d, 230 + 140 * prog, y - 100, 0.4, q2, G * 0.6, fx=1, sway=0.6)
        pop(L, timg('SLOWER THAN YOU WALK', 'anton', 84, CREAM), CX, 600, t, 2.7)
    # row 3: cake with ~150
    q3 = eo(p(t, 4.3, 0.4))
    if q3 > 0:
        y = 1380
        n_lit = int(9 * clamp((t - 4.6) / 1.4))
        cake(d, 270, y, 0.9, q3, n_lit, G)
        pop(L, timg('BREEDS AT', 'anton', 70, CREAM), 690, 1150, t, 4.4)
        pop(L, timg('~150?', 'anton', 170, RED), 690, 1300, t, 5.4)


def s10(L, d, t, G, T):  # 46.35-end "Follow" .25-.55 / "for a fact that sounds made up" .55-2.3 / "every day" 2.55-3.3
    pop(L, timg('FOLLOW', 'anton', 180, CREAM), CX, 420, t, 0.2)
    rise(L, timg('for a fact that', 'cardoi', 66, GOLD), CX, 575, t, 0.55, 0.4)
    rise(L, timg('sounds made up,', 'cardoi', 66, GOLD), CX, 660, t, 1.3, 0.4)
    pop(L, timg('EVERY DAY.', 'anton', 140, RED), CX, 810, t, 2.5)
    q = eo(p(t, 0.2, 0.9))
    sx = 1350 - 760 * eio(p(t, 0.0, 4.0))
    shark(d, sx, 1250, 0.72, q, G, fx=-1)
    bubbles(d, sx + 260, 1200, G, q * 0.8, seed=8)


CUTS = [0.0, 4.9, 12.1, 17.5, 23.5, 27.0, 30.2, 35.5, 39.3, 46.35, 50.4]
FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]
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
