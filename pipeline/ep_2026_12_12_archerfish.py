"""Archerfish: shoots bugs off branches with a jet of water (18:00 slot, 2026-12-12, animal-facts channel).
Devices: split above/below-water stage with a mangrove branch, target rings and a shape-drawn banded archerfish knocking
a bug off with a droplet jet; name portrait with a Greek-root chip; a front-view mouth cross-section (roof groove +
rising red tongue closing into a glowing barrel) above a side-view fish whose gill cover squeezes in before it FIRES;
a refraction ray diagram (light path bending at the surface, a dashed ghost bug where it looks, a crosshair sliding to the
real bug); a vertical jet of droplets where faster back drops catch the slow front ones and merge into one blob;
a shooting gallery with a shaded ~2 ft range band, hits ticked and an out-of-range miss, the bug dropping and a gulp;
a 45-face grid (44 strangers + 1 familiar face) with the study's hit rate, spat on; a water-pistol question card.
Usage: python3 ep_2026_12_12_archerfish.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random, functools
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, wobble,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-12-1800')
os.makedirs(R.HERE, exist_ok=True)

SILVER = (214, 208, 184)
BELLY = (238, 232, 212)
BACK = (150, 152, 122)
BAND = (34, 30, 24)
FIN = (200, 174, 104)
DROP = (160, 214, 240)
DROP_W = (236, 248, 255)
WATER = (22, 46, 62)
BARK = (92, 66, 42)
LEAF = (88, 112, 64)
BUG = (40, 34, 26)
GREEN = (120, 190, 110)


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


# ---------- archerfish sprite ----------
# local coords: fish faces +x, length ~360 units (nose x=+160, tail tip x=-200); mouth at (158,-6)
TOP = [(160, -6), (130, -26), (90, -48), (40, -64), (-20, -72), (-70, -64), (-112, -44), (-140, -18)]
BOT = [(-140, 18), (-112, 42), (-60, 62), (0, 66), (60, 54), (110, 32), (146, 12), (160, 2)]
MOUTH = (160, -4)


def _band_poly(x0, w, S, ox, oy):
    return [(ox + (x0 - w / 2) * S, oy - 90 * S), (ox + (x0 + w / 2) * S, oy - 90 * S),
            (ox + (x0 + w / 2 - 6) * S, oy + 2 * S), (ox + (x0 - w / 2 - 6) * S, oy + 2 * S)]


@functools.lru_cache(None)
def fish_sprite(length, gill_q=0, mouth=0):
    S = length / 360.0
    Wd, Hd = int(460 * S) + 8, int(260 * S) + 8
    ox, oy = Wd / 2, Hd / 2
    def P(pt): return (ox + pt[0] * S, oy + pt[1] * S)
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # fins
    d.polygon([P((-138, -16)), P((-205, -62)), P((-188, 0)), P((-205, 62)), P((-138, 16))], fill=A(FIN, 0.92))
    d.polygon([P((-50, -66)), P((-92, -104)), P((-128, -86)), P((-136, -30))], fill=A(FIN, 0.9))
    d.polygon([P((-30, 62)), P((-80, 102)), P((-124, 86)), P((-134, 30))], fill=A(FIN, 0.9))
    body = [P(q) for q in TOP + BOT]
    d.polygon(body, fill=A(SILVER, 1))
    # belly + back shading, clipped to the body by a mask
    sh = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rectangle((0, oy + 18 * S, Wd, Hd), fill=A(BELLY, 1))
    sd.rectangle((0, 0, Wd, oy - 40 * S), fill=A(BACK, 0.75))
    for x0, w in ((92, 20), (34, 30), (-28, 34), (-88, 28)):  # dark bands
        sd.polygon(_band_poly(x0, w, S, ox, oy), fill=A(BAND, 0.92))
    mask = Image.new('L', (Wd, Hd), 0)
    ImageDraw.Draw(mask).polygon(body, fill=255)
    sh.putalpha(Image.composite(sh.getchannel('A'), Image.new('L', (Wd, Hd), 0), mask))
    im.alpha_composite(sh)
    d.line(body + [body[0]], fill=A((90, 84, 68), 0.9), width=max(2, int(3 * S)))
    # gill cover
    gx = 62 - 12 * gill_q / 4
    d.arc((ox + (gx - 40) * S, oy - 46 * S, ox + (gx + 10) * S, oy + 46 * S), 300, 60, fill=A((110, 100, 80), 1), width=max(2, int(5 * S)))
    # eye (big, near the top of the head)
    ex, ey = P((108, -22))
    E(d, ex, ey, 19 * S, 19 * S, A(CREAM, 1))
    E(d, ex + 3 * S, ey - 1 * S, 11 * S, 11 * S, A(INK, 1))
    E(d, ex + 6 * S, ey - 5 * S, 3.5 * S, 3.5 * S, A(CREAM, 1))
    # upturned mouth
    if mouth:
        d.polygon([P((160, -6)), P((126, 14)), P((150, 6))], fill=A(INK, 1))
    d.line([P((160, -2)), P((124, 14))], fill=A(INK, 1), width=max(2, int(4 * S)))
    return im


def rot(lx, ly, ang):
    c, s = math.cos(ang), math.sin(ang)
    return lx * c + ly * s, -lx * s + ly * c


def archer(L, cx, cy, length, ang_deg, a=1.0, gill=0.0, mouth=False):
    """place the fish centred at (cx,cy); ang_deg = CCW tilt (90 = pointing straight up). Returns mouth position."""
    im = fish_sprite(int(length), int(round(clamp(gill) * 4)), 1 if mouth else 0)
    if abs(ang_deg) > 0.1:
        im = im.rotate(ang_deg, resample=Image.BICUBIC, expand=True)
    place(L, im, cx, cy, a=a)
    S = length / 360.0
    mx, my = rot(MOUTH[0] * S, MOUTH[1] * S, math.radians(ang_deg))
    return cx + mx, cy + my


# ---------- props ----------
def bug(d, x, y, s, a, ang=0.0, flap=0.0, col=BUG, ghost=False):
    if a <= 0: return
    c, sn = math.cos(ang), math.sin(ang)
    def P(lx, ly): return (x + s * (lx * c - ly * sn), y + s * (lx * sn + ly * c))
    if ghost:
        pts = [P(28 * math.cos(k * math.pi / 10), 16 * math.sin(k * math.pi / 10)) for k in range(21)]
        for k in range(0, 20, 2):
            d.line([pts[k], pts[k + 1]], fill=A(CREAM, a), width=4)
        for side in (-1, 1):
            wp = [P(-4 + 22 * math.cos(k * math.pi / 8), side * (16 + 14 + 14 * math.sin(k * math.pi / 8))) for k in range(17)]
            for k in range(0, 16, 2):
                d.line([wp[k], wp[k + 1]], fill=A(CREAM, 0.7 * a), width=3)
        return
    for k in (-1, 0, 1):  # legs
        for side in (-1, 1):
            d.line([P(k * 10, side * 8), P(k * 14 + 6, side * 24), P(k * 16 + 12, side * 30)], fill=A(col, a), width=max(2, int(3 * s)))
    wf = 0.75 + 0.25 * math.sin(flap * 50)
    for side in (-1, 1):  # wings
        wp = [P(-4 + 24 * math.cos(k * math.pi / 8), side * (12 + 16 * wf + 14 * wf * math.sin(k * math.pi / 8))) for k in range(17)]
        d.polygon(wp, fill=A((220, 226, 230), 0.45 * a))
    E(d, *P(0, 0), 26 * s, 14 * s, A(col, a))
    E(d, *P(26, 0), 11 * s, 11 * s, A(col, a))
    E(d, *P(30, -5), 4 * s, 4 * s, A(RED, a))
    E(d, *P(30, 5), 4 * s, 4 * s, A(RED, a))


def branch(d, x0, y0, x1, y1, a, seed=1):
    if a <= 0: return
    d.line([(x0, y0), (x1, y1)], fill=A(BARK, a), width=16)
    rnd = random.Random(seed)
    for k in range(6):
        u = (k + 0.5) / 6
        bx, by = lerp(x0, x1, u), lerp(y0, y1, u)
        side = -1 if k % 2 else 1
        lx, ly = bx + rnd.uniform(-10, 10), by + side * 26
        E(d, lx, ly, 30, 13, A(LEAF, a))
        d.line([(bx, by), (lx, ly)], fill=A(BARK, a), width=4)


def water(d, y0, y1, G, a=1.0, x0=60, x1=W - 60):
    if a <= 0: return
    d.rectangle((x0, y0, x1, y1), fill=A(WATER, 0.85 * a))
    n = int((x1 - x0) / 24)
    d.line([(x0 + i * 24, y0 + 5 * math.sin(i * 0.6 + G * 3)) for i in range(n + 1)], fill=A(DROP, 0.6 * a), width=3)


def jet(d, p0, p1, prog, a, n=14, bend=0.12, tail=0.55):
    """droplet jet along a gentle arc from p0 to p1; prog 0..1 = position of the head"""
    if a <= 0 or prog <= 0: return
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln, dx / ln
    if nx * 0 + ny > 0: nx, ny = -nx, -ny  # bow upward
    def at(u):
        b = 4 * u * (1 - u) * bend * ln
        return p0[0] + dx * u + nx * b, p0[1] + dy * u + ny * b
    for k in range(n):
        u = prog - tail * k / n
        if u < 0: break
        x, y = at(min(1, u))
        r = 6 + 9 * (1 - k / n) ** 2
        E(d, x, y, r + 4, r + 4, A(DROP, 0.25 * a))
        E(d, x, y, r, r, A(DROP_W, a))


def splash(d, x, y, u, a, n=10, r0=20, reach=110):
    if a <= 0 or u <= 0 or u >= 1: return
    for k in range(n):
        ang = -math.pi + k * math.pi / (n - 1) + 0.15 * math.sin(k * 3.1)
        rr = r0 + reach * u
        E(d, x + math.cos(ang) * rr, y + math.sin(ang) * rr + 140 * u * u, 7 * (1 - u) + 3, 7 * (1 - u) + 3, A(DROP_W, a * (1 - u)))


def target_rings(d, x, y, t, a):
    if a <= 0: return
    for k in range(4):
        rr = 46 + k * 40 + 6 * math.sin(t * 3 + k)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=A(GOLD, a * (0.35 - k * 0.07)), width=3)


def face(d, x, y, r, seed, a, col=(150, 138, 118), hl=0.0):
    if a <= 0: return
    rnd = random.Random(seed)
    if hl > 0:
        E(d, x, y, r + 12, r + 12, A(GOLD, 0.45 * hl * a))
    skin = col
    hair = rnd.choice([(60, 46, 34), (110, 84, 52), (36, 30, 26), (150, 120, 70), (90, 90, 90)])
    hs = rnd.randrange(4)
    if hs == 1: E(d, x, y - r * 0.55, r * 1.05, r * 0.6, A(hair, a))
    if hs == 2: d.pieslice((x - r * 1.05, y - r * 1.15, x + r * 1.05, y + r * 0.6), 180, 360, fill=A(hair, a))
    E(d, x, y, r, r * 1.08, A(skin, a))
    if hs == 3: d.pieslice((x - r, y - r * 1.1, x + r, y + r * 0.2), 190, 350, fill=A(hair, a))
    ew = r * rnd.uniform(0.32, 0.42); ey = y - r * rnd.uniform(0.05, 0.2)
    for sx in (-1, 1):
        E(d, x + sx * ew, ey, r * 0.1, r * 0.1, A(INK, a))
    my = y + r * rnd.uniform(0.35, 0.5); mw = r * rnd.uniform(0.25, 0.45)
    if rnd.random() < 0.5:
        d.arc((x - mw, my - mw * 0.6, x + mw, my + mw * 0.4), 20, 160, fill=A(INK, a), width=max(2, int(r * 0.08)))
    else:
        d.line([(x - mw, my), (x + mw, my)], fill=A(INK, a), width=max(2, int(r * 0.08)))
    if rnd.random() < 0.25:  # glasses
        for sx in (-1, 1):
            d.ellipse((x + sx * ew - r * 0.2, ey - r * 0.18, x + sx * ew + r * 0.2, ey + r * 0.18), outline=A(INK, a), width=2)


def check(d, x, y, s, a, col=GREEN):
    if a <= 0: return
    d.line([(x - 18 * s, y), (x - 4 * s, y + 14 * s), (x + 22 * s, y - 16 * s)], fill=A(col, a), width=max(3, int(8 * s)), joint='curve')


def cross(d, x, y, s, a, col=RED):
    if a <= 0: return
    w = max(3, int(8 * s))
    d.line([(x - 16 * s, y - 16 * s), (x + 16 * s, y + 16 * s)], fill=A(col, a), width=w)
    d.line([(x - 16 * s, y + 16 * s), (x + 16 * s, y - 16 * s)], fill=A(col, a), width=w)


def dashed(d, p0, p1, col, width=4, dash=18, gap=12, prog=1.0):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) * prog
    if ln <= 0: return
    ux, uy = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)
    s = 0
    while s < ln:
        e = min(ln, s + dash)
        d.line([(p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e)], fill=col, width=width)
        s += dash + gap


def crosshair(d, x, y, r, a, col=RED):
    if a <= 0: return
    d.ellipse((x - r, y - r, x + r, y + r), outline=A(col, a), width=5)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line([(x + sx * (r - 22), y + sy * (r - 22)), (x + sx * (r + 22), y + sy * (r + 22))], fill=A(col, a), width=5)


def pistol(d, x, y, s, a):
    if a <= 0: return
    def P(lx, ly): return (x + lx * s, y + ly * s)
    d.rounded_rectangle((*P(-120, -40), *P(90, 20)), radius=int(26 * s), fill=A((226, 96, 52), a))   # body
    d.rectangle((*P(90, -26), *P(170, 0)), fill=A((240, 196, 72), a))                                 # barrel
    E(d, *P(-30, -62), 62 * s, 30 * s, A((120, 190, 220), 0.9 * a))                                    # tank
    d.polygon([P(-90, 10), P(-30, 10), P(-50, 120), P(-112, 110)], fill=A((226, 96, 52), a))            # grip
    d.arc((*P(-30, 0), *P(30, 60)), 0, 180, fill=A((240, 196, 72), a), width=max(3, int(8 * s)))       # trigger guard
    d.line([P(-6, 14), P(-14, 44)], fill=A(INK, a), width=max(3, int(7 * s)))                         # trigger


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.84 "This fish can" 0.2-0.9 / "shoot bugs" 0.9-1.4 / "off a branch" 1.4-2.0 / "with a jet of water" 2.63-3.73
    WL = 1130
    show(L, timg('This fish can', 'cardoi', 72, GOLD), CX, 320, t, 0.1, dur=0.4)
    show(L, timg('SHOOT BUGS', 'anton', 175, CREAM), CX, 475, t, 0.85, kind='pop')
    show(L, timg('OFF A BRANCH', 'anton', 112, GOLD), CX, 630, t, 1.4, kind='pop')
    branch(d, 990, 760, 600, 820, eo(p(t, 0.0, 0.4)))
    BX, BY = 760, 790
    hit = 3.05
    target_rings(d, BX, BY, t, eo(p(t, 0.3, 0.4)) * (1 - p(t, hit, 0.3)))
    if t < hit:
        bug(d, BX, BY, 1.4, eo(p(t, 0.2, 0.4)), ang=0.0, flap=t)
    else:
        u = t - hit
        bx = BX - 60 * u; by = BY - 120 * u + 700 * u * u
        if by < WL: bug(d, bx, by, 1.4, 1, ang=u * 9, flap=t)
        splash(d, BX, BY, p(t, hit, 0.6), 1, n=9, reach=90)
        if by >= WL: splash(d, bx, WL, p(by, WL, 300), 0.8, n=7, reach=50)
    water(d, WL, 1460, G, eo(p(t, 0.0, 0.4)))
    ang = 38
    mx, my = archer(L, 360, 1290, 420, ang, a=eo(p(t, 0.2, 0.4)), mouth=t > 2.55)
    if 2.6 < t < hit + 0.25:
        jet(d, (mx, my), (BX, BY), p(t, 2.6, hit - 2.6), clamp((hit + 0.25 - t) * 4), bend=0.1)
    show(L, timg('…with a jet of water.', 'cardoi', 64, CREAM), CX, 1490, t, 2.65)


def s2(L, d, t, G, T):  # 3.84-5.44 "Meet the" 0.1-0.6 / "archerfish" 0.6-1.5
    show(L, timg('Meet the', 'cardoi', 66, GOLD), CX, 330, t, 0.05)
    show(L, timg('ARCHERFISH', 'anton', 175, CREAM), CX, 480, t, 0.55, kind='pop')
    for k in range(3):
        rr = 300 + k * 70
        d.ellipse((CX - rr, 900 - rr * 0.55, CX + rr, 900 + rr * 0.55), outline=A(GOLD, 0.18 - k * 0.05), width=3)
    archer(L, CX + 10 * math.sin(G * 2), 900 + 8 * math.sin(G * 3), 660, 4 + 2 * math.sin(G * 2), a=eo(p(t, 0.0, 0.4)))
    show(L, chip('TOXOTES = "ARCHER" IN GREEK', GOLD, 36), CX, 1230, t, 0.75, kind='pop')


def mouth_diagram(L, d, t, cx, cy, a, tongue, glow):
    """front view of the open mouth: roof with a groove on top, tongue rising from below"""
    if a <= 0: return
    roof_y = cy - 70
    d.rounded_rectangle((cx - 330, roof_y - 130, cx + 330, roof_y), radius=40, fill=A(SILVER, a))
    d.rounded_rectangle((cx - 300, roof_y - 40, cx + 300, roof_y), radius=20, fill=A((200, 120, 110), a))  # palate
    d.pieslice((cx - 38, roof_y - 38, cx + 38, roof_y + 38), 180, 360, fill=A((70, 30, 28), a))              # groove
    d.arc((cx - 38, roof_y - 38, cx + 38, roof_y + 38), 180, 360, fill=A(GOLD, a), width=5)
    # lower jaw
    d.rounded_rectangle((cx - 330, cy + 120, cx + 330, cy + 240), radius=40, fill=A(SILVER, a))
    # tongue rises
    ty = lerp(cy + 110, roof_y, tongue)
    d.rounded_rectangle((cx - 170, ty, cx + 170, cy + 140), radius=60, fill=A((214, 82, 70), a))
    d.line([(cx, ty + 20), (cx, cy + 110)], fill=A((170, 56, 50), a), width=4)
    if glow > 0:
        rr = 30 + 6 * math.sin(t * 12)
        E(d, cx, roof_y - 2, rr + 18, rr + 18, A(DROP, 0.3 * glow * a))
        E(d, cx, roof_y - 2, rr, rr, A(DROP_W, glow * a))


def s3(L, d, t, G, T):  # 5.44-11.57 "Its tongue" 0.09-0.69 / "and the roof of its mouth" 0.69-1.79 / "form a tiny gun barrel" 1.79-3.49 / "It squeezes its gills" 3.59-5.09 / "and fires" 5.19-5.99
    q = eo(p(t, 0.0, 0.4))
    show(L, chip('HOW IT FIRES', GOLD, 40), CX, 300, t, 0.0, kind='pop')
    # blueprint panel
    x0, x1, y0, y1 = CX - 380, CX + 380, 370, 960
    d.rounded_rectangle((x0, y0, x1, y1), radius=24, fill=A((24, 30, 34), 0.9 * q), outline=A(GOLD, q), width=3)
    for gx in range(x0 + 40, x1, 40):
        d.line([(gx, y0 + 4), (gx, y1 - 4)], fill=A((44, 56, 60), q), width=1)
    for gy in range(y0 + 40, y1, 40):
        d.line([(x0 + 4, gy), (x1 - 4, gy)], fill=A((44, 56, 60), q), width=1)
    tongue = eio(p(t, 0.3, 1.2))
    glow = clamp((t - 1.9) * 3)
    mouth_diagram(L, d, t, CX, 670, q, tongue, glow)
    # labels with leader lines
    def lab(text, col, lx, ly, px, py, s0):
        if t < s0: return
        aq = eo(p(t, s0, 0.35))
        d.line([(lx, ly), (px, py)], fill=A(col, aq), width=3)
        E(d, px, py, 7, 7, A(col, aq))
        show(L, timg(text, 'cardob', 34, col), lx, ly - 22, t, s0, dur=0.3)
    lab('TONGUE', (240, 140, 120), CX + 300, 730, CX + 150, 740, 0.1)
    lab('ROOF OF MOUTH', CREAM, CX - 200, 440, CX - 180, 585, 0.75)
    lab('GROOVE', GOLD, CX + 220, 440, CX + 30, 590, 1.1)
    show(L, timg('= A TINY GUN BARREL', 'anton', 92, GOLD), CX, 1030, t, 1.85, 3.4, kind='pop')
    # side view fish below
    sq = p(t, 3.6, 0.5) * (1 - p(t, 5.3, 0.3))
    gill = eo(sq)
    mx, my = archer(L, CX - 60, 1270, 560, 22, a=eo(p(t, 3.3, 0.4)), gill=gill, mouth=t > 5.15)
    if 3.6 < t < 5.4:  # squeeze arrows on the gill cover
        S = 560 / 360
        gx, gy = rot(55 * S, 0, math.radians(22))
        gx += CX - 60; gy += 1270
        aq = clamp((t - 3.6) * 4) * clamp((5.4 - t) * 4)
        for sy in (-1, 1):
            off = 16 * math.sin(t * 14)
            ax, ay = gx + 10, gy + sy * (150 + off)
            d.line([(ax, ay), (gx + 10, gy + sy * 70)], fill=A(RED, aq), width=8)
            d.polygon([(gx + 10, gy + sy * 58), (gx - 6, gy + sy * 86), (gx + 26, gy + sy * 86)], fill=A(RED, aq))
        show(L, timg('SQUEEZE', 'anton', 86, RED), CX + 250, 1460, t, 3.65, 5.25, kind='pop')
    if t > 5.2:
        jet(d, (mx, my), (980, 940), p(t, 5.2, 0.5), 1, bend=0.08)
        show(L, timg('FIRE!', 'anton', 170, RED), CX + 170, 1060, t, 5.2, kind='pop')


# refraction geometry
RB = (880, 690)        # real bug
SP = (600, 900)        # surface point
EYE = (479, 1160)      # fish eye
GB = (805, 460)        # apparent (ghost) bug


def s4(L, d, t, G, T):  # 11.57-18.72 "Here's the clever part" 0.13-1.23 / "Water bends light" 1.41-2.71 / "so the bug isn't where it looks" 2.81-4.61 / "The fish aims" 4.81-5.91 / "where it really is" 5.91-7.01
    WL = 900
    q = eo(p(t, 0.0, 0.4))
    show(L, timg("HERE'S THE CLEVER PART", 'anton', 96, CREAM), CX, 310, t, 0.1, 2.5, kind='pop')
    branch(d, 1000, 740, 780, 720, q, seed=4)
    water(d, WL, 1460, G, q)
    # fish looking up at the surface point
    ang = math.degrees(math.atan2(EYE[1] - SP[1], SP[0] - EYE[0]))
    S = 400 / 360
    ex, ey = rot(108 * S, -22 * S, math.radians(ang))
    archer(L, EYE[0] - ex, EYE[1] - ey, 400, ang, a=q)
    # light path: bug -> surface -> eye (animated)
    lq = eio(p(t, 1.45, 1.1))
    if lq > 0:
        l1 = math.hypot(SP[0] - RB[0], SP[1] - RB[1]); l2 = math.hypot(EYE[0] - SP[0], EYE[1] - SP[1])
        dist = lq * (l1 + l2)
        if dist <= l1:
            u = dist / l1
            pts = [RB, (lerp(RB[0], SP[0], u), lerp(RB[1], SP[1], u))]
        else:
            u = (dist - l1) / l2
            pts = [RB, SP, (lerp(SP[0], EYE[0], u), lerp(SP[1], EYE[1], u))]
        d.line(pts, fill=A(GOLD, 0.35), width=16, joint='curve')
        d.line(pts, fill=A((255, 236, 170), 1), width=5, joint='curve')
        if lq >= 1:
            E(d, SP[0], SP[1], 12, 12, A(GOLD, 1))
            d.arc((SP[0] - 60, SP[1] - 60, SP[0] + 60, SP[1] + 60), 90, 180, fill=A(GOLD, 0.7), width=3)
    show(L, chip('WATER BENDS LIGHT', GOLD, 40), 770, 1335, t, 1.45, 4.55, kind='pop')
    # ghost bug where it looks
    if t > 2.85:
        gq = eo(p(t, 2.85, 0.5))
        dashed(d, SP, GB, A(CREAM, 0.8 * gq), 4, prog=gq)
        bug(d, GB[0], GB[1], 1.1, gq * (0.75 + 0.25 * math.sin(t * 6)), ghost=True)
        show(L, timg('WHERE IT LOOKS', 'cardob', 44, CREAM), GB[0] - 290, GB[1] + 40, t, 3.1)
    bug(d, RB[0], RB[1], 1.1, q, flap=t)
    # crosshair: on the ghost, then slides to the real bug
    if t > 4.85:
        mv = eio(p(t, 5.9, 0.7))
        cxh, cyh = lerp(GB[0], RB[0], mv), lerp(GB[1], RB[1], mv)
        crosshair(d, cxh, cyh, lerp(110, 70, eo(p(t, 4.85, 0.4))), eo(p(t, 4.85, 0.3)))
        if mv >= 1:
            check(d, RB[0] - 120, RB[1] + 10, 1.6, eo(p(t, 6.6, 0.25)))
        show(L, timg('IT AIMS WHERE', 'anton', 92, CREAM), CX, 290, t, 4.85, kind='pop')
        show(L, timg('IT REALLY IS.', 'anton', 92, GOLD), CX - 40, 390, t, 5.95, kind='pop')


def s5(L, d, t, G, T):  # 18.72-24.40 "It even shapes the shot" 0.13-1.43 / "The back of the jet" 1.71-2.51 / "catches up with the front" 2.51-3.71 / "so it hits as one heavy blob" 3.81-5.61
    WL = 1190
    q = eo(p(t, 0.0, 0.4))
    show(L, timg('IT SHAPES THE SHOT', 'anton', 104, CREAM), CX, 300, t, 0.1, kind='pop')
    TY = 560      # target height
    MY = WL - 6   # jet start (mouth at the surface)
    HIT = 4.9
    hit_q = p(t, HIT, 0.01)
    # leaf + bug target
    branch(d, 1000, 505, 440, 515, q, seed=9)
    if t < HIT:
        bug(d, CX + 14, TY - 10, 1.1, q, flap=t)
    else:
        u = t - HIT
        bx, by = CX + 14 + 150 * u, TY - 10 - 200 * u + 600 * u * u
        if by < WL: bug(d, bx, by, 1.1, 1, ang=u * 10, flap=t)
    water(d, WL, 1460, G, q)
    archer(L, CX - 8, WL + 150, 320, 90, a=q, mouth=t > 1.6)
    # droplets: each later one is faster, all meet at the target at HIT
    n = 10
    lead_y = tail_y = None
    blob_pts = []
    for i in range(n):
        te = 1.75 + i * 0.16
        if t < te: continue
        v = (MY - TY) / (HIT - te)
        y = MY - v * (t - te)
        if t >= HIT: continue
        y = max(y, TY)
        r = 13
        tl = v * 0.16
        d.line([(CX, y + r), (CX, y + r + tl)], fill=A(DROP, 0.45), width=6)
        E(d, CX, y, r + 5, r + 5, A(DROP, 0.25))
        E(d, CX, y, r, r, A(DROP_W, 1))
        blob_pts.append(y)
        if i == 0: lead_y = y
        tail_y = y
    if blob_pts and t > 4.2:
        spread = max(blob_pts) - min(blob_pts)
        if spread < 70:
            cy = (max(blob_pts) + min(blob_pts)) / 2
            r = 22 + 10 * (1 - spread / 70)
            E(d, CX, cy, r + 8, r + 8 + spread / 2, A(DROP, 0.35))
            E(d, CX, cy, r, r + spread / 2, A(DROP_W, 1))
    if lead_y is not None and 1.9 < t < 4.3:
        aq = clamp((t - 1.9) * 4) * clamp((4.3 - t) * 4)
        place(L, timg('FRONT: SLOW', 'cardob', 40, CREAM), CX + 220, lead_y, a=aq)
        if tail_y is not None and tail_y - lead_y > 90:
            place(L, timg('BACK: FAST', 'cardob', 40, GOLD), CX + 220, tail_y, a=aq)
    if t > HIT:
        splash(d, CX, TY, p(t, HIT, 0.7), 1, n=12, reach=130)
        show(L, timg('ONE HEAVY', 'anton', 120, CREAM), CX - 10, 800, t, HIT + 0.05, kind='pop')
        show(L, timg('BLOB.', 'anton', 190, GOLD), CX - 10, 960, t, HIT + 0.3, kind='pop')


BUGS6 = [(470, 1110, 1.85, True), (660, 1010, 2.35, True), (400, 960, 2.85, True), (720, 900, 3.35, True), (560, 690, 3.95, False)]


def s6(L, d, t, G, T):  # 24.40-31.53 "Practiced fish reportedly" 0.07-1.67 / "hit almost every target" 1.67-3.17 / "within about two feet" 3.17-4.67 / "The bug drops" 4.77-5.77 / "and lunch is served" 5.87-6.97
    WL = 1250
    q = eo(p(t, 0.0, 0.4))
    show(L, chip('REPORTEDLY', DIM, 36, CREAM), CX, 290, t, 0.6, 4.7, kind='pop')
    show(L, timg('HITS ALMOST', 'anton', 116, CREAM), CX, 400, t, 1.65, 4.7, kind='pop')
    show(L, timg('EVERY TARGET', 'anton', 128, GOLD), CX, 535, t, 2.15, 4.7, kind='pop')
    # range band: about two feet above the surface
    bq = eo(p(t, 3.2, 0.5))
    if bq > 0:
        d.rectangle((80, 820, W - 80, WL), fill=A(GOLD, 0.08 * bq))
        dashed(d, (80, 820), (W - 80, 820), A(GOLD, 0.8 * bq), 4)
        x = 905
        d.line([(x, WL), (x, lerp(WL, 820, bq))], fill=A(GOLD, 1), width=5)
        for k in range(9):
            yy = WL - k * 53.75
            if yy >= lerp(WL, 820, bq):
                d.line([(x - (18 if k % 4 == 0 else 10), yy), (x, yy)], fill=A(GOLD, 1), width=3)
        show(L, chip('≈ 2 FT', GOLD, 40), 830, 780, t, 3.4, kind='pop')
    water(d, WL, 1460, G, q)
    # fish swims to the drop point for the gulp at the end
    gx = lerp(300, 700, eio(p(t, 5.0, 0.9)))
    gy = lerp(1370, 1320, eio(p(t, 5.0, 0.9)))
    gang = lerp(35, 70, eio(p(t, 5.0, 0.9)))
    mouth_pos = archer(L, gx, gy, 380, gang, a=q, mouth=True)
    for k, (bx, by, ts, hit) in enumerate(BUGS6):
        arrive = ts + 0.32
        if t < arrive or not hit:
            hover = 6 * math.sin(G * 4 + k)
            bug(d, bx, by + hover, 0.85, eo(p(t, 0.2 + 0.1 * k, 0.4)), flap=t + k)
        if ts < t < arrive + 0.2:
            tgt = (bx, by) if hit else (bx - 110, by - 60)
            jet(d, mouth_pos, tgt, p(t, ts, 0.32), clamp((arrive + 0.2 - t) * 5), n=10, bend=0.06)
        if hit and t > arrive:
            u = t - arrive
            if k == 3 and t > 4.7:  # this one drops into the water for lunch
                fall = eio(p(t, 4.8, 0.6))
                fy = lerp(by, WL - 10, fall)
                if t < 5.85: bug(d, lerp(bx, 700, fall), fy, 0.85, 1, ang=t * 5)
            elif k != 3 or t < 4.7:
                splash(d, bx, by, p(t, arrive, 0.5), 1, n=7, reach=60)
                check(d, bx, by - 50, 1.0, eo(p(t, arrive, 0.25)) * (1 - p(t, 4.5, 0.3)))
        if not hit and t > arrive:
            cross(d, bx - 70, by - 50, 1.0, eo(p(t, arrive, 0.25)) * (1 - p(t, 4.5, 0.3)))
    if 5.75 < t < 6.4:
        splash(d, 700, WL, p(t, 5.75, 0.6), 1, n=8, reach=60)
    show(L, timg('THE BUG DROPS…', 'cardoi', 74, CREAM), CX, 430, t, 4.8)
    show(L, timg('LUNCH IS SERVED.', 'anton', 120, GOLD), CX, 570, t, 5.9, kind='pop')


FACE_COLS, FACE_ROWS, FAM = 9, 5, (2, 6)


def s7(L, d, t, G, T):  # 31.53-39.73 "And the twist?" 0.16-1.06 / "In an Oxford study" 1.36-2.36 / "archerfish learned to pick" 2.66-3.86 / "a familiar human face" 3.86-5.26 / "out of 44 strangers" 5.26-6.86 / "and spit at it" 7.16-8.06
    WL = 1250
    show(L, timg('AND THE TWIST?', 'anton', 130, RED), CX, 320, t, 0.12, kind='pop')
    show(L, chip('OXFORD STUDY · 2016', GOLD, 36), CX, 450, t, 1.4, kind='pop')
    dim = eo(p(t, 5.3, 0.5))
    fx = fy = 0
    for r_ in range(FACE_ROWS):
        for c_ in range(FACE_COLS):
            k = r_ * FACE_COLS + c_
            x = CX - 352 + c_ * 88; y = 580 + r_ * 88
            fam = (r_, c_) == FAM
            aq = eo(p(t, 2.7 + k * 0.022, 0.25))
            if fam:
                fx, fy = x, y
                hl = eo(p(t, 3.9, 0.4))
                face(d, x, y, 34, 777, aq, col=(226, 196, 150), hl=hl)
            else:
                face(d, x, y, 34, k * 13 + 5, aq * (1 - 0.6 * dim))
    if t > 3.9:
        rr = 54 + 6 * math.sin(t * 6)
        d.ellipse((fx - rr, fy - rr, fx + rr, fy + rr), outline=A(GOLD, eo(p(t, 3.9, 0.4))), width=5)
    show(L, chip('1 FAMILIAR', GOLD, 38), CX - 190, 1060, t, 4.0, kind='pop')
    show(L, chip('44 STRANGERS', DIM, 38, CREAM), CX + 170, 1060, t, 5.3, kind='pop')
    show(L, timg('trained fish picked it 81–86% of the time', 'cardoi', 40, CREAM), CX, 1140, t, 5.6)
    water(d, WL, 1460, G, eo(p(t, 0.3, 0.4)))
    mx, my = archer(L, 330, 1370, 360, 48, a=eo(p(t, 0.3, 0.4)), mouth=t > 7.0)
    HIT = 7.6
    if 7.15 < t < HIT + 0.2:
        jet(d, (mx, my), (fx, fy), p(t, 7.15, HIT - 7.15), clamp((HIT + 0.2 - t) * 5), bend=0.08)
    if t > HIT:
        splash(d, fx, fy, p(t, HIT, 0.6), 1, n=10, reach=80)
        for k in range(4):  # drips
            u = ((t - HIT) * 0.9 + k * 0.25) % 1
            E(d, fx - 24 + k * 16, fy + 30 + 60 * u, 6, 8, A(DROP_W, 1 - u))
        show(L, stamp('SPLAT!', RED, 84, 8), fx + 150, fy - 90, t, HIT + 0.05, kind='pop')


def s8(L, d, t, G, T):  # 39.73-42.08 "Would you trust this fish" 0.13-1.23 / "with a water pistol" 1.23-2.23
    pop(L, timg('WOULD YOU TRUST', 'anton', 116, CREAM), CX, 470, t, 0.1)
    pop(L, timg('THIS FISH', 'anton', 160, GOLD), CX, 630, t, 0.65)
    pop(L, timg('WITH A WATER PISTOL?', 'anton', 92, RED), CX, 790, t, 1.25)
    archer(L, CX - 150, 1180 + 8 * math.sin(G * 3), 420, 8, a=eo(p(t, 0.0, 0.4)))
    pq = eo(p(t, 1.2, 0.4))
    pistol(d, CX + 210, 1170 + (1 - pq) * 60, 1.0, pq)
    if t > 1.6:
        u = ((t - 1.6) * 1.4) % 1
        E(d, CX + 380, 1160 + 120 * u, 8, 11, A(DROP_W, 1 - u))


def s9(L, d, t, G, T):  # 42.08-46.4 "Follow" 0.12-0.42 / "for a fact that sounds made up" 0.42-2.42 / "every day" 2.6-3.1
    pop(L, timg('FOLLOW', 'anton', 165, CREAM), CX, 380, t, 0.1)
    rise(L, timg('for a fact that sounds made up,', 'cardoi', 60, GOLD), CX, 555, t, 0.45, 0.45)
    pop(L, timg('EVERY DAY.', 'anton', 150, RED), CX, 715, t, 2.6)
    WL = 1160
    water(d, WL, 1460, G, eo(p(t, 0.0, 0.4)))
    mx, my = archer(L, CX - 120, 1300, 400, 55, a=eo(p(t, 0.0, 0.4)), mouth=True)
    for ts, tgt in ((0.3, (CX + 120, 460)), (2.6, (CX + 260, 760))):
        if ts < t < ts + 0.6:
            jet(d, (mx, my), tgt, p(t, ts, 0.4), clamp((ts + 0.6 - t) * 5), n=10, bend=0.06)
        if ts + 0.4 < t < ts + 1.1:
            splash(d, tgt[0], tgt[1], p(t, ts + 0.4, 0.7), 1, n=8, reach=60)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9]
CUTS = [0.0, 3.84, 5.44, 11.57, 18.72, 24.40, 31.53, 39.73, 42.08, 46.4]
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
