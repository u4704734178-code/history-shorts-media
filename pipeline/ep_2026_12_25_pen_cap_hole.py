"""Why pen caps have a hole (18:00 slot, 2026-12-25, EVERYDAY FUN FACTS, cartoon style).
Look: bright flat palette over scrolling LINED NOTEBOOK PAPER with drifting pen doodles (new background device), thick
dark outlines, Archivo Black outlined captions + Comic Relief bubbles. Devices: an original PEN-CAP CHARACTER (vent hole
that glows, clip, dot eyes, a superhero cape), a HAIR DRYER + INK BLOT myth crossed out, a big chomping cartoon MOUTH
with CHOMP pops and bite marks, a soft cartoon AIRWAY TUBE the cap tumbles into + warning triangle, AIR PUFFS squeezing
through the vent, a smiling GLOBE + RULE BOOK with ribbon seal + VENTED CAPS stamp, a PENCIL CUP of three caps, a
sneaky PEN CHARACTER with sunglasses, a SEE-THROUGH PEN with a MAGNIFIER on its side hole, the pen writing a squiggle
while its ink drains (INK OUT / AIR IN), two PRESSURE GAUGES settling equal, a NO sign over the chomping mouth, question
bubble, CTA with confetti.
Usage: python3 ep_2026_12_25_pen_cap_hole.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, functools, random
from PIL import Image, ImageDraw, ImageFont
import render as R
from render import place, p, eo, eio, eback, clamp, CX, W, H

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-25-1800')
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




BLUE = (52, 120, 220); BLUE_D = (30, 80, 170); GLASS = (226, 242, 255); INK = (40, 60, 160); LIP = (238, 96, 120)
PINK = (255, 170, 190); GLOBE = (90, 169, 230); LAND = (96, 200, 120); PAPER = (255, 252, 240)
BGS = [(255, 241, 196), (205, 233, 255), (255, 222, 228), (210, 246, 234), (205, 233, 255), (255, 236, 200),
       (255, 241, 196), (210, 246, 234), (205, 233, 255), (255, 222, 228), (255, 241, 196), (210, 246, 234)]


# ---------- background: lined notebook paper + drifting doodles ----------
def make_bg():
    return Image.new('RGBA', (W, H), BGS[0] + (255,))


def scene_of(G):
    for i in range(len(CUTS) - 1):
        if G < CUTS[i + 1]: return i
    return len(CUTS) - 2


DOOD = [(random.Random(k).uniform(60, W - 60), random.Random(k + 300).uniform(0, 1), random.Random(k + 600).uniform(18, 34),
         random.Random(k + 900).uniform(0.03, 0.06), k % 3) for k in range(14)]


def dust(G):
    base = BGS[scene_of(G)]
    lay = Image.new('RGBA', (W, H), base + (255,))
    d = ImageDraw.Draw(lay)
    line = mix(base, SKY, 0.35)
    gap = 86
    off = (G * 20) % gap
    for k in range(-1, H // gap + 2):
        y = k * gap - off
        d.line([(0, y), (W, y)], fill=line + (255,), width=4)
    d.line([(120, 0), (120, H)], fill=mix(base, CORAL, 0.45) + (255,), width=5)
    for x, ph, r, sp, kind in DOOD:
        y = H + 60 - ((G * sp + ph) % 1) * (H + 120)
        col = mix(base, OUT, 0.18) + (255,)
        a0 = G * 0.8 + ph * 6
        if kind == 0:  # star
            pts = []
            for i in range(10):
                rr = r if i % 2 == 0 else r * 0.45
                aa = a0 + i * math.pi / 5
                pts.append((x + math.cos(aa) * rr, y + math.sin(aa) * rr))
            d.line(pts + [pts[0]], fill=col, width=4)
        elif kind == 1:  # spiral
            pts = [(x + math.cos(a0 + i * 0.35) * i * r / 30, y + math.sin(a0 + i * 0.35) * i * r / 30) for i in range(40)]
            d.line(pts, fill=col, width=4)
        else:  # little heart-ish loop / circle
            d.ellipse((x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6), outline=col, width=4)
    return lay


R.make_bg = make_bg
R.dust = dust


# ---------- characters & props ----------
def face(d, cx, fy, s, G, mood='happy', look=0.0, ph=0.0, shades=False):
    ex = 30 * s
    bl = (G + ph) % 3.1 < 0.12
    for sgn in (-1, 1):
        x = cx + sgn * ex + look * 9 * s
        if shades:
            d.rounded_rectangle((x - 24 * s, fy - 14 * s, x + 24 * s, fy + 14 * s), radius=int(10 * s), fill=OUT)
            d.line([(x - 14 * s, fy - 6 * s), (x - 4 * s, fy - 6 * s)], fill=WHITE, width=max(2, int(4 * s)))
        elif bl:
            d.line([(x - 10 * s, fy), (x + 10 * s, fy)], fill=OUT, width=max(3, int(6 * s)))
        else:
            E(d, x, fy, 12 * s, 16 * s, OUT, 0)
            E(d, x + 4 * s, fy - 6 * s, 4 * s, 4 * s, WHITE, 0)
        if mood in ('worried', 'angry'):
            dy = 1 if mood == 'worried' else -1
            d.line([(x - sgn * 18 * s, fy - 30 * s - dy * 6 * s), (x + sgn * 12 * s, fy - 26 * s + dy * 6 * s)],
                   fill=OUT, width=max(3, int(6 * s)))
    if shades:
        d.line([(cx - ex + 24 * s, fy), (cx + ex - 24 * s, fy)], fill=OUT, width=max(3, int(5 * s)))
    E(d, cx - 52 * s, fy + 22 * s, 12 * s, 7 * s, (246, 130, 150), 0)
    E(d, cx + 52 * s, fy + 22 * s, 12 * s, 7 * s, (246, 130, 150), 0)
    my = fy + 30 * s
    if mood == 'wow':
        E(d, cx, my + 6 * s, 13 * s, 17 * s, (120, 30, 60), max(3, int(5 * s)))
    elif mood == 'worried':
        d.arc((cx - 20 * s, my, cx + 20 * s, my + 24 * s), 200, 340, fill=OUT, width=max(3, int(6 * s)))
    else:
        d.chord((cx - 24 * s, my - 16 * s, cx + 24 * s, my + 20 * s), 0, 180, fill=(120, 30, 60), outline=OUT,
                width=max(3, int(5 * s)))


def cap(d, cx, by, s=1.0, sx=1.0, sy=1.0, G=0.0, mood='happy', col=BLUE, look=0.0, cape=False, hole_glow=0.0,
        bites=0, ph=0.0, face_on=True):
    """original pen-cap character: tall rounded tube, domed top with a vent hole, pocket clip, dot eyes"""
    if sx <= 0.01: return
    w = 150 * s * sx; h = 360 * s * sy
    top = by - h
    if cape:
        fl = math.sin(G * 6 + ph) * 30 * s
        d.polygon([(cx - w * 0.45, top + 120 * s), (cx + w * 0.45, top + 120 * s), (cx + w * 1.3 + fl, by + 10 * s),
                   (cx - w * 1.3 + fl * 0.5, by + 10 * s)], fill=CORAL, outline=OUT, width=OW)
    d.rounded_rectangle((cx - w / 2, top, cx + w / 2, by), radius=int(w / 2.1), fill=col, outline=OUT, width=OW)
    d.rectangle((cx - w / 2 + OW, by - 40 * s, cx + w / 2 - OW, by - 8), fill=mix(col, OUT, 0.25))
    d.line([(cx - w / 2, by - 40 * s), (cx + w / 2, by - 40 * s)], fill=OUT, width=max(3, int(6 * s)))
    # clip
    d.rounded_rectangle((cx + w / 2 - 6 * s, top + 40 * s, cx + w / 2 + 26 * s, top + 220 * s), radius=int(14 * s),
                        fill=mix(col, WHITE, 0.35), outline=OUT, width=max(4, int(6 * s)))
    # shine
    d.line([(cx - w * 0.28, top + 60 * s), (cx - w * 0.28, top + 150 * s)], fill=mix(col, WHITE, 0.55),
           width=max(4, int(10 * s)))
    # vent hole on the dome
    if hole_glow > 0:
        rr = (40 + 10 * math.sin(G * 10)) * s * hole_glow
        E(d, cx, top + 26 * s, rr, rr * 0.7, YEL, 0)
    E(d, cx, top + 26 * s, 17 * s, 11 * s, OUT, 0)
    for k in range(bites):
        bx = cx - w / 2 + 14 * s + k * 32 * s
        d.arc((bx - 14 * s, by - 70 * s, bx + 14 * s, by - 46 * s), 180, 360, fill=OUT, width=max(3, int(5 * s)))
    if face_on:
        face(d, cx, top + h * 0.5, s, G, mood, look, ph)


def pen_h(d, cx, cy, L_, s, G, ink=1.0, hole_glow=0.0, face_on=False, mood='happy', tilt=0.0):
    """horizontal see-through pen: tip on the left, ink tube inside, vent hole on the side"""
    h = 64 * s
    x0, x1 = cx - L_ / 2, cx + L_ / 2
    # tip cone
    d.polygon([(x0, cy - h * 0.75), (x0, cy + h * 0.75), (x0 - 90 * s, cy + 10 * s), (x0 - 90 * s, cy - 10 * s)],
              fill=WHITE, outline=OUT, width=OW)
    E(d, x0 - 96 * s, cy, 10 * s, 10 * s, STEEL, 5)
    # barrel (six-sided look)
    d.rounded_rectangle((x0, cy - h, x1, cy + h), radius=int(26 * s), fill=GLASS, outline=OUT, width=OW)
    d.line([(x0 + 20, cy - h * 0.55), (x1 - 20, cy - h * 0.55)], fill=WHITE, width=max(4, int(9 * s)))
    # ink tube
    d.rounded_rectangle((x0 - 10, cy - 14 * s, x1 - 40 * s, cy + 14 * s), radius=int(12 * s), fill=WHITE, outline=OUT,
                        width=max(3, int(5 * s)))
    ink_x = lerp(x0 - 6, x1 - 44 * s, clamp(ink))
    if ink > 0.02:
        d.rounded_rectangle((x0 - 6, cy - 9 * s, ink_x, cy + 9 * s), radius=int(8 * s), fill=INK)
    # end plug
    d.rounded_rectangle((x1 - 10, cy - h * 0.8, x1 + 50 * s, cy + h * 0.8), radius=int(18 * s), fill=BLUE, outline=OUT,
                        width=OW)
    # side vent hole
    hx = cx + L_ * 0.12
    if hole_glow > 0:
        rr = (34 + 8 * math.sin(G * 10)) * s * hole_glow
        E(d, hx, cy + h * 0.35, rr, rr * 0.8, YEL, 0)
    E(d, hx, cy + h * 0.35, 11 * s, 11 * s, OUT, 0)
    if face_on:
        face(d, cx - L_ * 0.18, cy - 6 * s, s * 0.9, G, mood)
    return hx, cy + h * 0.35


def pen_v(d, cx, by, s, sx, sy, G, mood='happy', shades=False, ph=0.0):
    """vertical pen character (cap off), tip at the bottom"""
    if sx <= 0.01: return
    w = 130 * s * sx; h = 420 * s * sy
    top = by - h
    d.polygon([(cx - w * 0.45, by), (cx + w * 0.45, by), (cx + 10 * s, by + 80 * s), (cx - 10 * s, by + 80 * s)],
              fill=WHITE, outline=OUT, width=OW)
    E(d, cx, by + 86 * s, 9 * s, 9 * s, STEEL, 4)
    d.rounded_rectangle((cx - w / 2, top, cx + w / 2, by), radius=int(24 * s), fill=GLASS, outline=OUT, width=OW)
    d.rounded_rectangle((cx - 12 * s, top + 30 * s, cx + 12 * s, by + 20 * s), radius=int(10 * s), fill=INK)
    d.rounded_rectangle((cx - w * 0.42, top - 40 * s, cx + w * 0.42, top + 10 * s), radius=int(14 * s), fill=BLUE,
                        outline=OUT, width=OW)
    E(d, cx + w * 0.3, top + h * 0.32, 8 * s, 8 * s, OUT, 0)  # side hole
    d.rounded_rectangle((cx - w * 0.44, top + h * 0.38, cx + w * 0.44, top + h * 0.68), radius=int(22 * s),
                        fill=WHITE, outline=OUT, width=max(3, int(5 * s)))
    face(d, cx, top + h * 0.5, s * 0.82, G, mood, ph=ph, shades=shades)


def mouth(d, cx, cy, s, op):
    """big cartoon mouth with teeth, op = 0 (closed) .. 1 (open)"""
    w, h = 300 * s, (40 + 150 * op) * s
    d.ellipse((cx - w - 14, cy - h - 30 * s, cx + w + 14, cy + h + 30 * s), fill=LIP, outline=OUT, width=OW)
    d.ellipse((cx - w + 30 * s, cy - h, cx + w - 30 * s, cy + h), fill=(110, 26, 50), outline=OUT, width=6)
    if op > 0.15:
        E(d, cx, cy + h * 0.55, w * 0.45, h * 0.35, PINK, 0)
    for k in range(5):
        tx = cx - w * 0.6 + k * w * 0.3
        d.rounded_rectangle((tx - 26 * s, cy - h - 4, tx + 26 * s, cy - h + 36 * s), radius=int(8 * s), fill=WHITE,
                            outline=OUT, width=4)
        d.rounded_rectangle((tx - 26 * s, cy + h - 36 * s, tx + 26 * s, cy + h + 4), radius=int(8 * s), fill=WHITE,
                            outline=OUT, width=4)


def puff(d, x, y, r, a=1.0):
    for dx, dy, k in ((-0.6, 0.1, 0.7), (0.6, 0.1, 0.7), (0, -0.25, 1.0)):
        E(d, x + dx * r, y + dy * r, r * k, r * k * 0.85, A(WHITE, a), 5, A(OUT, a))
    E(d, x, y + 0.1 * r, r * 0.8, r * 0.5, A(WHITE, a), 0)


def arrow(d, x0, y0, x1, y1, col, w=22):
    ang = math.atan2(y1 - y0, x1 - x0)
    hx, hy = x1 - math.cos(ang) * 40, y1 - math.sin(ang) * 40
    d.line([(x0, y0), (hx, hy)], fill=OUT, width=w + 14)
    d.line([(x0, y0), (hx, hy)], fill=col, width=w)
    pts = [(x1, y1), (hx + math.cos(ang + 1.57) * 40, hy + math.sin(ang + 1.57) * 40),
           (hx + math.cos(ang - 1.57) * 40, hy + math.sin(ang - 1.57) * 40)]
    d.polygon(pts, fill=col, outline=OUT, width=6)


def gauge(d, cx, cy, r, val, label_col):
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=WHITE, outline=OUT, width=OW)
    d.line([(cx - r, cy), (cx + r, cy)], fill=OUT, width=OW)
    for k in range(7):
        a = math.pi + k * math.pi / 6
        d.line([(cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78),
                (cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92)], fill=OUT, width=5)
    d.arc((cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7), 255, 285, fill=MINT, width=16)
    a = math.pi + val * math.pi
    d.line([(cx, cy), (cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72)], fill=label_col, width=10)
    E(d, cx, cy, 14, 14, OUT, 0)


def globe(d, cx, cy, r, G):
    E(d, cx, cy, r, r, GLOBE, OW + 2)
    rnd = random.Random(3)
    for k in range(6):
        a = G * 0.6 + k * 1.05
        x = cx + math.sin(a) * r * 0.6
        if math.cos(a) < -0.2: continue
        y = cy + rnd.uniform(-0.6, 0.6) * r
        rr = r * rnd.uniform(0.16, 0.28) * (0.5 + 0.5 * math.cos(a))
        E(d, x, y, rr, rr * 0.75, LAND, 5)
    d.arc((cx - r, cy - r * 0.35, cx + r, cy + r * 0.35), 0, 180, fill=mix(GLOBE, OUT, 0.3), width=5)
    face(d, cx, cy - 10, r / 150, G, 'happy', ph=1.3)


def no_sign(d, cx, cy, r, q):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=OUT, width=int(60 * q) + 1)
    d.ellipse((cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10), outline=CORAL, width=int(40 * q) + 1)
    a = math.radians(45)
    pts = [(cx - math.cos(a) * r * 0.9, cy - math.sin(a) * r * 0.9), (cx + math.cos(a) * r * 0.9, cy + math.sin(a) * r * 0.9)]
    d.line(pts, fill=OUT, width=int(60 * q) + 1)
    d.line(pts, fill=CORAL, width=int(40 * q) + 1)


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-2.45 Ever 0.1 / tiny 0.7 / hole 1.2 / pen 1.7 / cap 2.0
    show(L, ct('EVER NOTICED', 70, CREAM), CX, 320, t, 0.05)
    wob(L, 'THE TINY HOLE', 104, CORAL, CX, 460, t, G, 0.65)
    q = eback(p(t, 0.0, 0.6), 2.0)
    by = 1420 + (1 - q) * 700
    glow = eo(p(t, 1.15, 0.3))
    cap(d, CX, by, 1.6, G=G, mood='wow' if t > 1.2 else 'happy', hole_glow=glow, look=-0.4)
    if glow > 0:  # pointer arrow to the hole
        ay = by - 1.6 * 360 + 26 * 1.6
        bob = math.sin(G * 8) * 12
        arrow(d, CX + 300 + bob, ay - 120 + bob, CX + 70, ay - 10, YEL)
    show(L, chip('IN YOUR PEN CAP', SKY, 46, WHITE), CX, 1560, t, 1.7)


def s2(L, d, t, G, T):  # 2.45-6.2 not 0.35 / drying 0.85 / ink 1.35 / might 1.95 / save 2.65 / life 3.05
    A_ = clamp((1.95 - t) / 0.3)
    if A_ > 0:
        show(L, ct('NOT FOR DRYING INK', 76, CREAM), CX, 330, t, 0.3, s1=1.75)
        sq = squash(p(t, 0.0, 0.5))
        if sq[0] > 0:
            # cartoon hair dryer blowing on an ink blot
            hx, hy = CX - 170, 900
            d.rounded_rectangle((hx - 150 * sq[0], hy - 90 * sq[1], hx + 120 * sq[0], hy + 90 * sq[1]), radius=80,
                                fill=MINT, outline=OUT, width=OW)
            d.rounded_rectangle((hx + 100 * sq[0], hy - 60 * sq[1], hx + 200 * sq[0], hy + 60 * sq[1]), radius=20,
                                fill=mix(MINT, OUT, 0.2), outline=OUT, width=OW)
            d.rounded_rectangle((hx - 90, hy + 60, hx - 20, hy + 260 * sq[1]), radius=24, fill=MINT, outline=OUT,
                                width=OW)
            for k in range(3):
                y = hy - 40 + k * 40
                x = hx + 230 + ((G * 400 + k * 50) % 120)
                d.line([(x, y), (x + 60, y)], fill=A(OUT, 0.8), width=8)
            bx, by = CX + 260, 900
            pts = [(bx + math.cos(a) * (70 + 18 * math.sin(a * 5 + G * 3)), by + math.sin(a) * (60 + 14 * math.sin(a * 4)))
                   for a in [i * math.pi / 30 for i in range(60)]]
            d.polygon(pts, fill=INK, outline=OUT, width=6)
        if t > 0.85:  # big X
            xq = eo(p(t, 0.85, 0.3))
            for a_, b_ in (((CX - 300, 700), (CX + 300, 1120)), ((CX + 300, 700), (CX - 300, 1120))):
                x1 = lerp(a_[0], b_[0], xq); y1 = lerp(a_[1], b_[1], xq)
                d.line([a_, (x1, y1)], fill=A(OUT, A_), width=54)
                d.line([a_, (x1, y1)], fill=A(CORAL, A_), width=34)
    if t > 1.85:
        show(L, ct('IT COULD', 84, CREAM), CX, 330, t, 1.9)
        show(L, burst('SAVE A LIFE!', 84, YEL, tcol=CORAL, pad=0.95), CX, 520, t, 2.6)
        sq = squash(p(t, 1.9, 0.5))
        hover = math.sin(G * 4) * 20
        cap(d, CX, 1440 + hover, 1.35, sq[0], sq[1], G=G, mood='happy', cape=True, hole_glow=0.6 if t > 2.6 else 0)
        if t > 2.6:
            for k in range(8):
                a = k * math.pi / 4 + G
                rr = 330 + 20 * math.sin(G * 6 + k)
                x, y = CX + math.cos(a) * rr, 1180 + math.sin(a) * rr * 0.6
                d.line([(x - 14, y), (x + 14, y)], fill=YEL, width=8)
                d.line([(x, y - 14), (x, y + 14)], fill=YEL, width=8)


def s3(L, d, t, G, T):  # 6.2-9.1 People 0.1 / chew 0.5 / pen caps 0.9 / all the time 1.7-2.5
    show(L, ct('PEOPLE CHEW', 92, CREAM), CX, 330, t, 0.05)
    show(L, ct('PEN CAPS', 110, SKY), CX, 460, t, 0.85)
    op = 0.5 + 0.5 * math.sin(G * 9) if t > 0.5 else 0.2
    sq = squash(p(t, 0.0, 0.5))
    if sq[0] > 0:
        mouth(d, CX, 1150, 1.2 * sq[0], op)
    # cap gets nibbled, sideways in the mouth
    if t > 0.4:
        jig = math.sin(G * 9) * 10
        bites = min(4, int((t - 0.5) * 3))
        cap(d, CX + 40, 1140 + jig, 0.75, G=G, mood='worried', bites=max(0, bites), look=0.6)
    show(L, burst('ALL THE TIME!', 64, MINT, tcol=WHITE, pad=0.9), CX, 1540, t, 1.65)
    for k in range(3):
        if t > 0.6 + k * 0.5:
            q = p(t, 0.6 + k * 0.5, 0.6)
            place(L, ct('CHOMP', 44, YEL), CX + (k - 1) * 300, 780 - q * 80 + (k % 2) * 40, a=clamp((1 - q) * 3))


def s4(L, d, t, G, T):  # 9.1-12.95 once in a while 0.4-1.6 / breathed in 2.2-2.8 / by accident 2.8-3.8
    show(L, ct('ONCE IN A WHILE...', 76, CREAM), CX, 320, t, 0.4)
    # soft cartoon tube = airway
    sq = squash(p(t, 0.0, 0.5))
    if sq[0] > 0:
        tw = 170 * sq[0]
        d.rounded_rectangle((CX - tw - 40, 560, CX + tw + 40, 1620), radius=120, fill=PINK, outline=OUT, width=OW)
        d.rounded_rectangle((CX - tw, 600, CX + tw, 1660), radius=100, fill=mix(PINK, WHITE, 0.55), outline=OUT,
                            width=6)
        for k in range(6):
            yy = 680 + k * 160
            d.arc((CX - tw, yy - 30, CX + tw, yy + 30), 20, 160, fill=mix(PINK, OUT, 0.3), width=7)
        show(L, chip('AIRWAY', PINK, 40), CX + 320, 900, t, 0.3)
    # cap tumbles down the tube on "breathed in"
    q = eio(p(t, 2.1, 1.0))
    if t > 2.0:
        y = lerp(480, 1180, q)
        cap(d, CX, y + 250, 0.7, G=G, mood='wow', look=0.0)
    show(L, burst('OOPS!', 90, CORAL, tcol=WHITE, pad=0.9), CX + 230, 600, t, 2.2)
    if t > 2.8:  # warning triangle
        wq = squash(p(t, 2.8, 0.5))
        if wq[0] > 0:
            tx, ty, rr = 220, 1300, 110 * wq[0]
            d.polygon([(tx, ty - rr), (tx + rr * 1.1, ty + rr * 0.8), (tx - rr * 1.1, ty + rr * 0.8)], fill=YEL,
                      outline=OUT, width=OW)
            place(L, ct('!', int(90 * wq[0]) + 1, OUT, sw=0), tx, ty + 15)
    show(L, ct('BY ACCIDENT', 84, CORAL), CX, 1500, t, 2.85)


def s5(L, d, t, G, T):  # 12.95-20.65 little hole 1.55 / lets air 2.35 / squeeze through 2.95-3.85 / so the cap 4.05 / less likely 4.85 / block 5.65 / airway 6.45 / completely 6.85
    show(L, ct('THE HOLE', 96, CREAM), CX, 320, t, 1.5)
    show(L, ct('LETS AIR THROUGH!', 80, MINT), CX, 440, t, 2.35)
    tw = 170
    d.rounded_rectangle((CX - tw - 40, 560, CX + tw + 40, 1340), radius=120, fill=PINK, outline=OUT, width=OW)
    d.rounded_rectangle((CX - tw, 600, CX + tw, 1380), radius=100, fill=mix(PINK, WHITE, 0.55), outline=OUT, width=6)
    # air puffs flow upward through the cap's vent
    if t > 2.3:
        for k in range(6):
            lf = ((t - 2.3) * 0.7 + k / 6) % 1
            y = lerp(1320, 620, lf)
            r = 30 if 820 < y < 1140 else 46
            x = CX + math.sin(G * 3 + k) * (6 if 820 < y < 1140 else 40)
            puff(d, x, y, r * 0.8, a=clamp(min(lf, 1 - lf) * 5))
    # cap stuck in the tube (behind puffs at the vent: draw cap first then the puffs over the hole)
    cap(d, CX, 1150, 0.8, G=G, mood='worried' if t < 2.3 else 'happy', hole_glow=eo(p(t, 1.5, 0.4)))
    if t > 2.3:  # puff popping out of the vent
        lf = ((t - 2.3) * 1.4) % 1
        puff(d, CX, 860 - lf * 140, 22 + lf * 20, a=clamp((1 - lf) * 2))
    show(L, burst('SQUEEZE!', 60, YEL, tcol=SKY, pad=0.8), CX + 300, 760, t, 2.95, s1=4.6)
    if t > 4.0:
        show(L, ct('LESS LIKELY', 70, CREAM), CX, 1440, t, 4.8)
        show(L, chip('TO BLOCK THE AIRWAY', WHITE, 42), CX, 1550, t, 5.6)
        cq = squash(p(t, 6.4, 0.5))
        if cq[0] > 0:
            cx_, cy_ = CX + 330, 1020
            E(d, cx_, cy_, 90 * cq[0], 90 * cq[1], MINT, OW)
            d.line([(cx_ - 40, cy_), (cx_ - 10, cy_ + 32), (cx_ + 45, cy_ - 35)], fill=WHITE, width=18, joint='curve')


def s6(L, d, t, G, T):  # 20.65-28.45 big deal 0.75 / international 1.65 / safety standard 2.35-3.35 / asks for caps 3.35 / let air through 4.35 / especially 5.45 / pens kids 6.25 / use 7.15
    A_ = clamp((5.5 - t) / 0.3)
    if A_ > 0:
        show(L, chip('BIG DEAL!', YEL, 50), CX, 300, t, 0.7, s1=5.2)
        show(L, ct('INTERNATIONAL', 86, SKY), CX, 430, t, 1.6, s1=5.2)
        show(L, ct('SAFETY STANDARD', 80, CORAL), CX, 545, t, 2.3, s1=5.2)
        gq = squash(p(t, 1.55, 0.5))
        if gq[0] > 0:
            globe(d, CX - 190, 920 + (1 - A_) * 200, 170 * gq[0], G)
        # rule book with a ribbon seal
        bq = squash(p(t, 2.3, 0.5))
        if bq[0] > 0:
            bx, by = CX + 200, 950 + (1 - A_) * 200
            bw, bh = 150 * bq[0], 200 * bq[1]
            d.rounded_rectangle((bx - bw + 12, by - bh + 12, bx + bw + 12, by + bh + 12), radius=20, fill=OUT)
            d.rounded_rectangle((bx - bw, by - bh, bx + bw, by + bh), radius=20, fill=PAPER, outline=OUT, width=OW)
            for k in range(5):
                d.line([(bx - bw * 0.7, by - bh * 0.6 + k * bh * 0.22), (bx + bw * 0.7, by - bh * 0.6 + k * bh * 0.22)],
                       fill=SKY, width=9)
            E(d, bx + bw * 0.5, by + bh * 0.65, 44 * bq[0], 44 * bq[0], CORAL, 6)
            d.polygon([(bx + bw * 0.4, by + bh * 0.8), (bx + bw * 0.3, by + bh + 50), (bx + bw * 0.5, by + bh + 30)],
                      fill=CORAL, outline=OUT, width=5)
        if t > 3.35:  # stamp slams on "asks for caps"
            q = p(t, 3.35, 0.3)
            st = ct('VENTED CAPS', 74, MINT).rotate(10, expand=True, resample=Image.BICUBIC)
            place(L, st, CX, 1290, a=clamp(q * 3) * A_, s=lerp(2.0, 1.0, eo(q)))
        if t > 4.3:
            for k in range(4):
                lf = ((t - 4.3) * 0.9 + k / 4) % 1
                puff(d, CX - 300 + k * 200, 1480 - lf * 100, 26, a=clamp(min(lf, 1 - lf) * 4) * A_)
    if t > 5.3:
        show(L, ct('ESPECIALLY', 84, CREAM), CX, 330, t, 5.4)
        show(L, ct("ON KIDS' PENS", 92, YEL), CX, 450, t, 6.2)
        # pencil cup with three happy caps
        cq = squash(p(t, 5.4, 0.5))
        if cq[0] > 0:
            for k, col in enumerate((CORAL, MINT, BLUE)):
                bob = math.sin(G * 5 + k * 1.7) * 18
                cap(d, CX - 190 + k * 190, 1180 + bob, 0.75 * cq[0], G=G, mood='happy', col=col, ph=k * 0.9,
                    hole_glow=0.5)
            d.polygon([(CX - 330, 1100), (CX + 330, 1100), (CX + 280, 1500), (CX - 280, 1500)], fill=YEL, outline=OUT,
                      width=OW + 2)
            for k in range(4):
                d.ellipse((CX - 240 + k * 160, 1260, CX - 200 + k * 160, 1300), fill=CORAL, outline=OUT, width=4)


def s7(L, d, t, G, T):  # 28.45-30.5 second 0.65 / secret 1.15 / hole 1.55
    show(L, ct('AND THERE IS A...', 66, CREAM), CX, 300, t, 0.05)
    show(L, burst('SECOND', 96, YEL, tcol=CORAL, pad=0.9), CX, 580, t, 0.6)
    wob(L, 'SECRET HOLE!', 110, SKY, CX, 830, t, G, 1.1)
    sq = squash(p(t, 0.2, 0.5))
    sneak = math.sin(G * 3) * 40
    pen_v(d, CX + sneak, 1420, 0.95, sq[0], sq[1], G, mood='happy', shades=True)


def s8(L, d, t, G, T):  # 30.5-34.1 many 0.4 / see-through 0.7 / pens 1.1 / side 2.5 / tube 3.0
    show(L, ct('ON MANY', 76, CREAM), CX, 320, t, 0.35)
    show(L, ct('SEE-THROUGH PENS', 84, SKY), CX, 440, t, 0.7)
    q = eback(p(t, 0.1, 0.6), 1.5)
    px = CX + 40 + (1 - q) * 900
    hx, hy = pen_h(d, px, 900, 640, 1.2, G, ink=0.9, hole_glow=eo(p(t, 2.4, 0.3)))
    if t > 2.4:  # magnifier zooms onto the side hole
        mq = eback(p(t, 2.4, 0.5), 1.5)
        mx, my = hx, hy + 260
        r = 150 * mq
        if r > 4:
            d.line([(mx + r * 0.7, my + r * 0.7), (mx + r * 1.3, my + r * 1.3)], fill=OUT, width=60)
            d.line([(mx + r * 0.72, my + r * 0.72), (mx + r * 1.28, my + r * 1.28)], fill=YEL, width=40)
            E(d, mx, my, r + 12, r + 12, OUT, 0)
            E(d, mx, my, r, r, GLASS, 0)
            E(d, mx, my, r * 0.3, r * 0.3, OUT, 0)
            E(d, mx, my, r + 2, r + 2, None, 8, WHITE)
            d.line([(hx, hy + 20), (mx, my - r - 10)], fill=OUT, width=6)
    show(L, ct('IN THE SIDE!', 92, CORAL), CX, 1500, t, 2.95)


def s9(L, d, t, G, T):  # 34.1-40.55 ink 0.4 / flows out 0.7 / air sneaks in 1.6-2.6 / keeping 2.9 / pressure 3.4 / equal 3.9 / ink doesn't get stuck 4.8-6.3
    ink = 0.9 - 0.25 * eio(p(t, 0.5, 5.5))
    hx, hy = pen_h(d, CX + 60, 700, 640, 1.2, G, ink=ink, hole_glow=0.5 if t > 1.5 else 0.0)
    # tip writes a squiggle line underneath
    if t > 0.5:
        n = int(clamp((t - 0.5) / 5.0) * 60) + 2
        pts = [(200 + i * 12, 880 + 40 * math.sin(i * 0.5)) for i in range(n)]
        d.line(pts, fill=INK, width=12, joint='curve')
    show(L, chip('INK OUT', INK, 44, WHITE), 250, 560, t, 0.5)
    if t > 1.55:
        show(L, chip('AIR IN', MINT, 44), hx + 140, 520, t, 1.55)
        for k in range(3):
            lf = ((t - 1.55) * 0.9 + k / 3) % 1
            puff(d, hx + 40 - 0 * lf, hy + 220 - lf * 200, 30 * (1 - lf * 0.5), a=clamp(min(lf, 1 - lf) * 5))
    if t > 2.85:
        show(L, ct('PRESSURE', 84, CREAM), CX, 1030, t, 2.9)
        for k, (lab, x) in enumerate((('INSIDE', 300), ('OUTSIDE', 740))):
            gq = squash(p(t, 3.0 + k * 0.2, 0.5))
            if gq[0] > 0:
                v = 0.5 + (0.25 * (1 - eio(p(t, 3.8, 0.6))) * (1 if k == 0 else -1)) + 0.02 * math.sin(G * 7 + k)
                gauge(d, x, 1330, 150 * gq[0], v, CORAL)
                show(L, chip(lab, WHITE, 36), x, 1400, t, 3.0 + k * 0.2)
        show(L, ct('=', 110, MINT), CX, 1270, t, 3.9)
    show(L, burst('NO STUCK INK!', 62, YEL, tcol=CORAL, pad=0.85), CX, 1580, t, 4.8)


def s10(L, d, t, G, T):  # 40.55-43.7 Still 0.25 / please 1.15 / don't chew 1.55 / pen caps 2.25
    show(L, ct('STILL...', 96, CREAM), CX, 320, t, 0.2)
    wob(L, "PLEASE DON'T CHEW!", 80, CORAL, CX, 450, t, G, 1.1)
    op = 0.5 + 0.5 * math.sin(G * 8)
    sq = squash(p(t, 0.1, 0.5))
    if sq[0] > 0:
        mouth(d, CX, 950, 0.7 * sq[0], op * (1 - eo(p(t, 1.5, 0.4))))
    if t > 1.5:
        no_sign(d, CX, 950, 290, eo(p(t, 1.5, 0.3)))
    # relieved cap
    sx, sy = squash(p(t, 2.2, 0.5))
    cap(d, CX, 1620, 0.6, sx, sy, G=G, mood='happy')
    if t > 2.4:
        for k in range(2):
            drop_y = 1290 + ((t - 2.4) * 300 + k * 60) % 120
            E(d, CX + 120, drop_y, 12, 18, SKY, 4)


def s11(L, d, t, G, T):  # 43.7-45.65 Did you know 0.2 / second hole 1.0-1.8
    show(L, bubble('Did you know about the SECOND hole?', 64, 660), CX, 520, t, 0.15)
    sx, sy = squash(p(t, 0.05, 0.5))
    cap(d, CX - 180, 1420 + math.sin(G * 4) * 12, 0.95, sx, sy, G=G, mood='wow' if t > 1.0 else 'happy', look=0.6)
    pen_v(d, CX + 170, 1360 + math.sin(G * 4 + 1.5) * 12, 0.95, sx, sy, G, mood='happy', ph=0.7)
    show(L, chip('TELL ME IN THE COMMENTS', YEL, 40), CX, 1620, t, 0.9)


def s12(L, d, t, G, T):  # 45.65-48.4 Follow 0.15 / fun fact 0.95 / every day 1.65
    show(L, ct('FOLLOW', 150, CORAL), CX, 360, t, 0.1)
    show(L, ct('for a fun fact', 74, CREAM, path=F_COM, sw=7), CX, 520, t, 0.9, kind='rise')
    wob(L, 'EVERY DAY!', 120, MINT, CX, 660, t, G, 1.6)
    sx, sy = squash(p(t, 0.1, 0.5))
    for k, fx in enumerate((CX - 190, CX + 190)):
        hop = abs(math.sin(G * 4.5 + k * 1.5)) * 40
        if k == 0:
            cap(d, fx, 1500 - hop, 1.0, sx, sy * (1 + 0.04 * math.sin(G * 9)), G=G, mood='happy', hole_glow=0.4)
        else:
            pen_v(d, fx, 1420 - hop, 0.95, sx, sy, G, mood='happy', ph=0.4)
    if t > 1.6:
        rnd = random.Random(5)
        for k in range(30):
            x0 = rnd.uniform(120, 920); vy = rnd.uniform(200, 420); ph = rnd.uniform(0, 6)
            y = 760 + (t - 1.6) * vy
            x = x0 + 30 * math.sin(G * 3 + ph)
            d.rectangle((x - 9, y - 5, x + 9, y + 5), fill=[YEL, MINT, CORAL, SKY][k % 4], outline=OUT, width=2)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
CUTS = [0.0, 2.45, 6.20, 9.10, 12.95, 20.65, 28.45, 30.50, 34.10, 40.55, 43.70, 45.65, 48.40]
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
