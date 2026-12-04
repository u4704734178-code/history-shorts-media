"""Short #01 - The Dancing Plague of 1518. 1080x1920, 30fps.
Usage: python render.py stills t1 t2 ... | scene i | audio | final
"""
import os, sys, math, random, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
CX = 520  # centre slightly left of middle: Shorts buttons sit on the right
FD = '/usr/share/fonts/truetype/google-fonts/ofl/'
FONTS = {
    'anton': FD + 'anton/Anton-Regular.ttf',
    'cardo': FD + 'cardo/Cardo-Regular.ttf',
    'cardoi': FD + 'cardo/Cardo-Italic.ttf',
    'cardob': FD + 'cardo/Cardo-Bold.ttf',
}
CREAM = (243, 230, 200); GOLD = (226, 186, 112); RED = (214, 64, 46)
DIM = (128, 112, 92); INK = (20, 15, 11)
HERE = os.path.dirname(os.path.abspath(__file__))


@functools.lru_cache(None)
def font(name, size):
    return ImageFont.truetype(FONTS[name], size)


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def p(t, s, d): return clamp((t - s) / d)
def eo(x): return 1 - (1 - x) ** 3
def eio(x): return x * x * (3 - 2 * x)
def eback(x, s=1.7):
    x -= 1
    return 1 + x * x * ((s + 1) * x + s)


# ---------- text ----------
@functools.lru_cache(None)
def timg(text, fname, size, color, track=0, shadow=True):
    f = font(fname, size)
    asc, desc = f.getmetrics()
    widths = [f.getlength(c) for c in text] if track else None
    w = int(sum(widths) + track * (len(text) - 1)) + 2 if track else int(f.getlength(text)) + 2
    pad = int(size * 0.25)
    im = Image.new('RGBA', (w + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if track:
        x = pad
        for c, cw in zip(text, widths):
            d.text((x, pad), c, font=f, fill=color + (255,)); x += cw + track
    else:
        d.text((pad, pad), text, font=f, fill=color + (255,))
    if shadow:
        a = im.getchannel('A').filter(ImageFilter.GaussianBlur(max(2, size * 0.07)))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(v * 0.75)))
        sh.alpha_composite(im)
        im = sh
    return im


