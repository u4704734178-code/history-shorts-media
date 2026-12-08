"""Wood frog freezes solid (23:00 slot, 2026-12-08, animal-facts channel).
Devices: shape-drawn wood frog (dark eye mask) sealed in a translucent ice block that cracks and shatters,
stylised North America map with the range filling in dot by dot and an Alaska pin, soil cross-section with falling
leaves piling up and frost creeping down, frog silhouette used as a container filling with ice to the 2/3 line,
giant eye close-up whose iris frosts white, two-channel vital-signs monitor (breath + heartbeat) that flatlines,
X-ray frog with a pumping liver sending sugar particles to the limbs, magnifier on packed cells with sugar inside
and ice crystals growing only in the gaps (around ✓ / inside ✗ rows), 12-month ring filling Oct→Apr + horizontal
thermometer sliding to -18 °C, rising spring sun with melting drips, inside-out thaw (warm core expanding through a
frosted frog) with numbered HEART / BRAIN / LEGS chips and a restarting heartbeat trace, hops across to a pond.
Usage: python3 ep_2026_12_08_wood_frog.py stills g1 g2 ... | scene i
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-08-2300')
os.makedirs(R.HERE, exist_ok=True)

FROG = (178, 128, 82)
FROG2 = (132, 90, 56)
MASK = (58, 38, 26)
BELLY = (226, 204, 168)
IRIS = (214, 168, 74)
ICE = (198, 226, 242)
ICE2 = (150, 196, 224)
LIVER = (150, 44, 40)
SUGAR = (246, 240, 226)
SOIL = (70, 48, 32)
SOIL2 = (52, 36, 24)
LEAF = [(196, 96, 44), (170, 70, 36), (214, 150, 60), (140, 84, 40)]
WATER = (96, 160, 196)
GREEN = (120, 196, 120)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)
def lerp(a, b, q): return a + (b - a) * q
def mix(c1, c2, q): return tuple(int(lerp(a, b, clamp(q))) for a, b in zip(c1, c2))
def E(d, cx, cy, rx, ry, col): d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)


# ---------- frog ----------
def frog(d, cx, cy, s, a, frost=0.0, eyew=0.0, kick=0.0, sil=None, blink=0.0):
    """front-view seated wood frog; (cx, cy) = bottom centre"""
    if a <= 0: return
    f = frost * 0.75

    def C(c):
        if sil is not None: return sil
        return A(mix(c, ICE, f), a)

    def P(x, y): return (cx + x * s, cy + y * s)
    # hind legs (thighs + feet), kick stretches them down and out
    for sg in (-1, 1):
        tx, ty = P(sg * (118 + 30 * kick), -70 + 40 * kick)
        E(d, tx, ty, 92 * s, (58 + 20 * kick) * s, C(FROG2))
        fx, fy = P(sg * (178 + 60 * kick), -10 + 70 * kick)
        E(d, fx, fy, 72 * s, 16 * s, C(FROG2))
        for k in range(3):
            tx2, ty2 = P(sg * (220 + 60 * kick + 22 * k), -14 + 70 * kick + 8 * k)
            E(d, tx2, ty2, 13 * s, 9 * s, C(FROG2))
    # body + belly
    bx, by = P(0, -125); E(d, bx, by, 142 * s, 118 * s, C(FROG))
    bx, by = P(0, -92); E(d, bx, by, 92 * s, 74 * s, C(BELLY))
    # arms
    for sg in (-1, 1):
        d.line([P(sg * 72, -120), P(sg * 86, -14)], fill=C(FROG2), width=max(2, int(24 * s)))
        hx, hy = P(sg * 92, -10); E(d, hx, hy, 30 * s, 12 * s, C(FROG2))
    # head
    hx, hy = P(0, -222); E(d, hx, hy, 128 * s, 82 * s, C(FROG))
    # wood-frog mask
    for sg in (-1, 1):
        mx, my = P(sg * 98, -226); E(d, mx, my, 48 * s, 26 * s, C(MASK))
    # eyes
    for sg in (-1, 1):
        ex, ey = P(sg * 68, -276)
        E(d, ex, ey, 40 * s, 38 * s, C(FROG))
        if sil is not None:
            continue
        E(d, ex, ey, 27 * s, 27 * s, C(mix(IRIS, (232, 240, 246), eyew)))
        if blink < 0.5:
            E(d, ex, ey, 15 * s, 8 * s, A(mix(INK, (196, 210, 222), eyew), a))
            E(d, ex - 8 * s, ey - 10 * s, 5 * s, 5 * s, A(CREAM, a * 0.8))
        else:
            d.line([(ex - 26 * s, ey), (ex + 26 * s, ey)], fill=C(MASK), width=max(2, int(6 * s)))
    if sil is None:
        x0, y0 = P(-82, -232); x1, y1 = P(82, -186)
        d.arc((x0, y0, x1, y1), 20, 160, fill=A(mix(MASK, ICE, f), a), width=max(2, int(5 * s)))
        for k, (ox, oy) in enumerate(((-60, -150), (50, -170), (-20, -60), (70, -95))):
            if k > 1: continue
            sx, sy = P(ox, oy); E(d, sx, sy, 16 * s, 9 * s, C(FROG2))


@functools.lru_cache(None)
def frog_mask(s, cx, cy):
    m = Image.new('L', (W, H), 0)
    frog(ImageDraw.Draw(m), cx, cy, s, 1, sil=255)
    return m


def frog_img(cx, cy, s, **kw):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    frog(ImageDraw.Draw(lay), cx, cy, s, 1, **kw)
    return lay


def ice_block(d, x0, y0, x1, y1, a, crack=0.0, rnd_seed=3):
    if a <= 0: return
    d.rounded_rectangle((x0, y0, x1, y1), radius=40, fill=A(ICE, 0.22 * a), outline=A(ICE, 0.85 * a), width=6)
    d.rounded_rectangle((x0 + 18, y0 + 18, x1 - 18, y1 - 18), radius=30, outline=A(CREAM, 0.25 * a), width=2)
    for k in range(3):
        xs = x0 + 60 + k * 40
        d.line([(xs, y0 + 40), (xs + 90, y0 + 40 + 130)], fill=A(CREAM, (0.45 - 0.12 * k) * a), width=8 - 2 * k)
    if crack > 0:
        rnd = random.Random(rnd_seed)
        cxm, cym = (x0 + x1) / 2 + 40, (y0 + y1) / 2 - 60
        for k in range(7):
            ang = k * 2 * math.pi / 7 + rnd.uniform(-0.3, 0.3)
            pts = [(cxm, cym)]
            L = 0
            for j in range(4):
                L += rnd.uniform(35, 58) * crack
                aa = ang + rnd.uniform(-0.35, 0.35)
                pts.append((cxm + math.cos(aa) * L, cym + math.sin(aa) * L))
            d.line(pts, fill=A(CREAM, a * 0.95), width=4)


def flake(d, x, y, r, a, col=ICE, w=3):
    if a <= 0 or r <= 0: return
    for k in range(3):
        ang = k * math.pi / 3
        dx, dy = math.cos(ang) * r, math.sin(ang) * r
        d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=A(col, a), width=w)
        for sg in (-1, 1):
            bx, by = x + dx * 0.55 * sg, y + dy * 0.55 * sg
            for s2 in (-1, 1):
                aa = ang + s2 * 0.6
                d.line([(bx, by), (bx + math.cos(aa) * r * 0.3 * sg, by + math.sin(aa) * r * 0.3 * sg)], fill=A(col, a), width=max(1, w - 1))


SNOW = [(random.Random(i).uniform(70, 1010), random.Random(i + 50).uniform(0, H), random.Random(i + 9).uniform(30, 70),
         random.Random(i + 3).uniform(0, 6.28), random.Random(i + 4).uniform(6, 14)) for i in range(45)]


def snow(d, G, a):
    if a <= 0: return
    for x0, y0, sp, ph, r in SNOW:
        y = (y0 + sp * G) % H
        x = x0 + 18 * math.sin(G * 0.8 + ph)
        if 70 < y < H - 70:
            flake(d, x, y, r, a * 0.45, CREAM, 2)


def heart(d, x, y, r, col):
    d.ellipse((x - r, y - r * 0.9, x, y + r * 0.1), fill=col)
    d.ellipse((x, y - r * 0.9, x + r, y + r * 0.1), fill=col)
    d.polygon([(x - r * 0.97, y - r * 0.25), (x + r * 0.97, y - r * 0.25), (x, y + r * 0.95)], fill=col)


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-5.3 "This frog freezes solid every winter." 0.1-2.4 / "In spring, it comes back to life." 2.8-5.2
    snow(d, G, clamp(1 - p(t, 4.2, 0.6)))
    pop(L, timg('THIS FROG', 'anton', 120, CREAM), CX, 330, t, 0.1)
    pop(L, timg('FREEZES SOLID', 'anton', 150, ICE), CX, 485, t, 0.7)
    rise(L, timg('every winter…', 'cardoi', 64, GOLD), CX, 625, t, 1.6, 0.4)
    thaw = eo(p(t, 4.15, 0.6))
    frog(d, CX, 1250, 0.95, 1, frost=1 - thaw, eyew=1 - thaw, kick=0.25 * math.sin(math.pi * p(t, 4.4, 0.6)))
    crack = eo(p(t, 3.0, 1.0))
    ia = 1 - p(t, 4.15, 0.12)
    if ia > 0:
        il = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ice_block(ImageDraw.Draw(il), CX - 260, 820, CX + 260, 1300, ia, crack)
        L.alpha_composite(il)
    if t > 4.15:  # shards
        q = p(t, 4.15, 1.0)
        rnd = random.Random(5)
        for k in range(16):
            ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(250, 600)
            x = CX + math.cos(ang) * sp * q; y = 1060 + math.sin(ang) * sp * q + 600 * q * q
            r = rnd.uniform(18, 40)
            rot = ang + q * 4
            pts = [(x + math.cos(rot + j * 2.1) * r, y + math.sin(rot + j * 2.1) * r) for j in range(3)]
            d.polygon(pts, fill=A(ICE, 0.8 * (1 - q)))
    if t > 4.4:
        hq = p(t, 4.4, 0.8)
        heart(d, CX + 210, 900 - 60 * hq, 34 * (0.7 + 0.3 * eback(clamp(hq * 2))), A(RED, 1 - max(0, hq - 0.6) / 0.4))
    rise(L, timg('In spring…', 'cardoi', 62, GOLD), CX, 1380, t, 2.75, 0.4)
    pop(L, timg('IT COMES BACK TO LIFE.', 'anton', 92, RED), CX, 1470, t, 3.85)


# North America (unit square) and wood-frog range (rough, stylised)
NA = [(0.02, 0.2), (0.1, 0.11), (0.22, 0.09), (0.3, 0.13), (0.4, 0.1), (0.5, 0.06), (0.6, 0.08), (0.7, 0.05),
      (0.79, 0.12), (0.8, 0.22), (0.73, 0.25), (0.72, 0.33), (0.79, 0.3), (0.87, 0.28), (0.96, 0.36), (0.89, 0.45),
      (0.83, 0.52), (0.79, 0.62), (0.74, 0.71), (0.77, 0.82), (0.7, 0.75), (0.6, 0.74), (0.55, 0.79), (0.52, 0.87),
      (0.47, 0.97), (0.41, 0.98), (0.35, 0.88), (0.28, 0.75), (0.22, 0.61), (0.2, 0.49), (0.14, 0.37), (0.08, 0.31),
      (0.02, 0.27)]
RANGE = [(0.0, 0.0), (1.0, 0.0), (1.0, 0.58), (0.8, 0.62), (0.72, 0.56), (0.6, 0.5), (0.45, 0.47), (0.3, 0.5),
         (0.22, 0.47), (0.0, 0.4)]
MX0, MY0, MW, MH = 140, 560, 780, 700


def mpt(u, v): return (MX0 + u * MW, MY0 + v * MH)


@functools.lru_cache(None)
def range_dots():
    m1 = Image.new('L', (W, H), 0); ImageDraw.Draw(m1).polygon([mpt(*q) for q in NA], fill=255)
    m2 = Image.new('L', (W, H), 0); ImageDraw.Draw(m2).polygon([mpt(*q) for q in RANGE], fill=255)
    dots = []
    for y in range(MY0 + 10, MY0 + MH, 22):
        for x in range(MX0 + 6 + (11 if (y // 22) % 2 else 0), MX0 + MW, 22):
            if m1.getpixel((x, y)) and m2.getpixel((x, y)):
                # hudson bay hole
                if ((x - mpt(0.66, 0.28)[0]) / 34) ** 2 + ((y - mpt(0.66, 0.28)[1]) / 40) ** 2 < 1: continue
                dots.append((x, y))
    return dots


def s2(L, d, t, G, T):  # 5.3-9.8 "It's the wood frog" 5.4-6.6 / "found across North America" 6.7-8.4 / "even in Alaska" 8.5-9.6
    pop(L, timg('THE WOOD FROG', 'anton', 130, CREAM), CX, 330, t, 0.2)
    rise(L, timg('Lithobates sylvaticus', 'cardoi', 46, GOLD), CX, 455, t, 0.5, 0.4)
    ma = eo(p(t, 0.9, 0.5))
    if ma > 0:
        d.polygon([mpt(*q) for q in NA], fill=A((60, 44, 30), ma), outline=A(GOLD, ma * 0.8))
        hx, hy = mpt(0.66, 0.28); E(d, hx, hy, 30, 36, A((34, 25, 18), ma))
    q = p(t, 1.4, 2.4)
    for x, y in range_dots():
        # reveal from south-east to north-west
        key = ((MX0 + MW - x) / MW * 0.6 + (MY0 + MH - y) / MH * 0.4)
        a = clamp((q * 1.25 - key) * 5)
        if a > 0:
            E(d, x, y, 6, 6, A(GOLD, a * 0.9))
    rise(L, timg('NORTH AMERICA', 'cardob', 40, CREAM, ), CX + 120, 1210, t, 1.5, 0.4)
    if t > 3.2:
        ax, ay = mpt(0.14, 0.2)
        pq = eback(p(t, 3.2, 0.4))
        pr = 24 * pq
        d.ellipse((ax - pr, ay - pr - 40 * pq, ax + pr, ay + pr - 40 * pq), fill=A(RED, 1))
        d.polygon([(ax - pr * 0.8, ay - 34 * pq), (ax + pr * 0.8, ay - 34 * pq), (ax, ay)], fill=A(RED, 1))
        ring = (t - 3.4) % 1.0
        if t > 3.4:
            d.ellipse((ax - 60 * ring, ay - 20 * ring, ax + 60 * ring, ay + 20 * ring), outline=A(RED, 1 - ring), width=3)
    pop(L, timg('EVEN ALASKA', 'anton', 92, RED), CX, 1400, t, 3.25)
    frog(d, 860, 1160, 0.32, eo(p(t, 0.3, 0.4)))


LEAVES = [(random.Random(i).uniform(170, 870), random.Random(i + 1).uniform(0, 1), random.Random(i + 2).uniform(0, 6.28),
           LEAF[i % 4], random.Random(i + 3).uniform(0.8, 1.3)) for i in range(26)]


def leaf(d, x, y, r, ang, col):
    pts = []
    for k in range(16):
        u = k / 15 * 2 * math.pi
        lx = math.cos(u) * r; ly = math.sin(u) * r * 0.45
        pts.append((x + lx * math.cos(ang) - ly * math.sin(ang), y + lx * math.sin(ang) + ly * math.cos(ang)))
    d.polygon(pts, fill=col)
    d.line([(x - math.cos(ang) * r, y - math.sin(ang) * r), (x + math.cos(ang) * r, y + math.sin(ang) * r)], fill=A(MASK, 0.7), width=2)


def s3(L, d, t, G, T):  # 9.8-14.0 "In autumn," 10.0-10.6 / "it hides under dead leaves" 10.9-12.5 / "and lets the ice in." 12.8-13.8
    rise(L, timg('AUTUMN', 'anton', 120, GOLD), CX, 330, t, 0.15, 0.4)
    gy = 1120
    d.rectangle((110, gy, 930, 1480), fill=A(SOIL, 1))
    for k, yy in enumerate((gy + 90, gy + 190, gy + 290)):
        d.line([(110, yy), (930, yy)], fill=A(SOIL2, 1), width=6)
    d.line([(110, gy), (930, gy)], fill=A(GOLD, 0.6), width=3)
    frost = eo(p(t, 3.0, 1.1))
    frog(d, CX, gy + 2, 0.55, 1, frost=frost)
    # leaves fall and pile up over the frog
    for i, (lx, ph, ang, col, sc) in enumerate(LEAVES):
        st = 0.9 + ph * 1.6
        q = p(t, st, 0.9)
        if q <= 0: continue
        tx = CX + (lx - CX) * 0.45
        ty = gy - 40 - (i % 7) * 26 - (60 if abs(tx - CX) < 90 else 0) * (i % 2)
        x = lerp(lx, tx, eio(q)) + 40 * math.sin(q * 6 + ang) * (1 - q)
        y = lerp(300 + ph * 250, ty, eio(q))
        leaf(d, x, y, 38 * sc, ang + q * 3, A(mix(col, ICE, frost * 0.5), 1))
    # frost creeping down from the top
    if t > 3.0:
        fq = eo(p(t, 3.0, 1.1))
        rnd = random.Random(9)
        for k in range(22):
            x = rnd.uniform(140, 900); y = rnd.uniform(gy - 260, gy + 300)
            if (y - (gy - 260)) / 560 < fq:
                flake(d, x, y, rnd.uniform(10, 22), 0.85, ICE, 3)
    rise(L, timg('hides under dead leaves…', 'cardoi', 60, CREAM), CX, 470, t, 1.05, 0.45)
    pop(L, timg('…AND LETS THE ICE IN.', 'anton', 92, ICE), CX, 600, t, 2.95)


def s4(L, d, t, G, T):  # 14.0-17.55 "Up to two-thirds of the water in its body" 14.2-16.3 / "turns to ice" 16.3-17.3
    pop(L, timg('UP TO 2/3', 'anton', 170, ICE), CX, 360, t, 0.2)
    rise(L, timg('of the water in its body', 'cardoi', 58, CREAM), CX, 520, t, 1.1, 0.4)
    s, fx, fy = 1.25, CX, 1330
    m = frog_mask(s, fx, fy)
    top, bot = fy - 330 * s, fy
    a = eo(p(t, 0.2, 0.4))
    water = Image.new('RGBA', (W, H), A(WATER, 0.55 * a))
    ice = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lvl = eio(p(t, 1.0, 2.0)) * (2 / 3)
    iy = bot - (bot - top) * lvl
    di = ImageDraw.Draw(ice)
    di.rectangle((0, iy, W, H), fill=A(ICE, 0.95 * a))
    rnd = random.Random(4)
    for k in range(40):
        x = rnd.uniform(fx - 300, fx + 300); y = rnd.uniform(top, bot)
        if y > iy:
            flake(di, x, y, rnd.uniform(10, 20), 0.9, ICE2, 3)
    water.alpha_composite(ice)
    clear = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    L.alpha_composite(Image.composite(water, clear, m))
    # 1/3 marks
    for k in (1, 2):
        yy = bot - (bot - top) * k / 3
        d.line([(fx + 330, yy), (fx + 380, yy)], fill=A(GOLD, a), width=4)
    d.line([(fx + 355, top), (fx + 355, bot)], fill=A(GOLD, a * 0.6), width=3)
    if lvl > 0:
        d.line([(fx - 360, iy), (fx + 330, iy)], fill=A(CREAM, 0.7), width=3)
    pop(L, timg('TURNS TO ICE', 'anton', 120, ICE), CX, 680, t, 2.3)


def s5(L, d, t, G, T):  # 17.55-21.6 "Its eyes go white." 17.8-19.0 / "No breathing," 19.3-20.2 / "no heartbeat." 20.4-21.4
    ex, ey = CX, 640
    w = eio(p(t, 0.5, 1.0))
    a = eo(p(t, 0.05, 0.4))
    E(d, ex, ey, 300, 170, A(MASK, a))
    E(d, ex - 20, ey - 20, 230, 220, A(mix(FROG, ICE, 0.4 + 0.4 * w), a))
    E(d, ex - 20, ey - 20, 165, 165, A(mix(IRIS, (234, 240, 246), w), a))
    rnd = random.Random(2)
    for k in range(28):
        ang = k / 28 * 2 * math.pi
        r0, r1 = 70, 160
        d.line([(ex - 20 + math.cos(ang) * r0, ey - 20 + math.sin(ang) * r0), (ex - 20 + math.cos(ang) * r1, ey - 20 + math.sin(ang) * r1)],
               fill=A(mix((160, 110, 40), (210, 222, 232), w), a * 0.6), width=4)
    E(d, ex - 20, ey - 20, 95, 50, A(mix(INK, (206, 216, 226), w), a))
    E(d, ex - 75, ey - 75, 26, 26, A(CREAM, a * 0.85))
    for k in range(10):
        flake(d, ex - 20 + math.cos(k * 0.63) * 250, ey - 20 + math.sin(k * 0.63) * 240, 18, w * 0.9, ICE, 3)
    pop(L, timg('EYES GO WHITE', 'anton', 92, ICE), CX, 930, t, 0.35)
    # vital signs monitor
    x0, x1, y0, y1 = 140, 900, 1030, 1470
    ma = eo(p(t, 1.2, 0.4))
    d.rounded_rectangle((x0, y0, x1, y1), radius=26, fill=A((16, 12, 9), 0.92 * ma), outline=A(GOLD, 0.7 * ma), width=4)
    for k in range(1, 8):
        xx = x0 + k * (x1 - x0) / 8
        d.line([(xx, y0 + 10), (xx, y1 - 10)], fill=A(DIM, 0.18 * ma), width=1)
    rows = [('BREATH', 1150, 1.75, 'breath'), ('HEART', 1355, 2.85, 'heart')]
    for lab, yc, tflat, kind in rows:
        place(L, timg(lab, 'cardob', 34, GOLD, track=4), x0 + 90, yc - 75, a=ma)
        pts = []
        for xx in range(x0 + 25, x1 - 25, 4):
            tau = t - (x1 - 25 - xx) / 340.0
            if tau > tflat:
                v = 0
            elif kind == 'breath':
                v = 34 * math.sin(tau * 2 * math.pi * 0.6)
            else:
                ph = (tau * 1.1) % 1
                v = (-75 if 0.1 < ph < 0.13 else (40 if 0.13 <= ph < 0.16 else (-14 * math.sin((ph - 0.3) / 0.15 * math.pi) if 0.3 < ph < 0.45 else 0)))
            pts.append((xx, yc + v))
        flat = t > tflat
        col = RED if flat else GOLD
        if ma > 0: d.line(pts, fill=A(col, ma), width=5)
    if t > 1.75: place(L, timg('NONE', 'anton', 58, RED), x1 - 110, 1075, a=eo(p(t, 1.75, 0.3)))
    if t > 2.85: place(L, timg('NONE', 'anton', 58, RED), x1 - 110, 1280, a=eo(p(t, 2.85, 0.3)))


def xray_frog(d, cx, cy, s, a):
    frog(d, cx, cy, s, a * 0.9, frost=1.0, eyew=1.0)


def s6(L, d, t, G, T):  # 21.6-25.55 "So why doesn't it die?" 21.8-23.1 / "Its liver floods the body with sugar." 23.4-25.4
    pop(L, timg("SO WHY DOESN'T", 'anton', 120, CREAM), CX, 340, t, 0.15)
    pop(L, timg('IT DIE?', 'anton', 150, RED), CX, 490, t, 0.6)
    fx, fy, s = CX, 1430, 1.55
    xray_frog(d, fx, fy, s, eo(p(t, 0.2, 0.4)))
    lq = p(t, 1.8, 0.4)
    lx, ly = fx, fy - 130 * s
    if lq > 0:
        pulse = 1 + 0.08 * math.sin(max(0, t - 1.8) * 2 * math.pi * 2.2)
        sc = eback(lq) * pulse
        d.polygon([(lx - 95 * sc, ly - 20 * sc), (lx - 30 * sc, ly - 60 * sc), (lx + 85 * sc, ly - 45 * sc),
                   (lx + 100 * sc, ly + 5 * sc), (lx + 20 * sc, ly + 50 * sc), (lx - 70 * sc, ly + 35 * sc)], fill=A(LIVER, 1))
        place(L, timg('LIVER', 'cardob', 38, CREAM, track=4), lx, ly + 2, a=eo(lq))
    if t > 2.6:
        q = t - 2.6
        rnd = random.Random(12)
        targets = [(-250, -40), (250, -40), (-200, -280), (200, -280), (-90, 0), (90, 0), (-150, -160), (150, -160), (0, -330), (0, -20)]
        for k in range(60):
            tx, ty = targets[k % len(targets)]
            st = rnd.uniform(0, 1.2)
            u = (q - st) / 0.9
            if u <= 0: continue
            u = min(u, 1.0)
            jx, jy = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
            x = lerp(lx, fx + (tx + jx) * s * 0.75, eo(u)); y = lerp(ly, fy + (ty + jy) * s * 0.75, eo(u))
            r = 7
            d.rectangle((x - r, y - r, x + r, y + r), fill=A(SUGAR, 0.95))
    pop(L, timg('SUGAR FLOOD', 'anton', 100, GOLD), CX, 720, t, 2.6)


@functools.lru_cache(None)
def cell_layout():
    cells = []
    sp = 150
    for r in range(-3, 4):
        for c in range(-3, 4):
            x = c * sp + (sp / 2 if r % 2 else 0)
            y = r * sp * 0.866
            if x * x + y * y < 330 ** 2:
                cells.append((x, y))
    gaps = []
    for i, a_ in enumerate(cells):
        for j, b_ in enumerate(cells):
            if j <= i: continue
            if math.dist(a_, b_) < 160:
                for k, c_ in enumerate(cells):
                    if k <= j: continue
                    if math.dist(a_, c_) < 160 and math.dist(b_, c_) < 160:
                        gaps.append(((a_[0] + b_[0] + c_[0]) / 3, (a_[1] + b_[1] + c_[1]) / 3))
    return cells, gaps


def s7(L, d, t, G, T):  # 25.55-31.45 "That sugar works like antifreeze inside its cells" 25.7-28.5 / "so the ice forms around them" 28.8-30.3 / "not in them" 30.6-31.3
    pop(L, timg('ANTIFREEZE', 'anton', 140, GOLD), CX, 340, t, 1.2)
    rise(L, timg('inside its cells', 'cardoi', 58, CREAM), CX, 470, t, 2.0, 0.4)
    mx, my, mr = CX, 880, 300
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    a = eo(p(t, 0.1, 0.5))
    dl.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=A((40, 30, 22), a))
    cells, gaps = cell_layout()
    rnd = random.Random(21)
    for k, (cx_, cy_) in enumerate(cells):
        x, y = mx + cx_, my + cy_
        wob = 3 * math.sin(G * 2 + k)
        dl.ellipse((x - 68 - wob, y - 66, x + 68 + wob, y + 66), fill=A((150, 104, 74), a), outline=A(CREAM, 0.7 * a), width=3)
        E(dl, x + 14, y - 10, 16, 16, A((96, 60, 40), a))
        for j in range(6):
            sq = p(t, 0.3 + j * 0.15 + k * 0.03, 0.3)
            if sq <= 0: continue
            sx = x + rnd.uniform(-38, 38); sy = y + rnd.uniform(-36, 36)
            r = 6 * eback(sq)
            dl.rectangle((sx - r, sy - r, sx + r, sy + r), fill=A(SUGAR, 0.95))
    iq = p(t, 3.2, 1.3)
    for k, (gx, gy) in enumerate(gaps):
        q = eback(clamp(iq * 1.6 - (k % 5) * 0.12))
        if q > 0:
            flake(dl, mx + gx, my + gy, 26 * q, 1, ICE, 4)
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=255)
    L.alpha_composite(Image.composite(lay, Image.new('RGBA', (W, H), (0, 0, 0, 0)), m))
    d.ellipse((mx - mr, my - mr, mx + mr, my + mr), outline=A(GOLD, a), width=12)
    d.line([(mx + mr * 0.72, my + mr * 0.72), (mx + mr * 1.05, my + mr * 1.05)], fill=A(GOLD, a), width=26)
    # verdict rows
    def row(y, txt, ok, st):
        q = eo(p(t, st, 0.35))
        if q <= 0: return
        place(L, timg(txt, 'anton', 64, CREAM if ok else DIM), CX - 40, y, a=q)
        xx = CX + 330
        if ok:
            d.line([(xx - 24, y), (xx - 6, y + 20), (xx + 28, y - 22)], fill=A(GREEN, q), width=12)
        else:
            d.line([(xx - 22, y - 22), (xx + 22, y + 22)], fill=A(RED, q), width=12)
            d.line([(xx - 22, y + 22), (xx + 22, y - 22)], fill=A(RED, q), width=12)
    row(1300, 'ICE AROUND CELLS', True, 3.3)
    row(1410, 'ICE INSIDE CELLS', False, 5.05)


def s8(L, d, t, G, T):  # 31.45-37.6 "In Alaska," 31.7-32.3 / "these frogs have survived about seven months frozen" 32.4-35.0 / "with lows near minus eighteen Celsius" 35.2-37.4
    snow(d, G, 0.8)
    rise(L, timg('IN ALASKA', 'cardob', 54, GOLD, track=8), CX, 320, t, 0.15, 0.4)
    rx, ry, rr = CX, 700, 250
    a = eo(p(t, 0.3, 0.5))
    months = 'JFMAMJJASOND'
    frozen = [9, 10, 11, 0, 1, 2, 3]
    for k in range(12):
        a0 = -90 + k * 30 + 1.5; a1 = a0 + 27
        d.arc((rx - rr, ry - rr, rx + rr, ry + rr), a0, a1, fill=A((70, 54, 38), a), width=64)
        lx = rx + math.cos(math.radians(a0 + 13.5)) * (rr + 52); ly = ry + math.sin(math.radians(a0 + 13.5)) * (rr + 52)
        place(L, timg(months[k], 'cardob', 34, CREAM), lx, ly, a=a * 0.8)
    for j, k in enumerate(frozen):
        q = eo(p(t, 1.0 + j * 0.33, 0.3))
        if q <= 0: continue
        a0 = -90 + k * 30 + 1.5; a1 = a0 + 27 * q
        d.arc((rx - rr, ry - rr, rx + rr, ry + rr), a0, a1, fill=A(ICE, 1), width=64)
    n = sum(1 for j in range(7) if t > 1.0 + j * 0.33 + 0.15)
    if n > 0:
        place(L, timg(f'~{n}', 'anton', 170, ICE), rx, ry - 30, a=1)
        place(L, timg('MONTHS FROZEN', 'cardob', 34, CREAM, track=3), rx, ry + 80, a=1)
    # thermometer
    ta = eo(p(t, 3.4, 0.4))
    x0, x1, ty = 190, 830, 1250
    if ta > 0:
        d.rounded_rectangle((x0, ty - 26, x1, ty + 26), radius=26, fill=A((40, 30, 22), ta), outline=A(GOLD, ta * 0.8), width=4)
        for k in range(0, 21, 5):
            xx = lerp(x0 + 30, x1 - 30, k / 20)
            d.line([(xx, ty + 34), (xx, ty + 54)], fill=A(GOLD, ta * 0.8), width=3)
            place(L, timg(f'{-k}°' if k else '0°', 'cardo', 34, CREAM), xx, ty + 82, a=ta * 0.8)
        q = eio(p(t, 3.7, 1.6))
        xe = lerp(x0 + 30, x1 - 30, 18 / 20 * q)
        d.rounded_rectangle((x0 + 8, ty - 16, max(x0 + 40, xe), ty + 16), radius=16, fill=A(ICE2, ta))
        E(d, xe, ty, 22, 22, A(ICE, ta))
    pop(L, timg('-18 °C', 'anton', 120, ICE), CX - 90, 1420, t, 3.85)
    rise(L, timg('(about 0 °F)', 'cardoi', 50, GOLD), CX + 240, 1430, t, 4.4, 0.4)


def sun(d, x, y, r, a, G):
    if a <= 0: return
    for k in range(12):
        ang = k * math.pi / 6 + G * 0.3
        d.line([(x + math.cos(ang) * r * 1.25, y + math.sin(ang) * r * 1.25), (x + math.cos(ang) * r * 1.6, y + math.sin(ang) * r * 1.6)],
               fill=A(GOLD, a), width=10)
    E(d, x, y, r, r, A((244, 196, 92), a))


def s9(L, d, t, G, T):  # 37.6-39.35 "Then spring comes."
    q = eo(p(t, 0.0, 1.3))
    sun(d, CX, 1200 - 440 * q, 100, q, G)
    pop(L, timg('THEN SPRING', 'anton', 140, CREAM), CX, 340, t, 0.15)
    pop(L, timg('COMES.', 'anton', 140, GOLD), CX, 495, t, 0.8)
    gy = 1330
    d.rectangle((110, gy, 930, 1480), fill=A(SOIL, 1))
    d.line([(110, gy), (930, gy)], fill=A(GREEN, 0.8), width=6)
    for k in range(18):
        gx = 140 + k * 45
        h = 30 * eo(p(t, 0.5 + k * 0.03, 0.5))
        d.line([(gx, gy), (gx + 6, gy - h)], fill=A(GREEN, 1), width=5)
    frog(d, CX, gy, 0.7, 1, frost=1.0, eyew=1.0)
    rnd = random.Random(31)
    for k in range(10):
        x = CX + rnd.uniform(-190, 190); st = rnd.uniform(0.3, 1.2)
        u = ((t - st) * 1.3) % 1 if t > st else -1
        if u >= 0:
            y = gy - 240 + u * 240
            E(d, x, y, 7, 11, A(ICE, 1 - u))


def s10(L, d, t, G, T):  # 39.35-46.25 "It thaws from the inside out." 39.5-41.3 / "The heart starts first," 41.9-43.3 / "then the brain," 43.5-44.3 / "and the legs move last." 44.5-46.1
    rise(L, timg('It thaws from the', 'cardoi', 58, CREAM), CX, 320, t, 0.1, 0.4)
    pop(L, timg('INSIDE OUT', 'anton', 140, GOLD), CX, 445, t, 0.95)
    fx, fy, s = CX, 1170, 1.35
    kick = 0.0
    if t > 5.2:
        kick = 0.6 * abs(math.sin((t - 5.2) * 2 * math.pi * 0.9))
    frozen = frog_img(fx, fy, s, frost=1.0, eyew=1.0, kick=kick)
    warm = frog_img(fx, fy, s, frost=0.0, eyew=1 - p(t, 4.3, 0.6), kick=kick)
    rad = 600 * eio(p(t, 0.3, 4.6))
    m = Image.new('L', (W, H), 0)
    if rad > 1:
        cx0, cy0 = fx, fy - 130 * s
        ImageDraw.Draw(m).ellipse((cx0 - rad, cy0 - rad * 0.8, cx0 + rad, cy0 + rad * 0.8), fill=255)
    L.alpha_composite(Image.composite(warm, frozen, m))
    if rad > 1:
        cx0, cy0 = fx, fy - 130 * s
        d.ellipse((cx0 - rad, cy0 - rad * 0.8, cx0 + rad, cy0 + rad * 0.8), outline=A(GOLD, 0.35 * (1 - p(t, 3.5, 1.4))), width=4)
    # heart on chest
    if t > 2.55:
        beat = 1 + 0.25 * max(0, math.sin((t - 2.55) * 2 * math.pi * 1.3)) ** 6
        heart(d, fx + 10, fy - 150 * s, 34 * beat * eback(p(t, 2.55, 0.35)), A(RED, 1))
    # brain glow
    if t > 4.15:
        ga = eo(p(t, 4.15, 0.4)) * (0.6 + 0.4 * math.sin((t - 4.15) * 6))
        for k in range(3):
            rr = 50 + k * 22
            d.ellipse((fx - rr * 1.3, fy - 250 * s - rr * 0.7, fx + rr * 1.3, fy - 250 * s + rr * 0.7), outline=A(GOLD, ga * (0.8 - k * 0.25)), width=5)
    # step chips
    def chip(x, n, lab, st, col):
        q = eback(p(t, st, 0.35))
        if q <= 0: return
        im = Image.new('RGBA', (240, 100), (0, 0, 0, 0))
        di = ImageDraw.Draw(im)
        di.rounded_rectangle((4, 4, 236, 96), radius=48, fill=(34, 25, 18, 235), outline=col + (255,), width=4)
        E(di, 52, 50, 32, 32, col + (255,))
        nb = timg(str(n), 'anton', 46, INK, shadow=False)
        R.comp(im, nb, 52 - nb.width // 2, 50 - nb.height // 2)
        lb = timg(lab, 'anton', 50, CREAM, shadow=False)
        R.comp(im, lb, 150 - lb.width // 2, 50 - lb.height // 2)
        place(L, im, x, 1330, a=clamp(q * 2), s=0.6 + 0.4 * q)
    chip(CX - 270, 1, 'HEART', 2.55, RED)
    chip(CX, 2, 'BRAIN', 4.15, GOLD)
    chip(CX + 270, 3, 'LEGS', 5.15, GREEN)
    # heartbeat trace restarting
    if t > 2.55:
        pts = []
        for xx in range(160, 900, 4):
            tau = t - (900 - xx) / 340.0
            if tau < 2.6: v = 0
            else:
                ph = ((tau - 2.6) * 1.3) % 1
                v = (-55 if 0.1 < ph < 0.13 else (30 if 0.13 <= ph < 0.16 else 0))
            pts.append((xx, 1450 + v))
        d.line(pts, fill=A(RED, eo(p(t, 2.55, 0.3))), width=4)


def s11(L, d, t, G, T):  # 46.25-49.05 "Soon it hops off to find a mate." 46.4-48.8
    rise(L, timg('Soon…', 'cardoi', 62, GOLD), CX, 330, t, 0.1, 0.4)
    pop(L, timg('OFF TO FIND A MATE', 'anton', 100, CREAM), CX, 460, t, 0.9)
    gy = 1250
    d.rectangle((110, gy, 930, 1480), fill=A((52, 70, 40), 1))
    d.line([(110, gy), (930, gy)], fill=A(GREEN, 0.9), width=5)
    E(d, 760, gy + 40, 170, 36, A(WATER, 0.9))
    E(d, 760, gy + 40, 120, 20, A((140, 196, 220), 0.6))
    frog(d, 800, gy + 10, 0.42, 1)
    hops = [(0.0, 180, 360), (0.8, 360, 540), (1.6, 540, 680)]
    x, y, kick = 180, gy, 0.0
    for st, xa, xb in hops:
        if t >= st:
            u = clamp((t - st) / 0.6)
            x = lerp(xa, xb, eio(u)); y = gy - 230 * math.sin(math.pi * u); kick = math.sin(math.pi * u)
    frog(d, x, y, 0.42, 1, kick=kick)
    if t > 2.0:
        for k in range(3):
            u = ((t - 2.0) * 0.8 + k * 0.33) % 1
            heart(d, 740 + 30 * math.sin(k * 2 + u * 6), gy - 140 - u * 260, 20, A(RED, math.sin(math.pi * u)))


def s12(L, d, t, G, T):  # 49.05-52.6 "Follow" 49.3-49.6 / "for a fact that sounds made up" 49.6-51.2 / "every day" 51.5-52.2
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 400, t, 0.2)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 575, t, 0.55, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 735, t, 2.4)
    fr = 0.5 + 0.5 * math.sin(t * 2.2)
    blink = 1.0 if (t % 1.7) < 0.12 else 0.0
    frog(d, CX, 1330, 0.95, eo(p(t, 0.2, 0.5)), frost=fr * 0.0, blink=blink)
    snow(d, G, 0.5)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
CUTS = [0.0, 5.3, 9.8, 14.0, 17.55, 21.6, 25.55, 31.45, 37.6, 39.35, 46.25, 49.05, 52.6]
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
