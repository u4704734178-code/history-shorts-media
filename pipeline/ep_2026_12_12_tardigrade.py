"""Tardigrade (water bear): survives open space, dries into a 'tun' (23:00 slot, 2026-12-12, animal-facts channel).
Devices: masked starfield panel with an Earth limb and a floating water bear next to a crossed-out spacesuit helmet;
a big walking water bear on a moss strip with an AKA chip; a leg counter that lights the eight legs one by one, then the
animal shrinks into a magnifier ring next to a grain of salt; a drying moss scene (sun, evaporating droplets, moss
browning) where the legs retract and the body curls into a tun; a draining water tank (100 -> ~3%) beside a vital-signs
dial whose needle falls to a pause icon; Earth + dashed orbit with a capsule launching, opening its hatch, and a
10-box day tally; a petri dish where a drop revives a tun and eggs crack into babies; an ice block with moss and two
tuns, a 1983 -> 2014 year counter, melting, one water bear ringed with babies; a sleeping tun with rising Z's.
Usage: python3 ep_2026_12_12_tardigrade.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-12-2300')
os.makedirs(R.HERE, exist_ok=True)

BODY = (228, 204, 172)
SHADE = (184, 154, 122)
OUTL = (110, 86, 62)
FAR = (178, 150, 118)
TUNC = (168, 128, 88)
HIL = (246, 232, 208)
SPACE = (10, 14, 30)
SEA = (52, 104, 168)
LAND = (84, 132, 84)
ICE = (176, 222, 242)
MOSS = (92, 132, 70)
MOSS_DRY = (130, 106, 64)
WATERC = (90, 170, 220)
GREEN = (120, 190, 110)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)
def lerp(a, b, q): return a + (b - a) * q
def lc(c1, c2, q): return tuple(int(lerp(x, y, q)) for x, y in zip(c1, c2))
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


def overlay(L, fn):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay))
    L.alpha_composite(lay)


# ---------- water bear sprite ----------
SEGS = [(-140, 56, 58), (-72, 62, 70), (0, 64, 74), (70, 62, 70), (128, 54, 62)]
LEGX = [-140, -58, 22, 100]


def _claws(d, P, x, y, S, col):
    for k in (-1, 0, 1):
        d.line([P(x + k * 6, y), P(x + k * 12, y + 12)], fill=col, width=max(2, int(3 * S)))


@functools.lru_cache(maxsize=600)
def tardi_sprite(length, tunq, phq, hl):
    S = length / 420.0
    tun = tunq / 20.0
    ph = phq / 12.0 * 2 * math.pi
    Wd, Hd = int(520 * S) + 12, int(320 * S) + 12
    ox, oy = Wd / 2 - 15 * S, Hd / 2 - 25 * S
    def P(x, y): return (ox + x * S, oy + y * S)
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sx = 1 - 0.42 * tun; sy = 1 - 0.12 * tun
    body = lc(BODY, TUNC, tun); far = lc(FAR, lc(TUNC, (0, 0, 0), 0.2), tun); shade = lc(SHADE, (120, 88, 58), tun)
    Ll = 64 * (1 - tun) ** 1.2
    w3 = max(2, int(3 * S))
    # far legs
    for k, x in enumerate(LEGX):
        if Ll < 3: break
        fx = (x + 22) * sx
        sw = 10 * math.sin(ph + k * 1.5 + math.pi) * (1 - tun)
        col = GOLD if hl > 4 + k else far
        d.rounded_rectangle((*P(fx - 16, 30), *P(fx + 16 + sw, 34 + Ll)), radius=int(14 * S), fill=A(col, 1))
        _claws(d, P, fx + sw * 0.6, 34 + Ll, S, A(INK, 1))
    # body outline then fill
    hx = 172 * sx; hrx = 50 * (1 - 0.35 * tun); hry = 48 * (1 - 0.2 * tun)
    for grow, col in ((4, OUTL), (0, body)):
        for x, rx, ry in SEGS:
            E(d, *P(x * sx, 0), (rx * max(sx, 0.72) + grow) * S, (ry * sy + grow) * S, A(col, 1))
        E(d, *P(hx, -4), (hrx + grow) * S, (hry + grow) * S, A(col, 1))
    # segment creases
    for x in (-106, -36, 36, 100):
        X, Y = P(x * sx, 0)
        r = 66 * sy * S
        d.arc((X - 16 * S, Y - r, X + 16 * S, Y + r), 295, 65, fill=A(shade, 1), width=w3)
    # highlight along the back
    E(d, *P(-10 * sx, -42 * sy), 120 * sx * S, 13 * S, A(lc(HIL, body, tun), 1))
    if tun > 0.3:  # wrinkles
        for k, yy in enumerate((-20, 10, 36)):
            X, Y = P(-60 * sx + k * 30, yy)
            d.arc((X - 70 * S * sx, Y - 10 * S, X + 70 * S * sx, Y + 10 * S), 200, 340, fill=A((110, 78, 48), clamp((tun - 0.3) * 2)), width=w3)
    # head details
    if tun < 0.7:
        E(d, *P(hx + 48, 8), 15 * (1 - tun) * S, 13 * (1 - tun) * S, A(shade, 1))
        E(d, *P(hx + 54, 9), 5 * (1 - tun) * S, 5 * (1 - tun) * S, A(INK, 1))
    if tun < 0.6:
        E(d, *P(hx + 16, -18), 5 * S, 5 * S, A(INK, 1))
    # near legs
    for k, x in enumerate(LEGX):
        if Ll < 3: break
        fx = x * sx
        sw = 11 * math.sin(ph + k * 1.5) * (1 - tun)
        col = GOLD if hl > k else body
        d.rounded_rectangle((*P(fx - 19 - 3, 26), *P(fx + 19 + sw + 3, 42 + Ll + 3)), radius=int(17 * S), fill=A(OUTL, 1))
        d.rounded_rectangle((*P(fx - 19, 26), *P(fx + 19 + sw, 42 + Ll)), radius=int(16 * S), fill=A(col, 1))
        _claws(d, P, fx + sw * 0.6, 42 + Ll, S, A(INK, 1))
    return im


def tardi(L, cx, cy, length, G, a=1.0, tun=0.0, walk=1.0, hl=0, ang=0.0, speed=1.0, flip=False):
    if a <= 0.004 or length < 8: return
    ph = G * 2 * math.pi * 1.4 * speed
    phq = int(ph / (2 * math.pi) * 12) % 12 if walk > 0 else 0
    im = tardi_sprite(int(round(length / 4) * 4), int(round(clamp(tun) * 20)), phq, hl)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if abs(ang) > 0.1: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    place(L, im, cx, cy, a=a)


# ---------- props ----------
STARS = [(random.Random(i).random(), random.Random(i + 50).random(), 1 + random.Random(i + 9).random() * 2.5,
          random.Random(i + 3).random() * 6.28) for i in range(120)]


def space_panel(L, box, G, a, earth=True):
    if a <= 0: return
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle((0, 0, w, h), fill=A(SPACE, 1))
    for sx_, sy_, r, ph in STARS:
        tw = 0.5 + 0.5 * math.sin(G * 2.2 + ph * 3)
        E(d, sx_ * w, sy_ * h, r, r, A((230, 236, 255), 0.35 + 0.6 * tw))
    if earth:
        R0 = 900; ecx, ecy = w / 2 + 60, h + R0 - 150
        E(d, ecx, ecy, R0 + 26, R0 + 26, A((90, 150, 230), 0.35))
        E(d, ecx, ecy, R0, R0, A(SEA, 1))
        rnd = random.Random(5)
        for k in range(7):
            ang = -math.pi / 2 + (k - 3) * 0.13 + 0.02 * G
            px, py = ecx + math.cos(ang) * (R0 - 60), ecy + math.sin(ang) * (R0 - 60)
            E(d, px, py, rnd.randint(50, 110), rnd.randint(22, 40), A(LAND, 1))
        d.arc((ecx - R0, ecy - R0, ecx + R0, ecy + R0), 200, 340, fill=A((200, 230, 255), 0.8), width=4)
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=34, fill=int(255 * a))
    lay.putalpha(Image.composite(lay.getchannel('A'), Image.new('L', (w, h), 0), mask))
    od = ImageDraw.Draw(lay)
    od.rounded_rectangle((1, 1, w - 2, h - 2), radius=34, outline=A(GOLD, 0.8 * a), width=3)
    L.alpha_composite(lay, (x0, y0))


def helmet(d, x, y, r, a, crossed=0.0):
    if a <= 0: return
    E(d, x, y, r, r, A((222, 226, 232), a))
    d.rounded_rectangle((x - r * 0.72, y - r * 0.42, x + r * 0.72, y + r * 0.32), radius=int(r * 0.3), fill=A((40, 60, 90), a))
    d.arc((x - r * 0.6, y - r * 0.38, x + r * 0.1, y + r * 0.1), 200, 260, fill=A((200, 220, 255), a), width=4)
    d.rectangle((x - r * 0.6, y + r * 0.82, x + r * 0.6, y + r * 1.05), fill=A((180, 184, 190), a))
    if crossed > 0:
        q = eo(crossed)
        rr = r * 1.35
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=A(RED, a), width=10)
        d.line([(x - rr * 0.7, y - rr * 0.7), (x - rr * 0.7 + rr * 1.4 * q, y - rr * 0.7 + rr * 1.4 * q)], fill=A(RED, a), width=10)


def moss(d, y, x0, x1, col, a, seed=3, h=60):
    if a <= 0: return
    rnd = random.Random(seed)
    x = x0
    while x < x1:
        r = rnd.randint(18, 34)
        E(d, x, y - rnd.randint(0, h // 3), r, r * 0.9, A(lc(col, (0, 0, 0), rnd.random() * 0.25), a))
        x += r * 1.1
    d.rectangle((x0 - 20, y, x1 + 20, y + h * 0.6), fill=A(lc(col, (0, 0, 0), 0.35), a))
    for k in range(int((x1 - x0) / 22)):  # little fronds
        fx = x0 + k * 22 + rnd.uniform(-6, 6)
        d.line([(fx, y - 14), (fx + rnd.uniform(-8, 8), y - 34 - rnd.uniform(0, 16))], fill=A(lc(col, (255, 255, 255), 0.15), a), width=4)


def drop(d, x, y, r, a, col=WATERC):
    if a <= 0 or r <= 0: return
    d.polygon([(x, y - r * 1.9), (x - r * 0.85, y - r * 0.3), (x + r * 0.85, y - r * 0.3)], fill=A(col, a))
    E(d, x, y, r, r, A(col, a))
    E(d, x - r * 0.35, y - r * 0.3, r * 0.25, r * 0.25, A((230, 248, 255), a))


def salt(d, x, y, s, a):
    if a <= 0: return
    top = [(x, y - 30 * s), (x + 30 * s, y - 15 * s), (x, y), (x - 30 * s, y - 15 * s)]
    left = [(x - 30 * s, y - 15 * s), (x, y), (x, y + 32 * s), (x - 30 * s, y + 17 * s)]
    right = [(x, y), (x + 30 * s, y - 15 * s), (x + 30 * s, y + 17 * s), (x, y + 32 * s)]
    d.polygon(top, fill=A((252, 252, 248), a)); d.polygon(left, fill=A((206, 210, 214), a)); d.polygon(right, fill=A((172, 178, 186), a))


def check(d, x, y, s, a, col=GREEN):
    if a <= 0: return
    d.line([(x - 18 * s, y), (x - 4 * s, y + 14 * s), (x + 22 * s, y - 16 * s)], fill=A(col, a), width=max(3, int(8 * s)), joint='curve')


def dashed_ellipse(d, cx, cy, rx, ry, col, width=3, n=48, prog=1.0):
    for k in range(int(n * prog)):
        if k % 2: continue
        a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
        d.line([(cx + rx * math.cos(a0), cy + ry * math.sin(a0)), (cx + rx * math.cos(a1), cy + ry * math.sin(a1))], fill=col, width=width)


def capsule(d, x, y, s, a, hatch=0.0, G=0.0):
    if a <= 0: return
    body = [(x - 34 * s, y + 26 * s), (x + 34 * s, y + 26 * s), (x + 22 * s, y - 22 * s), (x - 22 * s, y - 22 * s)]
    d.polygon(body, fill=A((196, 198, 204), a))
    d.line(body + [body[0]], fill=A(GOLD, a), width=max(2, int(3 * s)))
    d.rectangle((x - 30 * s, y + 26 * s, x + 30 * s, y + 34 * s), fill=A((120, 110, 100), a))
    if hatch > 0:  # open hatch swings up on the right, tuns glow inside
        E(d, x, y - 4 * s, 16 * s, 12 * s, A((30, 30, 40), a))
        for k in range(3):
            E(d, x - 8 * s + k * 8 * s, y - 2 * s, 4 * s, 4 * s, A(TUNC, a))
        tw = 0.5 + 0.5 * math.sin(G * 10)
        E(d, x, y - 4 * s, 22 * s, 18 * s, A(GOLD, 0.0))
        ang = -hatch * 1.9
        hx0, hy0 = x + 16 * s, y - 22 * s
        hx1, hy1 = hx0 - 32 * s * math.cos(ang), hy0 + 32 * s * math.sin(ang)
        d.line([(hx0, hy0), (hx1, hy1)], fill=A((230, 232, 236), a), width=max(3, int(6 * s)))
        for k in range(4):
            aa = k * 1.57 + G * 3
            d.line([(x + math.cos(aa) * 20 * s, y - 4 * s + math.sin(aa) * 16 * s),
                    (x + math.cos(aa) * 30 * s, y - 4 * s + math.sin(aa) * 24 * s)], fill=A(GOLD, a * tw), width=3)
    else:
        E(d, x, y - 2 * s, 9 * s, 9 * s, A((60, 90, 130), a))


def egg(d, x, y, s, a, crack=0.0):
    if a <= 0: return
    if crack < 0.5:
        E(d, x, y, 18 * s, 23 * s, A((240, 230, 200), a))
        if crack > 0:
            d.line([(x - 14 * s, y), (x - 5 * s, y - 6 * s), (x + 3 * s, y + 3 * s), (x + 14 * s, y - 4 * s)], fill=A(INK, a), width=3)
    else:
        q = (crack - 0.5) * 2
        d.pieslice((x - 18 * s, y - 23 * s + 12 * q * s, x + 18 * s, y + 23 * s), 0, 180, fill=A((240, 230, 200), a * (1 - q)))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-5.26 "This animal can" 0.12-1.32 / "survive in" 1.32-2.42 / "outer space" 2.42-3.42 / "without a spacesuit" 3.82-5.12
    space_panel(L, (90, 760, W - 90, 1440), G, eo(p(t, 0.0, 0.4)))
    show(L, timg('This animal can', 'cardoi', 72, GOLD), CX, 320, t, 0.1, dur=0.4)
    show(L, timg('SURVIVE IN', 'anton', 150, CREAM), CX, 475, t, 1.3, kind='pop')
    show(L, timg('OUTER SPACE', 'anton', 160, GOLD), CX, 640, t, 2.4, kind='pop')
    tardi(L, CX - 90 + 20 * math.sin(G * 0.8), 1020 + 14 * math.sin(G * 1.1), 380, G, a=eo(p(t, 0.2, 0.5)),
          ang=-14 + 10 * math.sin(G * 0.7), speed=0.6)
    hq = eo(p(t, 4.2, 0.35))
    helmet(d, CX + 270, 900, 62, hq, crossed=p(t, 4.75, 0.3))
    show(L, timg('…without a spacesuit.', 'cardoi', 66, CREAM), CX, 1515, t, 3.8)


def s2(L, d, t, G, T):  # 5.26-8.26 "meet the" 0.13-0.63 / "tardigrade" 0.63-1.53 / "or water bear" 1.84-2.84
    show(L, timg('Meet the', 'cardoi', 66, GOLD), CX, 330, t, 0.05)
    show(L, timg('TARDIGRADE', 'anton', 170, CREAM), CX, 480, t, 0.6, kind='pop')
    for k in range(3):
        rr = 330 + k * 60
        d.ellipse((CX - rr, 1000 - rr * 0.45, CX + rr, 1000 + rr * 0.45), outline=A(GOLD, 0.2 - k * 0.06), width=3)
    moss(d, 1190, 140, 900, MOSS, eo(p(t, 0.0, 0.4)), seed=8)
    tardi(L, CX + 4 * math.sin(G * 3), 1040, 700, G, a=eo(p(t, 0.0, 0.4)), speed=1.0)
    show(L, chip('AKA THE WATER BEAR', GOLD, 40), CX, 1340, t, 1.85, kind='pop')


def s3(L, d, t, G, T):  # 8.26-12.34 "Eight stubby legs" 0.16-1.36 / "about the size" 1.61-2.71 / "of a grain of salt" 2.71-4.01
    hl = int(clamp((t - 0.16) / 0.15, 0, 8))
    show(L, timg('8 STUBBY LEGS', 'anton', 130, CREAM), CX, 320, t, 0.12, kind='pop')
    sh = eio(p(t, 1.65, 0.9))
    tx, ty = lerp(CX - 20, CX + 70, sh), lerp(760, 1290, sh)
    ln = lerp(640, 120, sh)
    tardi(L, tx, ty, ln, G, a=1, hl=hl if sh < 0.3 else 0, walk=1.0 if hl >= 8 else 0, speed=1.2)
    if 0.16 < t < 1.9:
        n = max(1, hl)
        place(L, timg(str(n), 'anton', 190, GOLD), CX + 380, 560, a=clamp((1.9 - t) * 4), s=1 + 0.15 * max(0, 1 - ((t - 0.16) % 0.15) * 10))
    show(L, timg('About the size of', 'cardoi', 64, CREAM), CX, 1000, t, 1.6)
    # magnifier ring with a grain of salt next to the shrunken water bear
    mq = eo(p(t, 2.2, 0.4))
    if mq > 0:
        d.ellipse((CX - 230, 1290 - 170, CX + 230, 1290 + 170), outline=A(GOLD, mq), width=6)
        d.line([(CX + 190, 1400), (CX + 300, 1490)], fill=A(GOLD, mq), width=16)
    salt(d, CX - 90, 1290, 1.6, eo(p(t, 2.85, 0.3)))
    show(L, chip('A GRAIN OF SALT', GOLD, 40), CX, 1100, t, 3.4, kind='pop')
    show(L, timg('≈ 0.5 mm', 'cardob', 44, CREAM), CX + 70, 1375, t, 3.6)


def s4(L, d, t, G, T):  # 12.34-17.39 "When its home dries out" 0.13-1.53 / "it pulls in its legs" 1.63-2.93 / "and curls into a dry little ball" 3.03-4.93
    dry = eio(p(t, 0.8, 1.6))
    show(L, timg('WHEN ITS HOME', 'anton', 110, CREAM), CX, 310, t, 0.1, 3.1, kind='pop')
    show(L, timg('DRIES OUT…', 'anton', 130, RED), CX, 440, t, 0.75, 3.1, kind='pop')
    # sun
    sq = eo(p(t, 0.7, 0.5))
    if sq > 0:
        sx_, sy_ = 860, 640
        for k in range(12):
            aa = k * math.pi / 6 + G * 0.4
            d.line([(sx_ + math.cos(aa) * 80, sy_ + math.sin(aa) * 80), (sx_ + math.cos(aa) * 118, sy_ + math.sin(aa) * 118)], fill=A(GOLD, sq), width=7)
        E(d, sx_, sy_, 62, 62, A((250, 200, 90), sq))
    moss(d, 1230, 110, 930, lc(MOSS, MOSS_DRY, dry), 1, seed=12, h=70)
    for k, (dx, dy) in enumerate(((210, 1150), (380, 1175), (700, 1160), (850, 1180), (560, 1140))):
        r = 18 * (1 - p(t, 0.9 + k * 0.15, 0.9))
        drop(d, dx, dy, r, 1)
        u = p(t, 1.0 + k * 0.15, 1.2)
        if 0 < u < 1:  # steam squiggle
            pts = [(dx + 10 * math.sin(j * 0.9 + G * 6), dy - 30 - j * 14 - 90 * u) for j in range(6)]
            d.line(pts, fill=A(CREAM, 0.6 * (1 - u)), width=4)
    tun = 0.5 * eio(p(t, 1.75, 1.1)) + 0.5 * eio(p(t, 3.2, 1.5))
    ln = lerp(560, 400, eio(p(t, 3.2, 1.5)))
    tardi(L, CX, 1010 + 30 * tun, ln, G, tun=tun, walk=1 if tun < 0.95 else 0, speed=0.8)
    show(L, timg('IT CURLS INTO', 'anton', 110, CREAM), CX, 310, t, 3.2, kind='pop')
    show(L, timg('A DRY BALL', 'anton', 140, GOLD), CX, 445, t, 3.95, kind='pop')
    show(L, chip('SCIENTISTS CALL IT A "TUN"', GOLD, 36), CX, 1400, t, 4.4, kind='pop')


def s5(L, d, t, G, T):  # 17.39-22.37 "It loses almost all its water" 0.15-2.25 / "and its body" 2.46-3.36 / "nearly shuts down" 3.56-4.86
    show(L, timg('IT LOSES ALMOST', 'anton', 104, CREAM), CX, 300, t, 0.15, kind='pop')
    show(L, timg('ALL ITS WATER', 'anton', 120, GOLD), CX, 420, t, 1.3, kind='pop')
    q = eo(p(t, 0.0, 0.4))
    # tank
    tx0, tx1, ty0, ty1 = CX - 360, CX - 120, 600, 1170
    lvl = lerp(1.0, 0.03, eio(p(t, 0.4, 1.9)))
    d.rounded_rectangle((tx0 - 8, ty0 - 8, tx1 + 8, ty1 + 8), radius=26, outline=A(GOLD, q), width=4)
    d.rounded_rectangle((tx0, ty0, tx1, ty1), radius=20, fill=A((26, 30, 34), 0.9 * q))
    wy = ty1 - (ty1 - ty0) * lvl
    if lvl > 0.01:
        d.rectangle((tx0 + 4, wy, tx1 - 4, ty1 - 4), fill=A(WATERC, q))
        d.line([(tx0 + 4 + i * 12, wy + 4 * math.sin(i * 0.8 + G * 5)) for i in range(int((tx1 - tx0 - 8) / 12) + 1)], fill=A((200, 236, 255), q), width=3)
    pct = int(round(lvl * 100))
    show(L, timg(('~' if pct <= 3 else '') + f'{pct}%', 'anton', 86, CREAM), (tx0 + tx1) / 2, 1250, t, 0.3, dur=0.3)
    show(L, timg('WATER', 'cardob', 40, GOLD), (tx0 + tx1) / 2, 560, t, 0.2, dur=0.3)
    # vital-signs dial
    dx_, dy_, rr = CX + 230, 930, 190
    d.pieslice((dx_ - rr, dy_ - rr, dx_ + rr, dy_ + rr), 180, 360, fill=A((26, 30, 34), 0.9 * q))
    for k, col in enumerate((RED, GOLD, GREEN)):
        d.arc((dx_ - rr + 14, dy_ - rr + 14, dx_ + rr - 14, dy_ + rr - 14), 180 + k * 60, 240 + k * 60, fill=A(col, q), width=18)
    nd = lerp(math.radians(-30), math.radians(-176), eio(p(t, 2.75, 1.9)))
    jit = 0.05 * math.sin(G * 13) * (1 - p(t, 2.75, 1.9))
    d.line([(dx_, dy_), (dx_ + math.cos(nd + jit) * (rr - 40), dy_ + math.sin(nd + jit) * (rr - 40))], fill=A(CREAM, q), width=8)
    E(d, dx_, dy_, 16, 16, A(CREAM, q))
    show(L, timg('BODY', 'cardob', 40, GOLD), dx_, dy_ - rr - 40, t, 2.5, dur=0.3)
    pq = eo(p(t, 4.3, 0.3))
    if pq > 0:
        for sx_ in (-1, 1):
            d.rounded_rectangle((dx_ + sx_ * 26 - 13, dy_ + 50, dx_ + sx_ * 26 + 13, dy_ + 130), radius=6, fill=A(CREAM, pq))
    tardi(L, CX + 230, 1250, 170, G, tun=1, walk=0, a=q)
    show(L, timg('NEARLY SHUTS DOWN', 'anton', 100, RED), CX, 1420, t, 3.6, kind='pop')


def s6(L, d, t, G, T):  # 22.37-28.75 "In 2007" 0.15-1.35 / "scientists sent dried water bears" 1.55-3.45 / "into orbit" 3.45-4.25 / "open to space" 4.35-5.25 / "for ten days" 5.25-6.25
    space_panel(L, (90, 280, W - 90, 1470), G, eo(p(t, 0.0, 0.4)), earth=False)
    show(L, timg('2007', 'anton', 200, GOLD), CX, 400, t, 0.2, kind='pop')
    show(L, chip('ESA SPACE MISSION', CREAM, 36), CX, 540, t, 0.9, kind='pop')
    ecx, ecy, er = CX, 1210, 170
    E(d, ecx, ecy, er + 18, er + 18, A((90, 150, 230), 0.3))
    E(d, ecx, ecy, er, er, A(SEA, 1))
    for k, (ox, oy, rx, ry) in enumerate(((-60, -70, 70, 40), (50, 20, 60, 70), (-40, 90, 50, 30), (90, -90, 40, 30))):
        E(d, ecx + ox, ecy + oy, rx, ry, A(LAND, 1))
    orx, ory = 370, 250
    oq = p(t, 3.4, 0.8)
    if oq > 0:
        dashed_ellipse(d, ecx, ecy, orx, ory, A(CREAM, 0.6), 3, prog=oq)
    # capsule: launch along a curve, then orbit
    if t > 1.5:
        a0 = math.radians(-60)
        end = (ecx + orx * math.cos(a0), ecy + ory * math.sin(a0))
        u = eio(p(t, 1.55, 2.1))
        if u < 1:
            st = (ecx, ecy - er); ct = (ecx - 40, ecy - er - 260)
            x = (1 - u) ** 2 * st[0] + 2 * (1 - u) * u * ct[0] + u * u * end[0]
            y = (1 - u) ** 2 * st[1] + 2 * (1 - u) * u * ct[1] + u * u * end[1]
            for j in range(6):  # exhaust puffs
                E(d, x - 4 * j * (1 - u), y + 30 + 16 * j, 10 - j, 10 - j, A((250, 200, 120), 0.6 * (1 - j / 6)))
        else:
            ang = a0 + (t - 3.65) * 0.55
            x, y = ecx + orx * math.cos(ang), ecy + ory * math.sin(ang)
        capsule(d, x, y, 1.6, 1, hatch=eo(p(t, 4.35, 0.4)), G=G)
    show(L, chip('HATCH OPEN TO SPACE', GOLD, 36), CX, 660, t, 4.35, kind='pop')
    # ten-day tally
    if t > 5.35:
        for i in range(10):
            bx = CX - 300 + i * 62
            fq = eo(p(t, 5.4 + i * 0.07, 0.15))
            d.rounded_rectangle((bx - 25, 770, bx + 25, 820), radius=8, outline=A(GOLD, 1), width=3)
            if fq > 0: d.rounded_rectangle((bx - 19, 776, bx + 19, 814), radius=6, fill=A(GOLD, fq))
        show(L, timg('10 DAYS', 'anton', 80, CREAM), CX, 880, t, 5.75, kind='pop')


def s7(L, d, t, G, T):  # 28.75-32.73 "Back on Earth" 0.18-0.98 / "many woke up" 1.08-2.08 / "and some laid eggs" 2.18-3.18 / "that hatched" 3.18-3.88
    show(L, chip('BACK ON EARTH', GOLD, 40), CX, 300, t, 0.1, kind='pop')
    show(L, timg('MANY WOKE UP', 'anton', 130, CREAM), CX, 450, t, 1.05, kind='pop')
    q = eo(p(t, 0.0, 0.4))
    d.ellipse((CX - 400, 1040 - 120, CX + 400, 1040 + 120), fill=A((40, 46, 52), q), outline=A(CREAM, 0.7 * q), width=4)
    d.ellipse((CX - 370, 1040 - 100, CX + 370, 1040 + 100), fill=A((60, 96, 120), q))
    # a drop falls on the tun
    dq = p(t, 0.4, 0.4)
    if 0 < dq < 1:
        drop(d, CX - 120, lerp(620, 960, dq * dq), 20, 1)
    tun = 1 - eio(p(t, 0.9, 0.9))
    tardi(L, CX - 130, 990, lerp(240, 360, 1 - tun), G, tun=tun, walk=1 if tun < 0.5 else 0, a=q, speed=0.9)
    if t > 0.8:
        u = p(t, 0.8, 0.5)
        if u < 1:
            for k in range(8):
                aa = -math.pi + k * math.pi / 7
                E(d, CX - 120 + math.cos(aa) * 60 * u * 2, 980 + math.sin(aa) * 40 * u * 2, 6, 6, A((200, 236, 255), 1 - u))
    for k, (ex, ey) in enumerate(((CX + 170, 1060), (CX + 230, 1020), (CX + 290, 1065))):
        cr = p(t, 3.3 + k * 0.08, 0.5)
        egg(d, ex, ey, 1.2, eo(p(t, 2.8 + k * 0.1, 0.25)), crack=cr)
        if cr > 0.5:
            tardi(L, ex + 6 * math.sin(G * 4 + k), ey - 4, 90, G, a=eo((cr - 0.5) * 2), speed=1.5)
    show(L, timg('SOME LAID EGGS…', 'anton', 100, GOLD), CX, 1270, t, 2.55, kind='pop')
    show(L, timg('…THAT HATCHED.', 'anton', 100, CREAM), CX, 1390, t, 3.35, kind='pop')


ICE_TUNS = [(CX - 120, 960, 1.0), (CX + 130, 990, 1.7)]


def s8(L, d, t, G, T):  # 32.73-40.82 "And the twist?" 0.14-0.84 / "two water bears" 1.03-2.23 / "frozen in Antarctic moss" 2.43-3.93 / "for over thirty years" 3.93-5.23 / "woke up" 5.33-6.03 / "and one went on to have babies" 6.15-7.95
    show(L, timg('AND THE TWIST?', 'anton', 130, RED), CX, 310, t, 0.1, kind='pop')
    # year counter 1983 -> 2014
    yq = eio(p(t, 3.95, 1.2))
    if t > 3.9:
        yr = int(round(lerp(1983, 2014, yq)))
        place(L, timg(str(yr), 'anton', 130, GOLD), CX, 470, a=eo(p(t, 3.9, 0.3)), s=1 + 0.06 * math.sin(t * 30) * (0 < yq < 1))
    show(L, chip('30+ YEARS ON ICE', GOLD, 38), CX, 590, t, 4.7, kind='pop')
    melt = eio(p(t, 5.35, 0.8))
    bq = eo(p(t, 1.0, 0.4))
    moss(d, 1080, CX - 270, CX + 270, MOSS, bq, seed=21, h=50)
    for k, (x, y, s0) in enumerate(ICE_TUNS):
        tun = 1 - eio(p(t, 5.4 + k * 0.15, 0.6))
        ln = lerp(130, 230, 1 - tun)
        tardi(L, x, y + 20 * tun, ln, G, tun=tun, walk=1 if tun < 0.5 else 0, a=eo(p(t, s0, 0.3)), speed=1.0 + 0.3 * k)
    # the one with babies
    oq = eo(p(t, 6.3, 0.4))
    if oq > 0:
        x, y, _ = ICE_TUNS[1]
        rr = 150 + 8 * math.sin(t * 6)
        d.ellipse((x - rr, y - rr * 0.75, x + rr, y + rr * 0.75), outline=A(GOLD, oq), width=5)
        for k, (bx, by) in enumerate(((x - 90, y + 150), (x + 20, y + 170), (x + 120, y + 140))):
            bq2 = eo(p(t, 7.15 + k * 0.15, 0.35))
            tardi(L, bx + 5 * math.sin(G * 4 + k), by, 76, G, a=bq2, speed=1.6, flip=k == 1)
    # ice block over the moss (translucent), melts down
    if bq > 0 and melt < 1:
        def ice(dd):
            top = lerp(740, 1110, melt)
            dd.rounded_rectangle((CX - 310, top, CX + 310, 1130), radius=30, fill=A(ICE, 0.42 * bq * (1 - melt)), outline=A((230, 248, 255), 0.85 * bq * (1 - melt)), width=4)
            for k in range(4):
                dd.line([(CX - 260 + k * 150, top + 30), (CX - 200 + k * 150, top + 110)], fill=A((240, 252, 255), 0.6 * bq * (1 - melt)), width=5)
        overlay(L, ice)
    if 0 < melt:
        for k in range(6):
            u = ((t - 5.35) * 1.2 + k * 0.17) % 1
            if t < 6.6: drop(d, CX - 280 + k * 112, 1140 + 70 * u, 9, 1 - u)
    show(L, chip('FROZEN AT −20 °C', CREAM, 34), CX, 1250, t, 2.4, kind='pop')
    show(L, chip('IN ANTARCTIC MOSS', MOSS, 34, CREAM), CX, 1325, t, 2.95, kind='pop')
    show(L, timg('…AND ONE HAD BABIES.', 'anton', 96, GOLD), CX, 1420, t, 7.1, kind='pop')


def s9(L, d, t, G, T):  # 40.82-42.74 "Would you nap" 0.13-0.83 / "for thirty years?" 0.83-1.83
    pop(L, timg('WOULD YOU NAP', 'anton', 130, CREAM), CX, 470, t, 0.1)
    pop(L, timg('FOR 30 YEARS?', 'anton', 150, GOLD), CX, 640, t, 0.85)
    moss(d, 1180, 250, 790, MOSS, eo(p(t, 0.0, 0.3)), seed=30, h=50)
    tardi(L, CX - 20, 1115 + 4 * math.sin(G * 2), 300, G, tun=1, walk=0, a=eo(p(t, 0.0, 0.3)))
    for k in range(3):
        u = ((t * 0.7) + k / 3) % 1
        place(L, timg('Z', 'anton', 50 + 20 * k, CREAM), CX + 120 + 60 * u + 20 * k, 1020 - 160 * u, a=math.sin(math.pi * u))


def s10(L, d, t, G, T):  # 42.74-47.1 "Follow" 0.2-0.5 / "for a fact that sounds made up" 0.5-2.6 / "every day" 2.79-3.59
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 380, t, 0.12)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 555, t, 0.5, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 715, t, 2.75)
    moss(d, 1240, 100, 950, MOSS, eo(p(t, 0.0, 0.4)), seed=40, h=60)
    x = lerp(180, 760, t / T)
    tardi(L, x, 1150, 380, G, a=eo(p(t, 0.0, 0.4)), speed=1.2)
    for k in range(3):
        tardi(L, lerp(80, 620, t / T) - k * 110, 1225 - 4 * k, 70, G, a=eo(p(t, 0.3 + 0.1 * k, 0.4)), speed=1.6)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]
CUTS = [0.0, 5.26, 8.26, 12.34, 17.39, 22.37, 28.75, 32.73, 40.82, 42.74, 47.1]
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