@functools.lru_cache(None)
def block(text, fname, size, color, maxw=800, lh=1.18):
    f = font(fname, size)
    lines = []
    for para in text.split('\n'):
        cur = ''
        for wd in para.split():
            test = (cur + ' ' + wd).strip()
            if f.getlength(test) <= maxw or not cur: cur = test
            else: lines.append(cur); cur = wd
        lines.append(cur)
    imgs = [timg(l, fname, size, color) for l in lines]
    step = int(size * lh)
    bw = max(i.width for i in imgs)
    bh = step * (len(imgs) - 1) + imgs[0].height
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    for k, li in enumerate(imgs):
        im.alpha_composite(li, ((bw - li.width) // 2, k * step))
    return im


def comp(base, im, x, y):
    x = int(round(x)); y = int(round(y))
    sx, sy = max(0, -x), max(0, -y)
    ex, ey = min(im.width, base.width - x), min(im.height, base.height - y)
    if ex <= sx or ey <= sy: return
    if sx or sy or ex < im.width or ey < im.height:
        im = im.crop((sx, sy, ex, ey))
    base.alpha_composite(im, (x + sx, y + sy))


def place(base, im, cx, cy, a=1.0, s=1.0):
    if a <= 0.004 or s <= 0.01: return
    if abs(s - 1.0) > 1e-3:
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    comp(base, im, cx - im.width / 2, cy - im.height / 2)


def pop(base, im, cx, cy, t, start, dur=0.45):
    """scale-in with overshoot"""
    q = p(t, start, dur)
    if q <= 0: return
    place(base, im, cx, cy, a=clamp(q * 2.5), s=0.6 + 0.4 * eback(q))


def rise(base, im, cx, cy, t, start, dur=0.5, dist=40):
    q = eo(p(t, start, dur))
    if q <= 0: return
    place(base, im, cx, cy + (1 - q) * dist, a=q)


def wobble(base, text, fname, size, color, cx, cy, t, G, start, dur=0.45):
    q = p(t, start, dur)
    if q <= 0: return
    f = font(fname, size)
    ws = [f.getlength(c) for c in text]
    total = sum(ws)
    sc = 0.6 + 0.4 * eback(q)
    x = cx - total * sc / 2
    for i, (c, cw) in enumerate(zip(text, ws)):
        dy = math.sin(G * 2 * math.pi * 0.9 + i * 0.9) * size * 0.05
        place(base, timg(c, fname, size, color), x + cw * sc / 2, cy + dy, a=clamp(q * 2.5), s=sc)
        x += cw * sc


# ---------- figures ----------
BPS = 1.8  # beats per second (108 bpm) - dancers land on the drum


def figure(d, x, y, s, G, ph=0.0, color=CREAM, energy=1.0, fall=0.0, fdir=1, speed=1.0, alpha=255):
    b = (G * BPS * speed + ph)
    e = energy * (1 - fall)
    T = math.pi * b
    bounce = abs(math.sin(T)) * 16 * e
    sway = math.sin(T / 2) * 18 * e
    hip = (sway, -104 - bounce)
    lean = math.sin(T / 2 + 0.6) * 0.3 * e
    neck = (hip[0] + math.sin(lean) * 84, hip[1] - math.cos(lean) * 84)
    head = (neck[0] + math.sin(lean) * 34, neck[1] - math.cos(lean) * 34)

    def limb(o, ang, l1, bend, l2):
        k = (o[0] + math.sin(ang) * l1, o[1] + math.cos(ang) * l1)
        f = (k[0] + math.sin(ang + bend) * l2, k[1] + math.cos(ang + bend) * l2)
        return k, f

    s1 = math.sin(T)
    lk, lf = limb(hip, -0.12 + 0.42 * s1 * e, 54, 0.35 * max(0, s1) * e, 54)
    rk, rf = limb(hip, 0.12 - 0.42 * s1 * e, 54, -0.35 * max(0, -s1) * e, 54)
    sh = (neck[0] * 0.92 + hip[0] * 0.08, neck[1] + 6)
    la = -(0.25 + (2.1 + 0.55 * math.sin(T + 1.0)) * e)
    ra = (0.25 + (2.1 + 0.55 * math.sin(T + 2.3)) * e)
    le, lh = limb(sh, la, 44, -0.7 * e, 40)
    re, rh = limb(sh, ra, 44, 0.7 * e, 40)

    th = fall * 1.48 * fdir
    c, sn = math.cos(th), math.sin(th)

    def tr(pt):
        px, py = pt
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)

    col = color + (alpha,)
    wd = max(2, int(13 * s))
    segs = [(hip, lk), (lk, lf), (hip, rk), (rk, rf), (hip, neck), (sh, le), (le, lh), (sh, re), (re, rh)]
    for a_, b_ in segs:
        A, B = tr(a_), tr(b_)
        d.line([A, B], fill=col, width=wd)
    r = wd / 2
    for pt in (hip, lk, lf, rk, rf, neck, le, lh, re, rh, sh):
        X, Y = tr(pt)
        d.ellipse((X - r, Y - r, X + r, Y + r), fill=col)
    hx, hy = tr(head)
    hr = 23 * s
    d.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=col)


def note(d, x, y, s, col):
    d.ellipse((x - 11 * s, y - 8 * s, x + 11 * s, y + 8 * s), fill=col)
    w = max(2, int(4 * s))
    d.line([(x + 9 * s, y), (x + 9 * s, y - 48 * s)], fill=col, width=w)
    d.line([(x + 9 * s, y - 48 * s), (x + 25 * s, y - 32 * s)], fill=col, width=w)


def cobbles(d, y, x0=130, x1=910, a=110):
    rnd = random.Random(7)
    x = x0
    while x < x1:
        w = rnd.randint(34, 58)
        d.rounded_rectangle((x, y, x + w, y + 20), radius=8, fill=DIM + (a,))
        x += w + 7
    x = x0 + 22
    while x < x1 - 20:
        w = rnd.randint(30, 52)
        d.rounded_rectangle((x, y + 27, x + w, y + 45), radius=8, fill=DIM + (int(a * 0.6),))
        x += w + 7


