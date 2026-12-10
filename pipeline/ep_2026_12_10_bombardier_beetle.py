"""Bombardier beetle: fires boiling chemicals out of its rear (23:00 slot, 2026-12-10, animal-facts channel).
Devices: shape-drawn top-down beetle (orange head/pronotum, slate elytra, walking legs) with a pulsed puff jet + steam
wisps, a pinned specimen card with a 1 cm scale bar, a blueprint cutaway of the abdomen (grid paper, dimension lines,
STORAGE chamber filling with bubbles, valve, BLAST CHAMBER), an ant attacker biting a leg, flow dots rushing through the
valve with a glowing chamber and an ABOUT 100 C counter, a strike-through ONCE, a one-second 'pulse barcode' filling
with hundreds of bars, muzzle flashes, a swivelling crosshair with three targets, a peeking toad eye, a side-view toad
with a tongue flick, a gulp and a porthole window on its stomach with the beetle still firing inside, a 2x5 toad
pictogram grid with 4 turning red and spitting beetles out, an hourglass draining to ALMOST 2 HOURS, an ALIVE stamp.
Usage: python3 ep_2026_12_10_bombardier_beetle.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-10-2300')
os.makedirs(R.HERE, exist_ok=True)

ORANGE = (214, 112, 52)
ORANGE_D = (150, 70, 34)
SLATE = (58, 70, 96)
SLATE_L = (104, 120, 150)
LEGC = (40, 32, 26)
TOAD = (128, 120, 72)
TOAD_D = (92, 86, 50)
TOAD_L = (176, 162, 104)
BLUE = (64, 96, 120)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)
def lerp(a, b, q): return a + (b - a) * q
def E(d, cx, cy, rx, ry, col): d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)


def fit(text, fname, size, col, maxw=820):
    while size > 30:
        im = timg(text, fname, size, col)
        if im.width - size * 0.5 <= maxw: return im
        size -= 4
    return timg(text, fname, size, col)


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
def stamp(text, col, size=64, ang=-8):
    b = timg(text, 'anton', size, col, track=4, shadow=False)
    im = Image.new('RGBA', (b.width + 40, b.height + 20), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((6, 6, im.width - 7, im.height - 7), radius=12, outline=col + (255,), width=6)
    im.alpha_composite(b, (20, 10))
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)


# ---------- beetle (top-down) ----------
def beetle(d, x, y, s, a, ang, t, walk=0.0, legs=1.0):
    """top-down bombardier beetle, head toward `ang`; returns world position of the abdomen tip"""
    if a <= 0: return (x, y)
    ca, sa = math.cos(ang), math.sin(ang)

    def W_(lx, ly): return (x + s * (lx * ca - ly * sa), y + s * (lx * sa + ly * ca))

    lw = max(2, int(6 * s))
    if legs > 0:
        for k, (ax, kx, fx) in enumerate(((26, 46, 70), (4, 10, 14), (-22, -46, -78))):
            for side in (-1, 1):
                ph = math.sin(walk * 9 + k * 2.1 + (0 if side > 0 else math.pi)) * 10 * (1 if walk else 0)
                p0 = W_(ax, side * 18)
                p1 = W_(kx + ph, side * 58)
                p2 = W_(fx + ph * 1.4, side * 84)
                d.line([p0, p1, p2], fill=A(LEGC, a), width=lw, joint='curve')
                d.line([p1, p2], fill=A(ORANGE_D, a * 0.8), width=max(1, lw - 2))
    # antennae
    for side in (-1, 1):
        pts = [W_(92, side * 8)]
        for i in range(1, 7):
            u = i / 6
            pts.append(W_(92 + 60 * u, side * (8 + 34 * u + 8 * math.sin(u * 3 + t * 2) * u)))
        d.line(pts, fill=A(ORANGE_D, a), width=max(2, int(4 * s)))
    # elytra
    el = [W_(-32 + 74 * math.cos(th), 46 * math.sin(th)) for th in [i * 2 * math.pi / 48 for i in range(48)]]
    d.polygon(el, fill=A(SLATE, a))
    for yy in (-30, -15, 15, 30):
        d.line([W_(30, yy * 0.7), W_(-90, yy)], fill=A(SLATE_L, a * 0.45), width=max(1, int(2 * s)))
    d.line([W_(40, 0), W_(-104, 0)], fill=A(INK, a * 0.9), width=max(1, int(3 * s)))
    d.line(el + [el[0]], fill=A(SLATE_L, a * 0.9), width=max(1, int(3 * s)))
    # abdomen tip peeking out
    tip = W_(-110, 0)
    E(d, tip[0], tip[1], 9 * s, 9 * s, A(ORANGE_D, a))
    # pronotum + head
    pr = [W_(52 + 22 * math.cos(th), 27 * math.sin(th)) for th in [i * 2 * math.pi / 32 for i in range(32)]]
    d.polygon(pr, fill=A(ORANGE, a))
    hd = [W_(84 + 15 * math.cos(th), 15 * math.sin(th)) for th in [i * 2 * math.pi / 24 for i in range(24)]]
    d.polygon(hd, fill=A(ORANGE, a))
    for side in (-1, 1):
        ex, ey = W_(90, side * 12)
        E(d, ex, ey, 5 * s, 5 * s, A(INK, a))
        d.line([W_(97, side * 6), W_(108, side * 2)], fill=A(ORANGE_D, a), width=max(1, int(4 * s)))
    hx, hy = W_(52, -10)
    E(d, hx, hy, 7 * s, 5 * s, A(CREAM, a * 0.3))
    return tip


def spray(d, x0, y0, ang, t, a, length=420, rate=14.0, speed=900.0, size=1.0, t0=0.0, spread=0.1, flash=False):
    """pulsed puff jet out of (x0, y0) toward ang, started at t0"""
    if a <= 0 or t < t0: return
    ca, sa = math.cos(ang), math.sin(ang)
    life = length / speed
    k0 = int(math.floor((t - t0 - life) * rate))
    for k in range(max(0, k0), int((t - t0) * rate) + 1):
        ts = t0 + k / rate
        age = t - ts
        if age < 0 or age > life: continue
        u = age / life
        dist = speed * age
        wob = math.sin(k * 2.3) * spread * dist
        px = x0 + ca * dist - sa * wob
        py = y0 + sa * dist + ca * wob
        r = (10 + 34 * u) * size
        al = a * (1 - u) ** 1.2
        E(d, px, py, r, r, A(CREAM, al * 0.75))
        E(d, px - r * 0.25, py - r * 0.25, r * 0.55, r * 0.55, A(GOLD, al * 0.6))
    # nozzle glow and flash
    if flash:
        ph = ((t - t0) * rate) % 1
        fr = (1 - ph) * 34 * size
        E(d, x0 + ca * 14, y0 + sa * 14, fr, fr, A(CREAM, a * (1 - ph)))
        for j in range(5):
            aa = ang + (j - 2) * 0.35
            d.line([(x0 + math.cos(aa) * 20, y0 + math.sin(aa) * 20),
                    (x0 + math.cos(aa) * (20 + fr * 2), y0 + math.sin(aa) * (20 + fr * 2))], fill=A(GOLD, a * (1 - ph)), width=4)


def steam(d, x, y, t, a, n=4, h=160, w=26):
    for k in range(n):
        ph = (t * 0.7 + k / n) % 1
        al = a * math.sin(math.pi * ph) * 0.7
        pts = []
        bx = x + (k - (n - 1) / 2) * 34
        for i in range(12):
            v = i / 11
            pts.append((bx + math.sin(v * 5 + t * 3 + k) * w * v, y - ph * 40 - v * h))
        d.line(pts, fill=A(CREAM, al), width=5, joint='curve')


def ant(d, x, y, s, a, ang, t, walk=0.0):
    if a <= 0: return
    ca, sa = math.cos(ang), math.sin(ang)

    def W_(lx, ly): return (x + s * (lx * ca - ly * sa), y + s * (lx * sa + ly * ca))
    col = A((30, 22, 18), a)
    for k, ax in enumerate((10, 0, -10)):
        for side in (-1, 1):
            ph = math.sin(walk * 14 + k * 2 + (side > 0) * math.pi) * 8
            d.line([W_(ax, 0), W_(ax + 10 + ph, side * 26), W_(ax - 4 + ph, side * 46)], fill=col, width=max(2, int(4 * s)))
    for (cx_, rx, ry) in ((-40, 26, 18), (2, 14, 9), (36, 16, 14)):
        pts = [W_(cx_ + rx * math.cos(th), ry * math.sin(th)) for th in [i * 2 * math.pi / 20 for i in range(20)]]
        d.polygon(pts, fill=col)
    for side in (-1, 1):
        d.line([W_(46, side * 6), W_(66, side * 22), W_(86, side * 14)], fill=col, width=max(2, int(4 * s)))
        d.line([W_(50, side * 8), W_(62, side * 3)], fill=A(RED, a), width=max(2, int(5 * s)))


# ---------- toad (side view, facing right) ----------
def toad(d, x, y, s, a, t, mouth=0.0, gulp=0.0, jolt=0.0, sick=0.0, col=TOAD):
    """(x, y) = centre of body; returns (mouth point, belly centre)"""
    if a <= 0: return (x, y), (x, y)
    jx = x + math.sin(t * 40) * 6 * jolt
    jy = y - abs(math.sin(t * 25)) * 10 * jolt
    c = A(col, a); cd = A(TOAD_D, a)
    # back leg
    d.polygon([(jx - 190 * s, jy + 40 * s), (jx - 70 * s, jy - 40 * s), (jx - 20 * s, jy + 90 * s), (jx - 120 * s, jy + 120 * s)], fill=cd)
    d.polygon([(jx - 140 * s, jy + 118 * s), (jx - 30 * s, jy + 118 * s), (jx - 10 * s, jy + 132 * s), (jx - 150 * s, jy + 132 * s)], fill=cd)
    # body
    body = [(jx + 200 * s * math.cos(th), jy + 110 * s * math.sin(th)) for th in [i * 2 * math.pi / 50 for i in range(50)]]
    d.polygon(body, fill=c)
    E(d, jx + 10 * s, jy + 50 * s, 150 * s * (1 + 0.15 * gulp), 50 * s * (1 + 0.6 * gulp), A(TOAD_L, a))
    # warts
    rnd = random.Random(7)
    for k in range(16):
        wx = jx + rnd.uniform(-170, 150) * s
        wy = jy + rnd.uniform(-90, 0) * s
        E(d, wx, wy, 9 * s, 7 * s, A(TOAD_D, a * 0.8))
    # head
    hx, hy = jx + 170 * s, jy - 30 * s
    E(d, hx, hy, 90 * s, 70 * s, c)
    E(d, hx - 10 * s, hy - 66 * s, 36 * s, 30 * s, c)  # eye bump
    E(d, hx - 6 * s, hy - 70 * s, 22 * s, 20 * s, A(GOLD, a))
    blink = sick
    E(d, hx - 4 * s, hy - 70 * s, 18 * s, 6 * s * (1 - 0.7 * blink), A(INK, a))
    # mouth
    mx, my = hx + 84 * s, hy + 18 * s
    if mouth > 0:
        d.polygon([(hx - 30 * s, hy + 18 * s), (mx + 10 * s, my - 26 * s * mouth), (mx + 10 * s, my + 30 * s * mouth)], fill=A((70, 30, 26), a))
    d.line([(hx - 30 * s, hy + 18 * s), (mx + 6 * s, my)], fill=A(INK, a), width=max(2, int(5 * s)))
    # front leg
    d.line([(jx + 120 * s, jy + 60 * s), (jx + 150 * s, jy + 120 * s), (jx + 190 * s, jy + 128 * s)], fill=cd, width=max(3, int(22 * s)), joint='curve')
    # throat bulge on gulp
    if gulp > 0:
        E(d, hx + 10 * s, hy + 54 * s, 50 * s * gulp, 30 * s * gulp, A(TOAD_L, a))
    if sick > 0:
        for k in range(3):
            E(d, hx - 70 * s + k * 26 * s, hy - 16 * s + math.sin(t * 6 + k) * 4, 8 * s, 11 * s, A(BLUE, a * sick * 0.8))
    return (mx, my), (jx + 10 * s, jy + 10 * s)


def toad_icon(d, x, y, s, col, a):
    E(d, x, y, 52 * s, 32 * s, A(col, a))
    E(d, x + 40 * s, y - 14 * s, 30 * s, 24 * s, A(col, a))
    E(d, x + 34 * s, y - 36 * s, 12 * s, 10 * s, A(col, a))
    E(d, x + 35 * s, y - 37 * s, 6 * s, 6 * s, A(INK, a))
    d.line([(x + 36 * s, y + 20 * s), (x + 54 * s, y + 36 * s)], fill=A(col, a), width=max(2, int(10 * s)))
    d.line([(x - 40 * s, y + 18 * s), (x - 20 * s, y + 36 * s)], fill=A(col, a), width=max(2, int(12 * s)))


# ---------- blueprint ----------
def grid(d, x0, y0, x1, y1, a, step=40):
    d.rectangle((x0, y0, x1, y1), fill=A((34, 40, 48), 0.55 * a), outline=A(CREAM, 0.5 * a), width=3)
    x = x0 + step
    while x < x1:
        d.line([(x, y0), (x, y1)], fill=A(CREAM, (0.10 if (x - x0) % (step * 5) else 0.2) * a), width=1)
        x += step
    y = y0 + step
    while y < y1:
        d.line([(x0, y), (x1, y)], fill=A(CREAM, (0.10 if (y - y0) % (step * 5) else 0.2) * a), width=1)
        y += step


def ell(d, cx, cy, rx, ry, fill, outline, w=4, n=60):
    pts = [(cx + rx * math.cos(th), cy + ry * math.sin(th)) for th in [i * 2 * math.pi / n for i in range(n)]]
    if fill: d.polygon(pts, fill=fill)
    if outline: d.line(pts + [pts[0]], fill=outline, width=w, joint='curve')


CUT = dict(cx=CX, top=690, bot=1460)  # abdomen cutaway geometry (tip at the bottom)


def cutaway(d, t, a, sc=1.0, ox=0.0, oy=0.0, fill_st=1.0, blast=0.0, glow=0.0, flow=0.0, labels=None):
    """abdomen cross-section; returns dict of key points"""
    cx = CX + ox
    def Y(v): return oy + 690 + (v - 690) * sc
    def X(v): return cx + v * sc
    # abdomen outline: rounded top, tapering to tip
    pts = []
    for i in range(41):
        th = math.pi + math.pi * i / 40
        pts.append((X(260 * math.cos(th)), Y(860) + 170 * sc * math.sin(th)))
    pts += [(X(260), Y(1120)), (X(150), Y(1350)), (X(56), Y(1440)), (X(-56), Y(1440)), (X(-150), Y(1350)), (X(-260), Y(1120))]
    d.polygon(pts, fill=A((70, 56, 40), 0.55 * a))
    d.line(pts + [pts[0]], fill=A(GOLD, a), width=5, joint='curve')
    # segment lines
    for yy in (980, 1100, 1220):
        d.line([(X(-250 + (yy - 980) * 0.35), Y(yy)), (X(250 - (yy - 980) * 0.35), Y(yy))], fill=A(GOLD, 0.25 * a), width=2)
    # storage chamber
    sx, sy, srx, sry = X(0), Y(880), 150 * sc, 112 * sc
    ell(d, sx, sy, srx, sry, A(INK, 0.6 * a), A(CREAM, a), 5)
    if fill_st > 0:
        lvl = sy + sry - 2 * sry * fill_st * 0.9
        clip = []
        for i in range(61):
            th = 2 * math.pi * i / 60
            px, py = sx + (srx - 6) * math.cos(th), sy + (sry - 6) * math.sin(th)
            clip.append((px, max(py, lvl + 6 * math.sin(i + t * 4))))
        d.polygon(clip, fill=A(BLUE, 0.9 * a))
        rnd = random.Random(4)
        for k in range(14):
            ph = (t * 0.5 + rnd.random()) % 1
            bx = sx + rnd.uniform(-0.7, 0.7) * srx
            by = sy + sry * 0.8 - ph * 1.6 * sry
            if by > lvl + 8:
                E(d, bx, by, 6 * sc, 6 * sc, A(CREAM, 0.55 * a))
    # tube + valve
    vy = Y(1060)
    d.line([(X(0), sy + sry), (X(0), Y(1160))], fill=A(CREAM, a), width=max(3, int(26 * sc)))
    d.line([(X(0), sy + sry), (X(0), Y(1160))], fill=A(INK, a), width=max(2, int(14 * sc)))
    vo = clamp(flow * 3) if flow > 0 else 0
    d.polygon([(X(-34), vy - 14 * sc), (X(-4 - 20 * vo), vy), (X(-34), vy + 14 * sc)], fill=A(GOLD, a))
    d.polygon([(X(34), vy - 14 * sc), (X(4 + 20 * vo), vy), (X(34), vy + 14 * sc)], fill=A(GOLD, a))
    # blast chamber
    bx, by, brx, bry = X(0), Y(1240), 92 * sc, 76 * sc
    g = glow
    ell(d, bx, by, brx, bry, A(lerp_col(INK, RED, g), (0.6 + 0.4 * g) * a), A(RED if blast or g else CREAM, a), 6)
    if g > 0:
        for k in range(10):
            ang = k * 2 * math.pi / 10 + t * 3
            rr = (0.3 + 0.5 * ((t * 2.5 + k * 0.37) % 1))
            E(d, bx + math.cos(ang) * brx * rr * 0.8, by + math.sin(ang) * bry * rr * 0.8, 7 * sc, 7 * sc, A(CREAM, g * a * 0.8))
    # nozzle
    d.line([(X(0), by + bry), (X(0), Y(1440))], fill=A(CREAM, a), width=max(2, int(16 * sc)))
    # flowing dots through the tube
    if flow > 0:
        for k in range(8):
            u = (t * 1.8 + k / 8) % 1
            fy = lerp(sy + sry * 0.4, by, u)
            E(d, X(0) + math.sin(k * 2) * 4, fy, 9 * sc, 9 * sc, A(BLUE if u < 0.6 else RED, a * flow))
    return dict(storage=(sx, sy, srx, sry), blast=(bx, by, brx, bry), tip=(X(0), Y(1440)), valve=(X(0), vy))


def lerp_col(c1, c2, q): return tuple(int(lerp(a_, b_, q)) for a_, b_ in zip(c1, c2))


def dim_line(d, x0, y0, x1, y1, a, col=CREAM):
    d.line([(x0, y0), (x1, y1)], fill=A(col, 0.7 * a), width=2)
    for (xx, yy) in ((x0, y0), (x1, y1)):
        d.line([(xx - 8, yy - 8), (xx + 8, yy + 8)], fill=A(col, 0.7 * a), width=2)


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.45 "This beetle" 0.2-0.8 / "can fire" 0.8-1.3 / "boiling" 1.3-1.8 / "chemicals" 1.8-2.4 / "out of its butt" 2.4-3.4
    show(L, fit('THIS BEETLE', 'anton', 165, CREAM), CX, 360, t, -0.45, kind='pop')
    show(L, timg('can fire', 'cardoi', 64, GOLD), CX, 505, t, 0.8)
    wobble(L, 'BOILING', 'anton', 175, RED, CX, 650, t, G, 1.3)
    show(L, fit('CHEMICALS', 'anton', 120, CREAM), CX, 800, t, 1.8, kind='pop')
    show(L, timg('…out of its butt.', 'cardoi', 70, GOLD), CX, 1480, t, 2.45)
    bx, by = CX + 170, 1130
    tip = beetle(d, bx, by, 1.9, 1, -math.pi * 0.06, t, walk=0.0)
    ang = -math.pi * 0.06 + math.pi
    # rear points left; pulsed jet to the left with steam rising
    spray(d, tip[0], tip[1], ang + 0.1, t, 1, length=380, rate=11, speed=700, size=1.3, t0=0.3, flash=True)
    if t > 1.0:
        steam(d, tip[0] - 190, tip[1] - 40, t, clamp((t - 1.0) * 3), n=4, h=200)
    # shake on BOILING
    if 1.3 < t < 1.7:
        for k in range(8):
            a_ = k * math.pi / 4
            d.line([(CX + math.cos(a_) * 300, 650 + math.sin(a_) * 110), (CX + math.cos(a_) * 340, 650 + math.sin(a_) * 125)],
                   fill=A(RED, 0.7), width=6)


def s2(L, d, t, G, T):  # 3.45-6.75 "It's the" 0.15-0.45 / "bombardier beetle" 0.45-1.45 / "about the size of your" 1.55-2.45 / "fingernail" 2.45-3.15
    show(L, timg("It's the", 'cardoi', 58, CREAM), CX, 320, t, 0.1)
    wobble(L, 'BOMBARDIER', 'anton', 150, RED, CX, 450, t, G, 0.45)
    show(L, fit('BEETLE', 'anton', 120, CREAM), CX, 590, t, 0.9, kind='pop')
    # specimen card with pin
    q = eo(p(t, 0.05, 0.5))
    x0, y0, x1, y1 = 190, 700, 850, 1340
    d.rectangle((x0 + 12, y0 + 12, x1 + 12, y1 + 12), fill=A(INK, 0.6 * q))
    d.rectangle((x0, y0, x1, y1), fill=A((226, 210, 178), q), outline=A(GOLD, q), width=4)
    d.rectangle((x0 + 18, y0 + 18, x1 - 18, y1 - 18), outline=A(DIM, 0.6 * q), width=2)
    bxx, byy = CX, 960
    beetle(d, bxx, byy, 1.25, q, -math.pi / 2, t, walk=0.0)
    E(d, bxx, byy + 20, 9, 9, A(RED, q))  # pin head
    E(d, bxx - 3, byy + 17, 3, 3, A(CREAM, q))
    place(L, timg('Brachinus sp.', 'cardoi', 44, INK, shadow=False), CX, 1170, a=q)
    place(L, timg('BOMBARDIER BEETLE', 'cardob', 32, (90, 70, 50), track=3, shadow=False), CX, 1222, a=q)
    # 1 cm scale bar (beetle drawn ~ 1.5 cm at this zoom: 1 cm = ~170 px)
    sq = eo(p(t, 1.6, 0.6))
    if sq > 0:
        sxl = CX - 85
        d.rectangle((sxl, 1280, sxl + 170 * sq, 1296), fill=A(INK, q))
        d.line([(sxl, 1270), (sxl, 1306)], fill=A(INK, q), width=3)
        if sq >= 1:
            d.line([(sxl + 170, 1270), (sxl + 170, 1306)], fill=A(INK, q), width=3)
        place(L, timg('1 cm', 'cardob', 30, INK, shadow=False), sxl + 230, 1288, a=sq)
    show(L, timg('about the size of your', 'cardoi', 54, CREAM), CX, 1430, t, 1.55)
    show(L, chip('FINGERNAIL', GOLD, 44), CX, 1510, t, 2.45, kind='pop')


def s3(L, d, t, G, T):  # 6.75-15.25 "Inside its back end" 0.05-1.45 / "are two chambers" 1.45-2.45 / "One stores chemicals" 2.65-4.15 / "like hydrogen peroxide" 4.25-5.75 / "The other is a tiny" 6.35-7.45 / "blast chamber" 7.45-8.35
    qa = eo(p(t, 0.0, 0.5))
    grid(d, 90, 640, 990, 1540, qa)
    show(L, timg('Inside its back end…', 'cardoi', 64, CREAM), CX, 320, t, 0.05, 2.25)
    show(L, fit('TWO CHAMBERS', 'anton', 130, CREAM), CX, 450, t, 1.5, 2.25, kind='pop')
    show(L, timg('One stores chemicals', 'cardoi', 62, CREAM), CX, 320, t, 2.6, 6.1)
    show(L, timg('like hydrogen peroxide', 'cardoi', 56, GOLD), CX, 420, t, 4.25, 6.1)
    show(L, fit('H₂O₂', 'cardob', 110, CREAM), CX, 540, t, 4.55, 6.1, kind='pop')
    show(L, timg('The other is a tiny…', 'cardoi', 62, CREAM), CX, 320, t, 6.3)
    wobble(L, 'BLAST CHAMBER', 'anton', 120, RED, CX, 470, t, G, 7.45)
    fs = eio(p(t, 2.7, 1.6))
    pts = cutaway(d, t, qa, fill_st=fs, blast=1 if t > 7.45 else 0, glow=0.25 * eo(p(t, 7.45, 0.4)))
    # numbered callouts landing on 'two'
    if t > 1.5:
        for k, key in enumerate(('storage', 'blast')):
            cx_, cy_, rx_, ry_ = pts[key]
            q = eo(p(t, 1.5 + k * 0.35, 0.35))
            place(L, chip(str(k + 1), GOLD if k == 0 else RED, 40), cx_ - rx_ - 60, cy_, a=q)
    # labels on the chambers
    sx, sy, srx, sry = pts['storage']
    show(L, chip('STORAGE', CREAM, 34), sx, sy - sry - 34, t, 2.75, kind='pop')
    bx, by, brx, bry = pts['blast']
    if t > 7.45:
        show(L, chip('BOOM ROOM', RED, 32, CREAM), bx + brx + 110, by, t, 7.6, kind='pop')
    # dimension line on the right
    dq = eo(p(t, 0.3, 0.8))
    dim_line(d, 880, 700, 880, 700 + 760 * dq, qa)


def s4(L, d, t, G, T):  # 15.25-22.7 "When it's attacked" 0.15-1.15 / "the chemicals rush into the blast chamber" 1.35-3.45 / "heat up to about" 3.65-4.55 / "100 Celsius" 4.55-6.15 / "and burst out" 6.35-7.25
    # phase A: ant attack (0-1.45), phase B: cutaway (1.3-6.4), phase C: burst (6.25-)
    aA = 1 - clamp((t - 1.25) / 0.25)
    aB = clamp((t - 1.3) / 0.25) * clamp((6.45 - t) / 0.2)
    aC = clamp((t - 6.25) / 0.2)
    show(L, timg("When it's…", 'cardoi', 62, CREAM), CX, 320, t, 0.1, 1.2)
    if aA > 0:
        wobble(L, 'ATTACKED', 'anton', 160, RED, CX, 460, t, G, 0.5)
        bx, by = CX + 80, 1050
        beetle(d, bx, by, 1.3, aA, math.pi, t, walk=0.0)
        aq = eo(p(t, 0.0, 0.9))
        ant(d, lerp(1150, bx + 150, aq), by + 90, 1.5, aA, math.pi * 1.0, t, walk=t * (1 - aq))
        if t > 0.6:
            for k in range(6):
                ang = k * math.pi / 3 + t * 2
                r = 170 + 14 * math.sin(t * 12 + k)
                d.line([(bx + math.cos(ang) * r, by + math.sin(ang) * r), (bx + math.cos(ang) * (r + 34), by + math.sin(ang) * (r + 34))],
                       fill=A(RED, aA * 0.8), width=6)
    if aB > 0:
        show(L, timg('the chemicals rush into the', 'cardoi', 56, CREAM), CX, 320, t, 1.35, 3.5)
        show(L, fit('BLAST CHAMBER', 'anton', 110, RED), CX, 430, t, 2.4, 3.5, kind='pop')
        flow = eo(p(t, 1.6, 0.5)) * (1 - p(t, 4.2, 0.6))
        glow = eio(p(t, 2.2, 3.0))
        pts = cutaway(d, t, aB, sc=0.82, oy=170, fill_st=1 - 0.5 * eio(p(t, 1.6, 2.5)), glow=glow, flow=flow)
        if t > 3.6:
            show(L, timg('heat up to about', 'cardoi', 60, CREAM), CX, 320, t, 3.65)
            hq = eio(p(t, 4.2, 1.6))
            temp = int(round(20 + 80 * hq))
            sc_ = 1 + 0.12 * max(0, 1 - (t - 5.8) * 4) if t > 5.8 else 1
            place(L, timg(f'{temp}°C', 'anton', 190, lerp_col(GOLD, RED, hq)), CX, 480, a=clamp((t - 3.9) * 4), s=sc_)
            bx, by, brx, bry = pts['blast']
            steam(d, bx, by - bry - 10, t, aB * hq, n=3, h=120, w=20)
            show(L, chip('BOILING HOT', RED, 34, CREAM), CX, 620, t, 5.9, kind='pop')
    if aC > 0:
        wobble(L, 'BURST OUT!', 'anton', 160, RED, CX, 400, t, G, 6.35)
        bx, by = CX + 80, 1050
        tip = beetle(d, bx, by, 1.3, aC, math.pi, t)
        spray(d, tip[0], tip[1], 0.25, t, aC, length=420, rate=13, speed=1000, size=1.1, t0=6.35, flash=True)
        fq = eo(p(t, 6.5, 0.7))
        ant(d, lerp(bx + 150, 960, fq), by + 90 + fq * 260, 1.5, aC * (1 - p(t, 7.0, 0.4)), math.pi + fq * 5, t)


def s5(L, d, t, G, T):  # 22.7-30.45 "And it doesn't fire just" 0.2-1.5 / "once" 1.5-1.9 / "It pops hundreds of times a second" 2.5-4.4 / "like a tiny machine gun" 4.7-5.9 / "And it can aim" 6.7-7.3
    show(L, timg("And it doesn't fire just", 'cardoi', 60, CREAM), CX, 320, t, 0.15, 2.35)
    if t < 2.65:
        q = p(t, 1.5, 0.3)
        a = clamp((2.65 - t) / 0.3)
        place(L, timg('ONCE.', 'anton', 170, CREAM), CX, 470, a=clamp(q * 3) * a)
        sq = eo(p(t, 1.95, 0.3))
        if sq > 0:
            d.line([(CX - 170, 480), (CX - 170 + 340 * sq, 455)], fill=A(RED, a), width=16)
    show(L, timg('It pops', 'cardoi', 58, CREAM), CX, 320, t, 2.5, 4.55)
    show(L, fit('HUNDREDS', 'anton', 150, RED), CX, 445, t, 2.95, 4.55, kind='pop')
    show(L, timg('of times a second', 'cardoi', 58, GOLD), CX, 570, t, 3.45, 4.55)
    show(L, timg('like a tiny', 'cardoi', 60, CREAM), CX, 320, t, 4.7, 6.55)
    if t < 6.65:
        wobble(L, 'MACHINE GUN', 'anton', 140, RED, CX, 450, t, G, 5.25)
    show(L, fit('AND IT CAN AIM.', 'anton', 120, GOLD), CX, 420, t, 6.75, kind='pop')
    # pulse barcode: one second, filling with bars (2.5 - 4.4)
    bq = clamp((2.6 - t) / 0.2) if t < 2.6 else (1 - clamp((t - 4.55) / 0.3))
    if 2.4 < t < 4.9:
        x0, x1, y0, y1 = 160, 880, 680, 800
        a = clamp((t - 2.4) * 4) * (1 - clamp((t - 4.55) / 0.3))
        d.rectangle((x0, y0, x1, y1), outline=A(CREAM, 0.7 * a), width=3)
        n = int(500 * eio(p(t, 2.7, 1.6)))
        rnd = random.Random(9)
        for k in range(n):
            xx = x0 + 6 + (x1 - x0 - 12) * (k / 500 + rnd.uniform(-0.0006, 0.0006))
            d.line([(xx, y0 + 6), (xx, y1 - 6)], fill=A(GOLD if k % 7 else RED, 0.85 * a), width=1)
        place(L, timg('1 SECOND', 'cardob', 34, CREAM, track=4), CX, 840, a=a)
        place(L, timg(f'{n} pops', 'cardob', 30, DIM), x1 - 70, 655, a=a * clamp(n / 50))
    # beetle + jet
    by = 1190
    bx = CX - 150
    if t < 6.6:
        tip = beetle(d, bx, by, 1.15, 1, math.pi, t)
        rate = 3 if t < 2.5 else (6 + 14 * eo(p(t, 2.5, 1.5)))
        spray(d, tip[0], tip[1], 0.0, t, 1, length=520 if t > 2.5 else 300, rate=rate, speed=1100, size=0.9,
              t0=0.4, flash=t > 4.7)
    else:
        # aim: a crosshair circle and the jet swivelling to three targets
        tip = beetle(d, CX, by + 40, 1.15, 1, -math.pi / 2, t)
        aq = clamp((t - 6.6) / 0.2)
        R0 = 300
        d.ellipse((CX - R0, by + 40 - R0, CX + R0, by + 40 + R0), outline=A(GOLD, 0.6 * aq), width=3)
        targets = [math.pi * 0.5, math.pi * 0.95, -math.pi * 0.3]  # behind, side, over its back
        tpos = []
        for k, ta in enumerate(targets):
            tx, ty = CX + math.cos(ta) * R0, by + 40 + math.sin(ta) * R0
            tpos.append((tx, ty))
            d.ellipse((tx - 34, ty - 34, tx + 34, ty + 34), outline=A(RED, aq), width=5)
            d.line([(tx - 48, ty), (tx + 48, ty)], fill=A(RED, aq), width=3)
            d.line([(tx, ty - 48), (tx, ty + 48)], fill=A(RED, aq), width=3)
        u = (t - 6.6) / 1.15
        seg = min(2, int(u * 3))
        tx, ty = tpos[seg]
        ang = math.atan2(ty - tip[1], tx - tip[0])
        dist = math.hypot(tx - tip[0], ty - tip[1])
        spray(d, tip[0], tip[1], ang, t, aq, length=dist, rate=12, speed=1400, size=0.7, t0=6.6 + seg / 3 * 1.15)


def s6(L, d, t, G, T):  # 30.45-32.65 "But here's the" 0.45-0.95 / "wildest part" 0.95-1.75
    pulse = 0.5 + 0.5 * math.sin(t * 9)
    for k in range(6):
        d.rectangle((40 + k * 10, 40 + k * 10, W - 41 - k * 10, H - 41 - k * 10), outline=A(RED, 0.08 * pulse * (6 - k) / 6), width=10)
    show(L, timg("But here's the", 'cardoi', 66, CREAM), CX, 560, t, 0.4)
    sh = math.sin(t * 50) * 6 * clamp(1 - abs(t - 1.1) * 3)
    wobble(L, 'WILDEST', 'anton', 210, RED, CX + sh, 730, t, G, 0.95)
    show(L, fit('PART.', 'anton', 150, CREAM), CX, 900, t, 1.3, kind='pop')
    # a big toad head rising from the bottom, eye snapping open
    q = eo(p(t, 0.5, 0.9))
    ey = lerp(1980, 1360, q)
    E(d, CX, ey + 260, 430, 300, A(TOAD, 1))
    for k in range(7):
        E(d, CX - 300 + k * 100, ey + 170 + 40 * math.sin(k * 1.7), 18, 13, A(TOAD_D, 0.9))
    E(d, CX, ey, 210, 180, A(TOAD, 1))
    E(d, CX, ey, 150, 130, A(GOLD, 1))
    E(d, CX, ey, 130, 44, A(INK, 1))
    E(d, CX - 55, ey - 55, 22, 16, A(CREAM, 0.9))
    lid = 1 - eo(p(t, 1.15, 0.35))
    if lid > 0.01:
        top, bot = ey - 136, ey + 136
        yl = top + (bot - top) * lid
        pts = []
        for i in range(61):
            th = math.pi + math.pi * i / 60
            pts.append((CX + 156 * math.cos(th), ey + 136 * math.sin(th)))
        pts = [(x_, min(y_, yl)) for x_, y_ in pts]
        lower = [(CX + 156 * math.cos(th), min(ey + 136 * math.sin(th), yl)) for th in [math.pi * i / 60 for i in range(61)]]
        d.polygon(pts + lower, fill=A(TOAD_D, 1))


def s7(L, d, t, G, T):  # 32.65-38.7 "If a toad" 0.35-0.95 / "swallows it whole" 0.95-2.05 / "the beetle keeps" 2.35-3.25 / "firing" 3.25-3.75 / "inside the toad's" 4.15-5.25 / "stomach" 5.25-5.75
    show(L, timg('If a toad', 'cardoi', 62, CREAM), CX, 320, t, 0.3, 2.2)
    wobble(L, 'SWALLOWS IT WHOLE', 'anton', 110, RED, CX, 440, t, G, 0.95) if t < 2.5 else None
    show(L, timg('the beetle keeps', 'cardoi', 62, CREAM), CX, 320, t, 2.35)
    wobble(L, 'FIRING…', 'anton', 150, RED, CX, 450, t, G, 3.25)
    show(L, timg("…inside the toad's", 'cardoi', 58, GOLD), CX, 575, t, 4.15)
    show(L, fit('STOMACH', 'anton', 110, CREAM), CX, 690, t, 5.2, kind='pop')
    gq = p(t, 1.0, 0.6)
    firing = t > 2.4
    jolt = (0.6 + 0.4 * math.sin(t * 13)) if firing else 0
    mouth = eo(p(t, 0.5, 0.3)) * (1 - eo(p(t, 1.05, 0.3))) + (0.3 * abs(math.sin(t * 9)) if t > 3.3 else 0)
    gulp = math.sin(math.pi * clamp((t - 1.2) / 0.8))
    tx, ty = CX - 70, 1220
    mpt, belly = toad(d, tx, ty, 1.15, 1, t, mouth=mouth, gulp=gulp, jolt=jolt * 0.6, sick=0.5 if firing else 0)
    # beetle walking in from the right, tongue flick, pulled in
    if t < 1.6:
        tq = eo(p(t, 0.55, 0.3))
        bx0, by0 = 900, mpt[1] + 40
        pull = eo(p(t, 0.95, 0.5))
        bx = lerp(bx0, mpt[0] - 20, pull)
        by = lerp(by0, mpt[1], pull)
        if tq > 0 and pull < 1:
            d.line([(mpt[0] - 10, mpt[1]), (lerp(mpt[0], bx0, tq * (1 - pull)), lerp(mpt[1], by0, tq * (1 - pull)))],
                   fill=A((210, 110, 110), 1), width=16)
        beetle(d, bx, by, 0.45 * (1 - 0.5 * pull), 1 - pull, math.pi, t, walk=t if t < 0.5 else 0)
    # porthole on the belly
    if t > 2.2:
        q = eo(p(t, 2.2, 0.4))
        px, py, pr = belly[0] - 10, belly[1] - 30, 150 * q
        d.ellipse((px - pr - 14, py - pr - 14, px + pr + 14, py + pr + 14), fill=A(GOLD, 1))
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=A((86, 40, 34), 1))
        # stomach wall ripples
        for k in range(3):
            rr = pr * (0.55 + 0.18 * k)
            d.arc((px - rr, py - rr, px + rr, py + rr), 200 + k * 30, 320 + k * 30, fill=A((140, 70, 60), 0.7), width=4)
        if q > 0.5:
            spin = math.sin(t * 6) * 0.5
            tip = beetle(d, px + 20, py, 0.6, 1, -0.3 + spin, t)
            spray(d, tip[0], tip[1], math.pi - 0.3 + spin, t, 1, length=110, rate=14, speed=420, size=0.5, t0=2.6, flash=True)
        for k in range(6):  # rivets
            ang = k * math.pi / 3
            E(d, px + math.cos(ang) * (pr + 7), py + math.sin(ang) * (pr + 7), 4, 4, A(INK, q))
    # 'pops' escaping as puffs from the mouth
    if t > 3.3:
        for k in range(3):
            ph = (t * 1.3 + k / 3) % 1
            E(d, mpt[0] + 30 + ph * 120, mpt[1] - 20 - ph * 120, 10 + 20 * ph, 10 + 20 * ph, A(CREAM, 0.5 * (1 - ph)))


def s8(L, d, t, G, T):  # 38.7-47.9 "In one Japanese experiment" 0.2-1.7 / "about four in ten toads" 2.0-3.7 / "threw the beetle back up" 3.7-4.9 / "Some came out after" 5.3-6.6 / "almost two hours" 6.6-8.1 / "alive" 8.4-9.0
    show(L, timg('In one', 'cardoi', 58, CREAM), CX, 300, t, 0.15, 5.0)
    show(L, chip('JAPANESE EXPERIMENT · 2018', GOLD, 36), CX, 385, t, 0.6, 5.0, kind='pop')
    if t < 5.2:
        a = clamp((5.2 - t) / 0.35)
        n4 = sum(1 for k in range(4) if t > 2.3 + k * 0.1)
        place(L, timg('ABOUT', 'cardob', 40, GOLD, track=6), CX, 480, a=a * clamp((t - 2.0) * 4))
        if t > 2.25:
            place(L, timg(f'{n4} IN 10', 'anton', 150, RED), CX, 600, a=a * clamp((t - 2.25) * 4))
        place(L, timg('threw the beetle back up', 'cardoi', 54, CREAM), CX, 1460, a=a * eo(p(t, 3.75, 0.4)))
        # 2x5 grid of toads
        for k in range(10):
            r_, c_ = divmod(k, 5)
            gx, gy = 220 + c_ * 150, 820 + r_ * 220
            sick = k in (1, 3, 5, 8)
            idx = [1, 3, 5, 8].index(k) if sick else -1
            hit = sick and t > 2.3 + idx * 0.1
            qk = eo(p(t, 0.3 + k * 0.08, 0.3))
            jump = 0
            if hit and t > 4.4:
                jump = math.sin(math.pi * clamp((t - 4.4 - idx * 0.08) / 0.35)) * 16
            toad_icon(d, gx, gy - jump, 1.1, RED if hit else TOAD_L, a * qk)
            if hit and t > 4.4:
                u = clamp((t - 4.45 - idx * 0.08) / 0.6)
                if u > 0:
                    bx = gx + 60 + 60 * u
                    by = gy - 40 - 140 * u + 160 * u * u
                    beetle(d, bx, by, 0.22, a * (1 - p(u, 0.85, 0.15)), -math.pi / 2 + u * 6, t)
    # hourglass phase
    if t > 5.0:
        q = eo(p(t, 5.0, 0.5))
        show(L, timg('Some came out after', 'cardoi', 60, CREAM), CX, 300, t, 5.25)
        show(L, timg('almost', 'cardoi', 56, GOLD), CX, 400, t, 6.55)
        show(L, fit('2 HOURS', 'anton', 160, RED), CX, 520, t, 7.05, kind='pop')
        show(L, timg('(up to 107 minutes)', 'cardoi', 40, DIM), CX, 625, t, 7.4)
        hx, hy0, hy1 = CX, 720, 1300
        hm = (hy0 + hy1) / 2
        hw = 200
        d.rectangle((hx - hw - 30, hy0 - 26, hx + hw + 30, hy0), fill=A(GOLD, q))
        d.rectangle((hx - hw - 30, hy1, hx + hw + 30, hy1 + 26), fill=A(GOLD, q))
        glass = [(hx - hw, hy0), (hx + hw, hy0), (hx + 18, hm), (hx + hw, hy1), (hx - hw, hy1), (hx - 18, hm)]
        d.polygon(glass, fill=A((60, 60, 66), 0.35 * q))
        d.line(glass + [glass[0]], fill=A(CREAM, q), width=5)
        sq = eio(p(t, 5.3, 2.8))  # sand fraction moved
        top_h = (hm - hy0 - 30) * (1 - sq) * 0.85
        if top_h > 2:
            yt = hm - 30 - top_h
            wt = 18 + (hw - 18) * (hm - yt - 30) / (hm - hy0)
            d.polygon([(hx - wt, yt), (hx + wt, yt), (hx + 18, hm - 20), (hx - 18, hm - 20)], fill=A(GOLD, q))
        bot_h = (hy1 - hm - 20) * sq * 0.75
        if bot_h > 2:
            d.polygon([(hx - hw + 10, hy1 - 4), (hx + hw - 10, hy1 - 4), (hx + 30, hy1 - bot_h), (hx - 30, hy1 - bot_h)], fill=A(GOLD, q))
        if 0 < sq < 1:
            d.line([(hx, hm - 20), (hx, hy1 - bot_h)], fill=A(GOLD, q), width=4)
        # beetle walking out on ALIVE
        if t > 8.3:
            wq = eo(p(t, 8.3, 0.7))
            beetle(d, lerp(hx - 60, hx + 260, wq), 1400, 0.5, 1, 0, t, walk=t)
        show(L, stamp('ALIVE.', RED, 96, -7), CX - 120, 1440, t, 8.35, kind='pop')


def s9(L, d, t, G, T):  # 47.9-52.7 "Follow" 0.2-0.6 / "for a fact that sounds made up" 0.6-2.8 / "every day" 3.3-4.0
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 380, t, 0.15)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 555, t, 0.55, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 715, t, 3.25)
    q = eo(p(t, 0.1, 0.6))
    tip = beetle(d, CX, 1060, 1.3, q, -math.pi / 2, t)
    # three short bursts on the beat, aimed up-left, up, up-right... behind (down)
    for k, ta in enumerate((math.pi / 2 - 0.6, math.pi / 2, math.pi / 2 + 0.6)):
        spray(d, tip[0], tip[1], ta, t, q * (1 - p(t, 1.0 + k * 1.1 + 1.0, 0.3)), length=260, rate=10, speed=700, size=0.8,
              t0=1.0 + k * 1.1)
    if t > 3.3:
        steam(d, CX, 1460, t, eo(p(t, 3.3, 0.4)), n=5, h=120)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9]
CUTS = [0.0, 3.45, 6.75, 15.25, 22.7, 30.45, 32.65, 38.7, 47.9, 52.7]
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
