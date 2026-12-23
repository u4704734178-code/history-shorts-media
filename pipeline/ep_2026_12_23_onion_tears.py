"""Why onions make you cry (18:00 slot, 2026-12-23, EVERYDAY FUN FACTS, cartoon style).
Look: bright flat palette, rotating sunburst backgrounds that change colour per scene, thick dark outlines, Archivo
Black outlined captions + Comic Relief bubbles. Devices: an original ONION CHARACTER (dot eyes, boxing gloves,
goggles), a MAGNIFIER cutaway with two separate 'pockets', a KNIFE CHOP with a CHOP! starburst, a MIX swirl that turns
into an angry GAS CLOUD, an ENZYME blob, a WANTED-style 'TEAR FACTOR' banner, a giant cartoon EYE, an icon EQUATION
(gas + water = ?!), TEAR FOUNTAINS with a rising puddle, a SHIELD vs a chomping MOUTH, a film CAMERA + slow-mo SCREEN
with frame counter, a SPEEDOMETER to 40 m/s, a BAR RACE vs a cough, a PRO-TIP CHECKLIST card, question bubble, CTA.
Usage: python3 ep_2026_12_23_onion_tears.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, functools, random
from PIL import Image, ImageDraw, ImageFont
import render as R
from render import place, p, eo, eio, eback, clamp, CX, W, H

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-23-1800')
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


# ---------- background ----------
def make_bg():
    return Image.new('RGBA', (W, H), BGS[0] + (255,))


def scene_of(G):
    for i in range(len(CUTS) - 1):
        if G < CUTS[i + 1]: return i
    return len(CUTS) - 2


def dust(G):
    si = scene_of(G)
    base = BGS[si]
    lay = Image.new('RGBA', (W, H), base + (255,))
    d = ImageDraw.Draw(lay)
    dark = mix(base, WHITE, 0.45)
    cx, cy = CX, 900
    n = 16
    a0 = G * 0.12
    for k in range(n):
        a1 = a0 + 2 * math.pi * k / n
        a2 = a1 + math.pi / n
        d.polygon([(cx, cy), (cx + math.cos(a1) * 2200, cy + math.sin(a1) * 2200),
                   (cx + math.cos(a2) * 2200, cy + math.sin(a2) * 2200)], fill=dark + (255,))
    rnd = random.Random(si * 7 + 1)
    for k in range(14):
        x = rnd.uniform(70, W - 70); y = rnd.uniform(150, H - 150)
        r = rnd.uniform(6, 13)
        col = [YEL, MINT, CORAL, SKY][k % 4]
        yy = y + 14 * math.sin(G * 1.5 + k)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=col + (200,))
    return lay


R.make_bg = make_bg
R.dust = dust


# ---------- characters & props ----------
def teardrop(m=0.9, k=1.0, n=90, t0=0.0, t1=2 * math.pi):
    pts = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        pts.append((k * math.sin(t) * abs(math.sin(t / 2)) ** m / 0.78, math.cos(t)))
    return pts


def onion(d, cx, by, s=1.0, sx=1.0, sy=1.0, mood='happy', G=0.0, gloves=0.0, goggles=0.0, shield=0.0, wave=0.0,
          blink=True):
    if sx <= 0.01: return
    r = 120 * s * sx
    hh = 290 * s * sy
    top = by - hh
    def P(u, v): return (cx + u * r, by - hh / 2 - v * hh / 2)
    # sprout
    tip = P(0, 1)
    for ang, ln in ((-0.35, 70), (0.3, 60)):
        ex = tip[0] + math.sin(ang) * ln * s; ey = tip[1] - math.cos(ang) * ln * s
        d.line([tip, (ex, ey)], fill=OUT, width=int(26 * s))
        d.line([tip, (ex, ey)], fill=GREEN, width=int(12 * s))
    # roots
    for k in (-1, 0, 1):
        x0 = cx + k * 18 * s
        d.line([(x0, by - 4), (x0 + k * 14 * s, by + 26 * s), (x0 + k * 6 * s, by + 40 * s)], fill=OUT, width=int(9 * s))
    body = [P(u, v) for u, v in teardrop(0.9)]
    d.polygon(body, fill=ONI, outline=OUT, width=OW)
    for k in (0.45, 0.78):
        for t0, t1 in ((0.15, math.pi - 0.1), (math.pi + 0.1, 2 * math.pi - 0.15)):
            d.line([P(u, v) for u, v in teardrop(0.9, k, 40, t0, t1)], fill=ONI_L, width=max(3, int(7 * s)))
    # face
    fy = by - hh * 0.40
    ex = 40 * s * sx
    bl = blink and (G % 3.1) < 0.12
    for sgn in (-1, 1):
        x = cx + sgn * ex
        if bl:
            d.line([(x - 13 * s, fy), (x + 13 * s, fy)], fill=OUT, width=int(7 * s))
        else:
            E(d, x, fy, 15 * s, 19 * s, OUT, 0)
            E(d, x + 5 * s, fy - 7 * s, 5 * s, 5 * s, WHITE, 0)
        if mood == 'angry':
            d.line([(x - sgn * 24 * s, fy - 40 * s), (x + sgn * 16 * s, fy - 24 * s)], fill=OUT, width=int(9 * s))
    E(d, cx - 70 * s * sx, fy + 26 * s, 15 * s, 9 * s, (236, 120, 170), 0)
    E(d, cx + 70 * s * sx, fy + 26 * s, 15 * s, 9 * s, (236, 120, 170), 0)
    my = fy + 34 * s
    if mood == 'angry':
        d.line([(cx - 26 * s, my + 8 * s), (cx, my - 2 * s), (cx + 26 * s, my + 8 * s)], fill=OUT, width=int(8 * s))
    elif mood == 'wow':
        E(d, cx, my + 6 * s, 16 * s, 20 * s, (120, 30, 60), int(6 * s))
    else:
        d.chord((cx - 30 * s, my - 22 * s, cx + 30 * s, my + 26 * s), 0, 180, fill=(120, 30, 60), outline=OUT,
                width=int(6 * s))
    if goggles > 0:
        gs = goggles
        d.line([(cx - r * 0.95, fy), (cx + r * 0.95, fy)], fill=OUT, width=int(16 * s))
        d.line([(cx - r * 0.95, fy), (cx + r * 0.95, fy)], fill=CORAL, width=int(8 * s))
        for sgn in (-1, 1):
            E(d, cx + sgn * ex, fy, 34 * s * gs, 32 * s * gs, (190, 230, 255, 200), int(9 * s))
            d.line([(cx + sgn * ex - 12 * s * gs, fy - 14 * s * gs), (cx + sgn * ex, fy - 20 * s * gs)], fill=WHITE,
                   width=int(5 * s))
    if gloves > 0:
        for sgn, ph in ((-1, 0.0), (1, math.pi)):
            jab = max(0, math.sin(G * 9 + ph)) * 50 * s
            gx = cx + sgn * (r * 1.05 + jab * 0.4); gy = by - hh * 0.35 - jab * 0.5
            d.line([(cx + sgn * r * 0.8, by - hh * 0.3), (gx, gy)], fill=OUT, width=int(10 * s))
            E(d, gx, gy, 40 * s * gloves, 36 * s * gloves, CORAL, OW)
            E(d, gx - sgn * 18 * s, gy - 18 * s, 10 * s, 7 * s, (255, 150, 170), 0)
    if shield > 0:
        sxc = cx + r * 0.9; syc = by - hh * 0.38
        sw_ = 95 * s * shield; sh_ = 120 * s * shield
        pts = [(sxc - sw_, syc - sh_ * 0.7), (sxc + sw_, syc - sh_ * 0.7), (sxc + sw_, syc + sh_ * 0.1),
               (sxc, syc + sh_), (sxc - sw_, syc + sh_ * 0.1)]
        d.polygon(pts, fill=SKY, outline=OUT, width=OW)
        sp = [(sxc + math.cos(-math.pi / 2 + k * math.pi / 5) * (38 if k % 2 == 0 else 16) * s * shield,
               syc - 10 * s + math.sin(-math.pi / 2 + k * math.pi / 5) * (38 if k % 2 == 0 else 16) * s * shield)
              for k in range(10)]
        d.polygon(sp, fill=YEL, outline=OUT, width=5)
    if wave > 0:
        a = -0.6 + 0.5 * math.sin(G * 8)
        x0, y0 = cx - r * 0.85, by - hh * 0.3
        x1, y1 = x0 - math.cos(a) * 80 * s, y0 + math.sin(a) * 80 * s - 50 * s
        d.line([(x0, y0), (x1, y1)], fill=OUT, width=int(12 * s))
        E(d, x1, y1, 22 * s, 22 * s, ONI_L, 7)


def drop(d, cx, cy, s, col=TEAR, a=1.0):
    pts = [(cx + u * 22 * s, cy - v * 30 * s) for u, v in teardrop(0.9)]
    d.polygon(pts, fill=A(col, a), outline=A(OUT, a), width=5)
    E(d, cx - 7 * s, cy - 2 * s, 4 * s, 6 * s, A(WHITE, a), 0)


def knife(d, x, y, ang, s=1.0):
    blade = [(-40, -34), (190, -34), (240, -16), (215, 28), (-40, 28)]
    handle = [(-200, -24), (-40, -24), (-40, 24), (-200, 24)]
    d.polygon(rot(handle, ang, x, y, s), fill=CORAL, outline=OUT, width=OW)
    d.polygon(rot(blade, ang, x, y, s), fill=STEEL, outline=OUT, width=OW)
    d.line(rot([(-20, -18), (180, -18)], ang, x, y, s), fill=WHITE, width=int(6 * s))
    for u in (-160, -90):
        cxp, cyp = rot([(u, 0)], ang, x, y, s)[0]
        E(d, cxp, cyp, 8 * s, 8 * s, YEL, 4)


def cloud(d, cx, cy, s, col=GAS, a=1.0, G=0.0, face='angry'):
    blobs = [(-90, 10, 70), (-30, -40, 85), (50, -30, 80), (100, 20, 65), (20, 40, 75), (-50, 45, 65)]
    blobs = [(cx + u * s + 6 * math.sin(G * 3 + k), cy + v * s + 5 * math.cos(G * 2.6 + k), rr * s)
             for k, (u, v, rr) in enumerate(blobs)]
    for x, y, rr in blobs:
        E(d, x, y, rr + OW, rr + OW, A(OUT, a), 0)
    for x, y, rr in blobs:
        E(d, x, y, rr, rr, A(col, a), 0)
    E(d, cx - 40 * s, cy - 55 * s, 24 * s, 14 * s, A(mix(col, WHITE, 0.5), a), 0)
    if face:
        fy = cy + 5 * s
        for sgn in (-1, 1):
            x = cx + sgn * 38 * s
            E(d, x, fy, 11 * s, 14 * s, A(OUT, a), 0)
            d.line([(x - sgn * 22 * s, fy - 34 * s), (x + sgn * 14 * s, fy - 20 * s)], fill=A(OUT, a), width=int(8 * s))
        d.line([(cx - 28 * s, fy + 38 * s), (cx - 10 * s, fy + 28 * s), (cx + 10 * s, fy + 38 * s),
                (cx + 28 * s, fy + 28 * s)], fill=A(OUT, a), width=int(7 * s))


def eye(d, cx, cy, s, open_=1.0, red=0.0, look=(0.0, 0.0)):
    w, h = 250 * s, 150 * s * open_
    top = [(cx + w * (2 * u - 1), cy - h * math.sin(math.pi * u)) for u in [i / 40 for i in range(41)]]
    bot = [(cx + w * (2 * u - 1), cy + h * 0.85 * math.sin(math.pi * u)) for u in [i / 40 for i in range(40, -1, -1)]]
    white = mix(WHITE, RED_T, red)
    d.polygon(top + bot, fill=white, outline=OUT, width=OW + 2)
    ir = min(95 * s, h * 0.8)
    ix, iy = cx + look[0] * 40 * s, cy + look[1] * 20 * s
    E(d, ix, iy, ir, ir, SKY, OW)
    E(d, ix, iy, ir * 0.48, ir * 0.48, OUT, 0)
    E(d, ix + ir * 0.35, iy - ir * 0.4, ir * 0.2, ir * 0.2, WHITE, 0)
    if red > 0:
        for k in range(4):
            x0 = cx - w * 0.9 + k * 18 * s
            d.line([(x0, cy + 8 * s * k - 10 * s), (x0 + 40 * s, cy + 6 * s * k), (x0 + 60 * s, cy - 6 * s)],
                   fill=A(CORAL, red), width=int(4 * s))
    d.polygon(top + bot, outline=OUT, width=OW + 2)
    for k, u in enumerate((0.3, 0.5, 0.7)):
        x0, y0 = cx + w * (2 * u - 1), cy - h * math.sin(math.pi * u)
        d.line([(x0, y0), (x0 + (u - 0.5) * 60 * s, y0 - 45 * s)], fill=OUT, width=int(10 * s))


def blob(d, cx, cy, r, col, G=0.0, ph=0.0, face=True):
    rr = r * (1 + 0.06 * math.sin(G * 6 + ph))
    E(d, cx, cy, rr * 1.05, rr * 0.95, col, OW)
    E(d, cx - rr * 0.35, cy - rr * 0.45, rr * 0.22, rr * 0.14, mix(col, WHITE, 0.55), 0)
    if face:
        for sgn in (-1, 1):
            E(d, cx + sgn * rr * 0.3, cy - rr * 0.05, rr * 0.11, rr * 0.14, OUT, 0)
        d.arc((cx - rr * 0.25, cy, cx + rr * 0.25, cy + rr * 0.35), 20, 160, fill=OUT, width=max(4, int(rr * 0.08)))


def hexgrid(d, cx, cy, R0, col, a=1.0):
    rr = 52
    for row in range(-8, 9):
        for c in range(-8, 9):
            x = cx + c * rr * 1.75 + (rr * 0.875 if row % 2 else 0)
            y = cy + row * rr * 1.5
            if (x - cx) ** 2 + (y - cy) ** 2 > (R0 - 62) ** 2: continue
            pts = [(x + math.cos(math.pi / 6 + k * math.pi / 3) * rr * 0.98,
                    y + math.sin(math.pi / 6 + k * math.pi / 3) * rr * 0.98) for k in range(6)]
            d.polygon(pts, fill=A(col, a), outline=A(mix(col, OUT, 0.35), a), width=4)


def mouth(d, cx, cy, s, gap, G=0.0):
    w = 120 * s
    for sgn in (-1, 1):
        y0 = cy + sgn * gap * s
        box = (cx - w, y0 - w * 0.75, cx + w, y0 + w * 0.75)
        if sgn < 0:
            d.chord(box, 180, 360, fill=CORAL, outline=OUT, width=OW)
            for k in range(5):
                x = cx - w * 0.8 + k * w * 0.4
                d.polygon([(x - 18 * s, y0), (x + 18 * s, y0), (x, y0 + 30 * s)], fill=WHITE, outline=OUT, width=4)
        else:
            d.chord(box, 0, 180, fill=CORAL, outline=OUT, width=OW)
            for k in range(4):
                x = cx - w * 0.6 + k * w * 0.4
                d.polygon([(x - 18 * s, y0), (x + 18 * s, y0), (x, y0 - 30 * s)], fill=WHITE, outline=OUT, width=4)


def camera(d, cx, cy, s, G, rec=True):
    d.rounded_rectangle((cx - 130 * s, cy - 60 * s, cx + 110 * s, cy + 80 * s), radius=int(24 * s), fill=SKY,
                        outline=OUT, width=OW)
    d.polygon([(cx + 110 * s, cy - 10 * s), (cx + 190 * s, cy - 50 * s), (cx + 190 * s, cy + 70 * s),
               (cx + 110 * s, cy + 30 * s)], fill=MINT, outline=OUT, width=OW)
    for k, ox in enumerate((-70, 50)):
        rx, ry = cx + ox * s, cy - 120 * s
        E(d, rx, ry, 60 * s, 60 * s, YEL, OW)
        for j in range(3):
            a = G * 6 + j * 2 * math.pi / 3 + k
            E(d, rx + math.cos(a) * 32 * s, ry + math.sin(a) * 32 * s, 11 * s, 11 * s, OUT, 0)
        E(d, rx, ry, 9 * s, 9 * s, OUT, 0)
    if rec and (G % 1.0) < 0.6:
        E(d, cx - 90 * s, cy - 25 * s, 13 * s, 13 * s, CORAL, 4)


def gauge(L, d, cx, cy, r, val, vmax=40):
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=WHITE, outline=OUT, width=OW + 2)
    segs = [(MINT, 0, 0.5), (YEL, 0.5, 0.8), (CORAL, 0.8, 1.0)]
    ri = r - 30
    for col, a0, a1 in segs:
        d.arc((cx - ri, cy - ri, cx + ri, cy + ri), 180 + 180 * a0, 180 + 180 * a1, fill=col, width=34)
    for k in range(0, 5):
        a = math.pi + math.pi * k / 4
        x0, y0 = cx + math.cos(a) * (r - 60), cy + math.sin(a) * (r - 60)
        x1, y1 = cx + math.cos(a) * (r - 90), cy + math.sin(a) * (r - 90)
        d.line([(x0, y0), (x1, y1)], fill=OUT, width=7)
        lab = ct(str(k * 10), 38, OUT if k < 4 else CORAL, sw=0)
        place(L, lab, cx + math.cos(a) * (r - 130), cy + math.sin(a) * (r - 130))
    a = math.pi + math.pi * clamp(val / vmax)
    d.line([(cx, cy), (cx + math.cos(a) * (r - 50), cy + math.sin(a) * (r - 50))], fill=OUT, width=16)
    d.line([(cx, cy), (cx + math.cos(a) * (r - 54), cy + math.sin(a) * (r - 54))], fill=CORAL, width=8)
    E(d, cx, cy, 26, 26, OUT, 0)
    d.line([(cx - r, cy), (cx + r, cy)], fill=OUT, width=OW + 2)


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-2.6 "Ever wondered" 0.1 / "why onions" 0.8-1.6 / "make you cry?" 1.6-2.5
    show(L, ct('EVER WONDERED', 66, CREAM), CX, 330, t, 0.05)
    show(L, ct('WHY ONIONS', 118, YEL), CX, 460, t, 0.75)
    sx, sy = squash(p(t, 0.15, 0.6))
    bob = math.sin(G * 5) * 8
    onion(d, CX, 1230 + bob, 1.55, sx, sy, mood='happy' if t < 1.7 else 'wow', G=G)
    if t > 1.7:
        for k in range(10):
            ph = (t - 1.7) * 1.4 + k * 0.37
            life = ph % 1
            side = -1 if k % 2 else 1
            x = CX + side * (330 + 60 * math.sin(k * 3.1)) + side * life * 40
            y = 640 + life * 820
            drop(d, x, y, 1.1, a=clamp((1 - life) * 3))
    wob(L, 'MAKE YOU CRY?', 88, CORAL, CX, 1420, t, G, 1.55)


def s2(L, d, t, G, T):  # 2.6-5.45 "Spoiler" 0.1-0.8 / "the onion is fighting back" 0.9-2.8
    q = p(t, 0.05, 0.5)
    sp = 0.04 * math.sin(G * 10)
    show(L, burst('SPOILER!', 92, YEL, pad=1.05, tcol=CORAL), CX, 390, t, 0.05)
    sx, sy = squash(p(t, 0.5, 0.6))
    onion(d, CX, 1090, 1.45, sx, sy, mood='angry', G=G, gloves=eo(p(t, 1.0, 0.4)))
    show(L, ct('THE ONION IS', 64, CREAM), CX, 1230, t, 0.9)
    wob(L, 'FIGHTING BACK!', 78, CORAL, CX, 1350, t, G, 1.85)


def s3(L, d, t, G, T):  # 5.45-9.47 "An onion keeps its chemicals" 0.05-1.75 / "packed in separate tiny pockets" 1.75-3.95
    show(L, ct('INSIDE AN ONION', 78, YEL), CX, 320, t, 0.05)
    q = eo(p(t, 0.15, 0.6))
    if q > 0:
        mx, my, mr = CX, 830, 330 * (0.4 + 0.6 * eback(p(t, 0.15, 0.6)))
        # handle
        d.line([(mx + mr * 0.7, my + mr * 0.7), (mx + mr * 1.15, my + mr * 1.15)], fill=OUT, width=70)
        d.line([(mx + mr * 0.72, my + mr * 0.72), (mx + mr * 1.12, my + mr * 1.12)], fill=CORAL, width=50)
        E(d, mx, my, mr + 14, mr + 14, OUT, 0)
        E(d, mx, my, mr, mr, (250, 226, 246), 0)
        hexgrid(d, mx, my, mr, (240, 200, 236))
        d.ellipse((mx - mr - 14, my - mr - 14, mx + mr + 14, my + mr + 14), outline=OUT, width=22)
        d.ellipse((mx - mr - 4, my - mr - 4, mx + mr + 4, my + mr + 4), outline=YEL, width=8)
        # dividing wall
        wq = eo(p(t, 2.2, 0.4))
        if wq > 0:
            d.line([(mx, my - 220 * wq), (mx, my + 220 * wq)], fill=OUT, width=18)
            d.line([(mx, my - 214 * wq), (mx, my + 214 * wq)], fill=WHITE, width=8)
        for k, (ox, col, lab, st) in enumerate(((-150, CORAL, 'SULFUR STUFF', 2.4), (150, SKY, 'ENZYMES', 3.0))):
            bq = p(t, st, 0.5)
            if bq <= 0: continue
            bs, _ = squash(bq)
            blob(d, mx + ox, my - 20 + 10 * math.sin(G * 3 + k), 95 * bs, col, G, k)
            show(L, chip(lab, col, 40, WHITE if k == 0 else OUT), mx + ox, my + 120, t, st + 0.15)
    show(L, ct('KEPT APART!', 110, MINT), CX, 1400, t, 3.0)
    # padlock-ish lock icons on the wall
    if t > 3.2:
        lq = squash(p(t, 3.2, 0.4))[0]
        lx, ly = CX, 830 - 250
        d.arc((lx - 26 * lq, ly - 60 * lq, lx + 26 * lq, ly), 180, 360, fill=OUT, width=12)
        d.rounded_rectangle((lx - 40 * lq, ly - 24 * lq, lx + 40 * lq, ly + 40 * lq), radius=10, fill=YEL,
                            outline=OUT, width=7)


def s4(L, d, t, G, T):  # 9.47-17.37 knife 0.13-0.6 / breaks 0.63 / pockets 0.93-1.93 / mix 2.03-2.83 / enzyme 2.93-3.63 / stinging gas 4.4-5.93 / tear factor 6.93-7.83
    # onion at the bottom with the knife
    fade_on = clamp((6.3 - t) / 0.4)
    ob = 1330
    if fade_on > 0:
        os_ = 1.25 * (0.6 + 0.4 * fade_on)
        onion(d, CX, ob + (1 - fade_on) * 200, os_, mood='wow' if t > 0.63 else 'happy', G=G)
        ky = lerp(820, 1080, eio(p(t, 0.13, 0.5)))
        knife(d, CX - 10, ky + (1 - fade_on) * 200, -0.08, 1.15)
    show(L, burst('CHOP!', 90, YEL, tcol=CORAL), 820, 980, t, 0.63, s1=1.9)
    # two pockets fly out and swirl together
    sxc, syc = CX, 720
    if 0.63 < t < 3.9:
        fq = eo(p(t, 0.63, 0.7))
        mq = eio(p(t, 2.0, 1.4))
        for k, col in enumerate((CORAL, SKY)):
            a = G * (3 + 6 * mq) + k * math.pi
            rad = lerp(240, 10, mq)
            x0, y0 = CX + (-60 if k == 0 else 60), 1080
            x1, y1 = sxc + math.cos(a) * rad, syc + math.sin(a) * rad * 0.6
            x, y = lerp(x0, x1, fq), lerp(y0, y1, fq)
            blob(d, x, y, 60 * (1 - 0.3 * mq), mix(col, ONI, mq), G, k, face=mq < 0.6)
        if t > 2.0:
            for j in range(16):
                a = G * 8 + j * 0.39
                rr = 120 + 40 * math.sin(j * 1.7)
                x, y = sxc + math.cos(a) * rr * (1 - 0.5 * mq), syc + math.sin(a) * rr * 0.6 * (1 - 0.5 * mq)
                E(d, x, y, 8, 8, (CORAL if j % 2 else SKY) + (220,), 3)
    show(L, ct('MIX!', 130, YEL), CX, 330, t, 2.0, s1=4.3)
    # enzyme helper
    if t > 2.93:
        eq = squash(p(t, 2.93, 0.5))[0]
        ex, ey = 230, 980 + 15 * math.sin(G * 4)
        if t > 6.2: ex -= (t - 6.2) * 600
        blob(d, ex, ey, 70 * eq, MINT, G, 0)
        d.line([(ex + 60, ey), (ex + 120, ey - 60)], fill=OUT, width=12)
        E(d, ex + 128, ey - 70, 22, 22, YEL, 6)
        show(L, chip('ENZYME', MINT, 40), ex, ey + 110, t, 3.05, s1=6.0)
        if 3.2 < t < 4.4:
            for j in range(4):
                lf = ((t - 3.2) * 2 + j * 0.25) % 1
                x, y = lerp(ex + 130, sxc - 60, lf), lerp(ey - 70, syc, lf) - math.sin(lf * math.pi) * 80
                E(d, x, y, 10, 10, YEL + (255,), 4)
    # gas cloud grows
    if t > 3.7:
        gq = eback(p(t, 3.7, 0.8), 1.5)
        rise_ = min(80, (t - 3.7) * 30)
        cloud(d, sxc, syc - rise_, 1.6 * gq, G=G)
    show(L, ct('STINGING GAS!', 96, GAS), CX, 330, t, 4.4)
    if t > 6.5:
        show(L, chip('SCIENTISTS CALL IT', WHITE, 40), CX, 950, t, 6.1)
        show(L, banner('THE TEAR FACTOR', 64, CORAL), CX, 1130, t, 6.85)
    else:
        show(L, chip('SCIENTISTS CALL IT', WHITE, 40), CX, 950, t, 6.1)


def s5(L, d, t, G, T):  # 17.37-20.7 "The gas drifts up" 0.03-0.93 / "reacts with the moisture in your eyes" 1.33-3.23
    show(L, ct('IT DRIFTS UP...', 86, CREAM), CX, 320, t, 0.05)
    look = (0, 0.6 * eo(p(t, 0.3, 0.8)))
    eye(d, CX, 700, 1.25, 1.0, 0.0, look)
    # moisture sparkles on the eye
    if t > 1.6:
        for k in range(6):
            x = CX - 220 + k * 88
            y = 700 + 60 * math.sin(k * 1.3)
            a = 0.5 + 0.5 * math.sin(G * 6 + k)
            drop(d, x, y + 40, 0.55, TEAR, a=eo(p(t, 1.6 + k * 0.05, 0.3)) * (0.6 + 0.4 * a))
    gy = lerp(1500, 1020, eo(p(t, 0.0, 1.6)))
    cloud(d, CX + 30 * math.sin(G * 2), gy, 1.05, G=G)
    # equation: cloud + drop = ?!
    eqy = 1400
    if t > 1.4:
        q = squash(p(t, 1.4, 0.4))[0]
        cloud(d, 250, eqy, 0.45 * q, G=G, face='angry')
    show(L, ct('+', 100, WHITE), 410, eqy, t, 1.7)
    if t > 1.9:
        q = squash(p(t, 1.9, 0.4))[0]
        drop(d, 540, eqy + 30, 2.0 * q)
    show(L, ct('=', 100, WHITE), 680, eqy, t, 2.3)
    show(L, ct('?!', 120, CORAL), 820, eqy, t, 2.6)
    show(L, chip('EYE MOISTURE', WHITE, 34), 540, eqy + 110, t, 2.0)


def s6(L, d, t, G, T):  # 20.7-25.05 "Your eyes feel the sting" 0.1-1.7 / "and flood with tears" 2.1-3.2 / "to wash it away" 3.2-4.2
    sting = eo(p(t, 1.0, 0.3))
    shake = math.sin(G * 50) * 8 * sting * clamp((2.4 - t) / 0.4)
    eye(d, CX + shake, 720, 1.2, 1 - 0.3 * sting, sting, (0, 0.2))
    show(L, burst('STING!', 110, CORAL, n=12), CX, 340, t, 1.0, s1=3.0)
    show(L, ct('FLOOD!', 130, SKY), CX, 340, t, 3.05)
    # tears gush from both corners
    if t > 2.1:
        fq = eo(p(t, 2.1, 0.5))
        for side in (-1, 1):
            x0 = CX + side * 290
            for k in range(9):
                lf = ((t - 2.1) * 1.8 + k / 9) % 1
                x = x0 + side * lf * 140
                y = 760 + lf * lf * 760
                drop(d, x, y, 1.1 * fq, a=fq)
    # puddle rises
    py = lerp(1700, 1430, eo(p(t, 2.4, 1.6)))
    d.rectangle((0, py, W, H), fill=TEAR)
    pts = [(x, py + 12 * math.sin(x / 70 + G * 4)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=OUT, width=OW)
    # gas cloud gets washed away
    if t < 4.3:
        wq = eio(p(t, 3.2, 1.0))
        cloud(d, 820 + wq * 300, 1150 + wq * 300, 0.7 * (1 - 0.6 * wq), a=1 - wq, G=G)
    show(L, ct('WASH IT AWAY!', 84, WHITE), CX, 1320, t, 3.25)


def s7(L, d, t, G, T):  # 25.05-28.1 "It's probably a defense" 0.15-1.55 / "against hungry animals" 1.55-2.85
    show(L, chip('PROBABLY', WHITE, 44), CX, 300, t, 0.4)
    show(L, ct('A DEFENSE!', 120, SKY), CX, 420, t, 1.0)
    sx, sy = squash(p(t, 0.05, 0.5))
    onion(d, 400, 1180, 1.35, sx, sy, mood='angry', G=G, shield=eo(p(t, 1.0, 0.4)))
    # hungry mouth approaches, gets a puff, flies off
    if t > 1.4:
        app = eo(p(t, 1.4, 0.6))
        flee = eio(p(t, 2.35, 0.6))
        mx = lerp(1250, 820, app) + flee * 500
        my = 880 - flee * 300
        gap = 10 + 30 * abs(math.sin(G * 9)) if flee == 0 else 40
        mouth(d, mx, my, 1.0, gap, G)
        if t > 2.2:
            pq = eo(p(t, 2.2, 0.4))
            cloud(d, lerp(560, 780, pq), lerp(980, 900, pq), 0.5 * pq, a=1 - 0.5 * flee, G=G, face='')
        show(L, burst('YUCK!', 64, GAS, n=12), 830, 640, t, 2.4)
    show(L, ct('AGAINST HUNGRY', 72, CREAM), CX, 1340, t, 1.55)
    show(L, ct('ANIMALS', 96, YEL), CX, 1450, t, 2.0)


def s8(L, d, t, G, T):  # 28.1-33.1 "In 2025" 0.2-1.5 / "scientists filmed onion cutting" 1.7-3.4 / "in super slow motion" 3.4-4.9
    show(L, ct('2025', 150, SKY), CX, 340, t, 0.25)
    sx, _ = squash(p(t, 1.6, 0.5))
    if sx > 0:
        camera(d, CX - 30, 610, 0.9 * sx, G * (0.3 if t > 3.4 else 1.0))
    sq = eo(p(t, 1.9, 0.5))
    if sq > 0:
        x0, y0, x1, y1 = 140, 780, 900, 1270
        cy_ = (y0 + y1) / 2
        hh = (y1 - y0) / 2 * sq
        d.rounded_rectangle((x0, cy_ - hh, x1, cy_ + hh), radius=30, fill=(40, 44, 80), outline=OUT, width=OW + 2)
        if sq > 0.95:
            for k in range(9):
                d.rounded_rectangle((x0 + 30 + k * 84, y0 + 14, x0 + 62 + k * 84, y0 + 36), radius=6, fill=CREAM)
                d.rounded_rectangle((x0 + 30 + k * 84, y1 - 36, x0 + 62 + k * 84, y1 - 14), radius=6, fill=CREAM)
            onion(d, CX, 1210, 0.85, mood='wow', G=G, blink=False)
            slow = 0.12 if t > 3.4 else 1.0
            prog = clamp((t - 2.3) * 0.35) if t < 3.4 else clamp(1.1 * 0.35 + (t - 3.4) * 0.05)
            knife(d, CX - 10, lerp(890, 1040, prog), -0.08, 0.8)
            frame_n = int(max(0, t - 2.3) * (240 if t < 3.4 else 30) * 10) + 1
            place(L, ct(f'FRAME {frame_n:05d}', 34, YEL, path=F_COM, sw=3), 300, 1230)
            if (G % 1.0) < 0.6:
                E(d, 830, 830, 14, 14, CORAL, 4)
    wob(L, 'SUPER SLOW-MO', 86, CORAL, CX, 1410, t, G, 3.45)


SPRAY = [(random.Random(k).uniform(-2.6, -0.5), random.Random(k + 50).uniform(0.6, 1.0),
          random.Random(k + 90).uniform(0, 1)) for k in range(26)]


def s9(L, d, t, G, T):  # 33.1-39.35 "Tiny droplets shot out" 0.2-1.4 / "up to 40 meters per second" 1.6-3.7 / "about twice as fast as a cough" 3.9-6.1
    A_ = clamp((4.0 - t) / 0.3)
    if A_ > 0:
        show(L, ct('TINY DROPLETS', 84, SKY), CX, 320, t, 0.15, s1=3.7)
        val = 40 * eio(p(t, 1.0, 1.4))
        gauge(L, d, CX, 830 - (1 - A_) * 60, 280, val)
        show(L, ct('UP TO ~40 M/S', 82, CORAL), CX, 930, t, 2.1, s1=3.7)
        onion(d, CX, 1470, 0.75, mood='wow', G=G, blink=False)
        knife(d, CX - 10, 1300, -0.08, 0.7)
        if t > 0.2:
            for ang, sp, ph in SPRAY:
                lf = ((t - 0.2) * 2.2 * sp + ph) % 1
                x = CX + math.cos(ang) * lf * 520
                y = 1290 + math.sin(ang) * lf * 330
                E(d, x, y, 9, 9, A(TEAR, A_ * (1 - lf * 0.6)), 3)
    if t > 3.85:
        show(L, ct('THAT\'S ABOUT', 66, CREAM), CX, 320, t, 3.85)
        for k, (lab, val, col, yy) in enumerate((('ONION SPRAY', 40, MINT, 640), ('A COUGH', 20, YEL, 900))):
            q = eo(p(t, 4.0 + k * 0.4, 0.8))
            show(L, ct(lab, 46, CREAM, path=F_COM, sw=5), 170 + ct(lab, 46, CREAM, path=F_COM, sw=5).width / 2, yy - 70,
                 t, 4.0 + k * 0.4, kind='rise')
            bw = 650 * (val / 40) * q
            if q > 0:
                d.rounded_rectangle((150, yy - 35, 150 + max(70, bw), yy + 45), radius=36, fill=col, outline=OUT,
                                    width=OW)
                place(L, ct(f'~{int(round(val * q))} M/S', 44, OUT, sw=0), 150 + max(70, bw) - 110, yy + 5,
                      a=clamp(q * 3))
        show(L, burst('2X FASTER!', 88, CORAL, n=16, pad=0.85), CX, 1220, t, 4.35)
        show(L, ct('THAN A COUGH', 70, CREAM), CX, 1440, t, 5.4)


def s10(L, d, t, G, T):  # 39.35-43.9 "Their tip" 0.15-0.95 / "sharp knife" 1.05-2.15 / "cut slowly" 2.25-3.35 / "spray less" 3.45-4.35
    show(L, burst('PRO TIP', 92, YEL, n=14, tcol=SKY), CX, 360, t, 0.1)
    cq = squash(p(t, 0.6, 0.5))
    if cq[0] > 0:
        cw, ch = 400 * cq[0], 250 * cq[1]
        d.rounded_rectangle((CX - cw + 14, 880 - ch + 14, CX + cw + 14, 880 + ch + 14), radius=40, fill=OUT)
        d.rounded_rectangle((CX - cw, 880 - ch, CX + cw, 880 + ch), radius=40, fill=WHITE, outline=OUT, width=OW + 2)
    for k, (lab, st, yy) in enumerate((('SHARP KNIFE', 1.1, 770), ('CUT SLOWLY', 2.3, 990))):
        if t < 0.9: break
        d.rounded_rectangle((180, yy - 45, 270, yy + 45), radius=16, fill=CREAM, outline=OUT, width=8)
        q = eo(p(t, st, 0.35))
        if q > 0:
            pts = [(196, yy), (222, yy + 28), (262 - (1 - q) * 30, yy - 40 + (1 - q) * 30)]
            d.line(pts[:2], fill=MINT, width=18)
            d.line(pts[1:], fill=MINT, width=18)
        show(L, ct(lab, 64, CORAL if k == 0 else SKY), 590, yy, t, st)
    show(L, ct('= LESS SPRAY!', 88, MINT), CX, 1330, t, 3.45)
    if t > 1.2:
        for k in range(3):
            a = eo(p(t, 1.2 + k * 0.1, 0.3)) * (0.5 + 0.5 * math.sin(G * 8 + k))
            x, y = 840 + k * 40, 700 - k * 30
            d.line([(x - 14, y), (x + 14, y)], fill=A(YEL, a), width=6)
            d.line([(x, y - 14), (x, y + 14)], fill=A(YEL, a), width=6)


def s11(L, d, t, G, T):  # 43.9-46.5 "So, what's your no-tears onion trick?" 0.2-2.6
    show(L, bubble("What's YOUR no-tears onion trick?", 66, 640), CX, 520, t, 0.25)
    sx, sy = squash(p(t, 0.05, 0.5))
    onion(d, CX - 40, 1250 + math.sin(G * 5) * 8, 1.4, sx, sy, mood='happy', G=G, goggles=eo(p(t, 1.0, 0.4)))
    show(L, chip('TELL ME IN THE COMMENTS', YEL, 40), CX, 1440, t, 1.4)


def s12(L, d, t, G, T):  # 46.5-49.4 "Follow" 0.1-0.5 / "for a fun fact" 0.5-1.6 / "every day" 1.6-2.2
    show(L, ct('FOLLOW', 150, CORAL), CX, 360, t, 0.05)
    show(L, ct('for a fun fact', 74, CREAM, path=F_COM, sw=7), CX, 520, t, 0.5, kind='rise')
    wob(L, 'EVERY DAY!', 120, MINT, CX, 660, t, G, 1.55)
    sx, sy = squash(p(t, 0.1, 0.5))
    hop = abs(math.sin(G * 4.5)) * 40
    onion(d, CX, 1330 - hop, 1.3, sx, sy * (1 + 0.04 * math.sin(G * 9)), mood='happy', G=G, wave=1)
    if t > 1.6:
        rnd = random.Random(5)
        for k in range(30):
            x0 = rnd.uniform(120, 920); vy = rnd.uniform(200, 420); ph = rnd.uniform(0, 6)
            lf = t - 1.6
            y = 760 + lf * vy
            x = x0 + 30 * math.sin(G * 3 + ph)
            col = [YEL, MINT, CORAL, SKY][k % 4]
            d.rectangle((x - 9, y - 5, x + 9, y + 5), fill=col, outline=OUT, width=2)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
CUTS = [0.0, 2.6, 5.45, 9.47, 17.37, 20.7, 25.05, 28.1, 33.1, 39.35, 43.9, 46.5, 49.4]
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