# ---------- background ----------
def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dd = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H * 0.46) / (H * 0.62)) ** 2)
    v = np.clip(1 - dd * 0.95, 0, 1) ** 1.6
    rng = np.random.default_rng(3)
    low = rng.random((24, 14)).astype(np.float32)
    low = np.array(Image.fromarray((low * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    base = np.array(INK, np.float32)
    warm = np.array([58, 40, 24], np.float32)
    img = base + warm * (v * (0.75 + 0.35 * low))[..., None]
    img += rng.normal(0, 4.5, (H, W, 1)).astype(np.float32)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.rectangle((40, 40, W - 41, H - 41), outline=GOLD + (60,), width=2)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle((40, 40, W - 41, H - 41), outline=GOLD + (70,), width=2)
    od.rectangle((52, 52, W - 53, H - 53), outline=GOLD + (35,), width=1)
    im.alpha_composite(ov)
    return im


DUST = [(random.Random(i).random() * W, random.Random(i + 99).random() * H,
         8 + random.Random(i + 7).random() * 22, random.Random(i + 3).random() * 6.28,
         1 + random.Random(i + 5).random() * 2.4) for i in range(70)]


def dust(G):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x0, y0, sp, ph, r in DUST:
        yy = (y0 - sp * G) % H
        xx = x0 + 22 * math.sin(G * 0.35 + ph)
        a = int(40 + 45 * (0.5 + 0.5 * math.sin(G * 1.3 + ph)))
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=GOLD + (a,))
    return lay


# ---------- scenes ----------
def s1(L, d, t, G, T):  # hook
    place(L, timg('1518', 'anton', 560, GOLD, shadow=False), CX, 900, a=0.09 * clamp(t * 3), s=1.08 - 0.08 * eo(t / T))
    rise(L, timg('In 1518,', 'cardoi', 80, GOLD), CX, 520, t, 0.0, 0.4)
    pop(L, timg('A WHOLE CITY', 'anton', 150, CREAM), CX, 720, t, 0.35)
    pop(L, timg("COULDN'T STOP", 'anton', 150, CREAM), CX, 895, t, 0.75)
    wobble(L, 'DANCING.', 'anton', 215, RED, CX, 1110, t, G, 1.15)
    q = p(t, 1.7, 0.5)
    if q > 0:
        figure(d, CX, 1500, 0.95, G, color=RED, alpha=int(255 * q))


def s2(L, d, t, G, T):
    lab = timg('STRASBOURG  ·  JULY 14, 1518', 'cardoi', 46, GOLD, track=3)
    rise(L, lab, CX, 330, t, 0.0, 0.5)
    q = eo(p(t, 0.2, 0.8))
    if q > 0:
        d.line([(CX - 300 * q, 385), (CX + 300 * q, 385)], fill=GOLD + (150,), width=2)
    rise(L, block('A woman named Frau Troffea steps into the street…', 'cardo', 64, CREAM, 760), CX, 540, t, 0.4, 0.6)
    q = p(t, 0.9, 0.6)
    if q > 0:
        cobbles(d, 1140, a=int(110 * q))
        en = eio(p(t, 2.5, 0.7))
        figure(d, CX, 1132, 1.55, G, color=RED, energy=en, alpha=int(255 * q))
    rise(L, timg('…and starts to dance.', 'cardoi', 74, GOLD), CX, 1270, t, 2.6, 0.6)
    pop(L, timg('NO MUSIC. NO REASON.', 'anton', 92, RED), CX, 1400, t, 4.0)


def s3(L, d, t, G, T):
    rise(L, timg('She keeps dancing.', 'cardoi', 74, CREAM), CX, 340, t, 0.0, 0.5)
    q = p(t, 0.5, 4.6)
    day = 1 + min(5, int(q * 6))
    since = (q * 6) % 1 if day < 6 else min(1, (q * 6 - 5))
    sc = 1 + 0.18 * max(0, 1 - since * 4) if q > 0 else 1
    place(L, timg(f'DAY {day}', 'anton', 240, GOLD), CX, 600, a=clamp(t * 3), s=sc)
    cobbles(d, 1338)
    en = 1 - 0.3 * q
    figure(d, CX, 1330, 1.45, G, color=RED, energy=en)
    rise(L, block('For almost a week, she doesn\'t stop.', 'cardo', 58, CREAM, 760), CX, 1450, t, 2.8, 0.6)


CROWD = None


def crowd_pts():
    global CROWD
    if CROWD is None:
        rnd = random.Random(11)
        pts = []
        cols, rows = 9, 9
        for r in range(rows):
            for c in range(cols):
                x = 160 + c * (720 / (cols - 1)) + rnd.uniform(-22, 22) + (18 if r % 2 else -18)
                y = 880 + r * (470 / (rows - 1)) + rnd.uniform(-14, 14)
                pts.append((x, y, rnd.random() * 2, rnd.random()))
        pts.sort(key=lambda q: (q[0] - CX) ** 2 + ((q[1] - 1130) * 1.4) ** 2)
        CROWD = pts
    return CROWD


def s4(L, d, t, G, T):
    rise(L, timg('Then… others join in.', 'cardoi', 74, CREAM), CX, 320, t, 0.0, 0.5)
    x = p(t, 0.7, 4.4)
    nf = 400 ** eio(x)
    n = int(round(nf))
    rise(L, timg('DANCERS', 'cardob', 44, GOLD, track=8), CX, 470, t, 0.3, 0.5)
    txt = f'~{n}' if n >= 400 else f'{n}'
    place(L, timg(txt, 'anton', 200, RED), CX, 600, a=clamp(t * 3))
    pts = crowd_pts()
    vis = 1 + (len(pts) - 1) * math.log(max(1, nf)) / math.log(400)
    order = sorted(range(len(pts)), key=lambda i: pts[i][1])
    for i in order:
        px, py, ph, cr = pts[i]
        q = clamp(vis - i)
        if q <= 0: continue
        s = (0.3 + 0.14 * (py - 880) / 470) * (0.5 + 0.5 * eback(q))
        if i == 0:
            col, al = RED, 255
        else:
            col = GOLD if cr < 0.18 else CREAM
            al = int((120 + 135 * (py - 880) / 470) * clamp(q * 2))
        figure(d, px, py, s, G, ph=ph, color=col, alpha=al)
    rise(L, block('By late summer: as many as 400 people.', 'cardoi', 56, GOLD, 760), CX, 1470, t, 4.9, 0.6)


def stage(d, top=1150):
    d.polygon([(150, top), (890, top), (960, top + 80), (80, top + 80)], fill=(74, 50, 30, 255))
    for k in range(1, 9):
        xa = 150 + k * 740 / 9; xb = 80 + k * 880 / 9
        d.line([(xa, top), (xb, top + 80)], fill=(52, 35, 21, 255), width=3)
    d.line([(150, top), (890, top)], fill=GOLD + (220,), width=4)
    d.rectangle((80, top + 80, 960, top + 120), fill=(46, 31, 19, 255))
    d.line([(80, top + 80), (960, top + 80)], fill=GOLD + (120,), width=2)


def s5(L, d, t, G, T):
    rise(L, timg("The city's cure?", 'cardoi', 80, CREAM), CX, 330, t, 0.0, 0.5)
    wobble(L, 'MORE', 'anton', 230, RED, CX, 540, t, G, 0.9)
    wobble(L, 'DANCING.', 'anton', 230, RED, CX, 760, t, G, 1.2)
    q = eo(p(t, 1.6, 0.6))
    if q > 0:
        off = (1 - q) * 300
        stage(d, 1150 + off)
        for k, fx in enumerate((210, 365, 520, 675, 830)):
            figure(d, fx, 1152 + off, 0.68, G, ph=k * 0.37, color=RED if k == 2 else CREAM, speed=1.0)
        for k in range(7):
            ph = k * 0.53
            life = ((t - 1.8) * 0.45 + ph) % 1
            if t < 1.8: continue
            nx = 140 + (k * 137) % 760 + 20 * math.sin(G * 2 + k)
            ny = 1100 - life * 300
            note(d, nx, ny, 1.0, GOLD + (int(220 * math.sin(math.pi * life)),))
    rise(L, block('Officials built a stage and hired musicians to keep them dancing.', 'cardo', 54, CREAM, 780), CX, 1420, t, 2.2, 0.6)


FALL = [(170, 1.5, 1), (330, 2.4, 1), (490, 1.0, 1), (650, 2.9, 1), (810, 1.9, 1)]


def s6(L, d, t, G, T):
    pop(L, timg('IT BACKFIRED.', 'anton', 165, CREAM), CX, 390, t, 0.05)
    cobbles(d, 1130)
    for k, (fx, ft, fd) in enumerate(FALL):
        f = eio(p(t, ft, 0.55))
        col = tuple(int(a + (b - a) * f) for a, b in zip(RED if fx == 490 else CREAM, DIM))
        figure(d, fx, 1122, 0.66, G, ph=k * 0.41, color=col, energy=1 - 0.4 * p(t, 0, ft), fall=f, fdir=fd)
    rise(L, block('Some danced until they collapsed. Some, reportedly, never got up.', 'cardo', 56, CREAM, 780), CX, 760, t, 1.2, 0.6)
    rise(L, block('In the end, the city banned public dancing.', 'cardoi', 54, GOLD, 760), CX, 1330, t, 3.6, 0.6)


@functools.lru_cache(None)
def card(badge, badge_col, title, sub, w=820, h=290):
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), radius=24, fill=(34, 25, 18, 240), outline=GOLD + (170,), width=3)
    b = timg(badge, 'cardob', 30, INK, track=4, shadow=False)
    bp = int(30 * 0.25)
    d.rounded_rectangle((52, 50, 52 + b.width - 2 * bp + 36, 50 + 52), radius=26, fill=badge_col + (255,))
    comp(im, b, 52 + 18 - bp, 50 + 6 - bp)
    ti = timg(title, 'anton', 92, CREAM)
    comp(im, ti, 52 - int(92 * 0.25), 112 - int(92 * 0.25))
    su = timg(sub, 'cardoi', 44, CREAM)
    comp(im, su, 54 - int(44 * 0.25), 246 - int(44 * 0.25))
    return im


