"""Woodpecker: slams its head into trees like a jackhammer (23:00 slot, 2026-12-21, animal-facts channel).
Devices: a shape-drawn woodpecker on a bark trunk with a hinged pecking head and flying wood chips; a vibrating
jackhammer silhouette; a 1-second STOPWATCH whose 20 ticks light up; a two-bar CHART (1200 g vs ~80 g with a football
helmet and a red concussion line); an X-RAY head cross-section with a spring between beak and skull ("old idea");
a BLUEPRINT card of a helmet with a spring; a scrolling high-speed FILM STRIP + "the opposite" stamp over a crossed
spring; a hammer + SPLIT CARDS soft vs stiff head; a brain-size comparison (human vs woodpecker); head swap arrows
for the question; CTA with pecking.
Usage: python3 ep_2026_12_21_woodpecker.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-21-2300')
os.makedirs(R.HERE, exist_ok=True)

PLUM = (58, 56, 62)
PLUM_L = (92, 88, 96)
WHITE = (236, 228, 210)
CAP = (214, 52, 40)
BEAK = (196, 186, 160)
BARK = (112, 80, 54)
BARK_D = (78, 54, 36)
BARK_L = (146, 108, 74)
CHIPC = (214, 176, 120)
STEEL = (130, 136, 142)
STEEL_D = (84, 88, 94)
BRAIN = (222, 150, 160)
BLUE = (30, 52, 86)
BLUE_L = (90, 130, 180)
SKIN = (222, 176, 140)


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


def rot(u, v, th): return (u * math.cos(th) - v * math.sin(th), u * math.sin(th) + v * math.cos(th))


def rell(cx, cy, rx, ry, ang, n=36):
    return [(cx + rot(rx * math.cos(2 * math.pi * k / n), ry * math.sin(2 * math.pi * k / n), ang)[0],
             cy + rot(rx * math.cos(2 * math.pi * k / n), ry * math.sin(2 * math.pi * k / n), ang)[1]) for k in range(n)]


# ---------- peck timing ----------
def peckv(t, t0, rate, t1=1e9):
    """0 = head back, 1 = beak on the wood."""
    if t < t0 or t > t1: return 0.0
    ph = ((t - t0) * rate) % 1
    return eio(1 - abs(ph - 0.3) / 0.3) if ph < 0.6 else 0.0


def chips(d, x, y, t, t0, rate, t1=1e9, s=1.0, a=1.0, flip=False, n_per=2, big=1.0):
    """wood chips spraying from (x, y) on every strike between t0 and t1"""
    if t < t0 or a <= 0: return
    sg = -1 if flip else 1
    k1 = int((min(t, t1) - t0) * rate)
    for k in range(max(0, k1 - 6), k1 + 1):
        tk = t0 + (k + 0.3) / rate
        age = t - tk
        if age < 0 or age > 0.7 or tk > t1: continue
        rr = random.Random(k * 31 + int(t0 * 100))
        for j in range(n_per):
            vx = sg * rr.uniform(160, 420) * s * big
            vy = rr.uniform(-380, -80) * s * big
            px = x + vx * age
            py = y + vy * age + 900 * s * age * age
            ang = rr.uniform(0, 6) + age * 12
            sz = rr.uniform(5, 10) * s * big
            al = a * clamp(1 - age / 0.7)
            pts = [(px + rot(sz, sz * 0.4, ang)[0], py + rot(sz, sz * 0.4, ang)[1]),
                   (px + rot(-sz, sz * 0.4, ang)[0], py + rot(-sz, sz * 0.4, ang)[1]),
                   (px + rot(-sz, -sz * 0.4, ang)[0], py + rot(-sz, -sz * 0.4, ang)[1]),
                   (px + rot(sz, -sz * 0.4, ang)[0], py + rot(sz, -sz * 0.4, ang)[1])]
            d.polygon(pts, fill=A(CHIPC, al))


# ---------- woodpecker (faces the trunk on its left unless flip) ----------
def bird(d, x, y, s, a, peck=0.0, flip=False, head_only=False):
    """(x, y) = where the feet grip the trunk. Returns the beak-tip position."""
    if a <= 0: return (x, y)
    sg = -1 if flip else 1
    def T(u, v): return (x + sg * u * s, y + v * s)
    def poly(pts, col, out=None, w=0):
        d.polygon([T(u, v) for u, v in pts], fill=A(col, a), outline=A(out, a) if out else None, width=int(w * s) if out else 0)
    piv = (26, -74)
    th = 0.28 * (1 - peck)           # head tilted back at rest
    du = -14 * peck                  # head drives forward into the wood
    def HT(u, v):
        r = rot(u - piv[0], v - piv[1], th)
        return T(piv[0] + r[0] + du, piv[1] + r[1])
    def hpoly(pts, col):
        d.polygon([HT(u, v) for u, v in pts], fill=A(col, a))
    def hell(cx, cy, rx, ry, col, ang=0.0):
        hpoly(rell(cx, cy, rx, ry, ang, 28), col)
    if not head_only:
        poly([(14, 40), (2, 150), (28, 150), (42, 46)], PLUM)                       # stiff tail propped on bark
        poly([(10, 146), (16, 156), (22, 146)], PLUM_L)
        poly(rell(34, -12, 34, 74, -0.22), PLUM, CREAM, 2)                         # body
        poly(rell(20, -8, 15, 54, -0.22), WHITE)                                   # breast
        poly(rell(46, -2, 22, 58, -0.22), PLUM_L)                                  # wing
        for i in range(4):
            for j in range(2):
                u, v = 40 + j * 12 + i * 3, -36 + i * 22
                E(d, *T(u, v), 3.5 * s, 3.5 * s, A(WHITE, a))
        for dv in (26, 42):                                                        # feet
            d.line([T(16, dv), T(0, dv - 4)], fill=A(BEAK, a), width=max(2, int(4 * s)))
        d.polygon([HT(u, v) for u, v in rell(18, -66, 16, 22, 0, 20)], fill=A(PLUM, a))  # neck
    hell(22, -104, 30, 30, PLUM)                                                    # head
    hell(30, -120, 18, 13, CAP)                                                     # red cap
    hell(20, -96, 22, 6, WHITE, -0.12)                                              # cheek stripe
    hpoly([(0, -112), (-54, -104), (0, -96)], BEAK)                                 # chisel beak
    hpoly([(0, -104), (-54, -104), (0, -96)], (160, 150, 128))
    hell(10, -108, 4.5, 4.5, CREAM)
    hell(10, -108, 2.3, 2.3, INK)
    return HT(-54, -104)


def trunk(d, x, y0, y1, w, a, seed=1):
    if a <= 0: return
    d.rectangle((x - w / 2, y0, x + w / 2, y1), fill=A(BARK, a))
    rr = random.Random(seed)
    for k in range(9):
        xx = x - w / 2 + rr.uniform(0.1, 0.9) * w
        ya = y0 + rr.uniform(0, 0.7) * (y1 - y0)
        d.line([(xx, ya), (xx + rr.uniform(-6, 6), ya + rr.uniform(80, 260))], fill=A(BARK_D, a), width=4)
    d.line([(x + w / 2 - 6, y0), (x + w / 2 - 6, y1)], fill=A(BARK_L, a * 0.6), width=5)
    if y0 > 300:
        d.ellipse((x - w / 2 - 4, y0 - 10, x + w / 2 + 4, y0 + 10), fill=A(BARK_L, a))


def jackhammer(d, x, y, s, a, buzz=0.0):
    if a <= 0: return
    j = buzz * math.sin(buzz * 97 + x) * 5
    x += j
    def R_(x0, y0, x1, y1, col): d.rectangle((x + x0 * s, y + y0 * s, x + x1 * s, y + y1 * s), fill=A(col, a))
    R_(-110, -200, 110, -172, STEEL_D)
    R_(-124, -206, -88, -166, INK); R_(88, -206, 124, -166, INK)
    R_(-46, -176, 46, 40, STEEL)
    R_(-46, -110, 46, -96, STEEL_D); R_(-46, -50, 46, -36, STEEL_D)
    R_(-18, 40, 18, 90, STEEL_D)
    d.polygon([(x - 12 * s, y + 90 * s), (x + 12 * s, y + 90 * s), (x, y + 150 * s)], fill=A(STEEL, a))


def stopwatch(d, x, y, r, a, frac, lit):
    if a <= 0: return
    d.rectangle((x - 22, y - r - 46, x + 22, y - r - 16), fill=A(GOLD, a))
    d.rounded_rectangle((x - 40, y - r - 62, x + 40, y - r - 40), radius=8, fill=A(GOLD, a))
    d.ellipse((x - r - 14, y - r - 14, x + r + 14, y + r + 14), fill=A(GOLD, a))
    d.ellipse((x - r, y - r, x + r, y + r), fill=A((36, 28, 22), a))
    for k in range(20):
        an = -math.pi / 2 + 2 * math.pi * k / 20
        on = k < lit
        c = RED if on else (88, 74, 60)
        r0, r1 = r * 0.78, r * 0.94
        d.line([(x + r0 * math.cos(an), y + r0 * math.sin(an)), (x + r1 * math.cos(an), y + r1 * math.sin(an))],
               fill=A(c, a), width=14 if on else 9)
    an = -math.pi / 2 + 2 * math.pi * frac
    d.line([(x, y), (x + r * 0.72 * math.cos(an), y + r * 0.72 * math.sin(an))], fill=A(CREAM, a), width=8)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=A(CREAM, a))


def helmet(d, x, y, s, a, col=(200, 200, 205)):
    if a <= 0: return
    d.chord((x - 70 * s, y - 70 * s, x + 70 * s, y + 70 * s), 160, 380, fill=A(col, a))
    d.rectangle((x - 66 * s, y - 4 * s, x + 30 * s, y + 18 * s), fill=A(col, a))
    for dy in (6, 30):
        d.line([(x + 30 * s, y + dy * s), (x + 86 * s, y + dy * s)], fill=A(GOLD, a), width=max(2, int(6 * s)))
    d.line([(x + 84 * s, y + 4 * s), (x + 84 * s, y + 34 * s)], fill=A(GOLD, a), width=max(2, int(6 * s)))
    d.line([(x - 40 * s, y - 64 * s), (x - 40 * s, y + 0)], fill=A(RED, a), width=max(2, int(8 * s)))


def spring(d, x0, y0, x1, y1, a, n=7, amp=22, col=GOLD, w=6):
    if a <= 0: return
    pts = [(x0, y0)]
    for k in range(1, 2 * n):
        q = k / (2 * n)
        px, py = lerp(x0, x1, q), lerp(y0, y1, q)
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        sg = 1 if k % 2 else -1
        pts.append((px + nx * amp * sg, py + ny * amp * sg))
    pts.append((x1, y1))
    d.line(pts, fill=A(col, a), width=w, joint='curve')


def hammer(d, x, y, s, a, ang=0.0):
    if a <= 0: return
    def P(u, v):
        r = rot(u, v, ang); return (x + r[0] * s, y + r[1] * s)
    d.polygon([P(-10, 0), P(10, 0), P(10, 220), P(-10, 220)], fill=A(BARK_L, a))
    d.polygon([P(-80, -36), P(60, -36), P(60, 30), P(-80, 30)], fill=A(STEEL, a))
    d.polygon([P(-80, -36), P(-96, -26), P(-96, 20), P(-80, 30)], fill=A(STEEL_D, a))


def human_head(d, x, y, s, a, brain=True):
    if a <= 0: return
    E(d, x, y, 150 * s, 165 * s, A(SKIN, a))
    d.polygon([(x - 150 * s, y + 10 * s), (x - 176 * s, y + 70 * s), (x - 140 * s, y + 80 * s), (x - 110 * s, y + 160 * s),
               (x + 60 * s, y + 200 * s), (x + 90 * s, y + 120 * s)], fill=A(SKIN, a))
    d.rectangle((x - 30 * s, y + 150 * s, x + 70 * s, y + 280 * s), fill=A(SKIN, a))
    if brain:
        E(d, x + 14 * s, y - 40 * s, 112 * s, 92 * s, A(BRAIN, a))
        for k in range(4):
            d.arc((x - 80 * s + k * 40 * s, y - 110 * s, x - 20 * s + k * 40 * s, y + 10 * s), 200, 340, fill=A((190, 110, 124), a), width=max(2, int(5 * s)))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.8 "This bird can" 0.2-0.9 / "slam its head" 0.9-1.7 / "into a tree" 1.7-2.4 / "like a jackhammer" 2.4-3.4
    show(L, timg('THIS BIRD CAN', 'anton', 104, CREAM), CX, 300, t, 0.15, kind='pop')
    show(L, timg('SLAM ITS HEAD', 'anton', 128, GOLD), CX, 425, t, 0.88, kind='pop')
    show(L, timg('INTO A TREE', 'anton', 104, CREAM), CX, 550, t, 1.68, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    trunk(d, 270, 640, H, 120, q)
    rate = 9 if t < 2.7 else 14
    t0 = 0.95 if t < 2.7 else 2.75
    pk = peckv(t, t0, rate)
    tip = bird(d, 330, 1130, 2.1, q, peck=pk)
    chips(d, 330, tip[1], t, 0.95, 9, 2.7, s=1.4, a=q)
    chips(d, 330, tip[1], t, 2.75, 14, s=1.4, a=q)
    ja = eo(p(t, 2.45, 0.4))
    jackhammer(d, 790, 1060, 1.05, ja, buzz=G if t > 2.7 else 0.0)
    show(L, timg('LIKE A', 'cardoi', 62, GOLD), 790, 760, t, 2.4)
    show(L, timg('JACKHAMMER', 'anton', 112, RED), CX, 1420, t, 2.65, kind='pop')


def s2(L, d, t, G, T):  # 3.8-5.6 "Meet the" 0.4-0.7 / "woodpecker" 0.7-1.4
    show(L, timg('MEET THE', 'cardoi', 70, CREAM), CX, 310, t, 0.3)
    show(L, timg('WOODPECKER', 'anton', 160, GOLD), CX, 440, t, 0.62, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    trunk(d, 300, 600, H, 130, q, seed=3)
    bob = 0.25 * (0.5 + 0.5 * math.sin(G * 5))
    bird(d, 365, 1150, 2.9, q, peck=bob)
    show(L, chip('RED CAP', CAP, 38, fg=CREAM), 800, 700, t, 0.9, kind='pop')
    d.line([(720, 730), (560, 790)], fill=A(CREAM, eo(p(t, 1.0, 0.3))), width=4)


def s3(L, d, t, G, T):  # 5.6-9.0 "It can peck" 0.4-1.0 / "up to about" 1.0-1.7 / "20" 1.7-2.0 / "times a second" 2.0-3.0
    show(L, timg('UP TO ABOUT', 'anton', 96, CREAM), CX, 300, t, 0.9, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    w = clamp((t - 1.3) / 1.0)
    lit = int(20 * w + 1e-6)
    stopwatch(d, CX + 120, 760, 230, q, w, lit)
    num = timg(f'{lit}', 'anton', 190, RED if lit >= 20 else CREAM)
    place(L, num, CX + 120, 760, a=q)
    show(L, timg('PECKS', 'anton', 110, GOLD), CX + 120, 1110, t, 1.95, kind='pop')
    show(L, timg('PER SECOND', 'anton', 92, CREAM), CX + 120, 1225, t, 2.25, kind='pop')
    trunk(d, 150, 1260, H, 90, q, seed=5)
    pk = peckv(t, 1.3, 10, 2.4)
    tip = bird(d, 195, 1560, 1.25, q, peck=pk)
    chips(d, 195, tip[1], t, 1.3, 10, 2.4, s=1.0, a=q)


CH_X0, CH_Y, CH_K = 160, 1340, 0.6   # chart: baseline y, px per g


def chart(L, d, t, a, v1, v2, show2):
    if a <= 0: return
    d.line([(CH_X0, CH_Y), (900, CH_Y)], fill=A(CREAM, a), width=6)
    h1 = v1 * CH_K
    d.rectangle((300, CH_Y - h1, 460, CH_Y), fill=A(GOLD, a))
    if v1 > 0:
        place(L, timg(f'{int(round(v1)):,}', 'anton', 92, RED if v1 >= 1199 else CREAM), 380, CH_Y - h1 - 70, a=a)
    bird(d, 340, CH_Y + 250, 1.3, a, head_only=True)
    if show2 > 0:
        h2 = v2 * CH_K
        d.rectangle((640, CH_Y - h2, 800, CH_Y), fill=A(STEEL, a * show2))
        if v2 > 0:
            place(L, timg(f'~{int(round(v2))}', 'anton', 80, CREAM), 720, CH_Y - h2 - 60, a=a * show2)
        helmet(d, 700, CH_Y + 110, 0.9, a * show2)


def s4(L, d, t, G, T):  # 9.0-12.6 "Some hits are estimated" 0.4-1.7 / "at around" 1.7-2.2 / "1200" 2.2-2.9 / "Gs" 2.9-3.4
    show(L, timg('SOME HITS: AROUND', 'anton', 92, CREAM), CX, 300, t, 0.35, kind='pop')
    show(L, timg('(ESTIMATED)', 'cardoi', 52, DIM), CX, 395, t, 1.0)
    q = eo(p(t, 0.0, 0.35))
    v = 1200 * eio(p(t, 1.0, 1.9))
    chart(L, d, t, q, v, 0, 0)
    show(L, timg('G-FORCE', 'anton', 100, GOLD), 690, 760, t, 2.85, kind='pop')


def s5(L, d, t, G, T):  # 12.6-15.55 "Football concussions" 0.3-1.2 / "have been linked to roughly" 1.2-2.3 / "80" 2.3-2.8
    show(L, timg('FOOTBALL CONCUSSIONS:', 'anton', 84, CREAM), CX, 300, t, 0.3, kind='pop')
    show(L, timg('ROUGHLY 80 G', 'anton', 104, RED), CX, 405, t, 2.25, kind='pop')
    q = 1.0
    s2_ = eo(p(t, 0.5, 0.4))
    chart(L, d, t, q, 1200, 80 * eio(p(t, 1.9, 0.6)), s2_)
    la = eo(p(t, 2.35, 0.4))
    if la > 0:
        y = CH_Y - 80 * CH_K
        for x in range(CH_X0, 900, 36):
            d.line([(x, y), (x + 20, y)], fill=A(RED, la), width=5)
    show(L, timg('15x', 'anton', 120, GOLD), 690, 760, t, 2.6, kind='pop')


def xray_head(L, d, t, a, sq, cx=650, cy=900):
    """old-idea cross-section: beak - spring - skull - brain. sq = spring compression 0..1"""
    if a <= 0: return
    r = 170
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=A((40, 34, 30), a), outline=A(CREAM, a), width=10)
    E(d, cx + 22, cy - 6, 112, 100, A(BRAIN, a))
    for k in range(4):
        d.arc((cx - 70 + k * 36, cy - 80, cx - 20 + k * 36, cy + 40), 200, 340, fill=A((190, 110, 124), a), width=5)
    bx = cx - r - 70 + 40 * sq            # beak base moves in as the spring squashes
    d.polygon([(bx, cy - 40), (bx - 260 + 40 * sq * 0, cy + 4), (bx, cy + 40)], fill=A(BEAK, a))
    d.rectangle((bx - 6, cy - 44, bx + 6, cy + 44), fill=A(BEAK, a))
    spring(d, bx + 6, cy, cx - r + 4, cy, a, n=5, amp=26 - 6 * sq, col=GOLD, w=7)


def s6(L, d, t, G, T):  # 15.55-20.4 "So for years" 0.15-1.05 / "scientists thought" 1.25-2.15 / "its skull" 2.15-2.85 / "shock absorber" 3.85-4.75
    show(L, timg('FOR YEARS, SCIENTISTS THOUGHT', 'anton', 72, CREAM), CX, 300, t, 0.15, kind='pop')
    show(L, timg('THE SKULL WAS A', 'anton', 96, CREAM), CX, 405, t, 2.15, kind='pop')
    show(L, timg('SHOCK ABSORBER', 'anton', 118, GOLD), CX, 525, t, 3.8, kind='pop')
    q = eo(p(t, 0.0, 0.4))
    sq = 0.5 + 0.5 * math.sin(G * 7) if t > 3.8 else 0.0
    xray_head(L, d, t, q, sq)
    show(L, chip('X-RAY VIEW', BLUE_L, 36, fg=INK), CX, 1160, t, 0.6)
    show(L, stamp_img('OLD IDEA', GOLD, 70, 6), CX + 140, 1330, t, 4.1, kind='pop')


def s7(L, d, t, G, T):  # 20.4-22.9 "and engineers" 0.2-0.8 / "even copied it" 0.9-1.6 / "for helmets" 1.6-2.3
    show(L, timg('ENGINEERS COPIED IT', 'anton', 92, CREAM), CX, 300, t, 0.25, kind='pop')
    show(L, timg('FOR HELMETS', 'anton', 130, GOLD), CX, 420, t, 1.6, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    x0, y0, x1, y1 = 140, 560, 900, 1360
    d.rectangle((x0, y0, x1, y1), fill=A(BLUE, q))
    for gx in range(x0, x1 + 1, 40):
        d.line([(gx, y0), (gx, y1)], fill=A((48, 76, 116), q), width=2)
    for gy in range(y0, y1 + 1, 40):
        d.line([(x0, gy), (x1, gy)], fill=A((48, 76, 116), q), width=2)
    d.rectangle((x0, y0, x1, y1), outline=A(BLUE_L, q), width=5)
    dr = eio(p(t, 0.3, 1.3))       # helmet drawn in progressively
    hx, hy, r = 500, 1020, 250
    if dr > 0:
        d.arc((hx - r, hy - r, hx + r, hy + r), 180, 180 + 180 * dr, fill=A(CREAM, q), width=8)
        d.arc((hx - r + 50, hy - r + 50, hx + r - 50, hy + r - 50), 180, 180 + 180 * dr, fill=A(BLUE_L, q), width=5)
    if dr > 0.6:
        a2 = q * clamp((dr - 0.6) / 0.4)
        d.line([(hx - r, hy), (hx + r - 40, hy)], fill=A(CREAM, a2), width=8)
        for k in range(5):
            an = math.pi + math.pi * (k + 0.5) / 5
            x_a, y_a = hx + (r - 50) * math.cos(an), hy + (r - 50) * math.sin(an)
            x_b, y_b = hx + (r - 2) * math.cos(an), hy + (r - 2) * math.sin(an)
            spring(d, x_a, y_a, x_b, y_b, a2, n=3, amp=9, col=GOLD, w=4)
        d.line([(hx + r - 40, hy + 10), (hx + r + 40, hy + 10)], fill=A(CREAM, a2), width=6)
        d.line([(hx + r - 40, hy + 60), (hx + r + 40, hy + 60)], fill=A(CREAM, a2), width=6)
    place(L, timg('PROTOTYPE  /  SHOCK LAYER', 'cardob', 34, BLUE_L, track=2, shadow=False), 520, 1310, a=q)


def film(L, d, t, G, a, y0=860, h=300):
    if a <= 0: return
    d.rectangle((0, y0, W, y0 + h), fill=A((22, 18, 16), a))
    off = (t * 420) % 260
    for k in range(-1, 6):
        fx = k * 260 - off
        for py in (y0 + 14, y0 + h - 34):
            for j in range(4):
                d.rounded_rectangle((fx + 20 + j * 60, py, fx + 50 + j * 60, py + 20), radius=4, fill=A((70, 60, 50), a))
        bx0, by0 = fx + 20, y0 + 50
        d.rectangle((bx0, by0, bx0 + 220, by0 + h - 100), fill=A((60, 50, 40), a))
        idx = k + int((t * 420) // 260)
        pk = [0.0, 0.5, 1.0, 0.4][idx % 4]
        d.rectangle((bx0, by0, bx0 + 40, by0 + h - 100), fill=A(BARK, a))
        bird(d, bx0 + 40 + 76, by0 + 246, 1.4, a, peck=pk, head_only=True)


def s8(L, d, t, G, T):  # 22.9-27.0 "But in 2022" 0.2-1.5 / "high-speed cameras" 1.8-2.9 / "showed the opposite" 2.9-3.8
    show(L, timg('BUT IN', 'cardoi', 66, CREAM), CX, 300, t, 0.15)
    show(L, timg('2022', 'anton', 190, GOLD), CX, 440, t, 0.45, kind='pop')
    show(L, chip('HIGH-SPEED CAMERAS', CREAM, 44), CX, 650, t, 1.75, kind='pop')
    show(L, timg('up to 4,000 frames per second', 'cardoi', 46, DIM), CX, 740, t, 2.0)
    film(L, d, t, G, eo(p(t, 1.7, 0.4)))
    sa = eo(p(t, 3.15, 0.3))
    if sa > 0:
        spring(d, 340, 1350, 560, 1350, sa, n=5, amp=24, col=GOLD, w=7)
        d.line([(320, 1290), (580, 1410)], fill=A(RED, sa), width=12)
        d.line([(320, 1410), (580, 1290)], fill=A(RED, sa), width=12)
    show(L, stamp_img('THE OPPOSITE', RED, 70, -6), 760, 1350, t, 3.15, kind='pop')


def s9(L, d, t, G, T):  # 27.0-31.75 "It hits like one stiff hammer" 0.3-2.2 / "because a soft head" 2.6-3.5 / "would waste the punch" 3.5-4.5
    show(L, timg('IT HITS LIKE', 'anton', 88, CREAM), CX, 300, t, 0.3, kind='pop')
    show(L, timg('ONE STIFF HAMMER', 'anton', 118, GOLD), CX, 415, t, 1.35, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    fa = q * clamp((2.75 - t) / 0.3)          # bird + hammer, then split cards
    if fa > 0:
        trunk(d, 260, 560, 1420, 120, fa, seed=7)
        pk = peckv(t, 0.4, 3)
        tip = bird(d, 320, 1100, 2.2, fa, peck=pk)
        chips(d, 320, tip[1], t, 0.4, 3, s=1.6, a=fa)
        ha = fa * eo(p(t, 1.75, 0.35))
        hammer(d, 760, 900, 1.05, ha, ang=-0.5 + 0.5 * pk)
    ca = eo(p(t, 2.55, 0.35))
    if ca <= 0: return
    for k, (cx, lab, col) in enumerate(((290, 'SOFT HEAD', DIM), (750, 'STIFF HEAD', GOLD))):
        d.rounded_rectangle((cx - 200, 640, cx + 200, 1260), radius=26, fill=A((44, 36, 30), ca), outline=A(col, ca), width=6)
        place(L, timg(lab, 'anton', 70, col), cx, 710, a=ca)
        trunk(d, cx - 150, 780, 1240, 60, ca, seed=11 + k)
        ph = ((t - 2.6) * 2.2) % 1
        hit = eio(1 - abs(ph - 0.3) / 0.3) if ph < 0.6 else 0.0
        hx = cx + 60 - 110 * hit
        if k == 0:
            sx = cx - 60 - 10 * hit
            spring(d, cx - 120, 1000, sx + 4, 1000, ca, n=4, amp=18 - 8 * hit, col=GOLD, w=6)
            E(d, hx + 30, 1000, 70, 70, A(PLUM, ca))
            d.line([(sx, 960), (sx, 1040)], fill=A(BEAK, ca), width=10)
            chips(d, cx - 118, 1000, t, 2.6, 2.2, s=0.6, a=ca, n_per=1, big=0.5)
        else:
            E(d, hx + 30, 1000, 70, 70, A(PLUM, ca))
            d.polygon([(hx - 40, 976), (cx - 118, 1000), (hx - 40, 1024)], fill=A(BEAK, ca))
            chips(d, cx - 118, 1000, t, 2.6, 2.2, s=1.0, a=ca, n_per=4, big=1.2)
    show(L, timg('WASTES THE PUNCH', 'anton', 54, RED), 290, 1330, t, 3.6, kind='pop')
    show(L, timg('FULL FORCE', 'anton', 64, GOLD), 750, 1330, t, 3.8, kind='pop')


def s10(L, d, t, G, T):  # 31.75-37.75 "The secret" 0.25-1.05 / "is probably size" 1.15-2.55 / "A tiny brain" 3.15-4.15 / "can take much bigger hits" 4.15-5.75
    show(L, timg('THE SECRET?', 'anton', 100, CREAM), CX, 300, t, 0.2, kind='pop')
    show(L, timg('PROBABLY:', 'cardoi', 60, CREAM), CX - 170, 425, t, 1.3)
    show(L, timg('SIZE', 'anton', 150, GOLD), CX + 120, 425, t, 1.9, kind='pop')
    q = eo(p(t, 0.0, 0.35))
    human_head(d, 330, 880, 1.05, q)
    place(L, timg('YOU', 'anton', 70, CREAM), 330, 1290, a=q)
    wa = eo(p(t, 0.5, 0.4))
    bird(d, 800, 1110, 2.0, wa, head_only=True)
    pulse = 1 + 0.25 * math.sin(G * 8) if t > 3.15 else 1.0
    E(d, 858, 898, 10 * pulse, 9 * pulse, A(BRAIN, wa))
    place(L, timg('WOODPECKER', 'anton', 60, CREAM), 760, 1290, a=wa)
    ba = eo(p(t, 3.15, 0.35))
    if ba > 0:
        d.line([(790, 760), (846, 872)], fill=A(CREAM, ba), width=5)
        d.polygon([(834, 870), (858, 858), (854, 888)], fill=A(CREAM, ba))
    show(L, chip('TINY BRAIN', BRAIN, 40), 770, 720, t, 3.15, kind='pop')
    show(L, timg('= CAN TAKE MUCH BIGGER HITS', 'anton', 64, GOLD), CX, 1430, t, 4.6, kind='pop')


def s11(L, d, t, G, T):  # 37.75-40.05 "Would you" 0.25-0.65 / "trade heads" 0.65-1.25 / "with a woodpecker?" 1.25-2.05
    show(L, timg('WOULD YOU', 'anton', 110, CREAM), CX, 300, t, 0.2, kind='pop')
    show(L, timg('TRADE HEADS', 'anton', 150, GOLD), CX, 440, t, 0.62, kind='pop')
    show(L, timg('WITH A WOODPECKER?', 'anton', 96, RED), CX, 575, t, 1.25, kind='pop')
    q = eo(p(t, 0.0, 0.3))
    sw = eio(p(t, 1.0, 0.8))
    xa, xb = lerp(300, 760, sw), lerp(760, 300, sw)
    human_head(d, xa, 1100, 0.62, q, brain=False)
    bird(d, xb + 60, 1230, 1.5, q, head_only=True)
    for k, (a0, a1) in enumerate(((200, 340), (20, 160))):
        d.arc((330, 880 + k * 440 - 180, 730, 880 + k * 440 + 180), a0, a1, fill=A(GOLD, q), width=8)
    d.polygon([(716, 810), (746, 836), (708, 850)], fill=A(GOLD, q))
    d.polygon([(344, 1390), (314, 1364), (352, 1350)], fill=A(GOLD, q))


def s12(L, d, t, G, T):  # 40.05-44.3 "Follow" 0.25 / "for a fact that sounds made up" 0.65-2.75 / "every day" 2.95-3.65
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 370, t, 0.2)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 545, t, 0.6, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 705, t, 2.9)
    q = eo(p(t, 0.0, 0.35))
    trunk(d, 330, 860, H, 110, q, seed=13)
    pk = peckv(t, 2.9, 10, 3.4)
    tip = bird(d, 385, 1290, 1.9, q, peck=pk if t > 2.9 else 0.2 * (0.5 + 0.5 * math.sin(G * 4)))
    chips(d, 385, tip[1], t, 2.9, 10, 3.4, s=1.3, a=q)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
CUTS = [0.0, 3.8, 5.6, 9.0, 12.6, 15.55, 20.4, 22.9, 27.0, 31.75, 37.75, 40.05, 44.3]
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
