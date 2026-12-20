"""Pistol shrimp: fires a bubble louder than a gunshot (23:00 slot, 2026-12-20, animal-facts channel).
Devices: a shape-drawn snapping shrimp with a hinged giant claw that snaps; a comic BANG burst; a thumb silhouette
for scale; a claw close-up with a water jet and a speedometer dial swinging to 60 mph; a SLOW-MOTION panel with a
frame counter where a bubble grows and collapses into shock rings; a decibel counter that rolls up to 200 next to a
segmented level meter; a thermometer racing up to a rotating sun + a white flash; shock rings flipping a fish and a
crab (dizzy stars); a WWII submarine above a sonar screen with a sweep line drowning in crackle; the giant claw
popping off and the small claw growing into a new gun claw; question; CTA with sound rings.
Usage: python3 ep_2026_12_20_pistol_shrimp.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-20-2300')
os.makedirs(R.HERE, exist_ok=True)

SHR = (226, 132, 84)
SHR_D = (172, 88, 52)
SHR_L = (246, 178, 128)
CLAW = (206, 104, 62)
WATER = (150, 200, 220)
SONAR = (14, 32, 26)
SONG = (110, 200, 130)
STEEL = (110, 116, 120)
FISH = (196, 190, 150)
CRAB = (206, 96, 56)
CRAB_D = (150, 62, 36)
SKIN = (222, 176, 140)
SKIN_D = (180, 130, 100)
SUN = (250, 196, 70)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)
def lerp(a, b, q): return a + (b - a) * q
def lerpc(c1, c2, q): return tuple(int(lerp(c1[i], c2[i], clamp(q))) for i in range(3))
def E(d, cx, cy, rx, ry, col): d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)
def shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c)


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
def burst_img(text, r=210, spikes=14, size=110):
    im = Image.new('RGBA', (2 * r + 20, 2 * r + 20), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    c = r + 10
    pts = []
    for k in range(spikes * 2):
        an = math.pi * k / spikes
        rr = r if k % 2 == 0 else r * 0.62
        rr *= 1 + 0.08 * ((k * 7) % 3 - 1)
        pts.append((c + rr * math.cos(an), c + rr * math.sin(an)))
    dd.polygon(pts, fill=RED + (255,))
    pts2 = [(c + (x - c) * 0.82, c + (y - c) * 0.82) for x, y in pts]
    dd.polygon(pts2, fill=GOLD + (255,))
    b = timg(text, 'anton', size, INK, track=2, shadow=False)
    im.alpha_composite(b, (c - b.width // 2, c - b.height // 2))
    return im


def burst(L, x, y, t, s0, text='BANG!', r=210, size=110, life=None):
    if t < s0: return
    q = p(t, s0, 0.25)
    a = 1.0 if life is None else clamp((s0 + life - t) / 0.25)
    if a <= 0: return
    im = burst_img(text, r, 14, size)
    im = im.rotate(-8 + 4 * math.sin(t * 20) * (1 - q), resample=Image.BICUBIC)
    place(L, im, x, y, a=clamp(q * 3) * a, s=0.4 + 0.6 * eback(q))


def rings(d, x, y, t, s0, n=3, gap=0.25, speed=520, life=1.0, col=CREAM, w=6, rmax=None):
    for k in range(n):
        tt = t - s0 - k * gap
        if tt < 0 or tt > life: continue
        r = 20 + speed * tt
        if rmax and r > rmax: continue
        a = 1 - tt / life
        d.ellipse((x - r, y - r, x + r, y + r), outline=A(col, a * 0.9), width=w)


# ---------- shrimp (head toward +x unless flip) ----------
def claw(d, P, s, a, base, size, open_, col=CLAW):
    """claw whose arm starts at local point base; size 1 = giant snapper, ~0.35 = small pincer"""
    bx, by = base
    k = size
    arm_end = (bx + 40 * k, by + 18 * k)
    d.line([P(bx, by), P(*arm_end)], fill=A(SHR_D, a), width=max(2, int(16 * k * s)))
    cx, cy = arm_end[0] + 62 * k, arm_end[1] + 6 * k
    # palm
    pts = [P(cx + 72 * k * math.cos(th), cy + 34 * k * math.sin(th)) for th in [i * math.pi / 18 for i in range(36)]]
    d.polygon(pts, fill=A(col, a))
    d.line(pts + [pts[0]], fill=A(SHR_D, a), width=max(1, int(3 * s)))
    # fixed finger
    d.polygon([P(cx + 58 * k, cy + 4 * k), P(cx + 118 * k, cy + 14 * k), P(cx + 60 * k, cy + 28 * k)], fill=A(col, a))
    # dactyl (hinged near the top front)
    hx, hy = cx + 40 * k, cy - 20 * k
    an = -math.radians(lerp(2, 52, open_))
    L_ = 86 * k
    tip = (hx + L_ * math.cos(an), hy + L_ * math.sin(an))
    nrm = (-math.sin(an), math.cos(an))
    d.polygon([P(hx - 6 * k * nrm[0], hy - 12 * k), P(*tip), P(hx + 14 * k * nrm[0] + 4 * k, hy + 12 * k)], fill=A(shade(col, 0.9), a))
    d.line([P(hx, hy - 8 * k), P(*tip)], fill=A(SHR_D, a), width=max(2, int(5 * k * s)))
    E(d, *P(hx, hy), 7 * k * s, 7 * k * s, A(SHR_D, a))
    return P(cx + 118 * k, cy + 14 * k)  # muzzle (screen)


def shrimp(d, x, y, s, a, G, open_=0.0, flip=False, big=1.0, small=0.35, big_off=None, glow=0.0):
    """body centre (x,y). big/small = sizes of the two claws. big_off=(dx,dy,rot) to detach the big claw.
    returns muzzle point of the big claw (screen)"""
    if a <= 0: return (x, y)
    fx = -1 if flip else 1
    def P(lx, ly): return (x + fx * lx * s, y + ly * s)
    # legs
    for k in range(5):
        lx = 20 - k * 30
        sw = 6 * math.sin(G * 9 + k)
        d.line([P(lx, 22), P(lx - 8 + sw, 58), P(lx - 2 + sw, 76)], fill=A(SHR_D, a), width=max(2, int(5 * s)))
    # tail fan
    d.polygon([P(-190, 30), P(-262, 4), P(-268, 74)], fill=A(SHR_L, a))
    d.polygon([P(-190, 34), P(-250, 70), P(-210, 96)], fill=A(SHR_L, a))
    # abdomen segments
    segs = [(-150, 22, 36, 30), (-112, 12, 40, 36), (-70, 4, 44, 40), (-28, 0, 46, 42)]
    for (ux, uy, rx, ry) in segs:
        E(d, *P(ux, uy), rx * s, ry * s, A(SHR, a))
        d.arc((min(P(ux - rx, uy - ry)[0], P(ux + rx, uy + ry)[0]), y + (uy - ry) * s,
               max(P(ux - rx, uy - ry)[0], P(ux + rx, uy + ry)[0]), y + (uy + ry) * s), 200, 340, fill=A(SHR_D, a), width=max(1, int(3 * s)))
    # carapace
    pts = [P(40 + 74 * math.cos(th), -2 + 44 * math.sin(th)) for th in [i * math.pi / 20 for i in range(40)]]
    d.polygon(pts, fill=A(SHR, a))
    d.polygon([P(100, -26), P(150, -10), P(104, 6)], fill=A(SHR, a))  # rostrum / eye hood
    E(d, *P(108, -12), 7 * s, 7 * s, A(INK, a))
    # antennae
    for k, (ex, ey) in enumerate(((330, -150), (300, -60))):
        w = 12 * math.sin(G * 2 + k)
        d.line([P(118, -16), P(200, -40 - k * 10 + w * 0.5), P(ex, ey + w)], fill=A(SHR_D, a), width=max(1, int(3 * s)), joint='curve')
    # small claw (lower)
    if small > 0.02:
        claw(d, P, s, a, (92, 30), small, 0.25 + 0.15 * math.sin(G * 3), col=SHR)
    # big claw (upper, drawn last)
    muzzle = (x, y)
    if big > 0.02:
        if big_off is None:
            if glow > 0:
                for gg in range(3):
                    pass
            muzzle = claw(d, P, s, a, (96, 6), big * 1.45, open_)
        else:
            dx, dy = big_off[0], big_off[1]
            def P2(lx, ly): return (x + fx * lx * s + dx, y + ly * s + dy)
            claw(d, P2, s, a, (96, 6), big * 1.45, open_)
    return muzzle


# ---------- props ----------
def thumb(d, x, y, s, a):
    if a <= 0: return
    d.rounded_rectangle((x - 70 * s, y - 230 * s, x + 70 * s, y + 160 * s), radius=int(70 * s), fill=A(SKIN, a))
    d.rounded_rectangle((x - 44 * s, y - 210 * s, x + 44 * s, y - 110 * s), radius=int(30 * s), fill=A(shade(SKIN, 1.12), a))
    d.arc((x - 40 * s, y - 70 * s, x + 40 * s, y - 30 * s), 20, 160, fill=A(SKIN_D, a), width=max(2, int(4 * s)))
    d.arc((x - 40 * s, y - 40 * s, x + 40 * s, y), 20, 160, fill=A(SKIN_D, a), width=max(2, int(4 * s)))


def gauge(L, d, x, y, r, val, a, vmax=80):
    if a <= 0: return
    d.pieslice((x - r, y - r, x + r, y + r), 180, 360, fill=A((30, 24, 18), a))
    d.arc((x - r, y - r, x + r, y + r), 180, 360, fill=A(GOLD, a), width=8)
    d.arc((x - r + 26, y - r + 26, x + r - 26, y + r - 26), 315, 360, fill=A(RED, a), width=16)
    for k in range(9):
        an = math.pi + math.pi * k / 8
        r0 = r - (40 if k % 2 == 0 else 28)
        d.line([(x + r0 * math.cos(an), y + r0 * math.sin(an)), (x + (r - 12) * math.cos(an), y + (r - 12) * math.sin(an))], fill=A(CREAM, a), width=5)
        if k % 2 == 0:
            place(L, timg(str(k * 10), 'cardob', 30, CREAM, shadow=False), x + (r - 72) * math.cos(an), y + (r - 72) * math.sin(an), a=a)
    an = math.pi + math.pi * clamp(val / vmax)
    d.line([(x, y), (x + (r - 50) * math.cos(an), y + (r - 50) * math.sin(an))], fill=A(RED, a), width=10)
    E(d, x, y, 20, 20, A(GOLD, a))
    d.line([(x - r, y), (x + r, y)], fill=A(GOLD, a), width=6)


def thermo(d, x, y0, y1, q, a):
    if a <= 0: return
    d.rounded_rectangle((x - 34, y0, x + 34, y1), radius=34, fill=A(CREAM, a))
    E(d, x, y1 + 30, 62, 62, A(CREAM, a))
    E(d, x, y1 + 30, 48, 48, A(RED, a))
    top = lerp(y1, y0 + 24, q)
    d.rounded_rectangle((x - 18, top, x + 18, y1 + 20), radius=18, fill=A(RED, a))
    for k in range(9):
        yy = lerp(y1 - 10, y0 + 30, k / 8)
        d.line([(x + 40, yy), (x + 62, yy)], fill=A(DIM, a), width=4)


def sun(d, x, y, r, a, G):
    if a <= 0: return
    for k in range(16):
        an = G * 0.8 + k * math.pi / 8
        r0, r1 = r + 16, r + (60 if k % 2 == 0 else 38)
        d.line([(x + r0 * math.cos(an), y + r0 * math.sin(an)), (x + r1 * math.cos(an), y + r1 * math.sin(an))], fill=A(SUN, a), width=10)
    E(d, x, y, r + 10, r + 10, A(shade(SUN, 1.08), a * 0.5))
    E(d, x, y, r, r, A(SUN, a))
    E(d, x - r * 0.3, y - r * 0.3, r * 0.35, r * 0.3, A((255, 236, 170), a))


def fish(d, x, y, s, a, flipped=0.0):
    if a <= 0: return
    sy = 1 - 2 * flipped  # upside-down when flipped=1
    E(d, x, y, 70 * s, 34 * s * abs(sy) + 2, A(FISH, a))
    d.polygon([(x - 60 * s, y), (x - 110 * s, y - 34 * s * sy), (x - 110 * s, y + 34 * s * sy)], fill=A(FISH, a))
    d.polygon([(x - 10 * s, y - 30 * s * sy), (x + 20 * s, y - 52 * s * sy), (x + 30 * s, y - 28 * s * sy)], fill=A(shade(FISH, 0.85), a))
    E(d, x + 40 * s, y - 8 * s * sy, 7 * s, 7 * s, A(INK, a))


def crab(d, x, y, s, a, G, flipped=0.0):
    if a <= 0: return
    sy = 1 - 2 * flipped
    for k in range(3):
        for side in (-1, 1):
            bx = x + side * (30 + k * 16) * s
            d.line([(bx, y + 8 * s * sy), (bx + side * 34 * s, y + 34 * s * sy), (bx + side * 42 * s, y + 58 * s * sy)], fill=A(CRAB_D, a), width=max(2, int(6 * s)))
    for side in (-1, 1):
        cxp, cyp = x + side * 66 * s, y - 34 * s * sy
        d.line([(x + side * 40 * s, y - 8 * s * sy), (cxp, cyp)], fill=A(CRAB_D, a), width=max(2, int(8 * s)))
        E(d, cxp, cyp, 20 * s, 15 * s, A(CRAB, a))
    E(d, x, y, 58 * s, 36 * s, A(CRAB, a))
    for side in (-1, 1):
        sx = x + side * 18 * s
        d.line([(sx, y - 30 * s * sy), (sx, y - 56 * s * sy)], fill=A(CRAB_D, a), width=max(2, int(4 * s)))
        E(d, sx, y - 60 * s * sy, 9 * s, 9 * s, A(CREAM, a)); E(d, sx, y - 60 * s * sy, 4 * s, 4 * s, A(INK, a))


def dizzy(L, x, y, t, a, G):
    if a <= 0: return
    for k in range(3):
        an = G * 4 + k * 2.09
        place(L, timg('*', 'anton', 54, GOLD, shadow=False), x + 60 * math.cos(an), y + 18 * math.sin(an), a=a)


def sub(d, x, y, s, a):
    if a <= 0: return
    E(d, x, y, 190 * s, 44 * s, A(STEEL, a))
    d.rounded_rectangle((x - 30 * s, y - 92 * s, x + 50 * s, y - 30 * s), radius=int(14 * s), fill=A(STEEL, a))
    d.line([(x + 20 * s, y - 92 * s), (x + 20 * s, y - 130 * s), (x + 44 * s, y - 130 * s)], fill=A(STEEL, a), width=max(2, int(7 * s)))
    d.polygon([(x - 186 * s, y), (x - 236 * s, y - 40 * s), (x - 236 * s, y + 40 * s)], fill=A(shade(STEEL, 0.8), a))
    for k in range(4):
        E(d, x - 90 * s + k * 60 * s, y, 9 * s, 9 * s, A(shade(STEEL, 0.6), a))


def bubble(d, x, y, r, a, wob=0.0):
    if a <= 0 or r < 1: return
    rx, ry = r * (1 + wob), r * (1 - wob)
    E(d, x, y, rx, ry, A(WATER, 0.25 * a))
    d.ellipse((x - rx, y - ry, x + rx, y + ry), outline=A(CREAM, a), width=max(2, int(r * 0.08)))
    E(d, x - r * 0.35, y - r * 0.35, r * 0.18, r * 0.12, A(CREAM, 0.9 * a))


def jet(d, x0, y0, x1, y1, a, G):
    if a <= 0: return
    for k in range(5):
        oy = (k - 2) * 7
        d.line([(x0, y0 + oy * 0.4), (x1, y1 + oy)], fill=A(WATER, a * (0.9 - abs(k - 2) * 0.2)), width=6)
    for k in range(6):
        u = ((G * 3 + k / 6) % 1)
        E(d, lerp(x0, x1, u), lerp(y0, y1, u) + 10 * math.sin(k * 3), 6, 6, A(CREAM, a))


def snap_open(t, t_snap, t_open=0.6):
    """claw opening before t_snap then shut instantly"""
    if t < t_snap: return eio(p(t, t_snap - t_open, t_open * 0.8))
    return 0.0


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.55 "This animal can" 0.2-0.9 / "fire a bubble" 0.9-1.7 / "louder than a gunshot" 1.7-2.8
    show(L, timg('This animal can', 'cardoi', 70, GOLD), CX, 300, t, 0.15, dur=0.4)
    show(L, timg('FIRE A BUBBLE', 'anton', 130, CREAM), CX, 430, t, 0.88, kind='pop')
    show(L, timg('LOUDER THAN A GUNSHOT', 'anton', 92, RED), CX, 565, t, 1.68, kind='pop')
    tsnap = 1.35
    op = snap_open(t, tsnap, 0.9) if t < tsnap else 0.0
    m = shrimp(d, CX - 150, 1130, 1.1, 1.0, G, open_=op)
    if t > tsnap:
        tt = t - tsnap
        bx = lerp(m[0] + 10, m[0] + 230, eo(clamp(tt / 0.35)))
        jet(d, m[0], m[1], bx, m[1], clamp(1 - (tt - 0.5) / 0.3), G)
        if tt < 0.5:
            bubble(d, bx, m[1], lerp(10, 46, clamp(tt / 0.35)), 1.0)
        rings(d, bx, m[1], t, tsnap + 0.5, n=3, gap=0.18, speed=700, life=1.0, col=CREAM)
        burst(L, 720, m[1] - 230, t, tsnap + 0.5, 'BANG!', r=170, size=96)


def s2(L, d, t, G, T):  # 3.55-8.43 "Meet the" 0.05 / "pistol shrimp" 0.35-1.15 / "smaller than your thumb" 1.55-2.65 / "with one giant claw" 2.85-4.15
    show(L, timg('Meet the', 'cardoi', 66, GOLD), CX, 300, t, 0.0)
    show(L, timg('PISTOL SHRIMP', 'anton', 150, CREAM), CX, 440, t, 0.32, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    sx = lerp(CX - 120, CX - 230, eio(p(t, 1.5, 0.5)))
    tq = eo(p(t, 1.55, 0.5))
    glow = eo(p(t, 2.85, 0.4))
    if glow > 0:
        r = 150 + 10 * math.sin(G * 6)
        E(d, sx + 244 * 0.9, 1010 + 41 * 0.9, r * 1.1, r * 0.8, A(GOLD, 0.2 * glow))
    shrimp(d, sx, 1010, 0.9, q, G, open_=0.2 + 0.2 * math.sin(G * 2) * glow)
    if tq > 0:
        thumb(d, CX + 330, 1060 + (1 - tq) * 80, 1.0, tq)
        show(L, chip('YOUR THUMB', GOLD, 32), CX + 330, 1300, t, 1.7, kind='pop')
    show(L, timg('smaller than your thumb', 'cardoi', 58, CREAM), CX, 560, t, 1.55, 2.75)
    show(L, timg('ONE GIANT CLAW', 'anton', 100, GOLD), CX, 570, t, 2.85, kind='pop')
    if glow > 0:
        ax, ay = sx + 244 * 0.9, 900
        d.line([(ax, 680), (ax, ay - 10)], fill=A(GOLD, glow), width=6)
        d.polygon([(ax - 18, ay - 34), (ax + 18, ay - 34), (ax, ay)], fill=A(GOLD, glow))
    show(L, timg('(the "pistol")', 'cardoi', 52, DIM), CX, 1440, t, 3.1)


def s3(L, d, t, G, T):  # 8.43-13.8 "When it snaps shut" 0.07-1.07 / "shoots out a jet of water" 1.47-3.07 / "at about 60 mph" 3.37-4.97
    show(L, timg('WHEN IT SNAPS SHUT', 'anton', 100, CREAM), CX, 300, t, 0.05, kind='pop')
    show(L, timg('it shoots a jet of water', 'cardoi', 62, GOLD), CX, 410, t, 1.45)
    q = eo(p(t, 0.0, 0.35))
    tsnap = 0.95
    op = eio(p(t, 0.0, 0.6)) if t < tsnap else 0.0
    # close-up of the claw only (body off-screen left)
    def P(lx, ly): return (lx * 2.1 - 40, 820 + ly * 2.1)
    claw(d, P, 2.1, q, (0, 0), 1.0, op)
    mx, my = P(40 + 62 + 118, 18 + 6 + 14)
    if t > tsnap:
        tt = t - tsnap
        x1 = lerp(mx, W - 40, eo(clamp((tt - 0.4) / 0.6)))
        jet(d, mx, my, x1, my, 1.0, G)
        show(L, stamp_txt('SNAP!'), 300, 620, t, tsnap, 2.4, kind='pop')
    gq = eo(p(t, 1.5, 0.4))
    val = 62 * eio(p(t, 3.3, 1.0))
    gauge(L, d, CX, 1330, 250, val, gq)
    if t > 3.3:
        show(L, timg(f'≈{int(round(val))} MPH', 'anton', 92, RED), CX, 1420, t, 3.35, kind='pop')


@functools.lru_cache(None)
def stamp_txt(text, col=RED, size=80, ang=-8):
    b = timg(text, 'anton', size, col, track=4, shadow=False)
    im = Image.new('RGBA', (b.width + 40, b.height + 20), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((6, 6, im.width - 7, im.height - 7), radius=12, outline=col + (255,), width=6)
    im.alpha_composite(b, (20, 10))
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)


def s4(L, d, t, G, T):  # 13.8-19.57 "That jet tears open a bubble" 0-2.0 / "and when the bubble collapses" 2.7-4.4 / "bang" 4.6-5.1
    show(L, timg('THE JET TEARS OPEN', 'anton', 96, CREAM), CX, 300, t, 0.05, kind='pop')
    show(L, timg('A BUBBLE…', 'anton', 130, GOLD), CX, 420, t, 1.0, kind='pop')
    q = eo(p(t, 0.0, 0.3))
    X0, Y0, X1, Y1 = 80, 540, 960, 1300
    d.rounded_rectangle((X0, Y0, X1, Y1), radius=24, fill=A((18, 30, 36), q), outline=A(GOLD, q), width=4)
    place(L, chip('SLOW MOTION', GOLD, 30), X0 + 150, Y0 + 50, a=q)
    fr = int(t * 40000 / 30 * 0.12)
    place(L, timg(f'frame {fr:05d}', 'cardob', 30, DIM, shadow=False), X1 - 130, Y0 + 50, a=q)
    BX, BY = CX + 120, 940
    # claw tip at left
    def P(lx, ly): return (lx * 1.2 + 20, 920 + ly * 1.2)
    claw(d, P, 1.2, q, (0, 0), 1.0, 0.0)
    mx, my = P(220, 38)
    grow = eo(p(t, 0.3, 1.7))
    coll = eio(p(t, 2.7, 1.7))
    r = 150 * grow * (1 - coll) ** 1.3
    wob = 0.08 * math.sin(t * 25) * coll
    if t < 2.0:
        jet(d, mx, my, BX - r, BY, 0.8 * (1 - p(t, 1.6, 0.4)), G)
    if t < 4.45:
        bubble(d, BX, BY, r, q, wob)
    show(L, timg('…and it COLLAPSES', 'cardoi', 60, CREAM), CX, 1400, t, 2.7)
    if t > 4.45:
        E(d, BX, BY, 18, 18, A((255, 250, 220), clamp(1 - (t - 4.45) / 0.3)))
        rings(d, BX, BY, t, 4.45, n=4, gap=0.12, speed=900, life=0.9, col=CREAM, w=8, rmax=420)
        burst(L, BX, BY, t, 4.55, 'BANG!', r=230, size=130)


def s5(L, d, t, G, T):  # 19.57-24.02 "One snap can reach around" 0.03-1.73 / "200" 1.73-2.73 / "decibels" 2.73-3.33 / "underwater" 3.33-4.03
    show(L, timg('ONE SNAP CAN REACH', 'anton', 100, CREAM), CX, 300, t, 0.03, kind='pop')
    show(L, timg('around', 'cardoi', 56, GOLD), CX, 400, t, 1.1)
    q = eo(p(t, 0.0, 0.3))
    v = 200 * eo(p(t, 0.9, 1.5))
    col = RED if v > 195 else CREAM
    place(L, timg(f'{int(round(v))}', 'anton', 330, col), CX - 80, 700, a=q)
    show(L, timg('DECIBELS', 'anton', 110, GOLD), CX - 80, 930, t, 2.7, kind='pop')
    show(L, chip('UNDERWATER', (90, 160, 190), 44, fg=CREAM), CX - 80, 1060, t, 3.3, kind='pop')
    # segmented level meter on the right
    MX, MY0, MY1 = 900, 1350, 520
    n = 16
    lit = int(n * v / 200 + 0.001)
    for k in range(n):
        y = lerp(MY0, MY1, k / (n - 1))
        c = (120, 200, 110) if k < 9 else (GOLD if k < 13 else RED)
        on = k < lit
        d.rounded_rectangle((MX - 46, y - 18, MX + 46, y + 18), radius=8, fill=A(c if on else (50, 42, 34), q))
    # small shrimp at bottom firing rings
    m = shrimp(d, CX - 250, 1320, 0.55, q, G, open_=0.5 if (t % 0.8) < 0.5 else 0.0)
    rings(d, m[0] + 30, m[1], t, 0.9, n=6, gap=0.5, speed=380, life=1.2, col=CREAM, w=5)


def s6(L, d, t, G, T):  # 24.02-29.78 "For an instant" 0-0.7 / "the bubble may get about as hot" 1.0-2.4 / "as the surface of the sun" 2.4-3.6 / "and even flash with light" 3.8-5.3
    show(L, timg('FOR AN INSTANT, IT MAY GET', 'anton', 78, CREAM), CX, 300, t, 0.02, kind='pop')
    show(L, timg('ABOUT AS HOT AS', 'anton', 110, GOLD), CX, 410, t, 1.0, kind='pop')
    show(L, timg("THE SUN'S SURFACE", 'anton', 110, RED), CX, 530, t, 2.4, kind='pop')
    q = eo(p(t, 0.0, 0.3))
    thermo(d, 230, 720, 1240, eio(p(t, 0.9, 2.0)), q)
    sq = eo(p(t, 2.3, 0.6))
    sun(d, 700, 1000, 150 * (0.4 + 0.6 * sq), sq, G)
    if sq > 0:
        d.line([(300, 760), (520, 900)], fill=A(GOLD, sq * 0.6), width=4)
    bubble(d, 300, 720 - 40 + 6 * math.sin(G * 5), 28, q)
    show(L, timg('+ A FLASH OF LIGHT', 'anton', 92, CREAM), CX, 1420, t, 3.8, kind='pop')
    fl = clamp(1 - abs(t - 4.3) / 0.25)
    if fl > 0:
        d.rectangle((0, 0, W, H), fill=A((255, 248, 226), 0.65 * fl))


def s7(L, d, t, G, T):  # 29.78-32.72 "The shock wave" 0.02-0.62 / "stuns" 0.62-1.02 / "small fish and crabs" 1.32-2.42
    show(L, timg('THE SHOCK WAVE', 'anton', 110, CREAM), CX, 300, t, 0.0, kind='pop')
    show(L, timg('STUNS', 'anton', 150, RED), CX, 430, t, 0.6, kind='pop')
    show(L, timg('small fish & crabs', 'cardoi', 62, GOLD), CX, 1430, t, 1.3)
    q = eo(p(t, 0.0, 0.25))
    BX, BY = 220, 980
    m = shrimp(d, BX - 60, BY + 160, 0.5, q, G, open_=0.0)
    rings(d, m[0] + 20, m[1], t, 0.15, n=4, gap=0.15, speed=820, life=1.2, col=CREAM, w=7)
    hit = 0.15 + 400 / 820
    f1 = eio(p(t, hit + 0.1, 0.4))
    fish(d, 640, 820 - 30 * f1, 1.2, q, flipped=f1)
    dizzy(L, 640, 730, t, f1, G)
    f2 = eio(p(t, hit + 0.35, 0.4))
    crab(d, 760, 1160, 1.2, q, G, flipped=f2)
    dizzy(L, 760, 1060, t, f2, G)


def s8(L, d, t, G, T):  # 32.72-37.73 "In WWII" 0.08-0.98 / "shrimp colonies" 1.08-1.98 / "crackled so loudly" 1.98-3.18 / "messed with navy sonar" 3.28-4.68
    show(L, chip('WORLD WAR II', GOLD, 44), CX, 295, t, 0.05, kind='pop')
    show(L, timg('SHRIMP COLONIES', 'anton', 120, CREAM), CX, 410, t, 1.05, kind='pop')
    show(L, timg('crackled so loudly…', 'cardoi', 60, GOLD), CX, 520, t, 1.95)
    q = eo(p(t, 0.0, 0.35))
    sub(d, CX + 30, 660, 0.8, q)
    SX, SY, SR = CX, 1060, 290
    E(d, SX, SY, SR + 14, SR + 14, A(STEEL, q))
    E(d, SX, SY, SR, SR, A(SONAR, q))
    for k in (1, 2, 3):
        rr = SR * k / 3
        d.ellipse((SX - rr, SY - rr, SX + rr, SY + rr), outline=A(SONG, 0.35 * q), width=2)
    d.line([(SX - SR, SY), (SX + SR, SY)], fill=A(SONG, 0.25 * q), width=2)
    d.line([(SX, SY - SR), (SX, SY + SR)], fill=A(SONG, 0.25 * q), width=2)
    an0 = G * 3.0
    for k in range(10):
        an = an0 - k * 0.06
        d.line([(SX, SY), (SX + SR * math.cos(an), SY + SR * math.sin(an))], fill=A(SONG, q * (1 - k / 10) * 0.8), width=6)
    # target blip that gets lost in the noise
    noise = eio(p(t, 1.9, 1.6))
    bx, by = SX + 120, SY - 90
    E(d, bx, by, 14, 14, A((200, 255, 200), q * (1 - noise * 0.85)))
    if noise > 0:
        rnd = random.Random(int(t * 15))
        for k in range(int(260 * noise)):
            rr = SR * math.sqrt(rnd.random()); an = rnd.uniform(0, 6.283)
            sz = rnd.choice((3, 4, 6))
            E(d, SX + rr * math.cos(an), SY + rr * math.sin(an), sz, sz, A(SONG, q * rnd.uniform(0.4, 1.0)))
        for k, (ox, oy) in enumerate(((-330, -200), (310, -230), (-300, 250), (330, 220))):
            if t > 2.0 + k * 0.25:
                place(L, timg('CRACKLE', 'anton', 44, GOLD, shadow=False), SX + ox * 0.85, SY + oy, a=0.8 * eo(p(t, 2.0 + k * 0.25, 0.2)))
    show(L, block('…they messed with navy sonar', 'cardoi', 58, CREAM, 820), CX, 1440, t, 3.25)


def s9(L, d, t, G, T):  # 37.73-42.9 "And if it loses its gun claw" 0-2.37 / "the small claw" 2.77-3.57 / "can turn into a new one" 3.57-4.87
    show(L, timg('AND IF IT LOSES', 'anton', 110, CREAM), CX, 300, t, 0.0, kind='pop')
    show(L, timg('ITS GUN CLAW?', 'anton', 110, RED), CX, 420, t, 1.0, kind='pop')
    q = eo(p(t, 0.0, 0.3))
    off = eio(p(t, 1.5, 0.8))
    small = lerp(0.35, 1.45, eback(p(t, 3.6, 1.0)))
    gl = eo(p(t, 3.6, 0.4))
    if t < 3.4:
        # the big claw pops off and drifts down
        bo = None if t < 1.5 else (off * 260, off * 330, 0)
        shrimp(d, CX - 160, 960, 1.0, q, G, open_=0.1, big=1.0 if t < 2.6 else 1.0 - eio(p(t, 2.6, 0.5)), small=0.35, big_off=bo)
        if t > 1.6:
            place(L, timg('?', 'anton', 120, GOLD), CX + 240, 770 + 8 * math.sin(G * 5), a=eo(p(t, 1.6, 0.3)) * clamp((3.4 - t) / 0.3))
    else:
        if gl > 0:
            E(d, CX - 160 + 240, 960 + 65, 210, 130, A(GOLD, 0.16 * gl * (0.8 + 0.2 * math.sin(G * 8))))
        shrimp(d, CX - 160, 960, 1.0, eo(p(t, 3.4, 0.2)), G, open_=0.2, big=0.0, small=small)
    show(L, timg('the small claw', 'cardoi', 62, GOLD), CX, 1330, t, 2.75)
    show(L, timg('BECOMES THE NEW ONE', 'anton', 100, CREAM), CX, 1440, t, 3.6, kind='pop')


def s10(L, d, t, G, T):  # 42.9-44.94 "Would you want" 0.1-0.7 / "a claw" 0.7-1.0 / "like this?" 1.2-1.6
    pop(L, timg('WOULD YOU WANT', 'anton', 120, CREAM), CX, 400, t, 0.08)
    pop(L, timg('A CLAW', 'anton', 170, GOLD), CX, 575, t, 0.68)
    pop(L, timg('LIKE THIS?', 'anton', 140, RED), CX, 750, t, 1.15)
    q = eo(p(t, 0.0, 0.3))
    ph = (t * 1.6) % 1
    m = shrimp(d, CX - 180, 1150, 1.05, q, G, open_=eio(ph / 0.7) if ph < 0.7 else 0.0)
    k0 = int(t * 1.6)
    for k in range(k0 + 1):
        ts = (k + 0.7) / 1.6
        rings(d, m[0] + 30, m[1], t, ts, n=2, gap=0.12, speed=600, life=0.7, col=CREAM, w=5)


def s11(L, d, t, G, T):  # 44.94-48.2 "Follow" 0.06 / "for a fact that sounds made up" 0.26-1.96 / "every day" 2.36-3.06
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 370, t, 0.04)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 545, t, 0.26, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 705, t, 2.32)
    q = eo(p(t, 0.0, 0.35))
    tsnap = 2.4
    op = snap_open(t, tsnap, 0.8) if t < tsnap else 0.0
    m = shrimp(d, CX - 180, 1150, 1.05, q, G, open_=op)
    rings(d, m[0] + 30, m[1], t, tsnap, n=4, gap=0.15, speed=700, life=1.0, col=GOLD, w=6)
    burst(L, CX + 230, 960, t, tsnap + 0.05, 'BANG!', r=130, size=72)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
CUTS = [0.0, 3.55, 8.43, 13.8, 19.57, 24.02, 29.78, 32.72, 37.73, 42.9, 44.94, 48.2]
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
