"""Electric eel: up to 860 volts (18:00 slot, 2026-12-11, animal-facts channel).
Devices: analog voltmeter dial whose needle slams to 860 V, shape-drawn side-view electric eel (olive body, orange
throat, rippling ribbon fin) with jagged lightning bolts, a NOT AN EEL stamp over a struck-through EEL, a shape-drawn
South America map with the Amazon drawn in and a pulsing pin, an x-ray eel whose rear 80% fills with glowing electric
organ + length bracket, a magnifier into a grid of tiny batteries stacking up, a cascade that lights every battery and a
giant bolt, seven US wall-outlet icons (x7), an underwater hide-and-seek scene with an oscilloscope strip showing
double-spike pulses, sonar-like rings, a fish twitching behind rocks and a crosshair locking on, a side-view leap out of
the water against a shape-drawn caiman head with an animated current loop (chin -> attacker -> water -> tail), and a
question card.
Usage: python3 ep_2026_12_11_electric_eel.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-11-1800')
os.makedirs(R.HERE, exist_ok=True)

EEL = (84, 90, 70)
EEL_D = (50, 54, 42)
EEL_L = (206, 140, 70)
ELEC = (140, 210, 255)
ELEC_W = (236, 248, 255)
WATER = (22, 46, 62)
ROCK = (70, 62, 54)
CAIMAN = (70, 86, 56)
CAIMAN_D = (44, 56, 36)
LAND = (92, 76, 52)
RIVER = (90, 160, 210)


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


def overlay(L, fn):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay))
    L.alpha_composite(lay)


# ---------- lightning ----------
def bolt(d, p0, p1, seed, a, width=5, jag=0.22, levels=4, col=ELEC):
    if a <= 0: return
    rnd = random.Random(seed)
    pts = [p0, p1]
    for lv in range(levels):
        new = [pts[0]]
        for i in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            dx, dy = bx - ax, by - ay
            ln = math.hypot(dx, dy) or 1
            off = rnd.uniform(-1, 1) * ln * jag
            new.append(((ax + bx) / 2 - dy / ln * off, (ay + by) / 2 + dx / ln * off))
            new.append(pts[i + 1])
        pts = new
    d.line(pts, fill=A(col, 0.22 * a), width=width * 5, joint='curve')
    d.line(pts, fill=A(col, 0.6 * a), width=width * 2, joint='curve')
    d.line(pts, fill=A(ELEC_W, a), width=max(2, width // 2 + 1), joint='curve')


def sparks(d, pts, t, a, n=5, reach=90, rate=12, seed=0):
    """short bolts jumping off random points of a spine"""
    if a <= 0: return
    fr = int(t * rate)
    rnd = random.Random(fr * 31 + seed)
    for k in range(n):
        i = rnd.randrange(0, max(1, len(pts) - 4))
        x, y = pts[i]
        ang = rnd.uniform(0, 2 * math.pi)
        r = reach * rnd.uniform(0.5, 1.0)
        bolt(d, (x, y), (x + math.cos(ang) * r, y + math.sin(ang) * r), fr * 97 + k + seed, a * rnd.uniform(0.6, 1), width=3,
             levels=3)


# ---------- eel ----------
def wave_spine(hx, hy, length, ang, t, amp=16, waves=1.25, speed=1.4, n=44):
    """head at (hx,hy), pointing along `ang`; the body trails behind"""
    ca, sa = math.cos(ang), math.sin(ang)
    out = []
    for i in range(n):
        u = i / (n - 1)
        lx = -u * length
        ly = amp * (u ** 0.8) * math.sin(2 * math.pi * (waves * u - speed * t))
        out.append((hx + lx * ca - ly * sa, hy + lx * sa + ly * ca))
    return out


def bez_spine(head, ctrl, tail, n=44, t=0.0, amp=0.0):
    out = []
    for i in range(n):
        s = i / (n - 1)
        x = (1 - s) ** 2 * head[0] + 2 * (1 - s) * s * ctrl[0] + s * s * tail[0]
        y = (1 - s) ** 2 * head[1] + 2 * (1 - s) * s * ctrl[1] + s * s * tail[1]
        out.append([x, y])
    if amp:
        for i in range(1, n - 1):
            s = i / (n - 1)
            tx, ty = out[i + 1][0] - out[i - 1][0], out[i + 1][1] - out[i - 1][1]
            ln = math.hypot(tx, ty) or 1
            w = amp * s * math.sin(2 * math.pi * (1.2 * s - 1.4 * t))
            out[i][0] += -ty / ln * w; out[i][1] += tx / ln * w
    return [tuple(q) for q in out]


def eel(d, pts, th, a, t, organ=0.0, glow=0.0, up=1):
    """side-view electric eel along a spine (head first). `up` picks which normal is the back (-1/+1)."""
    if a <= 0: return
    n = len(pts)
    top, bot, nrm = [], [], []
    for i in range(n):
        j0, j1 = max(0, i - 1), min(n - 1, i + 1)
        tx, ty = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]
        ln = math.hypot(tx, ty) or 1
        nx, ny = -ty / ln * up, tx / ln * up
        # make sure the normal is the 'back' side: pick so that for a head-right eel it points up
        nrm.append((nx, ny))
        u = i / (n - 1)
        w = th * (1 - 0.86 * u ** 1.3)
        top.append((pts[i][0] + nx * w, pts[i][1] + ny * w))
        bot.append((pts[i][0] - nx * w * 1.05, pts[i][1] - ny * w * 1.05))
    if glow > 0:
        d.line(top + bot[::-1] + [top[0]], fill=A(ELEC, 0.3 * glow * a), width=int(th * 0.9), joint='curve')
    # ribbon fin along the belly
    fin = []
    for i in range(int(n * 0.22), n - 1):
        u = i / (n - 1)
        w = th * (1 - 0.86 * u ** 1.3) * 1.05
        f = th * 0.32 + th * 0.12 * math.sin(u * 40 - t * 14)
        fin.append((pts[i][0] - nrm[i][0] * (w + f), pts[i][1] - nrm[i][1] * (w + f)))
    if len(fin) > 2:
        d.polygon(bot[int(n * 0.22):n - 1] + fin[::-1], fill=A(EEL_L, 0.55 * a))
        d.line(fin, fill=A(EEL_L, 0.9 * a), width=max(2, int(th * 0.08)))
    d.polygon(top + bot[::-1], fill=A(EEL, a))
    # orange throat / belly band near the head
    belly = []
    for i in range(0, int(n * 0.3)):
        u = i / (n - 1)
        w = th * (1 - 0.86 * u ** 1.3)
        belly.append((pts[i][0] - nrm[i][0] * w * 0.15, pts[i][1] - nrm[i][1] * w * 0.15))
    if len(belly) > 2:
        d.polygon(belly + bot[:len(belly)][::-1], fill=A(EEL_L, a))
    # faint back stripe
    d.line([(pts[i][0] + nrm[i][0] * th * 0.45 * (1 - 0.86 * (i / (n - 1)) ** 1.3),
             pts[i][1] + nrm[i][1] * th * 0.45 * (1 - 0.86 * (i / (n - 1)) ** 1.3)) for i in range(2, n - 2)],
           fill=A(EEL_D, 0.8 * a), width=max(2, int(th * 0.12)))
    # electric organ x-ray (rear 80%)
    if organ > 0:
        i0 = int(n * 0.2)
        i1 = int(i0 + (n - 1 - i0) * clamp(organ))
        if i1 > i0 + 1:
            ot, ob = [], []
            for i in range(i0, i1 + 1):
                u = i / (n - 1)
                w = th * (1 - 0.86 * u ** 1.3)
                ot.append((pts[i][0] + nrm[i][0] * w * 0.55, pts[i][1] + nrm[i][1] * w * 0.55))
                ob.append((pts[i][0] - nrm[i][0] * w * 0.8, pts[i][1] - nrm[i][1] * w * 0.8))
            fl = 0.75 + 0.25 * math.sin(t * 20)
            d.polygon(ot + ob[::-1], fill=A(ELEC, 0.85 * a * fl))
            for k in range(len(ot)):
                if k % 2 == 0:
                    d.line([ot[k], ob[k]], fill=A(ELEC_W, 0.7 * a), width=2)
    # head: rounded snout, eye, mouth
    hx, hy = pts[0]
    tx, ty = pts[0][0] - pts[2][0], pts[0][1] - pts[2][1]
    ln = math.hypot(tx, ty) or 1
    tx, ty = tx / ln, ty / ln
    E(d, hx, hy, th * 0.98, th * 0.98, A(EEL, a))
    E(d, hx - nrm[0][0] * th * 0.45, hy - nrm[0][1] * th * 0.45, th * 0.72, th * 0.55, A(EEL_L, a))
    ex, ey = hx + nrm[0][0] * th * 0.38 - tx * th * 0.05, hy + nrm[0][1] * th * 0.38 - ty * th * 0.05
    E(d, ex, ey, th * 0.2, th * 0.2, A(CREAM, a))
    E(d, ex + tx * th * 0.06, ey + ty * th * 0.06, th * 0.1, th * 0.1, A(INK, a))
    mx, my = hx + tx * th * 0.95 - nrm[0][0] * th * 0.15, hy + ty * th * 0.95 - nrm[0][1] * th * 0.15
    d.line([(mx, my), (mx - tx * th * 0.7 - nrm[0][0] * th * 0.1, my - ty * th * 0.7 - nrm[0][1] * th * 0.1)],
           fill=A(EEL_D, a), width=max(2, int(th * 0.1)))


# ---------- props ----------
def battery(d, x, y, w, h, lit, a):
    if a <= 0: return
    col = ELEC if lit > 0.5 else (70, 66, 60)
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=6, fill=A((30, 26, 22), a),
                        outline=A(CREAM, a), width=3)
    d.rectangle((x + w / 2, y - h * 0.2, x + w / 2 + 7, y + h * 0.2), fill=A(CREAM, a))
    fw = (w - 12) * (0.25 + 0.75 * clamp(lit))
    d.rounded_rectangle((x - w / 2 + 6, y - h / 2 + 6, x - w / 2 + 6 + fw, y + h / 2 - 6), radius=4, fill=A(col, a))
    # + and -
    d.line([(x + w * 0.22, y - 6), (x + w * 0.22, y + 6)], fill=A(INK, a), width=3)
    d.line([(x + w * 0.22 - 6, y), (x + w * 0.22 + 6, y)], fill=A(INK, a), width=3)
    d.line([(x - w * 0.28 - 6, y), (x - w * 0.28 + 6, y)], fill=A(INK, a), width=3)


def outlet(d, x, y, s, a, glow=0.0):
    if a <= 0: return
    if glow > 0:
        d.rounded_rectangle((x - 52 * s, y - 70 * s, x + 52 * s, y + 70 * s), radius=int(18 * s), fill=A(ELEC, 0.35 * glow * a))
    d.rounded_rectangle((x - 44 * s, y - 62 * s, x + 44 * s, y + 62 * s), radius=int(14 * s), fill=A((228, 216, 192), a),
                        outline=A(DIM, a), width=2)
    for oy in (-28, 26):
        d.rounded_rectangle((x - 30 * s, y + (oy - 22) * s, x + 30 * s, y + (oy + 22) * s), radius=int(16 * s),
                            fill=A((206, 194, 170), a))
        d.rectangle((x - 16 * s, y + (oy - 13) * s, x - 11 * s, y + (oy + 3) * s), fill=A(INK, a))
        d.rectangle((x + 11 * s, y + (oy - 10) * s, x + 16 * s, y + (oy + 3) * s), fill=A(INK, a))
        d.pieslice((x - 6 * s, y + (oy + 6) * s, x + 6 * s, y + (oy + 18) * s), 180, 360, fill=A(INK, a))
        d.rectangle((x - 6 * s, y + (oy + 12) * s, x + 6 * s, y + (oy + 16) * s), fill=A(INK, a))


def fish(d, x, y, s, a, col=(170, 160, 130), ang=0.0):
    """small fish facing left"""
    if a <= 0: return
    ca, sa = math.cos(ang), math.sin(ang)

    def P(lx, ly): return (x + s * (lx * ca - ly * sa), y + s * (lx * sa + ly * ca))
    body = [P(-60 * math.cos(th), 26 * math.sin(th)) for th in [i * 2 * math.pi / 30 for i in range(30)]]
    d.polygon(body, fill=A(col, a))
    d.polygon([P(50, 0), P(86, -26), P(80, 0), P(86, 26)], fill=A(col, a))
    d.polygon([P(-6, -24), P(20, -40), P(26, -20)], fill=A(col, a * 0.85))
    ex, ey = P(-38, -6)
    E(d, ex, ey, 6 * s, 6 * s, A(INK, a))


def caiman(d, x, y, s, a, flash=0.0):
    """side-view caiman head, snout pointing left; (x,y) = jaw hinge"""
    if a <= 0: return

    def P(lx, ly): return (x + lx * s, y + ly * s)
    col = tuple(int(lerp(c, e, flash)) for c, e in zip(CAIMAN, ELEC_W))
    d.rectangle((x - 10 * s, y - 72 * s, W + 20, y + 120 * s), fill=A(col, a))  # neck running off-screen
    up = [P(20, -74), P(-60, -82), P(-150, -62), P(-260, -40), P(-330, -32), P(-352, -14), P(-336, 0), P(20, 0)]
    lo = [P(20, 0), P(-332, 0), P(-322, 16), P(-210, 28), P(-60, 40), P(20, 46)]
    d.polygon(up, fill=A(col, a))
    d.polygon(lo, fill=A(tuple(int(c * 0.85) for c in col), a))
    for k in range(11):  # teeth
        tx = -318 + k * 28
        d.polygon([P(tx, 0), P(tx + 8, 12), P(tx + 16, 0)], fill=A(CREAM, a))
    E(d, *P(-80, -88), 26 * s, 20 * s, A(col, a))  # eye bump
    E(d, *P(-80, -92), 11 * s, 9 * s, A(GOLD, a))
    d.line([P(-80, -101), P(-80, -83)], fill=A(INK, a), width=max(2, int(4 * s)))
    E(d, *P(-336, -36), 9 * s, 7 * s, A(col, a))  # nostril
    for k in range(6):  # scutes
        sx = -40 + k * 26
        d.polygon([P(sx, -72), P(sx + 10, -86), P(sx + 20, -72)], fill=A(CAIMAN_D, a))


SA_OUT = [(-77, 8), (-72, 12), (-63, 10.5), (-60, 8), (-52, 5), (-50, 0), (-44, -2.5), (-35, -5), (-35, -9),
          (-39, -15), (-41, -22), (-48, -26), (-53, -34), (-58, -38), (-62, -39), (-65, -42), (-66, -47), (-69, -52),
          (-70, -55), (-74, -52), (-75, -46), (-73, -38), (-71, -30), (-70, -18), (-76, -14), (-81, -6), (-80, -1),
          (-80, 1), (-78, 7)]
AMAZON = [(-77, -5), (-73, -4), (-70, -3.8), (-65, -3.4), (-60, -3.1), (-55, -2.3), (-52, -1.6), (-50, -0.4)]
TRIBS = [[(-68, -9), (-65, -6), (-62, -4)], [(-60, 2), (-60, -1), (-60.5, -3)], [(-56, -9), (-57, -6), (-56.5, -2.6)]]


def mp(lon, lat):
    return (CX + (lon + 58) * 13.4, 560 + (12 - lat) * 13.4)


# ---------- scenes ----------
def gauge(L, d, t, cx, cy, r, val, a):
    if a <= 0: return
    d.pieslice((cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24), 180, 360, fill=A((34, 26, 20), a))
    d.arc((cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24), 180, 360, fill=A(GOLD, a), width=5)
    d.arc((cx - r, cy - r, cx + r, cy + r), 180 + 180 * 0.8, 360, fill=A(RED, a), width=18)
    d.arc((cx - r, cy - r, cx + r, cy + r), 180, 180 + 180 * 0.8, fill=A(DIM, a), width=6)
    for k in range(0, 11):
        ang = math.radians(180 + 18 * k)
        r0 = r - (38 if k % 5 == 0 else 26)
        d.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r, cy + math.sin(ang) * r)],
               fill=A(CREAM, a), width=5 if k % 5 == 0 else 3)
        if k % 2 == 0:
            place(L, timg(str(k * 100), 'cardob', 34, CREAM), cx + math.cos(ang) * (r - 80), cy + math.sin(ang) * (r - 80) + 6, a=a)
    d.line([(cx - r - 24, cy), (cx + r + 24, cy)], fill=A(GOLD, a), width=5)
    ang = math.radians(180 + 180 * clamp(val / 1000, 0, 1.03))
    tip = (cx + math.cos(ang) * (r - 20), cy + math.sin(ang) * (r - 20))
    d.line([(cx, cy), tip], fill=A(RED, a), width=9)
    E(d, cx, cy, 22, 22, A(GOLD, a))
    return tip


def s1(L, d, t, G, T):  # 0-3.65 "This animal can" 0.2-1.0 / "zap you" 1.0-1.4 / "up to" 1.6-1.8 / "860 volts" 1.8-3.5
    place(L, timg('860', 'anton', 520, ELEC, shadow=False), CX, 820, a=0.07 * clamp(t * 3), s=1.08 - 0.08 * eo(t / T))
    rise(L, timg('This animal can', 'cardoi', 72, GOLD), CX, 320, t, 0.1, 0.4)
    wobble(L, 'ZAP YOU', 'anton', 200, CREAM, CX, 490, t, G, 0.95)
    q = eo(p(t, 0.3, 0.5))
    v = 860 * eback(p(t, 1.85, 1.0), 1.2)
    if t > 2.85: v = 860 + 14 * math.sin(t * 40) * math.exp(-(t - 2.85) * 4)
    tip = gauge(L, d, t, CX, 1060, 290, v, q)
    if t > 1.6:
        place(L, timg('UP TO', 'cardob', 38, GOLD, track=6), CX, 1135, a=clamp((t - 1.6) * 4))
        n = 860 if t > 2.85 else int(round(clamp(v, 0, 860)))
        place(L, timg(f'{n} VOLTS', 'anton', 120, RED), CX, 1225, a=clamp((t - 1.75) * 4))
    pts = wave_spine(880, 1420, 600, 0.0, G, amp=14)
    eel(d, pts, 34, eo(p(t, 0.2, 0.5)), G, glow=clamp((t - 2.6) * 3))
    if t > 2.0 and tip:
        bolt(d, (pts[0][0] - 10, pts[0][1] - 30), (tip[0], tip[1] + 40), int(t * 14), clamp((t - 2.0) * 4) * (0.7 + 0.3 * math.sin(t * 30)), 5)
        sparks(d, pts, t, clamp((t - 2.6) * 3), n=4, reach=80)


def s2(L, d, t, G, T):  # 3.65-7.0 "It's the electric eel" 0.15-1.55 / "which isn't even an eel" 1.75-3.15
    show(L, timg("It's the", 'cardoi', 64, GOLD), CX, 310, t, 0.1)
    show(L, timg('ELECTRIC', 'anton', 165, CREAM), CX, 450, t, 0.45, kind='pop')
    show(L, timg('EEL', 'anton', 230, GOLD), CX, 650, t, 1.1, kind='pop')
    if t > 2.0:
        q = eo(p(t, 2.0, 0.35))
        d.line([(CX - 150, 655), (CX - 150 + 300 * q, 640)], fill=A(RED, 1), width=18)
    pts = wave_spine(CX + 340 - 60 * eo(p(t, 0, T)), 1000, 760, 0.0, G, amp=22)
    eel(d, pts, 46, eo(p(t, 0.0, 0.4)), G)
    sparks(d, pts, t, 0.6 if 0.2 < t < 1.6 else 0, n=3, reach=70)
    show(L, stamp('NOT AN EEL', RED, 110, -7), CX, 1300, t, 2.7, kind='pop')


def s3(L, d, t, G, T):  # 7.0-9.15 "It's a knifefish" 0.2-1.1 / "from the Amazon" 1.1-1.8
    show(L, timg("It's a", 'cardoi', 60, GOLD), CX, 300, t, 0.05)
    show(L, timg('KNIFEFISH', 'anton', 160, CREAM), CX, 420, t, 0.35, kind='pop')
    q = eo(p(t, 0.0, 0.5))
    pts = [mp(*c) for c in SA_OUT]
    d.polygon(pts, fill=A(LAND, q * 0.9))
    d.line(pts + [pts[0]], fill=A(GOLD, q), width=4)
    for tr in TRIBS:
        rq = eo(p(t, 1.0, 0.6))
        if rq > 0:
            d.line([mp(*c) for c in tr], fill=A(RIVER, rq * 0.8), width=4)
    rq = eio(p(t, 0.9, 0.8))
    if rq > 0:
        k = rq * (len(AMAZON) - 1)
        seg = [mp(*c) for c in AMAZON[:int(k) + 1]]
        i = int(k)
        if i < len(AMAZON) - 1:
            a0, a1 = mp(*AMAZON[i]), mp(*AMAZON[i + 1])
            seg.append((lerp(a0[0], a1[0], k - i), lerp(a0[1], a1[1], k - i)))
        if len(seg) > 1:
            d.line(seg, fill=A(RIVER, 1), width=9, joint='curve')
    if t > 1.3:
        x, y = mp(-61, -3.1)
        pq = eo(p(t, 1.3, 0.3))
        pulse = (t * 1.6) % 1
        d.ellipse((x - 20 - 60 * pulse, y - 20 - 60 * pulse, x + 20 + 60 * pulse, y + 20 + 60 * pulse), outline=A(ELEC, (1 - pulse) * pq), width=4)
        E(d, x, y, 16 * pq, 16 * pq, A(RED, 1))
        place(L, chip('AMAZON', GOLD, 40), x - 10, y - 75, a=pq)


def s4(L, d, t, G, T):  # 9.15-15.4 "About 80 percent" 0.25-1.25 / "of its body" 1.25-1.85 / "is electric organs" 1.85-3.05 / "thousands of cells" 3.35-4.45 / "stacked like tiny batteries" 4.45-6.05
    show(L, timg('ABOUT', 'cardob', 40, GOLD, track=6), CX, 300, t, 0.2)
    show(L, timg('80%', 'anton', 210, RED), CX, 420, t, 0.6, kind='pop')
    show(L, timg('of its body is', 'cardoi', 56, CREAM), CX, 545, t, 1.3)
    show(L, timg('ELECTRIC ORGANS', 'anton', 92, ELEC), CX, 630, t, 1.9, kind='pop')
    pts = wave_spine(CX + 410, 820, 830, 0.0, G * 0.4, amp=10, speed=0.8)
    org = eio(p(t, 0.8, 1.6))
    eel(d, pts, 46, 1, G, organ=org)
    if org > 0:  # length bracket under the organ
        x0, x1 = pts[int(len(pts) * 0.2)][0], pts[-1][0]
        xe = lerp(x0, x1, org)
        d.line([(x0, 900), (xe, 900)], fill=A(GOLD, 1), width=4)
        d.line([(x0, 888), (x0, 912)], fill=A(GOLD, 1), width=4)
        d.line([(xe, 888), (xe, 912)], fill=A(GOLD, 1), width=4)
    if t > 3.2:
        q = eo(p(t, 3.2, 0.5))
        mx, my = pts[22]
        d.ellipse((mx - 40, my - 40, mx + 40, my + 40), outline=A(CREAM, q), width=5)
        d.line([(mx - 20, my + 40), (CX - 330, 1010)], fill=A(CREAM, 0.5 * q), width=3)
        d.line([(mx + 20, my + 40), (CX + 330, 1010)], fill=A(CREAM, 0.5 * q), width=3)
        d.rounded_rectangle((CX - 360, 1010, CX + 360, 1400), radius=28, fill=A((30, 24, 18), q), outline=A(GOLD, q), width=4)
        show(L, chip('THOUSANDS OF CELLS', GOLD, 36), CX, 1010, t, 3.35, kind='pop')
        rows, cols = 4, 6
        for r_ in range(rows):
            for c_ in range(cols):
                k = r_ * cols + c_
                bq = eo(p(t, 3.6 + k * 0.085, 0.25))
                bx, by = CX - 280 + c_ * 112, 1110 + r_ * 78 - (1 - bq) * 40
                battery(d, bx, by, 90, 52, 0.0, bq * q)
        show(L, timg('stacked like tiny batteries', 'cardoi', 56, CREAM), CX, 1470, t, 4.5)


def s5(L, d, t, G, T):  # 15.4-21.0 "Fire them all together" 0.2-1.3 / "and the record jolt" 1.7-2.7 / "is about seven times" 2.8-4.0 / "an American wall socket" 4.0-5.4
    show(L, timg('FIRE THEM ALL', 'anton', 130, CREAM), CX, 320, t, 0.15, kind='pop')
    rows, cols = 3, 6
    lit_end = 0
    for r_ in range(rows):
        for c_ in range(cols):
            k = r_ * cols + c_
            lit = 1.0 if t > 0.45 + k * 0.045 else 0.0
            battery(d, CX - 280 + c_ * 112, 470 + r_ * 70, 90, 50, lit, 1)
    if t > 1.3:
        q = clamp((t - 1.3) * 5) * (1 - p(t, 2.7, 0.3))
        for k in range(3):
            bolt(d, (CX - 120 + k * 120, 640), (CX + (k - 1) * 30, 830), int(t * 16) * 7 + k, q, 6)
    show(L, chip('RECORD JOLT', RED, 44, CREAM), CX, 860, t, 1.75, kind='pop')
    show(L, timg('ABOUT', 'cardob', 38, GOLD, track=6), CX, 960, t, 2.8)
    show(L, timg('7×', 'anton', 190, GOLD), CX, 1070, t, 3.0, kind='pop')
    for k in range(7):
        ts = 3.0 + k * 0.12
        if t > ts:
            q = eo(p(t, ts, 0.25))
            gl = clamp(1 - (t - ts) * 3)
            outlet(d, CX - 360 + k * 120, 1260, 0.95 * (0.6 + 0.4 * eback(p(t, ts, 0.35))), q, glow=gl)
    show(L, timg('an American wall socket', 'cardoi', 56, CREAM), CX, 1400, t, 4.1)
    show(L, timg('(about 120 V each)', 'cardoi', 40, DIM), CX, 1468, t, 4.6)


PULSES = [2.5, 2.62, 3.25, 3.37, 4.3, 4.42]


def s6(L, d, t, G, T):  # 21.0-28.05 "When fish hide" 0.2-1.3 / "it sends quick double pulses" 1.5-3.6 / "that make their muscles twitch" 3.9-5.3 / "and give away where they are" 5.6-6.8
    q = eo(p(t, 0.0, 0.4))
    d.rectangle((60, 640, W - 60, 1460), fill=A(WATER, 0.85 * q))
    surf = [(60 + i * 24, 640 + 6 * math.sin(i * 0.6 + G * 3)) for i in range(41)]
    d.line(surf, fill=A(ELEC, 0.5 * q), width=3)
    for k in range(7):  # weeds
        bx = 110 + k * 140 + (60 if k > 4 else 0)
        pts = [(bx + 18 * math.sin(j * 0.5 + G * 1.5 + k) * j / 8, 1460 - j * 26) for j in range(9)]
        d.line(pts, fill=A((60, 96, 62), 0.8 * q), width=8, joint='curve')
    show(L, timg('When fish hide…', 'cardoi', 70, CREAM), CX, 320, t, 0.15)
    # hidden fish + twitch
    tw = 0.0
    if 4.4 < t < 5.6: tw = math.sin(t * 70) * (1 - p(t, 4.4, 1.2))
    fx, fy = 820 + tw * 12, 1200 + tw * 6
    fish(d, fx, fy, 1.0, q * (0.55 + 0.45 * clamp((t - 4.4) * 3)), ang=tw * 0.35)
    if 4.4 < t < 5.8:
        for k in range(3):
            rr = 50 + ((t - 4.4) * 160 + k * 40) % 140
            d.arc((fx - rr, fy - rr * 0.7, fx + rr, fy + rr * 0.7), 200, 340, fill=A(CREAM, 0.5 * (1 - rr / 190)), width=3)
    for (rx, ry, rw, rh) in ((760, 1290, 120, 80), (880, 1270, 110, 95), (820, 1330, 160, 70), (960, 1330, 90, 60)):
        E(d, rx, ry, rw, rh, A(ROCK, q))
        E(d, rx - rw * 0.3, ry - rh * 0.4, rw * 0.35, rh * 0.25, A((96, 86, 74), q))
    # eel lurking on the left
    pts = wave_spine(430, 1060, 480, 0.25, G, amp=12)
    eel(d, pts, 34, q, G)
    hx, hy = pts[0]
    # pulse rings
    for pt in PULSES:
        u = t - pt
        if 0 < u < 0.9:
            rr = 40 + 760 * u
            d.arc((hx - rr, hy - rr, hx + rr, hy + rr), -60, 60, fill=A(ELEC, 0.9 * (1 - u / 0.9)), width=5)
            if u < 0.1: E(d, hx + 30, hy, 26, 26, A(ELEC_W, 0.8))
    # oscilloscope
    if t > 1.4:
        sq = eo(p(t, 1.4, 0.4))
        x0, x1, y0, y1 = CX - 340, CX + 340, 420, 540
        d.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=A((10, 18, 22), sq), outline=A(GOLD, sq), width=3)
        for gx in range(1, 8):
            d.line([(x0 + gx * 85, y0 + 6), (x0 + gx * 85, y1 - 6)], fill=A((40, 60, 60), sq), width=1)
        base = y1 - 22
        tr = []
        for i in range(160):
            tt = t - 1.6 + 1.6 * i / 159
            v = sum(math.exp(-((tt - pt) / 0.012) ** 2) for pt in PULSES)
            tr.append((x0 + 10 + (x1 - x0 - 20) * i / 159, base - 86 * v + 1.5 * math.sin(i * 1.7 + t * 30)))
        d.line(tr, fill=A(ELEC, sq), width=4)
        show(L, chip('QUICK DOUBLE PULSES', GOLD, 34), CX, 590, t, 2.45, kind='pop')
    show(L, timg('TWITCH!', 'anton', 110, RED), 800, 990, t, 4.4, 5.5, kind='pop')
    if t > 5.65:
        cq = eo(p(t, 5.65, 0.45))
        rr = lerp(220, 100, cq)
        d.ellipse((fx - rr, fy - rr, fx + rr, fy + rr), outline=A(RED, cq), width=6)
        for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.line([(fx + sx * (rr - 30), fy + sy * (rr - 30)), (fx + sx * (rr + 30), fy + sy * (rr + 30))], fill=A(RED, cq), width=6)
        show(L, stamp('FOUND.', RED, 96, 6), 760, 960, t, 6.0, kind='pop')


def s7(L, d, t, G, T):  # 28.05-35.45 "And when it's cornered" 0.25-1.05 / "it can leap out of the water" 1.35-2.85 / "press its chin against the attacker" 3.15-4.75 / "and send the current straight through its body" 4.95-7.15
    WL = 1150
    show(L, timg('CORNERED?', 'anton', 150, RED), CX, 330, t, 0.2, kind='pop')
    show(L, timg('IT LEAPS OUT', 'anton', 110, CREAM), CX, 480, t, 1.4, kind='pop')
    show(L, timg('chin against the attacker', 'cardoi', 54, GOLD), CX, 580, t, 3.2)
    show(L, timg('CURRENT GOES', 'anton', 104, ELEC), CX, 690, t, 5.0, kind='pop')
    show(L, timg('STRAIGHT THROUGH IT.', 'anton', 92, RED), CX, 800, t, 5.5, kind='pop')
    shock = clamp((t - 4.95) * 3) if t > 4.95 else 0
    flash = shock * (0.5 + 0.5 * math.sin(t * 45)) * 0.6
    cx_, cy_ = 990, 1070
    caiman(d, cx_, cy_, 0.8, eo(p(t, 0.0, 0.5)), flash)
    lq = eio(p(t, 1.4, 1.0))
    press = eo(p(t, 3.1, 0.5))
    head = (lerp(560, 676, lq) + 10 * press, lerp(1330, 1060, lq))
    tail = (110, 1400)
    ctrl = (lerp(330, 560, lq), lerp(1380, 1420, lq))
    pts = bez_spine(head, ctrl, tail, t=G, amp=10 * (1 - lq) + 3)
    eel(d, pts, 34, eo(p(t, 0.0, 0.4)), G, glow=shock, up=1)
    if 1.6 < t < 2.4:  # splash
        u = p(t, 1.6, 0.8)
        for k in range(9):
            ang = math.pi + 0.3 + k * 0.32
            r = 30 + 160 * u
            x = 600 + math.cos(ang) * r; y = WL + math.sin(ang) * r * 0.8 + 260 * u * u
            E(d, x, y, 9, 9, A(ELEC_W, 0.8 * (1 - u)))
    # water tint over submerged parts
    def wt(dd):
        dd.rectangle((60, WL, W - 60, 1470), fill=A(WATER, 0.62))
        dd.line([(60 + i * 24, WL + 5 * math.sin(i * 0.7 + G * 3)) for i in range(41)], fill=A(ELEC, 0.6), width=3)
    overlay(L, wt)
    if press > 0.5 and t > 3.4 and t < 4.95:
        E(d, head[0] + 18, head[1] - 4, 14, 14, A(ELEC_W, 0.6 + 0.4 * math.sin(t * 30)))
    if shock > 0:
        path = [(head[0] + 14, head[1] - 4), (770, 1070), (900, 1095), (985, 1220), (900, 1380), (520, 1440), tail] + pts[::-1]
        segs = []
        tot = 0
        for i in range(len(path) - 1):
            l = math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1])
            segs.append((path[i], path[i + 1], tot, l)); tot += l
        d.line(path, fill=A(ELEC, 0.25 * shock), width=10, joint='curve')
        sp = 46
        off = (t * 520) % sp
        dd = off
        for (a0, a1, s0, l) in segs:
            while dd < s0 + l:
                u = (dd - s0) / max(l, 1e-6)
                E(d, lerp(a0[0], a1[0], u), lerp(a0[1], a1[1], u), 7, 7, A(ELEC_W, shock))
                dd += sp
        for k in range(3):
            bolt(d, (head[0] + 10, head[1] - 10), (head[0] + 120 + 40 * k, head[1] - 70 + 50 * k), int(t * 16) * 5 + k, shock, 4, levels=3)


def s8(L, d, t, G, T):  # 35.45-37.0 "Would you want this power?" 0.25-1.35
    pop(L, timg('WOULD YOU WANT', 'anton', 120, CREAM), CX, 520, t, 0.15)
    pop(L, timg('THIS POWER?', 'anton', 170, RED), CX, 690, t, 0.75)
    pts = wave_spine(CX + 300, 1150, 600, 0.0, G, amp=24)
    eel(d, pts, 40, 1, G, glow=0.8)
    sparks(d, pts, t, 1, n=6, reach=110, seed=5)


def s9(L, d, t, G, T):  # 37.0-42.0 "Follow" 0.2-0.5 / "for a fact that sounds made up" 0.5-2.3 / "every day" 2.7-3.5
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 380, t, 0.15)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 555, t, 0.5, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 715, t, 2.7)
    pts = wave_spine(CX + 330 - 30 * t, 1080, 640, 0.0, G, amp=22)
    eel(d, pts, 40, eo(p(t, 0.1, 0.5)), G)
    for k, tz in enumerate((1.0, 2.0, 2.75)):
        if tz < t < tz + 0.35:
            sparks(d, pts, t, 1 - (t - tz) / 0.35, n=6, reach=100, seed=k)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9]
CUTS = [0.0, 3.65, 7.0, 9.15, 15.4, 21.0, 28.05, 35.45, 37.0, 42.0]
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