def s7(L, d, t, G, T):
    pop(L, timg('WHAT CAUSED IT?', 'anton', 128, CREAM), CX, 380, t, 0.05)
    dimq = eo(p(t, 4.2, 0.5))
    c1 = card('LEADING THEORY', GOLD, 'MASS HYSTERIA', 'A city broken by famine and disease.')
    c2 = card('LONG SHOT', DIM, 'ERGOT POISONING', 'A toxic mold that grows on rye.')
    q1 = eo(p(t, 0.7, 0.6)); q2 = eo(p(t, 1.7, 0.6))
    if q1 > 0: place(L, c1, CX - (1 - q1) * 500, 720, a=q1, s=1 + 0.04 * dimq)
    if q2 > 0: place(L, c2, CX + (1 - q2) * 500, 1075, a=q2 * (1 - 0.55 * dimq))
    rise(L, block('Famine, plague and fear may have pushed a whole city to break.', 'cardoi', 52, GOLD, 760), CX, 1350, t, 4.4, 0.6)


def s8(L, d, t, G, T):
    pop(L, timg('NOBODY KNOWS', 'anton', 140, CREAM), CX, 400, t, 0.05)
    pop(L, timg('FOR SURE.', 'anton', 140, RED), CX, 560, t, 0.35)
    cobbles(d, 1068)
    figure(d, CX, 1060, 1.15, G, color=RED, alpha=int(255 * p(t, 0.6, 0.5)))
    rise(L, block('Follow for a forgotten story from history. Every day.', 'cardo', 58, CREAM, 760), CX, 1300, t, 1.4, 0.6)


