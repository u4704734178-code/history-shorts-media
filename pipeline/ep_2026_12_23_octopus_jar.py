"""Octopus: opens a jar from the inside, squeezes through tiny holes (23:00 slot, 2026-12-23, animal-facts channel).
Devices: a shape-drawn octopus in a GLASS JAR with a turning ridged lid (rotation arrows); a crab-in-the-jar scene with
the octopus wrapped round the outside; a STOPWATCH dial + digital counter to 0:54 with a NEW ZEALAND chip; a CARD FLIP
of the jar (squash-and-swap) to the octopus locked inside, lid pops off, arm crawls out; an X-RAY silhouette with a
crossed-out BONE icon (NO BONES stamp) and a glowing BEAK next to a parrot-head comparison; an ACRYLIC WALL with a
hole + measuring brackets (EYE GAP vs HOLE) and a numbered 2-step squeeze (arms through, then the head); a NEURON BAR
split 2/3 ARMS vs 1/3 HEAD with neuron dots pulsing along the arms; three BEATING HEARTS + a BLUE drop; question card
with a COOKIE JAR and a sneaky arm; CTA with the octopus waving on top of the jar.
Usage: python3 ep_2026_12_23_octopus_jar.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-23-2300')
os.makedirs(R.HERE, exist_ok=True)

OCT = (222, 112, 86)
OCT_D = (168, 72, 58)
OCT_L = (246, 160, 128)
SUCK = (250, 214, 190)
GLASS = (150, 190, 200)
CRAB = (176, 58, 40)
CRAB_D = (120, 36, 26)
BLUE = (70, 130, 220)
COOKIE = (196, 142, 80)
COOKIE_D = (120, 78, 40)
XRAY = (120, 190, 210)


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
def arm_path(pts, d, s, a, w0=26, col=OCT, suck=True):
    """draw a tapered arm along a list of points"""
    n = len(pts)
    for i in range(n - 1):
        u = i / (n - 1)
        w = max(2, int(w0 * s * (1 - 0.82 * u)))
        d.line([pts[i], pts[i + 1]], fill=A(col, a), width=w)
        E(d, pts[i + 1][0], pts[i + 1][1], w / 2, w / 2, A(col, a))
    if suck:
        for i in range(2, n - 2, 2):
            u = i / (n - 1)
            r = max(1.5, 5 * s * (1 - 0.8 * u))
            E(d, pts[i][0], pts[i][1] + 3 * s, r, r, A(SUCK, a * 0.9))


def arm_pts(x0, y0, ang, ln, s, G, k, curl=0.9, wig=1.0, n=14):
    pts = [(x0, y0)]
    x, y, th = x0, y0, ang
    step = ln * s / n
    for i in range(n):
        u = (i + 1) / n
        th = ang + curl * u * u * math.sin(G * 2.2 + k * 1.3) * wig + curl * 0.6 * u * (1 if k % 2 else -1)
        x += math.cos(th) * step; y += math.sin(th) * step
        pts.append((x, y))
    return pts


def octo(d, x, y, s, a, G, ln=170, spread=1.0, curl=0.9, eyes=True, col=OCT, dcol=OCT_D, glow=None, squash=1.0):
    """x,y = centre of the 'face' (eyes line). mantle above, 8 arms below."""
    if a <= 0: return
    tips = []
    for k in range(8):
        ang = math.pi / 2 + (k - 3.5) / 3.5 * 1.25 * spread
        bx = x + (k - 3.5) * 14 * s
        pts = arm_pts(bx, y + 30 * s, ang, ln * (0.9 + 0.1 * (k % 3)), s, G, k, curl)
        arm_path(pts, d, s, a, col=col)
        tips.append(pts)
        if glow is not None:
            for i in range(2, len(pts), 2):
                ph = 0.5 + 0.5 * math.sin(G * 6 - i * 0.7 + k)
                E(d, pts[i][0], pts[i][1], 6 * s, 6 * s, A(GOLD, a * glow * ph))
    E(d, x, y + 10 * s, 78 * s, 48 * s, A(col, a))
    E(d, x, y - 70 * s * squash, 92 * s, 100 * s * squash, A(col, a))
    E(d, x - 30 * s, y - 100 * s * squash, 30 * s, 36 * s * squash, A(OCT_L, a * 0.7))
    if eyes:
        for ex in (-38, 38):
            E(d, x + ex * s, y + 2 * s, 18 * s, 16 * s, A(CREAM, a))
            E(d, x + ex * s + 2 * s, y + 4 * s, 6 * s, 10 * s, A(INK, a))
    return tips


def jar(d, x, y, s, a, lid_rot=0.0, lid_off=0.0, back=True, front=True):
    """x,y = centre of jar body. w=300s h=380s. back draws glass fill, front draws outline + highlights + lid."""
    if a <= 0: return
    w, h = 150 * s, 190 * s
    if back:
        d.rounded_rectangle((x - w, y - h, x + w, y + h), radius=int(46 * s), fill=A(GLASS, a * 0.18))
    if front:
        d.rounded_rectangle((x - w, y - h, x + w, y + h), radius=int(46 * s), outline=A(CREAM, a * 0.85), width=max(2, int(6 * s)))
        d.line([(x - w + 26 * s, y - h + 60 * s), (x - w + 26 * s, y + h - 80 * s)], fill=A((255, 255, 255), a * 0.35), width=max(2, int(10 * s)))
        d.line([(x + w - 30 * s, y - h + 90 * s), (x + w - 30 * s, y - h + 160 * s)], fill=A((255, 255, 255), a * 0.25), width=max(2, int(6 * s)))
        # neck
        d.rectangle((x - w * 0.78, y - h - 20 * s, x + w * 0.78, y - h + 6 * s), fill=A(GLASS, a * 0.3), outline=A(CREAM, a * 0.7), width=max(1, int(4 * s)))
        # lid
        ly = y - h - 50 * s - lid_off * s
        lx = x + lid_off * 0.3 * s
        d.rounded_rectangle((lx - w * 0.86, ly - 22 * s, lx + w * 0.86, ly + 30 * s), radius=int(10 * s), fill=A(GOLD, a))
        for i in range(12):
            u = ((i / 12) + lid_rot) % 1.0
            xx = lx - w * 0.86 * math.cos(u * math.pi)
            vis = math.sin(u * math.pi)
            d.line([(xx, ly - 18 * s), (xx, ly + 26 * s)], fill=A((170, 130, 70), a * vis), width=max(1, int(4 * s)))


def rot_arrows(d, x, y, r, a, G, col=CREAM):
    if a <= 0: return
    ph = (G * 2.4) % (2 * math.pi)
    for k in range(2):
        a0 = ph + k * math.pi
        pts = [(x + r * math.cos(a0 + u * 1.9), y + r * 0.32 * math.sin(a0 + u * 1.9)) for u in [i / 16 for i in range(17)]]
        d.line(pts, fill=A(col, a), width=7)
        ex, ey = pts[-1]; px, py = pts[-3]
        ang = math.atan2(ey - py, ex - px)
        d.polygon([(ex + 22 * math.cos(ang), ey + 22 * math.sin(ang)),
                   (ex + 16 * math.cos(ang + 2.3), ey + 16 * math.sin(ang + 2.3)),
                   (ex + 16 * math.cos(ang - 2.3), ey + 16 * math.sin(ang - 2.3))], fill=A(col, a))


def crab(d, x, y, s, a, G):
    if a <= 0: return
    for sd in (-1, 1):
        for k in range(3):
            d.line([(x + sd * 40 * s, y + (k * 14 - 6) * s), (x + sd * 80 * s, y + (k * 20 + 10) * s), (x + sd * 96 * s, y + (k * 22 + 34) * s)],
                   fill=A(CRAB_D, a), width=max(2, int(7 * s)), joint='curve')
        cl = 0.25 * math.sin(G * 5 + sd)
        d.line([(x + sd * 46 * s, y - 20 * s), (x + sd * 84 * s, y - 60 * s)], fill=A(CRAB_D, a), width=max(2, int(9 * s)))
        E(d, x + sd * 92 * s, y - 72 * s, 26 * s, 20 * s, A(CRAB, a))
        d.polygon([(x + sd * 100 * s, y - 78 * s), (x + sd * 128 * s, y - (96 + 20 * cl) * s), (x + sd * 112 * s, y - 70 * s)], fill=A(CRAB, a))
    E(d, x, y, 62 * s, 40 * s, A(CRAB, a))
    for ex in (-16, 16):
        d.line([(x + ex * s, y - 34 * s), (x + ex * s, y - 54 * s)], fill=A(CRAB_D, a), width=max(2, int(4 * s)))
        E(d, x + ex * s, y - 58 * s, 6 * s, 6 * s, A(INK, a))


def stopwatch(d, x, y, r, a, secs):
    if a <= 0: return
    d.rectangle((x - 22, y - r - 46, x + 22, y - r - 10), fill=A(GOLD, a))
    d.rounded_rectangle((x - 44, y - r - 66, x + 44, y - r - 40), radius=10, fill=A(GOLD, a))
    E(d, x, y, r + 14, r + 14, A(GOLD, a))
    E(d, x, y, r, r, A((40, 32, 26), a))
    q = clamp(secs / 60)
    if q > 0:
        d.pieslice((x - r + 10, y - r + 10, x + r - 10, y + r - 10), -90, -90 + 360 * q, fill=A(RED, a * 0.55))
    for i in range(60):
        ang = -math.pi / 2 + i / 60 * 2 * math.pi
        r0 = r - (30 if i % 5 == 0 else 16)
        d.line([(x + r0 * math.cos(ang), y + r0 * math.sin(ang)), (x + (r - 6) * math.cos(ang), y + (r - 6) * math.sin(ang))],
               fill=A(CREAM, a), width=5 if i % 5 == 0 else 2)
    ang = -math.pi / 2 + q * 2 * math.pi
    d.line([(x, y), (x + (r - 34) * math.cos(ang), y + (r - 34) * math.sin(ang))], fill=A(CREAM, a), width=8)
    E(d, x, y, 14, 14, A(GOLD, a))


def bone(d, x, y, s, a, col=CREAM):
    if a <= 0: return
    d.line([(x - 90 * s, y), (x + 90 * s, y)], fill=A(col, a), width=int(30 * s))
    for sx in (-1, 1):
        for sy in (-1, 1):
            E(d, x + sx * 96 * s, y + sy * 18 * s, 24 * s, 24 * s, A(col, a))


def beak(d, x, y, s, a, col=GOLD):
    if a <= 0: return
    d.polygon([(x - 40 * s, y - 30 * s), (x + 34 * s, y - 34 * s), (x + 46 * s, y + 10 * s), (x + 10 * s, y + 46 * s), (x + 4 * s, y + 8 * s), (x - 36 * s, y + 6 * s)], fill=A(col, a))
    d.polygon([(x - 34 * s, y + 14 * s), (x + 0 * s, y + 16 * s), (x - 10 * s, y + 40 * s), (x - 30 * s, y + 34 * s)], fill=A((200, 150, 80), a))


def parrot(d, x, y, s, a):
    if a <= 0: return
    E(d, x, y, 90 * s, 96 * s, A((70, 150, 90), a))
    E(d, x - 10 * s, y + 70 * s, 70 * s, 50 * s, A((60, 130, 80), a))
    E(d, x - 20 * s, y - 20 * s, 26 * s, 26 * s, A(CREAM, a))
    E(d, x - 16 * s, y - 18 * s, 10 * s, 10 * s, A(INK, a))
    d.polygon([(x + 40 * s, y - 40 * s), (x + 120 * s, y - 20 * s), (x + 124 * s, y + 40 * s), (x + 100 * s, y + 70 * s),
               (x + 96 * s, y + 20 * s), (x + 50 * s, y + 20 * s)], fill=A(GOLD, a))


def heart(d, x, y, s, a, col=RED):
    if a <= 0: return
    E(d, x - 32 * s, y - 20 * s, 36 * s, 36 * s, A(col, a))
    E(d, x + 32 * s, y - 20 * s, 36 * s, 36 * s, A(col, a))
    d.polygon([(x - 66 * s, y - 10 * s), (x + 66 * s, y - 10 * s), (x, y + 70 * s)], fill=A(col, a))
    E(d, x - 38 * s, y - 30 * s, 10 * s, 12 * s, A((255, 200, 190), a * 0.6))


def drop(d, x, y, s, a, col=BLUE):
    if a <= 0: return
    E(d, x, y + 30 * s, 60 * s, 60 * s, A(col, a))
    d.polygon([(x - 52 * s, y + 6 * s), (x + 52 * s, y + 6 * s), (x, y - 90 * s)], fill=A(col, a))
    E(d, x - 22 * s, y + 18 * s, 12 * s, 18 * s, A((200, 225, 255), a * 0.7))


def cookie(d, x, y, r, a):
    if a <= 0: return
    E(d, x, y, r, r, A(COOKIE, a))
    for i in range(5):
        E(d, x + r * 0.5 * math.cos(i * 1.9), y + r * 0.5 * math.sin(i * 1.9), r * 0.13, r * 0.13, A(COOKIE_D, a))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-4.3 "This animal" 0.2-0.8 / "can open a jar" 1.3-2.3 / "from the inside" 3.0-4.1
    q = eo(p(t, 0.0, 0.3))
    jar(d, CX, 960, 1.35, q, front=False)
    octo(d, CX, 960, 0.95, q, G, ln=150, spread=0.75, curl=1.1)
    turning = t > 1.3
    rot = (G * 0.9) if turning else 0.0
    jar(d, CX, 960, 1.35, q, lid_rot=rot, back=False)
    rot_arrows(d, CX, 960 - 190 * 1.35 - 50 * 1.35, 230, eo(p(t, 1.4, 0.4)), G)
    # an arm reaching up under the lid
    if t > 1.3:
        pts = arm_pts(CX + 40, 900, -math.pi / 2 - 0.15, 170, 1.0, G, 2, curl=0.5)
        arm_path(pts, d, 1.0, q)
    show(L, timg('THIS ANIMAL CAN', 'anton', 92, CREAM), CX, 290, t, 0.15, kind='pop')
    show(L, timg('OPEN A JAR', 'anton', 140, GOLD), CX, 430, t, 1.3, kind='pop')
    show(L, timg('FROM THE INSIDE', 'anton', 110, RED), CX, 1420, t, 3.0, kind='pop')


def s2(L, d, t, G, T):  # 4.3-8.25 "Octopuses have been filmed" 0.2-1.7 / "unscrewing lids" 1.7-2.8 / "to grab a crab" 2.8-3.7
    q = eo(p(t, 0.0, 0.3))
    jx, jy, js = CX, 1000, 1.1
    jar(d, jx, jy, js, q, front=False)
    crab(d, jx, jy + 80, 1.0, q, G)
    jar(d, jx, jy, js, q, lid_rot=G * 0.8 if t > 1.7 else 0.0, back=False)
    # octopus on top of the jar, arms wrapped down the sides
    oy = jy - 190 * js - 120
    for k, sd in enumerate((-1, -1, 1, 1)):
        x0 = jx + sd * (40 + 30 * (k % 2))
        pts = [(x0, oy + 40)]
        for i in range(1, 15):
            u = i / 14
            xx = jx + sd * (150 * js + 18 + 10 * math.sin(G * 2 + i * 0.6 + k)) * min(1, u * 2.2)
            xx = lerp(x0, xx, min(1, u * 2.2))
            pts.append((xx, oy + 40 + u * (300 + 60 * (k % 2))))
        arm_path(pts, d, 1.0, q)
    octo(d, jx, oy, 0.75, q, G, ln=90, spread=0.6, curl=1.3)
    show(L, chip('CAUGHT ON CAMERA', GOLD, 40), CX, 300, t, 0.9, kind='pop')
    show(L, timg('UNSCREWING LIDS', 'anton', 116, CREAM), CX, 420, t, 1.7, kind='pop')
    show(L, timg('TO GRAB A CRAB', 'anton', 104, RED), CX, 1430, t, 2.85, kind='pop')


def s3(L, d, t, G, T):  # 8.25-11.5 "One in New Zealand" 0.25-1.15 / "reportedly did it" 1.15-2.05 / "in under a minute" 2.05-3.05
    q = eo(p(t, 0.0, 0.3))
    secs = 54 * eio(p(t, 0.5, 2.4))
    stopwatch(d, CX, 900, 250, q, secs)
    show(L, chip('NEW ZEALAND', GOLD, 48), CX, 320, t, 0.45, kind='pop')
    show(L, timg('REPORTEDLY', 'cardoi', 60, CREAM), CX, 440, t, 1.2)
    show(L, timg(f'0:{int(secs):02d}', 'anton', 130, CREAM), CX, 1260, t, 0.5)
    show(L, timg('UNDER A MINUTE', 'anton', 110, RED), CX, 1430, t, 2.1, kind='pop')


def jar_card(t, G, inside):
    """jar on its own transparent card for the flip"""
    im = Image.new('RGBA', (560, 760), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    jar(dd, 280, 440, 1.1, 1.0, front=False)
    if inside:
        octo(dd, 280, 470, 0.72, 1.0, G, ln=120, spread=0.7, curl=1.2)
    else:
        crab(dd, 280, 520, 0.9, 1.0, G)
    jar(dd, 280, 440, 1.1, 1.0, back=False)
    return im


def s4(L, d, t, G, T):  # 11.5-16.2 "Now flip it" 0.2-0.9 / "Locked inside" 1.5-2.4 / "twist the lid off" 2.9-3.7 / "crawl out" 3.8-4.5
    q = eo(p(t, 0.0, 0.3))
    fq = p(t, 0.45, 0.6)
    if fq < 1:
        im = jar_card(t, G, inside=fq >= 0.5)
        sx = abs(math.cos(fq * math.pi))
        if sx > 0.02:
            im = im.resize((max(2, int(im.width * sx)), im.height), Image.BICUBIC)
            place(L, im, CX, 960, a=q)
        show(L, timg('NOW FLIP IT', 'anton', 140, GOLD), CX, 330, t, 0.2, s1=1.3, kind='pop')
        return
    # after the flip: octopus inside, lid twists then pops, arm crawls out
    jx, jy, js = CX, 1000, 1.1
    off = 160 * eo(p(t, 3.0, 0.5))
    jar(d, jx, jy, js, 1.0, front=False)
    octo(d, jx, jy + 30 - 120 * eo(p(t, 3.6, 0.9)), 0.72, 1.0, G, ln=120, spread=0.7, curl=1.2)
    jar(d, jx, jy, js, 1.0, lid_rot=G * 1.2 if 2.1 < t < 3.0 else 0.0, lid_off=off, back=False)
    if 2.1 < t < 3.1:
        rot_arrows(d, jx, jy - 190 * js - 50 * js, 210, 1.0, G)
    if t > 3.0:
        ex = eo(p(t, 3.1, 1.0))
        for k, sd in enumerate((-1, 1, 1)):
            pts = [(jx + sd * 50, jy - 190 * js)]
            for i in range(1, 15):
                u = i / 14 * ex
                pts.append((jx + sd * (50 + 170 * u + 10 * math.sin(G * 3 + i)), jy - 190 * js - 60 * math.sin(u * math.pi) + u * 260 * (1 + 0.3 * k)))
            arm_path(pts, d, 1.0, 1.0)
    show(L, timg('LOCKED INSIDE', 'anton', 120, CREAM), CX, 330, t, 1.45, kind='pop')
    show(L, timg('LID OFF', 'anton', 120, GOLD), CX, 470, t, 2.9, kind='pop')
    show(L, timg('...AND IT CRAWLS OUT', 'anton', 92, RED), CX, 1440, t, 3.75, kind='pop')


def s5(L, d, t, G, T):  # 16.2-22.05 "How?" 0.2-0.6 / "No bones at all" 1.2-2.3 / "hardest part ... beak" 2.7-4.7 / "like a parrot's" 4.8-5.7
    q = eo(p(t, 0.0, 0.3))
    show(L, timg('HOW?', 'anton', 170, GOLD), CX, 330, t, 0.15, s1=1.0, kind='pop')
    # x-ray panel
    pa = eo(p(t, 0.3, 0.4))
    d.rounded_rectangle((CX - 380, 560, CX + 380, 1330), radius=26, fill=A((20, 34, 40), pa * 0.85), outline=A(XRAY, pa), width=5)
    for yy in range(580, 1320, 22):
        d.line([(CX - 370, yy), (CX + 370, yy)], fill=A(XRAY, pa * 0.06), width=2)
    xs = CX + 120 if t > 2.5 else CX
    octo(d, xs, 900, 0.85 if t > 2.5 else 1.0, pa * 0.55, G, ln=150, spread=0.8, curl=0.8, eyes=False, col=XRAY)
    if t < 2.6:
        ba = eo(p(t, 1.1, 0.35))
        bone(d, CX, 1180, 1.0, ba * 0.9)
        if t > 1.6:
            k = eo(p(t, 1.6, 0.3))
            d.line([(CX - 150, 1100), (CX - 150 + 300 * k, 1100 + 160 * k)], fill=A(RED, 1), width=16)
            d.line([(CX + 150, 1100), (CX + 150 - 300 * k, 1100 + 160 * k)], fill=A(RED, 1), width=16)
        show(L, timg('NO BONES', 'anton', 150, CREAM), CX, 470, t, 1.15, s1=2.4, kind='pop')
    else:
        # beak glows in the centre of the x-ray octopus
        ka = eo(p(t, 4.0, 0.4))
        pul = 0.5 + 0.5 * math.sin(G * 6)
        E(d, xs, 940, 64 + 10 * pul, 64 + 10 * pul, A(GOLD, ka * 0.25))
        beak(d, xs, 940, 0.9, ka)
        parrot(d, CX - 230, 1150, 0.75, eo(p(t, 4.6, 0.4)))
        show(L, timg('THE HARDEST PART:', 'cardoi', 66, CREAM), CX, 400, t, 2.65)
        show(L, timg('A BEAK', 'anton', 150, GOLD), CX, 520, t, 4.15, kind='pop')
        show(L, timg("LIKE A PARROT'S", 'anton', 96, RED), CX, 1440, t, 4.75, kind='pop')


def s6(L, d, t, G, T):  # 22.05-30.2 "A new study" 0.2-0.9 / "holes smaller than" 2.2-3.2 / "the gap between their eyes" 3.2-4.7 / "Arms first" 5.0-6.1 / "pull the head through" 6.3-8.0
    q = eo(p(t, 0.0, 0.3))
    hx, hy, hr = CX + 40, 980, 34
    # octopus lying sideways: head left, arms right
    pull = eio(p(t, 6.4, 1.5))
    mx = lerp(250, 790, pull)
    near = clamp(1 - abs(mx - hx) / 150)
    ry = 74 * (1 - 0.55 * near)
    my = hy
    reach = eo(p(t, 5.0, 1.2))
    fx = mx + 70
    for k in range(6):
        off = (k - 2.5) * 12
        if fx < hx:
            # arms: body -> hole -> beyond
            pts = []
            n1 = 8
            for i in range(n1 + 1):
                u = i / n1
                tx = lerp(fx, lerp(fx + 120, hx, reach), u)
                ty = lerp(my + off * 2, lerp(my + off * 2 + 40, hy + off * 0.3, reach), u) + 8 * math.sin(G * 3 + i + k) * (1 - reach)
                pts.append((tx, ty))
            ext = 40 + 240 * reach
            fan = (k - 2.5) * 0.28
            for i in range(1, 9):
                u = i / 8
                th = fan * u + 0.3 * math.sin(G * 2.5 + k + u * 3) * u
                pts.append((pts[n1][0] + math.cos(th) * ext * u, pts[n1][1] + math.sin(th) * ext * u))
        else:
            ext = 260
            fan = (k - 2.5) * 0.3
            pts = [(fx + math.cos(fan * i / 14 + 0.3 * math.sin(G * 2.5 + k + i * 0.3) * i / 14) * ext * i / 14,
                    my + math.sin(fan * i / 14 + 0.3 * math.sin(G * 2.5 + k + i * 0.3) * i / 14) * ext * i / 14) for i in range(15)]
        arm_path(pts, d, 0.8, q)
    E(d, mx, my, 110, ry, A(OCT, q))
    E(d, mx - 30, my - ry * 0.4, 40, ry * 0.35, A(OCT_L, q * 0.7))
    for ey in (-1, 1):
        E(d, mx + 50, my + ey * ry * 0.45, 12, 10, A(CREAM, q))
        E(d, mx + 52, my + ey * ry * 0.45, 5, 6, A(INK, q))
    # acrylic wall with a hole
    wa = q * 0.6
    d.rectangle((hx - 14, 560, hx + 14, hy - hr), fill=A(GLASS, wa), outline=A(CREAM, q * 0.8), width=3)
    d.rectangle((hx - 14, hy + hr, hx + 14, 1360), fill=A(GLASS, wa), outline=A(CREAM, q * 0.8), width=3)
    d.arc((hx - 18, hy - hr - 4, hx + 18, hy + hr + 4), 0, 360, fill=A(GOLD, q), width=4)
    # measuring brackets: eye gap vs hole
    ma = eo(p(t, 2.2, 0.4)) * clamp((5.2 - t) / 0.3)
    if ma > 0:
        gx = mx + 50
        y0, y1 = my - ry * 0.45, my + ry * 0.45
        d.line([(gx - 70, y0), (gx - 70, y1)], fill=A(GOLD, ma), width=5)
        for yy in (y0, y1): d.line([(gx - 80, yy), (gx - 60, yy)], fill=A(GOLD, ma), width=5)
        d.line([(hx + 60, hy - hr), (hx + 60, hy + hr)], fill=A(RED, ma), width=5)
        for yy in (hy - hr, hy + hr): d.line([(hx + 50, yy), (hx + 70, yy)], fill=A(RED, ma), width=5)
        place(L, chip('EYE GAP', GOLD, 34), gx - 70, y1 + 70, a=ma)
        place(L, chip('HOLE', RED, 34, fg=CREAM), hx + 60, hy + hr + 60, a=ma)
    show(L, chip('NEW STUDY · 2026', GOLD, 42), CX, 300, t, 0.2, kind='pop')
    show(L, timg('HOLE SMALLER THAN', 'anton', 92, CREAM), CX, 420, t, 2.2, s1=4.9, kind='pop')
    show(L, timg('THE GAP BETWEEN ITS EYES', 'anton', 72, GOLD), CX, 1440, t, 3.2, s1=4.9, kind='pop')
    show(L, timg('1. ARMS FIRST', 'anton', 110, CREAM), CX, 420, t, 5.05, kind='pop')
    show(L, timg('2. PULL THE HEAD THROUGH', 'anton', 76, RED), CX, 1440, t, 6.35, kind='pop')


def s7(L, d, t, G, T):  # 30.2-36.2 "and its arms think" 0.2-1.4 / "About two-thirds" 2.1-3.0 / "of its neurons" 3.0-3.9 / "are in its arms" 3.9-4.8 / "not its head" 5.0-5.8
    q = eo(p(t, 0.0, 0.3))
    glow = eo(p(t, 0.4, 0.6))
    octo(d, CX, 760, 0.95, q, G, ln=200, spread=0.95, curl=0.9, glow=glow)
    show(L, timg('ITS ARMS THINK', 'anton', 120, GOLD), CX, 300, t, 0.35, kind='pop')
    # neuron bar
    ba = eo(p(t, 2.0, 0.4))
    if ba > 0:
        x0, x1, y0, y1 = CX - 360, CX + 360, 1180, 1270
        d.rounded_rectangle((x0, y0, x1, y1), radius=20, fill=A((40, 32, 26), ba), outline=A(CREAM, ba), width=4)
        fill = eo(p(t, 2.2, 1.4))
        xm = x0 + (x1 - x0) * 2 / 3
        d.rounded_rectangle((x0 + 6, y0 + 6, lerp(x0 + 6, xm, fill), y1 - 6), radius=14, fill=A(GOLD, ba))
        if t > 4.8:
            d.rounded_rectangle((xm + 4, y0 + 6, x1 - 6, y1 - 6), radius=14, fill=A(DIM, eo(p(t, 4.9, 0.3))))
        place(L, timg('ARMS', 'anton', 54, INK, shadow=False), (x0 + xm) / 2, (y0 + y1) / 2, a=clamp((fill - 0.6) * 3))
        place(L, timg('HEAD', 'anton', 54, CREAM, shadow=False), (xm + x1) / 2, (y0 + y1) / 2, a=eo(p(t, 5.0, 0.3)))
    show(L, timg('2/3 OF ITS NEURONS', 'anton', 92, CREAM), CX, 1400, t, 2.15, kind='pop')
    show(L, chip('NOT IN THE HEAD', RED, 40, fg=CREAM), CX, 1520 - 20, t, 5.0, kind='pop')


def s8(L, d, t, G, T):  # 36.2-39.6 "Plus" 0.3-0.7 / "three hearts" 1.2-2.0 / "and blue blood" 2.3-3.2
    q = eo(p(t, 0.0, 0.3))
    show(L, timg('PLUS...', 'anton', 120, CREAM), CX, 320, t, 0.25, kind='pop')
    for k in range(3):
        a = eo(p(t, 1.15 + k * 0.15, 0.3))
        beat = 1 + 0.12 * max(0, math.sin(G * 7 + k * 0.9)) ** 6
        heart(d, CX - 250 + k * 250, 700, 1.25 * beat, a)
    show(L, timg('3 HEARTS', 'anton', 130, RED), CX, 900, t, 1.2, kind='pop')
    da = eo(p(t, 2.3, 0.35))
    drop(d, CX, 1180 + 10 * math.sin(G * 3), 1.3, da)
    show(L, timg('BLUE BLOOD', 'anton', 120, BLUE), CX, 1420, t, 2.35, kind='pop')


def s9(L, d, t, G, T):  # 39.6-42.5 "Would you trust" 0.2-1.0 / "an octopus" 1.0-1.6 / "with your cookie jar?" 1.8-2.7
    q = eo(p(t, 0.0, 0.3))
    jx, jy = CX, 1020
    d.rounded_rectangle((jx - 210, jy - 200, jx + 210, jy + 230), radius=80, fill=A(GLASS, q * 0.2), outline=A(CREAM, q * 0.85), width=6)
    for i, (cx_, cy_) in enumerate(((-90, 140), (40, 160), (120, 90), (-40, 70), (60, 20), (-110, 30))):
        cookie(d, jx + cx_, jy + cy_, 52, q)
    place(L, chip('COOKIES', GOLD, 36), jx, jy - 80, a=q)
    off = 70 * eo(p(t, 1.0, 0.4))
    d.rounded_rectangle((jx - 150 + off * 0.4, jy - 250 - off, jx + 150 + off * 0.4, jy - 200 - off), radius=14, fill=A(GOLD, q))
    ex = eo(p(t, 1.1, 0.8))
    if ex > 0:
        pts = [(jx - 80, jy - 205)]
        for i in range(1, 15):
            u = i / 14 * ex
            pts.append((jx - 80 - 200 * u + 12 * math.sin(G * 4 + i), jy - 205 - 160 * math.sin(u * 2.2) + 40 * u))
        arm_path(pts, d, 1.0, q)
        cookie(d, pts[-1][0], pts[-1][1], 34, q)
    show(L, timg('WOULD YOU TRUST', 'anton', 100, CREAM), CX, 300, t, 0.15, kind='pop')
    show(L, timg('AN OCTOPUS', 'anton', 140, GOLD), CX, 440, t, 1.0, kind='pop')
    show(L, timg('WITH YOUR COOKIE JAR?', 'anton', 84, RED), CX, 1440, t, 1.8, kind='pop')


def s10(L, d, t, G, T):  # 42.5-47.0 "Follow" 0.2 / "for a fact that sounds made up" 0.5-2.4 / "every day" 2.8-3.4
    q = eo(p(t, 0.0, 0.35))
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 370, t, 0.15)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 545, t, 0.5, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 705, t, 2.8)
    jar(d, CX, 1250, 0.85, q, front=False)
    jar(d, CX, 1250, 0.85, q, back=False)
    octo(d, CX, 1020 + 8 * math.sin(G * 2), 0.6, q, G, ln=150, spread=1.25, curl=1.4)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]
CUTS = [0.0, 4.3, 8.25, 11.5, 16.2, 22.05, 30.2, 36.2, 39.6, 42.5, 47.0]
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
