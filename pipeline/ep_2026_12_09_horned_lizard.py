"""Horned lizard squirts blood from its eyes (18:00 slot, 2026-12-09, animal-facts channel).
Devices: shape-drawn side-view horned lizard (crown of horns, fringe scales, back blotches) with a dotted droplet
jet arcing from the eye, field-guide ID card with chips that land on the spoken words over a desert panorama strip
(mesas + saguaros), coyote silhouette stalking in with alarm rings then a zoomed X-ray head with two vein tubes and a
closing clamp (SQUEEZE), pressure gauge whose needle sweeps into the red while a vessel balloon swells and pops,
ballistic trajectory plot with a 0-5 ft axis and a droplet travelling along the arc, three canid head cards
(dog / coyote / fox) with taste meters sliding to YUCK, shaking coyote head (rotated image) with foam bubbles and a
thought bubble whose lizard gets crossed out, ant conveyor marching into the lizard with a 0->70+ counter and a
venom chain (ANT VENOM -> ? -> BLOOD), hawk silhouette swooping with a short-falling jet and a cross, camouflage
fade into a pebble pattern, puff-up with a ghost outline of the original size and a x2 tag.
Usage: python3 ep_2026_12_09_horned_lizard.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-09-1800')
os.makedirs(R.HERE, exist_ok=True)

SAND = (206, 170, 118)
SAND2 = (160, 122, 80)
BLOT = (104, 72, 46)
BELLYL = (232, 214, 178)
HORN = (238, 224, 192)
BLOOD = (200, 30, 36)
VEIN = (96, 150, 214)
GROUND = (120, 88, 58)
COY = (150, 122, 92)
GREEN = (120, 190, 110)
SKY = (70, 52, 36)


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


# ---------- lizard ----------
def lizard(d, cx, cy, s, a, face=1, puff=0.0, camo=0.0, sil=None, blink=0.0):
    """side-view horned lizard; (cx, cy) = ground point under the belly. Returns eye position."""
    if a <= 0: return (cx, cy)

    def C(c, extra=1.0):
        if sil is not None: return sil
        return A(mix(c, (150, 120, 86), camo * 0.85), a * extra)

    def P(x, y): return (cx + face * x * s, cy + y * s)
    ry = 46 * (1 + 0.9 * puff); rx = 140 * (1 + 0.22 * puff)
    by = -10 - ry
    # tail
    d.polygon([P(-rx * 0.8, by + 10), P(-rx - 120, -16), P(-rx - 122, -10), P(-rx * 0.8, by + ry * 0.8)], fill=C(SAND2))
    # legs
    for lx, ph in ((95, 0.0), (-80, 0.5)):
        d.line([P(lx, by + ry * 0.4), P(lx + 22, -6)], fill=C(SAND2), width=max(2, int(20 * s)))
        fx, fy = P(lx + 30, -4); E(d, fx, fy, 22 * s, 7 * s, C(SAND2))
    # fringe scales along the lower side
    for k in range(12):
        u = -0.85 + k * 0.155
        x0 = rx * u; y0 = by + ry * math.sqrt(max(0, 1 - u * u)) * 0.92
        d.polygon([P(x0 - 9, y0 - 4), P(x0 + 9, y0 - 4), P(x0, y0 + 12)], fill=C(HORN))
    # body
    bx, bys = P(0, by)
    E(d, bx, bys, rx * s, ry * s, C(SAND))
    bx2, by2 = P(10, by + ry * 0.45)
    E(d, bx2, by2, rx * 0.78 * s, ry * 0.42 * s, C(BELLYL, 0.8))
    # back spikes
    for k in range(9):
        u = -0.8 + k * 0.2
        x0 = rx * u; y0 = by - ry * math.sqrt(max(0, 1 - u * u)) * 0.96
        d.polygon([P(x0 - 8, y0 + 4), P(x0 + 8, y0 + 4), P(x0 - 3, y0 - 14)], fill=C(HORN))
    # blotches
    for k, u in enumerate((-0.55, -0.15, 0.25)):
        x0 = rx * u; y0 = by - ry * 0.35
        ex, ey = P(x0, y0); E(d, ex, ey, 22 * s, 13 * s * (1 + 0.5 * puff), C(BLOT))
    # head
    hy = by + 18
    head = [P(rx - 30, hy - 40), P(rx + 40, hy - 36), P(rx + 88, hy - 14), P(rx + 92, hy + 4),
            P(rx + 60, hy + 22), P(rx - 30, hy + 30)]
    d.polygon(head, fill=C(SAND))
    # crown horns (pointing back)
    for k, (x0, y0, x1, y1) in enumerate(((rx - 10, hy - 36, rx - 62, hy - 92), (rx + 8, hy - 38, rx - 30, hy - 104),
                                          (rx + 26, hy - 37, rx + 2, hy - 96), (rx - 24, hy - 26, rx - 80, hy - 54))):
        d.polygon([P(x0 - 10, y0), P(x0 + 12, y0), P(x1, y1)], fill=C(HORN))
    # eye
    ex, ey = P(rx + 48, hy - 14)
    E(d, ex, ey, 15 * s, 13 * s, C(BLOT))
    if blink > 0.5:
        d.line([(ex - 13 * s, ey), (ex + 13 * s, ey)], fill=C(INK), width=max(2, int(4 * s)))
    else:
        E(d, ex, ey, 8 * s, 8 * s, C(INK))
        E(d, ex + face * 3 * s, ey - 3 * s, 2.5 * s, 2.5 * s, C(CREAM))
    # mouth line
    d.line([P(rx + 90, hy + 6), P(rx + 30, hy + 14)], fill=C(BLOT), width=max(1, int(3 * s)))
    return (ex, ey)


def jet(d, ex, ey, t0, t, face=1, vx=520, vy=560, g=900, a=1.0, n=26, sc=1.0, life=1.1):
    """stylised stream of droplets from the eye"""
    if t < t0 or a <= 0: return
    for k in range(n):
        age = (t - t0) - k * 0.035
        if age < 0 or age > life: continue
        x = ex + face * vx * age * sc
        y = ey - vy * age * sc + g * age * age * sc
        r = (9 - 5 * age / life) * sc
        E(d, x, y, r, r, A(BLOOD, a * (1 - 0.6 * age / life)))


# ---------- other figures ----------
def canid(d, cx, cy, s, col, face=-1):
    """side-view canid silhouette facing `face`; (cx, cy) = ground under the body"""
    def P(x, y): return (cx + face * x * s, cy + y * s)
    # tail
    d.polygon([P(-140, -170), P(-250, -120), P(-270, -80), P(-230, -100), P(-130, -140)], fill=col)
    # legs
    for lx in (-110, -80, 90, 120):
        d.line([P(lx, -140), P(lx + 6, 0)], fill=col, width=max(2, int(18 * s)))
    bx, by = P(0, -165); E(d, bx, by, 160 * s, 52 * s, col)
    # neck + head
    d.polygon([P(110, -200), P(180, -270), P(215, -250), P(160, -150)], fill=col)
    hx, hy = P(200, -262); E(d, hx, hy, 46 * s, 36 * s, col)
    d.polygon([P(220, -284), P(310, -252), P(305, -236), P(220, -232)], fill=col)
    d.polygon([P(175, -290), P(190, -350), P(215, -292)], fill=col)


@functools.lru_cache(None)
def canid_head(kind, size=300):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size / 300
    col = {'dog': (176, 140, 100), 'coyote': COY, 'fox': (206, 112, 52)}[kind]
    ear = {'dog': 44, 'coyote': 70, 'fox': 80}[kind]
    snout = {'dog': 95, 'coyote': 120, 'fox': 130}[kind]

    def P(x, y): return (150 * s + x * s, 160 * s + y * s)
    E(d, *P(0, 0), 70 * s, 62 * s, A(col, 1))
    if kind == 'dog':
        d.ellipse((P(-74, -60)[0], P(-74, -60)[1], P(-40, 40)[0], P(-40, 40)[1]), fill=A(mix(col, INK, 0.35), 1))
    else:
        d.polygon([P(-55, -35), P(-40, -35 - ear), P(-10, -55)], fill=A(col, 1))
        d.polygon([P(-20, -55), P(5, -50 - ear), P(25, -50)], fill=A(mix(col, INK, 0.15), 1))
    d.polygon([P(30, -30), P(30 + snout, 8), P(30 + snout - 6, 26), P(30, 40)], fill=A(col, 1))
    E(d, *P(30 + snout - 6, 12), 11 * s, 9 * s, A(INK, 1))
    if kind == 'fox':
        d.polygon([P(20, 20), P(30 + snout - 10, 24), P(30, 44)], fill=A(CREAM, 1))
    E(d, *P(18, -18), 8 * s, 8 * s, A(INK, 1))
    return im


def ant(d, x, y, s, col, step=0.0):
    for k, (ox, r) in enumerate(((-16, 8), (0, 6), (16, 9))):
        E(d, x + ox * s, y, r * s, (r - 1) * s, col)
    for k in (-1, 0, 1):
        sw = math.sin(step * 6.28 + k) * 4
        d.line([(x + k * 5 * s, y), (x + (k * 8 + sw) * s, y - 12 * s)], fill=col, width=max(1, int(2 * s)))
        d.line([(x + k * 5 * s, y), (x + (k * 8 - sw) * s, y + 12 * s)], fill=col, width=max(1, int(2 * s)))
    d.line([(x + 22 * s, y - 4 * s), (x + 32 * s, y - 14 * s)], fill=col, width=max(1, int(2 * s)))


def hawk(d, x, y, s, col, flap=0.0):
    f = 1 - 0.3 * flap
    pts = [(0, -40), (14, -20), (150, -30 * f), (210, -10 * f), (130, 10), (30, 18), (22, 60), (0, 74),
           (-22, 60), (-30, 18), (-130, 10), (-210, -10 * f), (-150, -30 * f), (-14, -20)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=col)


def chip(text, col, size=40, fg=INK):
    b = timg(text, 'cardob', size, fg, track=3, shadow=False)
    pad = int(size * 0.25)
    w = b.width - 2 * pad + 44; h = int(size * 1.55)
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((4, 4, 4 + w, 4 + h), radius=h // 2, fill=col + (255,))
    im.alpha_composite(b, (4 + 22 - pad, 4 + (h - b.height) // 2 + 2))
    return im


def cross(d, x, y, r, a, w=12):
    q = clamp(a)
    if q <= 0: return
    d.line([(x - r, y - r), (x - r + 2 * r * min(1, q * 2), y - r + 2 * r * min(1, q * 2))], fill=A(RED, 1), width=w)
    if q > 0.5:
        u = (q - 0.5) * 2
        d.line([(x + r, y - r), (x + r - 2 * r * u, y - r + 2 * r * u)], fill=A(RED, 1), width=w)


def ground(d, y, a=1.0, x0=90, x1=990):
    d.rectangle((x0, y, x1, y + 14), fill=A(GROUND, a))
    rnd = random.Random(5)
    for k in range(26):
        px = rnd.uniform(x0 + 10, x1 - 10)
        E(d, px, y + rnd.uniform(18, 60), rnd.uniform(4, 9), rnd.uniform(3, 6), A(SAND2, 0.5 * a))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.0 "This lizard can shoot blood out of its eyes." 0.2-2.9 (blood 1.4)
    pop(L, fit('THIS LIZARD', 'anton', 150, CREAM), CX, 400, t, -0.5, 0.35)
    wobble(L, 'SHOOTS BLOOD', 'anton', 140, RED, CX, 580, t, G, 1.3)
    pop(L, fit('OUT OF ITS EYES.', 'anton', 120, CREAM), CX, 745, t, 1.85)
    ground(d, 1330)
    ex, ey = lizard(d, 400, 1330, 1.3, 1, face=1, blink=1.0 if 1.25 < t < 1.38 else 0.0)
    jet(d, ex, ey, 1.42, t, vx=520, vy=560, g=700, n=34)
    if t > 1.4:
        q = p(t, 1.4, 0.25)
        for k in range(8):
            ang = k * 0.785
            r0 = 30 + 40 * q
            d.line([(ex + math.cos(ang) * r0 * 0.6, ey + math.sin(ang) * r0 * 0.6),
                    (ex + math.cos(ang) * r0, ey + math.sin(ang) * r0)], fill=A(GOLD, 1 - q), width=4)


def desert(d, y0, a):
    # mesas + saguaros + sun, a horizontal panorama strip
    E(d, 830, y0 - 150, 60, 60, A((222, 150, 80), 0.5 * a))
    d.polygon([(90, y0), (90, y0 - 90), (170, y0 - 100), (210, y0 - 160), (360, y0 - 160), (390, y0 - 100),
               (520, y0 - 95), (560, y0 - 130), (690, y0 - 130), (720, y0 - 80), (990, y0 - 70), (990, y0)],
              fill=A((86, 60, 40), a))
    for sx, sh in ((250, 120), (640, 95), (900, 140)):
        d.rounded_rectangle((sx - 12, y0 - sh, sx + 12, y0), radius=12, fill=A((70, 96, 60), a))
        d.rounded_rectangle((sx - 44, y0 - sh * 0.7, sx - 26, y0 - sh * 0.35), radius=9, fill=A((70, 96, 60), a))
        d.line([(sx - 35, y0 - sh * 0.38), (sx - 10, y0 - sh * 0.38)], fill=A((70, 96, 60), a), width=16)
        d.rounded_rectangle((sx + 26, y0 - sh * 0.8, sx + 44, y0 - sh * 0.5), radius=9, fill=A((70, 96, 60), a))
        d.line([(sx + 10, y0 - sh * 0.52), (sx + 35, y0 - sh * 0.52)], fill=A((70, 96, 60), a), width=16)
    d.rectangle((90, y0, 990, y0 + 120), fill=A(GROUND, a))


def s2(L, d, t, G, T):  # 3.0-10.75 "It's the horned lizard" 0.1-1.5 / "a spiky little reptile" 1.8-3.2 / "from the deserts and dry plains of North America" 3.2-5.7 / "about the size of your hand" 6.0-7.5
    # field-guide card
    q = eo(p(t, 0.0, 0.4))
    if q > 0:
        y0 = 290
        d.rounded_rectangle((120, y0, 920, y0 + 560), radius=26, fill=A((34, 25, 18), 0.92 * q), outline=A(GOLD, 0.7 * q), width=3)
        d.rectangle((120, y0 + 60, 920, y0 + 62), fill=A(GOLD, 0.3 * q))
    rise(L, timg('FIELD GUIDE  ·  REPTILES', 'cardob', 34, GOLD, track=5), CX, 322, t, 0.05, 0.4)
    pop(L, timg('HORNED LIZARD', 'anton', 118, CREAM), CX, 430, t, 0.15)
    rise(L, timg('genus Phrynosoma', 'cardoi', 48, GOLD), CX, 525, t, 0.6, 0.4)
    chips = [('SPIKY', RED, 1.8, 330, 640), ('REPTILE', GOLD, 2.4, 650, 640),
             ('DESERTS + DRY PLAINS', GOLD, 3.5, CX, 730), ('NORTH AMERICA', CREAM, 4.8, CX, 810)]
    for txt, col, st, x, y in chips:
        pop(L, chip(txt, col), x, y, t, st)
    # panorama + walking lizard
    qa = eo(p(t, 0.3, 0.5))
    desert(d, 1230, qa)
    wx = lerp(260, 560, eio(p(t, 0.5, 5.5)))
    step = math.sin(G * 8) * 3
    lizard(d, wx, 1236 + step * 0.2, 0.72, qa, face=1)
    # size bracket "about the size of your hand"
    qb = eo(p(t, 6.0, 0.5))
    if qb > 0:
        x0, x1 = wx - 0.72 * 300, wx + 0.72 * 235
        yb = 1390
        d.line([(x0, yb), (x0 + (x1 - x0) * qb, yb)], fill=A(GOLD, 1), width=4)
        d.line([(x0, yb - 16), (x0, yb + 16)], fill=A(GOLD, 1), width=4)
        if qb > 0.95: d.line([(x1, yb - 16), (x1, yb + 16)], fill=A(GOLD, 1), width=4)
    rise(L, timg('≈ the size of your hand', 'cardoi', 56, CREAM), CX, 1460, t, 6.1, 0.45)


def s3(L, d, t, G, T):  # 10.75-16.05 "When a coyote or a fox attacks," 0.25-2.65 / "the lizard squeezes the veins in its head." 2.85-5.05
    sw = eio(p(t, 2.6, 0.45))
    if sw < 1:
        a = 1 - sw
        rise(L, timg('When a coyote or fox…', 'cardoi', 66, CREAM), CX, 340, t, 0.1, 0.4)
        pop(L, timg('ATTACKS', 'anton', 150, RED), CX, 490, t, 1.9)
        ground(d, 1300, a)
        cxp = lerp(1150, 720, eo(p(t, 0.2, 1.6)))
        canid(d, cxp, 1300, 1.05, A(COY, a), face=-1)
        lizard(d, 250, 1300, 0.8, a, face=1)
        if t > 1.9:
            for k in range(3):
                u = ((t - 1.9) * 1.6 + k / 3) % 1
                r = 40 + 160 * u
                d.ellipse((370 - r, 1180 - r, 370 + r, 1180 + r), outline=A(RED, a * (1 - u)), width=5)
    if sw > 0:
        a = sw
        pop(L, timg('SQUEEZE', 'anton', 150, CREAM), CX, 400, t, 2.85)
        rise(L, timg('the veins in its head', 'cardoi', 60, GOLD), CX, 540, t, 3.3, 0.4)
        # zoomed head (big lizard, only head in frame) with X-ray veins
        hx = 160
        ex, ey = lizard(d, hx, 1250, 2.4, a * 0.55, face=1)
        # veins: from eye area back to the neck (left)
        for k, off in enumerate((-30, 30)):
            pts = []
            for i in range(30):
                u = i / 29
                x = lerp(ex - 30, 120, u)
                y = ey + off * (0.4 + 0.6 * u) + 26 * math.sin(u * 5 + k) + 110 * u
                pts.append((x, y))
            d.line(pts, fill=A(VEIN, a), width=16)
            # flowing blood dots towards the eye
            for j in range(6):
                u = ((t * 0.5 + j / 6) % 1)
                i = int((1 - u) * 29)
                px, py = pts[i]
                E(d, px, py, 6, 6, A(BLOOD, a))
        # clamp jaws closing over both veins near x=300
        qc = eo(p(t, 3.4, 0.6))
        cxl = 450
        ytop = lerp(ey - 160, ey + 2, qc); ybot = lerp(ey + 260, ey + 92, qc)
        for yy in (ytop, ybot):
            d.rounded_rectangle((cxl - 70, yy - 22, cxl + 70, yy + 22), radius=10, fill=A(GOLD, a), outline=A(INK, a), width=3)
        d.line([(cxl, ytop - 22), (cxl, ytop - 120)], fill=A(GOLD, a), width=10)
        d.line([(cxl, ybot + 22), (cxl, ybot + 120)], fill=A(GOLD, a), width=10)


def s4(L, d, t, G, T):  # 16.05-20.65 "Pressure builds" 0.25-1.35 / "until tiny vessels around its eyes" 1.55-3.75 / "burst." 3.75-4.35
    pop(L, timg('PRESSURE BUILDS', 'anton', 130, CREAM), CX, 380, t, 0.2)
    # gauge
    gx, gy, gr = CX, 860, 230
    d.pieslice((gx - gr, gy - gr, gx + gr, gy + gr), 180, 360, fill=A((40, 30, 22), 1))
    d.arc((gx - gr, gy - gr, gx + gr, gy + gr), 180, 300, fill=A(GOLD, 0.8), width=14)
    d.arc((gx - gr, gy - gr, gx + gr, gy + gr), 300, 360, fill=A(RED, 1), width=14)
    for k in range(11):
        ang = math.pi + k * math.pi / 10
        d.line([(gx + math.cos(ang) * (gr - 30), gy + math.sin(ang) * (gr - 30)),
                (gx + math.cos(ang) * (gr - 60), gy + math.sin(ang) * (gr - 60))], fill=A(CREAM, 0.8), width=4)
    q = eio(p(t, 0.3, 3.4))
    shake = math.sin(t * 60) * 0.03 * q if q > 0.7 else 0
    ang = math.pi + (0.06 + 0.9 * q + shake) * math.pi
    d.line([(gx, gy), (gx + math.cos(ang) * (gr - 50), gy + math.sin(ang) * (gr - 50))], fill=A(RED, 1), width=10)
    E(d, gx, gy, 22, 22, A(CREAM, 1))
    # vessel balloon under the gauge
    vy = 1090
    burst = p(t, 3.75, 0.5)
    if burst <= 0:
        sw = 1 + 1.4 * q + 0.08 * math.sin(t * 30) * q
        d.line([(180, vy), (860, vy)], fill=A(BLOOD, 0.9), width=26)
        E(d, CX, vy, 70 * sw, 36 * sw, A(BLOOD, 1))
        E(d, CX - 20 * sw, vy - 12 * sw, 18 * sw, 8 * sw, A((240, 120, 110), 0.7))
    else:
        d.line([(180, vy), (CX - 60, vy)], fill=A(BLOOD, 0.9), width=26)
        d.line([(CX + 60, vy), (860, vy)], fill=A(BLOOD, 0.9), width=26)
        for k in range(14):
            a_ = k * 2 * math.pi / 14
            r0 = 60 + 260 * eo(burst)
            E(d, CX + math.cos(a_) * r0, vy + math.sin(a_) * r0 * 0.7, 12 * (1 - burst * 0.5), 12 * (1 - burst * 0.5), A(BLOOD, 1 - burst * 0.6))
    rise(L, block('until tiny vessels around its eyes…', 'cardoi', 58, CREAM, 780), CX, 1300, t, 1.6, 0.45)
    pop(L, timg('BURST.', 'anton', 150, RED), CX, 1450, t, 3.8, 0.35)


def s5(L, d, t, G, T):  # 20.65-25.7 "A jet of blood shoots out," 0.25-2.15 / "reportedly as far as five feet." 2.45-4.75
    pop(L, timg('A JET OF BLOOD', 'anton', 130, CREAM), CX, 380, t, 0.25)
    gy = 1300
    ground(d, gy)
    ex, ey = lizard(d, 230, gy, 0.75, 1, face=1)
    # axis 0..5 ft from the eye
    x0, x1 = ex, 900
    ya = 1420
    qa = eo(p(t, 2.3, 0.6))
    if qa > 0:
        d.line([(x0, ya), (x0 + (x1 - x0) * qa, ya)], fill=A(GOLD, 1), width=4)
        for k in range(6):
            xx = x0 + (x1 - x0) * k / 5
            if xx <= x0 + (x1 - x0) * qa + 1:
                d.line([(xx, ya - 14), (xx, ya + 14)], fill=A(GOLD, 1), width=4)
                place(L, timg(f'{k}', 'cardob', 34, CREAM), xx, ya + 44, a=1)
        place(L, timg('FT', 'cardob', 30, GOLD), x1 + 50, ya + 44, a=qa)
    # trajectory: dotted arc to x1 landing on ground
    span = x1 - ex
    def arc(u): return (ex + span * u, ey - 330 * 4 * u * (1 - u) + (gy - ey) * u * u)
    q = eo(p(t, 0.5, 1.2))
    for k in range(40):
        u = k / 39
        if u > q: break
        x, y = arc(u)
        E(d, x, y, 4, 4, A(CREAM, 0.45))
    # travelling droplets along the arc
    for k in range(10):
        u = (t - 0.5) * 0.9 - k * 0.05
        if 0 < u < 1:
            x, y = arc(u)
            r = 11 - k * 0.6
            E(d, x, y, r, r, A(BLOOD, 1))
    pop(L, timg('UP TO ~5 FT', 'anton', 120, RED), CX, 560, t, 3.9)
    rise(L, timg('(about 1.5 m), reportedly', 'cardoi', 50, GOLD), CX, 680, t, 4.1, 0.4)


def taste_card(L, d, kind, label, y, t, st):
    q = eo(p(t, st, 0.45))
    if q <= 0: return
    x0 = 130 + (1 - q) * 300
    d.rounded_rectangle((x0, y - 110, x0 + 790, y + 110), radius=22, fill=A((34, 25, 18), 0.92 * q), outline=A(GOLD, 0.6 * q), width=3)
    place(L, canid_head(kind, 220), x0 + 120, y, a=q)
    place(L, timg(label, 'anton', 72, CREAM), x0 + 360, y - 45, a=q)
    # taste meter
    m = eio(p(t, st + 0.4, 0.8))
    bx0, bx1, by_ = x0 + 260, x0 + 740, y + 40
    d.rounded_rectangle((bx0, by_ - 16, bx1, by_ + 16), radius=16, fill=A((60, 46, 34), q))
    w = (bx1 - bx0) * (1 - 0.88 * m)
    d.rounded_rectangle((bx0, by_ - 16, bx0 + w, by_ + 16), radius=16, fill=A(mix(GREEN, RED, m), q))
    if m >= 1:
        place(L, chip('YUCK', RED, 34, CREAM), x0 + 650, y - 45, a=1, s=1 + 0.15 * max(0, 1 - (t - st - 1.2) * 5))


def s6(L, d, t, G, T):  # 25.7-30.5 "and that blood tastes awful" 0.2-2.0 / "to dogs," 2.2-2.8 / "coyotes," 2.9-3.5 / "and foxes." 3.5-4.3
    rise(L, timg('…and that blood', 'cardoi', 64, CREAM), CX, 330, t, 0.15, 0.4)
    pop(L, timg('TASTES AWFUL', 'anton', 140, RED), CX, 470, t, 1.4)
    taste_card(L, d, 'dog', 'DOGS', 730, t, 2.15)
    taste_card(L, d, 'coyote', 'COYOTES', 990, t, 2.85)
    taste_card(L, d, 'fox', 'FOXES', 1250, t, 3.45)


def s7(L, d, t, G, T):  # 30.5-35.65 "They shake their heads," 0.5-1.7 / "foam at the mouth," 2.3-3.2 / "and often lose interest." 3.7-4.9
    pop(L, timg('HEAD SHAKE', 'anton', 120, CREAM), CX, 360, t, 0.55)
    pop(L, timg('FOAMING', 'anton', 100, GOLD), CX, 490, t, 2.3)
    hx, hy = 560, 960
    shake = math.sin(t * 22) * 16 * clamp(p(t, 0.5, 0.2)) * (1 - 0.7 * p(t, 3.6, 0.6))
    im = canid_head('coyote', 520).rotate(shake, resample=Image.BICUBIC, center=(260, 280))
    leave = eio(p(t, 3.9, 1.0))
    place(L, im, hx + 480 * leave, hy, a=1 - leave * 0.8)
    # foam bubbles at the mouth
    if t > 2.2:
        rnd = random.Random(4)
        for k in range(18):
            ph = rnd.random()
            u = ((t - 2.2) * 0.7 + ph) % 1
            bx = hx + 480 * leave + 170 + rnd.uniform(-30, 50) + u * 30
            by = hy + 40 + u * 140
            r = rnd.uniform(6, 14)
            d.ellipse((bx - r, by - r, bx + r, by + r), outline=A(CREAM, 1 - u), width=3)
    # thought bubble with lizard crossed out
    qb = eo(p(t, 3.7, 0.4))
    if qb > 0:
        bx, by = 330, 1300
        E(d, bx, by, 190 * qb, 110 * qb, A((240, 232, 212), 0.95))
        E(d, 560, 1160, 22 * qb, 22 * qb, A((240, 232, 212), 0.95))
        E(d, 500, 1215, 32 * qb, 32 * qb, A((240, 232, 212), 0.95))
        lizard(d, bx - 10, by + 40, 0.42, qb, face=1, sil=A(DIM, qb))
        cross(d, bx, by, 80, p(t, 4.1, 0.4), w=14)
    rise(L, timg('…and often lose interest.', 'cardoi', 58, CREAM), CX, 1490, t, 3.8, 0.4)


def s8(L, d, t, G, T):  # 35.65-44.2 "Scientists think the secret may come from its diet." 0.25-3.05 / "Harvester ants," 3.85-4.95 / "seventy or more a day," 5.35-6.85 / "packed with venom." 7.15-8.15
    rise(L, timg('The secret may be…', 'cardoi', 62, CREAM), CX, 330, t, 0.2, 0.4)
    pop(L, timg('ITS DIET', 'anton', 150, GOLD), CX, 470, t, 2.3)
    gy = 1000
    d.line([(100, gy + 30), (980, gy + 30)], fill=A(SAND2, 0.6), width=4)
    ex, ey = lizard(d, 280, gy + 30, 0.7, 1, face=1)
    # ant conveyor marching from the right into the mouth
    qa = clamp(p(t, 3.8, 0.4))
    mouth_x = ex + 40
    if qa > 0:
        for k in range(14):
            x = mouth_x + ((k * 62 - (t - 3.8) * 140) % 868)
            if x < mouth_x + 8: continue
            ant(d, x, gy + 12, 1.0, A((176, 60, 40), qa * clamp((x - mouth_x) / 40)), step=t * 2 + k * 0.3)
    pop(L, timg('HARVESTER ANTS', 'anton', 96, CREAM), CX, 650, t, 3.85)
    # counter
    qc = p(t, 5.35, 1.4)
    if qc > 0:
        n = int(70 * eio(qc))
        txt = f'{n}+' if qc >= 1 else f'{n}'
        place(L, timg(txt, 'anton', 170, RED), CX - 120, 1210, a=clamp(qc * 4))
        place(L, timg('ants a day', 'cardoi', 56, CREAM), CX + 160, 1230, a=clamp(qc * 4))
    # venom chain
    q1, q2, q3 = (eo(p(t, 7.1 + k * 0.3, 0.35)) for k in range(3))
    y = 1420
    if q1 > 0: place(L, chip('ANT VENOM', (170, 120, 200), 36, CREAM), 280, y, a=q1)
    if q2 > 0: place(L, timg('→ ? →', 'anton', 70, GOLD), CX + 10, y, a=q2)
    if q3 > 0: place(L, chip('FOUL BLOOD', BLOOD, 36, CREAM), 770, y, a=q3)


def s9(L, d, t, G, T):  # 44.2-47.15 "But the trick barely works on birds." 0.4-2.8
    rise(L, timg('But on birds…', 'cardoi', 66, CREAM), CX, 340, t, 0.35, 0.4)
    pop(L, timg('BARELY WORKS', 'anton', 140, RED), CX, 490, t, 1.25)
    gy = 1340
    ground(d, gy)
    # hawk swoops across the top, its shadow on the ground
    u = eio(p(t, 0.2, 2.6))
    hx = lerp(1150, -100, u); hy = 800 + 120 * math.sin(math.pi * u)
    hawk(d, hx, hy, 1.0, A((182, 154, 114), 1), flap=0.5 + 0.5 * math.sin(t * 9))
    E(d, hx, gy + 20, 150, 14, A((0, 0, 0), 0.35))
    ex, ey = lizard(d, 420, gy, 0.8, 1, face=1)
    # short jet that falls short
    jet(d, ex, ey, 1.0, t, vx=300, vy=380, g=1400, n=14, life=0.5, sc=1.0)
    cross(d, 760, 1120, 60, p(t, 1.7, 0.4), w=14)


@functools.lru_cache(None)
def pebbles():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(9)
    d.rectangle((100, 1000, 980, 1420), fill=A((150, 120, 86), 1))
    for k in range(520):
        x = rnd.uniform(110, 970); y = rnd.uniform(1010, 1410)
        r = rnd.uniform(5, 18)
        c = rnd.choice([SAND, SAND2, BLOT, BELLYL, (130, 100, 70)])
        E(d, x, y, r, r * rnd.uniform(0.6, 1), A(c, 0.85))
    return im


def s10(L, d, t, G, T):  # 47.15-52.7 "Against them, it relies on camouflage" 0.15-2.35 / "or puffs up to nearly twice its size." 2.55-5.15
    sw = eio(p(t, 2.4, 0.4))
    if sw < 1:
        a = 1 - sw
        pop(L, timg('CAMOUFLAGE', 'anton', 140, CREAM), CX, 400, t, 1.3)
        place(L, pebbles(), W / 2, H / 2, a=a)
        camo = eio(p(t, 0.6, 1.4))
        lizard(d, 560, 1300, 0.9, a, face=1, camo=camo)
        if camo > 0.4:
            d.ellipse((560 - 220, 1120, 560 + 300, 1360), outline=A(GOLD, (camo - 0.4) * a), width=4)
            place(L, timg('?', 'anton', 90, GOLD), 880, 1090, a=(camo - 0.4) * a)
    if sw > 0:
        a = sw
        pop(L, timg('PUFFS UP', 'anton', 140, CREAM), CX, 400, t, 2.6)
        gy = 1300
        ground(d, gy, a)
        pf = eio(p(t, 3.0, 1.4))
        # ghost outline of normal size
        lizard(d, 470, gy, 1.0, a * 0.5 * pf, face=1, sil=A(DIM, 0.45 * a * pf))
        lizard(d, 470, gy, 1.0 + 0.35 * pf, a, face=1, puff=pf)
        pop(L, chip('≈ 2× SIZE', RED, 54, CREAM), CX, 640, t, 3.9)
        rise(L, timg('nearly twice its size', 'cardoi', 56, GOLD), CX, 760, t, 4.0, 0.4)


def s11(L, d, t, G, T):  # 52.7-57.4 "Follow" 0.4-0.7 / "for a fact that sounds made up" 0.7-2.5 / "every day" 3.2-4.0
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 400, t, 0.35)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 575, t, 0.7, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 735, t, 3.15)
    ground(d, 1330)
    blink = 1.0 if (t % 1.9) < 0.12 else 0.0
    ex, ey = lizard(d, 400, 1330, 1.15, eo(p(t, 0.1, 0.5)), face=1, blink=blink)
    jet(d, ex, ey, 2.6, t, vx=420, vy=420, g=700, n=10, life=0.8, sc=0.8)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
CUTS = [0.0, 3.0, 10.75, 16.05, 20.65, 25.7, 30.5, 35.65, 44.2, 47.15, 52.7, 57.4]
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
