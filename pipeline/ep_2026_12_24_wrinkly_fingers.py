"""Why fingers wrinkle in water (18:00 slot, 2026-12-24, EVERYDAY FUN FACTS, cartoon style).
Look: bright flat palette over scrolling BATHROOM TILES with rising soap bubbles (new background device), thick dark
outlines, Archivo Black outlined captions + Comic Relief bubbles. Devices: an original FINGER CHARACTER (nail, dot eyes,
wrinkles that grow, towel), a clawfoot BATHTUB with foam, a MYTH CARD (finger drinking a glass through a straw) crossed
by a big X, a BRAIN with a lightning NERVE bolt, a MAGNIFIER cutaway with blood vessels that SQUEEZE, a SKIN
CROSS-SECTION that shrinks and puckers, a 1930s CALENDAR + doctor CLIPBOARD, a two-finger NERVE OK vs CUT comparison,
a spinning RAIN TIRE on a wet road squirting water, MARBLES hopping between bowls + STOPWATCH + time BAR RACE, a
wobbling BALANCE SCALE with a COULDN'T REPEAT IT stamp, two identical FINGERPRINT PADS (DAY 1 / DAY 2) under a sweeping
magnifier, question bubble, CTA with confetti.
Usage: python3 ep_2026_12_24_wrinkly_fingers.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, functools, random
from PIL import Image, ImageDraw, ImageFont
import render as R
from render import place, p, eo, eio, eback, clamp, CX, W, H

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-24-1800')
os.makedirs(R.HERE, exist_ok=True)

FD = '/usr/share/fonts/truetype/google-fonts/ofl/'
F_BIG = FD + 'archivoblack/ArchivoBlack-Regular.ttf'
F_COM = FD + 'comicrelief/ComicRelief-Bold.ttf'

YEL = (255, 210, 63); MINT = (59, 206, 172); CORAL = (238, 66, 102); SKY = (90, 169, 230)
CREAM = (255, 248, 231); OUT = (27, 27, 58); WHITE = (255, 255, 255)
ONI = (176, 92, 168); ONI_L = (214, 146, 206); GREEN = (96, 190, 80); TAN = (226, 196, 150)
GAS = (180, 222, 74); GAS_D = (130, 176, 40); TEAR = (150, 210, 255); STEEL = (214, 222, 232)
RED_T = (255, 196, 196)
OW = 9

BGS = [(255, 241, 196), (205, 233, 255), (210, 246, 234), (255, 222, 228), (255, 241, 196), (205, 233, 255),
       (210, 246, 234), (255, 236, 200), (205, 233, 255), (255, 241, 196), (210, 246, 234), (255, 222, 228)]


def A(c, a=1.0): return c + (int(clamp(a, 0, 1) * 255),)
def lerp(a, b, q): return a + (b - a) * q
def mix(c1, c2, q): return tuple(int(lerp(a, b, q)) for a, b in zip(c1, c2))
def E(d, cx, cy, rx, ry, col, ow=OW, oc=OUT):
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col, outline=oc if ow else None, width=ow)
def rot(pts, ang, cx, cy, s=1.0):
    c, sn = math.cos(ang), math.sin(ang)
    return [(cx + (x * c - y * sn) * s, cy + (x * sn + y * c) * s) for x, y in pts]


# ---------- text ----------
@functools.lru_cache(None)
def fnt(path, size): return ImageFont.truetype(path, size)


@functools.lru_cache(None)
def ct(text, size, fill=WHITE, path=F_BIG, sw=None):
    f = fnt(path, size)
    sw = sw if sw is not None else max(5, size // 9)
    l, t, r, b = f.getbbox(text, stroke_width=sw)
    off = max(4, size // 14)
    im = Image.new('RGBA', (r - l + off + 8, b - t + off + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((4 - l + off, 4 - t + off), text, font=f, fill=OUT + (255,), stroke_width=sw, stroke_fill=OUT + (255,))
    d.text((4 - l, 4 - t), text, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=OUT + (255,))
    return im


@functools.lru_cache(None)
def bubble(text, size=58, maxw=720, fill=WHITE, tail='down', col=OUT):
    f = fnt(F_COM, size)
    lines = []
    for para in text.split('\n'):
        cur = ''
        for wd in para.split():
            tst = (cur + ' ' + wd).strip()
            if f.getlength(tst) <= maxw or not cur: cur = tst
            else: lines.append(cur); cur = wd
        lines.append(cur)
    lh = int(size * 1.2)
    tw = int(max(f.getlength(l) for l in lines))
    bw, bh = tw + 80, lh * len(lines) + 50
    im = Image.new('RGBA', (bw + 20, bh + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if tail == 'down':
        tp = [(bw * 0.35, bh - 4), (bw * 0.30, bh + 70), (bw * 0.52, bh - 4)]
        d.polygon(tp, fill=fill + (255,), outline=OUT + (255,), width=OW)
    d.rounded_rectangle((6, 6, bw, bh), radius=40, fill=fill + (255,), outline=OUT + (255,), width=OW)
    if tail == 'down':
        d.polygon([(bw * 0.35 + 8, bh - 12), (bw * 0.31, bh + 56), (bw * 0.52 - 8, bh - 12)], fill=fill + (255,))
    for k, l in enumerate(lines):
        w = f.getlength(l)
        d.text(((bw - w) / 2 + 3, 26 + k * lh), l, font=f, fill=col + (255,))
    return im


@functools.lru_cache(None)
def burst(text, size, col=YEL, n=14, pad=1.0, tcol=WHITE):
    t = ct(text, size, tcol)
    R1 = max(t.width, t.height * 1.6) * 0.62 * pad
    sz = int(R1 * 2.5)
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = sz / 2
    pts = []
    for k in range(2 * n):
        r = R1 * (1.18 if k % 2 == 0 else 0.86)
        a = math.pi * k / n
        pts.append((c + math.cos(a) * r * 1.0, c + math.sin(a) * r * 0.78))
    d.polygon(pts, fill=col + (255,), outline=OUT + (255,), width=OW + 2)
    im.alpha_composite(t, (int(c - t.width / 2), int(c - t.height / 2)))
    return im


@functools.lru_cache(None)
def chip(text, col, size=44, tcol=OUT):
    f = fnt(F_COM, size)
    w = int(f.getlength(text)) + 60; h = int(size * 1.6)
    im = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 6, h + 6), radius=h // 2, fill=OUT + (255,))
    d.rounded_rectangle((4, 4, w, h), radius=h // 2, fill=col + (255,), outline=OUT + (255,), width=6)
    d.text((32, h * 0.5 + 4), text, font=f, fill=tcol + (255,), anchor='lm')
    return im


@functools.lru_cache(None)
def banner(text, size, col):
    tx = ct(text, size, WHITE)
    w, h = tx.width + 90, tx.height + 60
    im = Image.new('RGBA', (w + 120, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for sgn in (-1, 1):
        x0 = 10 if sgn < 0 else w + 50
        x1 = 90 if sgn < 0 else w + 110
        d.polygon([(x0, 30), (x1, 30), (x1, h + 10), (x0, h + 10), (x0 + (35 if sgn < 0 else -35), h / 2 + 20)],
                  fill=mix(col, OUT, 0.3) + (255,), outline=OUT + (255,), width=OW)
    d.rounded_rectangle((60, 10, w + 60, h), radius=18, fill=col + (255,), outline=OUT + (255,), width=OW + 2)
    im.alpha_composite(tx, (60 + (w - tx.width) // 2, 10 + (h - 10 - tx.height) // 2))
    return im


def squash(q):
    """pop-in scale with squash and stretch: returns (sx, sy)"""
    if q <= 0: return 0, 0
    s = 0.3 + 0.7 * eback(q, 2.2)
    w = math.sin(q * math.pi * 2.5) * (1 - q) * 0.22
    return s * (1 + w), s * (1 - w)


def show(L, im, cx, cy, t, s0, s1=None, kind='pop', fo=0.25, dur=0.5):
    if t < s0: return
    a = 1.0
    if s1 is not None:
        a = clamp((s1 + fo - t) / fo)
        if a <= 0: return
    q = p(t, s0, dur)
    if kind == 'pop':
        sx, sy = squash(q)
        if sx <= 0.01: return
        if abs(sx - 1) > 1e-3 or abs(sy - 1) > 1e-3:
            im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))), Image.BICUBIC)
        place(L, im, cx, cy, a=clamp(q * 4) * a)
    elif kind == 'drop':
        y = cy - (1 - eback(q, 2.5)) * 300
        place(L, im, cx, y, a=clamp(q * 3) * a)
    else:
        place(L, im, cx, cy + (1 - eo(q)) * 50, a=eo(q) * a)


def wob(L, text, size, col, cx, cy, t, G, s0, dur=0.5):
    q = p(t, s0, dur)
    if q <= 0: return
    f = fnt(F_BIG, size)
    ws = [f.getlength(c) for c in text]
    total = sum(ws)
    sx, sy = squash(q)
    x = cx - total * sx / 2
    for i, (c, cw) in enumerate(zip(text, ws)):
        if c != ' ':
            dy = math.sin(G * 7 + i * 0.8) * size * 0.06
            im = ct(c, size, col)
            im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))), Image.BICUBIC)
            place(L, im, x + cw * sx / 2, cy + dy, a=clamp(q * 4))
        x += cw * sx


SKIN = (255, 204, 168); SKIN_D = (240, 170, 140); PRUNE = (236, 170, 170); NAIL = (255, 228, 232)
BRAIN = (255, 158, 196); VESSEL = (226, 60, 80); TIRE = (60, 62, 84); ROAD = (120, 124, 150)
WATER = (150, 210, 255); TUB = (250, 252, 255)
BGS = [(205, 233, 255), (255, 241, 196), (210, 246, 234), (255, 222, 228), (205, 233, 255), (255, 236, 200),
       (210, 246, 234), (255, 241, 196), (255, 222, 228), (205, 233, 255), (210, 246, 234), (255, 241, 196)]


# ---------- background: bathroom tiles + rising soap bubbles ----------
def make_bg():
    return Image.new('RGBA', (W, H), BGS[0] + (255,))


def scene_of(G):
    for i in range(len(CUTS) - 1):
        if G < CUTS[i + 1]: return i
    return len(CUTS) - 2


BUB = [(random.Random(k).uniform(40, W - 40), random.Random(k + 300).uniform(0, 1), random.Random(k + 600).uniform(10, 34),
        random.Random(k + 900).uniform(0.05, 0.11)) for k in range(18)]


def dust(G):
    si = scene_of(G)
    base = BGS[si]
    lay = Image.new('RGBA', (W, H), base + (255,))
    d = ImageDraw.Draw(lay)
    tile = mix(base, WHITE, 0.4)
    ts = 150
    off = (G * 12) % ts
    for row in range(-1, H // ts + 2):
        for col in range(-1, W // ts + 2):
            x0 = col * ts + 8 - off * 0.5; y0 = row * ts + 8 - off
            d.rounded_rectangle((x0, y0, x0 + ts - 16, y0 + ts - 16), radius=22, fill=tile + (255,))
    for x, ph, r, sp in BUB:
        y = H + 60 - ((G * sp + ph) % 1) * (H + 120)
        xx = x + 18 * math.sin(G * 1.3 + ph * 9)
        d.ellipse((xx - r, y - r, xx + r, y + r), outline=mix(base, SKY, 0.6) + (230,), width=4)
        d.ellipse((xx - r * 0.5, y - r * 0.6, xx - r * 0.15, y - r * 0.25), fill=WHITE + (230,))
    return lay


R.make_bg = make_bg
R.dust = dust


# ---------- characters & props ----------
def wavy(d, x0, x1, y, amp, n, width, col=OUT, ph=0.0):
    pts = [(x, y + amp * math.sin((x - x0) / (x1 - x0) * n * 2 * math.pi + ph)) for x in
           [x0 + (x1 - x0) * i / 40 for i in range(41)]]
    d.line(pts, fill=col, width=width, joint='curve')


def finger(d, cx, by, s=1.0, sx=1.0, sy=1.0, wr=0.0, mood='happy', G=0.0, blink=True, look=0.0, nerve=None,
           towel=False):
    """original finger character: rounded body, nail on top, dot eyes; wr = 0..1 wrinkles"""
    if sx <= 0.01: return
    w = 170 * s * sx; h = 400 * s * sy
    top = by - h
    col = mix(SKIN, PRUNE, wr * 0.6)
    d.rounded_rectangle((cx - w / 2, top, cx + w / 2, by + 30 * s), radius=int(w / 2), fill=col, outline=OUT, width=OW)
    # nail
    nw = w * 0.56
    d.rounded_rectangle((cx - nw / 2, top + 22 * s, cx + nw / 2, top + 22 * s + nw * 0.95), radius=int(nw / 2.2),
                        fill=NAIL, outline=OUT, width=max(4, int(6 * s)))
    d.line([(cx - nw * 0.25, top + 40 * s), (cx - nw * 0.25, top + 80 * s)], fill=WHITE, width=max(3, int(7 * s)))
    # knuckle lines
    for k in range(2):
        yy = by - h * 0.22 + k * 18 * s
        d.arc((cx - w * 0.25, yy - 10 * s, cx + w * 0.25, yy + 10 * s), 200, 340, fill=OUT, width=max(3, int(5 * s)))
    # wrinkles: wavy lines across the fingertip pad, below the nail and on the sides
    if wr > 0.02:
        for k in range(5):
            yy = top + 140 * s * sy + k * 30 * s * sy
            wavy(d, cx - w * 0.42, cx + w * 0.42, yy, 7 * s * wr, 2.5, max(3, int(6 * s)), A(OUT, min(1, wr * 1.6)),
                 ph=k * 1.3)
    # face
    fy = by - h * 0.42
    ex = 32 * s * sx
    bl = blink and (G % 2.9) < 0.12
    for sgn in (-1, 1):
        x = cx + sgn * ex + look * 10 * s
        if bl:
            d.line([(x - 11 * s, fy), (x + 11 * s, fy)], fill=OUT, width=max(3, int(6 * s)))
        else:
            E(d, x, fy, 13 * s, 17 * s, OUT, 0)
            E(d, x + 4 * s, fy - 6 * s, 4.5 * s, 4.5 * s, WHITE, 0)
        if mood in ('angry', 'worried'):
            dy = -1 if mood == 'angry' else 1
            d.line([(x - sgn * 20 * s, fy - 34 * s - dy * 6 * s), (x + sgn * 12 * s, fy - 28 * s + dy * 6 * s)],
                   fill=OUT, width=max(3, int(7 * s)))
    E(d, cx - 58 * s * sx, fy + 24 * s, 13 * s, 8 * s, (246, 130, 150), 0)
    E(d, cx + 58 * s * sx, fy + 24 * s, 13 * s, 8 * s, (246, 130, 150), 0)
    my = fy + 32 * s
    if mood == 'wow':
        E(d, cx, my + 6 * s, 14 * s, 18 * s, (120, 30, 60), max(3, int(5 * s)))
    elif mood == 'worried':
        d.arc((cx - 22 * s, my, cx + 22 * s, my + 26 * s), 200, 340, fill=OUT, width=max(3, int(6 * s)))
    else:
        d.chord((cx - 26 * s, my - 18 * s, cx + 26 * s, my + 22 * s), 0, 180, fill=(120, 30, 60), outline=OUT,
                width=max(3, int(5 * s)))
    if towel:
        d.rounded_rectangle((cx - w * 0.62, top - 30 * s, cx + w * 0.62, top + 50 * s), radius=int(30 * s), fill=CORAL,
                            outline=OUT, width=OW)
        for k in range(3):
            d.line([(cx - w * 0.4 + k * w * 0.4, top - 20 * s), (cx - w * 0.4 + k * w * 0.4, top + 40 * s)],
                   fill=mix(CORAL, WHITE, 0.4), width=max(3, int(7 * s)))


def tub(d, cx, cy, s, G, foam=True):
    w, h = 420 * s, 200 * s
    for sgn in (-1, 1):  # feet
        fx = cx + sgn * w * 0.7
        E(d, fx, cy + h + 20 * s, 34 * s, 28 * s, YEL, OW)
    d.rounded_rectangle((cx - w, cy - 10 * s, cx + w, cy + h + 10 * s), radius=int(110 * s), fill=TUB, outline=OUT,
                        width=OW + 2)
    d.rectangle((cx - w + OW, cy - 10 * s, cx + w - OW, cy + 40 * s), fill=TUB)
    d.rounded_rectangle((cx - w - 30 * s, cy - 40 * s, cx + w + 30 * s, cy + 10 * s), radius=int(25 * s), fill=TUB,
                        outline=OUT, width=OW + 2)
    if foam:
        for k in range(9):
            bx = cx - w + 40 * s + k * (w * 2 - 80 * s) / 8
            r = (38 + 12 * math.sin(k * 2.1)) * s * (1 + 0.05 * math.sin(G * 4 + k))
            E(d, bx, cy - 55 * s, r, r * 0.85, WHITE, OW - 2)


def brain(d, cx, cy, s, G, mood='happy'):
    blobs = [(-70, -10, 75), (-10, -45, 80), (65, -20, 75), (40, 40, 70), (-50, 40, 65)]
    for x, y, r in blobs: E(d, cx + x * s, cy + y * s, (r + OW) * s, (r + OW) * s, OUT, 0)
    for x, y, r in blobs: E(d, cx + x * s, cy + y * s, r * s, r * s, BRAIN, 0)
    for k in range(4):
        x0 = cx + (-90 + k * 50) * s
        d.arc((x0, cy - 80 * s, x0 + 60 * s, cy - 10 * s), 200, 340, fill=mix(BRAIN, OUT, 0.35), width=int(7 * s))
    d.line([(cx, cy - 110 * s), (cx, cy + 60 * s)], fill=mix(BRAIN, OUT, 0.35), width=int(6 * s))
    fy = cy + 25 * s
    for sgn in (-1, 1):
        E(d, cx + sgn * 34 * s, fy, 11 * s, 15 * s, OUT, 0)
        E(d, cx + sgn * 34 * s + 4 * s, fy - 5 * s, 4 * s, 4 * s, WHITE, 0)
    d.chord((cx - 22 * s, fy + 18 * s, cx + 22 * s, fy + 50 * s), 0, 180, fill=(120, 30, 60), outline=OUT, width=5)


def bolt(d, x0, y0, x1, y1, G, col=YEL, a=1.0, n=7):
    rnd = random.Random(int(G * 12))
    pts = [(x0, y0)]
    for k in range(1, n):
        q = k / n
        pts.append((lerp(x0, x1, q) + rnd.uniform(-30, 30), lerp(y0, y1, q) + rnd.uniform(-12, 12)))
    pts.append((x1, y1))
    d.line(pts, fill=A(OUT, a), width=22, joint='curve')
    d.line(pts, fill=A(col, a), width=11, joint='curve')


def tire(d, cx, cy, r, ang, G):
    n = 16
    E(d, cx, cy, r, r, TIRE, OW)
    for k in range(n):  # tread blocks on the rim
        a = ang + k * 2 * math.pi / n
        pts = rot([(-r * 0.12, -r * 1.06), (r * 0.12, -r * 1.06), (r * 0.08, -r * 0.84), (-r * 0.08, -r * 0.84)], a,
                  cx, cy)
        d.polygon(pts, fill=TIRE, outline=OUT, width=6)
    for k in range(n):  # channels
        a = ang + (k + 0.5) * 2 * math.pi / n
        d.line([(cx + math.sin(a) * r * 0.72, cy - math.cos(a) * r * 0.72),
                (cx + math.sin(a) * r * 0.98, cy - math.cos(a) * r * 0.98)], fill=OUT, width=8)
    E(d, cx, cy, r * 0.55, r * 0.55, STEEL, OW)
    for k in range(5):
        a = ang + k * 2 * math.pi / 5
        E(d, cx + math.sin(a) * r * 0.3, cy - math.cos(a) * r * 0.3, r * 0.06, r * 0.06, OUT, 0)
    E(d, cx, cy, r * 0.12, r * 0.12, YEL, 5)


def drop(d, cx, cy, s, col=WATER, a=1.0):
    pts = [(cx + math.sin(t) * abs(math.sin(t / 2)) ** 0.9 / 0.78 * 22 * s, cy - math.cos(t) * 30 * s)
           for t in [2 * math.pi * i / 60 for i in range(61)]]
    d.polygon(pts, fill=A(col, a), outline=A(OUT, a), width=5)
    E(d, cx - 7 * s, cy - 2 * s, 4 * s, 6 * s, A(WHITE, a), 0)


def marble(d, x, y, r, col):
    E(d, x, y, r, r, col, 6)
    E(d, x - r * 0.35, y - r * 0.35, r * 0.25, r * 0.2, WHITE, 0)


def bowl(d, cx, cy, s):
    d.chord((cx - 130 * s, cy - 100 * s, cx + 130 * s, cy + 100 * s), 0, 180, fill=SKY, outline=OUT, width=OW)
    d.line([(cx - 140 * s, cy), (cx + 140 * s, cy)], fill=OUT, width=OW + 2)


def stopwatch(d, cx, cy, r, G, run=True):
    d.rounded_rectangle((cx - 24, cy - r - 46, cx + 24, cy - r - 8), radius=8, fill=CORAL, outline=OUT, width=6)
    E(d, cx, cy, r, r, WHITE, OW + 2)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(cx + math.sin(a) * r * 0.78, cy - math.cos(a) * r * 0.78),
                (cx + math.sin(a) * r * 0.9, cy - math.cos(a) * r * 0.9)], fill=OUT, width=5)
    a = G * 4 if run else 0
    d.line([(cx, cy), (cx + math.sin(a) * r * 0.72, cy - math.cos(a) * r * 0.72)], fill=CORAL, width=9)
    E(d, cx, cy, 12, 12, OUT, 0)


def scale(d, cx, cy, s, tilt):
    d.polygon([(cx - 90 * s, cy + 300 * s), (cx + 90 * s, cy + 300 * s), (cx + 20 * s, cy + 250 * s),
               (cx - 20 * s, cy + 250 * s)], fill=YEL, outline=OUT, width=OW)
    d.rectangle((cx - 14 * s, cy, cx + 14 * s, cy + 255 * s), fill=YEL, outline=OUT, width=OW)
    E(d, cx, cy, 30 * s, 30 * s, CORAL, OW)
    arm = rot([(-300, 0), (300, 0)], tilt, cx, cy, s)
    d.line(arm, fill=OUT, width=int(24 * s))
    d.line(arm, fill=YEL, width=int(12 * s))
    for k, (ax, ay) in enumerate(arm):
        d.line([(ax, ay), (ax - 80 * s, ay + 150 * s)], fill=OUT, width=6)
        d.line([(ax, ay), (ax + 80 * s, ay + 150 * s)], fill=OUT, width=6)
        d.chord((ax - 110 * s, ay + 90 * s, ax + 110 * s, ay + 210 * s), 0, 180, fill=MINT if k == 0 else CORAL,
                outline=OUT, width=OW)


def print_pad(d, cx, cy, s, seed, a=1.0):
    """fingertip print: oval pad with an identical pseudo-random wrinkle pattern for the same seed"""
    rx, ry = 150 * s, 200 * s
    E(d, cx, cy, rx, ry, A(mix(SKIN, PRUNE, 0.5), a), OW)
    rnd = random.Random(seed)
    for k in range(7):
        yy = cy - ry * 0.7 + k * ry * 0.23
        half = rx * math.sqrt(max(0.05, 1 - ((yy - cy) / ry) ** 2)) * 0.85
        wavy(d, cx - half, cx + half, yy, rnd.uniform(6, 14) * s, rnd.uniform(1.5, 3.2), max(4, int(7 * s)),
             A(OUT, a), ph=rnd.uniform(0, 6))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.05 Ever 0.1 / fingers 1.0 / wrinkly 1.9 / bath 2.5
    show(L, ct('EVER WONDERED', 66, CREAM), CX, 330, t, 0.05)
    show(L, ct('WHY FINGERS GET', 78, CREAM), CX, 440, t, 0.95)
    wob(L, 'WRINKLY?', 140, CORAL, CX, 590, t, G, 1.85)
    tq = eback(p(t, 0.0, 0.6), 1.6)
    ty = 1250 + (1 - tq) * 500
    # finger peeks out of the bath, getting wrinkly
    rise_ = eo(p(t, 0.35, 0.6))
    finger(d, CX, ty + 20 - rise_ * 150, 1.15, mood='wow' if t > 2.0 else 'happy', G=G, wr=eio(p(t, 1.9, 0.7)))
    tub(d, CX, ty, 1.0, G)
    show(L, chip('IN THE BATH', SKY, 44, WHITE), CX, 1560, t, 2.45)


def s2(L, d, t, G, T):  # 3.05-6.38 Plot twist 0.05-0.9 / NOT 1.23 / soak up water 2.23-3.27
    show(L, burst('PLOT TWIST!', 84, YEL, pad=1.0, tcol=CORAL), CX, 400, t, 0.05)
    # myth card: sponge-finger drinking water, crossed out
    cq = squash(p(t, 0.9, 0.5))
    if cq[0] > 0:
        cw, ch = 360 * cq[0], 330 * cq[1]
        d.rounded_rectangle((CX - cw + 14, 950 - ch + 14, CX + cw + 14, 950 + ch + 14), radius=40, fill=OUT)
        d.rounded_rectangle((CX - cw, 950 - ch, CX + cw, 950 + ch), radius=40, fill=WHITE, outline=OUT, width=OW + 2)
    if t > 1.2:
        finger(d, CX - 80, 1140, 0.85, mood='happy', G=G, wr=1.0)
        # straw + water glass
        gx, gy = CX + 160, 1000
        d.polygon([(gx - 70, gy - 90), (gx + 70, gy - 90), (gx + 55, gy + 140), (gx - 55, gy + 140)], fill=WHITE,
                  outline=OUT, width=OW)
        lvl = lerp(-40, 90, eio(p(t, 2.2, 1.0)))
        d.polygon([(gx - 66 + (lvl + 90) * 0.06, gy + lvl), (gx + 66 - (lvl + 90) * 0.06, gy + lvl), (gx + 55, gy + 134),
                   (gx - 55, gy + 134)], fill=WATER)
        d.line([(CX - 30, 830), (gx - 10, gy - 140), (gx + 10, gy + 100)], fill=OUT, width=20, joint='curve')
        d.line([(CX - 30, 830), (gx - 10, gy - 140), (gx + 10, gy + 100)], fill=CORAL, width=10, joint='curve')
        show(L, chip('SOAKING UP WATER?', WHITE, 40), CX, 690, t, 2.25)
    if t > 1.15:  # big red X
        xq = eo(p(t, 1.15, 0.3))
        for sgn in (-1, 1):
            x0, y0 = CX - 300 * xq, 750
            d.line([(CX - 280 * xq, 760 if sgn > 0 else 1150), (CX + 280 * xq, 1150 if sgn > 0 else 760)], fill=OUT,
                   width=54)
            d.line([(CX - 280 * xq, 760 if sgn > 0 else 1150), (CX + 280 * xq, 1150 if sgn > 0 else 760)], fill=CORAL,
                   width=34)
    show(L, ct("IT'S NOT THAT!", 96, CORAL), CX, 1420, t, 1.2)


def s3(L, d, t, G, T):  # 6.38-13.05 nervous system 0.47-1.43 / warm water 1.52-3.3 / tiny blood vessels 3.42-4.5 / fingertips 4.92 / squeeze tight 5.62-6.6
    A_ = clamp((3.35 - t) / 0.3)
    if A_ > 0:
        show(L, ct("IT'S YOUR", 70, CREAM), CX, 320, t, 0.0, s1=3.1)
        show(L, ct('NERVOUS SYSTEM', 84, MINT), CX, 430, t, 0.45, s1=3.1)
        bs, bsy = squash(p(t, 0.3, 0.5))
        if bs > 0:
            brain(d, CX, 720 - (1 - A_) * 200, 1.1 * bs, G)
            if t > 1.0:
                bolt(d, CX, 840, CX, 1150, G, a=A_)
        finger(d, CX, 1500 + (1 - A_) * 300, 0.9, mood='wow' if t > 1.2 else 'happy', G=G)
        show(L, chip('+ WARM WATER', SKY, 42, WHITE), CX, 1560, t, 1.6, s1=3.1)
    if t > 3.25:
        show(L, ct('TINY BLOOD VESSELS', 72, CORAL), CX, 330, t, 3.3)
        mq = eback(p(t, 3.3, 0.6), 1.5)
        mx, my, mr = CX, 900, 360 * (0.4 + 0.6 * mq)
        d.line([(mx + mr * 0.7, my + mr * 0.7), (mx + mr * 1.1, my + mr * 1.1)], fill=OUT, width=70)
        d.line([(mx + mr * 0.72, my + mr * 0.72), (mx + mr * 1.08, my + mr * 1.08)], fill=YEL, width=50)
        E(d, mx, my, mr + 14, mr + 14, OUT, 0)
        E(d, mx, my, mr, mr, SKIN, 0)
        # skin layer on top, vessels below
        d.chord((mx - mr, my - mr, mx + mr, my + mr), 200, 340, fill=mix(SKIN, WHITE, 0.4))
        sq = eio(p(t, 5.6, 0.8))
        pulse = 1 + 0.06 * math.sin(G * 8)
        for k, yy in enumerate((my - 60, my + 70, my + 190)):
            half = math.sqrt(max(0, mr ** 2 - (yy - my) ** 2)) - 20
            th = lerp(56, 18, sq) * pulse
            pts = [(x, yy + 18 * math.sin(x / 60 + k)) for x in [mx - half + i * 2 * half / 30 for i in range(31)]]
            d.line(pts, fill=OUT, width=int(th + 16), joint='curve')
            d.line(pts, fill=VESSEL, width=int(th), joint='curve')
        if sq > 0.05:  # squeeze arrows
            for sgn in (-1, 1):
                for k in range(2):
                    ax = mx + sgn * (mr * 0.55 - 30 * sq) + k * sgn * 0
                    ay = my + 70 + (k * 2 - 1) * 120
                    d.polygon([(ax, ay - 40 * sgn * 0 - 0), (ax + sgn * 60, ay - 30), (ax + sgn * 60, ay + 30)],
                              fill=YEL, outline=OUT, width=6)
        d.ellipse((mx - mr - 14, my - mr - 14, mx + mr + 14, my + mr + 14), outline=OUT, width=22)
        d.ellipse((mx - mr - 4, my - mr - 4, mx + mr + 4, my + mr + 4), outline=WHITE, width=8)
        show(L, chip('UNDER YOUR FINGERTIPS', WHITE, 40), CX, 1330, t, 4.85, s1=5.5)
        show(L, burst('SQUEEZE!', 84, YEL, tcol=CORAL, pad=0.9), CX, 1450, t, 5.6)


def s4(L, d, t, G, T):  # 13.05-16.29 skin 0.15 / shrinks down 0.55-1.4 / puckers 1.65 / wrinkles 2.55
    show(L, ct('THE SKIN SHRINKS', 80, CREAM), CX, 330, t, 0.1)
    # cross-section block: shrinks, then the top puckers
    shq = eio(p(t, 0.55, 0.8))
    pk = eio(p(t, 1.6, 0.9))
    x0, x1 = 160, 880
    base = 880
    top = lerp(470, 590, shq)
    pts = [(x, top + pk * 40 * math.sin((x - x0) / (x1 - x0) * 5 * 2 * math.pi + G * 0.5) + pk * 20) for x in
           [x0 + (x1 - x0) * i / 80 for i in range(81)]]
    d.polygon(pts + [(x1, base), (x0, base)], fill=mix(SKIN, PRUNE, pk * 0.5), outline=OUT, width=OW)
    d.rectangle((x0, base - 120, x1, base), fill=mix(SKIN, WHITE, 0.3), outline=OUT, width=6)
    th = lerp(40, 14, shq)
    for k in range(3):
        xx = x0 + 120 + k * 240
        d.line([(xx, base - 60), (xx + 120, base - 60)], fill=OUT, width=int(th + 14))
        d.line([(xx, base - 60), (xx + 120, base - 60)], fill=VESSEL, width=int(th))
    if 0.5 < t < 1.6:
        for sgn in (-1, 1):
            ax = x0 - 40 if sgn < 0 else x1 + 40
            d.polygon([(ax, 520), (ax - sgn * 40, 480), (ax - sgn * 40, 560)], fill=CORAL, outline=OUT, width=5)
    show(L, burst('PUCKER!', 84, MINT, tcol=WHITE, pad=0.9), CX, 1060, t, 1.6)
    sx, sy = squash(p(t, 2.3, 0.5))
    finger(d, CX, 1690, 0.72, sx, sy, wr=eio(p(t, 2.5, 0.5)), mood='wow', G=G)
    show(L, ct('= WRINKLES!', 76, CORAL), CX, 1310, t, 2.55, kind='rise')


def s5(L, d, t, G, T):  # 16.29-22.2 1930s 0.09-1.7 / doctors 1.82 / fingers 3.02 / damaged nerves 3.72-4.6 / don't wrinkle 4.72 / at all 5.32
    # calendar page
    cq = squash(p(t, 0.05, 0.5))
    if cq[0] > 0 and t < 2.9:
        cw, ch = 220 * cq[0], 150 * cq[1]
        a = clamp((2.9 - t) / 0.3)
        d.rounded_rectangle((CX - cw, 420 - ch, CX + cw, 420 + ch), radius=26, fill=A(WHITE, a), outline=A(OUT, a),
                            width=OW)
        d.rectangle((CX - cw, 420 - ch, CX + cw, 420 - ch + 70 * cq[1]), fill=A(CORAL, a), outline=A(OUT, a), width=OW)
        for sgn in (-1, 1):
            E(d, CX + sgn * cw * 0.5, 420 - ch, 14, 24, A(STEEL, a), 6)
    show(L, ct('1930s', 110, SKY), CX, 450, t, 0.15, s1=2.7)
    # doctor clipboard
    if 1.7 < t < 3.0:
        q = max(0.2, squash(p(t, 1.75, 0.45))[0])
        d.rounded_rectangle((CX - 150 * q, 890 - 190 * q, CX + 150 * q, 890 + 190 * q), radius=20, fill=TAN, outline=OUT, width=OW)
        d.rounded_rectangle((CX - 120 * q, 890 - 150 * q, CX + 120 * q, 890 + 160 * q), radius=10, fill=WHITE, outline=OUT, width=6)
        for k in range(4):
            d.line([(CX - 90 * q, 890 + (k * 60 - 90) * q), (CX + 90 * q, 890 + (k * 60 - 90) * q)], fill=SKY, width=10)
        show(L, ct('DOCTORS KNEW...', 76, CREAM), CX, 1250, t, 1.8, s1=2.8)
    if t > 2.9:
        show(L, ct('DAMAGED NERVE?', 84, CORAL), CX, 300, t, 3.6)
        for k, (fx, ok) in enumerate(((310, True), (750, False))):
            q = squash(p(t, 2.95 + k * 0.15, 0.5))
            # nerve wire up from the bottom
            yb = 1600
            if ok:
                d.line([(fx, yb), (fx, 1320)], fill=OUT, width=24)
                d.line([(fx, yb), (fx, 1320)], fill=MINT, width=12)
            else:
                d.line([(fx, yb), (fx, 1480)], fill=OUT, width=24)
                d.line([(fx, yb), (fx, 1480)], fill=MINT, width=12)
                d.line([(fx, 1400), (fx, 1320)], fill=OUT, width=24)
                d.line([(fx, 1400), (fx, 1320)], fill=MINT, width=12)
                br = eo(p(t, 3.7, 0.3))
                if br > 0:
                    d.line([(fx - 40, 1460), (fx + 30, 1440), (fx - 30, 1420), (fx + 40, 1400)], fill=CORAL, width=10)
                    show(L, burst('ZAP', 40, CORAL, n=10), fx + 120, 1440, t, 3.7)
            finger(d, fx, 1300, 0.95, q[0], q[1], wr=(eio(p(t, 4.7, 0.6)) if ok else 0.0),
                   mood='happy' if ok else 'worried', G=G + k)
        show(L, chip('NERVE OK', MINT, 38), 310, 680, t, 4.7)
        show(L, burst('NO WRINKLES!', 46, YEL, n=14, pad=0.8, tcol=CORAL), 740, 670, t, 4.75)


def s6(L, d, t, G, T):  # 22.2-24.24 So why bother 0.09-1.1 / One idea 1.26-1.96
    show(L, ct('SO WHY', 120, CREAM), CX, 380, t, 0.05)
    wob(L, 'BOTHER?', 140, CORAL, CX, 540, t, G, 0.45)
    sx, sy = squash(p(t, 0.05, 0.5))
    shrug = abs(math.sin(G * 5)) * 30
    finger(d, CX, 1380 - shrug, 1.2, sx, sy, wr=1.0, mood='worried', G=G, look=math.sin(G * 3))
    for k in range(3):
        q = squash(p(t, 0.3 + k * 0.15, 0.4))[0]
        if q > 0:
            place(L, ct('?', int(120 * q) + 1, [YEL, MINT, SKY][k]), CX - 280 + k * 280, 800 - 40 * math.sin(G * 4 + k))
    show(L, chip('ONE IDEA:', YEL, 56), CX, 1500, t, 1.25)


def s7(L, d, t, G, T):  # 24.24-28.55 Wrinkles 0.08 / like 0.68 / treads 1.28 / rain tires 1.88-2.88 / draining water away 3.06-4.26
    show(L, ct('LIKE RAIN TIRES', 84, CREAM), CX, 320, t, 0.65)
    # rain
    rnd = random.Random(7)
    for k in range(26):
        x = rnd.uniform(60, 1000); ph = rnd.uniform(0, 1)
        y = 420 + ((G * 0.9 + ph) % 1) * 1000
        d.line([(x, y), (x - 12, y + 40)], fill=A(SKY, 0.8), width=6)
    # road + puddle
    d.rectangle((0, 1180, W, 1320), fill=ROAD, outline=OUT, width=OW)
    for k in range(6):
        xx = (k * 220 - G * 260) % (W + 220) - 110
        d.rounded_rectangle((xx, 1240, xx + 120, 1260), radius=8, fill=CREAM)
    tq = squash(p(t, 0.05, 0.5))
    r = 260 * tq[0]
    if r > 5:
        tire(d, CX, 1180 - r * 0.98, r, -G * 2.2, G)
    # water squirts out of the channels
    if t > 1.3:
        for k in range(14):
            lf = ((t - 1.3) * 1.6 + k / 14) % 1
            side = -1 if k % 2 else 1
            x = CX + side * (120 + lf * 380)
            y = 1170 - math.sin(lf * math.pi) * 180 - lf * 20
            drop(d, x, y, 0.8, a=clamp((1 - lf) * 3))
    show(L, chip('TREADS', YEL, 44), CX, 560, t, 1.25)
    show(L, ct('DRAIN WATER AWAY!', 76, SKY), CX, 1460, t, 3.05)


def s8(L, d, t, G, T):  # 28.55-34.31 In one study 0.06-1.06 / people moved wet marbles 1.16-2.7 / about 12% 2.76-3.96 / faster 3.96 / pruney fingers 4.66-5.66
    show(L, chip('ONE STUDY', WHITE, 48), CX, 300, t, 0.1)
    A_ = clamp((3.0 - t) / 0.3)
    if A_ > 0:
        show(L, ct('WET MARBLES', 86, SKY), CX, 430, t, 1.2, s1=2.8)
        oy = (1 - A_) * 300
        bowl(d, 260, 1150 + oy, 1.0)
        bowl(d, 780, 1150 + oy, 1.0)
        cols = [CORAL, YEL, MINT, SKY, CORAL, YEL]
        for k in range(6):
            lf = clamp((t - 1.1) * 1.4 - k * 0.35)
            if lf <= 0:
                marble(d, 200 + (k % 3) * 60, 1180 + (k // 3) * 40 + oy, 30, cols[k])
            elif lf >= 1:
                marble(d, 720 + (k % 3) * 60, 1180 + (k // 3) * 40 + oy, 30, cols[k])
            else:
                x = lerp(200 + (k % 3) * 60, 720 + (k % 3) * 60, lf)
                y = lerp(1180, 1180, lf) - math.sin(lf * math.pi) * 380 + oy
                marble(d, x, y, 30, cols[k])
                drop(d, x - 20, y + 50, 0.5)
                # pinching wrinkly finger carrying it
                finger(d, x, y - 40, 0.45, wr=1.0, mood='happy', G=G, blink=False)
        stopwatch(d, CX, 760 + oy, 120, G)
    if t > 2.75:
        for k, (lab, val, col, yy) in enumerate((('SMOOTH FINGERS', 100, STEEL, 640), ('PRUNEY FINGERS', 88, MINT, 900))):
            q = eo(p(t, 2.85 + k * 0.5, 0.8))
            tl = ct(lab, 46, CREAM, path=F_COM, sw=5)
            show(L, tl, 150 + tl.width / 2, yy - 80, t, 2.85 + k * 0.5, kind='rise')
            bw = 700 * (val / 100) * q
            if q > 0:
                d.rounded_rectangle((150, yy - 35, 150 + max(70, bw), yy + 45), radius=36, fill=col, outline=OUT,
                                    width=OW)
                place(L, ct('TIME', 40, OUT, sw=0), 150 + max(70, bw) - 80, yy + 5, a=clamp(q * 3))
        show(L, burst('~12% FASTER!', 72, CORAL, n=16, pad=0.8), CX, 1170, t, 3.0)
        show(L, ct('WITH PRUNEY FINGERS', 60, CREAM), CX, 1440, t, 4.65)


def s9(L, d, t, G, T):  # 34.31-37.54 But another team 0.1-0.9 / couldn't repeat it 0.9-1.9 / jury's still out 2.2-3.2
    show(L, ct('BUT...', 120, CREAM), CX, 330, t, 0.05)
    tilt = 0.25 * math.sin(G * 3.2) * eo(p(t, 0.3, 0.5))
    sq = squash(p(t, 0.2, 0.5))[0]
    if sq > 0:
        scale(d, CX, 880, 1.0 * sq, tilt)
        place(L, ct('YES', 48, WHITE), *rot([(-300, 210)], tilt, CX, 880)[0])
        place(L, ct('NO', 48, WHITE), *rot([(300, 210)], tilt, CX, 880)[0])
    if t > 0.9:
        q = p(t, 0.9, 0.35)
        s_ = lerp(2.2, 1.0, eo(q))
        st = ct("COULDN'T REPEAT IT", 64, CORAL)
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
        place(L, st, CX, 560, a=clamp(q * 3), s=s_)
    show(L, ct("JURY'S STILL OUT", 80, YEL), CX, 1420, t, 2.2)


def s10(L, d, t, G, T):  # 37.54-42.75 Even weirder 0.03-0.83 / tiny study 1.03-1.83 / fingers 2.23 / same pattern 3.63-4.33 / every time 4.33-5.0
    show(L, burst('EVEN WEIRDER!', 70, YEL, tcol=SKY, pad=0.9), CX, 380, t, 0.03)
    show(L, chip('TINY STUDY: 3 PEOPLE', WHITE, 40), CX, 600, t, 1.05)
    for k, (fx, lab) in enumerate(((300, 'DAY 1'), (760, 'DAY 2'))):
        q = squash(p(t, 2.1 + k * 0.5, 0.5))
        if q[0] > 0:
            print_pad(d, fx, 1000, 1.0 * q[0], seed=42)
            show(L, chip(lab, [MINT, CORAL][k], 40, OUT if k == 0 else WHITE), fx, 1260, t, 2.2 + k * 0.5)
    show(L, ct('=', 110, WHITE), CX + 10, 1000, t, 3.5)
    show(L, ct('SAME PATTERN', 84, CORAL), CX, 1420, t, 3.6)
    show(L, ct('EVERY TIME?!', 70, CREAM), CX, 1530, t, 4.3, kind='rise')
    # magnifier sweeping across
    if t > 3.0:
        mx = lerp(220, 840, (math.sin((t - 3.0) * 1.6 - math.pi / 2) + 1) / 2)
        my = 980
        d.line([(mx + 90, my + 90), (mx + 170, my + 170)], fill=OUT, width=40)
        d.line([(mx + 92, my + 92), (mx + 166, my + 166)], fill=YEL, width=24)
        d.ellipse((mx - 120, my - 120, mx + 120, my + 120), outline=OUT, width=18)
        d.ellipse((mx - 112, my - 112, mx + 112, my + 112), outline=WHITE, width=6)


def s11(L, d, t, G, T):  # 42.75-45.97 Would 0.32 / pruney fingers 1.52-2.42 / forever 2.42-3.1
    show(L, bubble('Would you rather have pruney fingers FOREVER?', 64, 660), CX, 520, t, 0.3)
    sx, sy = squash(p(t, 0.05, 0.5))
    finger(d, CX, 1290 + math.sin(G * 4) * 10, 1.1, sx, sy, wr=1.0, mood='wow' if t > 2.4 else 'happy', G=G, towel=True)
    tub(d, CX, 1300, 0.95, G)
    show(L, chip('TELL ME IN THE COMMENTS', YEL, 40), CX, 1600, t, 1.4)


def s12(L, d, t, G, T):  # 45.97-48.2 Follow 0.05 / fun fact 0.55-1.35 / every day 1.35-1.95
    show(L, ct('FOLLOW', 150, CORAL), CX, 360, t, 0.05)
    show(L, ct('for a fun fact', 74, CREAM, path=F_COM, sw=7), CX, 520, t, 0.5, kind='rise')
    wob(L, 'EVERY DAY!', 120, MINT, CX, 660, t, G, 1.3)
    sx, sy = squash(p(t, 0.1, 0.5))
    hop = abs(math.sin(G * 4.5)) * 40
    finger(d, CX, 1400 - hop, 1.2, sx, sy * (1 + 0.04 * math.sin(G * 9)), wr=0.6, mood='happy', G=G)
    if t > 1.3:
        rnd = random.Random(5)
        for k in range(30):
            x0 = rnd.uniform(120, 920); vy = rnd.uniform(200, 420); ph = rnd.uniform(0, 6)
            y = 760 + (t - 1.3) * vy
            x = x0 + 30 * math.sin(G * 3 + ph)
            d.rectangle((x - 9, y - 5, x + 9, y + 5), fill=[YEL, MINT, CORAL, SKY][k % 4], outline=OUT, width=2)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
CUTS = [0.0, 3.05, 6.38, 13.05, 16.29, 22.20, 24.24, 28.55, 34.31, 37.54, 42.75, 45.97, 48.20]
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
