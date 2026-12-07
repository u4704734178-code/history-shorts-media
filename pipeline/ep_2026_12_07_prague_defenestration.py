"""Second Defenestration of Prague, 23 May 1618 (18:00 slot, 2026-12-07).
Devices: shape-drawn 17th-century gentlemen (brimmed hat, ruff, cloak) flung out of an arched castle window, year
odometer 1618->1648 with crossed swords, Prague skyline silhouette (castle, cathedral spires, river, bridge arches),
split screen nobles vs Habsburg crown with a 'religious freedom' scroll rolling itself shut, nobles marching into a
castle gate with a portcullis, three name medallions (Slavata, Martinic, Fabricius) that tip and drop, wall
cross-section with a falling-height ruler and live foot counter into the moat (the three then stand up), two-version
split card (angel wings vs a buzzing heap), coat of arms with a falling arrow + 'VON HOHENFALL' ribbon, city network
map where the fire spreads out from Prague, death-toll counter.
Usage: python3 ep_2026_12_07_prague_defenestration.py stills g1 g2 ... | scene i
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble, comp,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-07-1800')
os.makedirs(R.HERE, exist_ok=True)

STONE = (96, 84, 70)
STONE2 = (72, 62, 52)
STONED = (52, 44, 36)
GLOW = (120, 78, 34)
CLOAK = (44, 34, 28)
CLOAK2 = (86, 40, 34)
WATER = (40, 56, 62)
HEAP = (92, 66, 40)
HEAP2 = (70, 50, 30)
PAPER = (230, 218, 188)
DARK = (26, 19, 14)
SKY = (60, 46, 34)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)


def xf(pts, cx, cy, s=1.0, ang=0.0, fx=1):
    c, sn = math.cos(ang), math.sin(ang)
    return [(cx + s * (fx * x * c - y * sn), cy + s * (fx * x * sn + y * c)) for x, y in pts]


def ell(cx, cy, rx, ry, n=28):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ---------- props ----------
def gent(d, x, y, s=1.0, a=1.0, ang=0.0, col=CLOAK, flail=0.0, G=0.0, ph=0.0, legs=True):
    """17th-century man centred on (x, y); spans y -130..130 at s=1. flail>0 throws the arms up."""
    T = lambda pts: xf(pts, x, y, s, ang)
    w = max(2, int(14 * s))
    if legs:
        kick = flail * 0.5 * math.sin(G * 11 + ph)
        for sx in (-1, 1):
            d.line(T([(sx * 16, 60), (sx * 18 + kick * 30 * sx, 128)]), fill=A(DARK, a), width=max(2, int(17 * s)))
    # arms
    for sx in (-1, 1):
        if flail > 0:
            wave = math.sin(G * 9 + ph + sx) * 0.4
            ang_a = sx * (2.4 + wave) * flail + sx * 0.3 * (1 - flail)
        else:
            ang_a = sx * 0.3
        hx, hy = sx * 40 + math.sin(ang_a) * 80, -40 + math.cos(ang_a) * 80
        d.line(T([(sx * 40, -40), (hx, hy)]), fill=A(col, a), width=max(2, int(18 * s)))
        d.polygon(T(ell(hx, hy, 9, 9, 10)), fill=A(CREAM, a))
    d.polygon(T([(-44, -52), (44, -52), (60, 70), (-60, 70)]), fill=A(col, a))
    d.line(T([(0, -40), (0, 66)]), fill=A(GOLD, a * 0.55), width=max(1, int(3 * s)))
    d.polygon(T(ell(0, -84, 24, 26)), fill=A(CREAM, a))
    d.polygon(T(ell(0, -56, 44, 14)), fill=A(PAPER, a))
    d.polygon(T([(-25, -100), (25, -100), (19, -134), (-19, -134)]), fill=A(DARK, a))
    d.polygon(T(ell(0, -101, 52, 10)), fill=A(DARK, a))
    d.line(T([(-21, -110), (21, -110)]), fill=A(GOLD, a * 0.8), width=max(1, int(4 * s)))
    _ = w


def arch_pts(cx, top, w, h, n=18):
    r = w / 2
    pts = [(cx - r, top + h)]
    for k in range(n + 1):
        th = math.pi + math.pi * k / n
        pts.append((cx + r * math.cos(th), top + r + r * math.sin(th) * 1.25))
    pts.append((cx + r, top + h))
    return pts


def window(d, cx, cy, w=320, h=440, a=1.0, glow=1.0):
    top = cy - h / 2
    d.polygon(arch_pts(cx, top - 34, w + 68, h + 68), fill=A(STONE, a))
    d.polygon(arch_pts(cx, top, w, h), fill=A(DARK, a))
    d.polygon(arch_pts(cx, top + 16, w - 32, h - 32), fill=A(GLOW, a * (0.55 + 0.25 * glow)))
    d.line(arch_pts(cx, top, w, h), fill=A(GOLD, a * 0.7), width=3)
    d.rectangle((cx - w / 2 - 50, cy + h / 2, cx + w / 2 + 50, cy + h / 2 + 26), fill=A(STONE2, a))
    d.line([(cx - w / 2 - 50, cy + h / 2), (cx + w / 2 + 50, cy + h / 2)], fill=A(GOLD, a * 0.6), width=2)


def window_frame(d, cx, cy, w=320, h=440, a=1.0):
    """mullions drawn on top of the figures inside"""
    top = cy - h / 2
    d.line([(cx, top + 30), (cx, cy + h / 2)], fill=A(STONED, a), width=12)
    d.line([(cx - w / 2 + 6, cy - 20), (cx + w / 2 - 6, cy - 20)], fill=A(STONED, a), width=10)


def skyline(d, base, a=1.0, col=STONED):
    c = A(col, a)
    # hill
    d.polygon([(90, base)] + [(90 + k * 45, base - 150 * math.sin(math.pi * clamp((k * 45) / 860)) ** 0.7 - 10)
                              for k in range(21)] + [(990, base)], fill=A(STONE2, a))
    hb = base - 150
    d.rectangle((160, hb - 120, 820, hb), fill=c)                 # castle block
    for k in range(17):
        d.rectangle((166 + k * 38, hb - 150, 166 + k * 38 + 22, hb - 120), fill=c)
    for k in range(14):
        d.rectangle((190 + k * 44, hb - 95, 190 + k * 44 + 14, hb - 70), fill=A(GLOW, a * 0.8))
    # cathedral with spires
    d.rectangle((420, hb - 240, 640, hb - 120), fill=c)
    d.polygon([(420, hb - 240), (530, hb - 290), (640, hb - 240)], fill=c)
    for sx, sh in ((450, 170), (610, 170), (560, 230)):
        d.rectangle((sx - 24, hb - 240 - sh * 0.45, sx + 24, hb - 240), fill=c)
        d.polygon([(sx - 28, hb - 240 - sh * 0.45), (sx, hb - 240 - sh), (sx + 28, hb - 240 - sh * 0.45)], fill=c)
    d.polygon(arch_pts(530, hb - 225, 60, 95), fill=A(GLOW, a * 0.7))
    # tower on the left
    d.rectangle((200, hb - 210, 270, hb - 120), fill=c)
    d.polygon([(192, hb - 210), (235, hb - 270), (278, hb - 210)], fill=c)


def bridge(d, y, a=1.0):
    d.rectangle((90, y + 40, 990, y + 140), fill=A(WATER, a))
    d.rectangle((90, y, 990, y + 30), fill=A(STONE2, a))
    for k in range(7):
        x0 = 110 + k * 125
        d.pieslice((x0, y + 10, x0 + 105, y + 110), 180, 360, fill=A(WATER, a))
        d.rectangle((x0 + 100, y + 30, x0 + 130, y + 70), fill=A(STONE2, a))


def crown(d, cx, cy, s=1.0, a=1.0):
    T = lambda pts: xf(pts, cx, cy, s)
    d.polygon(T([(-110, 50), (-120, -40), (-60, 0), (0, -70), (60, 0), (120, -40), (110, 50)]), fill=A(GOLD, a))
    d.rectangle(T([(-110, 50), (110, 80)])[0] + T([(-110, 50), (110, 80)])[1], fill=A(GOLD, a))
    for x, y in ((-120, -40), (0, -70), (120, -40)):
        (px, py), = T([(x, y)])
        d.ellipse((px - 14 * s, py - 14 * s, px + 14 * s, py + 14 * s), fill=A(CREAM, a))
    for x in (-60, 0, 60):
        (px, py), = T([(x, 64)])
        d.ellipse((px - 10 * s, py - 10 * s, px + 10 * s, py + 10 * s), fill=A(RED, a))


def gate(d, cx, base, a=1.0, port=0.0):
    d.rectangle((cx - 260, base - 430, cx + 260, base), fill=A(STONE, a))
    for k in range(7):
        d.rectangle((cx - 260 + k * 80, base - 480, cx - 260 + k * 80 + 50, base - 430), fill=A(STONE, a))
    pts = arch_pts(cx, base - 330, 260, 330)
    d.polygon(pts, fill=A(DARK, a))
    # portcullis rising
    lift = port * 300
    for k in range(6):
        x = cx - 110 + k * 44
        d.line([(x, base - 330 - lift + 40), (x, base - lift)], fill=A(STONED, a), width=8)
    for k in range(5):
        y = base - 300 + k * 60 - lift
        if y > base - 330:
            d.line([(cx - 125, y), (cx + 125, y)], fill=A(STONED, a), width=7)
    d.line(pts, fill=A(GOLD, a * 0.6), width=3)


def medallion(d, cx, cy, r, a=1.0, ang=0.0, col=CLOAK, ring=GOLD):
    pts = xf(ell(0, 0, r, r, 40), cx, cy, 1.0, ang)
    d.polygon(pts, fill=A((40, 30, 22), a))
    d.line(pts + [pts[0]], fill=A(ring, a), width=6)
    gent(d, cx + math.sin(ang) * 0, cy + 30, r / 135, a, ang=ang, col=col, legs=False)


def ruler(d, x, y0, y1, q, a=1.0):
    yy = y0 + (y1 - y0) * q
    d.line([(x, y0), (x, yy)], fill=A(GOLD, a), width=4)
    n = 10
    for k in range(n + 1):
        ty = y0 + (y1 - y0) * k / n
        if ty > yy + 1: break
        L = 34 if k % 2 == 0 else 18
        d.line([(x - L / 2, ty), (x + L / 2, ty)], fill=A(GOLD, a), width=3)


def wing(d, cx, cy, s, sx, a, flap):
    for k in range(5):
        ang = sx * (0.35 + k * 0.33 + 0.12 * flap)
        L = 150 - k * 18
        pts = [(0, 0), (sx * 22, -L * 0.45), (0, -L), (-sx * 14, -L * 0.45)]
        d.polygon(xf(pts, cx, cy, s, ang), fill=A(CREAM if k % 2 == 0 else PAPER, a))


def heap(d, cx, base, s=1.0, a=1.0, G=0.0):
    T = lambda pts: xf(pts, cx, base, s)
    d.polygon(T([(-170, 0), (-120, -60), (-60, -95), (0, -110), (70, -90), (130, -50), (175, 0)]), fill=A(HEAP, a))
    d.polygon(T([(-110, -20), (-60, -70), (0, -82), (60, -62), (110, -18)]), fill=A(HEAP2, a))
    rnd = random.Random(5)
    for k in range(9):
        x0, y0 = rnd.uniform(-130, 130), rnd.uniform(-70, -15)
        d.line(T([(x0, y0), (x0 + rnd.uniform(-20, 20), y0 + rnd.uniform(-8, 8))]), fill=A((150, 124, 70), a), width=4)
    # flies
    for k in range(5):
        fx = math.sin(G * (3.1 + k * 0.7) + k * 2) * 120
        fy = -150 + math.cos(G * (2.3 + k * 0.5) + k) * 40
        (px, py), = T([(fx, fy)])
        d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=A(DARK, a))
        d.line([(px - 7, py - 5), (px + 7, py - 5)], fill=A(CREAM, a * 0.5), width=2)
    # stink lines
    for k in range(3):
        xs = (-60 + k * 60)
        pts = [(xs + 12 * math.sin(G * 3 + j * 0.9 + k), -120 - j * 18) for j in range(6)]
        d.line(T(pts), fill=A((150, 160, 90), a * 0.6), width=4, joint='curve')


def shield(d, cx, top, w=380, h=460, a=1.0, fall=0.0, G=0.0):
    pts = [(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + h * 0.55)]
    for k in range(1, 12):
        th = k / 12
        pts.append((cx + w / 2 * (1 - th), top + h * 0.55 + h * 0.45 * math.sin(th * math.pi / 2)))
    for k in range(11, 0, -1):
        th = k / 12
        pts.append((cx - w / 2 * (1 - th), top + h * 0.55 + h * 0.45 * math.sin(th * math.pi / 2)))
    pts.append((cx - w / 2, top + h * 0.55))
    d.polygon(pts, fill=A(CLOAK2, a))
    d.line(pts + [pts[0]], fill=A(GOLD, a), width=8)
    # little window at the top of the field
    d.polygon(arch_pts(cx, top + 40, 70, 100), fill=A(GOLD, a))
    d.polygon(arch_pts(cx, top + 52, 46, 80), fill=A(DARK, a))
    # falling arrow
    ay = top + 170 + fall * 120
    d.line([(cx, ay), (cx, ay + 130)], fill=A(CREAM, a), width=22)
    d.polygon([(cx - 50, ay + 110), (cx + 50, ay + 110), (cx, ay + 175)], fill=A(CREAM, a))
    for sx in (-1, 1):
        d.polygon(ell(cx + sx * 115, top + 250, 16, 16, 5), fill=A(GOLD, a))


def ribbon(d, cx, cy, w, a=1.0):
    h = 96
    d.polygon([(cx - w / 2 - 70, cy - h / 2 + 22), (cx - w / 2 + 10, cy - h / 2 + 22), (cx - w / 2 + 10, cy + h / 2 + 22),
               (cx - w / 2 - 70, cy + h / 2 + 22), (cx - w / 2 - 40, cy + 22)], fill=A(CLOAK2, a))
    d.polygon([(cx + w / 2 + 70, cy - h / 2 + 22), (cx + w / 2 - 10, cy - h / 2 + 22), (cx + w / 2 - 10, cy + h / 2 + 22),
               (cx + w / 2 + 70, cy + h / 2 + 22), (cx + w / 2 + 40, cy + 22)], fill=A(CLOAK2, a))
    d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=A(RED, a))
    d.line([(cx - w / 2, cy - h / 2 + 8), (cx + w / 2, cy - h / 2 + 8)], fill=A(GOLD, a), width=3)
    d.line([(cx - w / 2, cy + h / 2 - 8), (cx + w / 2, cy + h / 2 - 8)], fill=A(GOLD, a), width=3)


def swords(d, cx, cy, s=1.0, a=1.0, clash=0.0):
    for sx in (-1, 1):
        ang = sx * (0.75 - 0.15 * clash)
        T = lambda pts: xf(pts, cx, cy, s, ang)
        d.polygon(T([(-9, -170), (9, -170), (9, 80), (-9, 80)]), fill=A(CREAM, a))
        d.polygon(T([(-9, -170), (0, -200), (9, -170)]), fill=A(CREAM, a))
        d.polygon(T([(-50, 80), (50, 80), (50, 98), (-50, 98)]), fill=A(GOLD, a))
        d.polygon(T([(-10, 98), (10, 98), (10, 160), (-10, 160)]), fill=A(CLOAK2, a))
        d.polygon(T(ell(0, 172, 16, 16, 12)), fill=A(GOLD, a))


@functools.lru_cache(None)
def vcard(badge, badge_col, w=820, h=360):
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), radius=24, fill=(34, 25, 18, 240), outline=badge_col + (190,), width=3)
    b = timg(badge, 'cardob', 30, INK, track=4, shadow=False)
    bp = int(30 * 0.25)
    d.rounded_rectangle((52, 46, 52 + b.width - 2 * bp + 36, 46 + 52), radius=26, fill=badge_col + (255,))
    comp(im, b, 52 + 18 - bp, 46 + 6 - bp)
    return im


def flash(L, q, col=CREAM, amax=0.25):
    if 0 < q < 1:
        a = amax * (1 - q)
        L.alpha_composite(Image.new('RGBA', (W, H), col + (int(255 * a),)))


# ---------- scenes ----------
WX, WY = CX, 1235


def s1(L, d, t, G, T):  # 0-4.3 "In 1618" .2-1.4 / "three men" 1.7-2.3 / "thrown out of" 2.4-2.9 / "a castle window" 2.9-3.9
    place(L, timg('1618', 'anton', 560, GOLD, shadow=False), CX, 860, a=0.08 * clamp(t * 3), s=1.08 - 0.08 * eo(t / T))
    rise(L, timg('In 1618,', 'cardoi', 84, GOLD), CX, 370, t, 0.1, 0.4)
    pop(L, timg('THREE MEN WERE', 'anton', 120, CREAM), CX, 520, t, 1.65)
    pop(L, timg('THROWN OUT OF', 'anton', 120, CREAM), CX, 670, t, 2.35)
    wobble(L, 'A WINDOW.', 'anton', 165, RED, CX, 840, t, G, 3.0)
    window(d, WX, WY, a=1.0, glow=0.8 + 0.2 * math.sin(G * 5))
    for k, dx in enumerate((-75, 0, 75)):
        t0 = 2.55 + k * 0.28
        u = max(0.0, t - t0)
        if u <= 0:
            gent(d, WX + dx, WY + 40, 0.62, 1.0, col=CLOAK if k != 1 else CLOAK2, G=G, ph=k)
        else:
            x = WX + dx + u * (260 + 90 * k) * (1 if k != 0 else -1)
            y = WY + 40 - 260 * u + 1500 * u * u
            s = 0.62 + 0.5 * u
            if y < H + 200:
                gent(d, x, y, s, 1.0, ang=u * 4.5 * (1 if k != 0 else -1), col=CLOAK if k != 1 else CLOAK2,
                     flail=1.0, G=G, ph=k)
    if t < 2.55:
        window_frame(d, WX, WY)
    flash(L, p(t, 2.55, 0.3), CREAM, 0.12)


def s2(L, d, t, G, T):  # 4.3-7.1 "and it helped start" .4-1.3 / "a 30-year war" 1.4-2.5
    rise(L, timg('…and it helped start a', 'cardoi', 74, GOLD), CX, 380, t, 0.35, 0.4)
    pop(L, timg('30-YEAR WAR.', 'anton', 175, RED), CX, 555, t, 1.35)
    q = eio(p(t, 1.45, 1.1))
    yr = 1618 + int(round(30 * q))
    place(L, timg(f'{yr}', 'anton', 230, CREAM), CX, 1260, a=clamp(t * 3))
    clash = eback(p(t, 1.35, 0.35))
    swords(d, CX, 930, 1.05, clamp(t * 3), clash=clash)
    rise(L, timg('1618  →  1648', 'cardoi', 54, GOLD), CX, 1420, t, 2.2, 0.4)


def s3(L, d, t, G, T):  # 7.1-9.55 "Prague" .4-.9 / "May 23rd" 1.1-2.2
    q = eo(p(t, 0.0, 0.8))
    d.ellipse((770, 700, 850, 780), fill=A(PAPER, 0.35 * q))
    skyline(d, 1250 + (1 - q) * 120, a=q)
    bridge(d, 1250, a=q)
    pop(L, timg('PRAGUE', 'anton', 190, CREAM), CX, 400, t, 0.35)
    rise(L, timg('May 23, 1618', 'cardoi', 72, GOLD), CX, 545, t, 1.05, 0.4)
    rise(L, timg('BOHEMIA · HABSBURG LANDS', 'cardob', 34, DIM, track=5), CX, 1460, t, 1.5, 0.5)


def scroll(d, cx, cy, w, h, roll, a=1.0):
    """parchment that rolls itself shut toward the right; returns the visible left x"""
    ww = w * (1 - roll)
    x0 = cx - w / 2 + (w - ww)
    if ww > 4:
        d.rectangle((x0, cy - h / 2, cx + w / 2, cy + h / 2), fill=A(PAPER, a))
        for k in range(4):
            yy = cy - h / 2 + 100 + k * 32
            xs = max(x0 + 30, cx - w / 2 + 40)
            if xs < cx + w / 2 - 40:
                d.line([(xs, yy), (cx + w / 2 - 40, yy)], fill=A(DIM, a * 0.6), width=4)
    r = 24 + 22 * roll
    d.rounded_rectangle((x0 - r, cy - h / 2 - 16, x0 + r, cy + h / 2 + 16), radius=int(r), fill=A((196, 176, 136), a))
    d.line([(x0, cy - h / 2 - 16), (x0, cy + h / 2 + 16)], fill=A(DIM, a), width=3)
    return x0


def s4(L, d, t, G, T):  # 9.55-17.25 "Protestant nobles" .25-1.35 / "furious" 1.55-2.15 / "Catholic Habsburg rulers"
    # 2.45-3.95 / "rolling back religious freedoms" 4.05-5.65 / "stormed into Prague Castle" 5.85-7.45
    out = eio(p(t, 5.55, 0.35))
    a1 = 1 - out
    if a1 > 0:
        L1 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d1 = ImageDraw.Draw(L1)
        pop(L1, timg('PROTESTANT NOBLES', 'anton', 100, CREAM), CX, 330, t, 0.2)
        for k, x in enumerate((CX - 220, CX, CX + 220)):
            q = eo(p(t, 0.35 + k * 0.15, 0.4))
            if q > 0:
                shake = 6 * math.sin(G * 40 + k) * p(t, 1.55, 0.2) * (1 - p(t, 2.6, 0.4))
                gent(d1, x + shake, 590 + (1 - q) * 60, 0.95, q, col=CLOAK if k != 1 else CLOAK2, G=G)
        wobble(L1, 'FURIOUS', 'anton', 120, RED, CX, 795, t, G, 1.5)
        q = eo(p(t, 2.4, 0.5))
        if q > 0:
            crown(d1, CX, 950, 0.8, q)
        rise(L1, timg('their Catholic Habsburg rulers', 'cardoi', 60, GOLD), CX, 1055, t, 2.5, 0.4)
        q = eo(p(t, 3.0, 0.4))
        if q > 0:
            roll = eio(p(t, 4.1, 1.4))
            x0 = scroll(d1, CX, 1270, 700, 230, roll, q)
            lab = timg('RELIGIOUS FREEDOM', 'anton', 72, INK, shadow=False)
            if roll < 0.97:
                # clip the label to the part of the sheet still open
                lx = CX - lab.width // 2
                cut = int(max(0, x0 + 30 - lx))
                if cut < lab.width:
                    part = lab.crop((cut, 0, lab.width, lab.height))
                    comp(L1, part, lx + cut, 1200 - lab.height // 2)
        rise(L1, timg('…being rolled back.', 'cardoi', 56, CREAM), CX, 1460, t, 4.3, 0.4)
        if a1 < 0.999:
            L1.putalpha(L1.getchannel('A').point(lambda v: int(v * a1)))
        L.alpha_composite(L1)
    if t > 5.55:
        q = eo(p(t, 5.6, 0.4))
        pop(L, timg('THEY STORMED', 'anton', 140, CREAM), CX, 380, t, 5.8)
        pop(L, timg('PRAGUE CASTLE.', 'anton', 140, RED), CX, 540, t, 6.6)
        gate(d, CX, 1330, q, port=eio(p(t, 5.9, 0.8)))
        for k in range(5):
            u = eio(p(t, 6.0 + k * 0.12, 1.3))
            x = -100 + u * (CX - 60 + k * 30 + 100)
            sc = 0.75 - 0.25 * u
            al = q * (1 - p(t, 7.0 + k * 0.05, 0.35)) if u > 0.85 else q
            gent(d, x - k * 110 * (1 - u), 1250 + 8 * abs(math.sin(G * 9 + k)), sc, al,
                 col=CLOAK if k % 2 else CLOAK2, G=G)


NAMES = [('SLAVATA', CLOAK2), ('MARTINIC', CLOAK2), ('FABRICIUS', CLOAK)]
MX = [CX - 270, CX, CX + 270]


def s5(L, d, t, G, T):  # 17.25-22.9 "They seized" .25-.85 / "two royal governors" .85-1.95 / "their secretary" 2.15-3.05
    # / "and threw all three" 3.45-4.55 / "out of the window" 4.55-5.35
    pop(L, timg('THEY SEIZED', 'anton', 130, CREAM), CX, 340, t, 0.2)
    q = eo(p(t, 0.85, 0.5))
    if q > 0:
        d.line([(MX[0] - 90, 560), (MX[0] - 90, 540), (MX[1] + 90, 540), (MX[1] + 90, 560)], fill=A(GOLD, q), width=4)
        place(L, timg('2 ROYAL GOVERNORS', 'cardob', 30, GOLD, track=2), (MX[0] + MX[1]) / 2, 505, a=q)
    q = eo(p(t, 2.15, 0.5))
    if q > 0:
        place(L, timg('SECRETARY', 'cardob', 30, GOLD, track=2), MX[2], 505, a=q)
        d.line([(MX[2] - 80, 540), (MX[2] + 80, 540)], fill=A(GOLD, q), width=4)
    starts = [0.9, 1.3, 2.2]
    for k, ((nm, col), x) in enumerate(zip(NAMES, MX)):
        q = p(t, starts[k], 0.45)
        if q <= 0: continue
        drop = eio(p(t, 3.6 + k * 0.2, 0.6))
        ang = drop * 1.6 * (1 if k != 1 else -1)
        y = 720 + drop * 260
        a = clamp(q * 2.5) * (1 - clamp(drop / 0.55))
        r = 115 * (0.6 + 0.4 * eback(q))
        medallion(d, x, y, r, a, ang=ang, col=col)
        place(L, timg(nm, 'anton', 58, CREAM), x, 880 + drop * 260, a=a)
    pop(L, timg('THREW ALL THREE', 'anton', 120, RED), CX, 1130, t, 3.5)
    rise(L, timg('out of the window.', 'cardoi', 70, CREAM), CX, 1290, t, 4.5, 0.4)
    rise(L, timg('Vilém Slavata · Jaroslav Martinic · Filip Fabricius', 'cardoi', 38, DIM), CX, 1440, t, 1.0, 0.6)


def s6(L, d, t, G, T):  # 22.9-29.65 "The drop" .4-.8 / "more than 50 ft" 1.1-2.4 / "into the castle moat" 2.7-3.9
    # / "and all three" 4.5-5.4 / "survived" 5.8-6.6
    top, base = 420, 1290
    wx0, wx1 = 150, 520
    d.rectangle((wx0, top, wx1, base), fill=A(STONE2, 1))
    rnd = random.Random(3)
    for r in range(int((base - top) / 46)):
        y = top + r * 46
        off = 0 if r % 2 == 0 else 45
        for k in range(-1, 5):
            x = wx0 + off + k * 90
            xa, xb = max(wx0, x), min(wx1, x + 84)
            if xb - xa > 6:
                d.rectangle((xa, y + 3, xb, y + 43), fill=A(STONE if rnd.random() > 0.3 else STONED, 0.55))
    # window opening in the wall's face, at the top right
    d.rectangle((wx1 - 40, top + 30, wx1, top + 150), fill=A(GLOW, 1))
    d.line([(wx1, top + 150), (wx1 + 40, top + 150)], fill=A(STONE, 1), width=10)
    # moat
    d.rectangle((wx0, base, 960, base + 110), fill=A(WATER, 1))
    heap(d, 640, base + 30, 0.9, 1.0, G)
    place(L, timg('CASTLE MOAT', 'cardob', 32, CREAM, track=4), 840, base + 70, a=eo(p(t, 2.7, 0.4)))
    pop(L, timg('THE DROP:', 'anton', 110, CREAM), CX, 315, t, 0.3)
    # falling men
    fallq = []
    for k in range(3):
        u = p(t, 0.9 + k * 0.3, 1.25)
        fallq.append(u)
        y = top + 120 + (base - top - 120) * u * u
        x = 580 + k * 70 + 20 * math.sin(u * 3)
        if u < 1:
            gent(d, x, y, 0.42, 1.0 if u > 0 else 0.0, ang=u * 3.2 * (1 if k % 2 else -1), col=CLOAK2 if k < 2 else CLOAK,
                 flail=1.0, G=G, ph=k)
        else:
            up = eback(p(t, 5.75 + k * 0.12, 0.5))
            ang = (math.pi / 2) * (1 - up) * (1 if k % 2 else -1)
            gent(d, x, base - 40 - 20 * up, 0.42, 1.0, ang=ang, col=CLOAK2 if k < 2 else CLOAK, G=G, ph=k)
    q0 = fallq[0]
    ruler(d, 820, top + 150, base, q0 * q0)
    if q0 > 0:
        ft = int(round(50 * q0 * q0))
        txt = f'{ft} FT' if q0 < 1 else '50+ FT'
        sc = 1 + 0.15 * max(0, 1 - p(t, 2.15, 0.25)) * (q0 >= 1)
        place(L, timg(txt, 'anton', 130, CREAM if q0 < 1 else GOLD), (wx0 + wx1) / 2, 860, s=sc)
        rise(L, timg('≈ 17–21 m', 'cardoi', 46, GOLD), (wx0 + wx1) / 2, 960, t, 2.3, 0.4)
    flash(L, p(t, 2.15, 0.25), CREAM, 0.18)
    pop(L, timg('ALL THREE SURVIVED.', 'anton', 92, GOLD), CX, 1455, t, 5.75)


def s7(L, d, t, G, T):  # 29.65-37.6 "Catholics said angels caught them" .25-1.95 / "Protestants said ... rubbish"
    # 2.65-5.15 / "reportedly" 5.65-6.35 / "horse manure" 6.95-7.75
    pop(L, timg('HOW?', 'anton', 130, CREAM), CX, 330, t, 0.0)
    q1 = eo(p(t, 0.25, 0.5))
    if q1 > 0:
        place(L, vcard('CATHOLIC VERSION', GOLD), CX - (1 - q1) * 600, 640, a=q1)
        if q1 > 0.9:
            flap = math.sin(G * 6)
            gent(d, CX - 210, 690 + 8 * math.sin(G * 3), 0.55, 1.0, col=CLOAK2, G=G)
            wing(d, CX - 240, 650, 0.9, -1, eo(p(t, 0.7, 0.5)), flap)
            wing(d, CX - 180, 650, 0.9, 1, eo(p(t, 0.7, 0.5)), flap)
            place(L, block('ANGELS CAUGHT THEM.', 'anton', 78, CREAM, 380), CX + 170, 690, a=eo(p(t, 0.9, 0.4)))
    q2 = eo(p(t, 2.65, 0.5))
    if q2 > 0:
        place(L, vcard('PROTESTANT VERSION', RED), CX + (1 - q2) * 600, 1060, a=q2)
        if q2 > 0.9:
            heap(d, CX - 200, 1190, 0.85, eo(p(t, 2.9, 0.4)), G)
            place(L, block('A HEAP OF RUBBISH.', 'anton', 78, CREAM, 380), CX + 170, 1110, a=eo(p(t, 3.4, 0.4)))
    rise(L, timg('…reportedly,', 'cardoi', 60, GOLD), CX, 1335, t, 5.6, 0.4)
    wobble(L, 'HORSE MANURE.', 'anton', 120, RED, CX, 1450, t, G, 6.9)


def s8(L, d, t, G, T):  # 37.6-44.55 "The secretary" .3-1.0 / "was later made a noble" 1.0-2.2 / "with the title" 2.4-3.2
    # / "von Hohenfall" 3.4-4.5 / "roughly" 4.9-5.4 / "of the high fall" 5.5-6.6
    rise(L, timg('The secretary was later', 'cardoi', 62, GOLD), CX, 320, t, 0.25, 0.4)
    pop(L, timg('MADE A NOBLE', 'anton', 130, CREAM), CX, 450, t, 1.4)
    q = eback(p(t, 1.6, 0.6))
    if q > 0:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        shield(sd, CX, 580, a=1.0, fall=eio(p(t, 5.5, 0.9)), G=G)
        crown(sd, CX, 560, 0.45, 1.0)
        sh = sh.crop((CX - 260, 500, CX + 260, 1080))
        place(L, sh, CX, 790, a=clamp(q * 2), s=0.6 + 0.4 * q)
    q = eo(p(t, 3.3, 0.45))
    if q > 0:
        ribbon(d, CX, 1110, 620 * (0.3 + 0.7 * q), q)
        if q > 0.6:
            place(L, timg('VON HOHENFALL', 'anton', 82, CREAM), CX, 1108, a=clamp((q - 0.6) * 2.5))
    rise(L, timg('roughly:', 'cardoi', 54, DIM), CX, 1290, t, 4.85, 0.4)
    rise(L, timg('“of the High Fall”', 'cardoi', 80, GOLD), CX, 1390, t, 5.45, 0.4)


CITIES = [('PRAGUE', 560, 730), ('VIENNA', 700, 830), ('MUNICH', 450, 870), ('BERLIN', 540, 570),
          ('AMSTERDAM', 320, 570), ('PARIS', 240, 790), ('MADRID', 190, 960), ('STOCKHOLM', 680, 420),
          ('COPENHAGEN', 470, 450)]


def s9(L, d, t, G, T):  # 44.55-53.45 "But the revolt" .35-1.25 / "that began at that window" 1.35-2.65 / "spread
    # across Europe" 2.75-3.95 / "into the 30 Years' War" 4.15-5.75 / "which killed" 6.05-6.75 / "as many as 8 million
    # people" 7.05-8.65
    rise(L, timg('But the revolt…', 'cardoi', 66, GOLD), CX, 320, t, 0.3, 0.4)
    px, py = CITIES[0][1], CITIES[0][2]
    mapa = eo(p(t, 0.2, 0.6)) * (1 - 0.45 * eo(p(t, 4.1, 0.6)))
    # faint graticule
    for k in range(6):
        d.line([(140, 430 + k * 125), (900, 430 + k * 125)], fill=A(GOLD, 0.08 * mapa), width=1)
        d.line([(160 + k * 150, 400), (160 + k * 150, 1060)], fill=A(GOLD, 0.08 * mapa), width=1)
    for k, (nm, x, y) in enumerate(CITIES[1:]):
        s0 = 2.75 + k * 0.15
        q = eio(p(t, s0, 0.55))
        if q > 0:
            ex, ey = px + (x - px) * q, py + (y - py) * q
            n = 14
            for j in range(n):
                f0, f1 = j / n, (j + 0.55) / n
                if f0 > q: break
                f1 = min(f1, q)
                d.line([(px + (x - px) * f0, py + (y - py) * f0), (px + (x - px) * f1, py + (y - py) * f1)],
                       fill=A(RED, mapa), width=5)
        lit = q >= 1
        r = 13
        col = RED if lit else DIM
        d.ellipse((x - r, y - r, x + r, y + r), fill=A(col, mapa))
        if lit:
            rr = 13 + 34 * ((t - s0 - 0.55) * 1.4 % 1)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=A(RED, mapa * (1 - (rr - 13) / 34)), width=3)
        place(L, timg(nm, 'cardob', 28, CREAM, track=3), x, y + 36, a=mapa * (0.6 + 0.4 * lit))
    # Prague: a little glowing window
    gq = eo(p(t, 1.3, 0.5))
    if gq > 0:
        pulse = 0.5 + 0.5 * math.sin(G * 6)
        d.ellipse((px - 40 - 8 * pulse, py - 50 - 8 * pulse, px + 40 + 8 * pulse, py + 30 + 8 * pulse), fill=A(RED, 0.25 * gq * mapa))
        d.polygon(arch_pts(px, py - 44, 46, 70), fill=A(GOLD, gq * mapa))
        d.polygon(arch_pts(px, py - 36, 30, 56), fill=A(DARK, gq * mapa))
        place(L, timg('PRAGUE', 'cardob', 30, GOLD, track=3), px + 112, py - 20, a=gq * mapa)
    qs = eo(p(t, 2.75, 0.4)) * (1 - p(t, 3.95, 0.2))
    if qs > 0:
        place(L, timg('spread across Europe', 'cardoi', 58, CREAM), CX, 1100 + (1 - qs) * 20, a=qs)
    pop(L, timg("THE THIRTY YEARS' WAR", 'anton', 92, RED), CX, 1100, t, 4.1)
    rise(L, timg('1618 – 1648', 'cardoi', 54, GOLD), CX, 1195, t, 4.6, 0.4)
    rise(L, timg('killed as many as', 'cardoi', 56, CREAM), CX, 1290, t, 6.0, 0.4)
    q = eio(p(t, 6.95, 1.25))
    if t > 6.9:
        n = int(round(8_000_000 * q / 1000)) * 1000
        place(L, timg(f'{n:,}', 'anton', 150, RED if q >= 1 else CREAM), CX, 1420, a=clamp((t - 6.9) * 4))


def s10(L, d, t, G, T):  # 53.45-end "Follow" .25-.65 / "for a forgotten story" .65-1.95 / "every day" 2.25-2.95
    pop(L, timg('FOLLOW', 'anton', 180, CREAM), CX, 400, t, 0.2)
    rise(L, timg('for a forgotten story,', 'cardoi', 66, GOLD), CX, 560, t, 0.6, 0.4)
    pop(L, timg('EVERY DAY.', 'anton', 140, RED), CX, 710, t, 2.2)
    q = eo(p(t, 0.1, 0.6))
    window(d, CX, 1160, a=q, glow=0.8 + 0.2 * math.sin(G * 5))
    for k, dx in enumerate((-75, 0, 75)):
        pk = eback(p(t, 0.5 + k * 0.25, 0.5))
        gent(d, CX + dx, 1200 + (1 - pk) * 80, 0.62, q * clamp(pk * 2), col=CLOAK if k != 1 else CLOAK2, G=G)
    window_frame(d, CX, 1160, a=q)


CUTS = [0.0, 4.3, 7.1, 9.55, 17.25, 22.9, 29.65, 37.6, 44.55, 53.45, 57.3]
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