SCENES = [(s1, 4.5), (s2, 6.5), (s3, 6.0), (s4, 7.0), (s5, 7.0), (s6, 6.0), (s7, 6.5), (s8, 4.5)]
STARTS = []
_acc = 0.0
for _f, _d in SCENES:
    STARTS.append(_acc); _acc += _d
TOTAL = _acc

BG = None


def frame(si, t):
    global BG
    if BG is None: BG = make_bg()
    fn, T = SCENES[si]
    G = STARTS[si] + t
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    fn(L, d, t, G, T)
    fin = 1.0 if si == 0 else clamp(t / 0.3)
    fout = clamp((T - t) / (0.5 if si == len(SCENES) - 1 else 0.25))
    f = min(fin, fout)
    if f < 0.999:
        L.putalpha(L.getchannel('A').point(lambda v: int(v * f)))
    out = BG.copy()
    out.alpha_composite(dust(G))
    out.alpha_composite(L)
    return out.convert('RGB')


def at_global(g):
    for i in range(len(SCENES)):
        if g < STARTS[i] + SCENES[i][1] or i == len(SCENES) - 1:
            return i, g - STARTS[i]


def render_scene(si):
    os.makedirs(f'{HERE}/scenes', exist_ok=True)
    T = SCENES[si][1]
    n = int(round(T * FPS))
    tmp = f'{HERE}/scenes/s{si:02d}.part.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n):
        pr.stdin.write(frame(si, k / FPS).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.replace(tmp, f'{HERE}/scenes/s{si:02d}.mp4')
    else:
        sys.exit(1)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        os.makedirs(f'{HERE}/stills', exist_ok=True)
        for g in map(float, sys.argv[2:]):
            si, t = at_global(g)
            frame(si, t).save(f'{HERE}/stills/g{g:05.1f}.png')
    elif mode == 'scene':
        render_scene(int(sys.argv[2]))
    elif mode == 'total':
        print(TOTAL, STARTS)
